# Safety Interventions

Robots that act on the output of a planner or an AI model usually keep a
simpler safety function between that controller and the motors: a collision
monitor, a speed and separation monitor, a safety PLC. The controller
proposes; the safety function lets the command through, changes it or
refuses it. That arrangement is only as good as the evidence that the safety
function did its job, and that evidence is lost if interventions are not
recorded.

A **safety intervention** event records one such decision: which safety
function intervened, by which rule, what was proposed and what was applied,
and who proposed it. A producer records the decision; it never makes it.

This is not `ai.intervention` (a human overriding an AI decision; see
[AI/Reasoning](./domains/12-ai-reasoning.md)).

## Event type

| `event_type` (schema) | Spec form | Meaning |
|---|---|---|
| `safety_intervention` | `safety.intervention` | A safety function clamped, refused or overrode a controller's command. Carries one or more entries in `safety.interventions`. |

Intervention events SHOULD be signed like any other event (see
[Provenance Metadata](./provenance.md)), so they cannot be removed later.

## The `safety.interventions` entries

| Field | Type | Meaning |
|---|---|---|
| `intervention_id` | string, required | Shared by the `started` and `ended` events of one episode. |
| `phase` | `started` \| `ended` \| `instant` \| `summary`, required | See [Episodes](#episodes). |
| `action` | enum, required | See [Actions](#actions). |
| `monitor` | object, required | The safety function: `monitor_id` (required), `kind` (`software` \| `safety_rated`), `rating` (the certified level where one exists, e.g. `PL d`, `SIL 2`), `config_sha256` (SHA-256 of the configuration in force). |
| `observation` | `monitor_reported` \| `inferred_from_topics`, required | See [How it was observed](#how-it-was-observed). |
| `started_at`, `ended_at` | date-time | Bounds of the episode or summary window. Required on `ended` (`ended_at`) and `summary` (both). |
| `rule` | object | The rule that applied: `rule_id`, `limit_type` (`speed` \| `zone` \| `separation` \| `force` \| `workspace` \| `other`), `limit_value`, `unit` (Appendix C units). |
| `proposed`, `applied` | object | The command asked for and the command let through, at the most severe point of the episode, e.g. `{"linear_mps": 0.6, "angular_rps": 0.0}`. `applied` is absent when nothing was let through. |
| `fallback_controller` | string | The controller handed control, for `fallback_engaged`. |
| `proposer` | object | Who proposed the command: `node`, `agent_id`, `lease_id`, `code_sha256`, `model_sha256`, `policy_sha256`. A producer omits what it does not know; it never guesses. |
| `commands_affected` | integer ≥ 0 | Commands changed or refused during the episode or window. |
| `episodes` | integer ≥ 1 | Episodes a `summary` stands for. Required on `summary`. |

### Actions

| `action` | Meaning |
|---|---|
| `clamp` | The command was reduced to a limit (e.g. speed capped at 0.2 m/s). |
| `reject` | The command was refused; nothing, or a stop, was applied instead. |
| `slow_down` | The safety function imposed a lower speed for a period, independent of individual commands. |
| `protective_stop` | The robot was brought to a protective stop. |
| `fallback_engaged` | Control passed to a fallback controller (`fallback_controller`). |
| `handback` | Control returned from the fallback controller to the proposer. |

### Episodes

Safety functions act on every command, often at 10–50 Hz. Signing one event
per command would exhaust a hardware signer and bury every other event, so
producers record **episodes**:

- `started` when the safety function begins intervening, and `ended` with
  `commands_affected` when it stops. Both carry the same `intervention_id`.
  A producer SHOULD merge episodes separated by less than a short debounce
  interval (200 ms is a reasonable default).
- `instant` for a one-off decision with no duration.
- `summary` when a producer caps its rate (a monitor flapping on and off):
  instead of further episodes it records one entry for the window, with
  `episodes`, `commands_affected`, `started_at` and `ended_at`.

### How it was observed

- `monitor_reported`: the safety function itself reported the intervention
  (for example a collision monitor's state topic, or a safety PLC's
  diagnostics).
- `inferred_from_topics`: the producer compared the command going into the
  safety function with the command coming out. Inference must compare the
  safety function's own input and output; smoothing or other filters
  upstream are not interventions.

Verifiers MUST be able to tell these apart: an inferred intervention is the
producer's reading of two message streams, not the monitor's own statement.

## Example

```json
{
  "event_type": "safety_intervention",
  "safety": {
    "interventions": [
      {
        "intervention_id": "int-7f3a",
        "phase": "ended",
        "action": "clamp",
        "started_at": "2026-06-07T19:32:00.120Z",
        "ended_at": "2026-06-07T19:32:02.870Z",
        "monitor": {"monitor_id": "nav2-collision-monitor", "kind": "software",
                    "config_sha256": "c0c0…"},
        "rule": {"rule_id": "polygon:FootprintApproach", "limit_type": "speed",
                 "limit_value": 0.2, "unit": "m/s"},
        "proposed": {"linear_mps": 0.6, "angular_rps": 0.0},
        "applied": {"linear_mps": 0.2, "angular_rps": 0.0},
        "proposer": {"node": "/controller_server", "agent_id": "nav2"},
        "observation": "monitor_reported",
        "commands_affected": 55
      }
    ]
  }
}
```

## Limitations

- A record of an intervention is only as trustworthy as whatever reported
  it. A software monitor on a compromised computer can report anything.
- A safety function that acts below the producer's view (for example a
  hardware safe-torque-off) leaves nothing to infer from topics. The absence
  of intervention events is not proof that none happened; safety-rated
  functions should report directly.
- Interventions show that a limit was applied. They do not show that the
  limits were right, or that the robot was safe.
