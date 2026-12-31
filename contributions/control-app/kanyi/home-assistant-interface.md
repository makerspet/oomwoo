# Home Assistant interface (design-first RFC draft)

Draft for the interface part of `sw-homeassistant` ([RFC_BACKLOG](../../../docs/RFC_BACKLOG.md), phase P2), which the maintainer asked for in [discussion #93](https://github.com/makerspet/oomwoo/discussions/93). It builds on [PR #95](https://github.com/makerspet/oomwoo/pull/95). Interface only, no code.

## Summary

- **One channel:** MQTT with Home Assistant's MQTT discovery. A stock Home Assistant then shows the robot as a standard `vacuum` device, with no custom integration. [Valetudo](https://valetudo.cloud/pages/integrations/home-assistant-integration/) connects the same way.
- **Four entities:** the vacuum, a battery sensor, a status sensor and an error sensor.
- **Three commands to start with:** start, pause and dock, as on the on-robot screen decided in #93. Stop is optional.
- **Rooms:** the robot publishes its rooms as segments with stable IDs, and Home Assistant's area cleaning does the rest.
- **How far this is checked:** the Home Assistant side was tested against Home Assistant 2026.12.4, with hand-written MQTT messages playing the robot. Statements marked "(tested)" were seen there. No OOMWOO code was run. Details are at the end.

Out of scope: the ROS 2 to MQTT bridge itself, the map, dashboards, REST, and the type of the robot-wide ROS status message. For the last one, this draft only says what Home Assistant needs.

## 1. States

Home Assistant's [MQTT vacuum](https://www.home-assistant.io/integrations/vacuum.mqtt/) accepts six states and ignores any other value (tested). "The prototype" below is bilusss's [`planner-pause-resume`](https://github.com/bilusss/oomwoo-ros2-tools/tree/planner-pause-resume) branch at `bc5d0c3`.

| Robot `state` | Published today by | Home Assistant state |
|---|---|---|
| `cleaning` | the prototype | `cleaning` |
| `recovering`: the robot frees itself after a bump or a wedge | the prototype | `cleaning` |
| `stopping`: after a pause or the end of a job, until Nav2 confirms its goal is over | the prototype | `cleaning` |
| `paused` | the prototype | `paused` |
| `waiting`, `done`, `cancelled` | the prototype | `idle`, or `docked` once the robot knows it is on the dock |
| `docked`; returning to the dock | nobody yet; xbattlax's mapping draft names a `/oomwoo/dock/state` topic | `docked`; `returning` |
| `error` | nobody yet | `error` |

- `recovering` and `stopping` have no Home Assistant state, so the vacuum shows `cleaning`. The status sensor (section 3) shows them, and Home Assistant's Activity panel lists each change (tested). That matters if `stopping` ever hangs.
- The prototype's status covers one coverage job. `docked`, `returning` and `error` come from other modules, so one node has to own the robot-wide state. This is the open decision "Robot-wide status/error message type and topic" in SOFTWARE_INTERFACES.

## 2. Commands

Commands arrive as text on one command topic. These are Home Assistant's default payloads (tested):

| Home Assistant action | Payload | Robot side | Status |
|---|---|---|---|
| `vacuum.start` (starts or resumes) | `start` | `~/start` while `waiting`, `~/resume` while `paused` | prototype |
| `vacuum.pause` | `pause` | `~/pause` | prototype |
| `vacuum.return_to_base` | `return_to_base` | return to dock (dock-cycle) | "docking behaviours not started" on the RFC board |
| `vacuum.stop` (optional) | `stop` | `~/cancel`, which ends the job | prototype |

- **Later,** as the robot gains them: `vacuum.locate` (no sound interface found), `vacuum.clean_spot` (spot mode is in the cleaning-jobs request), `vacuum.set_fan_speed` (`/oomwoo/cleaning/fan_pct` in xbattlax's mapping draft) and `vacuum.clean_area` (section 5).
- **The robot says what it can do.** The discovery message lists the supported commands in `supported_features`. Without it, Home Assistant assumes start, stop, return home and clean spot (tested).
- **Gap in the prototype:** a finished job is final ("End the job for good" in the code). After `done` or `cancelled`, `~/start` answers "nothing to start". Home Assistant must be able to start one job after another.

## 3. Sensors

Home Assistant's [vacuum entity reference](https://contributors.home-assistant.io/core/entities/vacuum/) asks for the battery as a separate sensor, and for errors or detailed status as separate sensors or an event. [Valetudo](https://valetudo.cloud/pages/integrations/mqtt/) has a battery and an error sensor, and Home Assistant's [Roborock integration](https://www.home-assistant.io/integrations/roborock/) has a "Status" and a "Vacuum error" sensor.

| Entity | Shows | Robot source |
|---|---|---|
| `sensor`, device class `battery` | charge in percent | `/battery_state` (Hardware Bridge Draft; the interface is an open decision) |
| `sensor` "status" | the robot's own `state`, with `reason_code`, `message`, `recoverable` and `source` as attributes | the status topic |
| `sensor` "error" | the `reason_code` while the state is `error`, otherwise `none` | the status topic |

- **`reason_code` is not only for errors.** The prototype uses nine codes, most of them for normal states, such as `WAITING_FOR_MAP`, `PAUSE_REQUESTED` and `SWEEP_COMPLETE`. So the error sensor shows a code only in the `error` state.
- **The code list must be published and stable.** The sensors announce their allowed values in the discovery message (`enum` sensors with `options`). A value outside that list is dropped with a warning and the old value stays (tested), so a missing code hides a new error. A code is never renamed or reused.
- **Starting list:** the prototype's codes and the SOFTWARE_INTERFACES examples (`BUMPER_STUCK`, `LOCALIZATION_LOST`, `LOW_BATTERY`). Proposed additions: `WHEEL_DROP` and `CLIFF`.

## 4. Topics and discovery

- **Discovery:** one device discovery message on `homeassistant/device/<id>/config` lists all four entities, with the mandatory `device` and `origin` blocks. `<id>` is a stable robot id, used in every `unique_id`. The robot sends the message on connect and whenever Home Assistant publishes `online` on `homeassistant/status`. After a Home Assistant restart the entities stay unavailable until it arrives (tested).
- **Topics** (a proposal), all under `oomwoo/<id>/`:

| Topic | Direction | Payload |
|---|---|---|
| `availability` | from robot | `online` or `offline`; `offline` is also the Last Will |
| `vacuum/state` | from robot | JSON: `state`, later `fan_speed` and `segments`; retained |
| `status` | from robot | JSON: `state`, `reason_code`, `message`, `recoverable`, `source`; retained |
| `battery` | from robot | charge in percent; retained |
| `vacuum/command` | to robot | `start`, `pause`, others as they become available |
| `vacuum/clean_segments` | to robot | JSON list of segment ID strings |

- **Commands are never retained,** and the robot ignores a retained one, so an old `start` cannot launch a job after a reconnect. SOFTWARE_INTERFACES has the same rule: stale commands must not keep the robot moving.
- **Broker:** the user's own, on the local network, with username and password.

## 5. Rooms

Home Assistant cleans by area when three things are present (documented and tested):

1. The state payload has `segments`, a map of segment ID to name, for example `{"1": "Kitchen", "2": "Living room"}`.
2. The discovery message has a `clean_segments_command_topic`. Home Assistant publishes a JSON list of segment IDs there, for example `["1","2"]`.
3. The vacuum entity has a `unique_id`.

The user maps the segments to Home Assistant areas once, in the entity settings. After that, [`vacuum.clean_area`](https://www.home-assistant.io/integrations/vacuum/) takes areas. Home Assistant stores the mapping by segment ID.

What this asks of cleaning-jobs. Discussion #93 decided that stable room IDs become one of its acceptance criteria; its README does not list this yet:

- **Stable IDs.** An ID keeps meaning the same room across map updates and restores, and is never reused. After a split one part keeps it; after a merge one ID survives. After a renumber, Home Assistant keeps sending the old ID, with no error (tested).
- **Unknown IDs are rejected** by the robot, for the same reason.
- **IDs are unique across all maps,** because `segments` is one flat map.
- **Names change only when the user renames a room.** A rename with the same ID raises a repair ("Vacuum segments have changed") that asks the user to check the mapping, although cleaning keeps working (tested).
- **No `segments` until rooms exist.** When they first appear, the robot sends them together with a state change: area cleaning shows up only after the next change of the vacuum state (tested).

## 6. Without Home Assistant

- MQTT is one more client of the robot's job interface, next to the on-robot screen and the app. Nothing on the robot waits for the broker or for Home Assistant: local control, local schedules, docking and safety keep working.
- On reconnect the robot publishes availability, discovery and state again. If the robot drops off, the broker publishes `offline` and Home Assistant shows the entities as unavailable (tested).

## 7. Open questions

1. Which node publishes the robot-wide `state`, and in which form: JSON like the prototype's `~/status` and the `/oomwoo/status` topic in xbattlax's mapping draft, or a standard diagnostic message?
2. Is `stop` needed next to pause and dock? Until docking exists, `~/cancel` is the only way to end a job early.
3. What should happen if `stopping` hangs: an `error` after a timeout?
4. Where does the `reason_code` list live? SOFTWARE_INTERFACES.md seems the natural place; it is maintainer-owned.
5. The backlog entry reads "MQTT / HA entity, map, control". The map is not needed for the first tests but will matter later. Part of this RFC, or a follow-up?

## 8. Proposed acceptance criteria

- A stock Home Assistant with an MQTT broker discovers the robot as one device: a `vacuum` entity plus battery, status and error sensors.
- Every robot state maps to one of the six states, `supported_features` lists only implemented commands, and a second job can be started without restarting anything.
- The `reason_code` list is published and stable.
- With the broker or Home Assistant down, local control, schedules, docking and safety keep working.
- Shown in simulation against a real Home Assistant instance, with versions noted. The test below covers the Home Assistant side only.

## Test record

29 Dec 2026: Home Assistant 2026.12.4 and Mosquitto 2 in two throwaway containers. Hand-written MQTT messages that follow sections 1 to 5 played the robot.

- **Worked as described:** discovery of the device with its four entities; the six states; the payloads of start, pause, stop and return to dock; the default feature set; both sensors; the Activity panel; availability; rediscovery after a Home Assistant restart; area mapping, and area cleaning, which published `["1","2"]`.
- **Worth knowing:** a renumbered segment, a value outside the announced list, and the first appearance of segments. Sections 3 and 5 say what happened.
- **Not covered:** any code on the robot side, and a vacuum that does not offer stop.

## Sources

Read on 29 Dec 2026:

- **Home Assistant:** the documentation at version 2026.12.4 (MQTT, MQTT vacuum, MQTT sensor, MQTT event, vacuum, Activity, Roborock), the developer reference for the vacuum entity, and the MQTT vacuum source on the `master` branch.
- **This repo:** [SOFTWARE_INTERFACES.md](../../../docs/SOFTWARE_INTERFACES.md), the [RFC board](../../README.md), the cleaning-jobs, dock-cycle and io-pcb READMEs, and xbattlax's `ros2_mapping.md` draft.
- **The prototype:** the README and the planner node of the `planner-pause-resume` branch at `bc5d0c3`.
- **Valetudo:** its Home Assistant and MQTT pages.

*AI disclosure: drafted and tested with Claude; I reviewed it.*
