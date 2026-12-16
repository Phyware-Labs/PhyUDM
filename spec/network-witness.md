# Network Witness

A robot depends on its networks: the link between its computer and its trusted unit (TAU), and usually a wireless network where agents and operators reach it. An attacker in radio range can jam that network, flood it with forged de-authentication frames, or sit on-path by poisoning ARP. The robot's computer can't be trusted to report its own network being attacked: it may be the target, or the attacker.

A **network witness** is the TAU's own record of what it saw on the robot's networks:
- its links going down and up;
- Wi-Fi management frames it received;
- the link-layer addresses its pinned peers were claimed under;
- the timing of channels it receives directly, such as a controller record.

Like the motion witness ([Motion Witness](./motion-witness.md)), these events SHOULD be signed by the TAU.

## Event type

| `event_type` (schema) | Spec form | Meaning |
|---|---|---|
| `security_network_witness` | `security.network_witness` | Something the TAU observed on the robot's networks. Carries a `network` block whose `kind` says what. |

## The `network` block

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

## Example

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

## Limits

- **The TAU sees what reaches its own interfaces.** It sees de-authentication frames only on a network it's associated with or monitoring, and ARP claims only on links it's attached to.
- **Detection isn't prevention.** Protected management frames (802.11w), pinned neighbour entries and firewalls prevent these attacks. The witness records when they're attempted, and when prevention wasn't in place.
- **A degraded channel can also be honest congestion.** `channel_degraded` records the effect, not the cause; correlate it with `wifi_deauth` and `link_down`.
