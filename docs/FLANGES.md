# Flange versions

The base flange (`base_flange`) is the same in both versions. The camera version adds one part between the robot and the base.

![Standard (left) and camera (right)](img/flange_versions.png)

## A. Standard flange (no camera)

- Parts: `base_flange`, `centring_ring` (glued under the base).
- 4 x M6 x 20 socket head screws (ISO 4762) with 18 mm washers, 4 Nm, crosswise.
- 1 x dowel pin ISO 2338 6 m6 x 12.

## B. Camera flange (ZED 2i)

- Extra parts: `camera_flange_adapter`, `camera_cradle`.
- 4 x M6 x 30 screws with 18 mm washers, 4 Nm, crosswise.
- 1 x dowel pin ISO 2338 6 m6 x 20.
- Camera: Stereolabs ZED 2i with the **2.1 mm** lens, and its screw-lock USB-C cable.
- Camera tilt: 28, 36 or 44 degrees. 36 frames the finger tips.

![With camera](img/with_camera.png)

> [!CAUTION]
> **Never fit M6 x 30 screws without the adapter plate**: they would bottom out in the robot flange. Never use longer than M6 x 20 without it.

## What changes on the robot

| | Standard | Camera |
|---|---|---|
| Payload to enter | 1.12 kg | 1.65 kg + cable |
| Centre of gravity | near the flange axis | shifted about 26 mm toward the camera |
| Tool length | see [FINGERS](FINGERS.md) | add 10.5 mm |

## Camera limits

- Finger tips are 166 to 189 mm from the camera, but ZED 2i depth starts at 300 mm. Use depth while approaching (about 13 to 17 cm beyond the tips), then drive to the stored position. At the tips you get image only.
- The 4 mm lens starts measuring depth at 1.5 m and is not suited.
- Do a hand-eye calibration before trusting distances, and again after any knock.
- Turn the last three robot axes slowly, cable connected, to check the camera and plug clear the wrist. Limit axis 3 if needed.
- The front cover cannot come off while the camera cradle is fitted.
