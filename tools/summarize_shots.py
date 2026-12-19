"""Print a concise table of all 78 shots from full-shot-map.json."""
import json
from pathlib import Path

SHOT_MAP = Path(r"F:\ai-pv\trick-heart-roxy-pv\full-shot-map.json")
shots = json.loads(SHOT_MAP.read_text(encoding="utf-8"))
print(f"Total shots: {len(shots)}")
for i, s in enumerate(shots, 1):
    start, end = s["start"], s["end"]
    dur = (end - start) / 24.0
    mode = s.get("mode", "")
    look = s.get("look", "")
    asset = s.get("asset", "")
    ref = s.get("ref", "")
    print(f"S{i:02d} [{start:04d}-{end:04d}) {dur:4.1f}s | {mode:16s} | look={look:8s} | asset={str(asset):14s} | ref={ref}")
