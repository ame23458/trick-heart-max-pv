"""Archive 00648 v4 (thin sharp angular sketchy linework + borderless flat plaid), composite flat Blue Morpho butterflies, and build 1:1 microscope compare."""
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

GEN_00648_V4 = Path(r"C:\Users\ASUS\.gemini\antigravity\brain\7969151c-97c0-40ff-b922-34c02f1fdb89\max_00648_edited_1797318877449.jpg")
TARGET_SIZE = (1920, 1080)


def load_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        if rgb.size != TARGET_SIZE:
            rgb = rgb.resize(TARGET_SIZE, Image.Resampling.LANCZOS)
        return np.asarray(rgb, dtype=np.uint8)


def composite_flat_blue_butterflies(src_rgb: np.ndarray, max_rgb: np.ndarray) -> tuple[np.ndarray, int]:
    hsv = cv2.cvtColor(src_rgb, cv2.COLOR_RGB2HSV)
    mask = cv2.inRange(hsv, np.array([12, 50, 210]), np.array([34, 175, 255]))
    lyric_mask = np.zeros_like(mask)
    lyric_mask[0:600, 214:398] = 255
    mask = cv2.bitwise_and(mask, cv2.bitwise_not(lyric_mask))

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    clean_mask = np.zeros_like(mask)
    kept = 0
    for i in range(1, num_labels):
        if stats[i, cv2.CC_STAT_AREA] >= 45:
            clean_mask[labels == i] = 255
            kept += 1

    alpha = cv2.GaussianBlur(clean_mask.astype(np.float32) / 255.0, (3, 3), 0.4)[..., None]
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
    src = load_rgb(SRC_FRAMES / "00648.png")
    v4_clean = load_rgb(GEN_00648_V4)

    out_clean = ASSETS_DIR / "max_00648_flannel_v4_clean.png"
    Image.fromarray(v4_clean).save(out_clean)

    v4_blue, count = composite_flat_blue_butterflies(src, v4_clean)
    out_blue = REVIEW_DIR / "max_00648_v4_flat_blue_preview.png"
    Image.fromarray(v4_blue).save(out_blue)

    # 1:1 pixel microscope: Left = Original 00648, Right = v4 (ZERO filter, pure sharp sketchy lines!)
    crops = [
        (1380, 150, 1860, 550),  # face & hair
        (820, 460, 1300, 860),   # open hand & cuff
        (1380, 580, 1860, 980),  # torso & borderless plaid
    ]
    rows = [np.hstack([src[y1:y2, x1:x2], v4_clean[y1:y2, x1:x2]]) for x1, y1, x2, y2 in crops]
    body = np.vstack(rows)

    header_h = 46
    canvas = Image.new("RGB", (body.shape[1], body.shape[0] + header_h), "#14161d")
    canvas.paste(Image.fromarray(body), (0, header_h))
    draw = ImageDraw.Draw(canvas)
    font = load_font(20)
    draw.text((14, 10), "本家原片 00648 (1:1 真实细节)", fill="#e5e7eb", font=font)
    draw.text((480 + 14, 10), "新版 v4 (保原片锋利细线骨架 + 无黑线宽格色块)", fill="#86efac", font=font)

    micro_path = REVIEW_DIR / "line_microscope_src_vs_v4.png"
    canvas.save(micro_path)

    sha = hashlib.sha256(out_clean.read_bytes()).hexdigest()
    print(f"Saved v4 clean: {out_clean} (sha256={sha[:12]}...)")
    print(f"Saved v4 blue preview: {out_blue} (butterflies={count})")
    print(f"Saved v4 microscope: {micro_path}")


if __name__ == "__main__":
    main()
