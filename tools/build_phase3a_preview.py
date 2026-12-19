"""Composite and encode Phase 3A Preview (frames 787..1154, 32.79s-48.08s, 15.29s):
Back casual Max -> Starry eyes -> Mini fawn sequence -> Polaroid Ace of Hearts -> Casual smile & big grin.
All assets unified through color_unify.py (locked canonical burgundy + constant character palette).
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from color_unify import sample_src_burgundy, unify_burgundy_bg, unify_character_palette

PROJECT_ROOT = Path(r"F:\ai-pv\max-project")
SRC_VIDEO = PROJECT_ROOT / "source" / "trick-heart-1080p.mp4"
SRC_FRAMES = PROJECT_ROOT / "frames" / "source"
FULL_ASSETS = PROJECT_ROOT / "assets" / "full"
STRESS_ASSETS = PROJECT_ROOT / "assets" / "stress-test"
OUT_FRAMES = PROJECT_ROOT / "frames" / "phase3a-preview"
REVIEW_DIR = PROJECT_ROOT / "review" / "phases"
FFMPEG = Path(r"F:\ai-pv\tools\ffmpeg\ffmpeg.exe")

W, H = 1920, 1080
FPS = 24
START_FRAME = 787
END_FRAME = 1154  # 367 frames = 15.29s


def read_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        if rgb.size != (W, H):
            rgb = rgb.resize((W, H), Image.Resampling.LANCZOS)
        return np.asarray(rgb, dtype=np.uint8)


def gold_lyrics_mask(src: np.ndarray, boxes: list[tuple[int, int, int, int]]) -> np.ndarray:
    zone = np.zeros((H, W), dtype=bool)
    for x0, y0, x1, y1 in boxes:
        zone[y0:y1, x0:x1] = True
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    m = zone & (r > 210) & (g > 155) & (g < 238) & (b > 95) & (b < 195) & (r - g > 18) & (g - b > 24)
    return cv2.dilate(m.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)) > 0


def white_sparkles_mask(src: np.ndarray) -> np.ndarray:
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    raw = ((r > 242) & (g > 242) & (b > 242)).astype(np.uint8)
    num, lbl, stats, _ = cv2.connectedComponentsWithStats(raw, 8)
    mask = np.zeros((H, W), dtype=np.uint8)
    for i in range(1, num):
        area = stats[i, cv2.CC_STAT_AREA]
        if 35 < area < 6000:
            mask[lbl == i] = 255
    return cv2.dilate(mask, np.ones((5, 5), np.uint8)) > 0


def frame_inner_mask(src: np.ndarray) -> np.ndarray:
    paper = np.median(src[:20, :20].reshape(-1, 3), axis=0)
    m = (np.max(np.abs(src.astype(np.int16) - paper.astype(np.int16)), axis=2) > 45).astype(np.uint8) * 255
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cs = [c for c in cs if cv2.contourArea(c) > W * H * 0.55]
    if not cs:
        return np.ones((H, W), dtype=bool)
    out = np.zeros((H, W), dtype=np.uint8)
    cv2.drawContours(out, [max(cs, key=cv2.contourArea)], -1, 255, -1)
    return cv2.erode(out, np.ones((7, 7), np.uint8)) > 0


def rapid_hand_tint(src: np.ndarray, n: int) -> np.ndarray:
    """Cleanly recolor rapid transitional frames (1065..1090) where card flips / vanishes in smoke."""
    out = src.copy()
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    zone = np.zeros((H, W), dtype=bool)
    zone[220:H, 0:1650] = True
    cuff = (r > 215) & (g > 115) & (g < 195) & (b < 80) & zone
    gray = (np.abs(r - g) < 10) & (np.abs(g - b) < 10) & (r > 214) & (r < 248) & zone
    if 1065 <= n < 1072:
        num, lbl, stats, _ = cv2.connectedComponentsWithStats(gray.astype(np.uint8), 8)
        for i in range(1, num):
            if stats[i, cv2.CC_STAT_AREA] > 200000 and stats[i, cv2.CC_STAT_TOP] < 120:
                gray[lbl == i] = False
    out[cuff] = np.array([195, 72, 78], dtype=np.uint8)
    out[gray] = np.array([254, 223, 217], dtype=np.uint8)
    return out


def load_font(size: int = 22) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in [Path(r"C:\Windows\Fonts\msyh.ttc"), Path(r"C:\Windows\Fonts\arial.ttf")]:
        if p.is_file():
            try:
                return ImageFont.truetype(str(p), size)
            except OSError:
                continue
    return ImageFont.load_default()


def main() -> None:
    OUT_FRAMES.mkdir(parents=True, exist_ok=True)
    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    cmp_dir = OUT_FRAMES / "compare"
    cmp_dir.mkdir(parents=True, exist_ok=True)

    canonical_bg = sample_src_burgundy(read_rgb(SRC_FRAMES / "00912.png"))
    print(f"Canonical burgundy RGB: {canonical_bg.tolist()}", flush=True)

    def prep(path: Path, lock_hoodie: bool = False, lock_flannel: bool = True) -> np.ndarray:
        im = unify_character_palette(
            read_rgb(path),
            lock_hair=True,
            lock_flannel=lock_flannel,
            lock_skin=True,
            lock_hoodie=lock_hoodie,
        )
        return unify_burgundy_bg(im, canonical_bg)

    a_0787 = prep(FULL_ASSETS / "max_0787.png", lock_hoodie=True, lock_flannel=False)
    a_0888 = prep(FULL_ASSETS / "max_0888.png", lock_hoodie=True, lock_flannel=False)
    a_0912 = prep(FULL_ASSETS / "max_0912.png", lock_hoodie=False, lock_flannel=True)
    a_0930 = prep(FULL_ASSETS / "max_0930.png", lock_hoodie=True, lock_flannel=False)
    a_0939 = prep(FULL_ASSETS / "max_0939.png", lock_hoodie=True, lock_flannel=False)
    a_0948 = prep(FULL_ASSETS / "max_0948.png", lock_hoodie=True, lock_flannel=False)
    a_0960 = prep(STRESS_ASSETS / "max_00960_casual_final_clean.png", lock_hoodie=True, lock_flannel=False)
    b_0960 = prep(FULL_ASSETS / "max_0960_b.png", lock_hoodie=True, lock_flannel=False)
    a_0984 = prep(FULL_ASSETS / "max_0984.png", lock_hoodie=False, lock_flannel=False)
    a_1056 = prep(FULL_ASSETS / "max_1056.png", lock_hoodie=False, lock_flannel=True)
    a_1104 = prep(FULL_ASSETS / "max_1104.png", lock_hoodie=True, lock_flannel=False)
    a_1140 = prep(FULL_ASSETS / "max_1140.png", lock_hoodie=True, lock_flannel=False)

    # Clean a_0888 top lyric strip with canonical bg so dynamic source lyrics appear at exact timing
    a_0888_clean = a_0888.copy()
    m_lyr888 = gold_lyrics_mask(a_0888, [(0, 0, 1750, 210)])
    a_0888_clean[m_lyr888] = canonical_bg

    # Clean a_0912 lyrics so dynamic source lyrics appear cleanly
    a_0912_clean = a_0912.copy()
    m_lyr912 = gold_lyrics_mask(a_0912, [(0, 0, 1250, 200), (1100, 860, W, H)])
    a_0912_clean[m_lyr912] = canonical_bg

    # Clean a_1056 lyrics
    a_1056_clean = a_1056.copy()
    m_lyr1056 = gold_lyrics_mask(a_1056, [(0, 0, 1250, 200), (1050, 840, W, H)])
    a_1056_clean[m_lyr1056] = canonical_bg

    font = load_font(22)
    total = END_FRAME - START_FRAME
    print(f"Rendering Phase 3A Preview ({total} frames, {START_FRAME}..{END_FRAME-1})...", flush=True)

    for idx, n in enumerate(range(START_FRAME, END_FRAME)):
        src = read_rgb(SRC_FRAMES / f"{n:05d}.png")
        if n < 849:
            out = a_0787.copy()
        elif n < 862:
            out = src.copy()
        elif n < 901:
            out = a_0888_clean.copy()
            lm = gold_lyrics_mask(src, [(0, 0, 1750, 210)])
            out[lm] = src[lm]
            sp = white_sparkles_mask(src)
            out[sp] = src[sp]
        elif n < 930:
            out = a_0912_clean.copy()
            lm = gold_lyrics_mask(src, [(0, 0, 1250, 200), (1100, 860, W, H)])
            out[lm] = src[lm]
        elif n < 939:
            out = a_0930.copy()
        elif n < 948:
            out = a_0939.copy()
        elif n < 958:
            out = a_0948.copy()
        elif n < 982:
            # Closed-eye gentle smile blink beat during 964..974
            out = b_0960.copy() if 964 <= n < 975 else a_0960.copy()
        elif n < 1036:
            out = a_0984.copy()
            lm = gold_lyrics_mask(src, [(0, 0, 1250, 210)])
            out[lm] = src[lm]
            if n >= 1018:
                # Rising hand holding edge of card in bottom-left (x < 780, y > 620)
                hand_src = rapid_hand_tint(src, n)
                bg = sample_src_burgundy(src)
                nonbg = np.max(np.abs(src.astype(np.int16) - bg.astype(np.int16)), axis=2) > 30
                zone = np.zeros((H, W), dtype=bool)
                zone[620:H, 0:780] = True
                hm = nonbg & zone
                out[hm] = hand_src[hm]
        elif n < 1065:
            out = a_1056_clean.copy()
            lm = gold_lyrics_mask(src, [(0, 0, 1250, 210), (1050, 840, W, H)])
            out[lm] = src[lm]
        elif n < 1091:
            out = rapid_hand_tint(src, n)
        elif n < 1095:
            out = src.copy()
            inner = frame_inner_mask(src)
            out[inner] = a_0787[inner]
        elif n < 1130:
            out = src.copy()
            inner = frame_inner_mask(src)
            out[inner] = a_1104[inner]
        else:
            out = src.copy()
            inner = frame_inner_mask(src)
            out[inner] = a_1140[inner]

        Image.fromarray(out).save(OUT_FRAMES / f"{idx:05d}.png")

        cmp = Image.new("RGB", (1920, 580), "#14161d")
        cmp.paste(Image.fromarray(src).resize((960, 540), Image.Resampling.LANCZOS), (0, 40))
        cmp.paste(Image.fromarray(out).resize((960, 540), Image.Resampling.LANCZOS), (960, 40))
        d = ImageDraw.Draw(cmp)
        d.text((14, 7), f"本家原片  Frame {n:04d} ({n/FPS:.2f}s)", fill="#e5e7eb", font=font)
        d.text((974, 7), f"麦克斯《魔术之心》Phase 3A 小鹿+拍立得红心A  Frame {n:04d}", fill="#93c5fd", font=font)
        cmp.save(cmp_dir / f"{idx:05d}.png")

        if (idx + 1) % 100 == 0 or idx + 1 == total:
            print(f"  rendered {idx + 1}/{total}", flush=True)

    ss = START_FRAME / FPS
    dur = total / FPS
    out_mp4 = REVIEW_DIR / "max_phase3a_033_048s_1080p.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(OUT_FRAMES / "%05d.png"),
        "-ss", f"{ss:.6f}", "-t", f"{dur:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(out_mp4),
    ], check=True)

    cmp_mp4 = REVIEW_DIR / "compare_phase3a_033_048s_side_by_side.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(cmp_dir / "%05d.png"),
        "-ss", f"{ss:.6f}", "-t", f"{dur:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(cmp_mp4),
    ], check=True)

    print(f"DONE Phase 3A! Main: {out_mp4}")
    print(f"DONE Phase 3A Compare: {cmp_mp4}")


if __name__ == "__main__":
    main()
