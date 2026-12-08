# Control Leases

When AI agents drive a robot, "who was in control?" is the first question
after an incident. A **control lease** answers it before the fact: an agent
asks a **lease authority** for permission to drive, the authority checks the
agent against an approved set and grants a short, scoped, renewable lease,
and every step is a signed event. The record then states which agent held
control, under which limits, from when to when, and who was refused.

The authority is typically a trusted unit beside the robot's computer (for
example a PhyTAU) or the robot's safety controller. This page defines the
events it records; the handshake itself is the authority's protocol.

## Event type

| `event_type` (schema) | Spec form | Meaning |
|---|---|---|
| `security_control_lease` | `security.control_lease` | A step in the life of a control lease. Carries a `control` block whose `kind` says which step. |

These events SHOULD be signed like any other event
(see [Provenance Metadata](./provenance.md)), so that a transfer of control
cannot be quietly removed later.

## The `control` block

| Field | Type | Meaning |
|---|---|---|
| `kind` | string (required) | The step; see below. |
| `severity` | `info` \| `low` \| `medium` \| `high` | How notable the step is (recommended values below). |
| `lease_id` | string | Identifier of the lease. |
| `agent` | agent | The agent asking for, holding or losing control. |
| `previous_holder` | agent | Who held control before a `handover`. |
| `scope` | object | What the lease allows: `topics` (control topics the holder may publish), `max_speed_mps`, `max_yaw_rate_rps`, `zones`, `duration_s`; for arms `max_joint_speed_rps`, `max_joint_accel_rps2`, `joint_limits` (`{joint: [low, high]}`), `workspace` (`frame`, `min`, `max` for the tool point), and `max_tracking_error_rad` (commanded vs observed). An enforcement point measures each command or chunk against these and reports the measured values (`max_joint_speed_rps`, `max_joint_accel_rps2`, `joint_limit_excess_rad`, `workspace_excess_m`, `tracking_error_rad`); a refusal is a `command_rejected` naming the bound. |
| `issued_at`, `expires_at` | date-time | When the lease was granted, and when it lapses unless renewed. |
| `reason` | string | Why control was denied, revoked or expired, or a command refused. |
| `policy_id`, `policy_sha256` | string, hex | The control policy in force, and the SHA-256 of its canonical JSON. |
| `operator_override` | boolean | A human operator took control. |
| `task` | object | The instruction the lease is for: `instruction_sha256`, `instruction` (when it may be recorded), `task_id`, `source` (`operator`, `planner`, an agent id). With instruction-aware leases a lease covers one model and one task; a new instruction ends the lease and needs a new grant, so every instruction change is a signed `granted` or `denied`. |
| `command` | object | The refused command (`topic`, `node`, `detail`) in `command_rejected` events. |

An **agent** is identified by `agent_id` (required) and, where known, `key_id`
(SHA-256 of its DER public key, the identity the lease is bound to), `node`
(the ROS 2 node it drives through), and digests of its code, model weights and
policy (`code_sha256`, `model_sha256`, `policy_sha256`). `measured` is true
when those digests are backed by a TPM quote of the agent's computer rather
than stated by the agent.

| `kind` | Meaning | Also requires | Recommended severity |
|---|---|---|---|
| `requested` | An agent asked for control | `agent` | `info` |
| `granted` | The authority granted a lease | `lease_id`, `agent`, `expires_at` | `info` |
| `renewed` | The holder renewed it | `lease_id`, `agent`, `expires_at` | `info` |
| `released` | The holder gave it up | `lease_id` | `info` |
| `expired` | It lapsed without renewal | `lease_id` | `low` |
| `revoked` | The authority withdrew it (policy change, operator, fault) | `lease_id`, `reason` | `medium` |
| `denied` | A request was refused | `agent`, `reason` | `high` when the agent is not approved |
| `handover` | Control passed directly to another holder | `lease_id`, `agent`, `previous_holder` | `medium` |
| `command_rejected` | An enforcement point refused a command without a valid lease | `reason` | `high` |

A producer SHOULD NOT sign every renewal of a healthy lease: a `granted`
event with its `expires_at`, and the `released`, `expired` or `revoked` event
that ends it, bound the period. Renewals are worth recording when the scope
changes.

## Example

```json
{
  "udm_version": "0.0.7",
  "event_id": "06b0f2a8-0c3e-7d2d-8000-6791d8fdb95d",
  "event_type": "security_control_lease",
  "source_id": "turtlebot4-lite-01",
  "source_type": "amr",
  "captured_at": "2026-12-06T18:00:00Z",
  "control": {
    "kind": "denied",
    "severity": "high",
    "agent": {
      "agent_id": "fleet-optimizer",
      "key_id": "d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4d4",
      "node": "/red_agent"
    },
    "reason": "agent not in the approved set",
    "policy_id": "tb4-lab-1"
  }
}
```

## Reading a record

To answer "who was in control at time T", take the source's
`security_control_lease` events in order: control belongs to the agent of the
latest `granted` or `handover` before T, until its `expires_at`, or an earlier
`released`, `expired`, `revoked` or `handover`. A gap in the producer's
sequence numbers over that period means part of the record is missing, and
the answer is only as good as the record.

Leases say who was *allowed* to drive. Whether something else drove anyway is
for graph integrity ([ROS 2 Graph Integrity Events](./ros-graph.md)) and
enforcement points (`command_rejected`) to show.
