# Changelog

All notable changes to the Unified Data Model (UDM) specification are
documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
once it reaches `v0.1.0`.

## [Unreleased]

### Fixed

- **`udm-verify` accepted evidence packages without their as-received events.**
  The signed manifest lists the hash of each, but a package from which they had
  been removed was still `verified`, with a warning. Its content was intact; the
  producer's signatures could not be checked any more. It is `failed` now, with
  the error `received_event_missing`; new conformance vector
  `received_event_removed`.
- **`udm-verify` refused genuine signatures over 46 numbers.** All are powers
  of two whose shortest digits are not what correct rounding to that many
  digits gives, 2^-24 (`5.960464477539063e-08`) among them, which 32-bit
  sensors do report. The crate wrote them with one digit too many, so its
  signing payload was not the signer's. The spec is unchanged; new conformance
  vector `odd_powers_of_two`. Content hashes made by earlier versions are still
  accepted: both spellings are the same number.

## [0.0.11] — 2026-12-15

### Added — network witness

- **`spec/network-witness.md`** (also in `spec/udm-spec.md`): the `security_network_witness` event type and its `network` block, the trusted unit's own record of the robot's networks:
  - links down and up;
  - Wi-Fi de-authentication and disassociation frames, with whether they were protected and whether the network requires protection, so forged frames are named;
  - a pinned peer's IP claimed by another link-layer address (ARP poisoning);
  - a channel's timing and completeness, measured by the trusted unit.

  With recommended severities and limits.
- **Schema v0.0.11** (`schemas/v0.0.11/`). v0.0.3 to v0.0.10 are unchanged.
- **Fixtures:** 4 valid and 4 invalid network-witness fixtures, plus a valid `security_network_witness` envelope (213 total). The conformance suite, `make validate`, the `udm` CLI default and `udm-mcp` move to 0.0.11; the CLI still embeds 0.0.3 to 0.0.10.

### Changed

- The Rust crates move from 0.0.10 to 0.0.11.

## [0.0.10] — 2026-12-13

### Added — witness sources and stream integrity

- **`spec/motion-witness.md`** (also in `spec/udm-spec.md`): witness sources
  beyond the trusted unit's IMU. `witness.sensor.type` (`imu`,
  `controller_record`, `fieldbus`; absent means `imu`) and `sensor.source`
  name the source. A controller record, what the motor controller read from
  the hardware and wrote to it each cycle, sent to the trusted unit around the
  robot's middleware, is compared joint by joint: `measured` and `reported`
  gain `joint` and `position_rad`, and `reported.source` may be
  `/joint_states`.
- **Stream integrity:** kinds `record_integrity` (a source's data failed
  verification), `record_gap` (records missing) and `source_silent` (a source
  stopped), with an `integrity` block: `reason`, `session`,
  `missing_records`, `first_missing_seq`, `last_missing_seq`, `gaps`,
  `dropped_by_source`, `unsent_by_source`, `silent_s`. Recommended
  severities, and the guidance that a source drops and counts rather than
  waiting on the trusted unit.
- **Schema v0.0.10** (`schemas/v0.0.10/`). v0.0.3 to v0.0.9 are unchanged.
- **Fixtures:** 4 valid and 4 invalid witness-source fixtures (204 total).
  The conformance suite, `make validate`, the `udm` CLI default and `udm-mcp`
  move to 0.0.10; the CLI still embeds 0.0.3 to 0.0.9.

### Changed

- The Rust crates move from 0.0.9 to 0.0.10.

## [0.0.9] — 2026-12-12

### Added — motion witness

- **`spec/motion-witness.md`** (also in `spec/udm-spec.md`): the
  `security_motion_witness` event type and its `witness` block. The trusted
  unit (TAU) on the robot measures motion with its own IMU, independent of
  the robot's computer, and cross-checks it against what the robot reports:
  the `kind` (`summary`, `motion_mismatch`, `motion_during_stop`, `impact`,
  `tau_decoupled`), the `window`, the `sensor`, what was `measured` and what
  was `reported` (`/odom`, `/cmd_vel`), the `disagreement` (metric, value,
  threshold, duration), the `impact` (peak g, matched to a robot event) and
  the TAU-to-robot clock offset. Recommended severities, and the limits: the
  witness shows what physically happened, not which program commanded it.
- **Schema v0.0.9** (`schemas/v0.0.9/`): the event type and the optional
  `witness` block. v0.0.3 to v0.0.8 are unchanged.
