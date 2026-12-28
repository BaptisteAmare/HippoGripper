"""A fake serial port with two STS3215 servos, to try the software without hardware.

The model is crude: constant speed, a hard stop where the fingers meet the part.
It checks the protocol and the logic, not the mechanics.
"""
import math

from . import geometry as geo
from . import registers as reg
from .bus import BROADCAST, PING, READ, SYNC_WRITE, WRITE, checksum


class SimServo:
    def __init__(self, position=reg.CENTER):
        self.mem = bytearray(80)
        self.mem[reg.ID] = 0
        self.set16(reg.MAX_TORQUE, 1000)
        self.set16(reg.TORQUE_LIMIT, 1000)
        self.set16(reg.GOAL_POSITION, position)
        self.set16(reg.PRESENT_POSITION, position)
        self.mem[reg.PRESENT_VOLTAGE] = 120
        self.mem[reg.PRESENT_TEMPERATURE] = 30
        self.mem[reg.LOCK] = 1
        self.position = float(position)

    def set16(self, address, value):
        self.mem[address:address + 2] = int(value).to_bytes(2, "little")

    def get16(self, address):
        return int.from_bytes(self.mem[address:address + 2], "little")


class SimPort:
    def __init__(self, fingers="wide", direction=1, object_width=None, ids=(1, 2), dt=0.03,
                 start_angle=0.0):
        self.fingers = geo.FINGERS[fingers]
        self.direction, self.object_width, self.dt = direction, object_width, dt
        self.ids = ids
        offset = start_angle * reg.STEPS_PER_REV / 360.0 * direction
        self.servos = {ids[0]: SimServo(int(round(reg.CENTER + offset))),
                       ids[1]: SimServo(int(round(reg.CENTER - offset)))}
        for servo_id, servo in self.servos.items():
            servo.mem[reg.ID] = servo_id
        self.out = bytearray()

    # pyserial-like interface
    def reset_input_buffer(self):
        self.out.clear()

    def read(self, n):
        data, self.out = bytes(self.out[:n]), self.out[n:]
        return data

    def close(self):
        pass

    def write(self, data):
        assert data[:2] == b"\xff\xff" and checksum(data[2:-1]) == data[-1]
        servo_id, _, instruction, params = data[2], data[3], data[4], data[5:-1]
        if instruction == SYNC_WRITE and servo_id == BROADCAST:
            address, size = params[0], params[1]
            for i in range(2, len(params), size + 1):
                self._store(params[i], address, params[i + 1:i + 1 + size])
            return
        servo = self.servos.get(servo_id)
        if servo is None:
            return
        reply = b""
        if instruction == READ:
            if params[0] == reg.PRESENT_POSITION:
                self.step()
            reply = bytes(servo.mem[params[0]:params[0] + params[1]])
        elif instruction == WRITE:
            self._store(servo_id, params[0], params[1:])
        elif instruction != PING:
            return
        body = bytes([servo_id, len(reply) + 2, 0]) + reply
        self.out += b"\xff\xff" + body + bytes([checksum(body)])

    def _store(self, servo_id, address, data):
        servo = self.servos.get(servo_id)
        if servo is None:
            return
        if address < reg.TORQUE_ENABLE and servo.mem[reg.LOCK]:
            return
        servo.mem[address:address + len(data)] = data
        if address == reg.ID:
            self.servos[data[0]] = self.servos.pop(servo_id)

    def step(self):
        """Advance the motion a little (called on each position read)."""
        per_deg = reg.STEPS_PER_REV / 360.0
        stop_angle = -36.6 if self.object_width is None else \
            geo.angle_from_width(self.object_width, self.fingers)
        for index, servo_id in enumerate(self.ids):
            servo = self.servos.get(servo_id)
            if servo is None:
                continue
            speed = 0.0
            if servo.mem[reg.TORQUE_ENABLE] == 1:
                sign = self.direction if index == 0 else -self.direction
                delta = servo.get16(reg.GOAL_POSITION) - servo.position
                move = math.copysign(min(abs(delta), 600 * self.dt / 2), delta)
                new = servo.position + move
                angle = (new - reg.CENTER) / per_deg * sign
                if angle < stop_angle:
                    new = reg.CENTER + stop_angle * per_deg * sign
                speed = (new - servo.position) / self.dt
                servo.position = new
            servo.set16(reg.PRESENT_POSITION, int(round(servo.position)))
            servo.set16(reg.PRESENT_SPEED, int(abs(speed)) | (0x8000 if speed < 0 else 0))
