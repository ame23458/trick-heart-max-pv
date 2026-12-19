"""Composite S17 Blue Morpho Chorus Sample (624..787) using GENUINE hand-redrawn A/B cel pairs (ZERO pixel-warp/boil filters!), synced 1:1 to 3774.'s exact 6-frame redraw flip cadence."""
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
ASSETS_DIR = PROJECT_ROOT / "assets" / "chorus-s17"
OUT_FRAMES = PROJECT_ROOT / "frames" / "sample-s17-true-ab"
REVIEW_DIR = PROJECT_ROOT / "review" / "sample-s17"
FFMPEG = Path(r"F:\ai-pv\tools\ffmpeg\ffmpeg.exe")

W, H = 1920, 1080
FPS = 24
START_FRAME = 624
END_FRAME = 787  # 163 frames (6.792s)

FLAT_BLUE = np.array([99, 197, 242], dtype=np.float32)


def read_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        if rgb.size != (W, H):
            rgb = rgb.resize((W, H), Image.Resampling.LANCZOS)
        return np.asarray(rgb, dtype=np.uint8)


def rect(box: tuple[int, int, int, int]) -> np.ndarray:
    a = np.zeros((H, W), dtype=np.uint8)
    x0, y0, x1, y1 = box
    a[max(0, y0) : min(H, y1), max(0, x0) : min(W, x1)] = 255
    return a


def bg_color(src: np.ndarray) -> np.ndarray:
    return np.median(src[950:1060, 450:700].reshape(-1, 3), axis=0).astype(np.uint8)


def boundary_connected_bg(img: np.ndarray, bg: np.ndarray, tol: int = 28) -> np.ndarray:
    dist = np.max(np.abs(img.astype(np.int16) - bg.astype(np.int16)), axis=2)
    passable = (dist <= tol).astype(np.uint8)
    ff = np.zeros((H + 2, W + 2), dtype=np.uint8)
    seeds = [
        (5, 5), (5, H - 6), (500, 5), (500, H - 6), (900, 5), (900, H - 6),
        (1200, 5), (W - 6, 5), (W - 6, 300), (W - 6, 600),
    ]
    for sx, sy in seeds:
        if passable[sy, sx] == 1:
            cv2.floodFill(passable, ff, (sx, sy), 2)
    return passable == 2


def extract_butterflies_mask(src: np.ndarray, n: int, expand_for_cream: bool = False) -> np.ndarray:
    dist = np.max(np.abs(src.astype(np.int16) - np.array([253, 211, 149])), axis=2)
    mask = (dist < 30).astype(np.uint8) * 255
    if n < 704:
        mask[0:602, 212:398] = 0
        if n >= 648:
            sample = src[800, 120].astype(np.int16)
            if np.max(np.abs(sample - np.array([253, 211, 149]))) < 35:
                mask[398:1080, 48:238] = 0
    num, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    clean = np.zeros_like(mask)
    for i in range(1, num):
        if stats[i, cv2.CC_STAT_AREA] >= 35:
            clean[labels == i] = 255
    if expand_for_cream and clean.any():
        clean = cv2.dilate(clean, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)
    return clean


def apply_flat_blue_butterflies(canvas: np.ndarray, src: np.ndarray, n: int, expand_for_cream: bool = False) -> np.ndarray:
    bmask = extract_butterflies_mask(src, n, expand_for_cream=expand_for_cream)
    if not bmask.any():
        return canvas
    alpha = cv2.GaussianBlur(bmask.astype(np.float32) / 255.0, (3, 3), 0.40)[..., None]
    out = canvas.astype(np.float32) * (1.0 - alpha) + FLAT_BLUE * alpha
    return np.clip(out, 0, 255).astype(np.uint8)


def paste(base: np.ndarray, fg: np.ndarray, mask_u8: np.ndarray) -> np.ndarray:
    alpha = np.clip(mask_u8.astype(np.float32) / 255.0, 0.0, 1.0)[..., None]
    return np.clip(base.astype(np.float32) * (1.0 - alpha) + fg.astype(np.float32) * alpha, 0, 255).astype(np.uint8)


def render_mage_scene(src: np.ndarray, gen: np.ndarray, n: int) -> np.ndarray:
    bg = bg_color(src)
    roi = rect((760, 0, W, H))
    gen_bg = bg_color(gen)
    gen_is_bg = boundary_connected_bg(gen, gen_bg, tol=30)
    gm = ((~gen_is_bg) & (roi > 0)).astype(np.uint8) * 255
    gm = cv2.morphologyEx(gm, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))

    src_is_bg = boundary_connected_bg(src, bg, tol=28)
    old = ((~src_is_bg) & (roi > 0)).astype(np.uint8) * 255
    clear_mask = cv2.dilate(cv2.bitwise_or(old, gm), np.ones((5, 5), np.uint8))

    out = src.copy()
    out[clear_mask > 0] = bg
    gm_aa = cv2.GaussianBlur(gm, (3, 3), 0.45)
    out = paste(out, gen, gm_aa)
    out = apply_flat_blue_butterflies(out, src, n, expand_for_cream=False)
    return out


def cream_mask(img: np.ndarray) -> np.ndarray:
    r, g, b = img.astype(np.int16).transpose(2, 0, 1)
    return (r > 215) & (g > 195) & (b > 165) & (np.abs(r - g) < 22) & (g > b)


