# Cables on the floor, found by the front camera (bilusss)

Repository: https://github.com/bilusss/oomwoo-floor-camera

A ROS 2 package that finds cables in the picture of the front camera and says where on the floor they lie, so that the robot can stay off
them. This is the case the two ToF sensors hardly see: a cable lying flat. It only detects, it never drives the robot.

## What's in the repo

- `floor_camera`: a small neural network (1.4 million weights) on the 640 x 480 picture, and its answer as a `PointCloud2` in
  `base_footprint`, 1 cm cells, once per picture, empty if there is no cable.
- `cable_memory`: collects the answers on the map, for a Nav2 costmap layer and for the coverage planner. A cable has to be seen more than
  once, and is dropped after the robot looked there again and found nothing.
- The generator of the training scenes (Blender, seen from the place of the camera in `oomwoo_one`), the training, and Gazebo rooms with
  cables on the floor.
- A page that runs the network in the browser, to try it with a photo of your own floor.

## Results in short

- Real photos of cables on floors, taken by others by hand: it finds 96 % of the cable, and 90 % of what it marks is cable (3 pixels
  tolerance, 35 photos that were never looked at while working on it). There are no photos from the height of a robot yet.
- Simulation, `test_room` with five cables on eight floors that the training never showed, and `living_room`: without the camera the wheels
  and the brush went over 67 % of the cable, with it over 2 %. It works in the dark with the two LEDs, too.
- The price is the floor beside the cables: the robot cleaned 91 % instead of 96 %.

## Not done yet

- No picture from the real camera. As soon as somebody has the module and the lens, a few pictures of a floor, with and without cables, would
  help most.
- Not timed on a Raspberry Pi. On a Ryzen 5 7500F it takes 33 ms per picture with two threads.
- Joints between tiles are sometimes taken for a cable from afar.
- The simulation runs use the coverage planner with two changes that are not merged yet: it takes a grid of places to stay off, and it drops a
  Nav2 goal that leads into one the robot has only just seen. Without the second one it was 4 %.
- Cables only. Socks, shoes and the rest stay with the ToF sensors.

Discussion: https://github.com/makerspet/oomwoo/discussions/54
