# Inference Records

A robot running a learned policy (a vision-language-action model or a
world-action model) does not execute single commands: an executor on the
robot sends an observation to a policy server and receives a **chunk** of
future actions, which it runs before asking again. A model's behavior depends
on what it was given (camera frames, state, a language instruction) as much as
on its weights. After an incident, the questions are which model produced the
motion, what it was given, and what it commanded.

An **inference record** answers them for one chunk. It carries digests, not
the data: the frames, state and actions stay with the producer (or in an
evidence locker), and anyone holding them can recompute the digests and match
them to the signed record.

## Event type

| `event_type` (schema) | Spec form | Meaning |
|---|---|---|
| `ai_inference` | `ai.inference` | One action chunk a learned policy produced, and whether it ran. Carries an `inference` block. |

These events SHOULD be signed like any other event
(see [Provenance Metadata](./provenance.md)). A producer emits one per chunk
it received, whether it ran it or not; with batch signatures this is
affordable at typical chunk rates (1 to 10 per second).

## The `inference` block

| Field | Type | Meaning |
|---|---|---|
| `decision` | `accepted` \| `rejected` \| `unchecked` (required) | Whether the enforcement point let the chunk run; `unchecked` when there is none. |
| `reason` | string | Why the chunk was rejected (required when `rejected`). |
| `chunk_id` | string | Identifier of the chunk, unique per source. |
| `lease_id` | string | The [control lease](./control-leases.md) it ran or was refused under. |
| `model` | object (required) | `identity` (hex SHA-256, required), `measured` (true when measured rather than stated by the server), `stack` (e.g. `openpi`, `gr00t`, `lerobot`), `deployment`, `server_key_id`. |
| `instruction` | object | `sha256` of the instruction text (UTF-8), `text` when the producer may record it, `task_id`, `source` (`operator`, `planner`, an agent id). |
| `observation` | object | `captured_at`, `state_sha256`, `state_names`, and `frames`: per camera, `camera`, `sha256`, `width`, `height`, `channels`, and `evidence_ref` when a copy is retained. |
| `chunk` | object (required) | `sha256` (required, see below), `horizon`, `interval_s`, `action_names`, and measured `limits` (e.g. `max_joint_speed_rps`). |
| `timing` | object | `inference_ms` (server), `round_trip_ms` (robot). |

## Digests

All digests are lowercase hex SHA-256.

- **Instruction:** the UTF-8 bytes of the instruction text.
- **State:** the state vector as float64 little-endian, in `state_names` order.
- **Frame:** the raw pixels as given to the policy: uint8, height × width ×
  channels, row-major (not an encoded image, which differs by encoder).
- **Chunk digest:** the SHA-256 of

  ```text
  canonical_json({"interval_s": ..., "model_identity": "<hex>",
                  "names": [action names], "shape": [horizon, n]})
  || 0x00 ||
  actions as float64 little-endian, row-major (horizon × n)
  ```

  where `canonical_json` is the canonical form used for signing (see
  [Provenance](./provenance.md#signing-payload)). The digest binds the actions
  to the model that produced them; it is the value a control-lease
  enforcement point authorizes.

## Example

```json
{
  "udm_version": "0.0.8",
  "event_id": "06b0f2a8-0c3e-7d2d-8000-6791d8fdb95e",
  "event_type": "ai_inference",
  "source_id": "so101-arm-01",
  "source_type": "manipulator",
  "captured_at": "2026-12-08T10:00:00.150Z",
  "inference": {
    "chunk_id": "chunk-000123",
    "decision": "accepted",
    "lease_id": "lease-0001",
    "model": {"identity": "c3c3...c3", "measured": false, "stack": "lerobot"},
    "instruction": {"sha256": "1a1a...1a", "text": "put the cube in the bowl", "source": "operator"},
    "observation": {
      "captured_at": "2026-12-08T10:00:00.100Z",
      "state_sha256": "2b2b...2b",
      "frames": [{"camera": "front", "sha256": "3c3c...3c", "width": 640, "height": 480, "channels": 3}]
    },
    "chunk": {"sha256": "5e5e...5e", "horizon": 10, "interval_s": 0.05,
              "limits": {"max_joint_speed_rps": 0.42}},
    "timing": {"inference_ms": 41.5, "round_trip_ms": 48.0}
  }
}
```

## Reading a record

To show which model moved the robot at time T, find the accepted record whose
chunk covers T (its observation time plus `horizon × interval_s`) and check
that its `lease_id` was held then. To show what the model was given, recompute
the digests from retained frames, state and instruction. A gap in the
producer's sequence numbers means records are missing.

## Limits

- `model.identity` is the policy server's claim unless `measured` is true.
- Digests prove that retained data is what the model was given; they do not
  retain it. Keep frames in an evidence locker where an investigation may need
  them.
- A record says what was commanded, not what the robot did; compare with
  telemetry (`motion`, `actuators`, IMU).
