# Motion Witness

Almost everything a robot reports about its own motion comes from its own
computer: odometry, commanded velocities, joint states, bumper events. If
that computer is wrong, compromised or driven by a rogue agent, those
reports can say the robot stood still while it moved. After an incident, the
question is what the robot physically did, measured by something the robot's
computer does not control.

A **motion witness** answers it. The trusted unit (TAU) on the robot (for
example a PhyTAU) carries its own IMU, rigidly mounted to the chassis and read
by the TAU, not by the robot's computer. The TAU measures motion over short
windows and cross-checks it against what the robot reports or commands. The
robot's computer cannot read, alter or suppress the measurement; it can only
disagree with it, and the disagreement is what the witness records.

## Witness sources

The IMU is one **witness source**: something that observes the robot and that
the robot's computer cannot rewrite on its way to the TAU. From v0.0.10 the
`witness` block names its source in `sensor.type`:

| `sensor.type` | What it observes | Independent of |
|---|---|---|
| `imu` (or absent) | The TAU's own IMU, rigidly mounted to the chassis | Everything on the robot's computer |
| `controller_record` | What the motor controller read from the hardware and wrote to it each control cycle (e.g. a ros2_control controller), sent to the TAU over its own authenticated channel rather than the robot's middleware | Middleware and the nodes that publish telemetry; not the controller's own process or the hardware drivers |
| `fieldbus` | Frames on the robot's motor bus (e.g. CANopen), observed passively by the TAU | Everything on the robot's computer, including drivers |

`sensor.source` names the instance (the controller's name, the bus
interface). A source that streams to the TAU, such as a controller record, can
also fail as a stream: frames that do not verify, records that never arrive,
or silence. Those are witness events too (`record_integrity`, `record_gap`,
`source_silent`), because an attacker who cannot forge the witness may try to
remove it.

## Event type

| `event_type` (schema) | Spec form | Meaning |
|---|---|---|
| `security_motion_witness` | `security.motion_witness` | What a witness source measured over a window, how it compares with what the robot reported, or the state of the source's own stream. Carries a `witness` block whose `kind` says which. |

These events SHOULD be signed by the TAU
(see [Provenance Metadata](./provenance.md)); a witness signed by the robot's
computer witnesses nothing.

## The `witness` block

| Field | Type | Meaning |
|---|---|---|
| `kind` | string (required) | What the event records; see below. |
| `window` | object (required) | `start` and `end` (date-time, both required): the span the measurement covers. |
| `sensor` | object | The witness source: `type` (`imu`, `controller_record`, `fieldbus`; absent means `imu`), `source` (which instance), `model`, `rate_hz`, `range_g`, `frame`. |
| `measured` | object | What the witness source measured: `yaw_rate_rps`, `accel_mean_mps2`, `accel_peak_mps2`, `vibration_rms_mps2`, `stationary`, `tilt_deg`; for joint-level sources, `joint` and `position_rad`. |
| `reported` | object | What the robot's computer reported or commanded: `source` (e.g. `/odom`, `/cmd_vel`, `/joint_states`), `yaw_rate_rps`, `speed_mps`, `stationary`, `stop_active`, `joint`, `position_rad`. |
| `disagreement` | object | `metric` (what was compared), `value`, `threshold` (all required) and `duration_s`. |
| `impact` | object | `peak_g` (required), `matched` (the robot reported a matching event), `matched_event_type`. |
| `integrity` | object | The source's own stream: `reason` (why it failed verification), `session`, `missing_records`, `first_missing_seq`, `last_missing_seq`, `gaps`, `dropped_by_source` and `unsent_by_source` (what the source says it could not hand off or send), `silent_s`. |
| `time_offset_s` | number | Estimated offset between the TAU's clock and the robot's. |
| `reason` | string | Human-readable explanation. |

**Measured vs reported.** `measured` is the witness: what the witness source
saw. `reported` is the claim: what the robot's computer said it was
doing (`/odom`) or told the base to do (`/cmd_vel`), with `source` naming
which. A robot turning while `/odom` says it is still, or moving while a stop
is active, is the disagreement the witness exists to catch. Both are taken
over the same `window`, aligned using `time_offset_s`.

