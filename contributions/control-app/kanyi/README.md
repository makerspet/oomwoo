# Control app: prioritised feature set (MVP / v1 / later)

Design-track contribution for the [control-app RFC](../README.md), step 1: prioritise the feature set.

- **Status:** the grouping follows the maintainer's answers in [discussion #93](https://github.com/makerspet/oomwoo/discussions/93) of 28 Dec 2026. They are listed at the end of this file.
- **Source list:** alfatreze's [Feature Ideation board](https://app.notion.com/p/Feature-Ideation-d5cd9e5c8eb840768ad98e989bbf7b70), snapshot of 21 Dec 2026. Item names are kept as they are on the board, and the section numbers are the board's.
- **Completeness:** every board item is in exactly one group. Where an item is split, the note says so.
- **Checked against** (22 Dec 2026): [SOFTWARE_INTERFACES.md](../../../docs/SOFTWARE_INTERFACES.md), [ARCHITECTURE.md](../../../docs/ARCHITECTURE.md), [RFC_BACKLOG.md](../../../docs/RFC_BACKLOG.md), the [RFC board](../../README.md), and the READMEs of cleaning-jobs, dock-cycle, recovery-safety, nav-localize, clean-and-map, health-monitor, io-pcb and mcu-io-firmware, plus xbattlax's `ros2_mapping.md` draft. Docs only, not the code.
- **Not covered yet:** MVP user flows and wireframes, the design system. User research is limited to the HN thread.
- **AI disclosure:** the sorting and the cross-check were done with Claude. I reviewed the result; the priorities are mine, adjusted to the decisions in #93.

## Groups

| Group | Meaning |
|---|---|
| **MVP** | The control surface named in the control-app README, for the basic build (vacuum only, charging dock): start / stop / pause a clean, live map, robot status, teleop, no-go zones and virtual walls, basic scheduling. Local-first. Plus a minimal on-robot screen. |
| **v1** | First rooms, resume after charge and find robot. Then Home Assistant and MQTT, maintenance, notifications, room editing, the full build (mop) and comfort features. |
| **later** | Extensions, AI, several robots, features that need new hardware, and nice-to-haves. |

## Markers

- **(HA)**: can be done in Home Assistant, so the app does not have to build it.
- **(full)**: only makes sense on the full build (mop or auto-empty dock).
- **(!)**: depends on a robot capability or interface that does not exist yet.

## MVP

Scope as decided in #93: the README's control surface plus a minimal on-robot screen. What I had proposed beyond that is now in v1.

**1. Home Dashboard**
- The four landing-page questions (Is my robot OK? / What is it doing? / How do I start cleaning? / Is there anything requiring my attention?): kept as the design principle
- Status: Current robot state, Battery, Charging status, Dock status
- Primary actions: Start, Pause, Resume, Return to Dock, Stop
- Quick Actions: Clean Entire House
- Live widgets: Remaining battery, Robot position

**2. Maps & Navigation**
- Live Map: Live robot location, Live cleaning path, Dock location, Obstacles
- Virtual Areas: No-Go Zones, Virtual Walls

**4. Schedules & Routines**
- Traditional schedules: Daily, Weekly
- Trigger sources: Time

**5. Robot Control**
- Live controls: Pause, Resume, Dock
- Manual mode: Joystick, D-pad (one of the two is enough)

**8. Notifications**
- Errors: Stuck, Wheel lifted, Cliff sensor
  - these are the "stuck / needs-attention" part of the README's robot status
  - Wheel lifted and Cliff sensor: `/oomwoo/io/wheel_drop` and `/oomwoo/io/cliff` are in the Hardware Bridge Draft

**9. Smart Home**
- REST: only what the app itself needs to reach the robot (the complete API is v1)

**13. Open-Source Features**
- Local-first: Everything works WITHOUT Internet, Cloud optional

**Cross-cutting capabilities**
- Offline-first
- Cloud optional
- Performance: at a basic level
- Privacy: no telemetry by default

**Not on the board**
- A minimal on-robot screen: Clean / Pause / Dock and the robot's state (decided in #93)

