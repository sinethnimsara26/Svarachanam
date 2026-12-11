//! Bounded native orchestration. Trials are not evidence that an outlier is a nuisance.
use super::*;
use std::{
    fs,
    process::{Command, Output, Stdio},
    thread,
    time::{Duration, Instant},
};

const REV: &str = "word-restoration-1";
const DFN: &str = "75e11fa16445f560cb6b021521ddb89e89270d13b83089705d98776f58fd7915";
const DECLICK: &str = "adeclick=w=25:o=75:a=2:t=8:b=0:m=save";
type Any = Box<dyn std::error::Error>;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Plan {
    admission: lexical::Plan,
    inputs: std::collections::BTreeMap<String, [Input; 2]>,
    #[serde(default)]
    protected_voicing: std::collections::BTreeMap<String, Vec<Protection>>,
    deepfilter: PathBuf,
    ffmpeg: BoundInput,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Input {
    raw: BoundInput,
    canonical: BoundInput,
}
#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Protection {
    role: String,
    source_sha256: String,
    start: usize,
    end: usize,
    evidence: String,
}
fn voiced_loss(x: &[f64], y: &[f64], rate: u32, p: &Protection, hash: &str) -> Result<f64, Any> {
    if p.source_sha256 != hash
        || p.evidence.trim().is_empty()
        || p.start >= p.end
        || p.end > x.len()
        || p.end > y.len()
        || p.end - p.start > rate as usize / 10
        || p.end - p.start < rate as usize / 100
    {
        return Err("PROTECTED_SPAN_IDENTITY_OR_BOUNDS".into());
    }
    let rms_before = rms(&x[p.start..p.end]);
    if db(rms_before) < -50. {
        return Err("PROTECTED_SPAN_BELOW_SIGNAL_FLOOR".into());
    }
    Ok(db(rms(&y[p.start..p.end])) - db(rms_before))
}

