# Near-field obstacle detection (ToF) by noclipforge

Repository: https://github.com/noclipforge/oomwoo-near-field-tof

A detection-only near-field detector for the obstacle-avoidance module, using the two front VL53L7CX 8x8 ToF sensors.
It looks at the floor just ahead and reports CLEAR (nothing there), RAISED (low and flat, like a rug edge or a mat) or
OBSTACLE (something that stands up, like a sock or a shoe), with a distance. It never drives the robot: the planner is
meant to crawl on RAISED and stop on OBSTACLE.

## What's in the repo
- The detector (`zone_space.py`, profile `rc1`) in a ROS 2 package, with unit tests (`python -m pytest -q`).
- The Gazebo sensor model and test worlds.
- ESP32 logger firmware and tools for two VL53L7CX boards.
- Real recordings from a Neato with the sensors on a 3D-printed bracket at about 65 mm (the CAD puts them at about 66-69 mm).
- Results: rc1 against an earlier version, and a closed-loop "bounce room" test in simulation.

## Results in short
- Real robot (recordings replayed): 13 of 13 must-stop drives stop; the thin mat is crossed 16 of 16 (earlier version 0 of 16);
  0 false stops in 40 minutes on carpet.
- Simulation: in a cluttered room the robot ran into a standing item 2 times in 345 meetings (25 of 39 with the detector off),
  with no false stops in 722 m.

## Not done yet
- The ROS 2 node in the package still runs an older detector; wiring rc1 into it is the main step left.
- No live drive on a real robot yet; real surfaces are one carpet and two mats.
- Weak spots: a low 15 mm dome, and thresholds reached at full speed.

Discussion: https://github.com/makerspet/oomwoo/discussions/54
