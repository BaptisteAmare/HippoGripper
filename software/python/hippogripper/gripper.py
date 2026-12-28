"""High-level control of the two-servo gripper."""
import json
import time
from dataclasses import asdict, dataclass

from . import geometry as geo
from . import registers as reg
from .bus import BusError

TORQUE_CAP = 0.35            # never exceeded: the printed gear train has little margin at stall
TORQUE_FLOOR = 0.10
MAX_MISMATCH_DEG = 4.0       # the arms are geared together; more means a bad zero or a skipped tooth
HOT_C = 55
TOO_HOT_C = 65
STEPS_PER_DEG = reg.STEPS_PER_REV / 360.0


class GripperError(RuntimeError):
    pass


@dataclass
class GripperConfig:
    port: str = "/dev/ttyACM0"
    left_id: int = 1
    right_id: int = 2
    zero_left: int = reg.CENTER   # position with arms vertical
    zero_right: int = reg.CENTER
    direction: int = 1            # +1 or -1, found by `hippogripper calibrate`
    fingers: str = "wide"
    camera: bool = False
    min_angle: float = -36.5
    max_angle: float = 34.5       # 2 deg before the mechanical stop
    speed: int = 600              # steps/s
    acceleration: int = 30        # x100 steps/s^2

    @classmethod
    def load(cls, path):
        with open(path) as f:
            return cls(**json.load(f))

    def save(self, path):
        with open(path, "w") as f:
            json.dump(asdict(self), f, indent=2)


@dataclass
class GraspResult:
    object_detected: bool
    width_mm: float
    torque_fraction: float


@dataclass
class ServoState:
    position: int
    speed: int
    load: float          # -1..1
    voltage: float
    temperature: int
    current_a: float
    error: int


def _signed(value, bit):
    return -(value & ~(1 << bit)) if value & (1 << bit) else value


