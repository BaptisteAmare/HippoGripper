# Safety

This is an unvalidated prototype. Have a qualified person review it and do a risk assessment of the whole robot cell (ISO 10218, ISO/TS 15066) before use.

- **Pinch hazard.** Keep hands out whenever 12 V is connected. No warning is printed on the part: warn people nearby or label the robot.
- **Power loss drops parts.** Without 12 V only the spring and gearbox friction hold. Never let anyone stand under or reach beneath a load.
- **Torque cap 35 %.** The printed synchronising gears have a simulated margin of only about 1.3 at full servo stall. Store the cap in the servos (`hippogripper protect`); the software also sets and checks it before every move.
- **Heat.** Holding a part keeps the servos under load. Watch `hippogripper status`; stop at 55 C. If the shell is too hot to keep a hand on, lower the force or space the picks.
- **Robot settings.** Enter the real payload, centre of gravity and tool length. Use reduced speed and force for first runs.
- **Screws.** The plastic creeps: retighten the flange screws after a day, then weekly. M6 x 30 only with the camera plate.
- **Inspect** after the first hour, then weekly: cracks around screws, inserts and finger hooks, play in the pivots, a turning or raised insert (replace the part).
- **Spring.** Wear eye protection when fitting or removing it.
- **Solder iron and fumes** when fitting inserts: ventilate, do not touch the insert for two minutes.