## v1

**First in v1, as decided in #93**
- Rooms (!): Room Clean (1. Quick Actions); Tap room, Multi-room (2. Target Cleaning); Current room (1. Status and 2. Live Map); Rename rooms (2. Editing)
  - (!): `/map` is an occupancy grid, and SOFTWARE_INTERFACES has no room concept yet; rooms are in the cleaning-jobs request
- Resume after charge (!) (12. Behavior)
  - (!): needs battery state, docking, coverage memory and the job API
- Find robot (!) (5. Navigation)
  - (!): speaker and amp are among the kept blocks in the io-pcb README; I found no software interface

**The rest of v1, by board section.** The other room items below carry (!) for the same reason.

**1. Home Dashboard**
- Status: WiFi signal, Maintenance alerts, ETA until completion, Firmware updates available
- Quick Actions: Spot Clean, Clean Last Rooms, Zone Clean, Favorite Cleaning
- Live widgets: Cleaning progress (!), Area cleaned (!), Duration, Remaining area
  - (!): needs coverage progress as a public topic

**2. Maps & Navigation**
- Live Map: Cleaning progress (!), Carpet
- Multi-floor: Multiple maps, Manual floor selection
- Editing: Merge, Split, Rotate map, Move dock, Crop map, Restore map versions
  - Merge, Split and Restore map versions need stable room IDs, see the Home Assistant section
- Virtual Areas: No-Mop Zones (full), Temporary barriers, Carpet zones
- Target Cleaning: Spot cleaning, Draw rectangle, Saved areas

**3. Cleaning Engine**
- Cleaning Recipes as a concept (instead of "Modes")
- Recipe parameters: Vacuum power (first as one global setting, then per recipe), Water flow (full), Passes, Edge cleaning, Carpet behavior
- Example recipes (Bedroom, Kitchen, Living Room)
- Users should be able to save unlimited recipes

**4. Schedules & Routines**
- Traditional schedules: Monthly
- Trigger sources: Home Assistant
- Trigger sources (HA): Calendar, Presence, Sensors, Door, Motion, Appliance finished
- Advanced conditions: Battery above X, Charging, Quiet hours
- Advanced conditions (HA): Nobody home, Weather, Electricity price, Solar production

**5. Robot Control**
- Navigation: Go to point

**6. Cleaning History**
- Session data: Date, Duration, Area, Battery used, Rooms, Recipe, Errors
- Statistics: Total hours, Total distance, Total area

**7. Maintenance**
- Consumables: Main brush, Side brush, Filter, Mop (full), Water tank (full)
- Diagnostics: Remaining lifespan, Cleaning instructions, Replacement guides, Video tutorials / Youtube links

**8. Notifications**
- Cleaning: Started, Finished, Paused
- Errors: Bin full (!), Water empty (full)
  - Bin full (!): the dust-bin state interface is an open decision in SOFTWARE_INTERFACES
- Maintenance: Brush replacement, Filter cleaning, Firmware updates
- Automation: Routine skipped, Schedule postponed