| `kind` | Meaning | Also requires | Recommended severity |
|---|---|---|---|
| `summary` | Periodic record of what was measured (typically 1 Hz), with what was reported | `measured` | `info` |
| `motion_mismatch` | Measured and reported motion disagree beyond the threshold | `measured`, `reported`, `disagreement` | `high` |
| `motion_during_stop` | The TAU measured motion while a stop was active | `measured`, `reported`, `disagreement` | `high` |
| `impact` | An acceleration spike above the impact threshold | `impact` | `medium` when `matched`, `high` when not |
| `tau_decoupled` | The TAU's sensor no longer moves with the robot (removed, loose, or the TAU was taken off the chassis) | | `high` |
| `record_integrity` | A streaming source's data failed verification (altered, reordered, replayed, wrong key, malformed); the TAU stops trusting that stream | `integrity.reason` | `high` |
| `record_gap` | Records are missing from a streaming source | `integrity.missing_records` | `medium`; `high` when the source does not account for them (`dropped_by_source` + `unsent_by_source` less than `missing_records`) |
| `source_silent` | A source that should be reporting has sent nothing | `integrity.silent_s` | `medium`; `high` while the robot is moving |

The `witness` block has no severity field; these are the severities a
consumer SHOULD assign when it raises an alert. An unmatched impact is the
more serious: the robot hit something and did not say so. Likewise a gap the
source does not account for: records it says it sent did not arrive.

A source SHOULD NOT wait on the TAU: a controller that blocked its control
loop to deliver a record would trade the robot's safety for evidence. Dropping
and counting is correct, and `dropped_by_source` makes the drop visible.

## Example

```json
{
  "udm_version": "0.0.10",
  "event_id": "01940000-0000-7000-8000-000000000901",
  "event_type": "security_motion_witness",
  "source_id": "tb4-01",
  "source_type": "amr",
  "captured_at": "2026-12-12T10:00:06.010Z",
  "witness": {
    "kind": "motion_mismatch",
    "window": {"start": "2026-12-12T10:00:04.000Z", "end": "2026-12-12T10:00:06.000Z"},
    "sensor": {"model": "ICM-42688-P", "rate_hz": 200, "range_g": 16, "frame": "base_link"},
    "measured": {"yaw_rate_rps": 0.6, "accel_mean_mps2": 0.18, "stationary": false},
    "reported": {"source": "/odom", "yaw_rate_rps": 0.0, "speed_mps": 0.0, "stationary": true},
    "disagreement": {"metric": "yaw_rate_rps", "value": 0.6, "threshold": 0.15, "duration_s": 2.0},
    "time_offset_s": 0.012,
    "reason": "the TAU measured a turn while /odom reported the robot stationary"
  }
}
```

A controller record contradicting `/joint_states`:

```json
{
  "udm_version": "0.0.10",
  "event_id": "01940000-0000-7000-8000-000000000920",
  "event_type": "security_motion_witness",
  "source_id": "arm-01",
  "source_type": "industrial_arm",
  "captured_at": "2026-12-13T10:00:05.010Z",
  "witness": {
    "kind": "motion_mismatch",
    "window": {"start": "2026-12-13T10:00:04.000Z", "end": "2026-12-13T10:00:05.000Z"},
    "sensor": {"type": "controller_record", "source": "phytau_lease_controller", "frame": "joint"},
    "measured": {"joint": "shoulder", "position_rad": 0.9973},
    "reported": {"source": "/joint_states", "joint": "shoulder", "position_rad": 1.1973},
    "disagreement": {"metric": "joint_position_rad", "value": 0.2, "threshold": 0.01, "duration_s": 1.0},
    "reason": "/joint_states reports the shoulder 0.2 rad from what the controller read from the hardware"
  }
}
```

## Reading the witness

To show what the robot physically did at time T, find the `summary` whose
window covers T. A run of summaries with no mismatch is evidence that the
robot's reports matched its motion over that period. A gap in the TAU's
sequence numbers means witness events are missing; a `tau_decoupled` means
later measurements no longer describe the robot. For a streaming source, a
`record_integrity`, `record_gap` or `source_silent` bounds the time over which
that source witnessed nothing.

## Limits

- The witness shows what physically happened, not which program commanded
  it. [Control leases](./control-leases.md) and
  [graph integrity](./ros-graph.md) answer that.
- A rogue agent that drives in a way that looks normal, with honest odometry,
  is not detected: measured and reported agree.
- A controller record is only as independent as the controller's process: code
  injected into it, or a hardware driver lying to it, defeats it. A fieldbus
  source does not share that limit.
- Detection depends on how the sensor is mounted and on the thresholds. A
  loosely mounted TAU reads vibration as motion; generous thresholds miss slow
  drift. Producers SHOULD record `sensor` and `disagreement.threshold` so a
  reader can judge what the witness could have seen.
