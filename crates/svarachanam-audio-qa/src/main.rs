//! Native, local-only WAV qualification and an explicitly bounded tail operation.
mod impulse;
mod lexical;
mod restore;
mod review;
use serde::{Deserialize, Serialize, de::DeserializeOwned};
use serde_json::json;
use sha2::{Digest, Sha256};
use std::{
    collections::BTreeSet,
    env,
    fs::File,
    io::{self, Cursor, Read, Write},
    path::{Path, PathBuf},
    process::ExitCode,
};
use svarachanam_audio_qa::meter::{self, NATIVE_METHOD};

const SCHEMA: &str = "svarachanam.audio-qa/v1";
const POLICY: &str = "pilot-1";
const SCHEMA_V2: &str = "svarachanam.audio-qa/v2";
const MAX_BYTES: usize = 16 * 1024 * 1024;
const MAX_MANIFEST: usize = 1024 * 1024;
const MAX_CANDIDATES: usize = 1000;
const METER: &str = "svarachanam.fixed-mask-k+ffmpeg-true-peak/v1";
const HEADROOM: f64 = -1.5;
const PAIR_GAP: f64 = 0.5;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Manifest {
    schema: String,
    #[serde(default)]
    edge: Edge,
    assets: Vec<Asset>,
    #[serde(default)]
    pairs: Vec<Pair>,
}

