"""STS/SMS memory table (subset). Values are little-endian."""
ID = 5
MAX_TORQUE = 16          # EEPROM, 0..1000 (0.1 %), copied to TORQUE_LIMIT at power-on
MODE = 33                # 0 = position
TORQUE_ENABLE = 40
ACCELERATION = 41        # start of the 7-byte block: acc, position, time, speed
GOAL_POSITION = 42
TORQUE_LIMIT = 48        # RAM, 0..1000
LOCK = 55                # 0 = EEPROM writable
PRESENT_POSITION = 56    # start of the status block, up to PRESENT_CURRENT
PRESENT_SPEED = 58
PRESENT_LOAD = 60
PRESENT_VOLTAGE = 62     # 0.1 V
PRESENT_TEMPERATURE = 63 # deg C
MOVING = 66
PRESENT_CURRENT = 69     # 6.5 mA

STEPS_PER_REV = 4096
CENTER = 2048
