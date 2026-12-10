//! Floats must parse exactly, or canonical JSON (and so every content hash
//! and signature check) differs from what the producer computed.
//!
//! These values are from a real ROS 2 robot's telemetry. With serde_json's
//! default (fast, not always exact) float parser each one comes back one ulp
//! off, and `udm verify` failed intact evidence packages; the crate enables
//! `float_roundtrip` so every consumer parses them exactly.

use udm_verify::canonical::canonical_json;

const FROM_A_ROBOT: &[&str] = &[
    "-0.011527057520046213",
    "-0.013691199270595637",
    "-0.013746866666065595",
    "-0.019170926468558402",
    "-0.019976230764732622",
    "-114.77751519957185",
    "-114.78123599861367",
    "-114.79832112728387",
    "-114.80770069526139",
];

#[test]
fn seventeen_digit_floats_round_trip_through_canonical_json() {
    for text in FROM_A_ROBOT {
        let value: serde_json::Value = serde_json::from_str(&format!("[{text}]")).unwrap();
        assert_eq!(
            canonical_json(&value),
            format!("[{text}]"),
            "{text} parsed inexactly"
        );
    }
}