#[derive(Clone, Deserialize, Serialize)]
#[serde(default, deny_unknown_fields)]
struct Edge {
    frame_ms: u32,
    relative_db: f64,
    quiet_ms: u32,
    tail_event_dbfs: f64,
    cut_discontinuity_dbfs: f64,
}
impl Default for Edge {
    fn default() -> Self {
        Self {
            frame_ms: 10,
            relative_db: -25.,
            quiet_ms: 50,
            tail_event_dbfs: -60.,
            cut_discontinuity_dbfs: -55.,
        }
    }
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Asset {
    path: String,
    #[serde(default)]
    sha256: Option<String>,
    #[serde(default)]
    provenance: Provenance,
    #[serde(default)]
    pair: Option<String>,
    #[serde(default)]
    label: Option<String>,
    #[serde(default)]
    measurement: Option<Measurement>,
    #[serde(default)]
    native_baseline: Option<BoundInput>,
    #[serde(default)]
    linguistic: Linguistic,
    #[serde(default)]
    linguistic_evidence: Option<String>,
    #[serde(default)]
    known_cue: bool,
}
#[derive(Default, Deserialize)]
#[serde(default, deny_unknown_fields)]
struct Provenance {
    source: String,
    source_sha256: String,
    license: String,
    attribution: String,
    language: String,
    contrast: String,
    context: String,
    speaker: String,
    session: String,
    disallowed: bool,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Pair {
    id: String,
    labels: [String; 2],
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Measurement {
    sha256: String,
    method: String,
    active_k_db: f64,
    true_peak_dbtp: f64,
}
#[derive(Clone, Copy, Default, Deserialize, Serialize, PartialEq, Debug)]
#[serde(rename_all = "snake_case")]
enum Linguistic {
    #[default]
    Provisional,
    Reviewed,
    Verified,
}
#[derive(Clone, Copy, Serialize, PartialEq, Eq, Debug)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
enum Status {
    TechnicalPass,
    Review,
    Reject,
}
#[derive(Serialize)]
struct Report {
    path: String,
    sha256: Option<String>,
    expected_sha256: Option<String>,
    source_sha256: Option<String>,
    status: Status,
    linguistic: Linguistic,
    reasons: BTreeSet<&'static str>,
    metrics: Option<Features>,
    imported_measurement: Option<Imported>,
    native_measurement: Option<Metered>,
    axes: Option<serde_json::Value>,
}
#[derive(Serialize)]
struct Imported {
    method: &'static str,
    active_k_db: f64,
    true_peak_dbtp: f64,
}
impl Report {
    fn review(&mut self, code: &'static str) {
        if self.status == Status::TechnicalPass {
            self.status = Status::Review;
        }
        self.reasons.insert(code);
    }
    fn reject(&mut self, code: &'static str) {
        self.status = Status::Reject;
        self.reasons.insert(code);
    }
}

struct Audio {
    spec: hound::WavSpec,
    samples: Vec<f64>,
    pcm16: Option<Vec<i16>>,
    clipped: bool,
}
#[derive(Serialize)]
struct Features {
    sample_rate_hz: u32,
    frames: usize,
    duration_ms: f64,
    peak_dbfs: f64,
    rms_dbfs: f64,
    endpoint_dbfs: [f64; 2],
    last_above_frame_gate_sample: usize,
    last_sustained_gate_sample: usize,
    relative_gate_dbfs: f64,
    tail_max_frame_rms_dbfs: f64,
    tail_max_frame_crest_db: f64,
    tail_max_delta_dbfs: f64,
    separated_tail_event_sample: Option<usize>,
    final_activity_crest_db: f64,
}
fn digest(bytes: &[u8]) -> String {
    format!("{:x}", Sha256::digest(bytes))
}
fn hash_format(s: &str) -> bool {
    s.len() == 64
        && s.bytes()
            .all(|c| c.is_ascii_digit() || (b'a'..=b'f').contains(&c))
}
fn local_path(path: &Path) -> bool {
    let text = path.to_string_lossy();
    if let Some(extended) = text.strip_prefix("\\\\?\\") {
        let bytes = extended.as_bytes();
        return bytes.len() >= 3 && bytes[0].is_ascii_alphabetic() && &bytes[1..3] == b":\\";
    }
    !text.starts_with("//") && !text.starts_with("\\\\") && !text.contains("://")
}
fn bytes(path: &Path, limit: usize) -> Result<Vec<u8>, &'static str> {
    if !local_path(path) {
        return Err("UNSAFE_PATH");
    }
    let f = File::open(path).map_err(|_| "FILE_UNAVAILABLE")?;
    let meta = f.metadata().map_err(|_| "FILE_UNAVAILABLE")?;
    if !meta.is_file() {
        return Err("UNSAFE_PATH");
    }
    if meta.len() > limit as u64 {
        return Err("FILE_TOO_LARGE");
    }
    let mut data = Vec::new();
    f.take((limit + 1) as u64)
        .read_to_end(&mut data)
        .map_err(|_| "FILE_UNAVAILABLE")?;
    if data.len() > limit {
        return Err("FILE_TOO_LARGE");
    }
    Ok(data)
}
fn resolve(root: &Path, path: &str) -> Result<PathBuf, &'static str> {
    if path.len() > 260
        || !path.ends_with(".wav")
        || path.split('/').any(|p| {
            p.is_empty()
                || p == "."
                || p == ".."
                || p.ends_with(['.', ' '])
                || p.contains(['\\', ':'])
                || p.chars().any(char::is_control)
        })
    {
        return Err("UNSAFE_PATH");
    }
    let full = root
        .join(path)
        .canonicalize()
        .map_err(|_| "FILE_UNAVAILABLE")?;
    if full.starts_with(root) && local_path(&full) {
        Ok(full)
    } else {
        Err("UNSAFE_PATH")
    }
}
fn wav(raw: &[u8]) -> Result<Audio, &'static str> {
    let invalid = "INVALID_WAV";
    if raw.len() < 44
        || &raw[..4] != b"RIFF"
        || &raw[8..12] != b"WAVE"
        || u32::from_le_bytes(raw[4..8].try_into().map_err(|_| invalid)?) as usize + 8 != raw.len()
    {
        return Err(invalid);
    }
    let mut read = hound::WavReader::new(Cursor::new(raw)).map_err(|_| invalid)?;
    let spec = read.spec();
    if spec.channels != 1 {
        return Err("CHANNEL_POLICY");
    }
    if !(8000..=192000).contains(&spec.sample_rate) {
        return Err("SAMPLE_RATE_POLICY");
    }
    if read.duration() == 0 || read.duration() > spec.sample_rate * 30 {
        return Err("DURATION_POLICY");
    }
    let expected = read.duration() as usize;
    let mut pcm16 = None;
    let (samples, clipped): (Vec<f64>, bool) = match (spec.sample_format, spec.bits_per_sample) {
        (hound::SampleFormat::Int, 16 | 24 | 32) => {
            let full = 1_i64 << (spec.bits_per_sample - 1);
            let integers = read
                .samples::<i32>()
                .collect::<Result<Vec<_>, _>>()
                .map_err(|_| invalid)?;
            let clips = integers
                .iter()
                .any(|&x| i64::from(x) <= -full || i64::from(x) >= full - 1);
            if spec.bits_per_sample == 16 {
                pcm16 = Some(integers.iter().map(|&x| x as i16).collect());
            }
            (
                integers
                    .into_iter()
                    .map(|x| f64::from(x) / full as f64)
                    .collect(),
                clips,
            )
        }
        (hound::SampleFormat::Float, 32) => {
            let values = read
                .samples::<f32>()
                .map(|x| x.map(f64::from))
                .collect::<Result<Vec<_>, _>>()
                .map_err(|_| invalid)?;
            if values.iter().any(|x| !x.is_finite()) {
                return Err("NONFINITE");
            }
            let clips = values.iter().any(|x| x.abs() >= 1.);
            (values, clips)
        }
        _ => return Err("FORMAT_POLICY"),
    };
    if samples.len() != expected {
        return Err(invalid);
    }
    Ok(Audio {
        spec,
        samples,
        pcm16,
        clipped,
    })
}
fn db(value: f64) -> f64 {
    20. * value.abs().max(1e-8).log10()
}
fn rms(x: &[f64]) -> f64 {
    (x.iter().map(|v| v * v).sum::<f64>() / x.len() as f64).sqrt()
}
fn max_abs(x: &[f64]) -> f64 {
    x.iter().map(|v| v.abs()).fold(0., f64::max)
}
fn features(audio: &Audio, edge: &Edge) -> Features {
    let y = &audio.samples;
    let rate = audio.spec.sample_rate;
    let n = ((rate * edge.frame_ms + 500) / 1000) as usize;
    let windows: Vec<_> = y
        .chunks(n)
        .map(|w| {
            let r = rms(w);
            (r, if r > 0. { db(max_abs(w)) - db(r) } else { 0. })
        })
        .collect();
    let max = windows.iter().map(|w| w.0).fold(0., f64::max);
    let cutoff = max * 10_f64.powf(edge.relative_db / 20.);
    let last = windows.iter().rposition(|w| w.0 >= cutoff).unwrap_or(0);
    // Ignore lone above-gate frames when finding sustained activity, not when reporting the full gate.
    let sustained = windows
        .windows(2)
        .rposition(|w| w[0].0 >= cutoff && w[1].0 >= cutoff)
        .map_or(last, |i| i + 1);
    let end = ((sustained + 1) * n).min(y.len());
    let tail = &windows[sustained + 1..];
    let quiet_needed = edge.quiet_ms.div_ceil(edge.frame_ms) as usize;
    let floor = 10_f64.powf(edge.tail_event_dbfs / 20.);
    let event = tail
        .iter()
        .enumerate()
        .skip(quiet_needed)
        .find(|(i, w)| {
            w.0 >= floor
                && tail[*i - quiet_needed..*i]
                    .iter()
                    .all(|old| old.0 <= w.0 / 2.5)
        })
        .map(|(i, _)| end + i * n);
    Features {
        sample_rate_hz: rate,
        frames: y.len(),
        duration_ms: 1000. * y.len() as f64 / f64::from(rate),
        peak_dbfs: db(max_abs(y)),
        rms_dbfs: db(rms(y)),
        endpoint_dbfs: [db(y[0]), db(y[y.len() - 1])],
        last_above_frame_gate_sample: ((last + 1) * n).min(y.len()),
        last_sustained_gate_sample: end,
        relative_gate_dbfs: db(cutoff),
        tail_max_frame_rms_dbfs: db(tail.iter().map(|w| w.0).fold(0., f64::max)),
        tail_max_frame_crest_db: tail.iter().map(|w| w.1).fold(0., f64::max),
        tail_max_delta_dbfs: db(y[end.saturating_sub(1)..]
            .windows(2)
            .map(|w| (w[1] - w[0]).abs())
            .fold(0., f64::max)),
        separated_tail_event_sample: event,
        final_activity_crest_db: windows[..=last]
            .iter()
            .rev()
            .take(3)
            .map(|w| w.1)
            .fold(0., f64::max),
    }
}

