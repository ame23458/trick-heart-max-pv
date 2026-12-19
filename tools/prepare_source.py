"""Extract all 3,768 source frames and generate 1-fps overview contact sheets."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(r"F:\ai-pv\max-project")
SOURCE_VIDEO = PROJECT_ROOT / "source" / "trick-heart-1080p.mp4"
FRAMES_DIR = PROJECT_ROOT / "frames" / "source"
REVIEW_DIR = PROJECT_ROOT / "review"
SHOT_MAP_PATH = Path(r"F:\ai-pv\trick-heart-roxy-pv\full-shot-map.json")
FFMPEG = Path(r"F:\ai-pv\tools\ffmpeg\ffmpeg.exe")

EXPECTED_FRAMES = 3768
FPS = 24


def load_font(size: int = 15) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        Path(r"C:\Windows\Fonts\arial.ttf"),
        Path(r"C:\Windows\Fonts\segoeui.ttf"),
        Path(r"F:\ai-pv\trick-heart-roxy-pv\assets\fonts\NotoSansSC-Regular.otf"),
    ]
    for path in candidates:
        if path.is_file():
            try:
                return ImageFont.truetype(str(path), size)
            except OSError:
                continue
    return ImageFont.load_default()


def extract_frames() -> int:
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    existing = sorted(FRAMES_DIR.glob("*.png"))
    if len(existing) == EXPECTED_FRAMES:
        print(f"Frames already extracted: {len(existing)}", flush=True)
        return len(existing)

    # Clear partial extraction if any
    for p in existing:
        p.unlink()

    cmd = [
        str(FFMPEG),
        "-v", "error",
        "-y",
        "-i", str(SOURCE_VIDEO),
        "-map", "0:v:0",
        "-an",
        "-fps_mode", "passthrough",
        "-start_number", "0",
        str(FRAMES_DIR / "%05d.png"),
    ]
    print("Running FFmpeg frame extraction...", flush=True)
    subprocess.run(cmd, check=True)
    extracted = sorted(FRAMES_DIR.glob("*.png"))
    count = len(extracted)
    if count != EXPECTED_FRAMES:
        raise RuntimeError(f"Expected {EXPECTED_FRAMES} frames, got {count}")
    return count


def build_overview_sheets(shots: list[dict]) -> list[str]:
    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    font = load_font(15)

    def find_shot_label(frame_idx: int) -> str:
        for idx, shot in enumerate(shots, start=1):
            if shot["start"] <= frame_idx < shot["end"]:
                mode = shot.get("mode", "?")
                look = shot.get("look")
                asset = shot.get("asset")
                extra = f"({look})" if look else (f"[{asset}]" if asset else "")
                return f"S{idx:02d} {mode}{extra}"
        return "S??"

    picks = list(range(0, EXPECTED_FRAMES, FPS))  # 157 thumbnails (0.0s .. 156.0s)
    cols, rows = 6, 6
    cell_w, cell_h = 320, 208
    img_w, img_h = 320, 180
    per_page = cols * rows
    pages = (len(picks) + per_page - 1) // per_page
    saved_files: list[str] = []

    for page in range(pages):
        sheet = Image.new("RGB", (cols * cell_w, rows * cell_h), "#15171e")
        draw = ImageDraw.Draw(sheet)
        chunk = picks[page * per_page : (page + 1) * per_page]
        for i, n in enumerate(chunk):
            x = (i % cols) * cell_w
            y = (i // cols) * cell_h
            frame_path = FRAMES_DIR / f"{n:05d}.png"
            with Image.open(frame_path) as im:
                thumb = im.resize((img_w, img_h), Image.Resampling.LANCZOS)
                sheet.paste(thumb, (x, y + 28))
            label = f"{n:04d} | {n / FPS:5.1f}s | {find_shot_label(n)}"
            draw.text((x + 6, y + 5), label[:38], fill="#f3f4f6", font=font)

        out_path = REVIEW_DIR / f"overview-{page + 1:02d}.jpg"
        sheet.save(out_path, quality=92)
        saved_files.append(str(out_path))
        print(f"Saved {out_path.name} ({len(chunk)} thumbs)", flush=True)

    return saved_files


def main() -> None:
    usage = shutil.disk_usage(PROJECT_ROOT)
    free_gb = usage.free / (1024**3)
    print(f"Disk free on F: {free_gb:.2f} GiB", flush=True)
    if free_gb < 6.0:
        raise RuntimeError(f"Low disk space on F: {free_gb:.2f} GiB")

    count = extract_frames()

    with Image.open(FRAMES_DIR / "00000.png") as first_im:
        first_size = first_im.size
    with Image.open(FRAMES_DIR / f"{EXPECTED_FRAMES - 1:05d}.png") as last_im:
        last_size = last_im.size
    print(f"Verified {count} PNG frames; first={first_size}, last={last_size}", flush=True)

    total_bytes = sum(p.stat().st_size for p in FRAMES_DIR.glob("*.png"))
    print(f"Extracted PNG total size: {total_bytes / (1024**3):.2f} GiB", flush=True)

    shots = json.loads(SHOT_MAP_PATH.read_text(encoding="utf-8"))
    sheets = build_overview_sheets(shots)

    index_data = {
        "source_video": str(SOURCE_VIDEO),
        "frames_dir": str(FRAMES_DIR),
        "fps": FPS,
        "frame_count": count,
        "resolution": list(first_size),
        "frames_total_bytes": total_bytes,
        "shot_count": len(shots),
        "overview_sheets": sheets,
    }
    index_path = PROJECT_ROOT / "source-index.json"
    index_path.write_text(json.dumps(index_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {index_path}", flush=True)


if __name__ == "__main__":
    main()
