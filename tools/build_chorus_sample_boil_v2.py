"""S17 Blue Morpho Chorus Sample with STABLE-VOLUME Line Boil (zero jelly/liquify distortion, pure high-frequency stroke-only boiling)."""
from __future__ import annotations

import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(r"F:\ai-pv\max-project")
SRC_VIDEO = PROJECT_ROOT / "source" / "trick-heart-1080p.mp4"
SRC_FRAMES = PROJECT_ROOT / "frames" / "source"
ASSETS_DIR = PROJECT_ROOT / "assets" / "chorus-s17"
OUT_FRAMES = PROJECT_ROOT / "frames" / "sample-s17-boil-v2"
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


def make_stable_stroke_boil(
    img: np.ndarray,
    seed: int,
    stroke_amp: float = 1.45,
    stroke_grid: int = 22,
    micro_amp: float = 0.55,
    micro_grid: int = 10,
    roi_box: tuple[int, int, int, int] | None = None,
) -> np.ndarray:
    """
    STABLE-VOLUME Line Boil:
      - ZERO low/mid-frequency volume warping! Face, eyes, mouth, skull icon, and body proportions stay 100% rock-solid (zero jelly/AI-melt look).
      - ONLY high-frequency, tightly localized stroke-edge oscillation (wavelength ~22px + ~10px, max ~1.4px) concentrated STRICTLY near actual line edges,
        so flat solid fills and overall silhouette geometry remain completely stable while every drawn line subtly breathes and boils like hand-inked cels!
    """
    rng = np.random.default_rng(seed)
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

    # Detect stroke/edge neighborhoods so displacement is strictly localized to ink lines & color boundaries
    edges = cv2.Canny(gray, 40, 120)
    local_bg = cv2.medianBlur(gray, 13)
    dark_strokes = (((local_bg.astype(np.int16) - gray.astype(np.int16)) > 24) & (gray < 105)).astype(np.uint8) * 255
    line_zone = cv2.bitwise_or(edges, dark_strokes)
    # Feather a tight ~6px ribbon around lines only — interior flat fills & eye centers stay rock solid!
    line_weight = cv2.dilate(line_zone, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)), iterations=1)
    line_weight = cv2.GaussianBlur(line_weight.astype(np.float32) / 255.0, (9, 9), 2.5)

    def high_freq_field(cell_px: int, amp: float) -> tuple[np.ndarray, np.ndarray]:
        gh = max(8, H // cell_px + 2)
        gw = max(8, W // cell_px + 2)
        dx = rng.normal(0.0, 1.0, (gh, gw)).astype(np.float32)
        dy = rng.normal(0.0, 1.0, (gh, gw)).astype(np.float32)
        dx = cv2.resize(dx, (W, H), interpolation=cv2.INTER_CUBIC)
        dy = cv2.resize(dy, (W, H), interpolation=cv2.INTER_CUBIC)
        dx = np.clip(dx / (np.std(dx) + 1e-6) * amp, -amp * 1.9, amp * 1.9)
        dy = np.clip(dy / (np.std(dy) + 1e-6) * amp, -amp * 1.9, amp * 1.9)
        return dx, dy

    dx1, dy1 = high_freq_field(stroke_grid, stroke_amp)
    dx2, dy2 = high_freq_field(micro_grid, micro_amp)

    # Multiply by line_weight so ONLY lines/edges boil while volumes stay 100% rigid!
    dx = (dx1 + dx2) * line_weight
    dy = (dy1 + dy2) * line_weight

    if roi_box is not None:
        mask = rect(roi_box).astype(np.float32) / 255.0
        mask = cv2.GaussianBlur(mask, (31, 31), 8.0)
        dx *= mask
        dy *= mask

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    map_x = np.clip(xx + dx, 0, W - 1)
    map_y = np.clip(yy + dy, 0, H - 1)

    warped = cv2.remap(img, map_x, map_y, interpolation=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    # Keep crisp 1.5-2px black line sharpness
    blur = cv2.GaussianBlur(warped, (3, 3), 0.75)
    sharp = cv2.addWeighted(warped, 1.25, blur, -0.25, 0)
    wgray = cv2.cvtColor(warped, cv2.COLOR_RGB2GRAY)
    sw = np.clip((130.0 - wgray.astype(np.float32)) / 50.0, 0.0, 1.0)[..., None]
    out = warped.astype(np.float32) * (1.0 - sw) + sharp.astype(np.float32) * sw
    return np.clip(out, 0, 255).astype(np.uint8)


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


def save_anaglyph(a: np.ndarray, b: np.ndarray, box: tuple[int, int, int, int], out_path: Path) -> None:
    x1, y1, x2, y2 = box
    g1 = cv2.cvtColor(a[y1:y2, x1:x2], cv2.COLOR_RGB2GRAY)
    g2 = cv2.cvtColor(b[y1:y2, x1:x2], cv2.COLOR_RGB2GRAY)
    Image.fromarray(np.stack([g1, g2, g2], axis=2)).save(out_path)


def main() -> None:
    OUT_FRAMES.mkdir(parents=True, exist_ok=True)
    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    cmp_frames_dir = OUT_FRAMES / "compare"
    cmp_frames_dir.mkdir(parents=True, exist_ok=True)

    # 3-frame cycle (A -> B -> C) with rock-solid volumes & subtle high-frequency stroke-only boiling!
    def build_cycle(path: Path, base_seed: int, amp: float, grid: int, roi_box: tuple[int, int, int, int]) -> list[np.ndarray]:
        a = read_rgb(path)
        b = make_stable_stroke_boil(a, seed=base_seed + 11, stroke_amp=amp, stroke_grid=grid, micro_amp=0.5, micro_grid=10, roi_box=roi_box)
        c = make_stable_stroke_boil(a, seed=base_seed + 29, stroke_amp=amp, stroke_grid=grid, micro_amp=0.5, micro_grid=10, roi_box=roi_box)
        return [a, b, c]

    cyc_0624 = build_cycle(ASSETS_DIR / "max_0624.png", 624, amp=1.35, grid=22, roi_box=(820, 0, W, H))
    cyc_0632 = build_cycle(ASSETS_DIR / "max_0632.png", 632, amp=1.35, grid=22, roi_box=(780, 0, W, H))
    cyc_0648 = build_cycle(ASSETS_DIR / "max_0648.png", 648, amp=1.40, grid=22, roi_box=(780, 0, W, H))
    cyc_0720 = build_cycle(ASSETS_DIR / "max_0720.png", 720, amp=1.55, grid=26, roi_box=(0, 260, 1340, 840))
    cyc_0768 = build_cycle(ASSETS_DIR / "max_0768.png", 768, amp=1.55, grid=26, roi_box=(780, 260, W, 840))

    save_anaglyph(cyc_0648[0], cyc_0648[1], (1300, 150, 1900, 980), REVIEW_DIR / "max_boil_v2_diff_648.png")
    save_anaglyph(cyc_0720[0], cyc_0720[1], (100, 280, 1300, 820), REVIEW_DIR / "max_boil_v2_diff_720.png")
    print("Generated stable-volume 3-frame stroke-boil cycles & diff maps.", flush=True)

    font = load_font(22)
    total = END_FRAME - START_FRAME
    for idx, n in enumerate(range(START_FRAME, END_FRAME)):
        src = read_rgb(SRC_FRAMES / f"{n:05d}.png")

        if n < 632:
            k = 0 if n < 625 else (1 if n < 627 else 2)
            out = render_mage_scene(src, cyc_0624[k], n)
        elif n < 639:
            k = 0 if n < 635 else 1
            out = render_mage_scene(src, cyc_0632[k], n)
        elif n < 704:
            # 3-frame stroke-boil cycle synced to exact 6-frame cadence (no two-state twitching!)
            k = ((n - 639) // 6) % 3
            out = render_mage_scene(src, cyc_0648[k], n)
        elif n < 744:
            k = ((n - 704) // 6) % 3
            out = render_band_scene(src, cyc_0720[k], "left", n)
        else:
            k = ((n - 744) // 6) % 3
            out = render_band_scene(src, cyc_0768[k], "right", n)

        Image.fromarray(out).save(OUT_FRAMES / f"{idx:05d}.png")

        cmp = Image.new("RGB", (1920, 580), "#14161d")
        cmp.paste(Image.fromarray(src).resize((960, 540), Image.Resampling.LANCZOS), (0, 40))
        cmp.paste(Image.fromarray(out).resize((960, 540), Image.Resampling.LANCZOS), (960, 40))
        d = ImageDraw.Draw(cmp)
        d.text((14, 7), f"本家原片  Frame {n:04d} ({n/FPS:.2f}s)", fill="#e5e7eb", font=font)
        d.text((974, 7), f"麦克斯 v2（稳形体 · 纯高频线条沸腾） Frame {n:04d}", fill="#86efac", font=font)
        cmp.save(cmp_frames_dir / f"{idx:05d}.png")

        if (idx + 1) % 40 == 0 or idx + 1 == total:
            print(f"  rendered {idx + 1}/{total}", flush=True)

    start_sec = START_FRAME / FPS
    dur_sec = total / FPS

    out_mp4 = REVIEW_DIR / "max_chorus_s17_boil_v2_1080p.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(OUT_FRAMES / "%05d.png"),
        "-ss", f"{start_sec:.6f}", "-t", f"{dur_sec:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(out_mp4),
    ], check=True)

    cmp_mp4 = REVIEW_DIR / "compare_s17_boil_v2_side_by_side.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(cmp_frames_dir / "%05d.png"),
        "-ss", f"{start_sec:.6f}", "-t", f"{dur_sec:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(cmp_mp4),
    ], check=True)

    print(f"DONE v2! Main: {out_mp4}")
    print(f"DONE v2! Compare: {cmp_mp4}")


if __name__ == "__main__":
    main()
