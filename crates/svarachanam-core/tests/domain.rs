use serde_json::{Value, json};
use svarachanam_core::{
    Exclusion, LanguagePack, ListeningSession, Stage, inspect_index, inspect_pack,
};

const SAMPLE: &str = include_str!("../../../web/data/packs/tam-in-sample.json");
const PILOT: &str = include_str!("../../../web/data/packs/tam-in-pilot.json");
const INDEX: &str = include_str!("../../../web/data/pack-index.json");

fn fixture(input: &str) -> Value {
    serde_json::from_str(input).unwrap()
}

#[test]
fn validates_both_packs_and_their_index_references() {
    let index = inspect_index(INDEX).unwrap();
    for (position, (text, count)) in [(PILOT, 6), (SAMPLE, 1)].into_iter().enumerate() {
        let (pack, report) = inspect_pack(text).unwrap();
        index.packs[position]
            .validate_reference(&pack, position)
            .unwrap();
        assert_eq!(report.recording_count, count);
        assert_eq!(report.exploratory_listening.eligible, count);
    }
}

#[test]
fn keeps_legacy_and_extension_metadata_on_roundtrip() {
    for original in [fixture(SAMPLE), fixture(PILOT)] {
        let mut original = original;
        original["categories"][0]["items"][0]["futureExtension"] = json!({"notes": ["தமிழ்"]});
        let (pack, _) = inspect_pack(&original.to_string()).unwrap();
        assert_eq!(serde_json::to_value(pack).unwrap(), original);
    }
}

#[test]
fn distinguishes_bad_json_from_wrong_document_shape() {
    for text in ["{", r#"{"id":NaN}"#, r#"{"durationSec":1e999}"#] {
        let error = inspect_pack(text).unwrap_err().errors.remove(0);
        assert!(matches!(error.stage, Stage::Json));
        assert!(error.line.is_some());
    }
    for text in [
        "{}",
        "[]",
        &SAMPLE.replace("\"channels\": 1", "\"channels\": null"),
    ] {
        let error = inspect_pack(text).unwrap_err().errors.remove(0);
        assert!(matches!(error.stage, Stage::Structure));
    }
}

#[test]
fn reports_missing_domain_values_and_invalid_audio_with_pointers() {
    let mut value = fixture(SAMPLE);
    let item = &mut value["categories"][0]["items"][0];
    item["orthography"] = json!(" ");
    item["audio"]["sampleRateHz"] = json!(7999);
    item["audio"]["channels"] = json!(0);
    item["audio"]["durationSec"] = json!(-0.5);
    item["attribution"]["sha1Original"] = json!("bad");
    let errors = inspect_pack(&value.to_string()).unwrap_err().errors;
    for (field, code) in [
        ("orthography", "required_text"),
        ("audio/sampleRateHz", "invalid_sample_rate"),
        ("audio/channels", "invalid_channels"),
        ("audio/durationSec", "invalid_duration"),
        ("attribution/sha1Original", "invalid_checksum"),
    ] {
        let path = format!("/categories/0/items/0/{field}");
        assert!(
            errors
                .iter()
                .any(|issue| issue.path == path && issue.code == code)
        );
    }
}

#[test]
fn rejects_duplicate_categories_and_recordings_across_the_pack() {
    let mut value = fixture(SAMPLE);
    let duplicate = value["categories"][0].clone();
    value["categories"].as_array_mut().unwrap().push(duplicate);
    let errors = inspect_pack(&value.to_string()).unwrap_err().errors;
    assert_eq!(
        errors
            .iter()
            .filter(|error| error.code == "duplicate_id")
            .count(),
        2
    );
}

#[test]
fn rejects_duplicate_index_entries_and_broken_pack_references() {
    let mut value = fixture(INDEX);
    let entry = value["packs"][0].clone();
    value["packs"].as_array_mut().unwrap().push(entry);
    let errors = inspect_index(&value.to_string()).unwrap_err().errors;
    assert!(errors.iter().any(|error| error.code == "duplicate_id"));
    assert!(
        errors
            .iter()
            .any(|error| error.code == "duplicate_manifest_path")
    );

    let index = inspect_index(INDEX).unwrap();
    let (mut pack, _) = inspect_pack(PILOT).unwrap();
    pack.language.bcp47 = "ml-IN".into();
    let errors = index.packs[1]
        .validate_reference(&pack, 0)
        .unwrap_err()
        .errors;
    assert!(errors.iter().any(|error| error.code == "pack_id_mismatch"));
    assert!(
        errors
            .iter()
            .any(|error| error.code == "pack_language_mismatch")
    );
}

#[test]
fn rejects_unsafe_paths_in_both_document_types() {
    for path in [
        "../a.wav",
        "./a/../b.wav",
        "a/./b.wav",
        "/a.wav",
        "//host/a",
        "C:/a.wav",
        "a\\b.wav",
        "%2e%2e/a.wav",
        "a%2fb.wav",
        "https://example.com/a",
        "a.wav#fragment",
        "a//b",
        "a /b",
        "a.wav\n",
        "",
    ] {
        let mut pack = fixture(SAMPLE);
        pack["categories"][0]["items"][0]["audio"]["normalizedPath"] = json!(path);
        assert!(
            inspect_pack(&pack.to_string())
                .unwrap_err()
                .errors
                .iter()
                .any(|error| error.code == "unsafe_path"),
            "{path:?}"
        );

        let mut index = fixture(INDEX);
        index["packs"][0]["manifestPath"] = json!(path);
        assert!(
            inspect_index(&index.to_string())
                .unwrap_err()
                .errors
                .iter()
                .any(|error| error.code == "unsafe_path"),
            "{path:?}"
        );
    }
}

