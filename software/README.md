# Software

## Python driver and CLI (`python/`)

```bash
cd software/python
pip install -e ".[test]"
pytest            # runs against a simulated servo bus
```

First start, **hands out of the gripper**:

```bash
hippogripper set-id 1          # one servo connected at a time: 1 = left
hippogripper set-id 2          # 2 = right
hippogripper scan
hippogripper calibrate --gap 40    # hold the fingers on a known 40 mm gap (0 = touching)
hippogripper protect           # stores the torque cap in the servos
hippogripper status
hippogripper open
hippogripper move --width 50   # gap in mm
hippogripper grasp --force 15
hippogripper off
```

CLI widths are in millimetres (the ROS action uses metres). Global options go before the command: `--port`, `--config gripper.json`, `--fingers wide|slim75|slim|slim100`, `--sim`. Run `hippogripper -h` and `hippogripper <command> -h` for the exact arguments.

```python
# python examples/pick_cycle.py --sim
```

Protections in code: torque capped at 35 % and written back before each move, goal set to the present position before torque is enabled, torque off if the two arms disagree by more than 4 degrees, error above 65 C, travel limited to the calibrated range.

## ROS 2 (`ros2/hippogripper_ros/`)

Targets Humble. **Not tested on a real ROS 2 installation.**

```bash
pip install ./software/python
# copy or link ros2/hippogripper_ros into your workspace src/
colcon build --packages-select hippogripper_ros
ros2 launch hippogripper_ros gripper.launch.py
```

- Action `~/gripper_cmd` (`control_msgs/GripperCommand`): `position` is the finger gap in metres, `max_effort` the force in N per finger (an upper bound).
- Joint state publisher and a `~/release` (`std_srvs/Trigger`) service.
- Parameters: `config/gripper.yaml`. Fill in the maintainer in `package.xml`.