class Gripper:
    def __init__(self, bus, config=None, sleep=time.sleep, clock=time.monotonic):
        self.bus = bus
        self.config = config or GripperConfig()
        if self.config.fingers not in geo.FINGERS:
            raise GripperError(f"unknown finger set {self.config.fingers!r}")
        self.fingers = geo.FINGERS[self.config.fingers]
        self._sleep, self._clock = sleep, clock

    @property
    def ids(self):
        return (self.config.left_id, self.config.right_id)

    # ---- reading -------------------------------------------------------
    def read_servo(self, servo_id):
        data, error = self.bus.read(servo_id, reg.PRESENT_POSITION, 15)

        def word(address):
            i = address - reg.PRESENT_POSITION
            return int.from_bytes(data[i:i + 2], "little")

        return ServoState(
            position=_signed(word(reg.PRESENT_POSITION), 15),
            speed=_signed(word(reg.PRESENT_SPEED), 15),
            load=_signed(word(reg.PRESENT_LOAD), 10) / 1000.0,
            voltage=data[reg.PRESENT_VOLTAGE - reg.PRESENT_POSITION] / 10.0,
            temperature=data[reg.PRESENT_TEMPERATURE - reg.PRESENT_POSITION],
            current_a=_signed(word(reg.PRESENT_CURRENT), 15) * 0.0065,
            error=error,
        )

    def angles(self):
        """(left, right) arm angles in degrees."""
        c = self.config
        left = self.read_servo(c.left_id).position
        right = self.read_servo(c.right_id).position
        return ((left - c.zero_left) / STEPS_PER_DEG * c.direction,
                -(right - c.zero_right) / STEPS_PER_DEG * c.direction)

    def width(self):
        return geo.width_from_angle(sum(self.angles()) / 2.0, self.fingers)

    # ---- setup ---------------------------------------------------------
    def connect(self):
        for servo_id in self.ids:
            if not self.bus.ping(servo_id):
                raise GripperError(f"servo {servo_id} does not answer: check 12 V, cable and jumper B")
            if self.bus.read_u8(servo_id, reg.MODE) != 0:
                raise GripperError(f"servo {servo_id} is not in position mode")
        self.check_alignment()

    def check_alignment(self):
        left, right = self.angles()
        if abs(left - right) > MAX_MISMATCH_DEG:
            self.off()
            raise GripperError(
                f"arms disagree ({left:.1f} vs {right:.1f} deg): torque off. Run `hippogripper calibrate`.")

    def set_torque(self, fraction):
        """Write and verify the torque limit (it resets to the servo's maximum at power-on)."""
        value = int(round(max(TORQUE_FLOOR, min(TORQUE_CAP, fraction)) * 1000))
        for servo_id in self.ids:
            self.bus.write_u16(servo_id, reg.TORQUE_LIMIT, value)
            if self.bus.read_u16(servo_id, reg.TORQUE_LIMIT) != value:
                self.off()
                raise GripperError(f"servo {servo_id} refused the torque limit: torque off")
        return value / 1000.0

    def enable(self):
        """Hold the present position, then switch torque on, so nothing jumps."""
        for servo_id in self.ids:
            if self.bus.read_u8(servo_id, reg.TORQUE_ENABLE) != 1:
                self.bus.write_u16(servo_id, reg.GOAL_POSITION,
                                   max(0, self.read_servo(servo_id).position))
                self.bus.write_u8(servo_id, reg.TORQUE_ENABLE, 1)

    def off(self):
        """Release both servos. Anything held may fall."""
        for servo_id in self.ids:
            try:
                self.bus.write_u8(servo_id, reg.TORQUE_ENABLE, 0)
            except BusError:
                pass

    # ---- motion --------------------------------------------------------
    def _goals(self, angle):
        c = self.config
        steps = angle * STEPS_PER_DEG * c.direction
        return {c.left_id: int(round(c.zero_left + steps)),
                c.right_id: int(round(c.zero_right - steps))}

    def command_angle(self, angle, torque=TORQUE_CAP):
        """Start a move and return at once. Returns the torque fraction used."""
        angle = max(self.config.min_angle, min(self.config.max_angle, angle))
        self.check_alignment()
        used = self.set_torque(torque)
        self.enable()
        payloads = {}
        for servo_id, goal in self._goals(angle).items():
            goal = max(0, min(reg.STEPS_PER_REV - 1, goal))
            payloads[servo_id] = (bytes([self.config.acceleration]) + goal.to_bytes(2, "little")
                                  + b"\x00\x00" + int(self.config.speed).to_bytes(2, "little"))
        self.bus.sync_write(reg.ACCELERATION, payloads)
        return used

    def wait(self, angle, timeout=4.0, tolerance=1.2):
        """Wait until the arms arrive or stop. Returns True if they arrived."""
        angle = max(self.config.min_angle, min(self.config.max_angle, angle))
        start = self._clock()
        still_since = None
        previous = None
        while self._clock() - start < timeout:
            states = [self.read_servo(i) for i in self.ids]
            if max(s.temperature for s in states) >= TOO_HOT_C:
                raise GripperError("servo over 65 C: put the part down and let the gripper cool")
            current = sum(self.angles()) / 2.0
            if abs(current - angle) <= tolerance:
                return True
            moving = previous is None or abs(current - previous) > 0.15
            previous = current
            if moving or self._clock() - start < 0.25:
                still_since = None
            elif still_since is None:
                still_since = self._clock()
            elif self._clock() - still_since > 0.15:
                return False
            self._sleep(0.03)
        return False

    def move_to_width(self, width_mm, wait=True):
        angle = geo.angle_from_width(width_mm, self.fingers)
        self.command_angle(angle)
        return self.wait(angle) if wait else True

    def open(self, width_mm=None, wait=True):
        if width_mm is None:
            self.command_angle(self.config.max_angle)
            return self.wait(self.config.max_angle) if wait else True
        return self.move_to_width(width_mm, wait)

    def grasp(self, force_n=15.0, expected_width_mm=None, timeout=4.0):
        """Close on a part with about force_n per finger, and keep holding it."""
        if force_n <= 0:
            raise GripperError("force must be positive")
        at = self.config.min_angle if expected_width_mm is None else \
            geo.angle_from_width(expected_width_mm, self.fingers)
        torque = geo.torque_fraction_for_force(force_n, at)
        used = self.command_angle(self.config.min_angle, torque)
        arrived = self.wait(self.config.min_angle, timeout)
        width = self.width()
        return GraspResult(object_detected=not arrived and width > 1.0,
                           width_mm=width, torque_fraction=used)

    def hottest(self):
        return max(self.read_servo(i).temperature for i in self.ids)
