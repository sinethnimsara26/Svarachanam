use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    fs,
    path::{Path, PathBuf},
    process::{Command, Output},
    sync::atomic::{AtomicUsize, Ordering},
};

const EXE: &str = env!("CARGO_BIN_EXE_svarachanam-audio-qa");
const VERSION: &str = "svarachanam.audio-qa/v1";
static NEXT: AtomicUsize = AtomicUsize::new(0);
struct Fixture(PathBuf);
impl Fixture {
    fn new() -> Self {
        let i = NEXT.fetch_add(1, Ordering::Relaxed);
        let d = std::env::temp_dir().join(format!("svaraqa-{}-{i}", std::process::id()));
        fs::create_dir(&d).unwrap();
        Self(d)
    }
    fn path(&self, file: &str) -> PathBuf {
        self.0.join(file)
    }
    fn write(&self, file: &str, data: &[i16], channels: u16) {
        let mut w = hound::WavWriter::create(
            self.path(file),
            hound::WavSpec {
                channels,
                sample_rate: 16000,
                bits_per_sample: 16,
                sample_format: hound::SampleFormat::Int,
            },
        )
        .unwrap();
        for &s in data {
            w.write_sample(s).unwrap();
        }
        w.finalize().unwrap();
    }
    fn manifest(&self, assets: &[Value], pairs: &[Value]) -> PathBuf {
        let p = self.path("manifest.json");
        fs::write(
            &p,
            json!({"schema":VERSION,"assets":assets,"pairs":pairs}).to_string(),
        )
        .unwrap();
        p
    }
    fn scan(&self, path: &Path) -> Output {
        Command::new(EXE)
            .arg("qualify")
            .arg(path)
            .arg(&self.0)
            .output()
            .unwrap()
    }
}
impl Drop for Fixture {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}
fn hash(path: &Path) -> String {
    format!("{:x}", Sha256::digest(fs::read(path).unwrap()))
}
fn tone() -> Vec<i16> {
    (0..6400)
        .map(|i| {
            if (800..3200).contains(&i) {
                let gain = ((i - 800).min(3200 - i).min(160)) as f64 / 160.;
                (5200. * gain * (i as f64 * 0.14).sin()).round() as i16
            } else {
                0
            }
        })
        .collect()
}
fn asset(f: &Fixture, path: &str, label: &str) -> Value {
    let hash = hash(&f.path(path));
    json!({"path":path,"sha256":hash,"pair":"p","label":label,
           "provenance":{"source":"synthetic test fixture", "source_sha256":hash,"license":"CC0-1.0",
           "attribution":"fixture","language":"ta","contrast":"test","context":"same","speaker":"test","session":"test"},
           "measurement":{"sha256":hash,"method":"svarachanam.fixed-mask-k+ffmpeg-true-peak/v1","active_k_db":-23.,"true_peak_dbtp":-15.}})
}
fn pair() -> Value {
    json!({"id":"p","labels":["n","r"]})
}
fn read(out: &Output) -> Value {
    serde_json::from_slice(&out.stdout).unwrap()
}
fn has(row: &Value, reason: &str) -> bool {
    row["reasons"].as_array().unwrap().contains(&json!(reason))
}

#[test]
fn report_only_deterministic_pass_does_not_verify_phonetics() {
    let f = Fixture::new();
    f.write("one.wav", &tone(), 1);
    f.write("two.wav", &tone(), 1);
    let assets = [asset(&f, "one.wav", "n"), asset(&f, "two.wav", "r")];
    let path = f.manifest(&assets, &[pair()]);
    let a = f.scan(&path);
    let b = f.scan(&path);
    assert_eq!(a.status.code(), Some(0));
    assert_eq!(a.stdout, b.stdout);
    let j = read(&a);
    assert_eq!(j["report_only"], true);
    assert_eq!(j["counts"]["TECHNICAL_PASS"], 2);
    assert_eq!(j["assets"][0]["linguistic"], "provisional");
    assert_eq!(hash(&f.path("one.wav")), assets[0]["sha256"]);
}

#[test]
fn rejects_corruption_silence_clipping_traversal_mismatch_stereo_and_disallowed() {
    let f = Fixture::new();
    f.write("silence.wav", &vec![0; 6400], 1);
    f.write("clip.wav", &vec![32767; 6400], 1);
    f.write("bad.wav", &tone(), 1);
    let mut short = fs::read(f.path("bad.wav")).unwrap();
    short.pop();
    fs::write(f.path("bad.wav"), short).unwrap();
    f.write("mismatch.wav", &tone(), 1);
    f.write("stereo.wav", &tone(), 2);
    f.write("blocked.wav", &tone(), 1);
    let mut mismatch = asset(&f, "mismatch.wav", "n");
    mismatch["sha256"] = json!("0".repeat(64));
    let mut blocked = asset(&f, "blocked.wav", "r");
    blocked["provenance"]["disallowed"] = json!(true);
    let path = f.manifest(
        &[
            asset(&f, "silence.wav", "n"),
            asset(&f, "clip.wav", "r"),
            asset(&f, "bad.wav", "r"),
            mismatch,
            json!({"path":"../one.wav"}),
            asset(&f, "stereo.wav", "r"),
            blocked,
        ],
        &[pair()],
    );
    let o = f.scan(&path);
    assert_eq!(o.status.code(), Some(2));
    let j = read(&o);
    assert_eq!(j["counts"]["REJECT"], 7);
    for (row, reason) in j["assets"].as_array().unwrap().iter().zip([
        "SILENT",
        "FULL_SCALE",
        "INVALID_WAV",
        "HASH_MISMATCH",
        "UNSAFE_PATH",
        "CHANNEL_POLICY",
        "SOURCE_DISALLOWED",
    ]) {
        assert!(has(row, reason));
    }
}