**9. Smart Home**
- Home Assistant expose: Robot, Battery, Map, Sensors, Maintenance, Events, Rooms (!), Current room, Diagnostics, Favorite routines
- MQTT: Publish, Subscribe, Discovery
- REST: Complete API
  - the interface for Home Assistant and MQTT is designed first, as its own RFC (decided in #93); the build is `sw-homeassistant`, phase P2 in the RFC backlog

**11. Users & Permissions**
- Household roles: Owner (first as a single local account with a password), Admin, Member, Guest
- Permissions: View only, Operate

**12. Robot Settings**
- General: Nickname, Volume, Language
- Behavior: Carpet boost, Obstacle avoidance, Edge cleaning, Child lock, Quiet mode
- Connectivity: WiFi, Home Assistant, MQTT

**13. Open-Source Features**
- Data ownership: Logs (exportable for bug reports), Export, Maps, History, Configuration, Import everything
- Developer Mode: Live logs, ROS topics, Shell access (these three are available today through the ROS 2 tools and SSH), Sensor dashboard, Lidar, IMU, Wheel encoders, Current, Voltage, CPU, RAM, Temperature, Motor RPM, Battery health, Firmware flashing, Recovery mode, OTA rollback

**14. AI Features**
- Obstacle intelligence: Automatically recommend no-go zones (!), as a simple rule: suggest a zone where the robot got stuck repeatedly
  - (!): needs the stuck status with a position, and no-go zone storage; the coverage planner already marks escaped pockets as no-go (recovery-safety README)

**15. Ecosystem**
- Community: Issue reporting

**Cross-cutting capabilities**
- Accessibility
- Security: local authentication, secure pairing, signed firmware, granular permissions
- Privacy: data export/delete
- Backup & Restore
- Internationalization

**Differentiators**
- Cleaning Recipes
- Live Sensor Explorer
- Extensible Platform: the MQTT and REST parts

## later

**1. Home Dashboard**
- Status: Bluetooth signal

**2. Maps & Navigation**
- Live Map: Furniture, Floor material
- Multi-floor: Auto floor detection, Multiple homes
- Virtual Areas: High traffic areas
- Target Cleaning: Draw polygon

**3. Cleaning Engine**
- Recipe parameters: Speed, Pattern

**5. Robot Control**
- Manual mode: Camera view, Spotlight (!)
  - Camera view: an optional front obstacle camera is in the Hardware Bridge Draft (`/camera/obstacle/image_raw`)
  - Spotlight (!): a torch LED is on the front sensor boards (project update of 25 Nov 2026); I found no software interface for it
- Navigation: Patrol, Follow path

**6. Cleaning History**
- Session data: Map replay, Photos (future AI)
- Statistics: Energy usage, Dirt estimation, Trends

**7. Maintenance**
- Consumables: Dust bag (full, auto-empty dock)
- Diagnostics: Purchase links
- Dock (full): Self-empty status, Self-clean status, Water refill, Drying

**9. Smart Home**
- Matter: Native support
- Home Assistant expose: Scripts, Automation entities
- Webhooks: Trigger cleaning, Receive events
- Node-RED: Native nodes (MQTT in v1 covers most of this)

**10. Multi-Device**
- Examples: Upstairs robot, Downstairs robot, Garage robot, Outdoor robot
- Coordination: Avoid collisions, Shared schedules, Task allocation

**11. Users & Permissions**
- Household roles: Children
- Permissions: Schedules, Firmware, Developer Mode

**12. Robot Settings**
- General: Avatar, Voice, LED brightness
- Behavior: Battery charging limits
- Connectivity: Bluetooth, Matter, Cloud

**13. Open-Source Features**
- Data ownership: Telemetry
- Plugin system: Cleaning plugins, Navigation plugins, Map overlays, Automation plugins, AI plugins, Community marketplace
- Developer Mode: MQTT monitor, API explorer, Simulation mode

**14. AI Features**
- Cleaning intelligence: Suggest schedules, Suggest stronger suction, Detect dirtier rooms, Recommend maintenance, Detect battery degradation, Optimize routes
- Obstacle intelligence: Recognize shoes, cables, pet bowls, pet waste, laundry

**15. Ecosystem**
- Extensions: Plugins, Themes, Widgets, Automation templates, Cleaning recipes, Map themes, Voice packs
- Community: Share recipes, Share plugins, Firmware builds, Telemetry opt-in, Hardware modules, 3D printable accessories, Community-created sensors

**Differentiators**
- Automation Builder (HA): Home Assistant already does this
- Map Versioning: branching, compare and annotate (plain restore is v1)
- Task Queue & Priorities (resume after charge is at the top of v1)
- Simulation Mode
- Extensible Platform: plugins, scripting, webhooks

## What the MVP needs from the robot

The control-app README's grounding rule says the app can only do what the robot exposes, so here is the MVP seen from the robot side.

Available today in simulation: live map (`/map`), robot pose (`/tf`, `/odom`), obstacles (costmaps), teleop (`/cmd_vel`). Whole-floor coverage also runs in simulation, started from a script. My own runs of the coverage regression: test_room 0.97 on two machines; living_room 0.86 to 0.88 in four runs, none reached 0.90, which matches [oomwoo-ros2-tools#6](https://github.com/makerspet/oomwoo-ros2-tools/issues/6).

By the grounding rule, only these are anchored to a real capability today. The other MVP items wait for these interfaces:

| The app needs | Where it stands, per the docs | MVP items it unlocks |
|---|---|---|
| Job commands: start, pause, resume, cancel | The job API is an open decision in SOFTWARE_INTERFACES. In #93 a prototype with these four services for `coverage_planner` was offered, and the maintainer asked for a PR. | start, pause, resume, stop, whole home, schedules, the on-robot screen |
| One status and error topic | Open decision for the robot-wide topic. Fields are already proposed: `state`, `reason_code`, `message`, `recoverable`, `source`. The prototype in #93 publishes them for the coverage job. | robot state; stuck, wheel lifted and cliff |
| Battery and dock state | `/battery_state` is in the Hardware Bridge Draft; the interface is an open decision. dock-cycle: "docking behaviours not started". | battery, charging, dock status, return to dock |
| No-go zones: storage and editing | Coverage runs in simulation already honour keepout zones (project update of 4 Dec 2026). Storing and editing them is in the cleaning-jobs request. | no-go zones, virtual walls |

What the first v1 items need:

| Item | Where it stands, per the docs |
|---|---|
| Rooms | In the cleaning-jobs request. Discussion #58 reports a ROSE2 port in progress (last update 23 Aug 2026). |
| Resume after charge | The longest chain: battery state, docking, coverage memory and the job API all have to exist first. The pause and resume services from #93 are one piece of it. |
| Find robot | Speaker and amp are among the kept blocks in the io-pcb README. I found no software interface to play a sound. |
| Home Assistant and MQTT | Planned: `sw-homeassistant` in RFC_BACKLOG, phase P2 ("MQTT / HA entity, map, control"). Its interface part starts as a design-first RFC (#93). |
| Cleaning progress, area cleaned | The board lists a coverage meter under clean-and-map, as a test tool. There is no public topic. |
| Vacuum power | `/oomwoo/cleaning/fan_pct` in xbattlax's mapping draft. |

## Home Assistant view

Input for the design-first RFC of the `sw-homeassistant` interface, which #93 agreed to start.

1. **One integration channel to start with: MQTT with Home Assistant discovery**, as Valetudo does. This matches the backlog entry ("MQTT / HA entity, map, control") and covers Home Assistant and Node-RED in one go.
2. **Map the robot onto Home Assistant's standard `vacuum` entity** ([entity reference](https://contributors.home-assistant.io/core/entities/vacuum/)). A first pass:

   | Home Assistant `vacuum` | OOMWOO today |
   |---|---|
   | activity: cleaning, docked, idle, paused, returning, error | the prototype in #93 publishes `waiting`, `cleaning`, `recovering`, `stopping`, `paused`, `done` and `cancelled` for the coverage job; `docked` and `returning` have no source yet (dock-cycle) |
   | start, pause, stop | the four job services of the prototype in #93 |
   | return_to_base | dock-cycle, docking not started |
   | clean_spot | cleaning-jobs spot mode, not started |
   | clean_area (Home Assistant areas mapped to the robot's segments by id) | rooms: in the cleaning-jobs request, in progress in discussion #58 |
   | locate | no sound interface yet |
   | set_fan_speed | `/oomwoo/cleaning/fan_pct`, draft |
   | battery: a separate sensor entity | `/battery_state`, draft |
   | errors: a separate sensor or event | `reason_code`, proposed |

3. **Stable room IDs.** With `clean_area`, the user maps Home Assistant areas to the robot's segments once, and Home Assistant stores that mapping by segment id. When the robot's segments change, the integration is expected to raise a repair that asks the user to redo the mapping. So if a map update, merge, split or restore renumbers the rooms, cleaning by area stops working until the mapping is redone. Decided in #93: stable room IDs become an acceptance criterion of cleaning-jobs.
4. **Machine-readable error codes.** SOFTWARE_INTERFACES already proposes `reason_code` (`BUMPER_STUCK`, `LOCALIZATION_LOST`, `LOW_BATTERY`). If that list is published and kept stable, Home Assistant can translate it and automate on it.
5. **Don't rebuild Home Assistant in the app.** On the robot, time-based schedules and quiet hours are enough. Presence, weather, electricity price, solar and calendar conditions already exist in Home Assistant.
6. **Say what works without Home Assistant.** Start and stop from the local UI, schedules and docking should not depend on it.
7. **Local authentication** for MQTT and REST.

## User pain: the HN thread

I went through the [HN thread](https://news.ycombinator.com/item?id=48755005) (96 comments, July 2026). Most of it is about AI-written docs, parts cost and repairability; only part of it bears on the control app.

- **Local and cloud-free is the strongest app-related theme** (about eight commenters): distrust of cameras and vendor clouds, one robot made useless by a cloud shutdown, one person who still uses a manual vacuum for privacy reasons. This supports local-first, no cloud and no telemetry in the MVP.
- **Valetudo comes up repeatedly.** Two commenters asked whether OOMWOO will run or use it, and one suggested using it as the UI.
- **Getting stuck and tangled** is the most common complaint about how current robots behave, including a robot that repeats the same mistake in the same place. This supports the stuck status in the MVP, and it is why recommending no-go zones is in v1 as a simple rule.
- **Repair and long service life** is one of the most discussed topics: people replace batteries, wheel motors and LiDAR motors themselves. This supports the consumable counters and the replacement guides in v1.
- **Custom cleaning logic for carpets** (where to enter a carpet, finish it before leaving) supports carpet behaviour in v1.
- **One UI complaint:** a confusing unit for the total cleaned area in a vendor app. Statistics need plain units.

The thread does not cover rooms, scheduling, resume after charge, find robot or notifications.

I could not find the Facebook threads the README points to. The project's Facebook page has no discussion, and a search found one post with 19 comments, none of them about the app. The project's Discord has nothing on the app either.

I did not read the Reddit threads. The repo README's own summary of the user requirements collected there lists "never gets stuck", "Home Assistant integration" and "operates without cloud". The first and the last are covered by the MVP, and Home Assistant comes right after it.

## Proposed additions

These are not on the idea board.

| Where | Item |
|---|---|
| MVP | A minimal on-robot screen: Clean / Pause / Dock and the robot's state (decided in #93) |
| MVP | Machine-readable error codes together with human-readable text, for the stuck / needs-attention status |
| Home Assistant interface RFC | Mapping to Home Assistant's standard `vacuum` entity: activity states and commands |
| Home Assistant interface RFC | A statement of what works when Home Assistant is not running |
| cleaning-jobs | Stable room IDs that survive map updates, merges, splits and restores (acceptance criterion, decided in #93) |
| (HA) | Linking rooms to Home Assistant areas: Home Assistant does this through `clean_area` once the robot exposes its rooms as segments |

One note on the board's draft information architecture: "Home" appears twice with two different meanings (the landing page, and the household with robots, users and permissions).

## Decisions from discussion #93

The maintainer answered these on 28 Dec 2026, in [discussion #93](https://github.com/makerspet/oomwoo/discussions/93):

1. **MVP scope.** Keep the MVP to the README's surface. Rooms, resume after charge and find robot go to the top of v1, because rooms and resume after charge depend on cleaning-jobs and the MVP should not wait for that.
2. **Stable room IDs.** They should be an acceptance criterion of cleaning-jobs.
3. **Home Assistant.** The interface part of `sw-homeassistant` starts as a design-first RFC. The status fields of the prototype in #93 are the starting point for the entities.
4. **On-robot screen.** A minimal one (Clean / Pause / Dock and the robot's state) fits the MVP. Anything beyond that goes to v1.

## Open question

- In #93 the maintainer asked for a PR that adds a `~/status` topic (JSON with the five fields) to `coverage_planner`. Will the robot-wide status take the same form, or a standard diagnostics message?