def render_band_scene(src: np.ndarray, gen: np.ndarray, side: str, n: int) -> np.ndarray:
    yr = (280, 820)
    x0, x1 = (0, 1380) if side == "left" else (755, W)
    roi = rect((x0, yr[0], x1, yr[1]))
    bg = bg_color(src)

    nonbg = np.max(np.abs(src.astype(np.int16) - bg.astype(np.int16)), axis=2) > 28
    inside = nonbg & (rect((0, yr[0], W, yr[1])) > 0)
    clip = np.zeros((H, W), dtype=np.uint8)
    for x in range(W):
        ys = np.flatnonzero(inside[yr[0] : yr[1], x]) + yr[0]
        if len(ys) > 250:
            clip[ys.min() + 3 : ys.max() - 2, x] = 255

    gen_c = gen.copy()
    paper = np.median(src[430:650, 1650:1850].reshape(-1, 3), axis=0) if side == "left" else np.median(src[400:700, 100:300].reshape(-1, 3), axis=0)
    cand = cream_mask(gen_c).astype(np.uint8)
    _, labels, _, _ = cv2.connectedComponentsWithStats(cand, 8)
    sy, sx = (680, 1820) if side == "left" else (430, 200)
    lbl = labels[sy, sx]
    if lbl:
        gen_c[labels == lbl] = paper

    use = cv2.bitwise_and(roi, clip)
    out = paste(src, gen_c, use)
    out = apply_flat_blue_butterflies(out, src, n, expand_for_cream=True)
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
    cmp_frames_dir = OUT_FRAMES / "compare"
    cmp_frames_dir.mkdir(parents=True, exist_ok=True)

    # Load genuine hand-drawn A and B cels and lock canonical character palette (ZERO hair/shirt/skin flicker!)
    canon_bg = sample_src_burgundy(read_rgb(SRC_FRAMES / "00648.png"))
    def load_locked(fn: str) -> np.ndarray:
        im = read_rgb(ASSETS_DIR / fn)
        im = unify_character_palette(im, lock_hair=True, lock_flannel=True, lock_skin=True)
        im = unify_burgundy_bg(im, canon_bg)
        return im

    a_0624 = load_locked("max_0624.png")
    a_0632 = load_locked("max_0632.png")

    a_0648 = load_locked("max_0648.png")
    b_0648 = load_locked("max_0648_b.png")

    a_0720 = load_locked("max_0720.png")
    b_0720 = load_locked("max_0720_b.png")

    a_0768 = load_locked("max_0768.png")
    b_0768 = load_locked("max_0768_b.png")

    font = load_font(22)
    total = END_FRAME - START_FRAME
    print(f"Rendering {total} TRUE A/B hand-redrawn frames ({START_FRAME}..{END_FRAME - 1})...", flush=True)

    for idx, n in enumerate(range(START_FRAME, END_FRAME)):
        src = read_rgb(SRC_FRAMES / f"{n:05d}.png")

        if n < 632:
            out = render_mage_scene(src, a_0624, n)
        elif n < 639:
            out = render_mage_scene(src, a_0632, n)
        elif n < 704:
            # Exact 3774. 6-frame cadence: 639..644=A, 645..650=A/B... Wait: 648 is A, 654 is B!
            # Measured flips: 639, 645, 651, 657, 663, 669, 675, 681, 687, 693, 699
            # Notice: 645..650 contains 648 (A -> parity 0), 651..656 contains 654 (B -> parity 1)!
            use_b = ((n - 645) // 6) % 2 == 1 if n >= 645 else True
            out = render_mage_scene(src, b_0648 if use_b else a_0648, n)
        elif n < 744:
            # 716..721 contains 720 (A -> parity 0), 722..727 contains 722 (B -> parity 1)
            use_b = ((n - 704) // 6) % 2 == 1
            out = render_band_scene(src, b_0720 if use_b else a_0720, "left", n)
        else:
            # 768..773 contains 768 (A -> parity 0), 762..767 contains 762 (B -> parity 1)
            use_b = ((n - 744) // 6) % 2 == 1
            out = render_band_scene(src, b_0768 if use_b else a_0768, "right", n)

        Image.fromarray(out).save(OUT_FRAMES / f"{idx:05d}.png")

        cmp = Image.new("RGB", (1920, 580), "#14161d")
        cmp.paste(Image.fromarray(src).resize((960, 540), Image.Resampling.LANCZOS), (0, 40))
        cmp.paste(Image.fromarray(out).resize((960, 540), Image.Resampling.LANCZOS), (960, 40))
        d = ImageDraw.Draw(cmp)
        d.text((14, 7), f"本家原片（每6帧真A/B手绘重描） Frame {n:04d} ({n/FPS:.2f}s)", fill="#e5e7eb", font=font)
        d.text((974, 7), f"麦克斯终极版（零滤镜 · 真A/B手绘重描） Frame {n:04d}", fill="#86efac", font=font)
        cmp.save(cmp_frames_dir / f"{idx:05d}.png")

        if (idx + 1) % 40 == 0 or idx + 1 == total:
            print(f"  rendered {idx + 1}/{total}", flush=True)

    start_sec = START_FRAME / FPS
    dur_sec = total / FPS

    out_mp4 = REVIEW_DIR / "max_chorus_s17_true_ab_1080p.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(OUT_FRAMES / "%05d.png"),
        "-ss", f"{start_sec:.6f}", "-t", f"{dur_sec:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(out_mp4),
    ], check=True)

    cmp_mp4 = REVIEW_DIR / "compare_s17_true_ab_side_by_side.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(cmp_frames_dir / "%05d.png"),
        "-ss", f"{start_sec:.6f}", "-t", f"{dur_sec:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(cmp_mp4),
    ], check=True)

    print(f"DONE TRUE A/B! Main: {out_mp4}")
    print(f"DONE TRUE A/B! Compare: {cmp_mp4}")


if __name__ == "__main__":
    main()
