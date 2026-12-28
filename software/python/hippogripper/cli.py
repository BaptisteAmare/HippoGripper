"""Command line tool: `hippogripper --help`."""
import argparse
import os
import sys
import time

from . import geometry as geo
from . import registers as reg
from .bus import BusError, FeetechBus
from .gripper import STEPS_PER_DEG, TORQUE_CAP, Gripper, GripperConfig, GripperError


def build_parser():
    p = argparse.ArgumentParser(prog="hippogripper", description="HippoGripper: STS3215 adaptive gripper")
    p.add_argument("--config", default="gripper.json", help="calibration file (default: %(default)s)")
    p.add_argument("--port", help="serial port, e.g. /dev/ttyACM0 or COM3")
    p.add_argument("--fingers", choices=sorted(geo.FINGERS), help="override the mounted finger set")
    p.add_argument("--sim", action="store_true", help="run against a simulated gripper")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("scan", help="list the servo IDs that answer")
    s = sub.add_parser("set-id", help="change the ID of the ONE servo plugged in")
    s.add_argument("new_id", type=int, choices=range(1, 253), metavar="NEW_ID")
    s = sub.add_parser("center", help="move ONE unmounted servo to mid travel (2048)")
    s.add_argument("servo_id", type=int)
    sub.add_parser("protect", help="store the torque cap in both servos' EEPROM")
    s = sub.add_parser("calibrate", help="record the zero of both arms and check the direction")
    s.add_argument("--gap", type=float, default=0.0,
                   help="gap between the gripping faces while you hold the fingers, mm (0 = touching)")
    sub.add_parser("status", help="angles, width, voltage, temperature")
    s = sub.add_parser("open", help="open (fully, or to a width)")
    s.add_argument("--width", type=float)
    s = sub.add_parser("move", help="go to a width between the faces")
    s.add_argument("--width", type=float, required=True)
    s = sub.add_parser("grasp", help="close on a part and hold it")
    s.add_argument("--force", type=float, default=15.0, help="N per finger (default: %(default)s)")
    s.add_argument("--width", type=float, help="expected part width, mm")
    sub.add_parser("off", help="release the servos (a held part may fall)")
    sub.add_parser("tool-length", help="TCP distance from the robot flange")
    return p


def open_bus(args, config):
    if args.sim:
        from .sim import SimPort

        port = SimPort(fingers=config.fingers, ids=(config.left_id, config.right_id))
        return FeetechBus(serial_port=port)
    return FeetechBus(config.port)


def scan(bus):
    found = [i for i in range(1, 21) if bus.ping(i)]
    print("servos found:", found or "none")
    return found


def set_id(bus, new_id):
    found = scan(bus)
    if len(found) != 1:
        raise GripperError("plug exactly one servo into the board")
    old = found[0]
    bus.write_u8(old, reg.LOCK, 0)
    bus.write_u8(old, reg.ID, new_id)
    bus.write_u8(new_id, reg.LOCK, 1)
    print(f"servo {old} is now {new_id}. Label it.")


def center(bus, servo_id):
    input("The servo must NOT be mounted in the gripper. Press Enter to move it to 2048...")
    bus.write_u16(servo_id, reg.TORQUE_LIMIT, 200)
    bus.write_u16(servo_id, reg.GOAL_POSITION, reg.CENTER)
    bus.write_u8(servo_id, reg.TORQUE_ENABLE, 1)
    time.sleep(2)
    bus.write_u8(servo_id, reg.TORQUE_ENABLE, 0)
    print("done")


def protect(gripper):
    value = int(TORQUE_CAP * 1000)
    for servo_id in gripper.ids:
        gripper.bus.write_u8(servo_id, reg.LOCK, 0)
        try:
            gripper.bus.write_u16(servo_id, reg.MAX_TORQUE, value)
        finally:
            gripper.bus.write_u8(servo_id, reg.LOCK, 1)
        gripper.bus.write_u16(servo_id, reg.TORQUE_LIMIT, value)
        print(f"servo {servo_id}: maximum torque stored = {value / 10:.0f} %")


