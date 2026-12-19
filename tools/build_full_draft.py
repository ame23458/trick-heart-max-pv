"""Assemble the COMPLETE 3,768-frame (00:00.00 - 02:37.00) Full PV Draft Review MP4s
from Phase 1-2 (787f) + Phase 3 (614f) + Phase 4 (796f) + Phase 5 (588f) + Phase 6 (983f) = 3,768 frames,
muxed with the exact original 48kHz stereo audio from trick-heart-1080p.mp4!
"""
from __future__ import annotations

import subprocess
from pathlib import Path

PROJECT_ROOT = Path(r"F:\ai-pv\max-project")
SRC_VIDEO = PROJECT_ROOT / "source" / "trick-heart-1080p.mp4"
FRAMES_ROOT = PROJECT_ROOT / "frames"
REVIEW_DIR = PROJECT_ROOT / "review"
FFMPEG = Path(r"F:\ai-pv\tools\ffmpeg\ffmpeg.exe")
FFPROBE = Path(r"F:\ai-pv\tools\ffmpeg\ffprobe.exe")

SEGMENTS = [
    ("phase1-2-opening", 787),
    ("phase3-full", 614),
    ("phase4-full", 796),
    ("phase5-full", 588),
    ("phase6-full", 983),
]


def write_concat_list(list_path: Path, is_compare: bool) -> int:
    lines: list[str] = []
    total = 0
    dur = f"{1.0 / 24.0:.10f}"
    for sub, expected in SEGMENTS:
        base = FRAMES_ROOT / sub / ("compare" if is_compare else ".")
        files = sorted(base.glob("*.png"))
        assert len(files) == expected, f"{sub} ({'cmp' if is_compare else 'main'}): got {len(files)}, expected {expected}"
        for f in files:
            p = str(f.resolve()).replace("\\", "/")
            lines.append(f"file '{p}'")
            lines.append(f"duration {dur}")
            total += 1
    # FFmpeg concat demuxer needs last file repeated once for exact duration
    last_p = str((FRAMES_ROOT / SEGMENTS[-1][0] / ("compare" if is_compare else ".") / f"{SEGMENTS[-1][1]-1:05d}.png").resolve()).replace("\\", "/")
    lines.append(f"file '{last_p}'")
    list_path.write_text("\n".join(lines), encoding="utf-8")
    return total


def main() -> None:
    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    main_list = REVIEW_DIR / "_concat_main_3768.txt"
    cmp_list = REVIEW_DIR / "_concat_cmp_3768.txt"

    n_main = write_concat_list(main_list, is_compare=False)
    n_cmp = write_concat_list(cmp_list, is_compare=True)
    print(f"Verified exact frame count: main={n_main}, compare={n_cmp} (target 3768)", flush=True)
    assert n_main == 3768 and n_cmp == 3768

    out_main = REVIEW_DIR / "max_FULL_PV_draft_1080p.mp4"
    print(f"Encoding FULL 3,768-frame 1080p Draft -> {out_main} ...", flush=True)
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-f", "concat", "-safe", "0", "-i", str(main_list),
        "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-r", "24", "-fps_mode", "cfr", "-frames:v", "3768",
        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart",
        str(out_main),
    ], check=True)

    out_cmp = REVIEW_DIR / "compare_FULL_PV_draft_side_by_side.mp4"
    print(f"Encoding FULL 3,768-frame Side-by-Side Draft -> {out_cmp} ...", flush=True)
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-f", "concat", "-safe", "0", "-i", str(cmp_list),
        "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-r", "24", "-fps_mode", "cfr", "-frames:v", "3768",
        "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart",
        str(out_cmp),
    ], check=True)

    # Probe frame counts
    for p in (out_main, out_cmp):
        res = subprocess.run([
            str(FFPROBE), "-v", "error", "-select_streams", "v:0",
            "-count_frames", "-show_entries", "stream=nb_read_frames,width,height,r_frame_rate",
            "-of", "default=noprint_wrappers=1", str(p)
        ], capture_output=True, text=True, check=True)
        print(f"PROBED {p.name}:\n{res.stdout.strip()}", flush=True)


if __name__ == "__main__":
    main()