fn allowed_license(license: &str) -> bool {
    matches!(
        license,
        "CC-BY-SA-3.0" | "CC-BY-SA-4.0" | "CC-BY-3.0" | "CC-BY-4.0" | "CC0-1.0"
    )
}
fn inspect(root: &Path, asset: &Asset, edge: &Edge) -> Report {
    let mut row = Report {
        path: asset.path.clone(),
        sha256: None,
        expected_sha256: asset.sha256.clone(),
        source_sha256: hash_format(&asset.provenance.source_sha256)
            .then(|| asset.provenance.source_sha256.clone()),
        status: Status::TechnicalPass,
        linguistic: asset.linguistic,
        reasons: BTreeSet::new(),
        metrics: None,
        imported_measurement: None,
        native_measurement: None,
        axes: None,
    };
    if asset.linguistic != Linguistic::Provisional
        && asset
            .linguistic_evidence
            .as_deref()
            .is_none_or(str::is_empty)
    {
        row.linguistic = Linguistic::Provisional;
        row.review("LINGUISTIC_EVIDENCE_MISSING");
    }
    if asset.provenance.disallowed {
        row.reject("SOURCE_DISALLOWED");
    }
    if row.source_sha256.is_none()
        || !allowed_license(&asset.provenance.license)
        || asset.provenance.source.is_empty()
        || asset.provenance.attribution.is_empty()
    {
        row.review("PROVENANCE_UNCONFIRMED");
    }
    if asset.known_cue {
        row.review("KNOWN_CUE_REPORTED");
    }
    let raw = match resolve(root, &asset.path).and_then(|p| bytes(&p, MAX_BYTES)) {
        Ok(raw) => raw,
        Err(error) => {
            row.reject(error);
            return row;
        }
    };
    let hash = digest(&raw);
    row.sha256 = Some(hash.clone());
    match &asset.sha256 {
        Some(expected) if *expected != hash => row.reject("HASH_MISMATCH"),
        None => row.review("CHECKSUM_MISSING"),
        _ => (),
    }
    let audio = match wav(&raw) {
        Ok(a) => a,
        Err(error) => {
            row.reject(error);
            return row;
        }
    };
    let f = features(&audio, edge);
    if audio.clipped {
        row.reject("FULL_SCALE");
    }
    if !audio.samples.iter().any(|x| *x != 0.) {
        row.reject("SILENT");
    }
    if f.duration_ms < 100. || f.duration_ms > 5000. || f.rms_dbfs < -55. {
        row.review("UNUSUAL_LEVEL_OR_DURATION");
    }
    if f.peak_dbfs > HEADROOM {
        row.review("SAMPLE_HEADROOM");
    }
    if f.endpoint_dbfs
        .iter()
        .any(|&v| v > edge.cut_discontinuity_dbfs)
    {
        row.review("BOUNDARY_DISCONTINUITY");
    }
    if f.separated_tail_event_sample.is_some() {
        row.review("SEPARATED_TAIL_ACTIVITY");
    }
    if f.tail_max_delta_dbfs > -48. || f.final_activity_crest_db > 17. {
        row.review("FINAL_ACTIVITY_UNCERTAIN");
    }
    row.metrics = Some(f);
    if let Some(reference) = &asset.native_baseline {
        let native = reference
            .path
            .to_str()
            .ok_or("UNSAFE_PATH")
            .and_then(|p| resolve(root, p))
            .and_then(|path| {
                bound(&BoundInput {
                    path,
                    sha256: reference.sha256.clone(),
                })
            })
            .and_then(|base| measure(&audio, &base));
        match native {
            Ok(m) if m.active_k_db.is_some() && m.true_peak_dbtp.is_some() => {
                if m.true_peak_dbtp.is_some_and(|x| x > HEADROOM) {
                    row.review("NATIVE_TRUE_PEAK_HEADROOM");
                }
                if m.active_k_db.is_some_and(|x| !(-35. ..=-12.).contains(&x)) {
                    row.review("ACTIVE_K_RANGE");
                }
                row.native_measurement = Some(m);
            }
            _ => row.review("NATIVE_METER_UNAVAILABLE"),
        }
    }
    match &asset.measurement {
        Some(m) if m.method == METER && m.sha256 == hash => {
            row.imported_measurement = Some(Imported {
                method: METER,
                active_k_db: m.active_k_db,
                true_peak_dbtp: m.true_peak_dbtp,
            });
            if m.true_peak_dbtp > HEADROOM {
                row.review("TRUE_PEAK_HEADROOM");
            }
            if row.native_measurement.is_none() && !(-35. ..=-12.).contains(&m.active_k_db) {
                row.review("ACTIVE_K_RANGE");
            }
        }
        Some(_) => row.review("METER_BINDING_INVALID"),
        None => row.review("METER_MISSING"),
    }
    row
}

