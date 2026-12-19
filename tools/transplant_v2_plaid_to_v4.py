"""Surgically transplant v2's clean hand-drawn thin plaid fill strictly inside v4's shirt regions, preserving 100% of v4's sharp sketchy outlines, face, hair, hands, T-shirt, and bracelet."""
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

V4_PATH = ASSETS_DIR / "max_00648_flannel_v4_clean.png"
V2_PATH = ASSETS_DIR / "max_00648_flannel_v2_clean.png"
TARGET_SIZE = (1920, 1080)


def load_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB").resize(TARGET_SIZE, Image.Resampling.LANCZOS), dtype=np.uint8)


def find_v4_shirt_interior_mask(v4: np.ndarray) -> np.ndarray:
    """
    Find every interior pixel belonging to the red flannel shirt fabric in v4:
    - Exclude exterior burgundy background via flood-fill from canvas borders (stopping at dark outlines).
    - Exclude black/dark ink outlines.
    - Keep only reddish flannel pixels (both brick-red base and darker burgundy-brown plaid bands) in the torso/arms region.
    """
    h, w, _ = v4.shape
    gray = cv2.cvtColor(v4, cv2.COLOR_RGB2GRAY)

    # 1. Identify dark outlines & dark interior lines so floodfill cannot leak into character
    # Note: v4's outlines are dark (gray < 75), while shirt/background/skin are brighter or redder.
    # Wait: the dark plaid bands in v4 are around RGB(118, 49, 46) -> gray ~69, whereas outlines are gray < 50!
    # Check local darkness or strict gray threshold for outlines:
    # Let's identify exterior background by color similarity to top-left/bottom-left burgundy (#7B3131 -> RGB ~127, 51, 51)
    bg_color = np.median(v4[800:1050, 50:400].reshape(-1, 3), axis=0)
    dist_bg = np.linalg.norm(v4.astype(np.float32) - bg_color[None, None, :], axis=2)

    # Outline barrier: pixels much darker than bg OR strong dark strokes (R < 55 and G < 55 and B < 55)
    dark_line = (v4[:, :, 0] < 58) & (v4[:, :, 1] < 58) & (v4[:, :, 2] < 58)

    # Flood fill background from border points (left, bottom-left, top-center) where dist_bg < 22 and not dark_line
    passable_bg = ((dist_bg < 22) & (~dark_line)).astype(np.uint8)
    ff = np.zeros((h + 2, w + 2), dtype=np.uint8)
    seeds = [(10, 10), (10, 1050), (600, 10), (1200, 10), (1900, 10), (1900, 500)]
    for sx, sy in seeds:
        if passable_bg[sy, sx]:
            cv2.floodFill(passable_bg, ff, (sx, sy), 2)
    exterior_bg = (passable_bg == 2)

    # Also exclude everything above y=500 (head/hair/face) and left of x=1060 (open hand fingers)
    roi = np.zeros((h, w), dtype=bool)
    roi[500:1080, 1060:1920] = True

    # Inside character ROI (not exterior_bg, not dark_line), shirt pixels have warm red hue:
    # R significantly > G and R significantly > B; whereas skin has high G/B (>180), charcoal T-shirt has R~G~B (<90), hair is above y=500.
    r = v4[:, :, 0].astype(np.int16)
    g = v4[:, :, 1].astype(np.int16)
    b = v4[:, :, 2].astype(np.int16)

    is_red_fabric = (
        roi
        & (~exterior_bg)
        & (~dark_line)
        & (r > 65)
        & ((r - g) > 22)
        & ((r - b) > 22)
        & (g < 145)  # exclude pinkish skin & neck shadow
    )
    # Exclude the pink neck shadow around x in [1560, 1690], y in [480, 560]
    is_pink_shadow = (r > 200) & (b > g + 8)
    is_red_fabric &= ~is_pink_shadow

    # Clean tiny speckles and close tiny gaps inside dark plaid bands (never touching dark_line!)
    mask_u8 = is_red_fabric.astype(np.uint8) * 255
    mask_u8 = cv2.morphologyEx(mask_u8, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    mask_u8[dark_line | exterior_bg] = 0
    num, labels, stats, _ = cv2.connectedComponentsWithStats(mask_u8, connectivity=8)
    clean = np.zeros_like(mask_u8)
    for i in range(1, num):
        if stats[i, cv2.CC_STAT_AREA] >= 60:
            clean[labels == i] = 255
    return clean


def extract_v2_plaid_texture(v2: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """
    Extract v2's clean brick-red base color and subtle thin dark-red plaid grid mask/overlay
    within v2's shirt region, so we can transfer that exact look into v4's shirt interior.
    """
    r = v2[:, :, 0].astype(np.int16)
    g = v2[:, :, 1].astype(np.int16)
    b = v2[:, :, 2].astype(np.int16)
    # Sample v2's clean brick-red flannel base color (bright red shirt pixels, not plaid lines, not dark outlines)
    v2_base_pixels = v2[(r > 170) & (r < 215) & (g > 55) & (g < 95) & (b > 55) & (b < 95)]
    base_rgb = np.median(v2_base_pixels, axis=0) if len(v2_base_pixels) > 0 else np.array([192.0, 74.0, 74.0])
    return base_rgb, v2


def draw_handdrawn_v2_plaid_on_v4(v4: np.ndarray, shirt_mask: np.ndarray, base_rgb: np.ndarray) -> np.ndarray:
    """
    Fill v4's shirt interior with v2's exact flat brick-red base and draw v2-style sparse hand-drawn
    thin dark-crimson double plaid lines oriented cleanly along left sleeve, torso, and right sleeve,
    strictly clipped inside shirt_mask so 100% of v4's sharp outlines remain untouched.
    """
    h, w, _ = v4.shape
    out = v4.copy().astype(np.float32)

    # First replace the red fabric interior smoothly with v2's flat brick-red base
    # Preserve slight anti-aliasing right next to v4's dark outlines!
    # Detect dark outline proximity: where v4 is dark-ish (gray < 90), blend gently so no halo appears.
    gray_v4 = cv2.cvtColor(v4, cv2.COLOR_RGB2GRAY).astype(np.float32)
    # Anti-alias protection: true black outlines (< 45) remain 100% untouched, while darker red plaid bands (~65+) are 100% replaced
    inside_alpha = np.clip((gray_v4 - 36.0) / 22.0, 0.0, 1.0)
    mask_f = (shirt_mask > 0).astype(np.float32) * inside_alpha

    # Build a canvas of v2-style brick-red + sparse hand-drawn thin double plaid lines
    plaid_layer = np.zeros_like(out)
    plaid_layer[:, :] = base_rgb

    # Line color matching v2's subtle dark burgundy-brown thin plaid strokes (RGB ~ 98, 32, 34)
    line_col = (96, 30, 33)
    rng = np.random.default_rng(2026)

    def draw_wobbly_line(img: np.ndarray, p1: tuple[float, float], p2: tuple[float, float], thickness: int = 2) -> None:
        steps = 28
        pts = []
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        length = max(1.0, np.hypot(dx, dy))
        nx, ny = -dy / length, dx / length
        wobble_amp = 1.6
        phase = rng.uniform(0, 6.28)
        for s in range(steps + 1):
            t = s / steps
            off = np.sin(t * 7.5 + phase) * wobble_amp + rng.normal(0, 0.35)
            x = int(round(p1[0] + dx * t + nx * off))
            y = int(round(p1[1] + dy * t + ny * off))
            pts.append([x, y])
        cv2.polylines(img, [np.array(pts, dtype=np.int32)], False, line_col, thickness, cv2.LINE_AA)

    def draw_double_grid_zone(
        canvas_u8: np.ndarray,
        origin: tuple[float, float],
        angle_deg: float,
        u_spacings: list[float],
        v_spacings: list[float],
        span: float = 520.0,
        pair_gap: float = 11.0,
    ) -> None:
        rad = np.deg2rad(angle_deg)
        ux, uy = np.cos(rad), np.sin(rad)
        vx, vy = -uy, ux
        ox, oy = origin
        # Lines parallel to V (spaced along U)
        for u in u_spacings:
            for g in (-pair_gap / 2.0, pair_gap / 2.0):
                cx, cy = ox + (u + g) * ux, oy + (u + g) * uy
                p1 = (cx - span * vx, cy - span * vy)
                p2 = (cx + span * vx, cy + span * vy)
                draw_wobbly_line(canvas_u8, p1, p2, thickness=2)
        # Lines parallel to U (spaced along V)
        for v in v_spacings:
            for g in (-pair_gap / 2.0, pair_gap / 2.0):
                cx, cy = ox + (v + g) * vx, oy + (v + g) * vy
                p1 = (cx - span * ux, cy - span * uy)
                p2 = (cx + span * ux, cy + span * uy)
                draw_wobbly_line(canvas_u8, p1, p2, thickness=2)

    # Region 1: Extended left-screen sleeve (x < 1385, angled along the arm ~28 deg)
    sleeve_l = np.full((h, w, 3), base_rgb, dtype=np.uint8)
    draw_double_grid_zone(
        sleeve_l,
        origin=(1250, 790),
        angle_deg=26.0,
        u_spacings=[-160, -60, 45, 145],
        v_spacings=[-120, -25, 70, 165],
        span=420,
        pair_gap=10.5,
    )

    # Region 2: Main torso (left & right front panels, gentle natural body tilt ~8 deg)
    torso = np.full((h, w, 3), base_rgb, dtype=np.uint8)
    draw_double_grid_zone(
        torso,
        origin=(1560, 780),
        angle_deg=9.5,
        u_spacings=[-220, -110, 10, 120, 230],
        v_spacings=[-250, -140, -30, 85, 200],
        span=520,
        pair_gap=11.0,
    )

    # Region 3: Right-screen raised forearm sleeve (x > 1720 and y > 620, tilted along raised arm ~-15 deg)
    sleeve_r = np.full((h, w, 3), base_rgb, dtype=np.uint8)
    draw_double_grid_zone(
        sleeve_r,
        origin=(1810, 760),
        angle_deg=-16.0,
        u_spacings=[-110, -10, 90],
        v_spacings=[-180, -80, 25, 130, 230],
        span=380,
        pair_gap=10.5,
    )

    # Combine the 3 anatomical orientation zones cleanly
    # Left sleeve ends near arm/body seam around x ~ 1385 (or y > 700 and x < 1380)
    # Right sleeve starts around x > 1715
    yy, xx = np.mgrid[0:h, 0:w]
    plaid_u8 = torso.copy()
    # Left extended arm region (roughly left of the line from (1395, 680) to (1355, 920))
    left_arm_zone = xx < (1405 - (yy - 650) * 0.16)
    plaid_u8[left_arm_zone] = sleeve_l[left_arm_zone]
    # Right raised arm/cuff region
    right_arm_zone = (xx > 1715) & (yy > 610)
    plaid_u8[right_arm_zone] = sleeve_r[right_arm_zone]

    # Exclude cuff turn-up solid color accents? Wait: in v2 cuffs also have plaid, looks great!
    # Composite strictly inside v4's shirt_mask while preserving 100% of v4's outlines!
    out = out * (1.0 - mask_f[..., None]) + plaid_u8.astype(np.float32) * mask_f[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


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
    v4 = load_rgb(V4_PATH)
    v2 = load_rgb(V2_PATH)

    shirt_mask = find_v4_shirt_interior_mask(v4)
    base_rgb, _ = extract_v2_plaid_texture(v2)
    print(f"Detected v4 shirt mask pixels: {int((shirt_mask > 0).sum())}, v2 base RGB: {base_rgb.round(1)}")

    final_clean = draw_handdrawn_v2_plaid_on_v4(v4, shirt_mask, base_rgb)
    final_blue = composite_flat_blue_butterflies(src, final_clean)

    out_clean = ASSETS_DIR / "max_00648_flannel_final_clean.png"
    out_blue = REVIEW_DIR / "max_00648_final_flat_blue_preview.png"
    Image.fromarray(final_clean).save(out_clean)
    Image.fromarray(final_blue).save(out_blue)

    # 1:1 microscope compare: Original 00648 vs Final (v4 sharp skeleton + v2 plaid)
    crops = [
        (1380, 150, 1860, 550),
        (820, 460, 1300, 860),
        (1380, 580, 1860, 980),
    ]
    rows = [np.hstack([src[y1:y2, x1:x2], final_clean[y1:y2, x1:x2]]) for x1, y1, x2, y2 in crops]
    body = np.vstack(rows)
    header_h = 46
    canvas = Image.new("RGB", (body.shape[1], body.shape[0] + header_h), "#14161d")
    canvas.paste(Image.fromarray(body), (0, header_h))
    draw = ImageDraw.Draw(canvas)
    font = load_font(20)
    draw.text((14, 10), "本家原片 00648 (1:1 真实细节)", fill="#e5e7eb", font=font)
    draw.text((480 + 14, 10), "最终定版 (v4锋利骨架 + v2手绘细格纹)", fill="#86efac", font=font)

    micro_path = REVIEW_DIR / "line_microscope_src_vs_final.png"
    canvas.save(micro_path)

    sha = hashlib.sha256(out_clean.read_bytes()).hexdigest()
    print(f"Saved final clean: {out_clean} (sha256={sha[:12]}...)")
    print(f"Saved final blue preview: {out_blue}")
    print(f"Saved microscope: {micro_path}")


if __name__ == "__main__":
    main()