- **Fixtures:** 3 valid and 4 invalid motion-witness fixtures, plus a valid
  `security_motion_witness` envelope (196 total). The conformance suite,
  `make validate`, the `udm` CLI default and `udm-mcp` move to 0.0.9; the CLI
  still embeds 0.0.3 to 0.0.8.

### Changed

- The Rust crates move from 0.0.8 to 0.0.9.

## [0.0.8] — 2026-12-08

### Added — inference records

- **`spec/inference-records.md`** (also in `spec/udm-spec.md`): the
  `ai_inference` event type and its `inference` block, one per action chunk a
  learned policy (VLA, world-action model) produced: the decision
  (`accepted`, `rejected` with a reason, `unchecked`), the control lease, the
  model (`identity`, `measured`, `stack`, `deployment`, `server_key_id`),
  digests of the instruction, state and camera frames (with optional
  `evidence_ref`), the chunk digest, horizon, interval and measured `limits`,
  and timing. Defines each digest so retained data can be matched to a
  signed record offline.
- **Instruction-aware control leases:** an optional `task` object in the
  `control` block (`instruction_sha256`, `instruction`, `task_id`,
  `source`): a lease can cover one model and one task, so every
  instruction change is a signed grant or denial.
- **Arm bounds in the lease scope:** `max_joint_speed_rps`,
  `max_joint_accel_rps2`, `joint_limits`, `workspace` (tool-point box in a
  frame) and `max_tracking_error_rad` (commanded vs observed), with the
  measured values an enforcement point reports against them.
- **Schema v0.0.8** (`schemas/v0.0.8/`): the event type and the optional
  `inference` block. v0.0.3 to v0.0.7 are unchanged.
- **Fixtures:** 3 valid and 5 invalid inference-record fixtures, a valid
  `ai_inference` envelope, a valid control-lease fixture with a task and arm
  bounds, and invalid ones for a bad instruction digest and a workspace
  without corners (188 total). The conformance suite, `make validate`, the `udm`
  CLI default and `udm-mcp` move to 0.0.8; the CLI still embeds 0.0.3 to
  0.0.7.

### Changed

- The Rust crates move from 0.0.7 to 0.0.8.

## [0.0.7] — 2026-12-06

### Added — control leases

- **`spec/control-leases.md`** (also in `spec/udm-spec.md`): the
  `security_control_lease` event type and its `control` block, recording who
  holds control of a robot: the step (`requested`, `granted`, `renewed`,
  `released`, `expired`, `revoked`, `denied`, `handover`,
  `command_rejected`), the lease (`lease_id`, `issued_at`, `expires_at`,
  `scope` with topics, speed and turn-rate limits, zones and duration), the
  agent (`agent_id`, `key_id`, `node`, `code_sha256`, `model_sha256`,
  `policy_sha256`, `measured`), the previous holder of a handover, the
  reason, the policy and an operator override. Recommended severities, and
  how to read "who was in control at time T" from the events.
- **Schema v0.0.7** (`schemas/v0.0.7/`): the event type and the optional
  `control` block, with the fields each step requires (for example
  `granted` requires `lease_id`, `agent` and `expires_at`; `denied` requires
  `agent` and `reason`). v0.0.3 to v0.0.6 are unchanged.
- **Fixtures:** 5 valid and 6 invalid control-lease fixtures, plus a valid
  `security_control_lease` envelope. The conformance suite, `make validate`,
  the `udm` CLI default and `udm-mcp` move to 0.0.7; the CLI still embeds
  0.0.3 to 0.0.6.
- **`udm-verify`**: the package report lists the control-lease steps it
  contains (`events.control`: kind, agent, lease, expiry, reason, and the
  receiver's and the re-checked signature verdicts), so `udm verify` shows
  who held control alongside whether the record is intact.

### Changed

- The Rust crates move from 0.0.6 to 0.0.7, so `udm --version` matches the
  schema the CLI defaults to.

## [0.0.6] — 2026-12-01

### Added — safety interventions

- **`spec/safety-interventions.md`** (also in `spec/udm-spec.md`): the
  `safety_intervention` event type and `safety.interventions` entries,
  recording when a robot's safety function clamped, refused or overrode a
  controller's command: the monitor (`monitor_id`, `kind`, `rating`,
  `config_sha256`), the rule and limit, the proposed and applied command,
  the proposer (`node`, `agent_id`, `lease_id`, `code_sha256`,
  `model_sha256`, `policy_sha256`), `observation` (`monitor_reported` or
  `inferred_from_topics`), and episodes (`started`, `ended`, `instant`,
  `summary`) so producers do not sign one event per command.
