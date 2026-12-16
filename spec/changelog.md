# Changelog (specification text)

This page mirrors the `## Changelog` section of the monolithic
[`udm-spec.md`](./udm-spec.md). For the canonical project changelog
(covering tooling, schema artifacts, and SDLC events alongside the
spec text), see the root [`CHANGELOG.md`](../CHANGELOG.md).


### Unreleased

### Version 0.0.11 (December 15, 2026)

**Network witness:**
- **Event type:** `security.network_witness`, with a `network` block: the trusted unit's own record of the robot's networks. The kind (`summary`, `link_down`, `link_up`, `wifi_deauth`, `neighbor_changed`, `channel_degraded`); the interface; link state; Wi-Fi management frames (frame, count, protected, reason code, whether the network requires protected frames); a pinned peer's expected and seen link-layer addresses; and a channel's rate, gaps, jitter and loss. See [Network Witness](./network-witness.md).

### Version 0.0.10 (December 13, 2026)

**Witness sources:**
- **Beyond the IMU:** `witness.sensor.type` names the witness source (`imu`,
  `controller_record`, `fieldbus`) and `sensor.source` the instance. A
  controller record (what the motor controller read from the hardware and
  wrote to it, sent to the trusted unit around the middleware) compares
  joint positions: `measured`/`reported` gain `joint` and `position_rad`.
- **Stream integrity:** kinds `record_integrity`, `record_gap` and
  `source_silent`, with an `integrity` block (reason, session, missing
  records and their range, gaps, what the source says it dropped or could
  not send, silence). See [Motion Witness](./motion-witness.md).

### Version 0.0.9 (December 12, 2026)

**Motion witness:**
- **Event type:** `security.motion_witness`, with a `witness` block: the
  trusted unit's own IMU measures motion, independent of the robot's computer,
  and cross-checks it against what the robot reports. The kind (`summary`,
  `motion_mismatch`, `motion_during_stop`, `impact`, `tau_decoupled`), the
  window, the sensor, what was measured and what was reported, the
  disagreement, the impact and the clock offset. See [Motion Witness](./motion-witness.md).

### Version 0.0.8 (December 8, 2026)

**Inference records:**
- **Event type:** `ai.inference`, with an `inference` block per action chunk a
  learned policy produced: the decision (`accepted`, `rejected`, `unchecked`)
  and reason, the lease, the model (identity, measured, stack, deployment,
  server key), digests of the instruction, state and camera frames, the chunk
  digest, horizon, interval and measured limits, and timing. Defines the
  digests. See [Inference Records](./inference-records.md).

- **Control leases:** an optional `task` in the `control` block (instruction
  digest and text, task id, source) for instruction-aware leases; arm bounds
  in the scope (`max_joint_speed_rps`, `max_joint_accel_rps2`, `joint_limits`,
  `workspace`, `max_tracking_error_rad`).

### Version 0.0.7 (December 6, 2026)

**Control leases:**
- **Event type:** `security.control_lease`, with a `control` block: the step
  (`requested`, `granted`, `renewed`, `released`, `expired`, `revoked`,
  `denied`, `handover`, `command_rejected`), the lease, the agent (id, key,
  node, code, model and policy digests, whether they were measured), the
  scope, expiry, reason and policy. See [Control Leases](./control-leases.md).

### Version 0.0.6 (December 1, 2026)

**Safety interventions:**
- **Event type:** `safety.intervention`, with `safety.interventions`
  entries: the monitor and its configuration hash, the rule and limit, the
  proposed and applied command, the proposer (node, agent, lease, code,
  model and policy hashes), how it was observed, and episodes (`started`,
  `ended`, `instant`, `summary`). See [Safety Interventions](./safety-interventions.md).

**Evidence packages:**
- **Format:** `udm.evidence-package.v1`, NDJSON with a receiver-signed
  manifest (version 3: RFC 9162 Merkle root, producer keys,
  `received_hash`) and one record per event, stored and as received, so
  anyone can verify sealed events offline. Defines the hash-chain content
  hash, trust verdicts and verification steps. See
  [Evidence Packages](./evidence-package.md).

### Version 0.0.5 (November 2, 2026)

**ROS 2 graph integrity events:**
- **Event types:** `security.ros_graph_baseline`, `security.ros_graph_changed`
  and `security.ros_graph_unobservable`, with a `ros_graph` block (severity,
  baseline hash, changes with before/after endpoints, manifest, reason).
  See [ROS 2 Graph Integrity Events](./ros-graph.md).

### Version 0.0.4 (November 1, 2026)

**Signed provenance, batch signatures and heartbeats:**
- **Provenance:** defines the producer-side `provenance` block and its
  signing payload, the `es256` and `hmac-sha256` algorithms, ordering and
  replay (`sequence_num`, `boot_epoch`, `boot_counter`), device
  attestation, and Merkle batch signatures (`udm.merkle-batch.v1`). See
  [Provenance Metadata](./provenance.md).