fn qualify(root: &Path, manifest: &Manifest) -> Result<Vec<Report>, &'static str> {
    let e = &manifest.edge;
    let mut paths = BTreeSet::new();
    let mut pair_ids = BTreeSet::new();
    if ![SCHEMA, SCHEMA_V2].contains(&manifest.schema.as_str())
        || manifest.assets.is_empty()
        || manifest.assets.len() > MAX_CANDIDATES
        || manifest.pairs.len() > MAX_CANDIDATES
        || manifest
            .assets
            .iter()
            .any(|a| !paths.insert(a.path.to_ascii_lowercase()))
        || manifest.pairs.iter().any(|p| {
            p.id.is_empty()
                || p.labels[0].is_empty()
                || p.labels[1].is_empty()
                || p.labels[0] == p.labels[1]
                || !pair_ids.insert(p.id.as_str())
        })
        || !(5..=30).contains(&e.frame_ms)
        || !(20..=200).contains(&e.quiet_ms)
        || !(-40. ..=-10.).contains(&e.relative_db)
        || !(-80. ..=-35.).contains(&e.cut_discontinuity_dbfs)
        || !(-85. ..=-35.).contains(&e.tail_event_dbfs)
    {
        return Err("INVALID_MANIFEST_POLICY");
    }
    let mut rows: Vec<_> = manifest
        .assets
        .iter()
        .map(|a| inspect(root, a, e))
        .collect();
    for (a, r) in manifest.assets.iter().zip(&mut rows) {
        if a.pair.as_deref().is_none_or(|p| !pair_ids.contains(p)) {
            r.review("PAIR_REFERENCE_MISSING");
        }
    }
    for pair in &manifest.pairs {
        let indices: Vec<_> = manifest
            .assets
            .iter()
            .enumerate()
            .filter(|(_, a)| a.pair.as_ref() == Some(&pair.id))
            .map(|(i, _)| i)
            .collect();
        let labels: BTreeSet<_> = indices
            .iter()
            .filter_map(|&i| manifest.assets[i].label.as_ref())
            .collect();
        let matched_labels = labels == pair.labels.iter().collect() && indices.len() == 2;
        let comparable = indices.first().is_some_and(|&first| {
            let p = &manifest.assets[first].provenance;
            indices.iter().all(|&i| {
                let q = &manifest.assets[i].provenance;
                [
                    (&p.language, &q.language),
                    (&p.contrast, &q.contrast),
                    (&p.context, &q.context),
                    (&p.speaker, &q.speaker),
                    (&p.session, &q.session),
                ]
                .into_iter()
                .all(|(x, y)| !x.is_empty() && x == y)
            })
        });
        let k: Vec<_> = indices
            .iter()
            .filter_map(|&i| {
                rows[i]
                    .native_measurement
                    .as_ref()
                    .and_then(|m| m.active_k_db)
                    .or_else(|| rows[i].imported_measurement.as_ref().map(|m| m.active_k_db))
            })
            .collect();
        let faulty = indices.iter().any(|&i| rows[i].status == Status::Reject);
        let edge_flags: BTreeSet<_> = indices
            .iter()
            .filter_map(|&i| {
                rows[i]
                    .metrics
                    .as_ref()
                    .map(|m| m.separated_tail_event_sample.is_some())
            })
            .collect();
        for i in indices {
            if !matched_labels {
                rows[i].review("PAIR_LABEL_COVERAGE");
            }
            if !comparable {
                rows[i].review("PAIR_COMPARABILITY_UNCONFIRMED");
            }
            if faulty {
                rows[i].review("PAIR_INTEGRITY");
            }
            if edge_flags.len() > 1 {
                rows[i].review("PAIR_EDGE_ASYMMETRY");
            }
            if k.len() != 2 {
                rows[i].review("PAIR_LEVEL_UNVERIFIED");
            } else if (k[0] - k[1]).abs() > PAIR_GAP {
                rows[i].review("PAIR_K_GAP");
            }
        }
    }
    if manifest.schema == SCHEMA_V2 {
        for row in &mut rows {
            if row.native_measurement.is_none() {
                row.review("NATIVE_METER_UNAVAILABLE");
            }
            let rights = if row.reasons.contains("SOURCE_DISALLOWED") {
                "REJECT"
            } else if row.reasons.contains("PROVENANCE_UNCONFIRMED") {
                "REVIEW"
            } else {
                "DOCUMENTED"
            };
            let pair = if row.reasons.iter().any(|r| r.starts_with("PAIR_")) {
                "REVIEW"
            } else {
                "TECHNICAL_PASS"
            };
            let invalid = row.reasons.iter().any(|r| {
                matches!(
                    *r,
                    "UNSAFE_PATH"
                        | "HASH_MISMATCH"
                        | "INVALID_WAV"
                        | "CHANNEL_POLICY"
                        | "SILENT"
                        | "FULL_SCALE"
                        | "NONFINITE"
                        | "FILE_UNAVAILABLE"
                        | "FILE_TOO_LARGE"
                        | "FORMAT_POLICY"
                        | "DURATION_POLICY"
                        | "SAMPLE_RATE_POLICY"
                )
            });
            let other = row.reasons.iter().any(|r| {
                !r.starts_with("PAIR_")
                    && !r.starts_with("SOURCE_")
                    && !r.starts_with("LINGUISTIC_")
                    && !r.starts_with("PROVENANCE_")
            });
            row.axes = Some(
                json!({"digital":if invalid {"REJECT"} else if other {"REVIEW"} else {"TECHNICAL_PASS"},
                "rights":rights,"pair":pair,"linguistic":row.linguistic,"scored_eligible":false}),
            );
        }
    }
    Ok(rows)
}

