"""Composite and encode the 6.8s S17 Blue Morpho Chorus Sample (frames 624..787, 26.0s-32.8s) with original audio and side-by-side review video."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(r"F:\ai-pv\max-project")
SRC_VIDEO = PROJECT_ROOT / "source" / "trick-heart-1080p.mp4"
SRC_FRAMES = PROJECT_ROOT / "frames" / "source"
ASSETS_DIR = PROJECT_ROOT / "assets" / "chorus-s17"
OUT_FRAMES = PROJECT_ROOT / "frames" / "sample-s17"
REVIEW_DIR = PROJECT_ROOT / "review" / "sample-s17"
FFMPEG = Path(r"F:\ai-pv\tools\ffmpeg\ffmpeg.exe")
FFPROBE = Path(r"F:\ai-pv\tools\ffmpeg\ffprobe.exe")

W, H = 1920, 1080
FPS = 24
START_FRAME = 624
END_FRAME = 787  # exclusive -> 163 frames (6.792s)

# Approved 100% pure-flat vintage Blue Morpho sky-azure (#63C5F2)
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
    # Sample pure burgundy corner away from butterflies/lyric cards (bottom-center-left)
    return np.median(src[950:1060, 450:700].reshape(-1, 3), axis=0).astype(np.uint8)


def boundary_connected_bg(img: np.ndarray, bg: np.ndarray, tol: int = 28) -> np.ndarray:
    """Only classify background pixels connected to the canvas border — protects interior brick-red flannel & pink shadows!"""
    dist = np.max(np.abs(img.astype(np.int16) - bg.astype(np.int16)), axis=2)
    passable = (dist <= tol).astype(np.uint8)
    ff = np.zeros((H + 2, W + 2), dtype=np.uint8)
    # Seed along outer borders and left open background area
    seeds = [
        (5, 5), (5, H - 6), (500, 5), (500, H - 6), (900, 5), (900, H - 6),
        (1200, 5), (W - 6, 5), (W - 6, 300), (W - 6, 600),
    ]
    for sx, sy in seeds:
        if passable[sy, sx] == 1:
            cv2.floodFill(passable, ff, (sx, sy), 2)
    return passable == 2


def extract_butterflies_mask(src: np.ndarray, n: int) -> np.ndarray:
    """
    Extract animated cream-gold butterflies (and 632..638 burst sparks) while strictly protecting
    the left vertical Japanese lyric cards ("このカードだけ" & "何もない夜だけど").
    """
    # Cream-gold butterfly color in Trick Heart PV is RGB ~(255, 211, 151) / (251, 209, 146)
    dist = np.max(np.abs(src.astype(np.int16) - np.array([253, 211, 149])), axis=2)
    mask = (dist < 28).astype(np.uint8) * 255

    # In frames 624..703, protect the two left vertical lyric paper cards so they remain original warm paper!
    if n < 704:
        # Card 1 ("このカードだけ"): x in [212, 398], y in [0, 602]
        # Card 2 ("何もない夜だけど", appears ~650+): x in [48, 238], y in [398, 1080]
        # Protect card interior, while still allowing butterflies clearly outside the cards to turn blue.
        mask[0:602, 212:398] = 0
        if n >= 648:
            # Check if card 2 is present (warm paper at x=120, y=800)
            sample = src[800, 120].astype(np.int16)
            if np.max(np.abs(sample - np.array([253, 211, 149]))) < 35:
                mask[398:1080, 48:238] = 0
        # Also remove orange wand / yellow cuffs on source magician if any leaked into dist < 28
        # (wand is around RGB 255, 175, 45 -> dist > 100, already excluded; cuffs are orange -> dist > 80)

    # Filter tiny dust speckles
    num, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    clean = np.zeros_like(mask)
    for i in range(1, num):
        if stats[i, cv2.CC_STAT_AREA] >= 35:
            clean[labels == i] = 255
    return clean


def apply_flat_blue_butterflies(canvas: np.ndarray, src: np.ndarray, n: int) -> np.ndarray:
    bmask = extract_butterflies_mask(src, n)
    if not bmask.any():
        return canvas
    alpha = cv2.GaussianBlur(bmask.astype(np.float32) / 255.0, (3, 3), 0.42)[..., None]
    out = canvas.astype(np.float32) * (1.0 - alpha) + FLAT_BLUE * alpha
    return np.clip(out, 0, 255).astype(np.uint8)


def tracking(ref: np.ndarray, src: np.ndarray, box: tuple[int, int, int, int], n: int) -> np.ndarray:
    cv2.setRNGSeed(n)
    if np.array_equal(ref, src):
        return np.float32([[1, 0, 0], [0, 1, 0]])
    scale = 0.5
    a = cv2.cvtColor(cv2.resize(ref, None, fx=scale, fy=scale), cv2.COLOR_RGB2GRAY)
    b = cv2.cvtColor(cv2.resize(src, None, fx=scale, fy=scale), cv2.COLOR_RGB2GRAY)
    mask = cv2.resize(rect(box), None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
    p = cv2.goodFeaturesToTrack(a, maxCorners=180, qualityLevel=0.02, minDistance=8, mask=mask)
    identity = np.float32([[1, 0, 0], [0, 1, 0]])
    if p is None:
        return identity
    q, ok, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(31, 31), maxLevel=3)
    good = ok[:, 0] > 0
    if good.sum() < 8:
        return identity
    m, inliers = cv2.estimateAffinePartial2D(p[good] / scale, q[good] / scale, method=cv2.RANSAC, ransacReprojThreshold=3.0)
    if m is not None and inliers.sum() >= 8 and 0.90 < np.linalg.norm(m[:, 0]) < 1.12 and np.max(np.abs(m[:, 2])) < 120:
        return m.astype(np.float32)
    return identity


def paste(base: np.ndarray, fg: np.ndarray, mask_u8: np.ndarray) -> np.ndarray:
    alpha = np.clip(mask_u8.astype(np.float32) / 255.0, 0.0, 1.0)[..., None]
    return np.clip(base.astype(np.float32) * (1.0 - alpha) + fg.astype(np.float32) * alpha, 0, 255).astype(np.uint8)


def render_mage_scene(src: np.ndarray, gen: np.ndarray, ref_src: np.ndarray, n: int) -> np.ndarray:
    """Composite right-side flannel Max with boundary-connected matting, motion tracking, and flat Blue Morpho butterflies."""
    bg = bg_color(src)
    roi = rect((760, 0, W, H))

    # Generated character foreground via boundary-connected background removal (100% preserves brick-red shirt!)
    gen_bg = bg_color(gen)
    gen_is_bg = boundary_connected_bg(gen, gen_bg, tol=30)
    gm = ((~gen_is_bg) & (roi > 0)).astype(np.uint8) * 255
    # Close tiny 3px gaps, soften 1px edge slightly
    gm = cv2.morphologyEx(gm, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))

    # Track subtle motion from source reference frame (skip tracking during heavy burst frames 632..638)
    if 632 <= n < 639:
        mat = np.float32([[1, 0, 0], [0, 1, 0]])
    else:
        mat = tracking(ref_src, src, (1320, 210, 1900, 540), n)

    gen_w = cv2.warpAffine(gen, mat, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(int(x) for x in bg))
    gm_w = cv2.warpAffine(gm, mat, (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

    # Clear old source character inside right ROI cleanly using source background color
    src_is_bg = boundary_connected_bg(src, bg, tol=28)
    old = ((~src_is_bg) & (roi > 0)).astype(np.uint8) * 255
    clear_mask = cv2.dilate(cv2.bitwise_or(old, gm_w), np.ones((5, 5), np.uint8))

    out = src.copy()
    out[clear_mask > 0] = bg

    # Paste generated flannel Max with crisp anti-aliased alpha
    gm_aa = cv2.GaussianBlur(gm_w, (3, 3), 0.45)
    out = paste(out, gen_w, gm_aa)

    # Re-composite ALL animated butterflies (and 632..638 burst flashes) from source frame as pure-flat Blue Morpho!
    out = apply_flat_blue_butterflies(out, src, n)
    return out


def cream_mask(img: np.ndarray) -> np.ndarray:
    r, g, b = img.astype(np.int16).transpose(2, 0, 1)
    return (r > 215) & (g > 195) & (b > 165) & (np.abs(r - g) < 22) & (g > b)


def render_band_scene(src: np.ndarray, gen: np.ndarray, side: str, n: int) -> np.ndarray:
    """Composite horizontal cream-strip face closeup (704..787) and convert all flying butterflies to pure-flat Blue Morpho."""
    yr = (280, 820)
    x0, x1 = (0, 1380) if side == "left" else (755, W)
    roi = rect((x0, yr[0], x1, yr[1]))
    bg = bg_color(src)

    # Locate the horizontal cream strip bounds column-by-column
    nonbg = np.max(np.abs(src.astype(np.int16) - bg.astype(np.int16)), axis=2) > 28
    inside = nonbg & (rect((0, yr[0], W, yr[1])) > 0)
    clip = np.zeros((H, W), dtype=np.uint8)
    for x in range(W):
        ys = np.flatnonzero(inside[yr[0] : yr[1], x]) + yr[0]
        if len(ys) > 250:
            clip[ys.min() + 3 : ys.max() - 2, x] = 255

    # Match generated cream paper tone to source strip paper tone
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

    # Convert ALL flying butterflies across the entire frame (both burgundy bands & inside the cream strip) to pure-flat Blue Morpho!
    out = apply_flat_blue_butterflies(out, src, n)
    return out


def load_font(size: int = 24) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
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

    # Load all 5 approved assets
    a_0624 = read_rgb(ASSETS_DIR / "max_0624.png")
    a_0632 = read_rgb(ASSETS_DIR / "max_0632.png")
    a_0648 = read_rgb(ASSETS_DIR / "max_0648.png")
    a_0720 = read_rgb(ASSETS_DIR / "max_0720.png")
    a_0768 = read_rgb(ASSETS_DIR / "max_0768.png")

    ref_0624 = read_rgb(SRC_FRAMES / "00624.png")
    ref_0632 = read_rgb(SRC_FRAMES / "00632.png")
    ref_0648 = read_rgb(SRC_FRAMES / "00648.png")

    font = load_font(22)
    keyframe_picks = {624, 632, 635, 648, 672, 704, 720, 744, 768}
    keyframe_images: list[tuple[int, np.ndarray]] = []

    total = END_FRAME - START_FRAME
    print(f"Rendering {total} frames ({START_FRAME}..{END_FRAME - 1})...", flush=True)

    for idx, n in enumerate(range(START_FRAME, END_FRAME)):
        src = read_rgb(SRC_FRAMES / f"{n:05d}.png")
        if n < 632:
            out = render_mage_scene(src, a_0624, ref_0624, n)
        elif n < 639:
            out = render_mage_scene(src, a_0632, ref_0632, n)
        elif n < 704:
            out = render_mage_scene(src, a_0648, ref_0648, n)
        elif n < 744:
            out = render_band_scene(src, a_0720, "left", n)
        else:
            out = render_band_scene(src, a_0768, "right", n)

        Image.fromarray(out).save(OUT_FRAMES / f"{idx:05d}.png")
        if n in keyframe_picks:
            keyframe_images.append((n, out))

        # Side-by-side comparison frame (1920x580: header 40px + 960x540 left/right)
        cmp = Image.new("RGB", (1920, 580), "#14161d")
        cmp.paste(Image.fromarray(src).resize((960, 540), Image.Resampling.LANCZOS), (0, 40))
        cmp.paste(Image.fromarray(out).resize((960, 540), Image.Resampling.LANCZOS), (960, 40))
        d = ImageDraw.Draw(cmp)
        d.text((14, 7), f"本家原片  Frame {n:04d} ({n/FPS:.2f}s)", fill="#e5e7eb", font=font)
        d.text((974, 7), f"麦克斯《魔术之心》蓝蝴蝶副歌小样  Frame {n:04d}", fill="#93c5fd", font=font)
        cmp.save(cmp_frames_dir / f"{idx:05d}.png")

        if (idx + 1) % 40 == 0 or idx + 1 == total:
            print(f"  rendered {idx + 1}/{total}", flush=True)

    # Build 3x3 keyframe QA sheet
    tw, th, hd = 640, 360, 34
    sheet = Image.new("RGB", (tw * 3, (th + hd) * 3), "#14161d")
    sd = ImageDraw.Draw(sheet)
    sfont = load_font(18)
    for i, (fn, img_arr) in enumerate(keyframe_images[:9]):
        c, r = i % 3, i // 3
        sheet.paste(Image.fromarray(img_arr).resize((tw, th), Image.Resampling.LANCZOS), (c * tw, r * (th + hd) + hd))
        sd.text((c * tw + 10, r * (th + hd) + 6), f"Frame {fn:04d} | {fn/FPS:.2f}s", fill="#93c5fd", font=sfont)
    qa_path = REVIEW_DIR / "s17_keyframes_qa.jpg"
    sheet.save(qa_path, quality=93)
    print(f"Saved QA sheet: {qa_path}", flush=True)

    # Encode 1080p 24fps final sample MP4 with exact synced original audio clip (26.000s, duration 163/24s)
    start_sec = START_FRAME / FPS
    dur_sec = total / FPS

    out_mp4 = REVIEW_DIR / "max_chorus_s17_1080p.mp4"
    cmd_main = [
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS),
        "-start_number", "0",
        "-i", str(OUT_FRAMES / "%05d.png"),
        "-ss", f"{start_sec:.6f}",
        "-t", f"{dur_sec:.6f}",
        "-i", str(SRC_VIDEO),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    print("Encoding main 1080p MP4...", flush=True)
    subprocess.run(cmd_main, check=True)

    # Encode side-by-side comparison MP4
    cmp_mp4 = REVIEW_DIR / "compare_s17_side_by_side.mp4"
    cmd_cmp = [
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS),
        "-start_number", "0",
        "-i", str(cmp_frames_dir / "%05d.png"),
        "-ss", f"{start_sec:.6f}",
        "-t", f"{dur_sec:.6f}",
        "-i", str(SRC_VIDEO),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(cmp_mp4),
    ]
    print("Encoding side-by-side comparison MP4...", flush=True)
    subprocess.run(cmd_cmp, check=True)

    # Verify with ffprobe
    probe = subprocess.run(
        [str(FFPROBE), "-v", "error", "-show_streams", "-show_format", "-of", "json", str(out_mp4)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(probe.stdout)
    vstream = [s for s in info["streams"] if s["codec_type"] == "video"][0]
    astream = [s for s in info["streams"] if s["codec_type"] == "audio"][0]
    print(f"DONE! Main MP4: {out_mp4}")
    print(f"  Video: {vstream['width']}x{vstream['height']} {vstream['r_frame_rate']} fps, nb_frames={vstream.get('nb_frames')}")
    print(f"  Audio: {astream['codec_name']} {astream['sample_rate']}Hz {astream['channels']}ch")
    print(f"Comparison MP4: {cmp_mp4}")


if __name__ == "__main__":
    main()
