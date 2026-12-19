"""Archive stress test assets to F:, test Blue Morpho butterfly extraction/recoloring, and build comparison sheet."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(r"F:\ai-pv\max-project")
SRC_FRAMES = PROJECT_ROOT / "frames" / "source"
ASSETS_DIR = PROJECT_ROOT / "assets" / "stress-test"
REVIEW_DIR = PROJECT_ROOT / "review" / "stress-test"

GEN_02424 = Path(r"C:\Users\ASUS\.gemini\antigravity\brain\7969151c-97c0-40ff-b922-34c02f1fdb89\max_02424_edit_1797316027301.jpg")
GEN_00648 = Path(r"C:\Users\ASUS\.gemini\antigravity\brain\7969151c-97c0-40ff-b922-34c02f1fdb89\frame_00648_max_edit_1797316030446.jpg")

TARGET_SIZE = (1920, 1080)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_resized_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        if rgb.size != TARGET_SIZE:
            rgb = rgb.resize(TARGET_SIZE, Image.Resampling.LANCZOS)
        return np.asarray(rgb, dtype=np.uint8)


def extract_and_composite_blue_butterflies(src_rgb: np.ndarray, max_rgb: np.ndarray) -> tuple[np.ndarray, int]:
    """Extract animated cream-gold butterflies from source frame 00648 and composite as Blue Morpho butterflies."""
    # Source frame butterflies are warm cream-yellow (~RGB 248, 214, 148).
    # In 00648, the lyric box is roughly x in [210, 405], y in [0, 610] — we protect that strip
    # while still allowing the butterfly overlapping the top-right edge of the lyric box if desired,
    # actually simplest: detect cream-yellow pixels in HSV, exclude the rectangular lyric card interior.
    hsv = cv2.cvtColor(src_rgb, cv2.COLOR_RGB2HSV)
    # Warm cream/gold butterfly color in Trick Heart PV: H in [12, 32], S in [55, 165], V >= 210
    mask = cv2.inRange(hsv, np.array([12, 50, 210]), np.array([34, 175, 255]))

    # Remove the yellow cuffs / wand on the source magician (they have higher saturation S > 180 or darker orange)
    # Also exclude the rectangular lyric paper box at x in [214, 396], y in [0, 598]
    lyric_mask = np.zeros_like(mask)
    lyric_mask[0:600, 214:398] = 255
    mask = cv2.bitwise_and(mask, cv2.bitwise_not(lyric_mask))

    # Remove tiny noise speckles (< 40 px) using connected components
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    clean_mask = np.zeros_like(mask)
    kept_components = 0
    for i in range(1, num_labels):
        area = stats[i, cv2.CC_STAT_AREA]
        x, y, w, h = stats[i, cv2.CC_STAT_LEFT], stats[i, cv2.CC_STAT_TOP], stats[i, cv2.CC_STAT_WIDTH], stats[i, cv2.CC_STAT_HEIGHT]
        # Exclude the thin wand near right edge (x > 1800, very tall/thin) or cuffs
        if area < 45:
            continue
        # Keep butterflies anywhere across the scene
        clean_mask[labels == i] = 255
        kept_components += 1

    # Soften mask edges slightly for crisp 2D anti-aliased compositing
    # Build a rich Life-is-Strange Blue Morpho wing shading using distance transform!
    dist = cv2.distanceTransform(clean_mask, cv2.DIST_L2, 5)
    # Normalize distance per-component / globally for wing glow (bright cyan-blue inner, deep cobalt edge)
    norm_dist = np.clip(dist / 16.0, 0.0, 1.0)

    # Color ramp:
    # Edge (0.0): deep morpho sapphire-navy (24, 72, 168)
    # Mid  (0.5): vibrant Blue Morpho azure (52, 168, 245)
    # Core (1.0): luminous sky-cyan (135, 224, 255)
    edge_col = np.array([28, 78, 172], dtype=np.float32)
    mid_col = np.array([56, 172, 246], dtype=np.float32)
    core_col = np.array([145, 228, 255], dtype=np.float32)

    t1 = np.clip(norm_dist * 2.0, 0.0, 1.0)[..., None]
    t2 = np.clip((norm_dist - 0.5) * 2.0, 0.0, 1.0)[..., None]
    morpho_rgb = np.where(
        norm_dist[..., None] < 0.5,
        edge_col * (1.0 - t1) + mid_col * t1,
        mid_col * (1.0 - t2) + core_col * t2,
    )

    # Add a subtle dark-brown/indigo 1.5px hand-drawn outline around butterflies to match 2D cel style
    dilated = cv2.dilate(clean_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)
    outline_mask = cv2.subtract(dilated, clean_mask)
    outline_alpha = cv2.GaussianBlur(outline_mask.astype(np.float32) / 255.0, (3, 3), 0.6)[..., None]
    wing_alpha = cv2.GaussianBlur(clean_mask.astype(np.float32) / 255.0, (3, 3), 0.5)[..., None]

    # Subtle outer blue glow (very delicate, keeps 2D hand-drawn feel)
    glow_alpha = cv2.GaussianBlur(clean_mask.astype(np.float32) / 255.0, (15, 15), 4.0)[..., None] * 0.22
    glow_col = np.array([95, 200, 255], dtype=np.float32)
    outline_col = np.array([22, 42, 86], dtype=np.float32)

    out = max_rgb.astype(np.float32)
    # 1. Soft blue glow
    out = out * (1.0 - glow_alpha) + glow_col * glow_alpha
    # 2. Delicate outline
    out = out * (1.0 - outline_alpha * 0.75) + outline_col * (outline_alpha * 0.75)
    # 3. Blue Morpho wings
    out = out * (1.0 - wing_alpha) + morpho_rgb * wing_alpha

    return np.clip(out, 0, 255).astype(np.uint8), kept_components


def load_font(size: int = 24) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in [Path(r"C:\Windows\Fonts\msyh.ttc"), Path(r"C:\Windows\Fonts\arial.ttf")]:
        if p.is_file():
            try:
                return ImageFont.truetype(str(p), size)
            except OSError:
                continue
    return ImageFont.load_default()


def build_comparison_sheet(
    src_2424: np.ndarray,
    max_2424: np.ndarray,
    src_648: np.ndarray,
    max_648_clean: np.ndarray,
    max_648_blue: np.ndarray,
    out_path: Path,
) -> None:
    tw, th = 960, 540
    header = 44
    rows = [
        ("原片 02424 (101.0s)", src_2424, "麦克斯压力测试 1：日常装 + 螺旋蚊香眼", max_2424),
        ("原片 00648 (27.0s)", src_648, "麦克斯压力测试 2：格子衬衫换装（纯净原画）", max_648_clean),
        ("原片 00648 (27.0s)", src_648, "Python 合成预览：格子衬衫麦克斯 + 蓝色大闪蝶", max_648_blue),
    ]
    canvas = Image.new("RGB", (tw * 2, (th + header) * len(rows)), "#14161d")
    draw = ImageDraw.Draw(canvas)
    font = load_font(22)

    for r_idx, (lbl_l, img_l, lbl_r, img_r) in enumerate(rows):
        y0 = r_idx * (th + header)
        im_l = Image.fromarray(img_l).resize((tw, th), Image.Resampling.LANCZOS)
        im_r = Image.fromarray(img_r).resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(im_l, (0, y0 + header))
        canvas.paste(im_r, (tw, y0 + header))
        draw.text((16, y0 + 8), lbl_l, fill="#e5e7eb", font=font)
        draw.text((tw + 16, y0 + 8), lbl_r, fill="#93c5fd", font=font)

    canvas.save(out_path, quality=93)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    REVIEW_DIR.mkdir(parents=True, exist_ok=True)

    src_2424 = load_resized_rgb(SRC_FRAMES / "02424.png")
    src_648 = load_resized_rgb(SRC_FRAMES / "00648.png")
    max_2424 = load_resized_rgb(GEN_02424)
    max_648_clean = load_resized_rgb(GEN_00648)

    out_2424 = ASSETS_DIR / "max_02424_dizzy.png"
    out_648_clean = ASSETS_DIR / "max_00648_flannel_clean.png"
    Image.fromarray(max_2424).save(out_2424)
    Image.fromarray(max_648_clean).save(out_648_clean)

    max_648_blue, butterfly_count = extract_and_composite_blue_butterflies(src_648, max_648_clean)
    out_648_blue = REVIEW_DIR / "max_00648_blue_butterfly_preview.png"
    Image.fromarray(max_648_blue).save(out_648_blue)

    compare_path = REVIEW_DIR / "stress_test_compare.jpg"
    build_comparison_sheet(src_2424, max_2424, src_648, max_648_clean, max_648_blue, compare_path)

    manifest = {
        "stress_test_assets": [
            {
                "id": "stress_02424_dizzy",
                "source_frame": 2424,
                "file": str(out_2424),
                "sha256": sha256_file(out_2424),
                "resolution": list(TARGET_SIZE),
            },
            {
                "id": "stress_00648_flannel_clean",
                "source_frame": 648,
                "file": str(out_648_clean),
                "sha256": sha256_file(out_648_clean),
                "resolution": list(TARGET_SIZE),
            },
        ],
        "blue_butterfly_preview": {
            "file": str(out_648_blue),
            "detected_butterflies": butterfly_count,
        },
        "comparison_sheet": str(compare_path),
    }
    (ASSETS_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Archived assets & built preview! Detected butterfly regions: {butterfly_count}")
    print(f"Compare sheet: {compare_path}")


if __name__ == "__main__":
    main()
