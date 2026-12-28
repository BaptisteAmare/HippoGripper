# HippoGripper

HippoGripper is a 3D-printed, parallel-jaw gripper for Universal Robots UR5-class arms, driven by two Feetech STS3215 servos. No CNC or milling needed: printed parts, standard screws, brass heat-set inserts.

![HippoGripper](docs/img/hero.png)

> [!WARNING]
> **Prototype. Not a certified product and not validated on hardware by its authors.** Strength figures are simulation estimates. The gripper can pinch fingers and drop parts. Read [SAFETY](docs/SAFETY.md) and have a qualified person review the design before use.

## Highlights

| | |
|---|---|
| Stroke | 100 mm, fingers stay parallel |
| Grip force | about 23-29 N per finger at the 35 % torque cap (hand calculation) |
| Advised payload | 1 kg with wide fingers (1.5 kg handled gently), 300 g with slim fingers |
| Mass | about 1.12 kg; 1.65 kg with the ZED 2i option and its cable extra |
| Body | 132 x 90 mm, about 182 mm over the open arms |
| Electronics | Waveshare Bus Servo Adapter (A), USB, separate 12 V supply |
| Printer used for layout | Elegoo Centauri Carbon 2 (256 x 256 x 256 mm) |

![Closed and open](docs/img/open_closed.png)
![Motion](docs/img/motion.gif)

## Two flange versions

| | **Standard flange** | **Camera flange** (ZED 2i) |
|---|---|---|
| Stack on the robot | base flange | adapter plate (10.5 mm) + base flange |
| Robot screws | 4 x M6 x **20** | 4 x M6 x **30** |
| Dowel pin, 6 mm | x 12 | x 20 |
| Tool length | reference | + 10.5 mm |

![Flange versions](docs/img/flange_versions.png)

Details: [docs/FLANGES.md](docs/FLANGES.md).

## Interchangeable fingers

One M3 screw per finger. Wide fingers with TPU pads, slim fingers in three lengths, and a blank finger to design your own.

![Finger family](docs/img/fingers.png)

Details: [docs/FINGERS.md](docs/FINGERS.md).

## Exploded view

![Exploded view](docs/img/exploded.png)

## Build it

1. [Bill of materials](docs/BOM.md)
2. [Print guide](docs/PRINTING.md): start with the insert test coupon
3. [Assembly guide](docs/ASSEMBLY.md), with a picture per step
4. [Wiring](docs/WIRING.md)
5. [Safety](docs/SAFETY.md)
6. [Software](software/README.md)

## Repository layout

```
cad/step/      one STEP per printed part, plus full assemblies
cad/stl/       the same parts, already laid on their print face
cad/3mf/       print plates with walls, infill and supports set
cad/fingers/   finger length variants (STEP and 3MF)
docs/          guides and pictures
software/      Python driver + CLI, ROS 2 Humble action server
```

## Quick start (no hardware needed)

```bash
cd software/python
pip install -e ".[test]"
pytest
hippogripper --sim status
hippogripper --sim grasp --force 15
```

## Status and known limits

- Never built as a whole yet, as far as this repository records: measure and test-fit as you go.
- Board connector positions were measured on two photos (about 0.5 mm). Check them before printing the servo cradle and board tray.
- A 150 N knock on the tip of a slim finger gives a simulated safety factor of 1.83, below the target of 2.
- Wrist and tool-connector clearance, and ZED USB plug length, are not confirmed.
- The ROS 2 node has not been run on a real ROS installation.

## License

MIT, see [LICENSE](LICENSE).