- **Schema v0.0.6** (`schemas/v0.0.6/`): the event type and the optional
  `safety.interventions` array. `ended` entries require `ended_at`;
  `summary` entries require `started_at`, `ended_at` and `episodes`.
  v0.0.3 to v0.0.5 are unchanged.
- **Fixtures:** 4 valid and 7 invalid intervention fixtures, plus a valid
  `safety_intervention` envelope. The conformance suite, `make validate`,
  the `udm` CLI default and `udm-mcp` move to 0.0.6; the CLI still embeds
  0.0.3 to 0.0.5.

### Changed

- The Rust crates move from 0.0.5 to 0.0.6, so `udm --version` matches the
  schema the CLI defaults to.

### Added — open verifier and evidence packages

- **`spec/evidence-package.md`** (also in `spec/udm-spec.md`): the
  `udm.evidence-package.v1` format, a receiver's signed manifest (version 3:
  RFC 9162 Merkle root over the events' content hashes, the producers'
  public keys, `received_hash` per event) followed by one NDJSON record per
  event, stored and as received. Defines the hash-chain content hash, the
  trust verdicts (`verified`, `intact_unpinned`, `intact_unsigned`,
  `failed`) and the verification steps. Version 2 manifests (sorted-pairs
  tree) are still accepted, with a warning.
- **`crates/udm-verify`:** an Apache-2.0 verifier with no service
  dependency: canonical JSON and signing payloads, ES256 and HMAC
  signatures, Merkle batch proofs, per-source ordering and replay, and
  evidence packages. No I/O of its own, so it can target WebAssembly and
  other languages.
- **`udm verify <file>`:** verifies an evidence package, an NDJSON event
  stream or a single event. `--trust-key` pins the receiver's key, `--key`
  adds device keys. Exit codes: 0 verified, 1 failed, 3 intact but the
  signer is unconfirmed.
- **`conformance/vectors/evidence-package.json`:** a valid package and
  tampered variants, with the verdict and error kinds each must produce.

### Fixed

- `spec/udm-spec.md` links the evidence package vectors by URL, like the
  other vector links, so the single-file copy works outside the repository.

## [0.0.5] — 2026-11-02

### Added — ROS 2 graph integrity events

- **`spec/ros-graph.md`** (also in `spec/udm-spec.md`): event types
  `security_ros_graph_baseline`, `security_ros_graph_changed` and
  `security_ros_graph_unobservable`, the `ros_graph` block (severity,
  `baseline_sha256`, `policy_id`, `changes` with before/after endpoints,
  `manifest`, `reason`, `observed_at`), the change kinds and recommended
  severities, and the limitations of graph observation.
- **Schema v0.0.5** (`schemas/v0.0.5/`): the three event types and the
  optional `ros_graph` object. v0.0.3 and v0.0.4 are unchanged.
- **Fixtures:** 3 valid and 4 invalid graph-event fixtures, plus a valid
  envelope per new event type. The conformance suite, `make validate`, the
  `udm` CLI default and `udm-mcp` move to 0.0.5; the CLI still embeds 0.0.3
  and 0.0.4.

### Added — release binaries

- **`.github/workflows/release.yml`:** pushing a `v*` tag builds `udm` and
  `udm-mcp` for x86_64 and aarch64 Linux (glibc 2.17+) and for Apple-silicon
  and Intel macOS, and attaches them with a `SHA256SUMS` file to the GitHub
  release. The notes come from this file's section for the version.
  Publishing to crates.io is in the same workflow but stays off until the
  `PUBLISH_CRATES` repository variable is set.

### Changed

- The Rust crates now carry the spec version: `udm-eventstore`,
  `udm-eventstore-memory`, `udm-eventstore-phycloud`, `udm-cli` and
  `udm-mcp` move from 0.0.3 to 0.0.5, so `udm --version` matches the schema
  the CLI defaults to.

## [0.0.4] — 2026-11-01

### Changed — schema version

- The provenance and heartbeat additions below are published as a new
  schema version, **`schemas/v0.0.4/`**. `schemas/v0.0.3/` is restored to
  exactly what was released, and published versions are never edited in
  place. The conformance suite, `make validate` and the `udm` CLI default
  to 0.0.4; `udm validate --schema-version 0.0.3` still works. The `udm-mcp`
  server embeds 0.0.4.
