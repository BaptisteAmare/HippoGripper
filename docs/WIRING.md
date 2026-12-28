# Wiring

```mermaid
flowchart LR
    PSU["12 V supply, 6 A min"] --> F["5 A fuse"] --> J["Board 12 V jack<br/>5.5 x 2.1 mm, centre +"]
    PC["PC / Jetson"] -- USB-C --> B["Bus Servo Adapter (A)<br/>jumpers on B"]
    J --- B
    B -- 3-wire bus --> S1["STS3215 ID 1 (left)"]
    S1 --> S2["STS3215 ID 2 (right)"]
    PC -- USB 3 --> CAM["ZED 2i (optional)"]
```

- **Jumpers on B**: the board obeys USB.
- **Plugs:** right-angle 5.5 x 2.1 mm barrel plug (6 mm cable at most, at least 2 x 0.75 mm2), and a USB-C plug angled to the side, no more than 15 mm deep.
- **Do not power the servos from the UR tool connector**: it is too weak. Use a separate fused supply. At the 35 % cap both servos should draw about 2 A (estimate).
- Tie each cable to the slots at the bottom of the shell so a pull never reaches the board. Leave a loop at every robot joint.
- The camera goes to its own USB 3 port, separate from the servo board.
- Left and right are seen from the front (the side of the arm gears). `hippogripper calibrate` checks the direction; if the fingers answer the wrong way round, it corrects it.
