"""Minimal Feetech STS serial protocol (the packets used here only)."""
import threading

PING, READ, WRITE, SYNC_WRITE = 0x01, 0x02, 0x03, 0x83
BROADCAST = 0xFE


class BusError(IOError):
    pass


def checksum(body):
    return (~sum(body)) & 0xFF


def packet(servo_id, instruction, params=b""):
    body = bytes([servo_id, len(params) + 2, instruction]) + bytes(params)
    return b"\xff\xff" + body + bytes([checksum(body)])


class FeetechBus:
    def __init__(self, port=None, baudrate=1_000_000, timeout=0.02, retries=3, serial_port=None):
        if serial_port is None:
            import serial  # pyserial

            serial_port = serial.Serial(port, baudrate, timeout=timeout)
        self.serial = serial_port
        self.retries = retries
        self.lock = threading.Lock()

    def close(self):
        self.serial.close()

    def _read_exact(self, n):
        data = self.serial.read(n)
        if len(data) != n:
            raise BusError("timeout: no answer from servo")
        return data

    def _read_frame(self):
        window = b""
        for _ in range(64):
            window = (window + self._read_exact(1))[-2:]
            if window == b"\xff\xff":
                break
        else:
            raise BusError("no frame header")
        head = self._read_exact(2)
        rest = self._read_exact(head[1])
        if checksum(head + rest[:-1]) != rest[-1]:
            raise BusError("bad checksum")
        return b"\xff\xff" + head + rest

    def _transaction(self, servo_id, instruction, params):
        sent = packet(servo_id, instruction, params)
        last = None
        for _ in range(self.retries):
            try:
                with self.lock:
                    self.serial.reset_input_buffer()
                    self.serial.write(sent)
                    frame = self._read_frame()
                    if frame == sent:  # some half-duplex adapters echo what was sent
                        frame = self._read_frame()
                if frame[2] != servo_id:
                    raise BusError("answer from the wrong servo")
                return frame[4], frame[5:-1]
            except BusError as exc:
                last = exc
        raise BusError(f"servo {servo_id}: {last}")

    def ping(self, servo_id):
        try:
            self._transaction(servo_id, PING, b"")
            return True
        except BusError:
            return False

    def read(self, servo_id, address, size):
        error, data = self._transaction(servo_id, READ, bytes([address, size]))
        if len(data) != size:
            raise BusError(f"servo {servo_id}: short read")
        return data, error

    def read_u8(self, servo_id, address):
        return self.read(servo_id, address, 1)[0][0]

    def read_u16(self, servo_id, address):
        return int.from_bytes(self.read(servo_id, address, 2)[0], "little")

    def write(self, servo_id, address, data):
        self._transaction(servo_id, WRITE, bytes([address]) + bytes(data))

    def write_u8(self, servo_id, address, value):
        self.write(servo_id, address, bytes([value]))

    def write_u16(self, servo_id, address, value):
        self.write(servo_id, address, int(value).to_bytes(2, "little"))

    def sync_write(self, address, payloads):
        """payloads: {servo_id: bytes}, all of the same length. No answer."""
        size = len(next(iter(payloads.values())))
        params = bytes([address, size])
        for servo_id, data in payloads.items():
            params += bytes([servo_id]) + bytes(data)
        with self.lock:
            self.serial.write(packet(BROADCAST, SYNC_WRITE, params))