- The combined `spec/udm-spec.md` links to its own heartbeat section and to
  the signing vectors by URL, so the links work wherever the combined spec
  is rendered.

### Added — signed provenance, batch signatures and heartbeats

- **`spec/provenance.md` rewritten** to define producer-side provenance:
  the fields, the signing payload (the event without `null` members and
  without `provenance.signature`, as canonical JSON), the `es256` and
  `hmac-sha256` algorithms and their encodings, ordering and replay
  (`sequence_num`, `boot_epoch`, `boot_counter`), device attestation, Merkle
  batch signatures (`udm.merkle-batch.v1`, RFC 9162 hashing) and
  heartbeats. The same text replaces the provenance section of
  `spec/udm-spec.md`.
- **Schema:** `provenance` gains `signer`, `sequence_num` (≥ 1),
  `boot_epoch`, `boot_counter` (≥ 0), `agent_id`, `device_attestation`
  (`mode`: `tpm` or `software`) and `batch` (statement, signature, leaf
  index, audit path). A top-level `heartbeat` object (`interval_sec` ≥ 1,
  `agent_id`, `agent_version`) and the `system_heartbeat` event type are
  added. All new fields are optional.
- **`conformance/vectors/`:** signing-payload and Merkle batch vectors
  generated by the new `tools/build_vectors.py` (standard library only);
  `make build-conformance` regenerates them.
- **Fixtures:** 4 valid (es256-signed, HMAC development, batch-signed,
  heartbeat) and 8 invalid provenance and heartbeat cases, plus a valid
  `system_heartbeat` envelope.

### Changed — provenance compatibility

- `provenance.signature` and `provenance.batch.signature` must be lowercase
  hex. Prefixed forms such as `ed25519:…` from the earlier example no longer
  validate.
- `provenance.signed_fields` is deprecated: signatures cover the whole
  event. It still validates.
- The earlier example's receiver-side fields (`ingest_node`, `hash`,
  `previous_hash`, `chain_id`, …) are now described as receiver metadata
  that should live outside the producer's block. They still validate.

### Fixed — build

- Bump `async-trait` to 0.1.92 so `cargo clippy -D warnings` passes on Rust
  1.99 (`clippy::double_must_use` fired on the macro-generated trait methods).

### Changed — `udm-eventstore-phycloud` read path

- **`udm-eventstore-phycloud`** now implements the `UdmEventStore` read
  contract against a live PhyCloud deployment over REST: `query_events`
  (index filters pushed down, remaining predicates evaluated client-side),
  `get_event`, `timeline` and `aggregate`. `PhyCloudConfig` gains
  `session_id` scoping, and `udm-mcp` store URLs accept `session_id=` and
  `insecure=true` (local HTTP). The write path is not implemented.

### Added — Phase 3 (final wave): AI cookbook

- **`docs/ai-cookbook/`** with an index + 4 cookbook articles + 4
  seeded NDJSON fixtures, completing Phase 3 of the parent epic.
- **Articles** (each runnable end-to-end via the `memory` adapter, no
  commercial dependencies):
  1. [`01-wire-into-client.md`](./docs/ai-cookbook/01-wire-into-client.md)
     — Claude Desktop / Cursor / Copilot CLI setup recipes pointing
     at the bundled 6-event fixture; ends with a real `timeline`
     prompt and the agent's expected output.
  2. [`02-incident-reconstruction.md`](./docs/ai-cookbook/02-incident-reconstruction.md)
     — Walks the LLM through reconstructing a hardware e-stop on
     `amr-014` at `2026-03-14T14:22:03Z` using
     `incident_reconstruction` + `correlate_events` + `explain_field`.
     Full tool-call trace + root-cause narrative.
  3. [`03-compliance-audit.md`](./docs/ai-cookbook/03-compliance-audit.md)
     — Bulk ISO/TS 15066 evidence pull over Q1 2026 across 3 cobots:
     `compliance_audit` → `query_events` → `aggregate` → per-event
     `get_event` for citation. 195 in-scope events, 67 force-limit
     violations, per-source bucket counts.
  4. [`04-fleet-health-qa.md`](./docs/ai-cookbook/04-fleet-health-qa.md)
     — Operator-style Q&A across an 8-robot warehouse-east fleet
     using `aggregate` (min SoC), `timeline` (mode changes), and
     `query_events` (safety violations). Live-telemetry-as-conversation
     pattern.