def calibrate(gripper, config, path, gap):
    bus = gripper.bus
    for servo_id in gripper.ids:
        if not bus.ping(servo_id):
            raise GripperError(f"servo {servo_id} does not answer")
    gripper.off()
    what = "so that the two pads just touch" if gap == 0 else f"to exactly {gap:g} mm between faces"
    input(f"Torque is off. Hold the fingers {what}, then press Enter...")
    angle = geo.angle_from_width(gap, gripper.fingers)
    left = gripper.read_servo(config.left_id).position
    right = gripper.read_servo(config.right_id).position
    for direction in (1, -1):
        zero_l = int(round(left - angle * STEPS_PER_DEG * direction))
        zero_r = int(round(right + angle * STEPS_PER_DEG * direction))
        config.zero_left, config.zero_right, config.direction = zero_l, zero_r, direction
        if max(abs(zero_l - reg.CENTER), abs(zero_r - reg.CENTER)) > 700:
            continue
        input("Keep your hands out of the fingers. Press Enter: the gripper should OPEN a little...")
        gripper.command_angle(angle + 8.0, torque=0.15)
        time.sleep(1.0)
        if input("Did it open? [y/N] ").strip().lower() == "y":
            gripper.off()
            config.save(path)
            print(f"saved {path}: zero_left={zero_l} zero_right={zero_r} direction={direction:+d}")
            return
        gripper.command_angle(angle, torque=0.15)
        time.sleep(1.0)
        gripper.off()
    raise GripperError("calibration failed: re-centre the servos (2048) and refit the horns")


def status(gripper):
    for name, servo_id in zip(("left", "right"), gripper.ids):
        s = gripper.read_servo(servo_id)
        print(f"{name} (id {servo_id}): pos {s.position}  load {s.load:+.0%}  {s.voltage:.1f} V  "
              f"{s.temperature} C  {s.current_a:.2f} A  error {s.error}")
    left, right = gripper.angles()
    print(f"arms {left:+.1f} / {right:+.1f} deg, width {gripper.width():.1f} mm ({gripper.fingers.name})")


def main(argv=None):
    args = build_parser().parse_args(argv)
    config = GripperConfig.load(args.config) if os.path.exists(args.config) else GripperConfig()
    if args.port:
        config.port = args.port
    if args.fingers:
        config.fingers = args.fingers
    try:
        if args.command == "tool-length":
            f = geo.FINGERS[config.fingers]
            for label, angle in (("closed", geo.ANGLE_LIMIT), ("arms vertical", 0.0)):
                print(f"{f.name}, {label}: {geo.tool_length(angle, f, config.camera):.1f} mm")
            return 0
        bus = open_bus(args, config)
        try:
            if args.command == "scan":
                scan(bus)
            elif args.command == "set-id":
                set_id(bus, args.new_id)
            elif args.command == "center":
                center(bus, args.servo_id)
            else:
                g = Gripper(bus, config)
                if args.command == "calibrate":
                    calibrate(g, config, args.config, args.gap)
                elif args.command == "protect":
                    protect(g)
                elif args.command == "off":
                    g.off()
                else:
                    g.connect()
                    if args.command == "status":
                        status(g)
                    elif args.command == "open":
                        g.open(args.width)
                        print(f"width {g.width():.1f} mm")
                    elif args.command == "move":
                        g.move_to_width(args.width)
                        print(f"width {g.width():.1f} mm")
                    elif args.command == "grasp":
                        r = g.grasp(args.force, args.width)
                        what = "part held" if r.object_detected else "nothing detected"
                        print(f"{what}: width {r.width_mm:.1f} mm, torque {r.torque_fraction:.0%}")
        finally:
            bus.close()
    except (GripperError, BusError, OSError) as exc:
        print("error:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
