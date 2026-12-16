#!/usr/bin/env python3
"""Generate canonical UDM JSON Schema (Draft 2020-12) artifacts.

This is the first-pass schema generator for PhyUDM (current version: see
``VERSION``). It encodes the
known surface area of every domain from the Rust source-of-truth at
``PhyTrace/rust-sdk/src/models/domains/*.rs``.

The schemas are deliberately scoped to:

  * Strong typing for envelope fields + cross-domain enums.
  * Top-level domain field names + primitive types from each
    ``*Domain`` Rust struct.
  * Permissive (``additionalProperties: true``) sub-objects for nested
    types (e.g. ``LocationDomain.local``). Future PRs tighten these once
    ``schemars`` derive is wired into the Rust SDK.

Run from the repo root::

    python3 tools/build_schemas.py

This rewrites every ``schemas/v<VERSION>/**/*.schema.json`` in place;
earlier published versions are never touched. The
generated JSON is the canonical artifact — third-party validators consume
the JSON, not this script.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

VERSION = "0.0.11"
SCHEMA_HOST = "https://schemas.phyudm.org"
BASE_ID = f"{SCHEMA_HOST}/v{VERSION}"
DRAFT = "https://json-schema.org/draft/2020-12/schema"

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "schemas" / f"v{VERSION}"

# ---------------------------------------------------------------------------
# Enums — sourced from PhyTrace/rust-sdk/src/models/enums.rs.
# Variant names are emitted in snake_case (Rust ``#[serde(rename_all =
# "snake_case")]``); explicit overrides via ``#[serde(rename)]`` are
# captured below.
# ---------------------------------------------------------------------------

ENUMS: dict[str, list[str]] = {
    "EventType": [
        "telemetry_periodic", "telemetry_on_change", "telemetry_snapshot",
        "state_transition", "mode_change",
        "task_started", "task_completed", "task_failed", "task_cancelled",
        "goal_reached", "path_blocked", "rerouting",
        "safety_violation", "emergency_stop",
        "system_startup", "system_shutdown", "system_heartbeat",
        "security_ros_graph_baseline", "security_ros_graph_changed",
        "security_ros_graph_unobservable",
        "safety_intervention",
        "security_control_lease",
        "ai_inference",
        "security_motion_witness",
        "security_network_witness",
        "error", "custom",
    ],
    "SourceType": [
        "amr", "agv", "autonomous_forklift", "delivery_robot",
        "cleaning_robot", "inspection_robot", "security_robot",
        "industrial_arm", "cobot", "mobile_manipulator",
        "autonomous_vehicle", "electric_vehicle", "drone",
        "humanoid", "quadruped", "human", "custom", "simulation",
    ],
    "OperationalMode": [
        "autonomous", "manual", "semi_autonomous", "teleoperated",
        "learning", "maintenance", "emergency", "idle",
    ],
    "OperationalState": [
        "off", "booting", "ready", "executing_task", "navigating",
        "manipulating", "charging", "paused", "error",
        "emergency_stopped", "shutting_down", "recovering",
    ],
    "ErrorSeverity": ["info", "warning", "error", "critical", "fatal"],
    "MotionState": [
        "stationary", "moving", "accelerating", "decelerating",
        "rotating", "reversing",
    ],
    "BatteryChemistry": [
        "li_fe_po4", "nmc", "li_co_o2", "lmo", "lead_acid",
        "ni_mh", "solid_state", "other",
    ],
    "ChargingState": [
        "not_charging", "preparing", "charging", "complete", "error",
    ],
    "PowerSource": ["battery", "external", "solar", "fuel_cell", "hybrid"],
    "SafetyState": [
        "normal", "warning", "protective_stop", "emergency_stop",
        "safety_interlock", "reduced_speed",
    ],
    "EStopType": ["software", "hardware", "remote", "automatic"],
    "SafetyZoneType": [
        "warning", "slowdown", "stop", "restricted", "collaborative",
    ],
    "ViolationSeverity": ["low", "medium", "high", "critical"],
    "ViolationType": [
        "speed_exceeded", "zone_violation", "proximity_violation",
        "collision_detected", "stability_violation",
        "force_limit_exceeded", "communication_loss", "sensor_failure",
    ],
    "LocalizationQuality": ["excellent", "good", "fair", "poor", "lost"],
    "PathState": [
        "none", "planning", "valid", "executing", "blocked",
        "completed", "failed",
    ],
    "ObstacleType": [
        "unknown", "static", "dynamic", "human", "robot",
        "vehicle", "temporary",
    ],
    "SensorStatus": ["ok", "degraded", "error", "offline", "calibrating"],
    "GpsFixType": [
        "no_fix", "fix2d", "fix3d", "dgps", "rtk_float", "rtk_fixed",
    ],
    "DetectionConfidence": ["low", "medium", "high", "very_high"],
    "MotorStatus": [
        "ok", "overheating", "overcurrent", "error", "disabled",
    ],
    "GripperState": ["open", "closed", "holding", "moving", "error"],
    "LiftState": ["lowered", "raised", "moving", "intermediate", "error"],
    "NetworkType": [
        "wifi", "ethernet", "cellular", "lora", "bluetooth", "mesh",
    ],
    "ConnectionStatus": ["connected", "disconnected", "connecting", "error"],
    "CellularGeneration": ["3g", "4g", "5g"],
    "LoadStatus": ["empty", "partial_load", "full_load", "overloaded"],
    "ArmState": [
        "home", "moving", "at_target", "grasping", "placing",
        "avoiding", "error",
    ],
    "GraspPhase": [
        "idle", "approaching", "pre_grasp", "closing", "secured",
        "lifting", "failed",
    ],
    "ManipulationControlMode": [
        "position", "velocity", "force", "impedance", "hybrid",
    ],
    "InteractionState": [
        "none", "human_detected", "awaiting_input", "interacting",
        "handover", "following",
    ],
    "HandoverState": [
        "none", "offering", "receiving", "complete", "aborted",
    ],
    "HumanActivity": [
        "unknown", "standing", "walking", "running", "sitting",
        "working", "gesturing",
    ],
    "FleetRole": [
        "independent", "leader", "follower", "swarm_member", "coordinator",
    ],
    "FormationType": [
        "none", "line", "column", "vee", "diamond", "circle", "custom",
    ],
    "TrafficPriority": ["low", "normal", "high", "emergency"],
    "SimulatorType": [
        "gazebo", "isaac_sim", "unity", "unreal", "webots",
        "custom_python", "other",
    ],
    "SimulationFidelity": [
        "low", "medium", "high", "physics_accurate",
    ],
    "ThermalState": ["normal", "elevated", "high", "critical", "cold"],
    "CoolingMode": ["passive", "active", "liquid", "maximum"],
    "SoundType": [
        "unknown", "speech", "alarm", "impact", "machine", "emergency",
    ],
    "DoorState": [
        "open", "closed", "opening", "closing", "locked", "error",
    ],
    "ElevatorState": [
        "idle", "called", "arriving", "doors_open", "boarding",
        "in_transit", "arrived",
    ],
    "ChargingStationState": [
        "available", "occupied", "out_of_service", "reserved",
    ],
    "CertificationStatus": [
        "not_certified", "pending", "certified", "expired",
    ],
    "SafetyIntegrityLevel": [
        "none", "pl_a", "pl_b", "pl_c", "pl_d", "pl_e",
    ],
    "ModelType": [
        "object_detection", "semantic_segmentation",
        "instance_segmentation", "pose_estimation", "depth_estimation",
        "navigation", "anomaly_detection", "speech_recognition",
        "nlu", "custom",
    ],
    "InferenceDevice": ["cpu", "gpu", "npu", "edge_tpu", "fpga"],
    "AnomalySeverity": ["low", "medium", "high", "critical"],
    "ComponentHealth": [
        "healthy", "degraded", "needs_attention", "failed", "unknown",
    ],
    "MaintenanceUrgency": [
        "none", "routine", "soon", "urgent", "critical",
    ],
}


def enum_schema(name: str) -> dict[str, Any]:
    """Reference an enum by name as an inline schema fragment."""
    return {"type": "string", "enum": ENUMS[name]}


# ---------------------------------------------------------------------------
# Primitive helpers.
# ---------------------------------------------------------------------------

OBJECT_REF_REF = "object_ref.schema.json"
HEX = "^[0-9a-f]+$"
HEX_SHA256 = "^[0-9a-f]{64}$"


def f(desc: str | None = None, **extra: Any) -> dict[str, Any]:
    out: dict[str, Any] = {"type": "number"}
    if desc:
        out["description"] = desc
    out.update(extra)
    return out


def i(desc: str | None = None, **extra: Any) -> dict[str, Any]:
    out: dict[str, Any] = {"type": "integer"}
    if desc:
        out["description"] = desc
    out.update(extra)
    return out


def s(desc: str | None = None, **extra: Any) -> dict[str, Any]:
    out: dict[str, Any] = {"type": "string"}
    if desc:
        out["description"] = desc
    out.update(extra)
    return out


def b(desc: str | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {"type": "boolean"}
    if desc:
        out["description"] = desc
    return out


def dt(desc: str | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {"type": "string", "format": "date-time"}
    if desc:
        out["description"] = desc
    return out


def arr(items: dict[str, Any], desc: str | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {"type": "array", "items": items}
    if desc:
        out["description"] = desc
    return out


def obj_open(desc: str | None = None) -> dict[str, Any]:
    """Open-ended nested object (forward-compat for un-schematized sub-types)."""
    out: dict[str, Any] = {"type": "object", "additionalProperties": True}
    if desc:
        out["description"] = desc
    return out


# ---------------------------------------------------------------------------
# Safety interventions (spec/safety-interventions.md).
# ---------------------------------------------------------------------------

INTERVENTION_PHASES = ["started", "ended", "instant", "summary"]
INTERVENTION_ACTIONS = [
    "clamp", "reject", "slow_down", "protective_stop",
    "fallback_engaged", "handback",
]
INTERVENTION_OBSERVATIONS = ["monitor_reported", "inferred_from_topics"]
MONITOR_KINDS = ["software", "safety_rated"]
LIMIT_TYPES = ["speed", "zone", "separation", "force", "workspace", "other"]


def safety_intervention_schema() -> dict[str, Any]:
    """One entry of `safety.interventions`: the robot's safety layer changed
    or refused what a controller asked for."""
    return {
        "type": "object",
        "description": (
            "The robot's safety layer clamped, rejected or overrode a "
            "controller's command; see spec/safety-interventions.md."
        ),
        "properties": {
            "intervention_id": s(
                "Identifier shared by the started and ended events of one episode."
            ),
            "phase": {
                "type": "string",
                "enum": INTERVENTION_PHASES,
                "description": (
                    "started/ended bracket an episode; instant is a one-off; "
                    "summary stands for episodes not recorded one by one."
                ),
            },
            "action": {"type": "string", "enum": INTERVENTION_ACTIONS},
            "started_at": dt("When the episode (or summary window) began."),
            "ended_at": dt("When the episode (or summary window) ended."),
            "monitor": {
                "type": "object",
                "description": "The safety function that intervened.",
                "properties": {
                    "monitor_id": s("e.g. 'nav2-collision-monitor'."),
                    "kind": {"type": "string", "enum": MONITOR_KINDS},
                    "rating": s("Certified level where one exists, e.g. 'PL d', 'SIL 2'."),
                    "config_sha256": s(
                        "SHA-256 of the monitor's configuration in force.",
                        pattern=HEX_SHA256,
                    ),
                },
                "required": ["monitor_id"],
                "additionalProperties": True,
            },
            "rule": {
                "type": "object",
                "description": "The rule or limit that applied.",
                "properties": {
                    "rule_id": s("e.g. 'polygon:FootprintApproach'."),
                    "limit_type": {"type": "string", "enum": LIMIT_TYPES},
                    "limit_value": f(),
                    "unit": s("Unit of limit_value, e.g. 'm/s' (Appendix C)."),
                },
                "additionalProperties": True,
            },
            "proposed": obj_open(
                "The command the controller asked for (at the most severe point)."
            ),
            "applied": obj_open("The command the safety layer let through, if any."),
            "fallback_controller": s("The controller handed control, for fallback_engaged."),
            "proposer": {
                "type": "object",
                "description": (
                    "Who proposed the command. Unknown members are omitted, "
                    "never guessed."
                ),
                "properties": {
                    "node": s("Publishing node, e.g. '/controller_server'."),
                    "agent_id": s(),
                    "lease_id": s("Control lease held at the time, where leases are used."),
                    "code_sha256": s(pattern=HEX_SHA256),
                    "model_sha256": s(pattern=HEX_SHA256),
                    "policy_sha256": s(pattern=HEX_SHA256),
                },
                "additionalProperties": True,
            },
            "observation": {
                "type": "string",
                "enum": INTERVENTION_OBSERVATIONS,
                "description": (
                    "monitor_reported: the monitor said so itself. "
                    "inferred_from_topics: the producer compared the "
                    "monitor's input and output."
                ),
            },
            "commands_affected": i(
                "Commands changed or refused during the episode or window.",
                minimum=0,
            ),
            "episodes": i("Episodes a summary stands for.", minimum=1),
        },
        "required": ["intervention_id", "phase", "action", "monitor", "observation"],
        "allOf": [
            {
                "if": {"properties": {"phase": {"const": "ended"}}, "required": ["phase"]},
                "then": {"required": ["ended_at"]},
            },
            {
                "if": {"properties": {"phase": {"const": "summary"}}, "required": ["phase"]},
                "then": {"required": ["started_at", "ended_at", "episodes"]},
            },
        ],
        "additionalProperties": True,
    }


# ---------------------------------------------------------------------------
# Domain definitions — mirror PhyTrace/rust-sdk/src/models/domains/*.rs.
# Property keys match Rust ``#[serde(rename_all = "snake_case")]`` output.
# ---------------------------------------------------------------------------

DOMAINS: list[tuple[int, str, str, dict[str, Any]]] = [
    (1, "identity", "Identity", {
        "title": "Identity Domain",
        "description": (
            "Who/what is reporting: stable identifiers, hardware/firmware "
            "metadata, organizational placement."
        ),
        "properties": {
            "source_id": s("Stable source identifier."),
            "source_type": enum_schema("SourceType"),
            "platform": s("Vendor platform/product name."),
            "model": s("Model designation."),
            "serial_number": s(),
            "firmware_version": s(),
            "hardware_version": s(),
            "fleet_id": s(),
            "site_id": s(),
            "organization_id": s(),
            "display_name": s(),
            "tags": arr(s()),
            "metadata": {
                "type": "object",
                "description": "Free-form string→string metadata.",
                "additionalProperties": {"type": "string"},
            },
            "mac_address": s(pattern=r"^([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$"),
            "ip_address": s(),
        },
    }),
    (2, "location", "Location", {
        "title": "Location Domain",
        "description": "Where the source is — geo, local, semantic, accuracy.",
        "properties": {
            "latitude": f(minimum=-90, maximum=90),
            "longitude": f(minimum=-180, maximum=180),
            "altitude_m": f(),
            "heading_deg": f(minimum=0, exclusiveMaximum=360),
            "local": obj_open("Local-frame coordinates (x_m, y_m, z_m, ...)."),
            "grid": obj_open("Grid-cell coordinates."),
            "semantic": obj_open("Semantic location (room/zone/poi)."),
            "horizontal_accuracy_m": f(minimum=0),
            "vertical_accuracy_m": f(minimum=0),
            "covariance": obj_open("Covariance matrix entries."),
            "frame_id": s("Coordinate frame identifier (e.g. 'map', 'odom')."),
            "map_id": s(),
            "floor": i(),
        },
    }),
    (3, "motion", "Motion", {
        "title": "Motion Domain",
        "description": "Velocities, accelerations, odometry, motion state.",
        "properties": {
            "speed_mps": f(minimum=0),
            "linear_velocity": obj_open(),
            "angular_velocity": obj_open(),
            "linear_acceleration": obj_open(),
            "angular_acceleration": obj_open(),
            "odometry": obj_open(),
            "motion_state": enum_schema("MotionState"),
            "frame_id": s(),
            "commanded_linear_mps": f(),
            "commanded_angular_dps": f(),
        },
    }),
    (4, "power", "Power", {
        "title": "Power Domain",
        "description": "Battery, charging, power consumption, runtime estimate.",
        "properties": {
            "battery": obj_open("Battery state-of-charge/health/voltage/etc."),
            "charging": obj_open("Charging session details."),
            "power_consumption_w": f(minimum=0),
            "average_power_w": f(minimum=0),
            "power_source": enum_schema("PowerSource"),
            "voltage_v": f(),
            "current_a": f(),
            "estimated_runtime_min": f(minimum=0),
            "estimated_range_m": f(minimum=0),
        },
    }),
    (5, "operational", "Operational", {
        "title": "Operational State Domain",
        "description": "Mode, state, current task, errors, uptime.",
        "properties": {
            "mode": enum_schema("OperationalMode"),
            "state": enum_schema("OperationalState"),
            "previous_state": enum_schema("OperationalState"),
            "time_in_state_sec": f(minimum=0),
            "task": obj_open("Current task description."),
            "queue": obj_open("Pending task queue."),
            "errors": arr(obj_open("Operational error entry.")),
            "error_count": i(minimum=0),
            "is_available": b(),
            "unavailable_reason": s(),
            "uptime_sec": f(minimum=0),
            "last_boot": dt(),
            "mission_id": s(),
            "session_id": s(),
        },
    }),
    (6, "navigation", "Navigation", {
        "title": "Navigation Domain",
        "description": "Localization, SLAM, path, goal, obstacle awareness.",
        "properties": {
            "localization": obj_open(),
            "slam": obj_open(),
            "path": obj_open(),
            "goal": obj_open(),
            "obstacles": arr(obj_open()),
            "obstacle_count": i(minimum=0),
            "semantic_map": obj_open(),
            "costmap": obj_open(),
        },
    }),
    (7, "perception", "Perception", {
        "title": "Perception Domain",
        "description": "Sensor stack, fused detections, environment perception.",
        "properties": {
            "lidar": arr(obj_open()),
            "cameras": arr(obj_open()),
            "imu": obj_open(),
            "gps": obj_open(),
            "uwb": obj_open(),
            "detections": arr(obj_open()),
            "detection_count": i(minimum=0),
            "environment": obj_open(),
            "ultrasonics": arr(obj_open()),
            "bumpers": arr(obj_open()),
            "cliff_sensors": arr(obj_open()),
        },
    }),
    (8, "safety", "Safety", {
        "title": "Safety Domain",
        "description": "Safety state, e-stop, zones, violations, collaborative ops.",
        "properties": {
            "safety_state": enum_schema("SafetyState"),
            "is_safe": b(),
            "e_stop": obj_open(),
            "protective_stop_active": b(),
            "protective_stop_reason": s(),
            "zones": arr(obj_open()),
            "current_zone_ids": arr(s()),
            "proximity": obj_open(),
            "violations": arr(obj_open()),
            "violation_count": i(minimum=0),
            "interventions": arr(
                safety_intervention_schema(),
                "Safety-layer interventions (safety_intervention events).",
            ),
            "collaborative_operation": obj_open(),
            "speed_limit_mps": f(minimum=0),
            "speed_limit_reason": s(),
            "safety_system_ok": b(),
            "safety_plc_status": s(),
            "last_safety_check": dt(),
        },
    }),
    (9, "actuators", "Actuators", {
        "title": "Actuators Domain",
        "description": "Drive motors, joints, grippers, lifts, steering.",
        "properties": {
            "drive_motors": arr(obj_open()),
            "joints": arr(obj_open()),
            "grippers": arr(obj_open()),
            "lifts": arr(obj_open()),
            "steering": arr(obj_open()),
            "hydraulics": obj_open(),
            "pneumatics": obj_open(),
        },
    }),
    (10, "communication", "Communication", {
        "title": "Communication Domain",
        "description": "Network, cellular, fleet comms, integrations, PhyTrace conn.",
        "properties": {
            "network": obj_open(),
            "cellular": obj_open(),
            "fleet": obj_open(),
            "integrations": arr(obj_open()),
            "phytrace": obj_open(),
        },
    }),
    (11, "compute", "Compute", {
        "title": "Compute Domain",
        "description": "CPU, memory, GPU, storage, ROS status, host metadata.",
        "properties": {
            "cpu": obj_open(),
            "memory": obj_open(),
            "gpu": arr(obj_open()),
            "storage": arr(obj_open()),
            "processes": obj_open(),
            "ros": obj_open(),
            "uptime_sec": f(minimum=0),
            "load_average": {
                "type": "array",
                "items": {"type": "number", "minimum": 0},
                "minItems": 3,
                "maxItems": 3,
                "description": "1/5/15-minute load average triple.",
            },
            "kernel_version": s(),
            "os_version": s(),
        },
    }),
    (12, "ai", "Ai", {
        "title": "AI / Reasoning Domain",
        "description": "Deployed models, decisions, anomalies, inference stats.",
        "properties": {
            "models": arr(obj_open()),
            "decisions": arr(obj_open()),
            "anomalies": arr(obj_open()),
            "total_inferences": i(minimum=0),
            "avg_inference_ms": f(minimum=0),
        },
    }),
    (13, "maintenance", "Maintenance", {
        "title": "Maintenance Domain",
        "description": "Health score, component status, diagnostics, schedule.",
        "properties": {
            "health_score": f(minimum=0, maximum=1),
            "components": arr(obj_open()),
            "diagnostics": arr(obj_open()),
            "maintenance_due": arr(obj_open()),
            "last_maintenance": dt(),
            "next_maintenance": dt(),
            "operating_hours": f(minimum=0),
            "urgency": enum_schema("MaintenanceUrgency"),
        },
    }),
    (14, "context", "Context", {
        "title": "Context Domain",
        "description": "Time-of-day, facility, weather, traffic context.",
        "properties": {
            "time": obj_open(),
            "facility": obj_open(),
            "weather": obj_open(),
            "traffic": obj_open(),
        },
    }),
    (15, "payload", "Payload", {
        "title": "Payload / Cargo Domain",
        "description": "Load status, weight, items, compartments, securement.",
        "properties": {
            "load_status": enum_schema("LoadStatus"),
            "total_weight_kg": f(minimum=0),
            "max_weight_kg": f(minimum=0),
            "weight_utilization_pct": f(minimum=0, maximum=100),
            "items": arr(obj_open()),
            "item_count": i(minimum=0),
            "compartments": arr(obj_open()),
            "is_secured": b(),
            "center_of_mass_offset_m": {
                "type": "array",
                "items": {"type": "number"},
                "minItems": 3,
                "maxItems": 3,
                "description": "Center-of-mass offset (x, y, z) in meters.",
            },
        },
    }),
    (16, "manipulation", "Manipulation", {
        "title": "Manipulation Domain",
        "description": "Arm/end-effector state, workspace, grasp, hand-guiding.",
        "properties": {
            "arm_state": enum_schema("ArmState"),
            "end_effector": obj_open(),
            "workspace": obj_open(),
            "grasp": obj_open(),
            "hand_guiding": obj_open(),
            "control_mode": enum_schema("ManipulationControlMode"),
            "collision_avoidance_active": b(),
        },
    }),
    (17, "hri", "Hri", {
        "title": "Human-Robot Interaction Domain",
        "description": "Interaction state, tracked humans, voice, handover, social.",
        "properties": {
            "interaction_state": enum_schema("InteractionState"),
            "tracked_humans": arr(obj_open()),
            "human_count": i(minimum=0),
            "voice": obj_open(),
            "handover": obj_open(),
            "social": obj_open(),
            "gestures": arr(obj_open()),
        },
    }),
    (18, "coordination", "Coordination", {
        "title": "Multi-Agent Coordination Domain",
        "description": "Fleet role, formations, neighbors, swarm/traffic.",
        "properties": {
            "fleet_role": enum_schema("FleetRole"),
            "formation": obj_open(),
            "neighbors": arr(obj_open()),
            "swarm": obj_open(),
            "traffic": obj_open(),
        },
    }),
    (19, "simulation", "Simulation", {
        "title": "Simulation / Digital Twin Domain",
        "description": "Sim flag, simulator info, scenario, digital twin link.",
        "properties": {
            "is_simulated": b(),
            "simulator": obj_open(),
            "scenario": obj_open(),
            "digital_twin": obj_open(),
            "sim_time": dt(),
            "time_scale": f(minimum=0),
            "step_count": i(minimum=0),
        },
    }),
    (20, "thermal", "Thermal", {
        "title": "Thermal Management Domain",
        "description": "Thermal state, per-component temps, cooling/heating.",
        "properties": {
            "thermal_state": enum_schema("ThermalState"),
            "components": arr(obj_open()),
            "ambient_temp_c": f(),
            "cooling_system": obj_open(),
            "heating_system": obj_open(),
            "is_throttling": b(),
        },
    }),
    (21, "audio", "Audio", {
        "title": "Audio Domain",
        "description": "Microphones, speakers, detected sounds, voice output.",
        "properties": {
            "microphones": arr(obj_open()),
            "speakers": arr(obj_open()),
            "sound_detection": arr(obj_open()),
            "voice_output": obj_open(),
            "ambient_noise_db": f(),
        },
    }),
    (22, "environment_interaction", "EnvironmentInteraction", {
        "title": "Environment Interaction Domain",
        "description": "Doors, elevators, charging stations, surface contact.",
        "properties": {
            "doors": arr(obj_open()),
            "elevators": arr(obj_open()),
            "charging_stations": arr(obj_open()),
            "surface": obj_open(),
        },
    }),
    (23, "compliance", "Compliance", {
        "title": "Compliance / Certification Domain",
        "description": "Certifications, functional safety, cybersecurity, regulatory.",
        "properties": {
            "certifications": arr(obj_open()),
            "functional_safety": obj_open(),
            "cybersecurity": obj_open(),
            "regulatory": obj_open(),
        },
    }),
]


# ---------------------------------------------------------------------------
# Envelope, event, object_ref.
# ---------------------------------------------------------------------------

def envelope_schema() -> dict[str, Any]:
    return {
        "$schema": DRAFT,
        "$id": f"{BASE_ID}/envelope.schema.json",
        "title": "UDM Envelope",
        "description": (
            "Required + optional envelope fields shared by every UDM event. "
            "Domain payloads are layered on top of the envelope in "
            "``event.schema.json``."
        ),
        "type": "object",
        "required": [
            "udm_version", "event_id", "event_type",
            "source_id", "source_type", "captured_at",
        ],
        "properties": {
            "udm_version": s(
                "Schema version this event conforms to (SemVer).",
                pattern=r"^\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?$",
            ),
            "event_id": s(
                "Globally unique event identifier; UUIDv7 recommended.",
                minLength=1,
            ),
            "event_type": enum_schema("EventType"),
            "source_id": s("Unique identifier of the emitting source.", minLength=1),
            "source_type": enum_schema("SourceType"),
            "captured_at": dt("ISO-8601 timestamp when data was captured at source."),
            "received_at": dt("ISO-8601 timestamp when ingest layer received the event."),
            "sent_at": dt("ISO-8601 timestamp when source sent the event."),
            "sequence_num": i(
                "Monotonic sequence number from source.", minimum=0,
            ),
            "session_id": s("Session/run identifier for grouping events."),
            "sdk_version": s(
                "Optional emitting SDK version. Rust SDK populates this; "
                "third-party emitters MAY omit it."
            ),
        },
        "additionalProperties": True,
    }


def object_ref_schema() -> dict[str, Any]:
    return {
        "$schema": DRAFT,
        "$id": f"{BASE_ID}/{OBJECT_REF_REF}",
        "title": "Object Reference",
        "description": (
            "Cross-domain reference to a first-class entity. ``kind`` is the "
            "referenced object class (e.g. ``task``, ``zone``, ``map``, "
            "``component``); ``id`` is the stable string identifier."
        ),
        "type": "object",
        "required": ["kind", "id"],
        "properties": {
            "kind": s("Referenced object class.", minLength=1),
            "id": s("Referenced object identifier.", minLength=1),
            "source_id": s("Optional originating source identifier."),
        },
        "additionalProperties": False,
    }


def provenance_schema_fragment() -> dict[str, Any]:
    """Event-level provenance, written by the producer and covered by its
    signature.  See spec/provenance.md for the signing rules."""
    return {
        "type": "object",
        "description": (
            "Producer-side integrity metadata: who signed the event, with "
            "which key and algorithm, its place in the producer's sequence, "
            "and the device's attestation state. Every field except "
            "`signature` is covered by the signature; see spec/provenance.md."
        ),
        "properties": {
            "signer": s(
                "Class of signer, e.g. 'hmac' (shared secret, development) or "
                "'tpm' (non-exportable hardware key)."
            ),
            "algorithm": s(
                "Signature algorithm: 'es256' (ECDSA P-256 with SHA-256) or "
                "'hmac-sha256' (development only). Other values are reserved."
            ),
            "key_id": s(
                "Identifier of the signing key. For 'es256': lowercase hex "
                "SHA-256 of the key's DER SubjectPublicKeyInfo."
            ),
            "signature": s(
                "Signature over the signing payload, lowercase hex. For "
                "'es256': the 64-byte r || s (as in JWS). Absent when the "
                "event is covered by `batch` instead.",
                pattern=HEX,
            ),
            "signed_at": dt("When the producer signed the event."),
            "signed_fields": arr(
                s(),
                "Deprecated: signatures cover the whole event (spec/provenance.md).",
            ),
            "sequence_num": i(
                "Per-source sequence number: starts at 1 and never decreases "
                "while `boot_counter` is unchanged.",
                minimum=1,
            ),
            "boot_epoch": s(
                "Random identifier generated each time the producer starts.",
                minLength=1,
            ),
            "boot_counter": i(
                "Hardware-backed count of producer starts (e.g. a TPM NV "
                "counter); never decreases. Order events by "
                "(boot_counter, sequence_num).",
                minimum=0,
            ),
            "agent_id": s("Identifier of the producing agent instance."),
            "device_attestation": {
                "type": "object",
                "description": "The device's attestation state when the event was captured.",
                "properties": {
                    "mode": {
                        "type": "string",
                        "enum": ["tpm", "software"],
                        "description": (
                            "'tpm': boot state attested by a TPM quote; "
                            "'software': no hardware root of trust."
                        ),
                    },
                    "quote_id": s("Receiver-issued identifier of the latest TPM quote."),
                    "quote_status": s("Receiver's verdict on that quote, e.g. 'verified'."),
                    "warning": s(),
                    "error": s("Why the latest attestation refresh failed, if it did."),
                },
                "required": ["mode"],
                "additionalProperties": True,
            },
            "batch": {
                "type": "object",
                "description": (
                    "Merkle batch signature: the event is a leaf of a signed "
                    "batch statement (spec/provenance.md#batch-signatures)."
                ),
                "properties": {
                    "statement": {
                        "type": "object",
                        "properties": {
                            "type": s(
                                "Statement format; this version defines "
                                "'udm.merkle-batch.v1'.",
                                minLength=1,
                            ),
                            "batch_id": s(minLength=1),
                            "root": s("Merkle root, lowercase hex.", pattern=HEX_SHA256),
                            "leaf_count": i(minimum=1),
                            "first_sequence": i(minimum=1),
                            "last_sequence": i(minimum=1),
                            "boot_epoch": s(),
                            "key_id": s(),
                            "signed_at": dt(),
                        },
                        "required": ["type", "root", "leaf_count"],
                        "additionalProperties": True,
                    },
                    "signature": s(
                        "Signature over the canonical JSON of `statement`, lowercase hex.",
                        pattern=HEX,
                    ),
                    "leaf_index": i("Zero-based position of this event.", minimum=0),
                    "proof": arr(
                        s(pattern=HEX_SHA256),
                        "Audit path from this leaf to the root (RFC 9162), leaf first.",
                    ),
                },
                "required": ["statement", "signature", "leaf_index", "proof"],
                "additionalProperties": True,
            },
        },
        "additionalProperties": True,
    }


GRAPH_CHANGE_KINDS = [
    "node_added", "node_removed",
    "publisher_added", "publisher_removed", "publisher_replaced",
    "publisher_restarted",
    "subscriber_added", "subscriber_removed",
    "participant_unknown",
]
SEVERITIES = ["info", "low", "medium", "high"]


def ros_graph_endpoint() -> dict[str, Any]:
    return {
        "type": "object",
        "description": "A publisher or subscriber as seen through graph discovery.",
        "properties": {
            "node": s("Fully qualified node name, e.g. '/odom_relay'."),
            "gid": s("Endpoint GID, lowercase hex.", pattern=HEX),
            "topic_type": s("Message type, e.g. 'nav_msgs/msg/Odometry'."),
            "qos": obj_open("QoS profile (reliability, durability, depth, ...)."),
            "address": s("Network address of the participant, where known."),
        },
        "required": ["node"],
        "additionalProperties": True,
    }


def ros_graph_schema_fragment() -> dict[str, Any]:
    """Payload of the security_ros_graph_* events (spec/ros-graph.md)."""
    change = {
        "type": "object",
        "properties": {
            "kind": {"type": "string", "enum": GRAPH_CHANGE_KINDS},
            "severity": {"type": "string", "enum": SEVERITIES},
            "topic": s(),
            "node": s(),
            "before": ros_graph_endpoint(),
            "after": ros_graph_endpoint(),
            "detail": s(),
        },
        "required": ["kind", "severity"],
        "additionalProperties": True,
    }
    return {
        "type": "object",
        "description": (
            "Changes in a ROS 2 computation graph relative to a signed "
            "baseline; see spec/ros-graph.md."
        ),
        "properties": {
            "severity": {
                "type": "string",
                "enum": SEVERITIES,
                "description": "The highest severity among `changes`.",
            },
            "baseline_sha256": s(
                "SHA-256 of the canonical JSON of the baseline manifest.",
                pattern=HEX_SHA256,
            ),
            "policy_id": s("Identifier of the graph policy in force."),
            "changes": arr(change, "What changed since the baseline."),
            "manifest": obj_open(
                "The baseline itself (in security_ros_graph_baseline events): "
                "watched topics with their publishers and subscribers."
            ),
            "reason": s("Why the graph cannot be observed (unobservable events)."),
            "observed_at": dt("When the observer saw the graph in this state."),
        },
        "additionalProperties": True,
    }


CONTROL_KINDS = [
    "requested", "granted", "renewed", "released", "expired",
    "revoked", "denied", "handover", "command_rejected",
]


def control_agent() -> dict[str, Any]:
    return {
        "type": "object",
        "description": "The agent asking for, holding or losing control of the robot.",
        "properties": {
            "agent_id": s("Stable identifier of the agent, e.g. 'route-planner'."),
            "key_id": s(
                "SHA-256 of the agent's DER public key (its lease identity).",
                pattern=HEX_SHA256,
            ),
            "node": s("ROS 2 node the agent drives through, e.g. '/green_agent'."),
            "code_sha256": s("Digest of the agent's code.", pattern=HEX_SHA256),
            "model_sha256": s("Digest of the model weights it runs.", pattern=HEX_SHA256),
            "policy_sha256": s("Digest of its policy or prompt configuration.", pattern=HEX_SHA256),
            "measured": b(
                "True when the digests are backed by a TPM quote of the agent's "
                "computer, not just stated by the agent."
            ),
        },
        "required": ["agent_id"],
        "additionalProperties": True,
    }


def control_schema_fragment() -> dict[str, Any]:
    """Payload of security_control_lease events (spec/control-leases.md)."""
    scope = {
        "type": "object",
        "description": "What the lease allows.",
        "properties": {
            "topics": arr(s(), "Control topics the holder may publish, e.g. ['/cmd_vel']."),
            "max_speed_mps": f("Highest commanded linear speed allowed, m/s.", minimum=0),
            "max_yaw_rate_rps": f("Highest commanded turn rate allowed, rad/s.", minimum=0),
            "zones": arr(s(), "Zones the holder may operate in."),
            "duration_s": f("Lease lifetime before renewal, seconds.", exclusiveMinimum=0),
            "max_joint_speed_rps": f("Highest commanded joint speed allowed, rad/s.", minimum=0),
            "max_joint_accel_rps2": f(
                "Highest commanded joint acceleration allowed, rad/s^2.", minimum=0
            ),
            "max_tracking_error_rad": f(
                "How far the robot may be from its last commanded target (commanded vs "
                "observed) before further chunks are refused, rad.",
                minimum=0,
            ),
            "joint_limits": {
                "type": "object",
                "description": "Joint position bounds, {joint: [low, high]}, rad.",
                "additionalProperties": {
                    "type": "array", "items": {"type": "number"}, "minItems": 2, "maxItems": 2,
                },
            },
            "workspace": {
                "type": "object",
                "description": "Cartesian bounds for the tool point, metres, in `frame`.",
                "properties": {
                    "frame": s(),
                    "min": {"type": "array", "items": {"type": "number"},
                            "minItems": 3, "maxItems": 3},
                    "max": {"type": "array", "items": {"type": "number"},
                            "minItems": 3, "maxItems": 3},
                },
                "required": ["min", "max"],
                "additionalProperties": True,
            },
        },
        "additionalProperties": True,
    }
    return {
        "type": "object",
        "description": (
            "Who holds control of the robot, from the lease authority; see "
            "spec/control-leases.md."
        ),
        "properties": {
            "kind": {"type": "string", "enum": CONTROL_KINDS},
            "severity": {"type": "string", "enum": SEVERITIES},
            "lease_id": s("Identifier of the lease."),
            "agent": control_agent(),
            "previous_holder": control_agent(),
            "scope": scope,
            "issued_at": dt("When the lease was granted."),
            "expires_at": dt("When the lease lapses unless renewed."),
            "reason": s("Why control was denied, revoked, expired or a command refused."),
            "policy_id": s("Identifier of the control policy in force."),
            "policy_sha256": s(
                "SHA-256 of the canonical JSON of the control policy.", pattern=HEX_SHA256
            ),
            "operator_override": b("True when a human operator took control."),
            "task": {
                "type": "object",
                "description": (
                    "The instruction or task the lease is for (instruction-aware leases): "
                    "a lease covers one model and one task."
                ),
                "properties": {
                    "instruction_sha256": s(
                        "SHA-256 of the instruction text, UTF-8.", pattern=HEX_SHA256
                    ),
                    "instruction": s("The instruction, when the producer may record it."),
                    "task_id": s("Task identifier, when tasks come from a planner."),
                    "source": s("Who issued it: 'operator', 'planner', an agent id, ..."),
                },
                "additionalProperties": True,
            },
            "command": {
                "type": "object",
                "description": "The refused command (command_rejected events).",
                "properties": {"topic": s(), "node": s(), "detail": s()},
                "additionalProperties": True,
            },
        },
        "required": ["kind"],
        "allOf": [
            {
                "if": {"properties": {"kind": {"enum": ["granted", "renewed"]}}, "required": ["kind"]},
                "then": {"required": ["lease_id", "agent", "expires_at"]},
            },
            {
                "if": {"properties": {"kind": {"enum": ["requested", "denied"]}}, "required": ["kind"]},
                "then": {"required": ["agent"]},
            },
            {
                "if": {"properties": {"kind": {"const": "handover"}}, "required": ["kind"]},
                "then": {"required": ["lease_id", "agent", "previous_holder"]},
            },
            {
                "if": {
                    "properties": {"kind": {"enum": ["denied", "revoked", "command_rejected"]}},
                    "required": ["kind"],
                },
                "then": {"required": ["reason"]},
            },
            {
                "if": {"properties": {"kind": {"enum": ["released", "expired", "revoked"]}}, "required": ["kind"]},
                "then": {"required": ["lease_id"]},
            },
        ],
        "additionalProperties": True,
    }


INFERENCE_DECISIONS = ["accepted", "rejected", "unchecked"]


def inference_schema_fragment() -> dict[str, Any]:
    """Payload of ai_inference events (spec/inference-records.md)."""
    digest = lambda d: s(d, pattern=HEX_SHA256)  # noqa: E731
    frame = {
        "type": "object",
        "description": "One camera frame the model was given.",
        "properties": {
            "camera": s("Camera name, as the robot names it."),
            "sha256": digest("SHA-256 of the raw pixels: uint8, height x width x channels, row-major."),
            "width": i(minimum=1),
            "height": i(minimum=1),
            "channels": i(minimum=1),
            "evidence_ref": s("Where a retained copy of the frame is kept (e.g. an evidence locker object)."),
        },
        "required": ["camera", "sha256"],
        "additionalProperties": True,
    }
    return {
        "type": "object",
        "description": (
            "One action chunk a learned policy produced: the model, what it was given and "
            "what it commanded; see spec/inference-records.md."
        ),
        "properties": {
            "chunk_id": s("Identifier of the chunk, unique per source."),
            "decision": {
                "type": "string",
                "enum": INFERENCE_DECISIONS,
                "description": "Whether the enforcement point let the chunk run.",
            },
            "reason": s("Why the chunk was rejected."),
            "lease_id": s("The control lease the chunk ran (or was refused) under."),
            "model": {
                "type": "object",
                "properties": {
                    "identity": digest("SHA-256 identifying the model, as reported or measured."),
                    "measured": b("True when the identity was measured, not stated, by the server."),
                    "stack": s("Policy-serving stack, e.g. 'openpi', 'gr00t', 'lerobot'."),
                    "deployment": s("Deployment or server name."),
                    "server_key_id": digest("Key id of the policy server that signed the chunk."),
                },
                "required": ["identity"],
                "additionalProperties": True,
            },
            "instruction": {
                "type": "object",
                "description": "The language instruction or task the model was conditioned on.",
                "properties": {
                    "sha256": digest("SHA-256 of the instruction text, UTF-8."),
                    "text": s("The instruction itself, when the producer may record it."),
                    "task_id": s("Task identifier, when instructions come from a planner."),
                    "source": s("Who issued it: 'operator', 'planner', an agent id, ..."),
                },
                "additionalProperties": True,
            },
            "observation": {
                "type": "object",
                "description": "What the model was given.",
                "properties": {
                    "captured_at": dt("When the observation was captured."),
                    "state_sha256": digest(
                        "SHA-256 of the state vector: float64 little-endian, in state_names order."
                    ),
                    "state_names": arr(s()),
                    "frames": arr(frame),
                },
                "additionalProperties": True,
            },
            "chunk": {
                "type": "object",
                "description": "What the model commanded.",
                "properties": {
                    "sha256": digest("SHA-256 of the chunk (spec/inference-records.md#chunk-digest)."),
                    "horizon": i(minimum=1),
                    "interval_s": f("Time between steps.", exclusiveMinimum=0),
                    "action_names": arr(s()),
                    "limits": {
                        "type": "object",
                        "description": "Measured values, e.g. max_joint_speed_rps.",
                        "additionalProperties": {"type": "number"},
                    },
                },
                "required": ["sha256", "horizon", "interval_s"],
                "additionalProperties": True,
            },
            "timing": {
                "type": "object",
                "properties": {
                    "inference_ms": f(minimum=0),
                    "round_trip_ms": f(minimum=0),
                },
                "additionalProperties": True,
            },
        },
        "required": ["decision", "model", "chunk"],
        "allOf": [{
            "if": {"properties": {"decision": {"const": "rejected"}}, "required": ["decision"]},
            "then": {"required": ["reason"]},
        }],
        "additionalProperties": True,
    }


WITNESS_KINDS = [
    "summary", "motion_mismatch", "motion_during_stop", "impact", "tau_decoupled",
    "record_integrity", "record_gap", "source_silent",
]


NETWORK_KINDS = ["summary", "link_down", "link_up", "wifi_deauth", "neighbor_changed",
                 "channel_degraded"]


def network_schema_fragment() -> dict[str, Any]:
    """Payload of security_network_witness events (spec/network-witness.md)."""
    def when(kinds: list[str], required: list[str],
             nested: dict[str, list[str]] | None = None) -> dict[str, Any]:
        cond: dict[str, Any] = {"const": kinds[0]} if len(kinds) == 1 else {"enum": kinds}
        then: dict[str, Any] = {"required": required}
        if nested:
            then["properties"] = {k: {"required": v} for k, v in nested.items()}
        return {"if": {"properties": {"kind": cond}, "required": ["kind"]}, "then": then}

    count = lambda d: i(d, minimum=0)  # noqa: E731
    return {
        "type": "object",
        "description": (
            "What the trusted unit (TAU) observed of the robot's networks, independently of the "
            "robot's computer: its links, Wi-Fi management frames, the link-layer addresses of "
            "its peers and the timing of the command channel; see spec/network-witness.md."
        ),
        "properties": {
            "kind": {"type": "string", "enum": NETWORK_KINDS,
                     "description": "What this network witness event records."},
            "window": {
                "type": "object",
                "description": "The time span the observation covers.",
                "properties": {"start": dt("Start of the window."), "end": dt("End of the window.")},
                "required": ["start", "end"],
                "additionalProperties": True,
            },
            "interface": s("The TAU's interface, e.g. 'eth0', 'wlan0'."),
            "link": {
                "type": "object",
                "description": "The interface's link state.",
                "properties": {
                    "up": b("True when the link is up (carrier present)."),
                    "down_s": f("How long the link was down.", minimum=0),
                },
                "additionalProperties": True,
            },
            "wifi": {
                "type": "object",
                "description": "Wi-Fi management frames the TAU received.",
                "properties": {
                    "frame": s("'deauth' or 'disassoc'."),
                    "count": count("How many in the window."),
                    "protected": b("True when the frames were protected (802.11w); unprotected "
                                   "frames on a network requiring protection are forged."),
                    "reason_code": i("IEEE 802.11 reason code of the last frame."),
                    "bssid": s("The access point's address the frames claimed."),
                    "pmf_required": b("Whether this network requires protected frames."),
                },
                "additionalProperties": True,
            },
            "peer": {
                "type": "object",
                "description": "A peer whose link-layer address the TAU pins.",
                "properties": {
                    "ip": s("The peer's IP address."),
                    "expected_mac": s("The address enrolled for it."),
                    "seen_mac": s("The address the network claimed for it."),
                    "role": s("e.g. 'robot_computer'."),
                },
                "additionalProperties": True,
            },
            "channel": {
                "type": "object",
                "description": "Timing of a command or record channel, measured by the TAU.",
                "properties": {
                    "source": s("Which channel, e.g. 'controller_record', '/cmd_vel_leased'."),
                    "expected_rate_hz": f("The rate it should run at.", exclusiveMinimum=0),
                    "rate_hz": f("The rate observed.", minimum=0),
                    "gap_max_ms": f("Longest gap between messages.", minimum=0),
                    "jitter_p99_ms": f("99th percentile of the deviation from the period.",
                                       minimum=0),
                    "loss": f("Fraction of expected messages missing.", minimum=0, maximum=1),
                },
                "additionalProperties": True,
            },
            "threshold": f("The threshold crossed, in the field's units.", minimum=0),
            "reason": s("Human-readable explanation."),
        },
        "required": ["kind", "window"],
        "allOf": [
            when(["link_down", "link_up"], ["interface", "link"]),
            when(["wifi_deauth"], ["interface", "wifi"], {"wifi": ["frame", "count"]}),
            when(["neighbor_changed"], ["peer"], {"peer": ["ip", "expected_mac", "seen_mac"]}),
            when(["channel_degraded"], ["channel"], {"channel": ["source"]}),
        ],
        "additionalProperties": True,
    }


def witness_schema_fragment() -> dict[str, Any]:
    """Payload of security_motion_witness events (spec/motion-witness.md)."""
    def when(kinds: list[str], required: list[str],
             nested: dict[str, list[str]] | None = None) -> dict[str, Any]:
        cond: dict[str, Any] = {"const": kinds[0]} if len(kinds) == 1 else {"enum": kinds}
        then: dict[str, Any] = {"required": required}
        if nested:
            then["properties"] = {k: {"required": v} for k, v in nested.items()}
        return {
            "if": {"properties": {"kind": cond}, "required": ["kind"]},
            "then": then,
        }

    return {
        "type": "object",
        "description": (
            "The trusted unit (TAU) on the robot cross-checks what the robot reports against a "
            "witness source the robot's computer does not control: its own IMU, a record sent "
            "to it around the robot's middleware (e.g. by the motor controller), or a tap on the "
            "robot's fieldbus; see spec/motion-witness.md."
        ),
        "properties": {
            "kind": {
                "type": "string",
                "enum": WITNESS_KINDS,
                "description": "What this witness event records.",
            },
            "window": {
                "type": "object",
                "description": "The time span the measurement covers.",
                "properties": {
                    "start": dt("Start of the window."),
                    "end": dt("End of the window."),
                },
                "required": ["start", "end"],
                "additionalProperties": True,
            },
            "sensor": {
                "type": "object",
                "description": "The witness source: the TAU's IMU, a controller record, a bus tap.",
                "properties": {
                    "type": s(
                        "Kind of witness source, e.g. 'imu', 'controller_record', 'fieldbus'; "
                        "absent means 'imu'."
                    ),
                    "source": s("Which instance, e.g. the controller's name or the bus interface."),
                    "model": s("Part or producer, e.g. 'ICM-42688-P', 'controller record'."),
                    "rate_hz": f("Sample rate.", exclusiveMinimum=0),
                    "range_g": f("Accelerometer full-scale range.", exclusiveMinimum=0),
                    "frame": s("Frame the measurements are expressed in, e.g. 'base_link'."),
                },
                "additionalProperties": True,
            },
            "measured": {
                "type": "object",
                "description": "What the witness source measured over the window.",
                "properties": {
                    "joint": s("Joint the measurement is for (joint-level sources)."),
                    "position_rad": f("Joint position, rad."),
                    "yaw_rate_rps": f("Yaw rate, rad/s."),
                    "accel_mean_mps2": f(
                        "Mean linear acceleration magnitude with gravity removed, m/s^2.",
                        minimum=0,
                    ),
                    "accel_peak_mps2": f(
                        "Peak linear acceleration magnitude with gravity removed, m/s^2.",
                        minimum=0,
                    ),
                    "vibration_rms_mps2": f("RMS vibration, m/s^2.", minimum=0),
                    "stationary": b("True when the IMU saw no motion."),
                    "tilt_deg": f("Tilt from level, degrees."),
                },
                "additionalProperties": True,
            },
            "reported": {
                "type": "object",
                "description": "What the robot's computer reported or commanded over the window.",
                "properties": {
                    "source": s(
                        "Where the report came from, e.g. '/odom', '/cmd_vel', '/joint_states'."
                    ),
                    "joint": s("Joint the report is for."),
                    "position_rad": f("Reported joint position, rad."),
                    "yaw_rate_rps": f("Reported or commanded yaw rate, rad/s."),
                    "speed_mps": f("Reported or commanded speed, m/s.", minimum=0),
                    "stationary": b("True when the robot reported no motion."),
                    "stop_active": b("True when a stop (protective or emergency) was in force."),
                },
                "additionalProperties": True,
            },
            "disagreement": {
                "type": "object",
                "description": "How far measured and reported differed.",
                "properties": {
                    "metric": s("What was compared, e.g. 'yaw_rate_rps'."),
                    "value": f("The difference."),
                    "threshold": f("The threshold it crossed.", minimum=0),
                    "duration_s": f("How long it stayed over the threshold.", minimum=0),
                },
                "required": ["metric", "value", "threshold"],
                "additionalProperties": True,
            },
            "impact": {
                "type": "object",
                "description": "An acceleration spike the TAU measured.",
                "properties": {
                    "peak_g": f("Peak acceleration, g.", minimum=0),
                    "matched": b("True when the robot reported a matching event."),
                    "matched_event_type": s("Event type of the matching report, e.g. a bumper event."),
                },
                "required": ["peak_g"],
                "additionalProperties": True,
            },
            "integrity": {
                "type": "object",
                "description": (
                    "The state of a witness source's own stream: whether it verified, what is "
                    "missing, how long it has been silent."
                ),
                "properties": {
                    "reason": s("Why the stream failed verification, e.g. 'frame does not verify'."),
                    "session": s("Which connection or session of the source, e.g. its nonce."),
                    "missing_records": i("Records absent from the stream.", minimum=0),
                    "first_missing_seq": i("First missing sequence number.", minimum=0),
                    "last_missing_seq": i("Last missing sequence number.", minimum=0),
                    "gaps": i("Separate runs of missing records.", minimum=0),
                    "dropped_by_source": i(
                        "Records the source reports it could not hand off (e.g. a full buffer), "
                        "cumulative for the session.",
                        minimum=0,
                    ),
                    "unsent_by_source": i(
                        "Records the source reports it could not send, cumulative for the session.",
                        minimum=0,
                    ),
                    "silent_s": f("How long the source has sent nothing.", minimum=0),
                },
                "additionalProperties": True,
            },
            "time_offset_s": f("Estimated TAU-to-robot clock offset."),
            "reason": s("Human-readable explanation."),
        },
        "required": ["kind", "window"],
        "allOf": [
            when(["motion_mismatch", "motion_during_stop"], ["measured", "reported", "disagreement"]),
            when(["impact"], ["impact"]),
            when(["summary"], ["measured"]),
            when(["record_integrity"], ["integrity"], {"integrity": ["reason"]}),
            when(["record_gap"], ["integrity"], {"integrity": ["missing_records"]}),
            when(["source_silent"], ["integrity"], {"integrity": ["silent_s"]}),
        ],
        "additionalProperties": True,
    }


def heartbeat_schema_fragment() -> dict[str, Any]:
    """Liveness payload of `system_heartbeat` events."""
    return {
        "type": "object",
        "description": (
            "Liveness of the producer, sent in `system_heartbeat` events. A "
            "receiver treats a source as overdue after missing heartbeats; "
            "see spec/provenance.md#heartbeats."
        ),
        "properties": {
            "interval_sec": i("Seconds between heartbeats.", minimum=1),
            "agent_id": s("Identifier of the producing agent instance."),
            "agent_version": s("Version of the producing agent."),
        },
        "required": ["interval_sec"],
        "additionalProperties": True,
    }


def event_schema() -> dict[str, Any]:
    domain_refs: dict[str, Any] = {}
    for _, key, _, _ in DOMAINS:
        domain_refs[key] = {"$ref": f"domains/{_domain_filename(key)}"}
    return {
        "$schema": DRAFT,
        "$id": f"{BASE_ID}/event.schema.json",
        "title": "UDM Event",
        "description": (
            "A complete UDM event: envelope fields + optional payloads for "
            "each of the 23 UDM domains + provenance + free-form extensions."
        ),
        "allOf": [{"$ref": "envelope.schema.json"}],
        "type": "object",
        "properties": {
            **domain_refs,
            "provenance": provenance_schema_fragment(),
            "heartbeat": heartbeat_schema_fragment(),
            "ros_graph": ros_graph_schema_fragment(),
            "control": control_schema_fragment(),
            "inference": inference_schema_fragment(),
            "witness": witness_schema_fragment(),
            "network": network_schema_fragment(),
            "extensions": {
                "type": "object",
                "description": (
                    "Free-form extension payload. Vendor-specific keys SHOULD "
                    "be prefixed with ``custom_`` or the vendor namespace; see "
                    "spec/appendix-b.md."
                ),
                "additionalProperties": True,
            },
        },
        "additionalProperties": True,
    }


def _domain_filename(key: str) -> str:
    # 01-identity.schema.json etc.
    for n, k, _, _ in DOMAINS:
        if k == key:
            slug = k.replace("_", "-")
            return f"{n:02d}-{slug}.schema.json"
    raise KeyError(key)


def _domain_filename_by_index(idx: int) -> str:
    for n, k, _, _ in DOMAINS:
        if n == idx:
            slug = k.replace("_", "-")
            return f"{n:02d}-{slug}.schema.json"
    raise KeyError(idx)


def domain_schema(num: int, key: str, _camel: str, body: dict[str, Any]) -> dict[str, Any]:
    fname = _domain_filename_by_index(num)
    return {
        "$schema": DRAFT,
        "$id": f"{BASE_ID}/domains/{fname}",
        "title": body["title"],
        "description": body["description"],
        "type": "object",
        "properties": body["properties"],
        # First-pass forward compatibility: tolerate unknown fields. Future
        # PRs tighten with `additionalProperties: false` once schemars-derived
        # schemas land via the `udm-rust-sdk-consume` task.
        "additionalProperties": True,
    }


# ---------------------------------------------------------------------------
# Writer.
# ---------------------------------------------------------------------------

def _write(path: Path, schema: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(schema, fh, indent=2, sort_keys=False)
        fh.write("\n")


def main() -> None:
    _write(OUT_DIR / "envelope.schema.json", envelope_schema())
    _write(OUT_DIR / "object_ref.schema.json", object_ref_schema())
    _write(OUT_DIR / "event.schema.json", event_schema())
    for num, key, camel, body in DOMAINS:
        fname = _domain_filename_by_index(num)
        _write(OUT_DIR / "domains" / fname, domain_schema(num, key, camel, body))
    print(f"Wrote {2 + 1 + len(DOMAINS)} schemas to {OUT_DIR}/")


if __name__ == "__main__":
    main()
