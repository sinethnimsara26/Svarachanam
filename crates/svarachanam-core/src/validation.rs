use std::collections::BTreeSet;

use serde::Serialize;

use crate::{Audio, InvalidInput, LanguagePack, PackEntry, PackIndex, Recording};

#[derive(Debug, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Stage {
    Json,
    Structure,
    Domain,
}

#[derive(Debug, Serialize)]
pub struct Issue {
    pub stage: Stage,
    pub code: &'static str,
    /// JSON Pointer, or the empty string for the root value.
    pub path: String,
    pub message: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub line: Option<usize>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub column: Option<usize>,
}

#[derive(Default)]
pub(crate) struct Checks(Vec<Issue>);

impl Checks {
    pub(crate) fn require(&mut self, valid: bool, code: &'static str, path: String, message: &str) {
        if !valid {
            self.0.push(Issue {
                stage: Stage::Domain,
                code,
                path,
                message: message.into(),
                line: None,
                column: None,
            });
        }
    }

    pub(crate) fn text(&mut self, value: &str, path: String) {
        self.require(
            !value.trim().is_empty(),
            "required_text",
            path,
            "Must contain non-whitespace text.",
        );
    }

    fn finish(self) -> Result<(), InvalidInput> {
        if self.0.is_empty() {
            Ok(())
        } else {
            Err(InvalidInput { errors: self.0 })
        }
    }
}

fn pack_id(id: &str) -> bool {
    !id.is_empty()
        && id
            .bytes()
            .all(|byte| byte.is_ascii_lowercase() || byte.is_ascii_digit() || byte == b'-')
}

fn language_tag(tag: &str) -> bool {
    tag.len() >= 2
        && tag
            .split('-')
            .all(|part| !part.is_empty() && part.bytes().all(|byte| byte.is_ascii_alphanumeric()))
}

/// These are literal, root-relative web asset paths, with an optional leading "./".
/// Reject URL escapes and platform-relative syntax before either host resolves a path.
fn safe_path(path: &str) -> bool {
    let relative = path.strip_prefix("./").unwrap_or(path);
    !relative.is_empty()
        && !relative.contains(['\\', ':', '?', '#', '%', '<', '>', '"', '|', '*'])
        && !relative.chars().any(char::is_control)
        && relative
            .split('/')
            .all(|part| !part.is_empty() && part == part.trim() && !part.ends_with('.'))
}

fn checksum(value: &str, length: usize, lowercase: bool) -> bool {
    value.len() == length
        && value
            .bytes()
            .all(|byte| byte.is_ascii_hexdigit() && (!lowercase || !byte.is_ascii_uppercase()))
}

pub(crate) fn index(index: &PackIndex) -> Result<(), InvalidInput> {
    let mut checks = Checks::default();
    checks.text(&index.schema_version, "/schemaVersion".into());
    checks.require(
        !index.packs.is_empty(),
        "empty_index",
        "/packs".into(),
        "At least one pack is required.",
    );
    let mut ids = BTreeSet::new();
    let mut paths = BTreeSet::new();
    for (position, entry) in index.packs.iter().enumerate() {
        let path = format!("/packs/{position}");
        checks.require(
            pack_id(&entry.id),
            "invalid_pack_id",
            format!("{path}/id"),
            "Use lowercase ASCII letters, digits, or hyphens.",
        );
        checks.require(
            ids.insert(&entry.id),
            "duplicate_id",
            format!("{path}/id"),
            "Pack IDs must be unique within the index.",
        );
        checks.text(&entry.name, format!("{path}/name"));
        checks.text(&entry.native_name, format!("{path}/nativeName"));
        checks.require(
            language_tag(&entry.bcp47),
            "invalid_language_tag",
            format!("{path}/bcp47"),
            "Expected a language tag.",
        );
        let manifest = &entry.manifest_path;
        checks.require(
            safe_path(manifest),
            "unsafe_path",
            format!("{path}/manifestPath"),
            "Expected a safe relative manifest path.",
        );
        let normalized = manifest.strip_prefix("./").unwrap_or(manifest);
        checks.require(
            paths.insert(normalized),
            "duplicate_manifest_path",
            format!("{path}/manifestPath"),
            "A manifest may appear only once in the index.",
        );
    }
    checks.finish()
}

impl PackEntry {
    /// Compare an index entry with the validated manifest loaded by its caller.
    pub fn validate_reference(
        &self,
        pack: &LanguagePack,
        position: usize,
    ) -> Result<(), InvalidInput> {
        let mut checks = Checks::default();
        let path = format!("/packs/{position}");
        checks.require(
            self.id == pack.id,
            "pack_id_mismatch",
            format!("{path}/id"),
            "Index ID does not match the referenced manifest.",
        );
        checks.require(
            self.bcp47.eq_ignore_ascii_case(&pack.language.bcp47),
            "pack_language_mismatch",
            format!("{path}/bcp47"),
            "Index language tag does not match the referenced manifest.",
        );
        checks.finish()
    }
}

