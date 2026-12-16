# Unified Data Model (UDM) Specification

**Version:** 0.0.11  
**Status:** Draft  
**Date:** December 15, 2026

---

## Changelog

### Unreleased

### Version 0.0.11 (December 15, 2026)

**Network witness:**
- **Event type:** `security.network_witness`, with a `network` block: the trusted unit's own record of the robot's networks. The kind (`summary`, `link_down`, `link_up`, `wifi_deauth`, `neighbor_changed`, `channel_degraded`); the interface; link state; Wi-Fi management frames (frame, count, protected, reason code, whether the network requires protected frames); a pinned peer's expected and seen link-layer addresses; and a channel's rate, gaps, jitter and loss. See [Network Witness](#network-witness).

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
  not send, silence). See [Motion Witness](#motion-witness).

### Version 0.0.9 (December 12, 2026)

**Motion witness:**
- **Event type:** `security.motion_witness`, with a `witness` block: the
  trusted unit's own IMU measures motion, independent of the robot's computer,
  and cross-checks it against what the robot reports. The kind (`summary`,
  `motion_mismatch`, `motion_during_stop`, `impact`, `tau_decoupled`), the
  window, the sensor, what was measured and what was reported, the
  disagreement, the impact and the clock offset. See [Motion Witness](#motion-witness).

### Version 0.0.8 (December 8, 2026)

**Inference records:**
- **Event type:** `ai.inference`, with an `inference` block per action chunk a
  learned policy produced: the decision (`accepted`, `rejected`, `unchecked`)
  and reason, the lease, the model (identity, measured, stack, deployment,
  server key), digests of the instruction, state and camera frames, the chunk
  digest, horizon, interval and measured limits, and timing. Defines the
  digests. See [Inference Records](#inference-records).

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
  scope, expiry, reason and policy. See [Control Leases](#control-leases).

### Version 0.0.6 (December 1, 2026)

**Safety interventions:**
- **Event type:** `safety.intervention`, with `safety.interventions`
  entries: the monitor and its configuration hash, the rule and limit, the
  proposed and applied command, the proposer (node, agent, lease, code,
  model and policy hashes), how it was observed, and episodes (`started`,
  `ended`, `instant`, `summary`). See [Safety Interventions](#safety-interventions).

**Evidence packages:**
- **Format:** `udm.evidence-package.v1`, NDJSON with a receiver-signed
  manifest (version 3: RFC 9162 Merkle root, producer keys,
  `received_hash`) and one record per event, stored and as received, so
  anyone can verify sealed events offline. Defines the hash-chain content
  hash, trust verdicts and verification steps. See
  [Evidence Packages](#evidence-packages).

### Version 0.0.5 (November 2, 2026)

**ROS 2 graph integrity events:**
- **Event types:** `security.ros_graph_baseline`, `security.ros_graph_changed`
  and `security.ros_graph_unobservable`, with a `ros_graph` block (severity,
  baseline hash, changes with before/after endpoints, manifest, reason).
  See [ROS 2 Graph Integrity Events](#ros-2-graph-integrity-events).

### Version 0.0.4 (November 1, 2026)

**Signed provenance, batch signatures and heartbeats:**
- **Provenance:** defines the producer-side `provenance` block and its
  signing payload, the `es256` and `hmac-sha256` algorithms, ordering and
  replay (`sequence_num`, `boot_epoch`, `boot_counter`), device
  attestation, and Merkle batch signatures (`udm.merkle-batch.v1`). See
  [Provenance Metadata](#provenance-metadata).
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

## Overview

The Unified Data Model (UDM) provides a comprehensive, platform-agnostic schema for representing telemetry and events from any autonomous system. The UDM is designed to:

1. **Normalize** diverse robot telemetry into a consistent, queryable format
2. **Preserve** original platform-specific data for debugging and audit
3. **Enable** safety rules, compliance checking, and analytics across all robot types
4. **Support** vendor extensions without schema conflicts
5. **Scale** from simple AMRs to complex multi-modal autonomous vehicles

---

## Design Principles

| Principle | Description |
|-----------|-------------|
| **Canonical Fields First** | Common robotics concepts (position, velocity, battery) have standard field names |
| **Hierarchical Domains** | Related fields are grouped into logical domains (identity, motion, power, etc.) |
| **Optional Everything** | No field is required except `event_id`, `source_id`, and `captured_at` |
| **Extensible by Design** | `extensions` namespace allows vendor/platform-specific data |
| **Immutable Events** | Each UDM record is immutable once created; updates create new events |
| **SI Units** | All physical quantities use SI units with explicit unit fields where ambiguous |
| **Temporal Precision** | Timestamps use ISO 8601 with microsecond precision and timezone |

---

## Object References

Physical objects (packages, tools, pallets, parts, etc.) that robots perceive, manipulate, or transport are referenced consistently across domains using the `object_ref` pattern.

### ID Semantics

| ID Type | Scope | Description |
|---------|-------|-------------|
| `detection_id` | Single frame | Unique ID for one perception output (ephemeral, per-frame) |
| `tracking_id` | Perception track | Short-lived ID for a tracked object; may change after occlusion/re-identification |
| `object_id` | Session | Stable ID for a physical object within a `session_id`; links perception, manipulation, and payload |
| `item_id` | External system | Business identifier from WMS, ERP, or asset management (e.g., order number, SKU, asset tag) |

### object_ref Schema

When referencing a physical object, use the following structure:

```json
{
  "object_id": "obj-123",
  "item_id": "ORD-2026-00456",
  "object_type": "package",
  "object_class": "cardboard_box",
  "dimensions_m": { "length": 0.4, "width": 0.3, "height": 0.2 },
  "mass_kg": 2.5,
  "tracking_id": "track-001",
  "detection_confidence": 0.95,
  "barcode": "1234567890123",
  "rfid_tag": "RFID-ABC-123",
  "asset_id": "ASSET-00789",
  "hazards": ["fragile"],
  "pose": {
    "x_m": 1.2,
    "y_m": 0.5,
    "z_m": 0.8,
    "roll_deg": 0.0,
    "pitch_deg": 0.0,
    "yaw_deg": 45.0
  },
  "frame_id": "world"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `object_id` | string | Session-stable ID linking perception → manipulation → payload |
| `item_id` | string | External business identifier (WMS order, SKU, asset tag) |
| `object_type` | string | High-level type: `package`, `pallet`, `tote`, `bin`, `tool`, `part`, `container`, `unknown` |
| `object_class` | string | Specific classification from perception (e.g., `cardboard_box`, `plastic_tote`) |
| `dimensions_m` | object | Physical dimensions: `length`, `width`, `height` |
| `mass_kg` | float | Known or estimated mass |
| `tracking_id` | string | Current perception tracking ID (may change) |
| `detection_confidence` | float | Confidence score from perception (0.0–1.0) |
| `barcode` | string | Barcode value if scanned |
| `rfid_tag` | string | RFID tag ID if detected |
| `asset_id` | string | Asset management system ID |
| `hazards` | array[string] | Hazard labels: `fragile`, `flammable`, `corrosive`, `heavy`, `temperature_sensitive` |
| `pose` | object | Object pose if known (position + orientation) |
| `frame_id` | string | Reference frame for pose |

**Usage:** Not all fields are required. Include `object_id` when linking across domains. Include `item_id` when correlating with business systems.

---

## Schema Version & Compatibility

```json
{
  "udm_version": "0.0.6",
  "udm_schema": "https://schemas.phyudm.org/v0.0.6"
}
```

**Versioning Policy:**
- **Patch (1.0.x):** Backward-compatible additions (new optional fields)
- **Minor (1.x.0):** Backward-compatible domain additions
- **Major (x.0.0):** Breaking changes (field renames, type changes, removals)

---

## Core Envelope

Every UDM event is wrapped in a standard envelope:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `udm_version` | string | Yes | Schema version (e.g., "0.0.1") |
| `event_id` | string | Yes | Globally unique event identifier (UUID v7 recommended) |
| `event_type` | string | Yes | Event classification (see Event Types) |
| `source_id` | string | Yes | Unique identifier of the data source (robot, sensor, system) |
| `source_type` | string | Yes | Source classification (see Source Types) |
| `captured_at` | string | Yes | ISO 8601 timestamp when data was captured at source |
| `received_at` | string | No | ISO 8601 timestamp when data was received by the ingest layer |
| `sent_at` | string | No | ISO 8601 timestamp when data was sent from source |
| `sequence_num` | integer | No | Monotonic sequence number from source |
| `session_id` | string | No | Session/run identifier for grouping events |

---

## Event Types

| Event Type | Description |
|------------|-------------|
| `telemetry.periodic` | Regular interval telemetry snapshot |
| `telemetry.on_change` | Telemetry emitted on significant change |
| `state.transition` | Operational state change |
| `safety.violation` | Safety rule violation detected |
| `safety.warning` | Safety threshold approaching |
| `safety.e_stop` | Emergency stop triggered |
| `safety.collaborative_mode_entered` | Entered collaborative operation mode |
| `safety.collaborative_mode_exited` | Exited collaborative operation mode |
| `safety.contact_detected` | Physical contact with human detected |
| `safety.force_limit_exceeded` | Force/power limit exceeded during contact |
| `safety.separation_violated` | Minimum protective separation distance violated |
| `safety.config_checksum_mismatch` | Safety configuration checksum verification failed |
| `safety.intervention` | A safety function clamped, refused or overrode a controller's command; see [Safety Interventions](#safety-interventions) |
| `task.started` | Task execution began |
| `task.completed` | Task execution completed |
| `task.failed` | Task execution failed |
| `task.cancelled` | Task execution cancelled |
| `navigation.goal_reached` | Navigation goal achieved |
| `navigation.path_blocked` | Path obstruction detected |
| `navigation.rerouting` | Path replanning initiated |
| `sensor.degraded` | Sensor performance degraded |
| `sensor.failed` | Sensor failure detected |
| `sensor.recovered` | Sensor recovered from failure |
| `power.low_battery` | Battery below threshold |
| `power.charging_started` | Charging session began |
| `power.charging_completed` | Charging session completed |
| `maintenance.required` | Maintenance action needed |
| `maintenance.performed` | Maintenance action completed |
| `communication.connected` | Network/fleet connection established |
| `communication.disconnected` | Network/fleet connection lost |
| `ai.decision` | AI/ML model decision trace |
| `ai.intervention` | Human override of AI decision |
| `ai.inference` | One action chunk a learned policy produced, and whether it ran; see [Inference Records](#inference-records) |
| `system.startup` | System initialization |
| `system.shutdown` | System shutdown |
| `system.heartbeat` | Producer liveness heartbeat; see [Heartbeats](#heartbeats) |
| `security.ros_graph_changed` | ROS 2 computation graph departed from its signed baseline; see [ROS 2 Graph Integrity Events](#ros-2-graph-integrity-events) |
| `security.control_lease` | An agent was granted, denied or lost control of the robot; see [Control Leases](#control-leases) |
| `security.motion_witness` | The trusted unit cross-checked what the robot reported against a witness source the robot's computer does not control (its own IMU, a controller record, a fieldbus tap), or a source's stream failed; see [Motion Witness](#motion-witness) |
| `security.network_witness` | The trusted unit's own record of the robot's networks: links down and up, Wi-Fi de-authentication frames, a pinned peer's address claimed by another, a channel's timing degraded; see [Network Witness](#network-witness) |
| `system.error` | System error occurred |
| `interaction.gesture_detected` | Human gesture recognized |
| `interaction.voice_command` | Voice command received |
| `interaction.user_present` | Human presence detected in interaction zone |
| `interaction.handover_initiated` | Object handover to/from human started |
| `interaction.handover_completed` | Object handover completed |
| `payload.loaded` | Cargo/payload loaded |
| `payload.unloaded` | Cargo/payload unloaded |
| `payload.shifted` | Payload shift detected |
| `payload.temperature_alert` | Payload temperature out of range |
| `coordination.formation_joined` | Robot joined formation |
| `coordination.formation_left` | Robot left formation |
| `coordination.resource_requested` | Shared resource requested |
| `coordination.resource_granted` | Shared resource access granted |
| `coordination.negotiation_complete` | Multi-agent negotiation completed |
| `manipulation.grasp_initiated` | Grasp attempt started |
| `manipulation.grasp_success` | Object successfully grasped |
| `manipulation.grasp_failed` | Grasp attempt failed |
| `manipulation.object_placed` | Object placement completed |
| `manipulation.tool_changed` | End-effector/tool change completed |
| `manipulation.hand_guiding_started` | Hand guiding mode initiated |
| `manipulation.hand_guiding_completed` | Hand guiding mode ended |
| `environment.door_opened` | Door/gate opened |
| `environment.elevator_called` | Elevator requested |
| `environment.elevator_entered` | Entered elevator |
| `custom.*` | Vendor/application-specific events |

---

## Source Types

| Source Type | Description | Examples |
|-------------|-------------|----------|
| `amr` | Autonomous Mobile Robot | Warehouse AMRs, logistics robots |
| `agv` | Automated Guided Vehicle | Factory AGVs, line-following robots |
| `cobot` | Collaborative Robot | Industrial arms, assembly cobots |
| `drone` | Unmanned Aerial Vehicle | Delivery drones, inspection drones |
| `delivery_robot` | Last-mile delivery robot | Sidewalk delivery, campus delivery |
| `av` | Autonomous Vehicle | Robotaxis, autonomous trucks |
| `inspection_robot` | Inspection/patrol robot | Security, infrastructure inspection |
| `agricultural_robot` | Agricultural autonomous system | Harvesters, sprayers, monitoring |
| `construction_robot` | Construction autonomous system | Excavators, concrete printers |
| `medical_robot` | Medical/healthcare robot | Surgical, logistics, disinfection |
| `humanoid` | Humanoid robot | General-purpose humanoids |
| `legged_robot` | Legged locomotion robot | Quadrupeds, bipeds |
| `marine_robot` | Marine autonomous system | AUVs, surface vessels |
| `simulation` | Simulated robot | Digital twins, test environments |
| `edge_gateway` | Edge computing node | On-prem gateways, edge compute nodes |
| `fleet_manager` | Fleet management system | Orchestration, dispatch |
| `external_sensor` | External sensor system | Cameras, LiDAR not on robot |
| `human` | Human actor | Workers, pedestrians (for context) |
| `swarm_robot` | Swarm/collective robot | Coordinated micro-robots, swarm systems |
| `exoskeleton` | Powered exoskeleton | Industrial exoskeletons, medical assist devices |
| `telepresence_robot` | Telepresence/remote presence robot | Remote collaboration, telemedicine robots |
| `cleaning_robot` | Commercial cleaning robot | Floor scrubbers, vacuum robots, disinfection |
| `hospitality_robot` | Hospitality/service robot | Hotel delivery, restaurant service, concierge |
| `retail_robot` | Retail automation robot | Inventory scanning, shelf stocking, customer assist |
| `mining_robot` | Mining autonomous system | Underground/surface mining, tunnel boring |
| `forestry_robot` | Forestry autonomous system | Tree planting, logging, forest monitoring |
| `space_robot` | Space autonomous system | Orbital servicing, planetary rovers |
| `underwater_robot` | Underwater robot (ROV/AUV) | Subsea inspection, research, salvage |
| `custom.*` | Vendor-defined source type | Platform-specific |

---

## Domain Schemas

### 1. Identity Domain

Identifies the source and its organizational context.

```json
{
  "identity": {
    "source_id": "robot-001",
    "source_type": "amr",
    "source_name": "Picker Alpha",
    "platform": "locus_robotics",
    "platform_version": "3.2.1",
    "firmware_version": "2024.12.01",
    "hardware_revision": "rev-c",
    "serial_number": "LR-2024-00001234",
    "fleet_id": "warehouse-east-fleet-1",
    "site_id": "site-chicago-dc1",
    "zone_id": "zone-aisle-7",
    "organization_id": "org-acme-corp",
    "tags": ["picker", "high-priority", "shift-1"]
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `source_id` | string | Unique source identifier (required) |
| `source_type` | string | Source type classification (required) |
| `source_name` | string | Human-readable name |
| `platform` | string | Platform/manufacturer identifier |
| `platform_version` | string | Platform software version |
| `firmware_version` | string | Firmware version |
| `hardware_revision` | string | Hardware revision |
| `serial_number` | string | Manufacturer serial number |
| `fleet_id` | string | Fleet grouping identifier |
| `site_id` | string | Physical site/facility identifier |
| `zone_id` | string | Current operational zone |
| `organization_id` | string | Customer/tenant organization |
| `tags` | array[string] | Arbitrary classification tags |

---

### 2. Location Domain

Physical location and coordinate systems.

```json
{
  "location": {
    "coordinate_system": "wgs84",
    "latitude": 41.8781,
    "longitude": -87.6298,
    "altitude_m": 182.5,
    "altitude_reference": "msl",
    "horizontal_accuracy_m": 0.5,
    "vertical_accuracy_m": 1.0,
    "heading_deg": 45.0,
    "heading_reference": "true_north",
    "floor": 2,
    "building": "warehouse-a",
    "local": {
      "coordinate_frame": "map",
      "x_m": 15.234,
      "y_m": 8.567,
      "z_m": 0.0,
      "roll_deg": 0.0,
      "pitch_deg": 0.0,
      "yaw_deg": 45.0
    },
    "grid": {
      "grid_id": "warehouse-grid-1",
      "cell_x": 15,
      "cell_y": 8,
      "cell_size_m": 1.0
    },
    "semantic": {
      "area": "picking-zone-a",
      "aisle": "A7",
      "position": "rack-15-slot-3"
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `coordinate_system` | string | Coordinate system: `wgs84`, `utm`, `local`, `grid` |
| `latitude` | float | WGS84 latitude (degrees) |
| `longitude` | float | WGS84 longitude (degrees) |
| `altitude_m` | float | Altitude (meters) |
| `altitude_reference` | string | Altitude reference: `msl`, `agl`, `ellipsoid` |
| `horizontal_accuracy_m` | float | Horizontal position accuracy (meters) |
| `vertical_accuracy_m` | float | Vertical position accuracy (meters) |
| `heading_deg` | float | Heading (degrees, 0-360) |
| `heading_reference` | string | Heading reference: `true_north`, `magnetic_north`, `grid_north` |
| `floor` | integer | Building floor number |
| `building` | string | Building identifier |
| `local` | object | Local coordinate frame position |
| `local.coordinate_frame` | string | Frame ID (e.g., `map`, `odom`, `base_link`) |
| `local.x_m`, `y_m`, `z_m` | float | Position in local frame (meters) |
| `local.roll_deg`, `pitch_deg`, `yaw_deg` | float | Orientation in local frame (degrees) |
| `grid` | object | Grid-based position |
| `semantic` | object | Semantic location labels |

---

### 3. Motion Domain

Velocity, acceleration, and movement state.

```json
{
  "motion": {
    "linear_velocity": {
      "x_mps": 1.2,
      "y_mps": 0.0,
      "z_mps": 0.0,
      "speed_mps": 1.2
    },
    "angular_velocity": {
      "roll_dps": 0.0,
      "pitch_dps": 0.0,
      "yaw_dps": 5.5
    },
    "linear_acceleration": {
      "x_mps2": 0.1,
      "y_mps2": 0.0,
      "z_mps2": 9.81
    },
    "angular_acceleration": {
      "roll_dps2": 0.0,
      "pitch_dps2": 0.0,
      "yaw_dps2": 1.0
    },
    "odometry": {
      "distance_traveled_m": 1523.45,
      "distance_session_m": 234.56
    },
    "motion_state": "moving_forward",
    "commanded_velocity": {
      "linear_mps": 1.5,
      "angular_dps": 0.0
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `linear_velocity` | object | Linear velocity components |
| `linear_velocity.speed_mps` | float | Scalar speed (m/s) |
| `angular_velocity` | object | Angular velocity (deg/s) |
| `linear_acceleration` | object | Linear acceleration (m/s²) |
| `angular_acceleration` | object | Angular acceleration (deg/s²) |
| `odometry.distance_traveled_m` | float | Total distance since reset (m) |
| `odometry.distance_session_m` | float | Distance this session (m) |
| `motion_state` | string | Motion classification (see Motion States) |
| `commanded_velocity` | object | Commanded/target velocity |

**Motion States:** `stationary`, `moving_forward`, `moving_backward`, `turning_left`, `turning_right`, `rotating_in_place`, `ascending`, `descending`, `hovering`, `docking`, `undocking`

---

### 4. Power Domain

Battery, charging, and energy management.

```json
{
  "power": {
    "battery": {
      "state_of_charge_pct": 78.5,
      "state_of_health_pct": 95.0,
      "voltage_v": 48.2,
      "current_a": -12.5,
      "power_w": -602.5,
      "temperature_c": 32.0,
      "time_to_empty_min": 95,
      "time_to_full_min": null,
      "cycle_count": 342,
      "chemistry": "lifepo4",
      "capacity_ah": 100.0,
      "capacity_remaining_ah": 78.5
    },
    "charging": {
      "is_charging": false,
      "is_plugged_in": false,
      "charger_id": null,
      "charging_power_w": 0,
      "charging_mode": null
    },
    "power_state": "discharging",
    "power_consumption_w": 602.5,
    "power_budget_pct": 45.0,
    "energy_regenerated_wh": 12.3
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `battery.state_of_charge_pct` | float | Current charge level (0-100%) |
| `battery.state_of_health_pct` | float | Battery health (0-100%) |
| `battery.voltage_v` | float | Battery voltage (V) |
| `battery.current_a` | float | Current draw (A, negative = discharging) |
| `battery.temperature_c` | float | Battery temperature (°C) |
| `battery.time_to_empty_min` | integer | Estimated time to empty (minutes) |
| `battery.chemistry` | string | Battery chemistry type |
| `charging.is_charging` | boolean | Currently charging |
| `charging.charger_id` | string | Connected charger identifier |
| `power_state` | string | Power state classification |
| `power_consumption_w` | float | Current power consumption (W) |

**Power States:** `discharging`, `charging`, `charged`, `hibernating`, `emergency_power`, `external_power`

---

### 5. Operational State Domain

High-level operational mode and task status.

```json
{
  "operational": {
    "mode": "autonomous",
    "state": "executing_task",
    "sub_state": "navigating_to_goal",
    "availability": "available",
    "enabled": true,
    "e_stop_active": false,
    "safety_mode": "normal",
    "uptime_sec": 28800,
    "task": {
      "task_id": "task-2026-0001234",
      "task_type": "pick_and_place",
      "task_state": "in_progress",
      "task_priority": 5,
      "task_started_at": "2026-01-02T10:30:00Z",
      "task_eta": "2026-01-02T10:35:00Z",
      "task_progress_pct": 65.0,
      "task_source": "wms-integration",
      "task_payload": {
        "pick_location": "A7-15-3",
        "drop_location": "staging-1"
      }
    },
    "queue": {
      "queued_tasks": 3,
      "next_task_id": "task-2026-0001235"
    },
    "errors": [
      {
        "error_code": "NAV-001",
        "error_message": "Path blocked by obstacle",
        "error_severity": "warning",
        "error_timestamp": "2026-01-02T10:32:15Z"
      }
    ]
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `mode` | string | Operational mode (see Modes) |
| `state` | string | Current state (see States) |
| `sub_state` | string | Detailed sub-state |
| `availability` | string | Availability for new tasks |
| `enabled` | boolean | System enabled/disabled |
| `e_stop_active` | boolean | Emergency stop engaged |
| `safety_mode` | string | Current safety mode |
| `uptime_sec` | integer | System uptime (seconds) |
| `task` | object | Current task details |
| `queue` | object | Task queue status |
| `errors` | array | Active errors/warnings |

**Modes:** `autonomous`, `manual`, `teleoperated`, `semi_autonomous`, `collaborative`, `learning`, `maintenance`, `emergency`, `idle`, `standby`, `off`

**States:** `idle`, `executing_task`, `waiting`, `charging`, `error`, `maintenance`, `emergency_stop`, `initializing`, `shutting_down`, `paused`

---

### 6. Navigation Domain

Path planning, localization, and navigation status.

```json
{
  "navigation": {
    "localization": {
      "status": "localized",
      "confidence": 0.98,
      "method": "amcl",
      "map_id": "warehouse-east-v3",
      "pose_covariance": [0.01, 0, 0, 0, 0.01, 0, 0, 0, 0.02]
    },
    "slam": {
      "active": false,
      "mode": "localization_only",
      "map_quality": 0.95,
      "loop_closures": 42,
      "keyframes": 1250,
      "map_size_mb": 125.5
    },
    "path": {
      "has_path": true,
      "path_length_m": 15.7,
      "path_eta_sec": 12.5,
      "waypoints_remaining": 3,
      "path_blocked": false,
      "replanning": false
    },
    "goal": {
      "goal_id": "goal-001",
      "goal_x_m": 25.0,
      "goal_y_m": 12.0,
      "goal_yaw_deg": 90.0,
      "distance_to_goal_m": 8.3,
      "goal_type": "pickup"
    },
    "obstacles": {
      "nearest_obstacle_m": 2.5,
      "obstacle_count": 3,
      "dynamic_obstacles": 1,
      "static_obstacles": 2
    },
    "costmap": {
      "inflation_radius_m": 0.5,
      "robot_radius_m": 0.3
    },
    "multi_floor": {
      "current_floor": 1,
      "target_floor": 2,
      "floor_transition_method": "elevator",
      "floor_transition_status": "awaiting_elevator",
      "floors_in_mission": [1, 2]
    },
    "semantic_map": {
      "current_region": "warehouse-zone-a",
      "region_type": "storage",
      "nearby_pois": [
        {"poi_id": "charger-01", "type": "charging_station", "distance_m": 5.2},
        {"poi_id": "door-A3", "type": "door", "distance_m": 8.1}
      ],
      "lane_id": "lane-north-7",
      "allowed_regions": ["zone-a", "zone-b", "corridor-1"],
      "restricted_regions": ["zone-c", "maintenance-area"]
    },
    "planner": {
      "global_planner": "navfn",
      "local_planner": "dwb",
      "behavior_tree": "navigate_to_pose.xml",
      "recovery_active": false,
      "recovery_behavior": null
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `localization.status` | string | Status: `not_localized`, `localizing`, `localized`, `lost` |
| `localization.method` | string | Method: `amcl`, `slam`, `gps`, `uwb`, `fusion` |
| `slam` | object | SLAM system status when active |
| `slam.mode` | string | Mode: `mapping`, `localization_only`, `mapping_and_localization` |
| `path` | object | Current path status |
| `goal` | object | Active navigation goal |
| `obstacles` | object | Detected obstacles summary |
| `costmap` | object | Costmap configuration |
| `multi_floor` | object | Multi-floor navigation status |
| `semantic_map` | object | Semantic/topological map context |
| `planner` | object | Active planner configuration |

---

### 7. Perception Domain

Sensor readings and environmental perception.

```json
{
  "perception": {
    "lidar": [
      {
        "sensor_id": "lidar_front",
        "status": "ok",
        "min_range_m": 0.1,
        "max_range_m": 30.0,
        "scan_rate_hz": 15.0,
        "points_per_scan": 1800,
        "nearest_point_m": 2.3,
        "fov_deg": 270.0
      }
    ],
    "cameras": [
      {
        "sensor_id": "camera_front",
        "status": "ok",
        "resolution": "1920x1080",
        "fps": 30,
        "exposure_mode": "auto",
        "type": "rgb"
      }
    ],
    "depth_sensors": [
      {
        "sensor_id": "depth_front",
        "status": "ok",
        "min_range_m": 0.3,
        "max_range_m": 10.0,
        "type": "stereo"
      }
    ],
    "thermal_cameras": [
      {
        "sensor_id": "thermal_front",
        "status": "ok",
        "resolution": "640x480",
        "fps": 9,
        "min_temp_c": -20.0,
        "max_temp_c": 150.0,
        "hotspot_detected": false,
        "hotspot_temp_c": null
      }
    ],
    "event_cameras": [
      {
        "sensor_id": "event_cam_front",
        "status": "ok",
        "resolution": "1280x720",
        "event_rate_keps": 150.0,
        "dynamic_range_db": 120
      }
    ],
    "tactile_sensors": [
      {
        "sensor_id": "tactile_gripper",
        "status": "ok",
        "contact_detected": true,
        "pressure_kpa": 25.0,
        "slip_detected": false,
        "texture_class": "smooth"
      }
    ],
    "ultrasonic": [
      {
        "sensor_id": "us_rear_left",
        "status": "ok",
        "range_m": 1.2,
        "min_range_m": 0.02,
        "max_range_m": 4.0
      }
    ],
    "radar": [
      {
        "sensor_id": "radar_front",
        "status": "ok",
        "detections": 5,
        "max_range_m": 100.0,
        "type": "fmcw",
        "velocity_measurement": true
      }
    ],
    "imu": {
      "sensor_id": "imu_main",
      "status": "ok",
      "orientation_deg": {"roll": 0.1, "pitch": -0.2, "yaw": 45.3},
      "angular_velocity_dps": {"x": 0.0, "y": 0.0, "z": 5.5},
      "linear_acceleration_mps2": {"x": 0.1, "y": 0.0, "z": 9.81},
      "temperature_c": 28.5
    },
    "gps": {
      "sensor_id": "gps_main",
      "status": "ok",
      "fix_type": "rtk_fixed",
      "satellites_used": 18,
      "hdop": 0.8,
      "vdop": 1.2
    },
    "uwb": [
      {
        "sensor_id": "uwb_main",
        "status": "ok",
        "anchors_detected": 4,
        "position_accuracy_m": 0.1,
        "ranging_mode": "twr"
      }
    ],
    "magnetometer": {
      "sensor_id": "mag_main",
      "status": "ok",
      "heading_deg": 45.2,
      "field_strength_ut": 48.5,
      "calibration_status": "calibrated"
    },
    "barometer": {
      "sensor_id": "baro_main",
      "status": "ok",
      "pressure_hpa": 1013.25,
      "altitude_estimate_m": 185.0
    },
    "wheel_encoders": [
      {
        "sensor_id": "enc_left",
        "status": "ok",
        "ticks": 1234567,
        "velocity_rpm": 120,
        "direction": "forward"
      }
    ],
    "detections": [
      {
        "detection_id": "det-001",
        "object_id": "obj-789",
        "tracking_id": "track-001",
        "class": "pallet",
        "object_type": "pallet",
        "confidence": 0.95,
        "distance_m": 3.2,
        "bearing_deg": 15.0,
        "velocity_mps": 0.0,
        "bounding_box": {"x": 100, "y": 50, "w": 120, "h": 80},
        "dimensions_m": { "length": 1.2, "width": 0.8, "height": 0.15 },
        "pose": {
          "x_m": 4.5,
          "y_m": 2.1,
          "z_m": 0.0,
          "yaw_deg": 90.0
        },
        "frame_id": "map"
      },
      {
        "detection_id": "det-002",
        "tracking_id": "track-002",
        "class": "person",
        "confidence": 0.92,
        "distance_m": 5.1,
        "bearing_deg": -30.0,
        "velocity_mps": 1.1,
        "bounding_box": {"x": 200, "y": 50, "w": 80, "h": 200},
        "pose_estimation": {
          "skeleton_detected": true,
          "body_orientation_deg": 180
        }
      }
    ],
    "semantic_segmentation": {
      "model_id": "segnet-v2",
      "classes_detected": ["floor", "wall", "person", "forklift", "pallet"],
      "drivable_area_pct": 75.0
    },
    "point_cloud": {
      "source": "lidar_front",
      "points_count": 65000,
      "frame_id": "base_link",
      "timestamp": "2026-01-02T10:34:58.123456Z"
    },
    "environment": {
      "temperature_c": 22.0,
      "humidity_pct": 45.0,
      "light_lux": 350,
      "noise_db": 65,
      "air_quality_aqi": 42,
      "co2_ppm": 420,
      "dust_ugm3": 15.0
    }
  }
}
```

---

### 8. Safety Domain

Safety-related status and events.

```json
{
  "safety": {
    "safety_state": "normal",
    "e_stop": {
      "active": false,
      "source": null,
      "timestamp": null
    },
    "safety_zones": {
      "protective_stop_active": false,
      "reduced_speed_active": true,
      "current_zone_type": "human_collaboration",
      "zone_speed_limit_mps": 0.5
    },
    "proximity": {
      "nearest_human_m": 3.2,
      "nearest_robot_m": 8.5,
      "nearest_obstacle_m": 2.3,
      "collision_imminent": false,
      "time_to_collision_sec": null
    },
    "bumpers": {
      "front_triggered": false,
      "rear_triggered": false
    },
    "safety_lidar": {
      "protective_field_clear": true,
      "warning_field_clear": false
    },
    "force_torque": {
      "contact_detected": false,
      "contact_force_n": 0.0,
      "force_limit_n": 150.0
    },
    "violations": [
      {
        "violation_id": "viol-001",
        "rule_id": "speed-limit-zone-a",
        "violation_type": "speed_limit_exceeded",
        "severity": "warning",
        "timestamp": "2026-01-02T10:32:00Z",
        "details": {
          "limit_mps": 0.5,
          "actual_mps": 0.7
        }
      }
    ],
    "safety_score": 95.0,
    "collaborative_operation": {
      "enabled": true,
      "operation_mode": "speed_separation_monitoring",
      "safety_config_checksum": "A7F3B2E9",
      "config_last_verified": "2026-01-12T08:00:00Z",
      "mode_transition_allowed": true,
      "speed_separation": {
        "active": true,
        "min_protective_separation_m": 0.5,
        "current_separation_m": 1.8,
        "separation_violation": false,
        "max_tcp_speed_mps": 0.25,
        "current_tcp_speed_mps": 0.15,
        "max_joint_speed_pct": 50,
        "stopping_time_ms": 150,
        "stopping_distance_m": 0.05,
        "human_approach_speed_mps": 1.6,
        "calculation_method": "iso_ts_15066_annex_a"
      },
      "power_force_limits": {
        "max_static_force_n": 140.0,
        "max_transient_force_n": 150.0,
        "max_pressure_pa": 110000,
        "max_power_w": 80.0,
        "current_force_n": 0.0,
        "current_power_w": 0.0,
        "limit_exceeded": false
      },
      "contact_event": {
        "contact_detected": false,
        "contact_type": null,
        "body_region": null,
        "measured_force_n": 0.0,
        "measured_pressure_pa": 0.0,
        "contact_duration_ms": 0,
        "limit_exceeded": false,
        "timestamp": null
      },
      "body_region_limits": {
        "skull_face": {
          "max_quasi_static_force_n": 130,
          "max_quasi_static_pressure_pa": 110000,
          "max_transient_force_n": 130,
          "max_transient_power_w": 65
        },
        "forehead": {
          "max_quasi_static_force_n": 130,
          "max_quasi_static_pressure_pa": 110000,
          "max_transient_force_n": 130,
          "max_transient_power_w": 65
        },
        "neck": {
          "max_quasi_static_force_n": 140,
          "max_quasi_static_pressure_pa": 110000,
          "max_transient_force_n": 150,
          "max_transient_power_w": 75
        },
        "back_shoulders": {
          "max_quasi_static_force_n": 210,
          "max_quasi_static_pressure_pa": 110000,
          "max_transient_force_n": 210,
          "max_transient_power_w": 105
        },
        "chest": {
          "max_quasi_static_force_n": 140,
          "max_quasi_static_pressure_pa": 110000,
          "max_transient_force_n": 140,
          "max_transient_power_w": 70
        },
        "abdomen_pelvis": {
          "max_quasi_static_force_n": 140,
          "max_quasi_static_pressure_pa": 110000,
          "max_transient_force_n": 140,
          "max_transient_power_w": 70
        },
        "upper_arms_elbows": {
          "max_quasi_static_force_n": 150,
          "max_quasi_static_pressure_pa": 110000,
          "max_transient_force_n": 150,
          "max_transient_power_w": 75
        },
        "forearms_hands": {
          "max_quasi_static_force_n": 140,
          "max_quasi_static_pressure_pa": 110000,
          "max_transient_force_n": 160,
          "max_transient_power_w": 80
        },
        "thighs_knees": {
          "max_quasi_static_force_n": 220,
          "max_quasi_static_pressure_pa": 110000,
          "max_transient_force_n": 220,
          "max_transient_power_w": 110
        },
        "lower_legs": {
          "max_quasi_static_force_n": 220,
          "max_quasi_static_pressure_pa": 110000,
          "max_transient_force_n": 220,
          "max_transient_power_w": 110
        }
      },
      "monitored_stop": {
        "active": false,
        "all_axes_stationary": true,
        "position_monitoring_active": true,
        "max_position_deviation_mm": 0.5,
        "stop_category": "category_2"
      },
      "workspace_monitoring": {
        "collaborative_workspace_active": true,
        "workspace_id": "cobot_cell_01",
        "humans_in_workspace": 1,
        "robot_stopped_for_human": false,
        "workspace_boundaries_m": {
          "x_min": -1.5,
          "x_max": 1.5,
          "y_min": -1.5,
          "y_max": 1.5,
          "z_min": 0.0,
          "z_max": 2.0
        }
      }
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `safety_state` | string | Overall safety status: `normal`, `warning`, `protective_stop`, `emergency_stop`, `fault` |
| `e_stop` | object | Emergency stop status and metadata |
| `safety_zones` | object | Safety zone status for protected/warning zones |
| `proximity` | object | Proximity monitoring to humans, robots, obstacles |
| `bumpers` | object | Physical bumper sensor status |
| `safety_lidar` | object | Safety-rated LiDAR field status |
| `force_torque` | object | Force/torque contact detection |
| `violations` | array | Active safety violations/warnings |
| `interventions` | array | Safety-function interventions on a controller's commands (`safety.intervention` events); see [Safety Interventions](#safety-interventions) |
| `safety_score` | float | Overall safety score (0-100) |
| `collaborative_operation` | object | Collaborative robot operation per ANSI/RIA R15.06, RIA TR R15.606, ISO/TS 15066 |
| `collaborative_operation.enabled` | boolean | Collaborative operation capability enabled |
| `collaborative_operation.operation_mode` | string | Current collaborative operation mode (see Collaborative Operation Modes) |
| `collaborative_operation.safety_config_checksum` | string | Unique identifier for safety parameter configuration (RIA TR R15.606 Section 5.4.2) |
| `collaborative_operation.config_last_verified` | string | ISO 8601 timestamp of last safety configuration verification |
| `collaborative_operation.mode_transition_allowed` | boolean | Whether mode transitions are currently allowed |
| `collaborative_operation.speed_separation` | object | Speed and separation monitoring (ANSI/RIA R15.06 Part 1 Section 5.10.4) |
| `collaborative_operation.speed_separation.min_protective_separation_m` | float | Minimum protective separation distance (meters) |
| `collaborative_operation.speed_separation.current_separation_m` | float | Current separation distance to nearest human (meters) |
| `collaborative_operation.speed_separation.max_tcp_speed_mps` | float | Maximum tool center point speed (m/s) |
| `collaborative_operation.speed_separation.stopping_time_ms` | float | Robot stopping time (milliseconds) |
| `collaborative_operation.power_force_limits` | object | Power and force limiting (ANSI/RIA R15.06 Part 1 Section 5.10.5) |
| `collaborative_operation.power_force_limits.max_static_force_n` | float | Maximum quasi-static contact force (Newtons) |
| `collaborative_operation.power_force_limits.max_transient_force_n` | float | Maximum transient contact force (Newtons) |
| `collaborative_operation.power_force_limits.max_pressure_pa` | float | Maximum contact pressure (Pascals) |
| `collaborative_operation.contact_event` | object | Contact event detection and classification |
| `collaborative_operation.contact_event.contact_type` | string | Contact type: `quasi_static` (clamping), `transient` (free body) |
| `collaborative_operation.contact_event.body_region` | string | Body region contacted (see Body Regions) |
| `collaborative_operation.body_region_limits` | object | Per-body-region biomechanical limits per ISO/TS 15066 Annex A Table A.2 |
| `collaborative_operation.monitored_stop` | object | Safety-rated monitored stop (ANSI/RIA R15.06 Part 1 Section 5.10.2) |
| `collaborative_operation.monitored_stop.all_axes_stationary` | boolean | All robot axes confirmed stationary |
| `collaborative_operation.monitored_stop.position_monitoring_active` | boolean | Continuous position monitoring active |
| `collaborative_operation.workspace_monitoring` | object | Collaborative workspace monitoring |
| `collaborative_operation.workspace_monitoring.humans_in_workspace` | integer | Number of humans detected in collaborative workspace |

**Collaborative Operation Modes:** (per ANSI/RIA R15.06-2012 and RIA TR R15.606-2016)
- `safety_rated_monitored_stop`: Robot in verified stopped state, human can enter workspace
- `hand_guiding`: Human manually guides robot via teach pendant or direct contact
- `speed_separation_monitoring`: Robot and human work concurrently with maintained separation and speed limits
- `power_force_limiting`: Robot and human can have physical contact within biomechanical limits

**Body Regions:** (per ISO/TS 15066 Annex A Table A.1)
- `skull_face`: Skull and face (except forehead)
- `forehead`: Forehead region
- `neck`: Neck region (high risk)
- `back_shoulders`: Back and shoulders
- `chest`: Chest region (moderate risk)
- `abdomen_pelvis`: Abdomen and pelvis (moderate risk)
- `upper_arms_elbows`: Upper arms and elbow joints
- `forearms_hands`: Forearms and hands (most common contact)
- `thighs_knees`: Thighs and knee joints
- `lower_legs`: Lower legs and shins

---

### 9. Actuators Domain

Motor, joint, and actuator status.

```json
{
  "actuators": {
    "drive_motors": [
      {
        "motor_id": "motor_left",
        "status": "ok",
        "position_rad": null,
        "velocity_rpm": 120,
        "torque_nm": 5.2,
        "current_a": 8.5,
        "temperature_c": 45.0,
        "duty_cycle_pct": 60.0
      },
      {
        "motor_id": "motor_right",
        "status": "ok",
        "velocity_rpm": 118,
        "torque_nm": 5.1,
        "current_a": 8.3,
        "temperature_c": 44.0,
        "duty_cycle_pct": 58.0
      }
    ],
    "joints": [
      {
        "joint_id": "joint_1",
        "joint_name": "shoulder_pan",
        "joint_type": "revolute",
        "status": "ok",
        "position_rad": 1.57,
        "velocity_radps": 0.0,
        "effort_nm": 0.0,
        "temperature_c": 35.0,
        "position_error_rad": 0.001,
        "min_limit_rad": -3.14,
        "max_limit_rad": 3.14,
        "at_limit": false
      }
    ],
    "grippers": [
      {
        "gripper_id": "gripper_main",
        "gripper_type": "parallel_jaw",
        "status": "ok",
        "state": "closed",
        "position_mm": 0.0,
        "force_n": 25.0,
        "object_detected": true,
        "max_aperture_mm": 85.0,
        "max_force_n": 100.0
      }
    ],
    "suction": [
      {
        "suction_id": "suction_main",
        "status": "ok",
        "vacuum_active": true,
        "vacuum_level_kpa": -80.0,
        "object_detected": true,
        "leak_detected": false,
        "cups": 4,
        "cups_sealed": 4
      }
    ],
    "lifts": [
      {
        "lift_id": "lift_main",
        "lift_type": "scissor",
        "status": "ok",
        "height_m": 0.8,
        "height_pct": 50.0,
        "load_kg": 15.0,
        "max_load_kg": 50.0,
        "max_height_m": 1.6,
        "velocity_mps": 0.0
      }
    ],
    "conveyors": [
      {
        "conveyor_id": "conveyor_top",
        "status": "ok",
        "running": true,
        "speed_mps": 0.3,
        "direction": "forward",
        "load_detected": true
      }
    ],
    "steering": [
      {
        "steering_id": "steering_front",
        "status": "ok",
        "angle_deg": 15.0,
        "target_angle_deg": 15.0,
        "steering_type": "ackermann",
        "max_angle_deg": 35.0
      }
    ],
    "hydraulics": [
      {
        "system_id": "hydraulic_main",
        "status": "ok",
        "pressure_bar": 200.0,
        "max_pressure_bar": 250.0,
        "fluid_level_pct": 95.0,
        "fluid_temperature_c": 55.0,
        "pump_running": true,
        "cylinders": [
          {
            "cylinder_id": "boom_extend",
            "position_pct": 45.0,
            "force_kn": 50.0,
            "extending": false
          }
        ]
      }
    ],
    "pneumatics": [
      {
        "system_id": "pneumatic_main",
        "status": "ok",
        "pressure_bar": 6.0,
        "max_pressure_bar": 8.0,
        "compressor_running": false,
        "air_consumption_lpm": 15.0,
        "valves": [
          {
            "valve_id": "gripper_close",
            "state": "energized",
            "type": "5_2_way"
          }
        ]
      }
    ],
    "propellers": [
      {
        "propeller_id": "prop_front_left",
        "status": "ok",
        "rpm": 5500,
        "thrust_n": 12.5,
        "power_w": 150.0,
        "temperature_c": 45.0
      }
    ],
    "tracks": [
      {
        "track_id": "track_left",
        "status": "ok",
        "velocity_mps": 0.8,
        "tension_ok": true,
        "wear_pct": 15.0
      }
    ],
    "legs": [
      {
        "leg_id": "leg_front_left",
        "status": "ok",
        "ground_contact": true,
        "force_n": 250.0,
        "joints": [
          {"joint": "hip", "angle_deg": 45.0},
          {"joint": "knee", "angle_deg": 90.0},
          {"joint": "ankle", "angle_deg": 15.0}
        ],
        "gait_phase": "stance"
      }
    ],
    "wheels": [
      {
        "wheel_id": "wheel_front_left",
        "status": "ok",
        "velocity_rpm": 60,
        "steering_angle_deg": 0.0,
        "traction": "ok",
        "pressure_bar": 2.4,
        "wear_pct": 10.0
      }
    ]
  }
}
```

---

### 10. Communication Domain

Network, fleet, and integration status.

```json
{
  "communication": {
    "network": {
      "connected": true,
      "connection_type": "wifi",
      "ssid": "warehouse-iot",
      "signal_strength_dbm": -65,
      "ip_address": "192.168.1.101",
      "mac_address": "AA:BB:CC:DD:EE:FF",
      "latency_ms": 15,
      "bandwidth_mbps": 50.0,
      "packet_loss_pct": 0.1
    },
    "cellular": {
      "connected": false,
      "carrier": null,
      "signal_strength_dbm": null,
      "technology": null
    },
    "fleet": {
      "fleet_connected": true,
      "fleet_manager_id": "fleet-mgr-1",
      "last_heartbeat": "2026-01-02T10:34:55Z",
      "assigned_dispatcher": "dispatcher-east"
    },
    "integrations": [
      {
        "integration_id": "wms-sap",
        "status": "connected",
        "last_sync": "2026-01-02T10:34:50Z"
      }
    ],
    "vendor_extensions": {
      "agent_version": "1.2.0",
      "connected": true,
      "buffer_size": 150,
      "buffer_capacity": 10000,
      "last_upload": "2026-01-02T10:34:58Z",
      "upload_rate_eps": 10.0
    }
  }
}
```

---

### 11. Compute Domain

Onboard compute and resource utilization.

```json
{
  "compute": {
    "cpu": {
      "usage_pct": 45.0,
      "temperature_c": 55.0,
      "frequency_mhz": 2400,
      "cores": 8
    },
    "memory": {
      "used_mb": 4096,
      "total_mb": 16384,
      "usage_pct": 25.0
    },
    "gpu": {
      "usage_pct": 30.0,
      "memory_used_mb": 2048,
      "memory_total_mb": 8192,
      "temperature_c": 60.0
    },
    "storage": {
      "used_gb": 50.0,
      "total_gb": 256.0,
      "usage_pct": 19.5
    },
    "processes": {
      "navigation_stack": {"status": "running", "cpu_pct": 15.0, "memory_mb": 512},
      "perception": {"status": "running", "cpu_pct": 20.0, "memory_mb": 1024},
      "planner": {"status": "running", "cpu_pct": 5.0, "memory_mb": 256}
    },
    "ros": {
      "ros_version": "humble",
      "node_count": 25,
      "topic_count": 150,
      "master_connected": true
    }
  }
}
```

---

### 12. AI/Reasoning Domain

AI model decisions, confidence, and explainability.

```json
{
  "ai": {
    "models": [
      {
        "model_id": "nav-planner-v3",
        "model_type": "path_planning",
        "model_version": "3.2.1",
        "status": "active",
        "inference_time_ms": 12.5,
        "last_inference": "2026-01-02T10:34:58Z"
      },
      {
        "model_id": "object-detector-v2",
        "model_type": "perception",
        "model_version": "2.1.0",
        "status": "active",
        "inference_time_ms": 33.0,
        "fps": 30
      }
    ],
    "decisions": [
      {
        "decision_id": "dec-001",
        "timestamp": "2026-01-02T10:34:58Z",
        "model_id": "nav-planner-v3",
        "decision_type": "path_selection",
        "decision": "path_b",
        "confidence": 0.92,
        "alternatives": [
          {"option": "path_a", "score": 0.85},
          {"option": "path_c", "score": 0.78}
        ],
        "factors": [
          {"factor": "distance", "weight": 0.4, "value": 0.9},
          {"factor": "congestion", "weight": 0.3, "value": 0.95},
          {"factor": "battery", "weight": 0.3, "value": 0.88}
        ],
        "human_override": false
      }
    ],
    "anomalies": [
      {
        "anomaly_id": "anom-001",
        "timestamp": "2026-01-02T10:30:00Z",
        "anomaly_type": "behavior_deviation",
        "severity": "low",
        "description": "Unusual dwell time at location",
        "confidence": 0.75
      }
    ]
  }
}
```

---

### 13. Maintenance Domain

Health, diagnostics, and maintenance tracking.

```json
{
  "maintenance": {
    "health_score": 92.0,
    "diagnostics": [
      {
        "component": "motor_left",
        "status": "ok",
        "health_pct": 95.0,
        "last_checked": "2026-01-02T08:00:00Z",
        "predicted_failure": null
      },
      {
        "component": "battery_pack",
        "status": "warning",
        "health_pct": 78.0,
        "last_checked": "2026-01-02T08:00:00Z",
        "predicted_failure": "2026-03-15",
        "recommendation": "Schedule battery replacement"
      }
    ],
    "maintenance_due": [
      {
        "maintenance_type": "wheel_inspection",
        "due_date": "2026-01-15",
        "due_hours": 50,
        "priority": "medium"
      }
    ],
    "maintenance_history": [
      {
        "maintenance_id": "maint-001",
        "maintenance_type": "software_update",
        "performed_at": "2026-01-01T06:00:00Z",
        "performed_by": "tech-042",
        "notes": "Updated navigation stack to v3.2.1"
      }
    ],
    "operating_hours": 2450.5,
    "operating_hours_since_maintenance": 150.5
  }
}
```

---

### 14. Context Domain

External context and environmental factors.

```json
{
  "context": {
    "time": {
      "local_time": "2026-01-02T04:35:00-06:00",
      "timezone": "America/Chicago",
      "shift": "morning",
      "is_peak_hours": true
    },
    "facility": {
      "facility_id": "warehouse-chicago-1",
      "facility_type": "distribution_center",
      "operational_status": "normal",
      "occupancy_pct": 65.0
    },
    "weather": {
      "condition": "clear",
      "temperature_c": -5.0,
      "humidity_pct": 35.0,
      "wind_speed_mps": 3.0
    },
    "traffic": {
      "congestion_level": "medium",
      "robots_in_zone": 5,
      "humans_in_zone": 3
    },
    "events": [
      {
        "event_type": "dock_door_open",
        "event_id": "door-3",
        "timestamp": "2026-01-02T10:30:00Z"
      }
    ]
  }
}
```

---

### 15. Payload/Cargo Domain

Cargo, payload, and load management for logistics and delivery robots.

```json
{
  "payload": {
    "load_status": "loaded",
    "total_weight_kg": 25.5,
    "max_capacity_kg": 50.0,
    "center_of_gravity": {
      "x_m": 0.1,
      "y_m": 0.0,
      "z_m": 0.3
    },
    "compartments": [
      {
        "compartment_id": "main",
        "status": "occupied",
        "weight_kg": 25.5,
        "volume_used_pct": 60.0,
        "door_state": "closed",
        "locked": true,
        "temperature_c": 4.0,
        "temperature_setpoint_c": 4.0,
        "humidity_pct": 45.0
      }
    ],
    "items": [
      {
        "object_id": "obj-456",
        "item_id": "ORD-2026-00789",
        "object_type": "package",
        "object_class": "cardboard_box",
        "weight_kg": 5.2,
        "dimensions_m": { "length": 0.4, "width": 0.3, "height": 0.2 },
        "loaded_at": "2026-01-02T10:15:00Z",
        "destination": "dock-5",
        "fragile": false,
        "temperature_sensitive": true,
        "barcode": "1234567890123",
        "rfid_tag": "RFID-ABC-123",
        "asset_id": "ASSET-00123"
      }
    ],
    "load_shifted": false,
    "overweight": false,
    "secured": true
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `load_status` | string | Load state: `empty`, `loading`, `loaded`, `unloading` |
| `total_weight_kg` | float | Total payload weight (kg) |
| `max_capacity_kg` | float | Maximum payload capacity (kg) |
| `center_of_gravity` | object | Payload center of gravity offset |
| `compartments` | array | Individual storage compartments |
| `compartments[].temperature_c` | float | Compartment temperature for cold chain |
| `items` | array | Individual cargo items/packages (see `object_ref`) |
| `items[].object_id` | string | Session-stable ID linking to perception/manipulation |
| `items[].item_id` | string | External business identifier (WMS order, SKU, asset tag) |
| `items[].object_type` | string | Object type: `package`, `pallet`, `tote`, `bin`, `part`, etc. |
| `items[].object_class` | string | Specific classification from perception |
| `items[].dimensions_m` | object | Physical dimensions |
| `items[].asset_id` | string | Asset management system ID |
| `load_shifted` | boolean | Payload shift detected |
| `secured` | boolean | Payload properly secured |

---

### 16. Manipulation Domain

Robot arm manipulation, grasping, and end-effector state for cobots and manipulators.

```json
{
  "manipulation": {
    "arm_id": "arm_main",
    "arm_state": "moving",
    "control_mode": "position",
    "hand_guiding": {
      "active": false,
      "enabled_device_active": false,
      "max_speed_mps": 0.25,
      "force_feedback_enabled": true,
      "teaching_mode": false,
      "waypoint_recorded": false
    },
    "end_effector": {
      "effector_id": "gripper_2f",
      "effector_type": "parallel_gripper",
      "state": "grasping",
      "aperture_mm": 45.0,
      "force_n": 15.0,
      "object_detected": true,
      "tool_center_point": {
        "x_m": 0.85,
        "y_m": 0.12,
        "z_m": 0.45,
        "roll_deg": 0.0,
        "pitch_deg": 90.0,
        "yaw_deg": 45.0
      }
    },
    "workspace": {
      "in_workspace": true,
      "near_singularity": false,
      "reach_pct": 75.0,
      "collision_imminent": false,
      "restricted_zone_active": false
    },
    "motion_plan": {
      "has_plan": true,
      "plan_id": "plan-001",
      "waypoints_remaining": 5,
      "time_to_complete_sec": 2.5,
      "planner": "ompl_rrt_star"
    },
    "grasp": {
      "grasp_id": "grasp-001",
      "object_id": "obj-123",
      "item_id": "PART-A-001",
      "object_type": "part",
      "object_class": "metal_bracket",
      "tracking_id": "track-001",
      "grasp_type": "pinch",
      "grasp_quality": 0.92,
      "stable": true,
      "slip_detected": false
    },
    "tool_changer": {
      "enabled": true,
      "current_tool": "gripper_2f",
      "available_tools": ["gripper_2f", "suction_cup", "screwdriver"],
      "tool_locked": true
    },
    "force_control": {
      "enabled": true,
      "mode": "impedance",
      "target_force_n": 10.0,
      "measured_force_n": 9.8,
      "contact_detected": true
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `arm_state` | string | Arm state: `idle`, `moving`, `holding`, `collision_stop` |
| `control_mode` | string | Control mode: `position`, `velocity`, `force`, `impedance`, `hand_guiding` |
| `hand_guiding` | object | Hand guiding mode status (ANSI/RIA R15.06 Part 1 Section 5.10.3) |
| `hand_guiding.active` | boolean | Hand guiding currently active |
| `hand_guiding.enabled_device_active` | boolean | Three-position enabling device engaged (if required) |
| `hand_guiding.max_speed_mps` | float | Maximum TCP speed during hand guiding (m/s) |
| `hand_guiding.force_feedback_enabled` | boolean | Force feedback/gravity compensation active |
| `hand_guiding.teaching_mode` | boolean | Teaching/programming mode active |
| `end_effector` | object | Current end-effector status |
| `end_effector.tool_center_point` | object | TCP pose in robot frame |
| `workspace` | object | Workspace and collision status |
| `motion_plan` | object | Current motion plan status |
| `grasp` | object | Current grasp information (uses `object_ref`) |
| `grasp.object_id` | string | Session-stable ID of grasped object |
| `grasp.item_id` | string | External business identifier of grasped object |
| `grasp.tracking_id` | string | Perception tracking ID of grasped object |
| `tool_changer` | object | Automatic tool changer status |
| `force_control` | object | Force/torque control status |

---

### 17. Human-Robot Interaction (HRI) Domain

Human interaction, collaboration, and social robotics data.

```json
{
  "hri": {
    "interaction_state": "collaborative_task",
    "humans_detected": 2,
    "tracked_humans": [
      {
        "human_id": "human-001",
        "tracking_confidence": 0.95,
        "distance_m": 1.5,
        "bearing_deg": 30.0,
        "velocity_mps": 0.5,
        "body_pose": "standing",
        "attention_on_robot": true,
        "gesture_detected": "wave",
        "gesture_confidence": 0.88,
        "face_detected": true,
        "emotion": "neutral",
        "ppe_detected": {
          "safety_vest": true,
          "hard_hat": true,
          "safety_glasses": false
        },
        "zone": "collaboration_zone"
      }
    ],
    "voice": {
      "voice_activity_detected": true,
      "speech_recognized": "pick up the box",
      "speech_confidence": 0.91,
      "speaker_id": "human-001",
      "language": "en-US",
      "command_parsed": {
        "intent": "pick_object",
        "object": "box",
        "confidence": 0.89
      }
    },
    "handover": {
      "in_progress": true,
      "direction": "robot_to_human",
      "object_id": "obj-123",
      "item_id": "TOOL-WR-15",
      "object_type": "tool",
      "object_class": "wrench",
      "human_id": "human-001",
      "phase": "extending",
      "ready_to_release": false
    },
    "social": {
      "greeting_given": true,
      "acknowledgment_pending": false,
      "user_satisfaction_score": 4.2,
      "interaction_duration_sec": 45.0
    },
    "safety_rating": {
      "iso_ts_15066_compliant": true,
      "current_operation_category": "power_and_force_limiting",
      "max_allowed_speed_mps": 0.25,
      "max_allowed_force_n": 140.0
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `interaction_state` | string | Current HRI state: `idle`, `approaching`, `collaborative_task`, `handover` |
| `tracked_humans` | array | Detected and tracked humans in vicinity |
| `tracked_humans[].ppe_detected` | object | Personal Protective Equipment detection |
| `voice` | object | Voice interaction and speech recognition |
| `handover` | object | Object handover state (robot ↔ human, uses `object_ref`) |
| `handover.object_id` | string | Session-stable ID of handover object |
| `handover.item_id` | string | External business identifier of handover object |
| `social` | object | Social interaction metrics (hospitality/service robots) |
| `safety_rating` | object | ISO/TS 15066 collaborative safety status |

---

### 18. Multi-Agent Coordination Domain

Fleet coordination, swarm behavior, and multi-robot collaboration.

```json
{
  "coordination": {
    "fleet_role": "follower",
    "formation": {
      "formation_id": "form-001",
      "formation_type": "line",
      "position_in_formation": 3,
      "formation_size": 5,
      "leader_id": "robot-001",
      "formation_integrity": 0.95,
      "spacing_error_m": 0.1
    },
    "neighbors": [
      {
        "robot_id": "robot-002",
        "distance_m": 2.5,
        "bearing_deg": -45.0,
        "relative_velocity_mps": 0.0,
        "communication_quality": 0.98,
        "last_heartbeat": "2026-01-02T10:34:58Z"
      }
    ],
    "shared_resources": {
      "pending_requests": 1,
      "held_resources": ["charging_station_3"],
      "waiting_for": ["aisle_7_access"]
    },
    "task_allocation": {
      "allocator": "market_based",
      "current_bid": 85.0,
      "competing_robots": 3,
      "allocation_status": "awarded"
    },
    "swarm": {
      "swarm_id": "swarm-001",
      "swarm_size": 50,
      "consensus_value": 0.87,
      "behavior_mode": "disperse",
      "local_density": 3.2,
      "separation_m": 0.5,
      "alignment_deg": 12.0,
      "cohesion_score": 0.91
    },
    "traffic": {
      "lane_id": "lane-A7",
      "traffic_direction": "north",
      "yielding_to": null,
      "right_of_way": true,
      "intersection_id": null,
      "deadlock_detected": false
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `fleet_role` | string | Role in fleet: `leader`, `follower`, `independent` |
| `formation` | object | Formation status for convoy/swarm operations |
| `neighbors` | array | Nearby robots with communication status |
| `shared_resources` | object | Resource allocation and deadlock avoidance |
| `task_allocation` | object | Multi-robot task allocation status |
| `swarm` | object | Swarm robotics behavior parameters |
| `traffic` | object | Multi-robot traffic management |

---

### 19. Simulation/Digital Twin Domain

Simulation parameters and digital twin synchronization.

```json
{
  "simulation": {
    "is_simulated": true,
    "simulator": {
      "name": "gazebo",
      "version": "harmonic",
      "physics_engine": "bullet",
      "real_time_factor": 1.0,
      "step_size_ms": 1.0
    },
    "scenario": {
      "scenario_id": "scen-warehouse-001",
      "scenario_name": "peak_load_test",
      "scenario_version": "2.1",
      "randomization_seed": 42,
      "parameters": {
        "human_density": "high",
        "obstacle_frequency": "medium",
        "lighting_condition": "normal"
      }
    },
    "digital_twin": {
      "paired_physical_id": "robot-001-physical",
      "sync_status": "synchronized",
      "sync_latency_ms": 50,
      "divergence_detected": false,
      "last_sync": "2026-01-02T10:34:58Z"
    },
    "fidelity": {
      "sensor_noise_enabled": true,
      "physics_fidelity": "high",
      "perception_fidelity": "medium",
      "communication_delay_simulated": true
    },
    "test_oracle": {
      "expected_behavior": "reach_goal",
      "pass_criteria": {
        "max_time_sec": 60,
        "min_safety_score": 90
      },
      "assertions_passed": 12,
      "assertions_failed": 0
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `is_simulated` | boolean | True if data from simulation |
| `simulator` | object | Simulator identification and configuration |
| `scenario` | object | Test scenario information |
| `digital_twin` | object | Physical/digital twin pairing status |
| `fidelity` | object | Simulation fidelity settings |
| `test_oracle` | object | Automated test validation status |

---

### 20. Thermal Management Domain

Temperature monitoring and thermal control systems.

```json
{
  "thermal": {
    "thermal_state": "normal",
    "ambient_temperature_c": 25.0,
    "components": [
      {
        "component_id": "cpu_main",
        "temperature_c": 55.0,
        "max_temperature_c": 95.0,
        "throttling": false,
        "fan_speed_rpm": 2400
      },
      {
        "component_id": "motor_left",
        "temperature_c": 48.0,
        "max_temperature_c": 80.0,
        "throttling": false
      },
      {
        "component_id": "battery_pack",
        "temperature_c": 32.0,
        "max_temperature_c": 45.0,
        "min_temperature_c": 5.0,
        "heating_active": false,
        "cooling_active": false
      }
    ],
    "cooling_system": {
      "type": "active_air",
      "status": "running",
      "fan_count": 2,
      "total_airflow_cfm": 50.0,
      "coolant_temperature_c": null,
      "coolant_flow_lpm": null
    },
    "heating_system": {
      "enabled": true,
      "active": false,
      "power_w": 0
    },
    "enclosure": {
      "internal_temperature_c": 35.0,
      "ingress_protection": "IP65",
      "sealed": true
    },
    "thermal_limits": {
      "operating_min_c": -10.0,
      "operating_max_c": 50.0,
      "storage_min_c": -20.0,
      "storage_max_c": 60.0
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `thermal_state` | string | Overall state: `cold`, `normal`, `warm`, `hot`, `critical` |
| `components` | array | Per-component temperature status |
| `components[].throttling` | boolean | Performance throttling due to temperature |
| `cooling_system` | object | Active cooling status |
| `heating_system` | object | Cold-weather heating status |
| `enclosure` | object | Enclosure environmental protection |
| `thermal_limits` | object | Operating temperature specifications |

---

### 21. Audio Domain

Audio sensing, sound detection, and acoustic monitoring.

```json
{
  "audio": {
    "microphones": [
      {
        "mic_id": "mic_front",
        "status": "ok",
        "gain_db": 0.0,
        "sample_rate_hz": 48000,
        "channels": 4,
        "type": "array"
      }
    ],
    "speakers": [
      {
        "speaker_id": "speaker_main",
        "status": "ok",
        "volume_pct": 70.0,
        "playing": false,
        "current_audio": null
      }
    ],
    "sound_detection": {
      "ambient_level_db": 55.0,
      "peak_level_db": 72.0,
      "events": [
        {
          "event_id": "snd-001",
          "timestamp": "2026-01-02T10:34:55Z",
          "type": "human_speech",
          "confidence": 0.88,
          "direction_deg": 45.0,
          "distance_estimate_m": 3.0,
          "duration_ms": 1500
        },
        {
          "event_id": "snd-002",
          "timestamp": "2026-01-02T10:34:57Z",
          "type": "machinery",
          "confidence": 0.95,
          "direction_deg": -90.0
        }
      ]
    },
    "acoustic_signature": {
      "self_noise_profile": "normal",
      "motor_noise_db": 45.0,
      "anomaly_detected": false,
      "anomaly_type": null
    },
    "alerts": {
      "alarm_detected": false,
      "alarm_type": null,
      "emergency_siren": false,
      "horn_honk": false
    },
    "voice_output": {
      "tts_enabled": true,
      "current_utterance": null,
      "language": "en-US",
      "voice_profile": "professional"
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `microphones` | array | Microphone hardware status |
| `speakers` | array | Speaker hardware status |
| `sound_detection` | object | Detected acoustic events |
| `sound_detection.events[].type` | string | Sound classification: `human_speech`, `machinery`, `alarm`, `impact`, `glass_break` |
| `acoustic_signature` | object | Robot's own noise profile and anomaly detection |
| `alerts` | object | Safety-relevant sound detections |
| `voice_output` | object | Text-to-speech status |

---

### 22. Environment Interaction Domain

Physical environment interactions including doors, elevators, and infrastructure.

```json
{
  "environment_interaction": {
    "doors": [
      {
        "door_id": "door-A1",
        "type": "automatic_sliding",
        "state": "open",
        "controlled_by_robot": true,
        "request_pending": false,
        "access_granted": true,
        "authentication_method": "ble_beacon"
      }
    ],
    "elevators": {
      "current_elevator_id": null,
      "elevator_state": "not_in_elevator",
      "floor_requested": null,
      "current_floor": 1,
      "elevator_summoned": false,
      "doors_open": false,
      "can_enter": false,
      "integration_type": "api"
    },
    "charging_stations": [
      {
        "station_id": "charger-01",
        "distance_m": 15.0,
        "available": true,
        "compatible": true,
        "reserved": false,
        "connector_type": "wireless",
        "max_power_kw": 5.0
      }
    ],
    "infrastructure": {
      "wifi_access_points": 3,
      "ble_beacons_detected": 8,
      "uwb_anchors_detected": 4,
      "traffic_lights": [
        {
          "light_id": "tl-01",
          "state": "green",
          "time_to_change_sec": 15
        }
      ]
    },
    "surface": {
      "surface_type": "concrete",
      "condition": "dry",
      "slope_deg": 0.0,
      "friction_coefficient": 0.7,
      "bump_detected": false,
      "edge_detected": false
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `doors` | array | Door/gate interaction status |
| `elevators` | object | Elevator interaction and floor navigation |
| `charging_stations` | array | Nearby charging infrastructure |
| `infrastructure` | object | Environmental infrastructure detection |
| `surface` | object | Ground surface characteristics |

---

### 23. Compliance/Certification Domain

Regulatory compliance status and certification tracking.

```json
{
  "compliance": {
    "certifications": [
      {
        "standard": "ISO_13482",
        "version": "2014",
        "status": "certified",
        "certificate_id": "CERT-2025-12345",
        "issued_date": "2025-06-15",
        "expiry_date": "2028-06-15",
        "certifying_body": "TÜV SÜD"
      },
      {
        "standard": "ISO_10218",
        "version": "2011",
        "status": "certified",
        "certificate_id": "CERT-2025-12346"
      },
      {
        "standard": "CE_MARKING",
        "status": "compliant",
        "declaration_id": "DOC-2025-001"
      }
    ],
    "functional_safety": {
      "safety_integrity_level": "SIL2",
      "performance_level": "PLd",
      "safety_controller_status": "ok",
      "safety_plc_firmware": "3.1.0",
      "watchdog_status": "ok",
      "last_safety_test": "2026-01-01T06:00:00Z"
    },
    "cybersecurity": {
      "encryption_enabled": true,
      "firmware_signed": true,
      "last_security_scan": "2026-01-01T00:00:00Z",
      "vulnerabilities_known": 0,
      "security_patch_level": "2025-12",
      "authentication_method": "mtls",
      "secure_boot_enabled": true
    },
    "data_privacy": {
      "gdpr_compliant": true,
      "data_retention_days": 90,
      "anonymization_enabled": true,
      "consent_status": "obtained",
      "pii_detected_in_session": false
    },
    "operational_compliance": {
      "operating_license_valid": true,
      "geofence_compliant": true,
      "speed_limit_compliant": true,
      "noise_limit_compliant": true,
      "emissions_compliant": true
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `certifications` | array | Active certifications and standards compliance |
| `functional_safety` | object | IEC 61508/62443 functional safety status |
| `cybersecurity` | object | Cybersecurity posture and compliance |
| `data_privacy` | object | GDPR/privacy compliance status |
| `operational_compliance` | object | Runtime operational rule compliance |

---

### 24. Extensions Domain

Vendor-specific and custom data.

```json
{
  "extensions": {
    "vendor": {
      "vendor_id": "locus_robotics",
      "vendor_schema_version": "2.1.0",
      "data": {
        "locus_task_priority_score": 85,
        "locus_picker_affinity": "zone-a",
        "locus_custom_metric": 123.45
      }
    },
    "platform": {
      "platform_id": "ros2_humble",
      "data": {
        "tf_buffer_size": 1000,
        "costmap_update_frequency": 5.0,
        "custom_param": "value"
      }
    },
    "customer": {
      "customer_id": "acme-corp",
      "data": {
        "shift_assignment": "A",
        "cost_center": "logistics-east",
        "custom_tag": "priority-picker"
      }
    },
    "raw": {
      "format": "ros2_odom",
      "encoding": "json",
      "data": {
        "header": {"stamp": {"sec": 1735820100, "nanosec": 500000000}},
        "pose": {"pose": {"position": {"x": 15.234, "y": 8.567, "z": 0}}},
        "twist": {"twist": {"linear": {"x": 1.2}, "angular": {"z": 0.05}}}
      }
    }
  }
}
```

| Namespace | Purpose |
|-----------|---------|
| `extensions.vendor` | Manufacturer/platform-specific data |
| `extensions.platform` | Middleware/framework-specific data (ROS, custom) |
| `extensions.customer` | Customer/tenant-specific fields |
| `extensions.raw` | Preserved original message (for audit/debug) |
| `extensions.custom.*` | Arbitrary custom namespaces |

---

## Complete UDM Event Example

```json
{
  "udm_version": "0.0.2",
  "event_id": "01941a2b-3c4d-7e8f-9a0b-1c2d3e4f5a6b",
  "event_type": "telemetry.periodic",
  "source_id": "robot-001",
  "source_type": "amr",
  "captured_at": "2026-01-02T10:35:00.123456Z",
  "received_at": "2026-01-02T10:35:00.234567Z",
  "sequence_num": 12345,
  "session_id": "session-2026-01-02-001",
  
  "identity": {
    "source_id": "robot-001",
    "source_type": "amr",
    "source_name": "Picker Alpha",
    "platform": "locus_robotics",
    "fleet_id": "warehouse-east-fleet-1",
    "site_id": "site-chicago-dc1",
    "organization_id": "org-acme-corp"
  },
  
  "location": {
    "coordinate_system": "wgs84",
    "latitude": 41.8781,
    "longitude": -87.6298,
    "heading_deg": 45.0,
    "local": {
      "x_m": 15.234,
      "y_m": 8.567,
      "yaw_deg": 45.0
    }
  },
  
  "motion": {
    "linear_velocity": {
      "speed_mps": 1.2
    },
    "motion_state": "moving_forward"
  },
  
  "power": {
    "battery": {
      "state_of_charge_pct": 78.5,
      "voltage_v": 48.2
    },
    "power_state": "discharging"
  },
  
  "operational": {
    "mode": "autonomous",
    "state": "executing_task",
    "e_stop_active": false,
    "task": {
      "task_id": "task-2026-0001234",
      "task_type": "pick_and_place",
      "task_progress_pct": 65.0
    }
  },
  
  "safety": {
    "safety_state": "normal",
    "proximity": {
      "nearest_human_m": 3.2
    }
  },
  
  "perception": {
    "lidar": [
      {"sensor_id": "lidar_front", "status": "ok"}
    ]
  },
  
  "extensions": {
    "vendor": {
      "vendor_id": "locus_robotics",
      "data": {
        "locus_task_priority_score": 85
      }
    }
  }
}
```

---

## OpenTelemetry Compatibility Layer

Conforming implementations MAY provide an OpenTelemetry exporter that maps UDM events to OTel primitives as follows:

| UDM Domain | OTel Primitive | Mapping |
|------------|----------------|---------|
| `event_type: telemetry.*` | OTel Metrics | Gauge/Counter for numeric fields |
| `event_type: task.*` | OTel Spans | Span per task lifecycle |
| `event_type: state.*` | OTel Logs | Structured log event |
| `event_type: safety.*` | OTel Logs + Metrics | Log event + violation counter |
| `identity.*` | OTel Resource Attributes | Standard resource identification |
| `location.*` | OTel Attributes | `geo.lat`, `geo.lon`, custom attrs |

The UDM remains the canonical format for any conforming backend; the OTel exporter is an interoperability layer.

---

## Provenance Metadata

Events MAY carry a `provenance` block: integrity metadata written by the
**producer** (the agent on or near the device) and covered by its signature.
It lets any receiver, or anyone later holding the event, check who produced
it, that it has not been changed, where it sits in the producer's sequence,
and what the device's attested state was.

```json
{
  "provenance": {
    "signer": "tpm",
    "algorithm": "es256",
    "key_id": "5f1c…(64 hex)",
    "signed_at": "2026-06-07T19:00:00.250000+00:00",
    "sequence_num": 42,
    "boot_epoch": "0123456789abcdef0123456789abcdef",
    "boot_counter": 7,
    "agent_id": "agent-amr-001",
    "device_attestation": {
      "mode": "tpm",
      "quote_id": "q-2026-06-07-001",
      "quote_status": "verified"
    },
    "signature": "ab12…(128 hex)"
  }
}
```

All fields are OPTIONAL. An event without `provenance` is still a valid UDM
event: provenance never becomes a requirement of the core schema.

### Fields

| Field | Type | Meaning |
|---|---|---|
| `signer` | string | Class of signer: `hmac` (shared secret) or `tpm` (non-exportable hardware key). Other values MAY be used for other key stores. |
| `algorithm` | string | Signature algorithm; see [Algorithms](#algorithms). |
| `key_id` | string | Identifier of the signing key. For `es256`, the lowercase hex SHA-256 of the key's DER `SubjectPublicKeyInfo`. |
| `signature` | string | Lowercase hex signature over the [signing payload](#signing-payload). Absent when `batch` is present. |
| `signed_at` | date-time | When the producer signed the event. |
| `sequence_num` | integer ≥ 1 | Per-source sequence number; see [Ordering](#ordering-and-replay). |
| `boot_epoch` | string | Random identifier generated each time the producer starts. |
| `boot_counter` | integer ≥ 0 | Hardware-backed count of producer starts; never decreases. |
| `agent_id` | string | Identifier of the producing agent instance. |
| `device_attestation` | object | The device's attestation state; see [Device attestation](#device-attestation). |
| `batch` | object | A Merkle batch signature covering this event; see [Batch signatures](#batch-signatures). |
| `signed_fields` | array | **Deprecated.** Signatures cover the whole event; receivers MUST ignore this field. |

Producers MAY add further fields. Every field in the block, known or not, is
covered by the signature.

### Signing payload

The producer signs the event exactly as sent, with two things removed:

1. every object member whose value is `null`, at any depth (array elements
   that are `null` are kept); and
2. `provenance.signature`. If that leaves `provenance` empty, the
   `provenance` member is removed too.

The result is rendered as canonical JSON: object keys sorted by code point,
no insignificant whitespace (`,` and `:` separators), and every non-ASCII
character escaped as `\uXXXX` (UTF-16 surrogate pairs above U+FFFF). This is
the output of Python's
`json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)`.
The signature is computed over the UTF-8 bytes of that string.

Consequences:

- The whole event is covered, including every domain payload, the
  extensions and the rest of the `provenance` block (algorithm, key id,
  sequence and boot fields, attestation). There is no field list.
- The producer builds the complete `provenance` block first, signs, then
  adds `signature`.
- A receiver that re-serialises an event (for example, normalising
  timestamps) changes the payload. A receiver that needs to re-check the
  signature later MUST keep the event as received.

[`conformance/vectors/provenance-signing.json`](https://github.com/Phyware-Labs/PhyUDM/blob/main/conformance/vectors/provenance-signing.json)
holds events, their signing payloads and reference HMACs. Implementations
MUST reproduce every payload byte for byte.

### Algorithms

| `algorithm` | Key | `signature` encoding | Use |
|---|---|---|---|
| `es256` | ECDSA P-256, SHA-256 | Lowercase hex of the 64-byte `r ‖ s` (as in JWS, RFC 7518 §3.4) | Production. The private key SHOULD be non-exportable hardware (e.g. a TPM). |
| `hmac-sha256` | Shared secret | Lowercase hex HMAC-SHA256 | Development and testing only: anyone who can verify can also forge. |

Verifiers SHOULD accept both `s` and `n − s` for `es256`. Other algorithm
values are reserved for future versions.

### Ordering and replay

- **`sequence_num`** starts at 1 for a source and never decreases while the
  producer's state is intact. A producer that persists its counter MUST NOT
  reuse a number after a crash (skipping numbers is allowed).
- **`boot_epoch`** changes on every producer start, so a receiver can tell a
  restart from a replay.
- **`boot_counter`**, when present, comes from a monotonic hardware counter
  incremented once per producer start (for example a TPM NV counter).
  Receivers SHOULD order a source's events by `(boot_counter, sequence_num)`:
  rolling back a producer's stored sequence state then cannot make new
  events look older.

A receiver tracking the highest `(boot_counter, sequence_num)` per source can
classify each signed event as in order, late (fills a gap), a duplicate
(replay), or a regression, and report gaps. These fields only count once
the signature over them has been verified.

### Device attestation

`device_attestation` records the device's boot state when the event was
captured:

| Field | Meaning |
|---|---|
| `mode` | `tpm`: attested by a TPM quote. `software`: no hardware root of trust. |
| `quote_id` | Identifier of the device's latest quote, as issued by the receiver that verified it. |
| `quote_status` | That receiver's verdict, e.g. `verified`. |
| `warning`, `error` | Why attestation is limited, or why the last refresh failed. |

The block is signed with the event, so a receiver can tie each event to the
quote, and therefore the measured boot state, that was current when it was
captured.

### Batch signatures

Hardware keys sign slowly (tens of signatures per second), so a producer MAY
sign a batch of events at once. Each event in the batch then carries
`provenance.batch` instead of `provenance.signature`:

```json
"batch": {
  "statement": {
    "type": "udm.merkle-batch.v1",
    "batch_id": "b0000000000000000000000000000001",
    "root": "319f…(64 hex)",
    "leaf_count": 3,
    "first_sequence": 41,
    "last_sequence": 43,
    "boot_epoch": "0123456789abcdef0123456789abcdef",
    "key_id": "k1",
    "signed_at": "2026-10-29T12:00:03.500000+00:00"
  },
  "signature": "…",
  "leaf_index": 1,
  "proof": ["…", "…"]
}
```

- **Leaf payload:** the event's [signing payload](#signing-payload) with
  `provenance.batch` removed as well.
- **Hashes** (RFC 9162 §2.1): leaf = `SHA-256(0x00 ‖ leaf payload)`,
  node = `SHA-256(0x01 ‖ left ‖ right)`; a tree of *n* leaves splits at the
  largest power of two smaller than *n*.
- **`statement`:** `type` (`udm.merkle-batch.v1`), the `root` (lowercase
  hex), `leaf_count`, and the batch's sequence range, boot epoch, key id and
  signing time.
- **`signature`:** over the canonical JSON of `statement`, with the same
  algorithms and encodings as single events.
- **`proof`:** the RFC 9162 audit path from this leaf to the root, leaf
  first, lowercase hex.

A verifier recomputes the leaf hash, folds in the proof to reach the root,
checks the root equals `statement.root`, and verifies `signature` over the
statement. Each event remains independently verifiable.
[`conformance/vectors/merkle-batch.json`](https://github.com/Phyware-Labs/PhyUDM/blob/main/conformance/vectors/merkle-batch.json)
holds reference trees and a complete batch.

### Heartbeats

A producer MAY send `system_heartbeat` events at a fixed interval so a
receiver can tell a silent device from a missing one:

```json
{
  "event_type": "system_heartbeat",
  "heartbeat": {"interval_sec": 30, "agent_id": "agent-amr-001", "agent_version": "0.3.1"}
}
```

`heartbeat.interval_sec` (≥ 1) is the promised interval. A receiver SHOULD
treat a source as overdue after missing heartbeats for a few intervals (3 ×
`interval_sec` is a reasonable default), and record the gap. Heartbeats
SHOULD be signed like any other event, so that a removed or bypassed producer
cannot be imitated.

### Receiver-side metadata

Receivers often add their own chain-of-custody data, such as ingest time,
a content hash and a link to the previous event's hash. Those values are
assigned by the receiver, are not signed by the producer, and SHOULD be kept
outside the producer's `provenance` block (or in a separate store), so that
they do not change the signing payload. [Evidence Packages](#evidence-packages)
defines how a receiver hands sealed events, its hash chain and the events as
received to others for offline verification.

---

## ROS 2 Graph Integrity Events

A signature proves who sent an event and that it was not changed afterwards.
It does not prove the values were true when the producer received them. On a
ROS 2 robot, a process with access to the robot's network can start its own
node, subscribe to a raw sensor topic and publish altered values on the topic
everyone else reads. Every downstream signature is then valid over false data.

Forging values that way requires changing the **computation graph**: a new
node, a new subscriber on the raw topic, a new or different publisher on the
watched topic. ROS 2 discovery announces those changes to every participant,
so a producer can watch the graph passively and report them as signed events.

### Event types

| `event_type` (schema) | Spec form | Meaning |
|---|---|---|
| `security_ros_graph_baseline` | `security.ros_graph_baseline` | The observer captured the graph it will compare against (when the device is armed). Carries the manifest. |
| `security_ros_graph_changed` | `security.ros_graph_changed` | The graph departed from the baseline in a way the policy watches. Carries the changes. |
| `security_ros_graph_unobservable` | `security.ros_graph_unobservable` | The observer can no longer see the graph, e.g. discovery traffic stopped reaching it. Blinding the observer is itself a signal. |

All three carry a `ros_graph` block and SHOULD be signed like any other event
(see [Provenance Metadata](#provenance-metadata)), so that they cannot be quietly
removed later.

### The `ros_graph` block

| Field | Type | Meaning |
|---|---|---|
| `severity` | `info` \| `low` \| `medium` \| `high` | The highest severity among `changes` (`info` for a baseline). |
| `baseline_sha256` | hex | SHA-256 of the canonical JSON (see [Provenance](#signing-payload)) of the baseline manifest the event compares against. |
| `policy_id` | string | Identifier of the graph policy in force. |
| `manifest` | object | The baseline (baseline events only): `{"topics": {"<topic>": {"type", "publishers": [endpoint], "subscribers": [endpoint]}}}` for every watched topic. |
| `changes` | array | What changed (changed events): see below. |
| `reason` | string | Why the graph cannot be observed (unobservable events). |
| `observed_at` | date-time | When the observer saw the graph in this state. |

An **endpoint** describes a publisher or subscriber as discovery reports it:
`node` (fully qualified name, required), `gid` (endpoint GID, lowercase hex),
`topic_type`, `qos`, and `address` (the participant's network address, when
the observer can see it).

Each **change** has a `kind`, a `severity`, and as relevant the `topic`, the
`node`, and the endpoint `before` and `after`:

| `kind` | Meaning | Recommended severity |
|---|---|---|
| `node_added`, `node_removed` | A node appeared or disappeared | `medium` (`info` if allow-listed churn) |
| `publisher_added` | A new publisher on a watched topic | `high` |
| `publisher_removed` | A watched topic lost a publisher | `medium` |
| `publisher_replaced` | A watched topic's publisher was swapped for a different node or address | `high` |
| `publisher_restarted` | Same node name, new endpoint GID | `low` on its own; `high` if the address also changed |
| `subscriber_added` | A new subscriber on a watched raw topic | `high` |
| `subscriber_removed` | A watched subscriber went away | `low` |
| `participant_unknown` | A participant from an address the policy does not know | `high` |

### Example

```json
{
  "event_type": "security_ros_graph_changed",
  "ros_graph": {
    "severity": "high",
    "baseline_sha256": "9c9c…",
    "changes": [
      {"kind": "node_added", "severity": "medium", "node": "/speed_governor"},
      {"kind": "publisher_replaced", "severity": "high", "topic": "/odom",
       "before": {"node": "/odom_relay", "gid": "0101…"},
       "after": {"node": "/speed_governor", "gid": "0202…", "address": "192.168.4.58"}},
      {"kind": "subscriber_added", "severity": "high", "topic": "/base/odom_raw",
       "after": {"node": "/speed_governor", "gid": "0202…"}}
    ],
    "observed_at": "2026-06-07T19:21:57Z"
  }
}
```

### Limitations

- **Injection into a running process** (e.g. a preloaded library or a
  debugger) changes nothing in the graph. Only a value-level check, such as
  comparing a base's own measurements with what the main computer reports,
  can catch it.
- **Patching an allowed node and restarting it** appears as a
  `publisher_restarted` change: flagged, but low-confidence on its own.
- **DDS-Security** hides discovery from participants without permissions,
  and middleware with a different discovery mechanism needs its own observer.
- The events show that the graph changed. They do not prove what a node
  intended, or that any value is true.

## Safety Interventions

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
[AI/Reasoning](#12-aireasoning-domain)).

### Event type

| `event_type` (schema) | Spec form | Meaning |
|---|---|---|
| `safety_intervention` | `safety.intervention` | A safety function clamped, refused or overrode a controller's command. Carries one or more entries in `safety.interventions`. |

Intervention events SHOULD be signed like any other event (see
[Provenance Metadata](#provenance-metadata)), so they cannot be removed later.

### The `safety.interventions` entries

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

#### Actions

| `action` | Meaning |
|---|---|
| `clamp` | The command was reduced to a limit (e.g. speed capped at 0.2 m/s). |
| `reject` | The command was refused; nothing, or a stop, was applied instead. |
| `slow_down` | The safety function imposed a lower speed for a period, independent of individual commands. |
| `protective_stop` | The robot was brought to a protective stop. |
| `fallback_engaged` | Control passed to a fallback controller (`fallback_controller`). |
| `handback` | Control returned from the fallback controller to the proposer. |

#### Episodes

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

#### How it was observed

- `monitor_reported`: the safety function itself reported the intervention
  (for example a collision monitor's state topic, or a safety PLC's
  diagnostics).
- `inferred_from_topics`: the producer compared the command going into the
  safety function with the command coming out. Inference must compare the
  safety function's own input and output; smoothing or other filters
  upstream are not interventions.

Verifiers MUST be able to tell these apart: an inferred intervention is the
producer's reading of two message streams, not the monitor's own statement.

### Example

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

### Limitations

- A record of an intervention is only as trustworthy as whatever reported
  it. A software monitor on a compromised computer can report anything.
- A safety function that acts below the producer's view (for example a
  hardware safe-torque-off) leaves nothing to infer from topics. The absence
  of intervention events is not proof that none happened; safety-rated
  functions should report directly.
- Interventions show that a limit was applied. They do not show that the
  limits were right, or that the robot was safe.

## Control Leases

When AI agents drive a robot, "who was in control?" is the first question
after an incident. A **control lease** answers it before the fact: an agent
asks a **lease authority** for permission to drive, the authority checks the
agent against an approved set and grants a short, scoped, renewable lease,
and every step is a signed event. The record then states which agent held
control, under which limits, from when to when, and who was refused.

The authority is typically a trusted unit beside the robot's computer (for
example a PhyTAU) or the robot's safety controller. This page defines the
events it records; the handshake itself is the authority's protocol.

### Event type

| `event_type` (schema) | Spec form | Meaning |
|---|---|---|
| `security_control_lease` | `security.control_lease` | A step in the life of a control lease. Carries a `control` block whose `kind` says which step. |

These events SHOULD be signed like any other event
(see [Provenance Metadata](#provenance-metadata)), so that a transfer of control
cannot be quietly removed later.

### The `control` block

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

### Example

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

### Reading a record

To answer "who was in control at time T", take the source's
`security_control_lease` events in order: control belongs to the agent of the
latest `granted` or `handover` before T, until its `expires_at`, or an earlier
`released`, `expired`, `revoked` or `handover`. A gap in the producer's
sequence numbers over that period means part of the record is missing, and
the answer is only as good as the record.

Leases say who was *allowed* to drive. Whether something else drove anyway is
for graph integrity ([ROS 2 Graph Integrity Events](#ros-2-graph-integrity-events)) and
enforcement points (`command_rejected`) to show.

## Inference Records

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

### Event type

| `event_type` (schema) | Spec form | Meaning |
|---|---|---|
| `ai_inference` | `ai.inference` | One action chunk a learned policy produced, and whether it ran. Carries an `inference` block. |

These events SHOULD be signed like any other event
(see [Provenance Metadata](#provenance-metadata)). A producer emits one per chunk
it received, whether it ran it or not; with batch signatures this is
affordable at typical chunk rates (1 to 10 per second).

### The `inference` block

| Field | Type | Meaning |
|---|---|---|
| `decision` | `accepted` \| `rejected` \| `unchecked` (required) | Whether the enforcement point let the chunk run; `unchecked` when there is none. |
| `reason` | string | Why the chunk was rejected (required when `rejected`). |
| `chunk_id` | string | Identifier of the chunk, unique per source. |
| `lease_id` | string | The [control lease](#control-leases) it ran or was refused under. |
| `model` | object (required) | `identity` (hex SHA-256, required), `measured` (true when measured rather than stated by the server), `stack` (e.g. `openpi`, `gr00t`, `lerobot`), `deployment`, `server_key_id`. |
| `instruction` | object | `sha256` of the instruction text (UTF-8), `text` when the producer may record it, `task_id`, `source` (`operator`, `planner`, an agent id). |
| `observation` | object | `captured_at`, `state_sha256`, `state_names`, and `frames`: per camera, `camera`, `sha256`, `width`, `height`, `channels`, and `evidence_ref` when a copy is retained. |
| `chunk` | object (required) | `sha256` (required, see below), `horizon`, `interval_s`, `action_names`, and measured `limits` (e.g. `max_joint_speed_rps`). |
| `timing` | object | `inference_ms` (server), `round_trip_ms` (robot). |

### Digests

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
  [Provenance](#provenance-metadata)). The digest binds the actions
  to the model that produced them; it is the value a control-lease
  enforcement point authorizes.

### Example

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

### Reading a record

To show which model moved the robot at time T, find the accepted record whose
chunk covers T (its observation time plus `horizon × interval_s`) and check
that its `lease_id` was held then. To show what the model was given, recompute
the digests from retained frames, state and instruction. A gap in the
producer's sequence numbers means records are missing.

### Limits

- `model.identity` is the policy server's claim unless `measured` is true.
- Digests prove that retained data is what the model was given; they do not
  retain it. Keep frames in an evidence locker where an investigation may need
  them.
- A record says what was commanded, not what the robot did; compare with
  telemetry (`motion`, `actuators`, IMU).

## Motion Witness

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

### Witness sources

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

### Event type

| `event_type` (schema) | Spec form | Meaning |
|---|---|---|
| `security_motion_witness` | `security.motion_witness` | What a witness source measured over a window, how it compares with what the robot reported, or the state of the source's own stream. Carries a `witness` block whose `kind` says which. |

These events SHOULD be signed by the TAU
(see [Provenance Metadata](#provenance-metadata)); a witness signed by the robot's
computer witnesses nothing.

### The `witness` block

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

### Example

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

### Reading the witness

To show what the robot physically did at time T, find the `summary` whose
window covers T. A run of summaries with no mismatch is evidence that the
robot's reports matched its motion over that period. A gap in the TAU's
sequence numbers means witness events are missing; a `tau_decoupled` means
later measurements no longer describe the robot. For a streaming source, a
`record_integrity`, `record_gap` or `source_silent` bounds the time over which
that source witnessed nothing.

### Limits

- The witness shows what physically happened, not which program commanded
  it. [Control leases](#control-leases) and
  [graph integrity](#ros-2-graph-integrity-events) answer that.
- A rogue agent that drives in a way that looks normal, with honest odometry,
  is not detected: measured and reported agree.
- A controller record is only as independent as the controller's process: code
  injected into it, or a hardware driver lying to it, defeats it. A fieldbus
  source does not share that limit.
- Detection depends on how the sensor is mounted and on the thresholds. A
  loosely mounted TAU reads vibration as motion; generous thresholds miss slow
  drift. Producers SHOULD record `sensor` and `disagreement.threshold` so a
  reader can judge what the witness could have seen.

## Network Witness

A robot depends on its networks: the link between its computer and its trusted unit (TAU), and usually a wireless network where agents and operators reach it. An attacker in radio range can jam that network, flood it with forged de-authentication frames, or sit on-path by poisoning ARP. The robot's computer can't be trusted to report its own network being attacked: it may be the target, or the attacker.

A **network witness** is the TAU's own record of what it saw on the robot's networks:
- its links going down and up;
- Wi-Fi management frames it received;
- the link-layer addresses its pinned peers were claimed under;
- the timing of channels it receives directly, such as a controller record.

Like the motion witness ([Motion Witness](#motion-witness)), these events SHOULD be signed by the TAU.

### Event type

| `event_type` (schema) | Spec form | Meaning |
|---|---|---|
| `security_network_witness` | `security.network_witness` | Something the TAU observed on the robot's networks. Carries a `network` block whose `kind` says what. |

### The `network` block

| Field | Type | Meaning |
|---|---|---|
| `kind` | string (required) | What the event records; see below. |
| `window` | object (required) | `start` and `end` (date-time, both required): the span observed. |
| `interface` | string | The TAU's interface, e.g. `eth0`, `wlan0`. |
| `link` | object | `up` (carrier present), `down_s` (how long it was down). |
| `wifi` | object | Management frames received: `frame` (`deauth` or `disassoc`), `count`, `protected` (802.11w), `reason_code`, `bssid`, `pmf_required` (whether the network requires protected frames). |
| `peer` | object | A pinned peer: `ip`, `expected_mac` (enrolled), `seen_mac` (what the network claimed), `role`. |
| `channel` | object | Timing of a channel the TAU receives: `source`, `expected_rate_hz`, `rate_hz`, `gap_max_ms`, `jitter_p99_ms`, `loss` (0–1). |
| `threshold` | number | The threshold crossed, in the field's units. |
| `reason` | string | Human-readable explanation. |

| `kind` | Meaning | Also requires | Recommended severity |
|---|---|---|---|
| `summary` | Periodic record of the networks' state | | `info` |
| `link_down` / `link_up` | A link lost or regained its carrier | `interface`, `link` | `medium` for the control link's `link_down`; `info` otherwise |
| `wifi_deauth` | De-authentication or disassociation frames received | `interface`, `wifi.frame`, `wifi.count` | `high` when unprotected frames arrive on a network that requires protected frames (they're forged); `medium` otherwise |
| `neighbor_changed` | A pinned peer's IP was claimed by another link-layer address: the signature of ARP poisoning | `peer.ip`, `peer.expected_mac`, `peer.seen_mac` | `high` |
| `channel_degraded` | A channel's timing or completeness fell past a threshold | `channel.source` | `medium`; `high` on the command channel while the robot moves |

**Why the TAU, and why these.**
- **On-path attacks show up as `neighbor_changed`:** they need the network to accept a forged address. The TAU pins its peers' addresses, so it notices the claim even when its own traffic isn't redirected.
- **Floods and jamming show up as `wifi_deauth`, `link_down` or `channel_degraded`.** A channel the robot's computer can't forge (a controller record authenticated to the TAU) gives timing the computer can't fake.

### Example

```json
{
  "udm_version": "0.0.11",
  "event_id": "01940000-0000-7000-8000-000000000940",
  "event_type": "security_network_witness",
  "source_id": "tb4-01",
  "source_type": "amr",
  "captured_at": "2026-12-15T10:00:05.010Z",
  "network": {
    "kind": "wifi_deauth",
    "window": {"start": "2026-12-15T10:00:00.000Z", "end": "2026-12-15T10:00:05.000Z"},
    "interface": "wlan0",
    "wifi": {"frame": "deauth", "count": 412, "protected": false, "reason_code": 7,
             "bssid": "aa:bb:cc:dd:ee:01", "pmf_required": true},
    "reason": "412 unprotected de-authentication frames on a network requiring protected frames: forged"
  }
}
```

### Limits

- **The TAU sees what reaches its own interfaces.** It sees de-authentication frames only on a network it's associated with or monitoring, and ARP claims only on links it's attached to.
- **Detection isn't prevention.** Protected management frames (802.11w), pinned neighbour entries and firewalls prevent these attacks. The witness records when they're attempted, and when prevention wasn't in place.
- **A degraded channel can also be honest congestion.** `channel_degraded` records the effect, not the cause; correlate it with `wifi_deauth` and `link_down`.

## Evidence Packages

An evidence package is a self-contained, offline-verifiable record of a set
of events that a **receiver** (the service that collected them) has sealed:
for example, the events around an incident, handed to an investigator,
insurer or regulator. Anyone holding the package and the receiver's public
key can check, without contacting the receiver:

- that the package is exactly what the receiver sealed (a signed manifest
  and a Merkle root over its events);
- that no event was changed, removed or reordered while in the receiver's
  care (content hashes and the receiver's hash chain);
- for each event the receiver kept **as received**, that the producer
  signed it (spec [Provenance Metadata](#provenance-metadata)), independently of
  the receiver's own verdict; and
- the order of each source's events (gaps, replays and rollbacks).

The reference verifier is the `udm-verify` crate, and `udm verify <package>`
on the command line.

### File format

A package is UTF-8 [NDJSON](https://github.com/ndjson/ndjson-spec): one JSON
value per line. The first line is the header; each further line is one event
record, in the manifest's order (ascending `sequence_number`).

```text
{"type":"udm.evidence-package.v1","manifest":{…}}
{"type":"event","event_id":"…","sequence_number":101,"content_hash":"…","previous_hash":"…","event":{…},"received":{…}}
{"type":"event", …}
```

Blank lines are ignored. Readers MUST reject a file whose first line is not
a header with `type` `udm.evidence-package.v1`.

#### Event records

| Field | Type | Meaning |
|---|---|---|
| `type` | string | `event` |
| `event_id` | string | The event's id |
| `sequence_number` | integer | The receiver's sequence number for the event (its position in the receiver's chain) |
| `content_hash` | string | The receiver's [content hash](#content-hash) of `event` |
| `previous_hash` | string | The `content_hash` of the event at `sequence_number − 1` in the receiver's chain |
| `event` | object | The event as the receiver stored it |
| `received` | object | OPTIONAL. The event exactly as the producer sent it |

Receivers often normalise what they store (for example writing timestamps
with `Z` instead of `+00:00`), which changes the producer's
[signing payload](#signing-payload). A receiver that keeps
the event as received lets anyone re-check the producer's signature; without
`received`, only the receiver's recorded verdict is available.

### Manifest

The manifest describes the sealed set and is signed by the receiver.

| Field | Type | Meaning |
|---|---|---|
| `manifest_version` | integer | `3` (this document). Version `2` is described under [Version 2](#version-2-manifests). |
| `issuer` | string | Who sealed the package, e.g. `phycloud` |
| `issued_at` | date-time | When the manifest was issued |
| `locker_id`, `name`, `status`, `scope`, `sealed_at`, `created_at` | | The sealed set's identity, the receiver's selection criteria, and its lifecycle |
| `event_count` | integer | Number of entries in `events` |
| `merkle_algorithm` | string | `rfc9162-sha256` |
| `merkle_root` | string | See [Merkle root](#merkle-root) |
| `events` | array | One entry per event, in order; see below |
| `absences` | array | Periods a source was silent (missed heartbeats), as recorded by the receiver |
| `keys` | array | The producers' public keys; see below |
| `signing_key` | object | OPTIONAL. `{key_id, public_key_pem}` of the key that signs the manifest, for convenience. It does not establish trust: see [Trust](#trust). |
| `signature` | object | `{algorithm, key_id, value}`; see [Signature](#signature) |

Each `events` entry:

| Field | Meaning |
|---|---|
| `event_id`, `sequence_number`, `content_hash` | As in the event record |
| `received_hash` | OPTIONAL. Lowercase hex SHA-256 of the [canonical JSON](#signing-payload) of the event as received (signature included) |
| `signature_status` | The receiver's verdict on the producer signature at ingest: `verified`, `unsigned`, `missing_signature`, `invalid_signature`, `unknown_key`, `key_source_mismatch`, `retired_key`, `revoked_key` or `unverifiable_algorithm` |
| `signer_key_id`, `key_binding`, `sequence_status`, `attestation` | The signing key, whether it is bound to hardware, the receiver's [ordering](#ordering-and-replay) verdict, and the device attestation current at capture |

Each `keys` entry: `key_id` (lowercase hex SHA-256 of the DER
SubjectPublicKeyInfo), `algorithm` (`es256`), `public_key_pem`, and
optionally `source_id` (the source the key belongs to), `binding`
(`hardware` or `software`), `retired_at` and `revoked_at`. Because the
manifest is signed, the receiver vouches for these keys and their
lifecycle; a verifier MAY also use keys it holds itself, and SHOULD prefer
them.

#### Content hash

`content_hash` is the lowercase hex SHA-256 of the stored event's canonical
JSON in the **hash-chain form**. This is the canonical JSON of
[Provenance Metadata](#signing-payload) (keys sorted, compact,
non-ASCII escaped), `null` members kept, with one difference in how floating
point numbers are written:

| | Decimal notation for exponents | Exponent digits | Examples |
|---|---|---|---|
| Signing payload (Python `repr`) | −4 to 15 | at least two | `1e-05`, `1e-07`, `1e+16` |
| Hash-chain form | −5 to 15 | as few as needed | `0.00001`, `1e-7`, `1e+16` |

Both use the shortest digit string that reads back as the same number. In
the hash-chain form `previous_hash` links each event to the one before it
in the receiver's chain, so a removed or altered event breaks the link.
When the package skips sequence numbers (a manifest scoped to some sources
holds only part of the chain), the link across the skip cannot be checked
and verifiers report a discontinuity, not a failure.

#### Merkle root

The root is computed as for [batch signatures](#batch-signatures)
(RFC 9162 §2.1). The leaves are the `events` entries' content hashes, in
order: leaf *i* is `SHA-256(0x00 ‖ bytes(content_hash_i))`, where `bytes` is
the 32 bytes the hex string encodes. No events give `SHA-256("")`.

#### Signature

`signature.value` is the lowercase hex 64-byte `r ‖ s` ES256 signature over
the canonical JSON of the manifest **without** its `signature` member.
`signature.key_id` names the key. A manifest MAY be unsigned
(`signature` absent or `null`), in which case it proves nothing about who
sealed it.

### Trust

A verifier MUST NOT treat a package as authentic because it verifies
against a key the package itself carries: anyone can build a consistent
package with a key of their own. It needs the receiver's public key from
an independent source (the receiver's published key, a contract, a key
pinned on first use) and reports:

| Verdict | Meaning |
|---|---|
| `verified` | Every check passed and the manifest is signed by a key the verifier trusts. |
| `intact_unpinned` | Every check passed, but the signing key is not one the verifier trusts (or was not supplied): consistent, signer unconfirmed. |
| `intact_unsigned` | Every check passed, but the manifest is not signed. |
| `failed` | At least one check failed. |

Producer keys listed in `keys` are trusted to the extent the manifest is.

### Verification

A verifier:

1. checks the manifest signature (and whether its key is trusted);
2. checks `event_count` and recomputes `merkle_root` from `events`;
3. matches every record to its `events` entry by `event_id` (same
   `sequence_number` and `content_hash`; no record missing, unlisted or
   repeated) and checks records are in ascending `sequence_number`;
4. recomputes every record's `content_hash`, and checks `previous_hash`
   wherever consecutive records have consecutive sequence numbers;
5. for each record with `received`: checks `received_hash`, that its
   `event_id`, `source_id` and `event_type` match the stored event, and the
   producer signature (single or batch), then compares the result with the
   receiver's `signature_status`. A receiver claiming `verified` for an
   event whose signature does not verify fails the package;
6. classifies each source's re-verified events for
   [ordering and replay](#ordering-and-replay) and reports
   open gaps.

### Version 2 manifests

Version 2 manifests have no `keys`, `signing_key` or `received_hash`, and
use `merkle_algorithm` `sha256-sorted-pairs`: each level hashes the text
concatenation of each pair of lowercase hex hashes, smaller first, repeating
the last hash of an odd level. Verifiers accept it with a warning; version 3
manifests use the RFC 9162 tree, which also fixes the order of events.

### Conformance

[`conformance/vectors/evidence-package.json`](https://github.com/Phyware-Labs/PhyUDM/blob/main/conformance/vectors/evidence-package.json)
holds the receiver's key and a set of packages, valid and tampered, each
with the verdict and error kinds a verifier must report.

---

## Schema Evolution Guidelines

1. **Adding optional fields:** Allowed in patch versions
2. **Adding new domains:** Allowed in minor versions
3. **Deprecating fields:** Mark with `deprecated: true`, remove in next major version
4. **Renaming fields:** Requires major version; provide migration guide
5. **Changing types:** Requires major version
6. **Extensions:** Vendor extensions can evolve independently of core schema

---

## Data Quality & Validation

### Field Validation Rules

| Field Type | Validation |
|------------|------------|
| `event_id` | UUID format (v4 or v7), globally unique |
| `captured_at` | ISO 8601, must not be in future by >1 second |
| `source_id` | Non-empty string, max 256 characters |
| `*_pct` | Numeric, 0-100 range |
| `*_deg` (heading) | Numeric, 0-360 range |
| `*_deg` (orientation) | Numeric, -180 to 180 range |
| `latitude` | Numeric, -90 to 90 |
| `longitude` | Numeric, -180 to 180 |
| `*_m` (distance) | Numeric, >= 0 |
| `*_mps` (speed) | Numeric |
| `status` fields | Enum: `ok`, `warning`, `error`, `degraded`, `offline` |

### Data Quality Indicators

Events may include quality metadata:

```json
{
  "data_quality": {
    "completeness_score": 0.95,
    "fields_missing": ["gps.altitude_m"],
    "sensor_health": {
      "lidar_front": "ok",
      "camera_front": "degraded",
      "imu_main": "ok"
    },
    "clock_synchronized": true,
    "clock_offset_ms": 2.5,
    "transmission_latency_ms": 45.0,
    "duplicate_detection": false,
    "out_of_order_sequence": false
  }
}
```

### Null Handling

- Null values indicate "not available" or "not applicable"
- Empty arrays indicate "no items" (distinct from null = "not reported")
- Missing fields inherit defaults (typically null or empty)

---

## Streaming & Batching

### Event Batching

For high-frequency telemetry, events may be batched:

```json
{
  "batch": {
    "batch_id": "batch-001",
    "batch_size": 100,
    "first_event_at": "2026-01-02T10:34:58.000000Z",
    "last_event_at": "2026-01-02T10:34:58.990000Z",
    "compression": "gzip",
    "events": [...]
  }
}
```

### Delta Encoding

For bandwidth optimization, events may report only changed fields:

```json
{
  "delta": {
    "base_event_id": "prev-event-id",
    "changed_fields": {
      "location.local.x_m": 15.5,
      "motion.linear_velocity.speed_mps": 1.3
    }
  }
}
```

---

## Implementation Notes

- All timestamps: ISO 8601 with microsecond precision, UTC preferred
- All distances: meters (m)
- All velocities: meters per second (m/s)
- All angles: degrees (deg), unless radians explicitly noted
- All temperatures: Celsius (°C)
- All currents: Amperes (A)
- All voltages: Volts (V)
- All forces: Newtons (N)
- All torques: Newton-meters (N·m)
- Percentages: 0-100 scale (not 0-1)

---

## Appendix A: Source Type → Domain Relevance Matrix

| Source Type | Identity | Location | Motion | Power | Operational | Navigation | Perception | Safety | Actuators | Communication | Compute | AI | Maintenance | Payload | Manipulation | HRI | Coordination | Simulation | Thermal | Audio | Environment | Compliance |
|-------------|:--------:|:--------:|:------:|:-----:|:-----------:|:----------:|:----------:|:------:|:---------:|:-------------:|:-------:|:--:|:-----------:|:-------:|:------------:|:---:|:------------:|:----------:|:-------:|:-----:|:-----------:|:----------:|
| AMR | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ✓ | ○ | ○ | ✓ | ○ | ○ | ○ | ✓ | ✓ |
| Cobot | ✓ | ○ | ○ | ✓ | ✓ | ○ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ○ | ✓ | ✓ | ○ | ○ | ✓ | ○ | ○ | ✓ |
| Drone | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ✓ | ○ | ○ | ✓ | ○ | ✓ | ○ | ○ | ✓ |
| AV | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ✓ | ○ | ✓ | ✓ | ✓ | ✓ |
| Delivery Robot | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ✓ | ○ | ✓ | ✓ | ○ | ✓ | ✓ | ✓ | ✓ |
| Humanoid | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ○ | ✓ | ✓ | ✓ | ✓ |
| Legged Robot | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ○ | ○ | ○ | ○ | ○ | ✓ | ○ | ✓ | ✓ |
| Hospitality Robot | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ✓ | ○ | ✓ | ○ | ○ | ○ | ✓ | ✓ | ✓ |
| Cleaning Robot | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ✓ | ✓ |
| Agricultural Robot | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ✓ | ✓ | ○ | ○ | ○ | ✓ | ○ | ○ | ✓ |
| Construction Robot | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ✓ | ✓ | ○ | ✓ | ○ | ✓ | ○ | ○ | ✓ |
| Mining Robot | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ✓ | ○ | ○ | ✓ | ○ | ✓ | ○ | ○ | ✓ |
| Marine Robot | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ○ | ✓ | ○ | ○ | ○ | ✓ | ✓ | ○ | ✓ |
| Swarm Robot | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ○ | ✓ | ○ | ✓ | ○ | ○ | ○ | ○ | ○ | ○ | ✓ | ○ | ○ | ○ | ○ | ○ |
| Exoskeleton | ✓ | ○ | ✓ | ✓ | ✓ | ○ | ○ | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ○ | ○ | ✓ | ○ | ○ | ✓ | ○ | ○ | ✓ |
| Medical Robot | ✓ | ○ | ○ | ✓ | ✓ | ○ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ✓ | ○ | ○ | ✓ | ○ | ○ | ✓ |
| Simulation | ✓ | ✓ | ✓ | ○ | ✓ | ✓ | ○ | ✓ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ✓ | ○ | ○ | ○ | ○ |

✓ = Typically populated | ○ = Optional/Varies

---

## Appendix B: Vendor Extension Registry

To ensure interoperability, vendors should register their extension namespaces:

| Vendor ID | Vendor Name | Schema URL | Description |
|-----------|-------------|------------|-------------|
| `locus_robotics` | Locus Robotics | `https://locus.io/schemas/udm-ext/v1` | Warehouse AMR extensions |
| `boston_dynamics` | Boston Dynamics | `https://bostondynamics.com/schemas/udm-ext/v1` | Spot, Stretch extensions |
| `universal_robots` | Universal Robots | `https://universal-robots.com/schemas/udm-ext/v1` | UR cobot extensions |
| `tesla_optimus` | Tesla | `https://tesla.com/schemas/udm-ext/v1` | Optimus humanoid extensions |
| `nvidia_isaac` | NVIDIA | `https://nvidia.com/schemas/isaac-udm-ext/v1` | Isaac Sim integration |
| `ros2` | ROS 2 Community | `https://ros.org/schemas/udm-ext/v1` | ROS 2 message mappings |

*To register a vendor extension namespace, open a pull request against this specification.*

---

## Appendix C: Units Reference

| Quantity | SI Unit | UDM Suffix | Notes |
|----------|---------|------------|-------|
| Distance | meters | `_m` | All distances in meters |
| Velocity (linear) | m/s | `_mps` | Meters per second |
| Velocity (angular) | °/s | `_dps` | Degrees per second |
| Acceleration (linear) | m/s² | `_mps2` | Meters per second squared |
| Acceleration (angular) | °/s² | `_dps2` | Degrees per second squared |
| Angle | degrees | `_deg` | 0-360 for heading, ±180 for orientation |
| Angle (joints) | radians | `_rad` | For precision joint control |
| Force | Newtons | `_n` | |
| Torque | Newton-meters | `_nm` | |
| Mass | kilograms | `_kg` | |
| Temperature | Celsius | `_c` | |
| Time duration | seconds | `_sec` | |
| Percentage | 0-100 | `_pct` | Not 0-1 |
| Voltage | Volts | `_v` | |
| Current | Amperes | `_a` | |
| Power | Watts | `_w` | |
| Energy | Watt-hours | `_wh` | |
| Pressure | bar | `_bar` | Also `_kpa`, `_hpa` |
| Frequency | Hertz | `_hz` | |
| Data rate | Mbps | `_mbps` | |
| Sound level | decibels | `_db` | |
| Illuminance | lux | `_lux` | |

---

**Document Version:** 0.0.1  
**Last Updated:** January 2, 2026  
**Maintainer:** UDM Specification Authors