- **Heartbeats:** adds the `system.heartbeat` event type and the
  `heartbeat` block (`interval_sec`, `agent_id`, `agent_version`).
- **Compatibility:** all new fields are optional; provenance signatures
  must be lowercase hex.

### Version 0.0.3 (January 12, 2026)

**Collaborative Robot Safety:**
- **Safety Domain (8):** Added `collaborative_operation` section covering:
  - `operation_mode`: Collaborative operation modes per ANSI/RIA R15.06 (safety_rated_monitored_stop, speed_separation_monitoring, power_force_limiting, hand_guiding)
  - `safety_config_checksum`: Unique identifier for safety parameter verification per RIA TR R15.606
  - `speed_separation`: Dynamic protective separation distance monitoring with speed limits
  - `power_force_limits`: Maximum force/power values per ISO/TS 15066
  - `contact_event`: Quasi-static vs transient contact classification with biomechanical limits
  - `body_region_limits`: Per-body-region force/pressure thresholds per ISO/TS 15066 Annex A
- **Operational Domain (5):** Added `collaborative` to operational mode enum
- **Manipulation Domain (16):** Added `hand_guiding` control mode and hand guiding state tracking
- **Event Types:** Added collaborative-specific events:
  - `safety.collaborative_mode_entered`, `safety.collaborative_mode_exited`
  - `safety.contact_detected`, `safety.force_limit_exceeded`
  - `safety.separation_violated`, `safety.config_checksum_mismatch`
  - `manipulation.hand_guiding_started`, `manipulation.hand_guiding_completed`

**Standards Compliance:**
- Enhanced support for ANSI/RIA R15.06 and RIA TR R15.606 collaborative robot requirements
- ISO/TS 15066 biomechanical limits and contact event classification
- Safety-rated monitored stop, speed and separation monitoring, power and force limiting

### Version 0.0.2 (January 2, 2026)

**New Sections:**
- **Object References:** Added canonical `object_ref` schema for consistent object identity across domains

**ID Semantics:**
- `detection_id`: Ephemeral, per-frame perception output
- `tracking_id`: Short-lived perception track (may change after re-ID)
- `object_id`: Session-stable ID linking perception → manipulation → payload
- `item_id`: External business identifier (WMS, ERP, asset management)

**Updated Domains:**
- **Perception (7):** `detections[]` now supports `object_id`, `tracking_id`, `object_type`, `dimensions_m`, `pose`, `frame_id`
- **Payload/Cargo (15):** `items[]` now includes `object_id` for cross-domain linking; `item_id` clarified as external business identifier
- **Manipulation (16):** `grasp` now includes `object_id`, `item_id`, `object_type`, `object_class`, `tracking_id`
- **HRI (17):** `handover` now includes `object_id`, `item_id`, `object_type`, `object_class`

### Version 0.0.1 (January 2, 2026)

**New Domains:**
- **Payload/Cargo Domain (15):** Cargo management, cold chain, item tracking
- **Manipulation Domain (16):** Robot arm state, end-effectors, motion planning, grasping
- **Human-Robot Interaction Domain (17):** HRI events, gesture recognition, voice commands, handover
- **Multi-Agent Coordination Domain (18):** Fleet roles, formations, swarm behavior, traffic management
- **Simulation/Digital Twin Domain (19):** Simulation parameters, scenario tracking, digital twin sync
- **Thermal Management Domain (20):** Component temperatures, cooling/heating systems
- **Audio Domain (21):** Sound detection, voice I/O, acoustic monitoring
- **Environment Interaction Domain (22):** Doors, elevators, charging stations, surfaces
- **Compliance/Certification Domain (23):** Regulatory certifications, functional safety, cybersecurity

**New Source Types:**
- `swarm_robot`, `exoskeleton`, `telepresence_robot`, `cleaning_robot`, `hospitality_robot`
- `retail_robot`, `mining_robot`, `forestry_robot`, `space_robot`, `underwater_robot`

**New Event Types:**
- `interaction.*` events for HRI
- `payload.*` events for cargo
- `coordination.*` events for multi-agent
- `manipulation.*` events for arm/gripper
- `environment.*` events for doors/elevators

**Enhanced Domains:**
- **Navigation:** Added SLAM status, semantic mapping, multi-floor navigation, planner configuration
- **Perception:** Added thermal cameras, event cameras, tactile sensors, UWB, magnetometer, barometer, wheel encoders, semantic segmentation
- **Actuators:** Added suction, steering, hydraulics, pneumatics, propellers, tracks, legs, wheels

**New Sections:**
- Data Quality & Validation guidelines
- Streaming & Batching specifications
- Vendor Extension Registry (Appendix B)
- Units Reference (Appendix C)

### Version 0.0.1 (January 2, 2026)
- Initial specification with 15 core domains
- Core envelope and event types
- Basic source types for common robot categories

---

