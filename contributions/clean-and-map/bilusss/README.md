# Furnished apartments for coverage and clean-and-map tests (bilusss)

Ten real floor plans as Gazebo worlds, furnished by rules, each with the map a 2D-LiDAR robot would build of it and
a start pose in front of a dock. They answer the RFC's call for extra worlds with several rooms, other floor plans,
narrow passages, furniture and obstacles the LiDAR cannot see.

- **Worlds:** [worlds/sd](https://github.com/bilusss/oomwoo-health-kit/tree/b0d1984995fe/worlds/sd) in
  bilusss/oomwoo-health-kit. Its README says what is modelled and why, lists the ten flats and tells how they were
  picked.
- **Generator:** [bench/worldgen/sd2gz.py](https://github.com/bilusss/oomwoo-health-kit/tree/b0d1984995fe/bench/worldgen),
  same repo.
- **Floor plans:** Swiss Dwellings v3.0.0 by Archilyse AG, CC BY 4.0, https://zenodo.org/records/7788422. Changes:
  plans rotated to their main wall axis, inner doors open, entrance and balcony doors shut, walls rebuilt as boxes,
  furniture added.

## What is in them

- 45 to 101 m2, 5 to 9 rooms, 15 to 29 pieces each. Primitives only (no meshes).
- Heights that matter to a vacuum. The map is the section at the LiDAR plane (8.8 cm). Things under that plane but
  over the bumper are free on the map and solid to the robot: shower trays, bathroom scales, the discs under floor
  lamps and coat stands, office-chair base arms, shoes, toys. The robot drives under beds, sofas and cabinets on
  legs, and only their legs are on the map.
- Light things (shoes, toys, bags, bins, bowls) are free bodies with real masses, so the robot pushes them.
- Two variants per flat: `<name>_day2.world` is the same flat a day later (chairs and small things moved, some doors
  half shut), meant to run against the day-1 map. `<name>_tidy.world` has nothing loose on the floor and comes with
  its own map.

## Run one

In `makerspet/oomwoo:jazzy-dev` (this clone takes 12 MB; the full repo is much bigger):

```bash
git clone --filter=blob:none --sparse https://github.com/bilusss/oomwoo-health-kit
(cd oomwoo-health-kit && git sparse-checkout set worlds/sd && git checkout b0d1984995fe)
W=$PWD/oomwoo-health-kit/worlds/sd/sd_c75a7f14
bash /ros_ws/src/oomwoo-ros2-tools/deploy/run_coverage_regression.sh executor:=reactive \
    world:=$W/sd_c75a7f14.world map:=$W/sd_c75a7f14.yaml $(cat $W/spawn.args)
```

The script prints the coverage and exits 1 if the run misses the 90 % coverage or 80 % efficiency target, which in these
flats is the normal result today. The longest of our 40 runs took 2490 s of sim time. The image published on 2026-11-19
hangs after printing the result (makerspet/oomwoo-ros2-tools#12); newer ones exit.

## How `jazzy` 71a81fd does there

`coverage_regression.launch.py`, headless, one run per GitHub Actions runner. Per-run results:
[results/fullstack/base1](https://github.com/bilusss/oomwoo-health-kit/tree/b0d1984995fe/results/fullstack/base1).

| world, executor | runs | reached 90 % | coverage, median (range) | bumper contact, median | all 25 escapes used |
|---|---|---|---|---|---|
| ten flats, reactive | 20 | 7 | 0.67 (0.07-0.95) | 213 s | 19 |
| ten flats, nav2 | 20 | 7 | 0.77 (0.13-0.96) | 157 s | 20 |
| `living_room`, reactive | 4 | 3 | 0.91 (0.88-0.92) | 24 s | 0 |
| `living_room`, nav2 | 4 | 1 | 0.90 (0.89-0.91) | 31 s | 0 |

- 23 of the 40 runs in the flats end on the plateau rule: the robot is stuck and coverage no longer rises. The
  planner allows 25 escapes per run, and once they are gone it does not back out any more.
- Most of the contact time is at walls and dining sets, then sofas, desk chairs and floor lamps.
- Two flats are easy (4 of 4 runs reach 90 %); five were never cleaned to 90 %. `living_room` alone shows none of this.
- Runs vary a lot: 0.07 and 0.88 in the same flat with the same executor. Compare builds only within one batch, with 20
  runs per build or more.