- **Datasets** at `docs/ai-cookbook/datasets/` (regenerable via
  `python3 docs/ai-cookbook/build_datasets.py`):
  - `wire-into-client.ndjson` (6 events)
  - `incident-amr-014.ndjson` (14 events)
  - `compliance-iso-ts-15066-q1.ndjson` (195 events)
  - `fleet-health-warehouse-east.ndjson` (242 events)
  Every event in every dataset validates against
  `schemas/v0.0.3/event.schema.json`.
- **Each article**: scenario, setup, full tool-call trace (MCP tool
  name + arguments + truncated result), final agent output, copy-pasteable
  "Try it yourself" prompt, and an optional "Going to production with
  PhyCloud" appendix.

### Manual verification still needed

The acceptance criterion *"tested against ≥2 actual LLM clients
(Claude Desktop + one of Cursor / Copilot CLI / Continue) and
confirmed working"* requires interactive verification that can't be
driven by CI. All tool call paths exercised by the cookbook are
covered by `crates/udm-mcp/tests/mcp_integration.rs`, but the
end-to-end "type the prompt in Claude Desktop, see the answer"
workflow needs a human-in-the-loop pass before the OSS launch.


### Added — Phase 3 (third wave): `udm-mcp` MCP server ⭐

- **New `udm-mcp` crate** (`crates/udm-mcp/`) producing a stdio MCP
  server built on the official `rmcp 1.7` Rust SDK. Speaks JSON-RPC 2.0
  per the [Model Context Protocol specification](https://modelcontextprotocol.io);
  every log line goes to stderr so it doesn't corrupt the stdout
  framing.
- **10 tools** registered via `#[tool_router]`, each with auto-generated
  `input_schema` via `schemars`:
  - **Data-plane (7):** `query_events`, `get_event`, `timeline`,
    `correlate_events`, `aggregate`, `compliance_audit`,
    `incident_reconstruction`.
  - **Schema introspection (3):** `explain_field`, `list_event_types`,
    `validate_udm_event`.
- **Backend-agnostic.** Consumes the `UdmEventStore` trait; ships the same `memory:` and `phycloud:` URL schemes as
  the `udm` CLI for backend selection. Tools fail with a clear
  `Unsupported` error when the active backend can't service a request
  (so e.g. the phycloud-stub returns a clear "not yet implemented"
  diagnostic instead of silently failing).
- **Embedded schemas** — `validate_udm_event` and `explain_field` use
  the same `include_str!`-embedded v0.0.3 artifacts the CLI ships, so
  the binary is self-contained and works offline.
- **Compliance lookup table** mirrors the CLI's (iso-ts-15066,
  iso-13482, ansi-ria-r15.06, iso-3691-4) so analysts get identical
  audit semantics across CLI and MCP surfaces.