pub(crate) fn pack(pack: &LanguagePack) -> Result<(), InvalidInput> {
    let mut checks = Checks::default();
    checks.require(
        pack_id(&pack.id),
        "invalid_pack_id",
        "/id".into(),
        "Use lowercase ASCII letters, digits, or hyphens.",
    );
    checks.text(&pack.schema_version, "/schemaVersion".into());
    checks.text(&pack.version, "/version".into());
    checks.text(&pack.language.name, "/language/name".into());
    checks.text(&pack.language.native_name, "/language/nativeName".into());
    let iso = &pack.language.iso639_3;
    checks.require(
        iso.len() == 3 && iso.bytes().all(|byte| byte.is_ascii_lowercase()),
        "invalid_language_code",
        "/language/iso639_3".into(),
        "Expected three lowercase ASCII letters.",
    );
    checks.require(
        language_tag(&pack.language.bcp47),
        "invalid_language_tag",
        "/language/bcp47".into(),
        "Expected a language tag.",
    );
    checks.require(
        !pack.categories.is_empty(),
        "empty_pack",
        "/categories".into(),
        "At least one category is required.",
    );

    let mut category_ids = BTreeSet::new();
    let mut recording_ids = BTreeSet::new();
    for (index, category) in pack.categories.iter().enumerate() {
        let path = format!("/categories/{index}");
        checks.text(&category.id, format!("{path}/id"));
        checks.text(&category.label, format!("{path}/label"));
        checks.require(
            category_ids.insert(&category.id),
            "duplicate_id",
            format!("{path}/id"),
            "Category IDs must be unique within the pack.",
        );
        checks.require(
            !category.items.is_empty(),
            "empty_category",
            format!("{path}/items"),
            "At least one recording is required.",
        );
        for (index, recording) in category.items.iter().enumerate() {
            let path = format!("{path}/items/{index}");
            checks.require(
                recording_ids.insert(&recording.id),
                "duplicate_id",
                format!("{path}/id"),
                "Recording IDs must be unique within the pack.",
            );
            validate_recording(&mut checks, recording, &path);
        }
    }
    crate::listening::validate(pack, &mut checks);
    checks.finish()
}

fn validate_recording(checks: &mut Checks, recording: &Recording, path: &str) {
    let attribution = &recording.attribution;
    for (field, value) in [
        ("id", &recording.id),
        ("orthography", &recording.orthography),
        ("attribution/sourceProject", &attribution.source_project),
        ("attribution/sourceUrl", &attribution.source_url),
        ("attribution/contributor", &attribution.contributor),
        ("attribution/license", &attribution.license),
    ] {
        checks.text(value, format!("{path}/{field}"));
    }
    if let Some(context) = &recording.phonetic_context {
        checks.text(context, format!("{path}/phoneticContext"));
    }
    if let Some(speaker) = &attribution.speaker_id {
        checks.text(speaker, format!("{path}/attribution/speakerId"));
    }
    if let Some(media_id) = &attribution.commons_media_id {
        let valid = media_id
            .strip_prefix('M')
            .is_some_and(|id| !id.is_empty() && id.bytes().all(|byte| byte.is_ascii_digit()));
        checks.require(
            valid,
            "invalid_commons_media_id",
            format!("{path}/attribution/commonsMediaId"),
            "Expected M followed by digits.",
        );
    }
    if let Some(sha1) = &attribution.sha1_original {
        checks.require(
            checksum(sha1, 40, false),
            "invalid_checksum",
            format!("{path}/attribution/sha1Original"),
            "Expected a 40-digit hexadecimal SHA-1.",
        );
    }
    if let Some(report) = &recording.processing {
        for (field, value) in [
            ("original_sha256", &report.original_sha256),
            ("processed_sha256", &report.processed_sha256),
        ] {
            checks.require(
                checksum(value, 64, true),
                "invalid_checksum",
                format!("{path}/processing/{field}"),
                "Expected a 64-digit lowercase hexadecimal SHA-256.",
            );
        }
    }
    validate_audio(checks, &recording.audio, &format!("{path}/audio"));
}

fn validate_audio(checks: &mut Checks, audio: &Audio, path: &str) {
    for (field, value) in [
        ("normalizedPath", Some(audio.normalized_path.as_str())),
        ("originalPath", audio.original_path.as_deref()),
    ] {
        if let Some(value) = value {
            checks.require(
                safe_path(value),
                "unsafe_path",
                format!("{path}/{field}"),
                "Expected a safe relative audio path.",
            );
        }
    }
    checks.text(&audio.format, format!("{path}/format"));
    checks.require(
        audio.sample_rate_hz >= 8000,
        "invalid_sample_rate",
        format!("{path}/sampleRateHz"),
        "Sample rate must be at least 8000 Hz.",
    );
    checks.require(
        audio.channels > 0,
        "invalid_channels",
        format!("{path}/channels"),
        "At least one channel is required.",
    );
    checks.require(
        audio.duration_sec.is_finite() && audio.duration_sec > 0.0,
        "invalid_duration",
        format!("{path}/durationSec"),
        "Duration must be positive and finite.",
    );
    for (field, value) in [
        ("normalizedPeakDbfs", audio.normalized_peak_dbfs),
        ("normalizedRmsDbfs", audio.normalized_rms_dbfs),
        ("originalPeakDbfs", audio.original_peak_dbfs),
        ("originalRmsDbfs", audio.original_rms_dbfs),
    ] {
        if let Some(value) = value {
            checks.require(
                value.is_finite(),
                "invalid_audio_level",
                format!("{path}/{field}"),
                "Audio level must be finite.",
            );
        }
    }
}
