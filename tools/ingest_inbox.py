"""Inspect, normalize to 1920x1080 PNG, and run A/B X-ray checks on externally generated images dropped into inbox/."""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image
import subprocess

PROJECT_ROOT = Path(r"F:\ai-pv\max-project")
INBOX = PROJECT_ROOT / "inbox"
FULL_ASSETS = PROJECT_ROOT / "assets" / "full"
REVIEW_DIR = PROJECT_ROOT / "review" / "inbox-qc"
PYTHON = Path(r"F:\ai-pv\.venv\Scripts\python.exe")
XRAY = PROJECT_ROOT / "tools" / "ab_xray_check.py"

VALID_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def main() -> None:
    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted([p for p in INBOX.iterdir() if p.is_file() and p.suffix.lower() in VALID_EXTS])
    if not files:
        print("Inbox is empty:", INBOX)
        return

    print(f"Found {len(files)} file(s) in {INBOX}:")
    for p in files:
        stem = p.stem.lower()
        im = Image.open(p).convert("RGB")
        w, h = im.size
        aspect = w / h
        norm_path = REVIEW_DIR / f"{stem}_1080p.png"
        im_1080 = im.resize((1920, 1080), Image.Resampling.LANCZOS)
        im_1080.save(norm_path)
        print(f"  - {p.name} ({w}x{h}, aspect={aspect:.3f}) -> {norm_path}")

        # Auto-run red/cyan X-ray if this is a Frame-B (*_b) and Frame-A exists in assets/full/
        if stem.endswith("_b"):
            frame_a = FULL_ASSETS / f"{stem[:-2]}.png"
            if frame_a.is_file():
                xray_out = REVIEW_DIR / f"xray_{stem}.png"
                subprocess.run([str(PYTHON), str(XRAY), str(frame_a), str(norm_path), str(xray_out)], check=True)


if __name__ == "__main__":
    main()