fn tool(cmd: &mut Command, dir: &Path, name: &str) -> Result<Output, Any> {
    let report = dir.join(name);
    let mut child = cmd
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(File::create(&report)?)
        .spawn()?;
    let started = Instant::now();
    let status = loop {
        if let Some(s) = child.try_wait()? {
            break s;
        }
        if started.elapsed() > Duration::from_secs(45) {
            let _ = child.kill();
            let _ = child.wait();
            return Err("EXTERNAL_TOOL_TIMEOUT".into());
        }
        thread::sleep(Duration::from_millis(30));
    };
    if !status.success() {
        return Err(format!("EXTERNAL_TOOL_FAILED: {name}").into());
    }
    Ok(Output {
        status,
        stdout: Vec::new(),
        stderr: bytes(&report, 1024 * 1024)?,
    })
}
fn pcm_write(path: &Path, rate: u32, x: &[f64]) -> Result<(), Any> {
    if x.is_empty()
        || x.iter()
            .any(|v| !v.is_finite() || v.abs() >= 32767. / 32768.)
    {
        return Err("PCM_HEADROOM".into());
    }
    write_new(
        path,
        hound::WavSpec {
            channels: 1,
            sample_rate: rate,
            bits_per_sample: 16,
            sample_format: hound::SampleFormat::Int,
        },
        x.iter().map(|v| (v * 32768.).round_ties_even() as i16),
    )?;
    Ok(())
}
fn align(x: &[f64], y: &[f64], pad: usize, rate: u32) -> Result<(usize, f64), Any> {
    let lo = pad.saturating_sub(rate as usize / 10);
    let hi =
        (pad + rate as usize / 10).min(y.len().checked_sub(x.len()).ok_or("ALIGNMENT_LENGTH")?);
    let score = |s: usize, stride: usize| {
        let (mut xy, mut xx, mut yy) = (0., 0., 0.);
        for (&a, &b) in x.iter().zip(&y[s..s + x.len()]).step_by(stride) {
            xy += a * b;
            xx += a * a;
            yy += b * b;
        }
        xy / (xx * yy).sqrt().max(1e-20)
    };
    let coarse = (lo..=hi)
        .step_by(4)
        .map(|s| (s, score(s, 16)))
        .max_by(|a, b| a.1.total_cmp(&b.1))
        .ok_or("ALIGNMENT_LENGTH")?
        .0;
    let best = (lo.max(coarse.saturating_sub(4))..=hi.min(coarse + 4))
        .map(|s| (s, score(s, 1)))
        .max_by(|a, b| a.1.total_cmp(&b.1))
        .ok_or("ALIGNMENT_LENGTH")?;
    if best.1 < 0.8 {
        return Err("DFN_ALIGNMENT_OR_SPEECH_PRESERVATION".into());
    }
    Ok(best)
}
fn db_delta(raw: &Audio, processed: &Audio) -> Result<(f64, f64), Any> {
    let baseline = measure(raw, raw)?;
    let later = measure(processed, raw)?;
    let k = later.active_k_db.ok_or("DFN_INSUFFICIENT_ACTIVITY")?
        - baseline.active_k_db.ok_or("RAW_INSUFFICIENT_ACTIVITY")?;
    let smallest = baseline
        .mask_ranges
        .iter()
        .map(|&(a, b)| db(rms(&processed.samples[a..b])) - db(rms(&raw.samples[a..b])))
        .min_by(f64::total_cmp)
        .ok_or("RAW_INSUFFICIENT_ACTIVITY")?;
    Ok((k, smallest))
}
fn reference_peak(ff: &Path, dir: &Path, path: &Path) -> Result<f64, Any> {
    let o = tool(
        Command::new(ff)
            .args(["-hide_banner", "-nostdin", "-xerror", "-i"])
            .arg(path)
            .args([
                "-map",
                "0:a:0",
                "-af",
                "ebur128=peak=true",
                "-f",
                "null",
                "-",
            ]),
        dir,
        "peak.log",
    )?;
    let text = String::from_utf8_lossy(&o.stderr);
    let (_, section) = text
        .rsplit_once("Summary:")
        .ok_or("FFMPEG_SUMMARY_MISSING")?;
    let (_, peak) = section
        .split_once("True peak:")
        .and_then(|(_, s)| s.split_once("Peak:"))
        .ok_or("FFMPEG_PEAK_MISSING")?;
    let got = peak
        .split_whitespace()
        .next()
        .ok_or("FFMPEG_PEAK_MISSING")?
        .parse::<f64>()?;
    if !got.is_finite() || got > HEADROOM {
        return Err("FFMPEG_HEADROOM_HOLD".into());
    }
    Ok(got)
}
fn input_hash(p: &BoundInput, limit: usize) -> Result<String, Any> {
    if !local_path(&p.path) {
        return Err("UNSAFE_PATH".into());
    }
    let mut file = File::open(&p.path)?.take(limit as u64 + 1);
    let mut hash = Sha256::new();
    let mut buffer = [0u8; 65536];
    let mut total = 0;
    loop {
        let n = file.read(&mut buffer)?;
        if n == 0 {
            break;
        }
        total += n;
        if total > limit {
            return Err("FILE_TOO_LARGE".into());
        }
        hash.update(&buffer[..n]);
    }
    let actual = format!("{:x}", hash.finalize());
    if actual != p.sha256 {
        return Err("HASH_MISMATCH".into());
    }
    Ok(actual)
}
fn block(path: &Path) -> Result<BoundInput, Any> {
    Ok(BoundInput {
        path: path.into(),
        sha256: digest(&bytes(path, MAX_BYTES)?),
    })
}