#[test]
fn flags_separated_impulse_and_preserves_near_speech_plosive_and_quiet_tail() {
    let f = Fixture::new();
    let mut isolated = tone();
    isolated[5000] = 3300;
    let mut plosive = tone();
    plosive[3199] = 9500;
    let mut quiet = tone();
    for (i, s) in quiet.iter_mut().enumerate().take(3700).skip(3200) {
        *s = (200. * (i as f64 * 0.3).sin()) as i16;
    }
    for (file, data) in [
        ("isolated.wav", &isolated),
        ("plosive.wav", &plosive),
        ("quiet.wav", &quiet),
    ] {
        f.write(file, data, 1);
    }
    let mut a = [
        asset(&f, "isolated.wav", "n"),
        asset(&f, "plosive.wav", "r"),
        asset(&f, "quiet.wav", "n"),
    ];
    a[2]["pair"] = Value::Null;
    let manifest = f.manifest(&a, &[pair()]);
    let out = f.scan(&manifest);
    assert_eq!(out.status.code(), Some(2));
    let j = read(&out);
    assert!(has(&j["assets"][0], "SEPARATED_TAIL_ACTIVITY"));
    assert!(has(&j["assets"][1], "PAIR_EDGE_ASYMMETRY"));
    assert!(j["assets"][1]["metrics"]["separated_tail_event_sample"].is_null());
    assert!(j["assets"][2]["metrics"]["separated_tail_event_sample"].is_null());
    for x in a {
        assert_eq!(hash(&f.path(x["path"].as_str().unwrap())), x["sha256"]);
    }
}

#[test]
fn marks_continuous_endpoint_near_ceiling_unbound_level_and_pair_gap() {
    let f = Fixture::new();
    f.write("edge.wav", &vec![30000; 6400], 1);
    f.write("other.wav", &tone(), 1);
    let (mut a, mut b) = (asset(&f, "edge.wav", "n"), asset(&f, "other.wav", "r"));
    a["measurement"]["true_peak_dbtp"] = json!(-0.5);
    a["measurement"]["active_k_db"] = json!(-21.);
    let j = read(&f.scan(&f.manifest(&[a.clone(), b.clone()], &[pair()])));
    for reason in [
        "BOUNDARY_DISCONTINUITY",
        "SAMPLE_HEADROOM",
        "TRUE_PEAK_HEADROOM",
        "PAIR_K_GAP",
    ] {
        assert!(has(&j["assets"][0], reason));
    }
    b["measurement"]["sha256"] = json!("wrong");
    b["provenance"]["session"] = json!("");
    let j = read(&f.scan(&f.manifest(&[a, b], &[pair()])));
    for reason in [
        "METER_BINDING_INVALID",
        "PAIR_LEVEL_UNVERIFIED",
        "PAIR_COMPARABILITY_UNCONFIRMED",
    ] {
        assert!(has(&j["assets"][1], reason));
    }
}

#[test]
fn malformed_manifest_is_execution_error() {
    let f = Fixture::new();
    let bad = f.path("bad.json");
    fs::write(&bad, b"{").unwrap();
    assert_eq!(f.scan(&bad).status.code(), Some(1));
    let invalid = f.manifest(&[], &[]);
    assert_eq!(f.scan(&invalid).status.code(), Some(1));
}

#[test]
fn explicit_tail_preserves_prefix_and_timing_and_never_overwrites() {
    let f = Fixture::new();
    let mut input = tone();
    input[5000] = -2300;
    f.write("in.wav", &input, 1);
    let src = f.path("in.wav");
    let dst = f.path("out.wav");
    let residue = f.path("res.wav");
    let digest = hash(&src);
    let run = |from: &str, to: &str| {
        Command::new(EXE)
            .arg("tail")
            .arg(&src)
            .arg(&digest)
            .args([from, to])
            .arg(&dst)
            .arg(&residue)
            .output()
            .unwrap()
    };
    assert_eq!(run("99", "300").status.code(), Some(1));
    let result = run("4700", "4900");
    assert_eq!(result.status.code(), Some(0));
    let output: Vec<i16> = hound::WavReader::open(&dst)
        .unwrap()
        .samples::<i16>()
        .map(Result::unwrap)
        .collect();
    let diff: Vec<f32> = hound::WavReader::open(&residue)
        .unwrap()
        .samples::<f32>()
        .map(Result::unwrap)
        .collect();
    assert_eq!(&output[..4700], &input[..4700]);
    assert_eq!(output.len(), input.len());
    assert_eq!(output[5000], 0);
    assert!(
        input
            .iter()
            .zip(output)
            .zip(diff)
            .all(|((&x, y), d)| ((f32::from(x) - f32::from(y)) / 32768.).to_bits() == d.to_bits())
    );
    assert_eq!(hash(&src), digest);
    assert_eq!(hash(&dst), read(&result)["candidate_sha256"]);
    assert_eq!(run("4700", "4900").status.code(), Some(1));
}
