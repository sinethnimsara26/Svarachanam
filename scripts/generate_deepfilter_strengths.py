"""Publish only the final two matched-pair DeepFilterNet review settings."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from audit_loudness import WEB
from generate_denoise_trials import DFN_SHA256, IDS, RATE, comparison, deepfilter_trial, sha, write_trial
from generate_edge_qa import metrics, pcm, source, tracks

LIMITS = {"deepfilter_30": 30, "deepfilter_45": 45}
REPORT = "deepfilter_strengths.json"


def generate(binary, out=WEB / "qa/generated"):
    binary = binary.resolve(strict=True)
    if sha(binary) != DFN_SHA256:
        raise ValueError("DeepFilterNet CLI does not match the pinned Windows hash.")
    previous = json.loads((out / "denoise_review.json").read_text(encoding="utf8"))
    if previous["deepfilter"]["binary_sha256"] != DFN_SHA256:
        raise ValueError("Previous DFN3-18 manifest does not match the verified binary.")
    records = []
    with TemporaryDirectory(dir=out) as folder:
        stage = Path(folder)
        for token in IDS:
            prior = next(row for row in previous["records"] if row["id"] == token)
            original = source(f"assets/audio/tam-in-pilot/{token}-original.wav", prior["original_sha256"])
            baseline = source(f"assets/audio/tam-in-pilot/{token}-normalized.wav", prior["baseline_sha256"])
            ref = prior["variants"]["deepfilter"]
            prior_path = out / f"{token}-deepfilter.wav"
            if sha(prior_path) != ref["sha256"]:
                raise ValueError("Previous DFN3-18 WAV hash mismatch")
            prior_pcm = pcm(prior_path)
            previous_audio = prior_pcm.astype(np.float64)/32768
            base_pcm = pcm(baseline)
            x = base_pcm.astype(np.float64)/32768
            base_tracks = tracks(x, RATE)
            row = {key: prior[key] for key in ("id", "word", "attribution", "original_sha256", "baseline_sha256")}
            row["dfn18_sha256"] = ref["sha256"]
            row["baseline_measurements"] = prior["baseline_measurements"]
            row["reference"] = {key: ref[key] for key in ("measurements", "comparison")}
            row["variants"] = {}
            seen = {ref["sha256"]}
            for key, limit in LIMITS.items():
                y, evidence = deepfilter_trial(x, binary, limit)
                trial = write_trial(stage, token, key, x, base_pcm, base_tracks, y, evidence)
                if trial["sha256"] in seen:
                    raise ValueError(f"{token} {limit} dB: candidate equals an existing strength")
                seen.add(trial["sha256"])
                trial_pcm = pcm(stage / Path(trial["path"]).name)
                trial["versus_dfn18"] = comparison(previous_audio, trial_pcm.astype(np.float64)/32768,
                                                     ref["pitch_formants"], trial["pitch_formants"],
                                                     base_tracks[0]["ms"])
                trial["changed_samples_vs_dfn18"] = int(np.count_nonzero(trial_pcm != prior_pcm))
                if trial["measurements"]["samples_at_or_past_full_scale"] or len(trial_pcm) != len(prior_pcm):
                    raise ValueError(f"Invalid aligned candidate: {token} {limit} dB")
                row["variants"][key] = trial
            if sha(original) != row["original_sha256"] or sha(baseline) != row["baseline_sha256"]:
                raise ValueError("Source changed during processing")
            records.append(row)
        report = {"method": "DFN3 strength only; 30/45 dB limits; no post-filter",
                  "deepfilter": previous["deepfilter"], "records": records}
        (stage / REPORT).write_text(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2)+"\n",
                                    encoding="utf8")
        for file in stage.glob("*.wav"):
            file.replace(out / file.name)
        (stage / REPORT).replace(out / REPORT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deepfilter", required=True, type=Path, help="Pinned v0.5.6 Windows CLI")
    main_args = parser.parse_args()
    generate(main_args.deepfilter)