#[test]
fn keeps_pending_pilot_unscored_and_documents_one_speaker() {
    let (_, report) = inspect_pack(PILOT).unwrap();
    assert_eq!(report.contributors.len(), 1);
    assert_eq!(report.speaker_ids.len(), 1);
    assert_eq!(report.exploratory_listening.eligible, 6);
    let scored = report.scored_identification;
    assert_eq!(scored.eligible, 0);
    assert_eq!(
        scored.exclusion_reasons[&Exclusion::AuditoryReviewPending],
        6
    );
    assert_eq!(report.matched_pair_discrimination.eligible, 0);
    assert_eq!(
        report.matched_pair_discrimination.exclusion_reasons
            [&Exclusion::MissingExplicitMatchedPair],
        2
    );
    assert_eq!(
        report.matched_pair_discrimination.exclusion_reasons
            [&Exclusion::ScoredPairPolicyUnavailable],
        4
    );
    assert_eq!(report.speaker_independent_evaluation.eligible, 0);
    assert_eq!(
        report.speaker_independent_evaluation.exclusion_reasons
            [&Exclusion::InsufficientDocumentedSpeakers],
        6
    );
    assert_eq!(
        report.speaker_independent_evaluation.exclusion_reasons
            [&Exclusion::InsufficientContributors],
        6
    );
}

#[test]
fn fails_closed_for_missing_ambiguous_or_incomplete_labels() {
    let (_, legacy) = inspect_pack(SAMPLE).unwrap();
    assert!(legacy.speaker_ids.is_empty());
    assert_eq!(
        legacy.recordings[0].scored_identification_exclusions,
        [Exclusion::MissingLabelVerification]
    );
    let mut sample = fixture(SAMPLE);
    sample["categories"][0]["items"][0]["phoneticLabelStatus"] = json!("ambiguous");
    let (_, report) = inspect_pack(&sample.to_string()).unwrap();
    assert_eq!(
        report.recordings[0].scored_identification_exclusions,
        [Exclusion::AmbiguousLabel]
    );

    sample["categories"][0]["items"][0]["phoneticLabelStatus"] = json!("auditorily-verified");
    sample["categories"][0]["items"][0]["phoneticFocus"] = json!([" "]);
    let (_, report) = inspect_pack(&sample.to_string()).unwrap();
    assert_eq!(
        report.recordings[0].scored_identification_exclusions,
        [Exclusion::MissingPhoneticFocus]
    );
}

#[test]
fn verified_label_allows_identification_only_with_current_evidence() {
    // Synthetic metadata exercises the positive case without altering the pilot.
    let mut input = fixture(PILOT);
    let item = &mut input["categories"][0]["items"][0];
    item["phoneticLabelStatus"] = json!("auditorily-verified");
    let item = &mut input["categories"][0]["items"][1];
    item["phoneticLabelStatus"] = json!("auditorily-verified");
    item["attribution"]["speakerId"] = json!("test-speaker-2");
    item["attribution"]["contributor"] = json!("test-contributor-2");
    let (_, report) = inspect_pack(&input.to_string()).unwrap();
    assert_eq!(report.scored_identification.eligible, 2);
    assert_eq!(report.matched_pair_discrimination.eligible, 0);
    assert_eq!(report.speaker_independent_evaluation.eligible, 0);
    assert_eq!(
        report.speaker_independent_evaluation.exclusion_reasons[&Exclusion::MissingSpeakerSplit],
        6
    );
}

#[test]
fn preserves_processing_measurements_and_checksum_fields() {
    let (pack, _): (LanguagePack, _) = inspect_pack(PILOT).unwrap();
    let item = &pack.categories[0].items[0];
    let report = item.processing.as_ref().unwrap();
    assert_eq!(report.original_sha256.len(), 64);
    assert_eq!(report.processed_sha256.len(), 64);
    assert_eq!(report.before["sample_rate_hz"], item.audio.sample_rate_hz);
}

#[test]
fn exploratory_question_requires_playback_and_reveals_only_once() {
    let mut session = ListeningSession::new(PILOT, "n-contrast").unwrap();
    assert!(session.audio_path().is_err());
    session.advance(0).unwrap();
    assert!(
        session
            .audio_path()
            .unwrap()
            .ends_with("tam-001-normalized.wav")
    );
    assert!(session.answer(0).is_err());
    assert!(session.advance(0).is_err());
    session.mark_heard();
    assert!(session.answer(2).is_err());
    let reveal = session.answer(1).unwrap();
    assert_eq!(reveal.expected, 0);
    assert_eq!(reveal.orthography, "பனி");
    assert!(!reveal.matches_expected);
    assert!(session.answer(0).is_err());
    session.advance(0).unwrap();
    assert!(
        session
            .audio_path()
            .unwrap()
            .ends_with("tam-002-normalized.wav")
    );
    session.mark_heard();
    assert!(session.answer(1).unwrap().matches_expected);
}

#[test]
fn contrast_members_must_resolve_and_match_the_sound() {
    let mut pack = fixture(PILOT);
    pack["contrasts"][0]["pairs"][0][1] = json!("tam-004");
    let errors = inspect_pack(&pack.to_string()).unwrap_err().errors;
    assert!(
        errors
            .iter()
            .any(|error| error.code == "invalid_pair_member")
    );
    pack["contrasts"][0]["pairs"][0][1] = json!("missing-recording");
    assert!(ListeningSession::new(&pack.to_string(), "n-contrast").is_err());
    assert!(ListeningSession::new(SAMPLE, "n-contrast").is_err());
}

#[test]
fn comparison_manifest_matches_curated_acquisition_input() {
    let curated = fixture(include_str!("../../../datasets/tam-pilot-contrasts.json"));
    assert_eq!(fixture(PILOT)["contrasts"], curated);
}
