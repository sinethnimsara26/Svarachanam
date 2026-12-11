"""Read-only edge/noise QA. Energy gates are not speech boundaries."""
import hashlib
import json
from pathlib import Path
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]

def measure(x, rate):
    if x.ndim != 1 or not len(x) or not np.isfinite(x).all() or rate <= 0:
        raise ValueError("Expected finite, nonempty mono audio")
    def db(a):
        power = float(np.mean(a * a))
        return 10 * np.log10(power) if power > 0 else None
    step = max(1, round(rate * .02))
    frames = [db(x[i:i+step]) for i in range(0, len(x), step)]
    finite = [f for f in frames if f is not None]
    gate = max(-70, max(finite)-25) if finite else None
    active = [i for i,f in enumerate(frames) if f is not None and f >= gate]
    edge = max(1, round(rate*.1))
    edge2 = max(1, round(rate*.2))
    return dict(samples=len(x), sample_rate=rate, gate_dbfs=gate,
                first_gate_ms=active[0]*step/rate*1000 if active else None,
                last_gate_end_ms=min(len(x),(active[-1]+1)*step)/rate*1000 if active else None,
                first_100ms_rms_dbfs=db(x[:edge]), first_200ms_rms_dbfs=db(x[:edge2]),
                last_100ms_rms_dbfs=db(x[-edge:]), frame_rms_dbfs=frames)

def main():
    manifest = json.loads((ROOT/"web/data/packs/tam-in-pilot.json").read_text(encoding="utf-8"))
    records = []
    for category in manifest["categories"]:
        for item in category["items"]:
            path = (ROOT/"web"/item["audio"]["normalizedPath"]).resolve()
            if not path.is_relative_to(ROOT/"web"):
                raise ValueError("Unsafe asset path")
            sha = hashlib.sha256(path.read_bytes()).hexdigest()
            if sha != item["processing"]["processed_sha256"]:
                raise ValueError("Checksum mismatch: "+item["id"])
            x, rate = sf.read(path, dtype="float64")
            records.append(dict(id=item["id"], word=item["orthography"], sha256=sha, **measure(x, rate)))
    print(json.dumps({"method":"20ms energy proxy, not verified speech boundaries", "records":records}, ensure_ascii=True, allow_nan=False, indent=2))

if __name__ == "__main__":
    main()
