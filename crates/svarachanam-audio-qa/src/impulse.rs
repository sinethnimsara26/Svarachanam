//! Local sample evidence only. A high score is not a click label or permission to edit.
use serde_json::{Value, json};

pub fn compare(x: &[f64], y: &[f64], rate: u32) -> Value {
    let d: Vec<_> = x.windows(3).map(|w| w[1] - (w[0] + w[2]) * 0.5).collect();
    let width = (rate as usize / 100).max(1);
    let peaks: Vec<_> = d
        .chunks(width)
        .map(|w| w.iter().map(|v| v.abs()).fold(0., f64::max))
        .collect();
    let mut events = Vec::new();
    for (j, block) in d.chunks(width).enumerate() {
        let (_, local) = peaks.split_at(j);
        let neighborhood = peaks[j.saturating_sub(2)..(j + 3).min(peaks.len())]
            .iter()
            .enumerate()
            .filter(|(i, _)| i + j.saturating_sub(2) != j)
            .map(|(_, v)| v * v)
            .sum::<f64>()
            .sqrt();
        let peak = local[0];
        if peak < 0.002 || peak < 4. * neighborhood {
            continue;
        }
        let i = block.iter().position(|v| v.abs() == peak).unwrap() + j * width + 1;
        let count = block.iter().filter(|v| v.abs() > peak * 0.25).count();
        let post = y[i] - (y[i - 1] + y[i + 1]) * 0.5;
        events.push(json!({"sample":i,"time_s":i as f64/f64::from(rate),"curvature":peak,"trial_curvature":post.abs(),"neighbor_peak_norm":neighborhood,"support_samples_in_10ms":count}));
    }
    let mut blocks = Vec::new();
    let mut changed = 0;
    let mut max_delta = 0_f64;
    let mut sum = 0.;
    for (i, (xb, yb)) in x.chunks(width).zip(y.chunks(width)).enumerate() {
        let mut count = 0;
        for (&a, &b) in xb.iter().zip(yb) {
            let e = (a - b).abs();
            max_delta = max_delta.max(e);
            sum += e * e;
            if e > 1. / 32768. {
                count += 1;
            }
        }
        if count > 0 {
            blocks.push([i * width, count]);
            changed += count;
        }
    }
    json!({"schema":"svarachanam.impulse-evidence/v1","sample_rate_hz":rate,"samples":x.len(),"candidate_outliers":events,
        "residual_max":max_delta,"residual_rms":(sum/x.len() as f64).sqrt(),"changed_above_1_lsb":changed,"changed_blocks_sample_count":blocks,
        "decision":"REVIEW_ONLY"})
}

#[test]
fn isolated_impulses_and_abrupt_speech_like_boundary_are_review_only() {
    let mut x = vec![0.; 9600];
    for (j, v) in x[4300..6600].iter_mut().enumerate() {
        *v = (j as f64 * 0.2).sin() * 0.08;
    }
    let clean = x.clone();
    x[1111] = 0.4;
    x[3222] = -0.7;
    let r = compare(&x, &clean, 48000);
    let p = r["candidate_outliers"].as_array().unwrap();
    assert!(p.iter().any(|v| v["sample"] == 1111));
    assert!(p.iter().any(|v| v["sample"] == 3222));
    // An abrupt boundary of otherwise legitimate energy can also trigger.
    assert!(p.iter().any(|v| v["sample"].as_u64().unwrap() > 4300));
    assert_eq!(r["decision"], "REVIEW_ONLY");
    assert_eq!(r["changed_above_1_lsb"], 2);
    let quiet = vec![0.; 9600];
    assert_eq!(
        compare(&quiet, &quiet, 48000)["candidate_outliers"],
        json!([])
    );
}