fn tail(samples: &[i16], rate: u32, start: usize, end: usize) -> Result<Vec<i16>, &'static str> {
    // Explicit caller-approved interval; no metric alone authorizes editing.
    if start < rate as usize / 10
        || start >= end
        || end >= samples.len()
        || !(rate as usize / 200..=rate as usize / 33).contains(&(end - start))
        || samples.len() - start > rate as usize / 2
    {
        return Err("INVALID_EXPLICIT_TAIL_INTERVAL");
    }
    let mut output = samples.to_vec();
    for (i, sample) in output.iter_mut().enumerate().skip(start) {
        let gain = if i >= end {
            0.
        } else {
            0.5 + 0.5 * (std::f64::consts::PI * (i - start) as f64 / (end - start) as f64).cos()
        };
        *sample = (f64::from(*sample) * gain).round() as i16;
    }
    Ok(output)
}
fn write_new<S: hound::Sample>(
    path: &Path,
    spec: hound::WavSpec,
    samples: impl Iterator<Item = S>,
) -> Result<(), Box<dyn std::error::Error>> {
    if !local_path(path) {
        return Err("UNSAFE_PATH".into());
    }
    let parent = path
        .parent()
        .filter(|p| !p.as_os_str().is_empty())
        .unwrap_or(Path::new("."))
        .canonicalize()?;
    if !local_path(&parent) {
        return Err("UNSAFE_PATH".into());
    }
    let mut writer = hound::WavWriter::new(
        File::options().write(true).create_new(true).open(path)?,
        spec,
    )?;
    for sample in samples {
        writer.write_sample(sample)?;
    }
    writer.finalize()?;
    Ok(())
}
fn read_json<T: DeserializeOwned>(path: &Path) -> Result<T, Box<dyn std::error::Error>> {
    let path = path.canonicalize()?;
    Ok(serde_json::from_slice(&bytes(&path, MAX_MANIFEST)?)?)
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct BoundInput {
    path: PathBuf,
    sha256: String,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct NormInput {
    input: BoundInput,
    baseline: BoundInput,
    output: PathBuf,
}
#[derive(Serialize)]
struct Metered {
    sample_rate_hz: u32,
    samples: usize,
    active_samples: usize,
    mask_ranges: Vec<(usize, usize)>,
    active_k_db: Option<f64>,
    sample_peak_dbfs: f64,
    true_peak_dbtp: Option<f64>,
}
fn bound(input: &BoundInput) -> Result<Audio, &'static str> {
    if !local_path(&input.path) {
        return Err("UNSAFE_PATH");
    }
    let p = input.path.canonicalize().map_err(|_| "FILE_UNAVAILABLE")?;
    let raw = bytes(&p, MAX_BYTES)?;
    if digest(&raw) != input.sha256 {
        return Err("HASH_MISMATCH");
    }
    let audio = wav(&raw)?;
    if audio.clipped {
        return Err("FULL_SCALE");
    }
    Ok(audio)
}
fn measure(audio: &Audio, baseline: &Audio) -> Result<Metered, &'static str> {
    let rate = audio.spec.sample_rate;
    if rate != baseline.spec.sample_rate || audio.samples.len() != baseline.samples.len() {
        return Err("BASELINE_ALIGNMENT");
    }
    let mask = meter::activity_mask(&baseline.samples, rate)?;
    Ok(Metered {
        sample_rate_hz: rate,
        samples: audio.samples.len(),
        active_samples: mask.active_samples,
        active_k_db: meter::fixed_mask_k_db(&audio.samples, &mask)?,
        sample_peak_dbfs: db(max_abs(&audio.samples)),
        true_peak_dbtp: meter::true_peak_db(&audio.samples, rate)?,
        mask_ranges: mask.active_ranges,
    })
}
fn normalize_pair(plan: &[NormInput; 2]) -> Result<serde_json::Value, Box<dyn std::error::Error>> {
    if plan[0].output == plan[1].output || plan.iter().any(|p| p.output.exists()) {
        return Err("OUTPUT_ALREADY_EXISTS".into());
    }
    let mut loaded = Vec::new();
    let mut target = -22.0_f64;
    for p in plan {
        let a = bound(&p.input)?;
        let b = bound(&p.baseline)?;
        let m = measure(&a, &b)?;
        let k = m.active_k_db.ok_or("INSUFFICIENT_ACTIVITY")?;
        let tp = m.true_peak_dbtp.ok_or("NO_TRUE_PEAK")?;
        target = target.min(k).min(k + (-1.8 - tp));
        loaded.push((a, b, m, k));
    }
    let mut rows = Vec::new();
    let mut staged = Vec::new();
    for (p, (a, b, before, k)) in plan.iter().zip(loaded) {
        let gain_db = target - k;
        let gain = 10_f64.powf(gain_db / 20.);
        let pcm: Vec<i16> = a
            .samples
            .iter()
            .map(|x| (x * gain * 32768.).round_ties_even() as i16)
            .collect();
        let spec = hound::WavSpec {
            sample_format: hound::SampleFormat::Int,
            bits_per_sample: 16,
            ..a.spec
        };
        let quantized = Audio {
            spec,
            samples: pcm.iter().map(|&s| f64::from(s) / 32768.).collect(),
            pcm16: None,
            clipped: false,
        };
        let after = measure(&quantized, &b)?;
        if pcm.iter().any(|&s| s == i16::MAX || s == i16::MIN)
            || after.true_peak_dbtp.ok_or("EMPTY_OUTPUT")? > HEADROOM
            || (after.active_k_db.ok_or("EMPTY_OUTPUT")? - target).abs() > 0.1
        {
            return Err("OUTPUT_METERING_FAILED".into());
        }
        staged.push((&p.output, spec, pcm));
        rows.push(json!({"input_sha256":p.input.sha256,"baseline_sha256":p.baseline.sha256,"gain_db":gain_db,"before":before,"after":after}));
    }
    for ((path, spec, pcm), row) in staged.into_iter().zip(&mut rows) {
        write_new(path, spec, pcm.into_iter())?;
        row["output_sha256"] = json!(digest(&bytes(path, MAX_BYTES)?));
    }
    Ok(
        json!({"schema":"svarachanam.audio-meter/v2","method":NATIVE_METHOD,"target_active_k_db":target,"assets":rows}),
    )
}
fn run(args: &[String]) -> Result<(serde_json::Value, u8), Box<dyn std::error::Error>> {
    match args {
        [cmd, file] if cmd == "admit-words" && local_path(Path::new(file)) => {
            let plan:lexical::Plan=read_json(Path::new(file))?;
            let rows:Vec<_>=lexical::evaluate(&plan)?.into_iter().map(|(p,r)|json!({"id":p.id,"admitted":r.is_ok(),"reason":r.err(),"source_ids":p.tokens.iter().map(|t|t.source_id).collect::<Vec<_>>(),"language":p.language,"tokens":if r.is_ok(){Some(&p.tokens)}else{None} })).collect();
            Ok((json!({"pairs":rows,"phonetics_verified":false,"scored_eligible":false}),0))
        }
        [cmd, file, output] if cmd == "restore-words" && local_path(Path::new(file)) => {
            Ok((restore::run(&read_json(Path::new(file))?,Path::new(output))?,0))
        }
        [cmd, registry] if cmd=="verify-notation" && local_path(Path::new(registry)) => Ok((review::notation(&read_json(Path::new(registry))?)?,0)),
        [cmd, export, batch] if cmd=="review-summary" && local_path(Path::new(export)) && local_path(Path::new(batch)) =>
            Ok((review::feedback(&read_json(Path::new(export))?,&read_json(Path::new(batch))?)?,0)),
        [cmd, export, batch, retained, registry] if cmd=="review-summary" && [export,batch,retained,registry].iter().all(|p| local_path(Path::new(p))) => {
            let joined=review::joined_batch(read_json(Path::new(batch))?,&read_json(Path::new(retained))?,&read_json(Path::new(registry))?)?;
            Ok((review::feedback(&read_json(Path::new(export))?,&joined)?,0))
        },
        [cmd, source, trial, sha, trial_sha] if cmd == "impulse-report" => {
            let a = bound(&BoundInput {path:source.into(),sha256:sha.clone()})?;
            let b = bound(&BoundInput {path:trial.into(),sha256:trial_sha.clone()})?;
            let baseline = measure(&a,&a)?;
            let candidate = measure(&b,&a)?;
            Ok((json!({"source_sha256":sha,"trial_sha256":trial_sha,"baseline":baseline,"trial":candidate,
                "evidence":impulse::compare(&a.samples,&b.samples,a.spec.sample_rate)}),0))
        }
        [cmd, input, baseline, sha, base_sha] if cmd == "meter" => {
            let a = bound(&BoundInput {path:input.into(),sha256:sha.clone()})?;
            let b = bound(&BoundInput {path:baseline.into(),sha256:base_sha.clone()})?;
            Ok((json!({"schema":"svarachanam.audio-meter/v2","method":NATIVE_METHOD,"input_sha256":sha,
                "baseline_sha256":base_sha,"metrics":measure(&a,&b)?}),0))
        }
        [cmd, plan] if cmd == "normalize-pair" && local_path(Path::new(plan)) => {
            Ok((normalize_pair(&read_json(Path::new(plan))?)?,0))
        }
        [cmd, manifest, root] if cmd == "qualify" && local_path(Path::new(root)) && local_path(Path::new(manifest)) => {
            let root = Path::new(root).canonicalize()?;
            if !root.is_dir() || !local_path(&root) { return Err("UNSAFE_ROOT".into()); }
            let manifest: Manifest = read_json(Path::new(manifest))?;
            let rows = qualify(&root, &manifest)?;
            let counts: Vec<_> = [Status::TechnicalPass, Status::Review, Status::Reject].iter()
                .map(|&s| rows.iter().filter(|r| r.status == s).count()).collect();
            let exit = if counts[1] + counts[2] == 0 { 0 } else { 2 };
            Ok((json!({"schema": manifest.schema, "policy": if manifest.schema==SCHEMA_V2 {"pilot-2"} else {POLICY}, "edge": manifest.edge,
                "report_only": true, "counts": {"TECHNICAL_PASS":counts[0], "REVIEW":counts[1], "REJECT":counts[2]}, "assets":rows}), exit))
        }
        [cmd, src, expected, start, end, out, residue] if cmd == "tail" && local_path(Path::new(src)) => {
            let src = Path::new(src).canonicalize()?;
            let raw = bytes(&src, MAX_BYTES)?;
            if digest(&raw) != *expected { return Err("HASH_MISMATCH".into()); }
            let audio = wav(&raw)?;
            if audio.clipped || max_abs(&audio.samples) == 0. { return Err("INVALID_REPAIR_INPUT".into()); }
            let original = audio.pcm16.ok_or("TAIL_REQUIRES_PCM16")?;
            let (start,end) = (start.parse()?,end.parse()?);
            let candidate = tail(&original, audio.spec.sample_rate, start, end)?;
            let (out,residue) = (Path::new(out),Path::new(residue));
            if out == residue || out.exists() || residue.exists() { return Err("OUTPUT_ALREADY_EXISTS".into()); }
            write_new(out, audio.spec, candidate.iter().copied())?;
            let spec = hound::WavSpec { sample_format:hound::SampleFormat::Float, bits_per_sample:32, ..audio.spec };
            write_new(residue, spec, original.iter().zip(&candidate).map(|(&x,&y)| (f32::from(x)-f32::from(y))/32768.))?;
            Ok((json!({"schema": SCHEMA,"policy": POLICY,"source_sha256": expected,
                "candidate_sha256": digest(&bytes(out,MAX_BYTES)?),"residue_sha256":digest(&bytes(residue,MAX_BYTES)?),
                "fade_start_sample":start,"mute_from_sample":end,"unchanged_through_sample_exclusive":start,
                "frames":candidate.len(),"gain_curve":"half-cosine then zero"}),0))
        }
        _ => Err("usage: svarachanam-audio-qa qualify MANIFEST ROOT | meter INPUT BASELINE SHA256 BASE_SHA256 | normalize-pair PLAN | admit-words PLAN | restore-words PLAN OUTPUT_ROOT | impulse-report SOURCE TRIAL SHA TRIAL_SHA | verify-notation REGISTRY | review-summary EXPORT BATCH [RETAINED REGISTRY] | tail SOURCE SHA256 START END OUT RESIDUE".into()),
    }
}
fn main() -> ExitCode {
    let args: Vec<_> = env::args().skip(1).collect();
    match run(&args) {
        Ok((payload, status)) => {
            if writeln!(io::stdout().lock(), "{payload}").is_err() {
                return ExitCode::from(1);
            }
            ExitCode::from(status)
        }
        Err(error) => {
            eprintln!("audio-qa: {error}");
            ExitCode::from(1)
        }
    }
}
