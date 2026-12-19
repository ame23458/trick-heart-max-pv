"""Zero-cost deterministic color harmonization module:
1) Locks exterior burgundy background & cream portrait paper to canonical source RGB.
2) Locks Max Caulfield's flat character palette (brown hair, brick-red flannel, charcoal tee, light-gray hoodie, dusty-pink tee, skin)
   using smooth masked color-offset shifting so A/B boiling-line pairs and shot cuts NEVER flicker in color while keeping 1.5-2px ink lines razor-sharp!
"""
from __future__ import annotations

import cv2
import numpy as np

# Canonical locked Max Caulfield flat palette (sampled from approved masters 00648 & 00960)
CANONICAL_PALETTE = {
    "hair": np.array([154.0, 97.0, 73.0], dtype=np.float32),
    "flannel": np.array([195.0, 72.0, 78.0], dtype=np.float32),
    "charcoal": np.array([66.0, 66.0, 67.0], dtype=np.float32),
    "hoodie": np.array([188.0, 188.0, 192.0], dtype=np.float32),
    "pink_tee": np.array([251.0, 191.0, 198.0], dtype=np.float32),
    "jeans": np.array([76.0, 112.0, 149.0], dtype=np.float32),
    "fawn": np.array([206.0, 127.0, 71.0], dtype=np.float32),
    "skin": np.array([254.0, 223.0, 217.0], dtype=np.float32),
}


def sample_src_burgundy(src: np.ndarray) -> np.ndarray:
    """Sample exact canonical Trick Heart burgundy background color from safe corners of source frame."""
    h, w, _ = src.shape
    patches = [
        src[10:60, 10:60].reshape(-1, 3),
        src[h - 60 : h - 10, w - 60 : w - 10].reshape(-1, 3),
        src[10:60, w - 60 : w - 10].reshape(-1, 3),
        src[h - 60 : h - 10, 10:60].reshape(-1, 3),
    ]
    all_px = np.vstack(patches)
    r, g, b = all_px[:, 0].astype(np.int16), all_px[:, 1].astype(np.int16), all_px[:, 2].astype(np.int16)
    burg = all_px[(r > 95) & (r < 165) & (r - g > 40) & (r - b > 40)]
    if len(burg) > 100:
        return np.median(burg, axis=0).astype(np.uint8)
    return np.array([143, 55, 55], dtype=np.uint8)


def get_exterior_burgundy_mask(gen: np.ndarray, tol: int = 30) -> np.ndarray:
    """Return uint8 (0/255) mask of exterior border-connected burgundy background, strictly stopping at dark ink outlines."""
    h, w, _ = gen.shape
    gen_bg = sample_src_burgundy(gen)
    dist = np.max(np.abs(gen.astype(np.int16) - gen_bg.astype(np.int16)), axis=2)
    gray = cv2.cvtColor(gen, cv2.COLOR_RGB2GRAY)

    passable = ((dist <= tol) & (gray > 56)).astype(np.uint8)
    ff = np.zeros((h + 2, w + 2), dtype=np.uint8)
    seeds: list[tuple[int, int]] = []
    for x in range(4, w - 4, 48):
        seeds.append((x, 4))
        seeds.append((x, h - 5))
    for y in range(4, h - 4, 48):
        seeds.append((4, y))
        seeds.append((w - 5, y))
    for sx, sy in seeds:
        if passable[sy, sx] == 1:
            cv2.floodFill(passable, ff, (sx, sy), 2)

    bg_mask = (passable == 2).astype(np.uint8) * 255
    r = gen[:, :, 0].astype(np.int16)
    g = gen[:, :, 1].astype(np.int16)
    b = gen[:, :, 2].astype(np.int16)
    strict_bg_hole = ((dist <= 10) & (r < 152) & (g < 72) & (b < 72) & (gray > 56)).astype(np.uint8) * 255
    num, lbl, stats, _ = cv2.connectedComponentsWithStats(strict_bg_hole, 8)
    for i in range(1, num):
        if stats[i, cv2.CC_STAT_AREA] >= 600:
            bg_mask[lbl == i] = 255
    return bg_mask


def unify_burgundy_bg(gen: np.ndarray, target_bg: np.ndarray, tol: int = 30) -> np.ndarray:
    bg_mask = get_exterior_burgundy_mask(gen, tol=tol)
    if not bg_mask.any():
        return gen
    alpha = cv2.GaussianBlur(bg_mask.astype(np.float32) / 255.0, (3, 3), 0.45)[..., None]
    out = gen.astype(np.float32) * (1.0 - alpha) + target_bg.astype(np.float32) * alpha
    return np.clip(out, 0, 255).astype(np.uint8)


