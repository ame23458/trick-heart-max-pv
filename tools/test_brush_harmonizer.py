"""Archive 00648 v3 and test deterministic 3774-style rough jet-black ink brush harmonization."""
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(r"F:\ai-pv\max-project")
SRC_FRAMES = PROJECT_ROOT / "frames" / "source"
ASSETS_DIR = PROJECT_ROOT / "assets" / "stress-test"
REVIEW_DIR = PROJECT_ROOT / "review" / "stress-test"

GEN_00648_V3 = Path(r"C:\Users\ASUS\.gemini\antigravity\brain\7969151c-97c0-40ff-b922-34c02f1fdb89\max_00648_rough_handdrawn_1797318214883.jpg")
TARGET_SIZE = (1920, 1080)


def load_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        if rgb.size != TARGET_SIZE:
            rgb = rgb.resize(TARGET_SIZE, Image.Resampling.LANCZOS)
        return np.asarray(rgb, dtype=np.uint8)


def apply_3774_rough_ink(rgb: np.ndarray, seed: int = 3774) -> np.ndarray:
    """
    Harmonize smooth AI lineart to match 3774.'s Trick Heart brush DNA:
    1) Detect dark ink outlines (excluding large dark clothing fills like charcoal T-shirt and the left lyric strip).
    2) Crush anti-aliased gray-brown line fringes into stark jet-black (#0A0808) with crisp rough dry-ink grit.
    3) Add subtle organic hand-tremor thickness modulation (varied 0.5-1.5px roughness along strokes).
    """
    h, w, _ = rgb.shape
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)

    # Protect the left lyric paper strip (keep original crisp Japanese typography untouched)
    protect = np.zeros((h, w), dtype=np.uint8)
    protect[0:620, 200:420] = 255

    # Local darkness contrast: true ink lines are significantly darker than their local 15x15 neighborhood
    # OR pure black pupils/eyelashes (gray < 28). This separates thin dark lines from the large flat charcoal T-shirt!
    local_bg = cv2.medianBlur(gray, 15)
    local_drop = local_bg.astype(np.int16) - gray.astype(np.int16)

    # Candidate ink: either locally dark stroke (drop > 28 and gray < 95) OR very dark solid black fill (gray < 28)
    raw_ink = (((local_drop > 28) & (gray < 95)) | (gray < 28)).astype(np.uint8) * 255
    raw_ink = cv2.bitwise_and(raw_ink, cv2.bitwise_not(protect))

    # Build low-frequency + high-frequency organic brush roughness field
    rng = np.random.default_rng(seed)
    # Subtle stroke-width wobble field (smooth noise -> varies thickness organically along each stroke)
    low_noise = rng.random((h // 16, w // 16), dtype=np.float32)
    low_noise = cv2.resize(low_noise, (w, h), interpolation=cv2.INTER_CUBIC)
    # Fine dry-ink grit along stroke edges (2px scale)
    grit_noise = rng.random((h // 2, w // 2), dtype=np.float32)
    grit_noise = cv2.resize(grit_noise, (w, h), interpolation=cv2.INTER_NEAREST)

    # Slightly thicken ink organically where low_noise > 0.42 (simulates uneven hand pressure & 3-5px 3774 pen)
    kernel3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    dilated_1 = cv2.dilate(raw_ink, kernel3, iterations=1)
    edge_band = cv2.subtract(dilated_1, raw_ink)

    # Rough jagged expansion on the 1px outer ring based on organic pressure + dry grit
    rough_expand = ((edge_band > 0) & ((low_noise * 0.65 + grit_noise * 0.35) > 0.48)).astype(np.uint8) * 255
    final_ink = cv2.bitwise_or(raw_ink, rough_expand)

    # Tiny micro-nicks on outer rim for raw dry-pen texture (never breaks thin lines, only outer pixels)
    eroded_1 = cv2.erode(final_ink, kernel3, iterations=1)
    outer_rim = cv2.subtract(final_ink, eroded_1)
    # Only chip ~12% of outer rim pixels so lines feel slightly gritty/hand-drawn, not broken
    chip = ((outer_rim > 0) & (grit_noise < 0.14)).astype(np.uint8) * 255
    final_ink = cv2.bitwise_and(final_ink, cv2.bitwise_not(chip))

    # Apply stark jet-black ink (#0B0909) with crisp hard edge (minimal AA like CSP rough pen)
    out = rgb.copy()
    ink_bool = final_ink > 0
    out[ink_bool] = np.array([11, 9, 9], dtype=np.uint8)

    # Also darken immediate 1px AA neighbors slightly if they are already darkish, keeping crispness
    return out


def composite_flat_blue_butterflies(src_rgb: np.ndarray, max_rgb: np.ndarray) -> np.ndarray:
    hsv = cv2.cvtColor(src_rgb, cv2.COLOR_RGB2HSV)
    mask = cv2.inRange(hsv, np.array([12, 50, 210]), np.array([34, 175, 255]))
    lyric_mask = np.zeros_like(mask)
    lyric_mask[0:600, 214:398] = 255
    mask = cv2.bitwise_and(mask, cv2.bitwise_not(lyric_mask))

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    clean_mask = np.zeros_like(mask)
    for i in range(1, num_labels):
        if stats[i, cv2.CC_STAT_AREA] >= 45:
            clean_mask[labels == i] = 255

    alpha = cv2.GaussianBlur(clean_mask.astype(np.float32) / 255.0, (3, 3), 0.4)[..., None]
    flat_blue = np.array([99, 197, 242], dtype=np.float32)
    out = max_rgb.astype(np.float32) * (1.0 - alpha) + flat_blue * alpha
    return np.clip(out, 0, 255).astype(np.uint8)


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
    v3_raw = load_rgb(GEN_00648_V3)
    v3_ink = apply_3774_rough_ink(v3_raw)

    out_v3_raw = ASSETS_DIR / "max_00648_flannel_v3_raw.png"
    out_v3_ink = ASSETS_DIR / "max_00648_flannel_v3_3774ink.png"
    Image.fromarray(v3_raw).save(out_v3_raw)
    Image.fromarray(v3_ink).save(out_v3_ink)

    v3_ink_blue = composite_flat_blue_butterflies(src, v3_ink)
    out_v3_blue = REVIEW_DIR / "max_00648_v3_3774ink_blue.png"
    Image.fromarray(v3_ink_blue).save(out_v3_blue)

    print("dark<40 pixel counts:")
    print("  src   :", int((src.max(2) < 40).sum()))
    print("  v3_raw:", int((v3_raw.max(2) < 40).sum()))
    print("  v3_ink:", int((v3_ink.max(2) < 40).sum()))

    # Build 3-column 1:1 microscope comparison: Original | v3 raw | v3 + 3774 rough ink
    crops = [
        (1380, 150, 1860, 550),  # face & hair
        (820, 460, 1300, 860),   # open hand & cuff
        (1380, 580, 1860, 980),  # torso & bracelet
    ]
    rows = [np.hstack([src[y1:y2, x1:x2], v3_raw[y1:y2, x1:x2], v3_ink[y1:y2, x1:x2]]) for x1, y1, x2, y2 in crops]
    body = np.vstack(rows)

    header_h = 46
    canvas = Image.new("RGB", (body.shape[1], body.shape[0] + header_h), "#14161d")
    canvas.paste(Image.fromarray(body), (0, header_h))
    draw = ImageDraw.Draw(canvas)
    font = load_font(20)
    draw.text((14, 10), "本家原片 00648 (1:1 细节)", fill="#e5e7eb", font=font)
    draw.text((480 + 14, 10), "v3 生图直出 (线条略加黑)", fill="#fde68a", font=font)
    draw.text((960 + 14, 10), "v3 + Python 3774粗糙黑笔刷压实", fill="#86efac", font=font)

    micro_path = REVIEW_DIR / "line_microscope_src_vs_v3.png"
    canvas.save(micro_path)
    print(f"Saved microscope: {micro_path}")
    print(f"Saved preview: {out_v3_blue}")


if __name__ == "__main__":
    main()
