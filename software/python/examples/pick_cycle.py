"""Open, grasp, check, release. Robot motion is left to you.

    python pick_cycle.py --sim
"""
import sys

from hippogripper import FeetechBus, Gripper, GripperConfig
from hippogripper.sim import SimPort

config = GripperConfig()
if "--sim" in sys.argv:
    bus = FeetechBus(serial_port=SimPort(object_width=40.0))
else:
    bus = FeetechBus(config.port)

gripper = Gripper(bus, config)
gripper.connect()
gripper.open(width_mm=55)
# ... move the robot to the part here ...
result = gripper.grasp(force_n=15, expected_width_mm=40)
print(result)
if result.object_detected:
    # ... move the robot to the drop position here ...
    gripper.open(width_mm=55)
bus.close()