fn run_pair(
    pair: &lexical::WordPair,
    input: &[Input; 2],
    dfn: &Path,
    ff: &BoundInput,
    guards: &[Protection],
    root: &Path,
) -> Result<serde_json::Value, Any> {
    let edge = Edge::default();
    let mut evidence = Vec::new();
    let mut normal = Vec::new();
    let mut assets = Vec::new();
    let mut preserve = false;
    let mut energy_guard = false;
    if guards.len() > 12
        || guards
            .iter()
            .any(|p| !matches!(p.role.as_str(), "dental" | "retroflex"))
    {
        return Err("PROTECTION_PLAN_BOUNDS".into());
    }
    for (i, (source, word)) in input.iter().zip(&pair.tokens).enumerate() {
        let role = &word.place;
        let hash = input_hash(&source.raw, MAX_BYTES)?;
        if word.source_sha256.as_deref() != Some(&hash) {
            return Err("SOURCE_IDENTITY_MISMATCH".into());
        }
        let raw = bound(&source.canonical)?;
        let rate = raw.spec.sample_rate;
        if raw.samples.len() > rate as usize * 5 {
            return Err("WORD_DURATION_BOUND".into());
        }
        // Lingua Libre PCM can under-declare RIFF by four bytes while its data chunk
        // declares every sample. Only repair that exact header in memory, never trim data.
        let mut payload = bytes(&source.raw.path, MAX_BYTES)?;
        if payload.len() >= 44
            && &payload[..4] == b"RIFF"
            && &payload[8..20] == b"WAVEfmt \x10\0\0\0"
            && &payload[36..40] == b"data"
            && u32::from_le_bytes(payload[40..44].try_into()?) as usize + 44 == payload.len()
            && u32::from_le_bytes(payload[4..8].try_into()?) as usize + 12 == payload.len()
        {
            let size = (payload.len() - 8) as u32;
            payload[4..8].copy_from_slice(&size.to_le_bytes());
        }
        let decoded = wav(&payload).map_err(|e| format!("ORIGINAL_DECODING: {e}"))?;
        if decoded.spec.sample_rate != rate || decoded.samples != raw.samples {
            return Err("CANONICAL_ALIGNMENT_OR_SAMPLE_MISMATCH".into());
        }
        let raw_file = root.join(format!("{role}-source.wav"));
        fs::copy(&source.canonical.path, &raw_file)?;
        input_hash(
            &BoundInput {
                path: raw_file.clone(),
                sha256: source.canonical.sha256.clone(),
            },
            MAX_BYTES,
        )?;
        let pad = rate as usize / 4;
        let mut padded = vec![0.; pad];
        padded.extend_from_slice(&raw.samples);
        padded.resize(padded.len() + pad, 0.);
        let mut work = meter::resample(&padded, rate, 48000)?;
        let working_gain = (0.98 / max_abs(&work).max(1e-20)).min(1.);
        work.iter_mut().for_each(|v| *v *= working_gain);
        let input_path = root.join(format!("{role}-work.wav"));
        pcm_write(&input_path, 48000, &work)?;
        let enhanced = root.join(format!("{role}-dfn"));
        fs::create_dir(&enhanced)?;
        tool(
            Command::new(dfn)
                .args(["--compensate-delay", "--atten-lim-db", "45", "--output-dir"])
                .arg(&enhanced)
                .arg(&input_path),
            root,
            "dfn.log",
        )?;
        let files = fs::read_dir(&enhanced)?.collect::<Result<Vec<_>, _>>()?;
        if files.len() != 1 {
            return Err("DFN_OUTPUT_COUNT".into());
        }
        let d = bound(&block(&files[0].path())?).map_err(|e| format!("DFN_OUTPUT: {e}"))?;
        if d.spec.sample_rate != 48000 {
            return Err("DFN_OUTPUT_RATE".into());
        }
        let back = meter::resample(&d.samples, 48000, rate)?;
        let (start, similarity) = align(&raw.samples, &back, pad, rate)?;
        let mut aligned = back[start..start + raw.samples.len()].to_vec();
        let scale = (0.99 / max_abs(&aligned).max(1e-20)).min(1.);
        aligned.iter_mut().for_each(|v| *v *= scale);
        let aligned_path = root.join(format!("{role}-aligned.wav"));
        pcm_write(&aligned_path, rate, &aligned)?;
        let aligned_bound = block(&aligned_path)?;
        let filtered = bound(&aligned_bound)?;
        let trial_path = root.join(format!("{role}-trial.wav"));
        tool(
            Command::new(&ff.path)
                .args(["-hide_banner", "-nostdin", "-n", "-xerror", "-i"])
                .arg(&aligned_path)
                .args(["-map", "0:a:0", "-af", DECLICK, "-c:a", "pcm_s16le"])
                .arg(&trial_path),
            root,
            "declick.log",
        )?;
        let trial_bound = block(&trial_path)?;
        let trial = bound(&trial_bound).map_err(|e| format!("DECLICK_OUTPUT: {e}"))?;
        measure(&trial, &raw)?;
        let (k_delta, worst_active) = db_delta(&raw, &filtered)?;
        if !(-9. ..=3.).contains(&k_delta) || worst_active < -12. {
            if pair.kind != "familiarization" {
                return Err("DFN_ACTIVE_ENERGY_LOSS_HOLD".into());
            }
            energy_guard = true;
        }
        let mut protected = Vec::new();
        for guard in guards.iter().filter(|g| g.role == *role) {
            let loss = voiced_loss(&raw.samples, &filtered.samples, rate, guard, &hash)?;
            preserve |= loss < -9.;
            protected.push(json!({"guard":guard,"rms_change_db":loss}));
        }
        let residue = root.join(format!("{role}-dfn-residue.wav"));
        write_new(
            &residue,
            hound::WavSpec {
                bits_per_sample: 32,
                sample_format: hound::SampleFormat::Float,
                ..raw.spec
            },
            raw.samples
                .iter()
                .zip(&filtered.samples)
                .map(|(a, b)| (a - b) as f32),
        )?;
        let normalized = root.join(format!("{role}-preferred.wav"));
        normal.push(NormInput {
            input: aligned_bound,
            baseline: block(&raw_file)?,
            output: normalized,
        });
        evidence.push(json!({"role":role,"source_sha256":hash,"source_stage":"verified-sample-exact",
            "raw_edges":features(&raw,&edge),"dfn_edges":features(&filtered,&edge),"dfn_stage":"selected-for-review",
            "dfn_delay_samples":start as isize-pad as isize,"dfn_similarity":similarity,"dfn_input_gain":working_gain,"dfn_output_gain":scale,
            "active_k_change_db":k_delta,"worst_active_frame_rms_change_db":worst_active,"protected_voicing_checks":protected,"dfn_residue_sha256":block(&residue)?.sha256,
            "raw_vs_dfn":impulse::compare(&raw.samples,&filtered.samples,rate),"declick_trial":impulse::compare(&filtered.samples,&trial.samples,rate),
            "declick_trial_sha256":trial_bound.sha256,"declick_stage":"trial-held-no-independent-isolated-nuisance-evidence",
            "edge_stage":"checked-no-supported-nonspeech-cut","token_index":i}));
    }
    let mut normal: [NormInput; 2] = normal.try_into().map_err(|_| "PAIR_INPUT_COUNT")?;
    let selection = if preserve || energy_guard {
        for (n, e) in normal.iter_mut().zip(&mut evidence) {
            n.input = block(&n.baseline.path)?;
            e["dfn_stage"] = json!(if energy_guard {
                "trial-held-active-energy-loss"
            } else {
                "trial-held-protected-voicing"
            });
        }
        if energy_guard {
            "gain-only-dfn-energy-guard"
        } else {
            "gain-only-speech-guard"
        }
    } else {
        "dfn3-45"
    };
    let norm = normalize_pair(&normal)?;
    for (i, n) in normal.iter().enumerate() {
        let word = &pair.tokens[i];
        let after = &norm["assets"][i]["after"];
        let tp = reference_peak(&ff.path, root, &n.output)?;
        let h = block(&n.output)?.sha256;
        evidence[i]["preferred_sha256"] = json!(h);
        evidence[i]["ffmpeg_true_peak_dbtp"] = json!(tp);
        let relative = |p: &Path| {
            p.file_name()
                .unwrap_or_default()
                .to_string_lossy()
                .into_owned()
        };
        assets.push(Asset {
            path: relative(&n.output),
            sha256: Some(h.clone()),
            pair: Some(pair.id.clone()),
            label: Some(word.place.clone()),
            native_baseline: Some(BoundInput {
                path: relative(&n.baseline.path).into(),
                sha256: n.baseline.sha256.clone(),
            }),
            provenance: Provenance {
                source: format!("https://commons.wikimedia.org/?curid={}", word.source_id),
                source_sha256: input[i].raw.sha256.clone(),
                license: word.license.clone(),
                attribution: word.author.clone(),
                language: pair.language.clone(),
                contrast: "nasal-dental-retroflex".into(),
                context: pair.id.clone(),
                speaker: if pair.kind == "familiarization" {
                    word.author.clone()
                } else {
                    pair.speaker.clone()
                },
                session: String::new(),
                disallowed: false,
            },
            measurement: Some(Measurement {
                sha256: h,
                method: METER.into(),
                true_peak_dbtp: tp,
                active_k_db: after["active_k_db"].as_f64().ok_or("MISSING_K")?,
            }),
            linguistic: Linguistic::Provisional,
            linguistic_evidence: None,
            known_cue: pair.id == "mr-index-atomic",
        });
    }
    let quality = qualify(
        &root.canonicalize()?,
        &Manifest {
            schema: SCHEMA_V2.into(),
            edge,
            assets,
            pairs: vec![Pair {
                id: pair.id.clone(),
                labels: ["dental".into(), "retroflex".into()],
            }],
        },
    )?;
    if energy_guard
        && (quality.iter().any(|r| {
            r.axes
                .as_ref()
                .is_none_or(|a| a["digital"] != "TECHNICAL_PASS")
        }) || evidence.iter().any(|e| {
            e["raw_vs_dfn"]["candidate_outliers"]
                .as_array()
                .is_some_and(|xs| {
                    xs.iter().any(|x| {
                        x["support_samples_in_10ms"]
                            .as_u64()
                            .is_some_and(|n| n <= 5)
                    })
                })
        }))
    {
        return Err("DFN_ENERGY_GUARD_RAW_ALTERNATE_FAILED".into());
    }
    if quality
        .iter()
        .any(|r| r.status == Status::Reject || r.reasons.contains("PAIR_K_GAP"))
    {
        return Err("FINAL_QUALITY_HOLD".into());
    }
    Ok(
        json!({"policy":REV,"id":pair.id,"status":"REVIEW","selection":selection,"protected_voicing":guards,"dfn_sha256":DFN,"attenuation_db":45,"postfilter":false,
        "ffmpeg_sha256":ff.sha256,"declick_filter":DECLICK,"stage_evidence":evidence,"normalization":norm,"qualification":quality}),
    )
}