def unify_cream_paper(gen: np.ndarray, src: np.ndarray) -> np.ndarray:
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    src_cream = (r > 218) & (g > 205) & (b > 175) & (np.abs(r - g) < 18) & (g > b + 6)
    if src_cream.sum() < 500:
        return gen
    target_paper = np.median(src[src_cream], axis=0).astype(np.float32)

    gr, gg, gb = gen.astype(np.int16).transpose(2, 0, 1)
    gen_cream = ((gr > 215) & (gg > 200) & (gb > 170) & (np.abs(gr - gg) < 22) & (gg > gb + 4)).astype(np.uint8) * 255
    num, lbl, stats, _ = cv2.connectedComponentsWithStats(gen_cream, 8)
    paper_mask = np.zeros_like(gen_cream)
    for i in range(1, num):
        if stats[i, cv2.CC_STAT_AREA] >= 2000:
            paper_mask[lbl == i] = 255
    if not paper_mask.any():
        return gen

    alpha = cv2.GaussianBlur(paper_mask.astype(np.float32) / 255.0, (3, 3), 0.45)[..., None]
    out = gen.astype(np.float32) * (1.0 - alpha) + target_paper * alpha
    return np.clip(out, 0, 255).astype(np.uint8)


def unify_character_palette(
    gen: np.ndarray,
    exclude_bg_mask: np.ndarray | None = None,
    lock_hair: bool = True,
    lock_flannel: bool = True,
    lock_skin: bool = True,
    lock_hoodie: bool = False,
    lock_pink_tee: bool = False,
    lock_jeans: bool = False,
    lock_fawn: bool = False,
    lock_hair_wide: bool = False,
) -> np.ndarray:
    """
    Smoothly shifts Max Caulfield's flat color regions (brown hair, brick-red flannel + its dark plaid lines,
    skin, optional hoodie) to the EXACT canonical palette RGBs so A/B frame pairs and cross-shot cuts have
    ZERO color flicker while preserving razor-sharp black ink lines and natural plaid lines!
    """
    out = gen.astype(np.float32).copy()
    r = gen[:, :, 0].astype(np.int16)
    g = gen[:, :, 1].astype(np.int16)
    b = gen[:, :, 2].astype(np.int16)
    gray = cv2.cvtColor(gen, cv2.COLOR_RGB2GRAY)

    # Never shift exterior burgundy background or pure black ink outlines (gray < 48)
    if exclude_bg_mask is None:
        exclude_bg_mask = get_exterior_burgundy_mask(gen, tol=28)
    fg_allowed = (exclude_bg_mask == 0) & (gray >= 48)

    def apply_smooth_shift(core_mask: np.ndarray, apply_mask: np.ndarray, target_rgb: np.ndarray, max_shift: float = 40.0) -> None:
        if core_mask.sum() < 400:
            return
        cur_med = np.median(gen[core_mask], axis=0).astype(np.float32)
        delta = np.clip(target_rgb - cur_med, -max_shift, max_shift)
        if np.max(np.abs(delta)) < 1.2:
            return
        # Soft anti-aliased mask strictly excluding pure black lines
        m_u8 = (apply_mask & fg_allowed).astype(np.uint8) * 255
        # Remove tiny isolated noise blobs (< 80px)
        num, lbl, stats, _ = cv2.connectedComponentsWithStats(m_u8, 8)
        clean = np.zeros_like(m_u8)
        for i in range(1, num):
            if stats[i, cv2.CC_STAT_AREA] >= 80:
                clean[lbl == i] = 255
        if not clean.any():
            return
        w = cv2.GaussianBlur(clean.astype(np.float32) / 255.0, (3, 3), 0.6)
        # Taper smoothly to 0 on dark ink pixels (gray 45..70) so ink remains stark jet-black
        ink_protect = np.clip((gray.astype(np.float32) - 44.0) / 26.0, 0.0, 1.0)
        w = (w * ink_protect)[..., None]
        out[:] = np.clip(out + w * delta[None, None, :], 0.0, 255.0)

    # 1. Max's flat medium-brown hair: warm brown (R > G > B, R-G in [25, 78], G-B in [12, 45], R in [105, 185])
    # Strictly excludes burgundy bg (which has G ~= B) and brick-red flannel (which has G ~= B and R-G > 85) and mini fawn (higher saturation G>110, R>190)!
    if lock_hair:
        if lock_hair_wide:
            hair_core = fg_allowed & (r > 95) & (r < 192) & (g > 55) & (g < 135) & (b > 35) & (b < 105) & ((r - g) > 22) & ((r - g) < 92) & ((g - b) > 6) & ((g - b) < 50)
            hair_apply = fg_allowed & (r > 88) & (r < 200) & (g > 48) & (g < 142) & (b > 30) & (b < 112) & ((r - g) > 18) & ((r - g) < 96) & ((g - b) > 4) & ((g - b) < 54)
            apply_smooth_shift(hair_core, hair_apply, CANONICAL_PALETTE["hair"], max_shift=48.0)
        else:
            hair_core = fg_allowed & (r > 105) & (r < 182) & (g > 65) & (g < 125) & (b > 42) & (b < 96) & ((r - g) > 28) & ((r - g) < 78) & ((g - b) > 12) & ((g - b) < 42)
            hair_apply = fg_allowed & (r > 95) & (r < 190) & (g > 58) & (g < 132) & (b > 35) & (b < 105) & ((r - g) > 22) & ((r - g) < 84) & ((g - b) > 8) & ((g - b) < 48)
            apply_smooth_shift(hair_core, hair_apply, CANONICAL_PALETTE["hair"], max_shift=38.0)

    # 2. Brick-red flannel shirt (R >> G, G ~= B, inside character foreground only!)
    # Core measures the bright flat brick-red base; apply_mask also includes the thin dark-red plaid lines inside the shirt so plaid shifts harmoniously!
    if lock_flannel:
        flannel_core = fg_allowed & (r > 162) & (r < 238) & (g > 42) & (g < 110) & (b > 42) & (b < 112) & ((r - g) > 82) & (np.abs(g - b) < 28)
        if flannel_core.sum() >= 600:
            # Dilate core slightly to catch thin dark-red plaid grid lines strictly surrounded by flannel fabric!
            flannel_zone = cv2.dilate(flannel_core.astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)), iterations=1) > 0
            flannel_apply = fg_allowed & flannel_zone & (r > 85) & ((r - g) > 35) & (g < 125) & (b < 125)
            apply_smooth_shift(flannel_core, flannel_apply, CANONICAL_PALETTE["flannel"], max_shift=30.0)

    # 3. Skin tone (soft fair warm peach, strictly excludes cream paper where G > B + 12 and white eyes where R~G~B > 240)
    if lock_skin:
        skin_core = fg_allowed & (r > 232) & (g > 205) & (g < 240) & (b > 195) & (b < 235) & ((r - g) >= 12) & ((r - g) <= 40) & (np.abs(g - b) < 16)
        apply_smooth_shift(skin_core, skin_core, CANONICAL_PALETTE["skin"], max_shift=16.0)

    # 4. Light-gray casual hoodie (optional, neutral light gray R~G~B in [165, 212])
    if lock_hoodie:
        hoodie_core = fg_allowed & (r > 165) & (r < 212) & (g > 165) & (g < 212) & (b > 165) & (b < 218) & (np.abs(r - g) < 12) & (np.abs(g - b) < 14)
        apply_smooth_shift(hoodie_core, hoodie_core, CANONICAL_PALETTE["hoodie"], max_shift=20.0)

    # 5. Pale pink casual T-shirt (excludes skin where R-G<=40 & G>=B, catches rosy pink where R-G>=35 and B>=G-4)
    if lock_pink_tee:
        pink_core = fg_allowed & (r > 210) & (g > 145) & (g < 212) & (b > 155) & (b < 222) & ((r - g) > 35) & ((r - g) < 95) & (b >= g - 4)
        apply_smooth_shift(pink_core, pink_core, CANONICAL_PALETTE["pink_tee"], max_shift=26.0)

    # 6. Casual blue jeans (B > G > R, distinct slate denim blue, excludes pure flat bright blue morpho/card)
    if lock_jeans:
        jeans_core = fg_allowed & (r > 40) & (r < 118) & (g > 72) & (g < 152) & (b > 105) & (b < 195) & ((b - r) > 30) & ((b - g) > 12)
        apply_smooth_shift(jeans_core, jeans_core, CANONICAL_PALETTE["jeans"], max_shift=28.0)

    # 7. Mini fawn warm caramel fur (distinct golden-orange caramel R>165, G>102, R-G>35, G-B>25, strictly excludes brown hair R<165!)
    if lock_fawn:
        fawn_core = fg_allowed & (r > 165) & (r < 238) & (g > 102) & (g < 175) & (b > 48) & (b < 126) & ((r - g) > 35) & ((r - g) < 105) & ((g - b) > 25) & ((g - b) < 82)
        apply_smooth_shift(fawn_core, fawn_core, CANONICAL_PALETTE["fawn"], max_shift=36.0)

    return np.clip(out, 0, 255).astype(np.uint8)
