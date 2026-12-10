use std::{
    path::{Path, PathBuf},
    process::Command,
};

use serde_json::Value;

fn repo() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

#[test]
fn index_validates_referenced_packs_and_audio_assets() {
    let output = Command::new(env!("CARGO_BIN_EXE_svarachanam-cli"))
        .current_dir(repo())
        .args(["index", "web/data/pack-index.json", "web"])
        .output()
        .unwrap();
    let output_json: Value = serde_json::from_slice(&output.stdout).unwrap();
    assert!(output.status.success(), "{output_json}");
    assert_eq!(output_json["packs"][1]["recording_count"], 6);
    assert_eq!(
        output_json["packs"][1]["scored_identification"]["eligible"],
        0
    );
}

#[test]
fn rejects_an_index_as_a_language_pack_with_json_error() {
    let output = Command::new(env!("CARGO_BIN_EXE_svarachanam-cli"))
        .current_dir(repo())
        .args(["pack", "web/data/pack-index.json"])
        .output()
        .unwrap();
    assert!(!output.status.success());
    let output: Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(output["errors"][0]["stage"], "structure");
}