pub fn run(plan: &Plan, output: &Path) -> Result<serde_json::Value, Any> {
    if !local_path(output) || !local_path(&plan.deepfilter) {
        return Err("UNSAFE_PATH".into());
    }
    let admissions = lexical::evaluate(&plan.admission)?;
    let dfn = plan.deepfilter.canonicalize()?;
    if digest(&bytes(&dfn, 32 * 1024 * 1024)?) != DFN {
        return Err("DFN_BINARY_HASH_MISMATCH".into());
    }
    input_hash(&plan.ffmpeg, 200 * 1024 * 1024)?;
    let ff = BoundInput {
        path: plan.ffmpeg.path.canonicalize()?,
        sha256: plan.ffmpeg.sha256.clone(),
    };
    fs::create_dir_all(output)?;
    let output = output.canonicalize()?;
    let mut rows = Vec::new();
    for (pair, admission) in admissions {
        if let Err(reason) = admission {
            rows.push(json!({"id":pair.id,"status":"HELD","reason":reason}));
            continue;
        }
        let Some(input) = plan.inputs.get(&pair.id) else {
            rows.push(json!({"id":pair.id,"status":"HELD","reason":"NO_BOUND_INPUT"}));
            continue;
        };
        let guards = plan
            .protected_voicing
            .get(&pair.id)
            .map(Vec::as_slice)
            .unwrap_or_default();
        let dest = output.join(&pair.id);
        if dest.exists() {
            let cached_ok = (|| -> Result<bool, Any> {
                let cached: serde_json::Value = read_json(&dest.join("report.json"))?;
                let binds = |i: usize, role: &str| -> Result<bool, Any> {
                    let preferred = block(&dest.join(format!("{role}-preferred.wav")))?;
                    Ok(input_hash(&input[i].raw, MAX_BYTES)?
                        == cached["stage_evidence"][i]["source_sha256"]
                        && preferred.sha256 == cached["stage_evidence"][i]["preferred_sha256"]
                        && input_hash(&input[i].canonical, MAX_BYTES)?
                            == cached["normalization"]["assets"][i]["baseline_sha256"]
                        && block(&dest.join(format!("{role}-source.wav")))?.sha256
                            == input[i].canonical.sha256)
                };
                Ok(cached["policy"] == REV
                    && cached["ffmpeg_sha256"] == plan.ffmpeg.sha256
                    && (cached["protected_voicing"] == json!(guards)
                        || (guards.is_empty() && cached["protected_voicing"].is_null()))
                    && binds(0, "dental")?
                    && binds(1, "retroflex")?)
            })();
            rows.push(match cached_ok {
                Ok(true)=>json!({"id":pair.id,"status":"REVIEW","reused":true}),
                Ok(false)=>json!({"id":pair.id,"status":"HELD","reason":"OUTPUT_IDENTITY_CONFLICT"}),
                Err(error)=>json!({"id":pair.id,"status":"HELD","reason":format!("OUTPUT_CACHE_INVALID: {error}")}),
            });
            continue;
        }
        let stage = output.join(format!(".{}-{}", pair.id, std::process::id()));
        fs::create_dir(&stage)?;
        match run_pair(pair, input, &dfn, &ff, guards, &stage) {
            Ok(report) => {
                let mut f = File::create(stage.join("report.json"))?;
                serde_json::to_writer(&mut f, &report)?;
                f.sync_all()?;
                drop(f);
                fs::rename(&stage, &dest)?;
                rows.push(json!({"id":pair.id,"status":"REVIEW","reused":false}));
            }
            Err(e) => {
                fs::remove_dir_all(&stage)?;
                rows.push(json!({"id":pair.id,"status":"HELD","reason":e.to_string()}));
            }
        }
    }
    Ok(json!({"policy":REV,"pairs":rows,"scored_eligible":false}))
}

#[test]
fn protected_voicing_requires_measured_loss_and_exact_source_span() {
    let x = vec![0.2; 4800];
    let y = vec![0.05; 4800];
    let p = Protection {
        role: "dental".into(),
        source_sha256: "bound".into(),
        start: 1920,
        end: 2880,
        evidence: "fixture annotation".into(),
    };
    assert!(voiced_loss(&x, &y, 48_000, &p, "bound").unwrap() < -9.);
    assert_eq!(voiced_loss(&x, &x, 48_000, &p, "bound").unwrap(), 0.);
    assert!(voiced_loss(&x, &y, 48_000, &p, "not-bound").is_err());
}

#[test]
fn padded_alignment_is_exact_for_known_delay() {
    let x: Vec<_> = (0..4800)
        .map(|i| (f64::from(i) * 0.031 + f64::from(i * i) * 0.00001).sin() * 0.2)
        .collect();
    let mut y = vec![0.; 12013];
    y.extend_from_slice(&x);
    y.resize(y.len() + 12000, 0.);
    let result = align(&x, &y, 12000, 48000).unwrap();
    assert_eq!(result.0, 12013);
    assert!(result.1 > 0.9999);
    assert!(align(&x, &y[..5], 12000, 48000).is_err());
}