- **Filter expression parser** is duplicated from the CLI (deliberately
  — keeps `udm-mcp` from depending on the CLI's clap surface). Same
  grammar: `field=value`, `field!=value`, `field in [a,b]`,
  `field contains text`, `field exists`.
- **End-to-end integration test** (`crates/udm-mcp/tests/mcp_integration.rs`)
  spawns the binary, drives the full JSON-RPC handshake + 5 tool calls
  over stdio, asserts every tool name appears in `tools/list` and that
  each call returns the expected payload shape.


### Added — Phase 3 (second wave): `udm` CLI

- **New `udm-cli` crate** (`crates/udm-cli/`) producing a self-contained
  `udm` binary. Schemas embedded via `include_str!` so validation works
  offline. Backed by the same `UdmEventStore` trait the upcoming
  `udm-mcp` server uses.
- **Schema / validation subcommands** (CI- and author-facing):
  - `udm validate <file> [--schema-version]` — validate a payload
    against the canonical event schema (uses the `boon` Draft 2020-12
    validator).
  - `udm schema show [version] [--artifact event|envelope|object_ref|<domain>]`
    — print a JSON Schema artifact.
  - `udm schema diff <left> <right>` — unified textual diff of two
    event schemas.
  - `udm explain <field-path>` — print spec metadata (`type`,
    `description`, `enum`) for any JSON-Pointer-style field path.
  - `udm conformance run [--schema-version] [--external <bin>]` — run
    the bundled conformance suite against the embedded validator or an
    external validator binary.
  - `udm template --source-type --event-type --domains` — print a
    skeleton event for hand-editing.
- **Analysis subcommands** (operator- and LLM-agent-facing):
  - `udm query --filter EXPR --from --to --limit --cursor --source-id`
    — paginated structured search; outputs JSON-Lines.
  - `udm get <event_id> [--include-provenance]` — fetch one event.
  - `udm timeline <source_id> --from --to` — time-ordered event stream
    for one source.
  - `udm correlate <event_id> --window --domains` — find related events
    across domains around a seed event.
  - `udm audit <standard> --from --to [--source-id]` — compliance audit
    (built-in: `iso-ts-15066`, `iso-13482`, `ansi-ria-r15.06`,
    `iso-3691-4`).
  - `udm aggregate --field --by --agg --from --to --filter` — group /
    fleet metrics (`count`/`sum`/`avg`/`min`/`max`).
- **Backend selection** via `--store URL` or `UDM_STORE` env var.
  Supported: `memory:///path.ndjson` (in-process); `phycloud://endpoint`
  (a stub at the time).
- **Filter expression syntax** (shared by `query` and `aggregate`):
  `field=value`, `field!=value`, `field in [a,b,c]`,
  `field contains text`, `field exists`.
- **Output format** is JSON-Lines by default (pipes cleanly to `jq` and
  LLM agents); `--output pretty` for human consumption.
- **14 integration tests** under `crates/udm-cli/tests/cli_integration.rs`
  cover every subcommand end-to-end against the `memory` adapter and
  the embedded schema bundle.


### Added — Phase 3 (first wave): `UdmEventStore` adapter trait

- **New Rust workspace** at the repository root (`Cargo.toml` +
  `clippy.toml`). All future Rust crates land under `crates/`.
- **`udm-eventstore`** crate (`crates/udm-eventstore/`) — the adapter
  trait that lets UDM analysis tooling query any UDM-conforming
  telemetry backend through a single contract. Surface:
  - `UdmEventStore` (`async_trait`): `get_event`, `query_events`,
    `timeline`, `aggregate`, `capabilities`.
  - `UdmEvent` typed envelope mirroring `schemas/v0.0.3/event.schema.json`
    (required + optional envelope fields, 23 domain map, `provenance`,
    free-form `extensions`).
  - Query layer: `EventQuery`, `Predicate` (`Eq` / `Ne` / `In` /
    `Contains` / `Exists` / `And` / `Or` over JSON-Pointer-style
    paths), `OrderBy`, `EventPage`, `TimeRange`,
    `AggregateQuery`/`AggregateBucket`/`AggregateResult`,
    `StoreCapabilities`, `GetEventOptions`.
  - `Error` taxonomy: `Unsupported`, `InvalidQuery`, `NotFound`,
    `Unavailable`, `Forbidden`, `Serde`, `Io`, `Backend`.
  - **Reusable conformance harness** at
    `udm_eventstore::conformance::run_full_suite(...)` — community
    adapters self-test by hydrating the bundled deterministic fixture
    (`conformance.ndjson`, 6 events / 3 sources / 4 event types) and
    running the same suite.
- **`udm-eventstore-memory`** crate
  (`crates/udm-eventstore-memory/`) — in-process `Vec<UdmEvent>`
  adapter, constructible from a `Vec<UdmEvent>`, an NDJSON string, or
  an NDJSON file. Advertises full capability support
  (`supports_aggregation: true`, `supports_full_text: true`,
  `supports_ordered_streaming: true`); useful as a behavioural ceiling
  against which to test other adapters. Passes the full conformance
  suite. Scope: testing, demos, cookbook reproducibility — **not a
  production deployment target**.
- **`udm-eventstore-phycloud`** crate
  (`crates/udm-eventstore-phycloud/`) — **stub** at v0.0.3. Compiles,
  exposes `PhyCloudConfig` + `PhyCloudStore`, implements every trait
  method by returning `Error::Unsupported`.
  Capabilities accurately report the adapter as not yet implemented so
  downstream tooling fails closed rather than appearing to work.
- **Rust CI** (`.github/workflows/rust-ci.yml`): `cargo fmt --check`,
  `cargo clippy -D warnings`, `cargo test --workspace --all-targets`,
  `cargo build --release` on every push + PR.
- **Makefile** Rust targets: `rust-fmt`, `rust-clippy`, `rust-test`,
  `rust-build`, `rust-check`, `rust-all`. Folded into the top-level
  `make check`.


### Added — Phase 2: Machine-Readable Schema Artifacts

- **JSON Schema (Draft 2020-12) artifacts** under
  [`schemas/v0.0.3/`](./schemas/v0.0.3/) — `envelope.schema.json`,
  `event.schema.json`, `object_ref.schema.json`, and 23 domain schemas
  under `schemas/v0.0.3/domains/`. All schemas use stable
  `https://schemas.phyudm.org/v0.0.3/...` `$id`s and resolve refs
  relative to the version directory.
- **Schema versioning contract** at
  [`spec/versioning.md`](./spec/versioning.md): SemVer rules,
  `udm_version` envelope semantics, canonical `$id` URL pattern,
  cross-version compatibility matrix, deprecation policy with explicit
  windows. Renamed from `spec/schema-versioning.md` and expanded.
 
- **Conformance suite** under [`conformance/`](./conformance/) with 129
  fixtures partitioned into `valid/` (67), `invalid/` (46), `edge/` (15),
  and `legacy/` (1). Each fixture is paired with a `*.meta.yaml`
  describing purpose, `expected_result`, schema path, and (for
  `invalid/`) the expected failure keyword. Designed to run against any
  Draft 2020-12 validator, not just the reference implementation.
 
- **Changelog enforcement workflow** at
  [`.github/workflows/schema-ci.yml`](./.github/workflows/schema-ci.yml)
  plus `tools/changelog_check.py` and `make changelog-check` for local
  runs. PRs that modify `schemas/` or `spec/` without updating
  `CHANGELOG.md` are rejected.
- **Reference toolchain** under `tools/`:
  - `build_schemas.py` — regenerates `schemas/v<ver>/*.json` from the
    Rust source-of-truth (`PhyTrace/rust-sdk/src/models/`).
  - `build_conformance.py` — regenerates the fixture suite.
  - `validate.py` — Python reference validator (`make validate`,
    `make validate-fixture ARGS=path/to.json`).
  - `changelog_check.py` — local mirror of the CI guard.
- **`Makefile`** with `install`, `build`, `validate`, `changelog-check`,
  `check` targets.
- **`spec/index.md`** updated to reflect that v0.0.3 ships 23 structured
  domain schemas; the previously-listed "Extensions Domain" remains as
  narrative-only design intent and is implemented in v0.0.3 via the
  envelope-level `extensions` field.

### Drift report — Rust models vs. markdown spec vs. PhyCloud fixture

The following discrepancies were
discovered while authoring the JSON Schemas and are resolved in the
spec (not silently in code):

| Source                            | Field / Concept                                           | Canonical position in `v0.0.3`                                                                                                              |
|-----------------------------------|-----------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------|
| Markdown spec lists 24 domains    | "Extensions Domain"                                       | The 24th domain is **narrative-only** in v0.0.3. The canonical schema set is 23 structured domains + the envelope-level `extensions` field, matching the Rust SDK. A structured Extensions Domain may be added in a future MINOR release (per `spec/versioning.md`). |
| Markdown envelope schema          | `udm_version, event_id, event_type, source_id, source_type, captured_at, received_at, sent_at, sequence_num, session_id` | Codified verbatim; Rust SDK additionally populates `sdk_version` (now optional in the envelope schema).                                       |
| Rust envelope adds `provenance`   | Per-event integrity metadata                              | Codified as a top-level optional `provenance` object on the event schema (signature/key_id/algorithm/signed_fields/signed_at).               |
| Rust envelope adds `extensions`   | Free-form extension payload                               | Codified as a top-level optional `extensions` object with `additionalProperties: true`; vendor-namespaced keys per [`spec/appendix-b.md`].   |
| PhyCloud `udm_event_request.json` | `udm_version: "1.0"`                                       | Non-canonical. Canonical form requires full SemVer (`MAJOR.MINOR.PATCH`). PhyCloud fixture to be regenerated against v0.0.3 in the PhyTrace SDKs. |
| PhyCloud `udm_event_request.json` | `event_type: "telemetry"`                                  | Non-canonical. Canonical taxonomy uses `telemetry_periodic` / `telemetry_on_change` / `telemetry_snapshot`.                                  |
| PhyCloud `udm_event_request.json` | `identity.robot_id`                                        | Non-canonical alias of `identity.source_id`. Canonical schema uses `source_id`; alias not currently honored.                                 |
| PhyCloud `udm_event_request.json` | `location.{x,y,frame}`                                     | Non-canonical flat form. Canonical schema uses `location.local.{x_m,y_m,z_m}` + `location.frame_id`. Units are mandatory in canonical names. |

The legacy fixture has been preserved under
[`conformance/legacy/`](./conformance/legacy/) with a per-fixture
`drift` block documenting each item above. The fixture is reported as
`DRIFT` (informational) by `make validate` and does NOT gate suite
pass/fail. Resolution is tracked in the PhyTrace Rust and Python SDKs.

The follow-up task `udm-rust-sdk-consume` will replace the hand-coded
generator in `tools/build_schemas.py` with `schemars`-derived schemas
emitted directly from the Rust models. At that point the schema set
will tighten domain bodies (currently `additionalProperties: true`) to
`additionalProperties: false` with full nested-type coverage; this is
expected to be the first MINOR bump (`v0.1.0`) and will follow the
deprecation policy in [`spec/versioning.md`](./spec/versioning.md).

### Changed

- Renamed `spec/schema-versioning.md` → `spec/versioning.md` and
  expanded the contents (SemVer rules, `$id` pattern, compatibility
  matrix, deprecation policy, stability tiers). All internal links
  updated.
- `README.md` updated: Phase 2 status badges, links to schemas /
  conformance / versioning, canonical quickstart event payload (the
  previous example used pre-Phase-2 field names — `timestamp` vs
  `captured_at`, `event_type: "telemetry.location"` vs
  `telemetry_periodic`, flat `location.{x,y}` vs `location.local`).
- `spec/index.md` updated to describe the 23-vs-24 domain split.

### Changed — Phase 1 (already landed; kept for context)

- Extracted UDM from the private PhyWare monorepo into a standalone
  open-source repository, preserving full commit history.
- Rebranded the specification from "PhyTrace Unified Data Model" to
  the vendor-neutral "Unified Data Model" (UDM).
- Replaced the `phyware.io` schema host with the neutral
  `schemas.phyudm.org` host (final domain TBD before `v0.1.0`).
- Reorganized the monolithic `udm_spec.md` into a navigable `spec/` tree.

### Added — Phase 1 (already landed; kept for context)

- `LICENSE` (Apache-2.0), `NOTICE`, `CODE_OF_CONDUCT.md` (Contributor
  Covenant 2.1), `CONTRIBUTING.md`, top-level `README.md`.

## [0.0.3] - 2026-01-12

### Added
- **24th Domain — Extensions Domain**: First-class envelope for vendor,
  proprietary, experimental, and customer-specific extensions to UDM,
  enabling extensibility without polluting standard domains.
- **Compliance/Certification Domain (#23)**: For regulatory and audit
  requirements (ISO/IEC standards, SOC 2, GDPR, OSHA, etc.).
- **Vendor Extension Registry (Appendix B)**: Reserved namespaces for
  major robotics vendors (Locus, Boston Dynamics, Universal Robots,
  Tesla Optimus, NVIDIA Isaac, ROS 2, ...).

### Changed
- Renamed historical "vendor_extensions" envelope field usage to flow
  through the canonical Extensions Domain.

## 0.0.2 - 2026-01-02

### Added
- **Object References**: First-class `object_ref` schema (`type` + `id`
  + optional context) for cross-event entity correlation.
- **Source Types Catalog**: Canonical enumeration of data origins (robot,
  fleet manager, simulator, edge gateway, cloud aggregator).
- **Schema Version & Compatibility**: Versioning contract with explicit
  forward/backward compatibility guarantees.

### Changed
- Tightened ID semantics across domains.

## 0.0.1 - 2026-01-02

### Added
- Initial draft of the Unified Data Model specification.
- Core envelope, event-type taxonomy, and 22 telemetry domains:
  Identity, Location, Motion, Power, Operational State, Navigation,
  Perception, Safety, Actuators, Communication, Compute, AI/Reasoning,
  Maintenance, Context, Payload/Cargo, Manipulation, Human-Robot
  Interaction, Multi-Agent Coordination, Simulation/Digital Twin,
  Thermal Management, Audio, Environment Interaction.
- OpenTelemetry compatibility layer mapping UDM event types to OTel
  primitives.
- Provenance metadata for immutability and chain-of-custody.

[Unreleased]: https://github.com/Phyware-Labs/PhyUDM/compare/v0.0.3...HEAD
[0.0.3]: https://github.com/Phyware-Labs/PhyUDM/releases/tag/v0.0.3
