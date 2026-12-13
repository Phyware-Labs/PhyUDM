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

## Event type

| `event_type` (schema) | Spec form | Meaning |
|---|---|---|
| `security_motion_witness` | `security.motion_witness` | What the TAU's IMU measured over a window, and how it compares with what the robot reported. Carries a `witness` block whose `kind` says which. |

These events SHOULD be signed by the TAU
(see [Provenance Metadata](./provenance.md)); a witness signed by the robot's
computer witnesses nothing.

## The `witness` block

| Field | Type | Meaning |
|---|---|---|
| `kind` | string (required) | What the event records; see below. |
| `window` | object (required) | `start` and `end` (date-time, both required): the span the measurement covers. |
| `sensor` | object | The TAU's IMU: `model`, `rate_hz`, `range_g`, `frame`. |
| `measured` | object | What the TAU's IMU measured: `yaw_rate_rps`, `accel_mean_mps2`, `accel_peak_mps2`, `vibration_rms_mps2`, `stationary`, `tilt_deg`. |
| `reported` | object | What the robot's computer reported or commanded: `source` (e.g. `/odom`, `/cmd_vel`), `yaw_rate_rps`, `speed_mps`, `stationary`, `stop_active`. |
| `disagreement` | object | `metric` (what was compared), `value`, `threshold` (all required) and `duration_s`. |
| `impact` | object | `peak_g` (required), `matched` (the robot reported a matching event), `matched_event_type`. |
| `time_offset_s` | number | Estimated offset between the TAU's clock and the robot's. |
| `reason` | string | Human-readable explanation. |

**Measured vs reported.** `measured` is the witness: what the TAU's own
sensor saw. `reported` is the claim: what the robot's computer said it was
doing (`/odom`) or told the base to do (`/cmd_vel`), with `source` naming
which. A robot turning while `/odom` says it is still, or moving while a stop
is active, is the disagreement the witness exists to catch. Both are taken
over the same `window`, aligned using `time_offset_s`.

| `kind` | Meaning | Also requires | Recommended severity |
|---|---|---|---|
| `summary` | Periodic record of what was measured (typically 1 Hz), with what was reported | `measured` | `info` |
| `motion_mismatch` | Measured and reported motion disagree beyond the threshold | `measured`, `reported`, `disagreement` | `high` |
| `motion_during_stop` | The TAU measured motion while a stop was active | `measured`, `reported`, `disagreement` | `critical` |
| `impact` | An acceleration spike above the impact threshold | `impact` | `medium` when `matched`, `high` when not |
| `tau_decoupled` | The TAU's sensor no longer moves with the robot (removed, loose, or the TAU was taken off the chassis) | | `high` |

The `witness` block has no severity field; these are the severities a
consumer SHOULD assign when it raises an alert. An unmatched impact is the
more serious: the robot hit something and did not say so.

## Example

```json
{
  "udm_version": "0.0.9",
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

## Reading the witness

To show what the robot physically did at time T, find the `summary` whose
window covers T. A run of summaries with no mismatch is evidence that the
robot's reports matched its motion over that period. A gap in the TAU's
sequence numbers means witness events are missing; a `tau_decoupled` means
later measurements no longer describe the robot.

## Limits

- The witness shows what physically happened, not which program commanded
  it. [Control leases](./control-leases.md) and
  [graph integrity](./ros-graph.md) answer that.
- A rogue agent that drives in a way that looks normal, with honest odometry,
  is not detected: measured and reported agree.
- Detection depends on how the sensor is mounted and on the thresholds. A
  loosely mounted TAU reads vibration as motion; generous thresholds miss slow
  drift. Producers SHOULD record `sensor` and `disagreement.threshold` so a
  reader can judge what the witness could have seen.
