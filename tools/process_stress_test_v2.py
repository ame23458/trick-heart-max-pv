"""Archive v2 authentic rough-flat 00648 Max, composite pure-flat Blue Morpho butterflies, and build v1 vs v2 compare sheet."""
from __future__ import annotations

import hashlib
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(r"F:\ai-pv\max-project")
SRC_FRAMES = PROJECT_ROOT / "frames" / "source"
ASSETS_DIR = PROJECT_ROOT / "assets" / "stress-test"
REVIEW_DIR = PROJECT_ROOT / "review" / "stress-test"

GEN_00648_V2 = Path(r"C:\Users\ASUS\.gemini\antigravity\brain\7969151c-97c0-40ff-b922-34c02f1fdb89\max_00648_edit_1797316971290.jpg")
OLD_00648_V1 = ASSETS_DIR / "max_00648_flannel_clean.png"
OLD_00648_V1_BLUE = REVIEW_DIR / "max_00648_blue_butterfly_preview.png"

TARGET_SIZE = (1920, 1080)


def load_resized_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        if rgb.size != TARGET_SIZE:
            rgb = rgb.resize(TARGET_SIZE, Image.Resampling.LANCZOS)
        return np.asarray(rgb, dtype=np.uint8)


def composite_flat_blue_butterflies(src_rgb: np.ndarray, max_rgb: np.ndarray) -> tuple[np.ndarray, int]:
    """Composite 100% pure-flat Blue Morpho silhouettes (zero glow, zero gradient, matching original flat PV butterflies)."""
    hsv = cv2.cvtColor(src_rgb, cv2.COLOR_RGB2HSV)
    mask = cv2.inRange(hsv, np.array([12, 50, 210]), np.array([34, 175, 255]))

    # Exclude left lyric paper rectangle
    lyric_mask = np.zeros_like(mask)
    lyric_mask[0:600, 214:398] = 255
    mask = cv2.bitwise_and(mask, cv2.bitwise_not(lyric_mask))

    # Filter speckles
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    clean_mask = np.zeros_like(mask)
    kept = 0
    for i in range(1, num_labels):
        if stats[i, cv2.CC_STAT_AREA] >= 45:
            clean_mask[labels == i] = 255
            kept += 1

    # Crisp 1-pixel anti-alias only (no glow, no gradient)
    alpha = cv2.GaussianBlur(clean_mask.astype(np.float32) / 255.0, (3, 3), 0.45)[..., None]

    # Pure flat vintage Blue Morpho sky-azure (#63C5F2) — vibrant yet retro-flat against wine red #7B3131
    flat_blue = np.array([99, 197, 242], dtype=np.float32)

    out = max_rgb.astype(np.float32) * (1.0 - alpha) + flat_blue * alpha
    return np.clip(out, 0, 255).astype(np.uint8), kept


def load_font(size: int = 22) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in [Path(r"C:\Windows\Fonts\msyh.ttc"), Path(r"C:\Windows\Fonts\arial.ttf")]:
        if p.is_file():
            try:
                return ImageFont.truetype(str(p), size)
            except OSError:
                continue
    return ImageFont.load_default()


def main() -> None:
    src_648 = load_resized_rgb(SRC_FRAMES / "00648.png")
    v1_clean = load_resized_rgb(OLD_00648_V1)
    v1_blue = load_resized_rgb(OLD_00648_V1_BLUE)
    v2_clean = load_resized_rgb(GEN_00648_V2)

    out_v2_clean = ASSETS_DIR / "max_00648_flannel_v2_clean.png"
    Image.fromarray(v2_clean).save(out_v2_clean)

    v2_blue, count = composite_flat_blue_butterflies(src_648, v2_clean)
    out_v2_blue = REVIEW_DIR / "max_00648_v2_flat_blue_preview.png"
    Image.fromarray(v2_blue).save(out_v2_blue)

    # Build 2x2 comparison:
    # Top-left: Original 00648 | Top-right: v1 (Too polished / AI-ish + glowing butterflies)
    # Bot-left: v2 Clean (Authentic raw hand-drawn flat) | Bot-right: v2 + Pure-flat Blue Morpho
    tw, th = 960, 540
    header = 44
    canvas = Image.new("RGB", (tw * 2, (th + header) * 2), "#14161d")
    draw = ImageDraw.Draw(canvas)
    font = load_font(22)

    grid = [
        (0, 0, "本家原片 00648（纯黑粗糙手绘线 + 纯平涂色块）", "#e5e7eb", src_648),
        (1, 0, "旧版 v1（问题：线太滑太AI、格纹过密、蝴蝶发光）", "#fca5a5", v1_blue),
        (0, 1, "新版 v2 纯净原画（极简宽格 + 简笔小骷髅 + 粗糙黑线）", "#86efac", v2_clean),
        (1, 1, "新版 v2 + 纯平涂蓝蝴蝶（零发光、零渐变、100%手书感）", "#93c5fd", v2_blue),
    ]
    for col, row, title, color, arr in grid:
        x0 = col * tw
        y0 = row * (th + header)
        im = Image.fromarray(arr).resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(im, (x0, y0 + header))
        draw.text((x0 + 16, y0 + 8), title, fill=color, font=font)

    compare_out = REVIEW_DIR / "stress_test_v2_compare.jpg"
    canvas.save(compare_out, quality=93)

    sha = hashlib.sha256(out_v2_clean.read_bytes()).hexdigest()
    print(f"Saved v2 clean: {out_v2_clean} (sha256={sha[:12]}...)")
    print(f"Saved v2 flat blue preview: {out_v2_blue} (butterflies={count})")
    print(f"Saved v1 vs v2 compare sheet: {compare_out}")


if __name__ == "__main__":
    main()
