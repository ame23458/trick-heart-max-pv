"""Composite and encode COMPLETE Phase 3 (frames 787..1401, 32.79s-58.38s, 25.58s, 614 frames):
Back casual Max -> Starry eyes TRUE A/B -> Mini fawn full sequence + blink -> Polaroid Ace of Hearts
-> Smile -> Big Grin -> Thinking 1158 -> Starry Fists 1188 -> Bubble 1209 -> Confident Hip 1224
-> Pigeon Trick 1260 -> Dual Polygons 1319 (staggered pop-in matching source!).
All assets unified through color_unify.py (canonical burgundy + constant character palette).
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
POLISH_ASSETS = PROJECT_ROOT / "assets" / "polish"
V2_ASSETS = PROJECT_ROOT / "assets" / "v2_polish"
STRESS_ASSETS = PROJECT_ROOT / "assets" / "stress-test"
OUT_FRAMES = PROJECT_ROOT / "frames" / "phase3-full"
REVIEW_DIR = PROJECT_ROOT / "review" / "phases"
FFMPEG = Path(r"F:\ai-pv\tools\ffmpeg\ffmpeg.exe")

W, H = 1920, 1080
FPS = 24
START_FRAME = 787
END_FRAME = 1401  # 614 frames = 25.58s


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


def banner_box_mask(src: np.ndarray, boxes: list[tuple[int, int, int, int]]) -> np.ndarray:
    zone = np.zeros((H, W), dtype=bool)
    for x0, y0, x1, y1 in boxes:
        zone[y0:y1, x0:x1] = True
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    peach = zone & (r > 220) & (g > 175) & (g < 238) & (b > 115) & (b < 190)
    num, lbl, st, _ = cv2.connectedComponentsWithStats(peach.astype(np.uint8), 8)
    out = np.zeros((H, W), dtype=bool)
    for i in range(1, num):
        if st[i, cv2.CC_STAT_AREA] > 12000:
            x, y, w, h, _ = st[i]
            out[max(0, y - 4):min(H, y + h + 8), max(0, x - 4):min(W, x + w + 8)] = True
    return out


def zoom_pan(im: np.ndarray, scale: float = 1.0, dx: float = 0.0, dy: float = 0.0, border_rgb: np.ndarray | None = None) -> np.ndarray:
    cx, cy = W * 0.5, H * 0.5
    m = np.float32([[scale, 0.0, cx * (1.0 - scale) + dx], [0.0, scale, cy * (1.0 - scale) + dy]])
    bv = tuple(int(c) for c in (border_rgb if border_rgb is not None else im[10, 10]))
    return cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=bv)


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


def paste_polygon_panel(src: np.ndarray, gen: np.ndarray, search_box: tuple[int, int, int, int], bg: np.ndarray) -> np.ndarray:
    """Detect cream polygon panel inside search_box on src and paste gen cleanly inside it (preserving original black polygon border)."""
    x0, y0, x1, y1 = search_box
    zone = np.zeros((H, W), dtype=np.uint8)
    zone[y0:y1, x0:x1] = 255
    nonbg = ((np.max(np.abs(src.astype(np.int16) - bg.astype(np.int16)), axis=2) > 40) & (zone > 0)).astype(np.uint8) * 255
    cs, _ = cv2.findContours(nonbg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cs = [c for c in cs if cv2.contourArea(c) > 25000]
    if not cs:
        return src
    chosen = max(cs, key=cv2.contourArea)
    panel = np.zeros((H, W), dtype=np.uint8)
    cv2.drawContours(panel, [chosen], -1, 255, -1)
    inner = cv2.erode(panel, np.ones((7, 7), np.uint8)) > 0
    out = src.copy()
    out[inner] = gen[inner]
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

    def prep(
        path: Path,
        lock_hoodie: bool = False,
        lock_flannel: bool = True,
        lock_pink_tee: bool = False,
        lock_fawn: bool = False,
        unify_bg: bool = True,
    ) -> np.ndarray:
        im = unify_character_palette(
            read_rgb(path),
            lock_hair=True,
            lock_flannel=lock_flannel,
            lock_skin=True,
            lock_hoodie=lock_hoodie,
            lock_pink_tee=lock_pink_tee,
            lock_fawn=lock_fawn,
        )
        return unify_burgundy_bg(im, canonical_bg) if unify_bg else im

    a_0787 = prep(FULL_ASSETS / "max_0787.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    w_0798 = prep(POLISH_ASSETS / "anim_0798_wind.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    w_0804 = prep(POLISH_ASSETS / "anim_0804_wind.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    w_0810 = prep(POLISH_ASSETS / "anim_0810_wind.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_0850 = prep(POLISH_ASSETS / "fix_0850_fawn.png", lock_hoodie=False, lock_flannel=False, lock_fawn=True)
    a_0888 = prep(FULL_ASSETS / "max_0888.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    b_0888 = prep(FULL_ASSETS / "max_0888_b.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_0912 = prep(FULL_ASSETS / "max_0912.png", lock_hoodie=False, lock_flannel=True, lock_fawn=True)
    b_0912 = prep(V2_ASSETS / "v2_0912_b.png", lock_hoodie=False, lock_flannel=True, lock_fawn=True)
    a_0930 = prep(FULL_ASSETS / "max_0930.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, lock_fawn=True)
    a_0939 = prep(FULL_ASSETS / "max_0939.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, lock_fawn=True)
    a_0948 = prep(FULL_ASSETS / "max_0948.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, lock_fawn=True)
    a_0960 = prep(STRESS_ASSETS / "max_00960_casual_final_clean.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, lock_fawn=True)
    b_0960 = prep(POLISH_ASSETS / "fix_0960_b_fawn.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, lock_fawn=True)
    b_0960[635:, :] = a_0960[635:, :]
    a_0984 = prep(FULL_ASSETS / "max_0984.png", lock_hoodie=False, lock_flannel=False, lock_fawn=True)
    b_0984 = prep(V2_ASSETS / "v2_0984_b.png", lock_hoodie=False, lock_flannel=False, lock_fawn=True)
    a_1028_poke = prep(V2_ASSETS / "v2_1028_poke.png", lock_hoodie=False, lock_flannel=True, lock_fawn=True)
    a_1056 = prep(FULL_ASSETS / "max_1056.png", lock_hoodie=False, lock_flannel=True)
    h_1075 = prep(POLISH_ASSETS / "fix_1075_hand.png", lock_hoodie=False, lock_flannel=True)
    a_1085_nom = prep(V2_ASSETS / "v2_1085_nom.png", lock_hoodie=False, lock_flannel=True, lock_fawn=True)
    a_1099_peek = prep(V2_ASSETS / "v2_1099_peek.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, unify_bg=False)
    a_1104 = prep(FULL_ASSETS / "max_1104.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, unify_bg=False)
    a_1140 = prep(FULL_ASSETS / "max_1140.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, unify_bg=False)
    a_1158 = prep(FULL_ASSETS / "max_1158.png", lock_hoodie=False, lock_flannel=True, unify_bg=False)
    b_1158 = prep(V2_ASSETS / "v2_1158_b.png", lock_hoodie=False, lock_flannel=True, unify_bg=False)
    a_1188 = prep(FULL_ASSETS / "max_1188.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, unify_bg=False)
    b_1188 = prep(V2_ASSETS / "v2_1188_b.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, unify_bg=False)
    a_1209 = prep(FULL_ASSETS / "max_1209.png", lock_hoodie=False, lock_flannel=True, unify_bg=False)
    a_1224 = prep(FULL_ASSETS / "max_1224.png", lock_hoodie=False, lock_flannel=True, unify_bg=False)
    a_1236_chest = prep(V2_ASSETS / "v2_1236_chest.png", lock_hoodie=False, lock_flannel=True, unify_bg=False)
    a_1260 = prep(FULL_ASSETS / "max_1260.png", lock_hoodie=False, lock_flannel=True, unify_bg=False)
    a_1319 = prep(FULL_ASSETS / "max_1319.png", lock_hoodie=True, lock_flannel=True, lock_pink_tee=True, unify_bg=False)

    # Clean baked lyrics & static white dots cleanly (including dark drop-shadow outlines!)
    # 1. V3-#2: Lock body below y=455 (above pink tee collar!) to a_0787_clean so ONLY hair blows in wind with ZERO T-shirt seam!
    a_0787_clean = a_0787.copy()
    a_0787_clean[70:740, 1700:1870] = canonical_bg
    for wf_im in (w_0798, w_0804, w_0810):
        wf_im[455:, :] = a_0787_clean[455:, :]

    # V3-#3: Extract 100% SOLID chibi mini fawn sprite including cream tail AND white muzzle/mouth!
    r8, g8, b8 = a_0850.astype(np.int16).transpose(2, 0, 1)
    fawn_fur = (r8 > 142) & (r8 < 238) & (g8 > 85) & (g8 < 185) & (b8 > 40) & (b8 < 135) & ((r8 - b8) > 45)
    # Include both white tail tuft (x=760..940, y=560..770) AND white muzzle/mouth (x=1080..1400, y=120..360)
    tail_white = (r8 > 215) & (g8 > 205) & (b8 > 190)
    tail_white[:, :760] = False
    tail_white[:, 950:] = False
    tail_white[:550, :] = False
    tail_white[780:, :] = False
    muzzle_white = (r8 > 215) & (g8 > 205) & (b8 > 190)
    muzzle_white[:, :1080] = False
    muzzle_white[:, 1420:] = False
    muzzle_white[:110, :] = False
    muzzle_white[380:, :] = False
    fawn_core = (fawn_fur | tail_white | muzzle_white)
    fawn_core[:, :560] = False
    fawn_core[:, 1560:] = False
    fc = cv2.morphologyEx(fawn_core.astype(np.uint8) * 255, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (35, 35)))
    cs_f, _ = cv2.findContours(fc, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    fawn_mask = np.zeros((H, W), dtype=np.uint8)
    if cs_f:
        cv2.drawContours(fawn_mask, [max(cs_f, key=cv2.contourArea)], -1, 255, -1)
    fawn_mask = cv2.dilate(fawn_mask, np.ones((7, 7), np.uint8)) > 0

    # 2. a_0888 & b_0888: ONLY erase white dots strictly surrounded by >65% burgundy bg (NEVER clip hoodie collar!)
    def clean_0888(im: np.ndarray) -> np.ndarray:
        out = im.copy()
        r, g, b = out.astype(np.int16).transpose(2, 0, 1)
        is_burg = np.max(np.abs(out.astype(np.int16) - canonical_bg.astype(np.int16)), axis=2) < 35
        white = ((r > 230) & (g > 230) & (b > 230)).astype(np.uint8)
        num, lbl, stats, _ = cv2.connectedComponentsWithStats(white, 8)
        for i in range(1, num):
            x, y, w, h, area = stats[i]
            in_eyes = (760 <= x <= 1520) and (240 <= y <= 570)
            if (not in_eyes) and area < 5000:
                comp = (lbl == i).astype(np.uint8)
                ring = (cv2.dilate(comp, np.ones((15, 15), np.uint8)) > 0) & (comp == 0)
                if ring.any() and (is_burg[ring].mean() > 0.65):
                    dot = cv2.dilate(comp, np.ones((7, 7), np.uint8)) > 0
                    out[dot] = canonical_bg
        # Clean top lyric `カードの魔法で` + dark shadow outline in left burgundy sky (x=0..560, y=0..220)
        out[0:220, 0:560] = canonical_bg
        lm = gold_lyrics_mask(out, [(540, 0, 1300, 220)])
        lm_wide = cv2.dilate(lm.astype(np.uint8) * 255, np.ones((9, 9), np.uint8)) > 0
        hair_rgb = np.array([154, 97, 73], dtype=np.uint8)
        roi_bg = (r > 90) & (r < 185) & (g > 25) & (g < 85) & (b > 25) & (b < 85)
        out[lm_wide & (~roi_bg)] = hair_rgb
        out[lm_wide & roi_bg] = canonical_bg
        return out

    a_0888 = clean_0888(a_0888)
    b_0888 = clean_0888(b_0888)
    # V3-#4: Unify b_0888 lower neck/clavicle shadow with a_0888's full flat pink shadow (ZERO A/B neck flicker!)
    neck_ref = a_0888[860:950, 1080:1180].reshape(-1, 3)
    rn_r, gn_r, bn_r = neck_ref[:, 0].astype(int), neck_ref[:, 1].astype(int), neck_ref[:, 2].astype(int)
    pink_sh = neck_ref[(rn_r > 220) & (gn_r > 110) & (gn_r < 190) & (bn_r > 130) & (bn_r < 205)]
    neck_pink_rgb = np.median(pink_sh, axis=0).astype(np.uint8) if len(pink_sh) else np.array([251, 148, 168], dtype=np.uint8)
    rb8, gb8, bb8 = b_0888.astype(np.int16).transpose(2, 0, 1)
    neck_box = np.zeros((H, W), dtype=bool)
    neck_box[840:1080, 910:1360] = True
    b_pale_neck = neck_box & (rb8 > 230) & (gb8 > 195) & (bb8 > 190) & ((rb8 - gb8) < 42)
    b_0888[b_pale_neck] = neck_pink_rgb

    # 3. a_0912: clean baked top & bottom lyrics + remove 3 stray static pink dots in burgundy bg!
    lm912 = cv2.dilate(gold_lyrics_mask(a_0912, [(0, 0, 1250, 200), (1100, 860, W, H)]).astype(np.uint8) * 255, np.ones((9, 9), np.uint8)) > 0
    a_0912[lm912] = canonical_bg
    nonbg912 = (np.max(np.abs(a_0912.astype(np.int16) - canonical_bg.astype(np.int16)), axis=2) > 22).astype(np.uint8)
    n912, l912, st912, _ = cv2.connectedComponentsWithStats(nonbg912, 8)
    for i in range(1, n912):
        x, y, w, h, area = st912[i]
        if area < 4500 and (x < 380 or x > 1420):
            a_0912[cv2.dilate((l912 == i).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0] = canonical_bg

    # 4. a_0984: erase stray yellow vertical lyric strips on left half (x=0..820)
    a_0984[:, 0:820] = canonical_bg

    # 5. a_1056: erase baked lyrics
    a_1056[830:1080, 1140:1920] = canonical_bg
    a_1056[0:215, 0:1150] = canonical_bg

    # Precompute burgundy-unified inner canvases for bordered frames
    def norm_interior_bg(im: np.ndarray) -> np.ndarray:
        out = im.copy()
        r, g, b = out.astype(np.int16).transpose(2, 0, 1)
        is_burg = ((r > 90) & (r < 185) & (g > 25) & (g < 85) & (b > 25) & (b < 85) & (r - g > 55) & (np.abs(g - b) < 25)).astype(np.uint8)
        num, lbl, stats, _ = cv2.connectedComponentsWithStats(is_burg, 8)
        for i in range(1, num):
            if stats[i, cv2.CC_STAT_AREA] > 15000:
                out[lbl == i] = canonical_bg
        return out

    a_1099_peek = norm_interior_bg(a_1099_peek)
    a_1104 = norm_interior_bg(a_1104)
    a_1140 = norm_interior_bg(a_1140)
    a_1158 = norm_interior_bg(a_1158)
    b_1158 = norm_interior_bg(b_1158)
    a_1188 = norm_interior_bg(a_1188)
    b_1188 = norm_interior_bg(b_1188)
    a_1209 = norm_interior_bg(a_1209)
    a_1224 = norm_interior_bg(a_1224)
    a_1236_chest = norm_interior_bg(a_1236_chest)
    a_1260 = norm_interior_bg(a_1260)
    a_1319 = norm_interior_bg(a_1319)

    a_1260_no_pigeon = a_1260.copy()
    a_1260_no_pigeon[40:540, 1410:1890] = canonical_bg
    wind_cycle = [a_0787_clean, w_0798, w_0804, w_0810]

    # S19 live hat-pop trajectory offsets (matching source rabbit pop-out frames 849..861)
    fawn_traj = {
        849: (0, 20), 850: (0, 10), 851: (0, 0), 852: (15, -20),
        853: (90, -140), 854: (165, -255), 855: (250, -370), 856: (335, -490),
        857: (420, -610), 858: (490, -710), 859: (545, -790), 860: (590, -845), 861: (640, -920),
    }

    font = load_font(22)
    total = END_FRAME - START_FRAME
    print(f"Rendering COMPLETE Phase 3 ({total} frames, {START_FRAME}..{END_FRAME-1}, 25.58s)...", flush=True)

    for idx, n in enumerate(range(START_FRAME, END_FRAME)):
        src = read_rgb(SRC_FRAMES / f"{n:05d}.png")
        if n < 849:
            # S18 4-frame wind-blown hair loop (body y>=515 strictly locked to a_0787_clean, ZERO artificial zoom!)
            out = (wind_cycle[((n - 792) // 6) % 4] if n >= 792 else a_0787_clean).copy()
            lm = gold_lyrics_mask(src, [(1340, 40, 1900, 820)])
            out[lm] = src[lm]
        elif n < 862:
            # V3-#3: S19 Chibi mini fawn popping smoothly out of the live magic hat & flying out top-right!
            if n <= 852:
                # 849..852: Use native pristine fix_0850_fawn directly (ZERO clipped smoke edge, 100% intact muzzle & hat!)
                out = a_0850.copy()
                lm = gold_lyrics_mask(src, [(0, 680, 260, H)])
                out[lm] = src[lm]
            else:
                out = src.copy()
                rs, gs, bs = src.astype(np.int16).transpose(2, 0, 1)
                src_bg = sample_src_burgundy(src)
                rab_white = (rs > 235) & (gs > 235) & (bs > 235)
                rab_red_pink = ((rs > 175) & (gs < 185) & (bs < 195) & ((rs - gs) > 42) & (np.abs(rs - 143) + np.abs(gs - 55) + np.abs(bs - 55) > 55))
                rab_red_pink[680:, :] = False
                rab_cand = rab_white | rab_red_pink
                rab_cand[900:, :] = False
                rab_cand[:, :400] = False
                num_r, lbl_r, st_r, _ = cv2.connectedComponentsWithStats(rab_cand.astype(np.uint8), 8)
                erase_rab = np.zeros((H, W), dtype=np.uint8)
                for i in range(1, num_r):
                    x, y, w, h, area = st_r[i]
                    if area > 12000 or (y < 520 and x > 700 and area > 250):
                        erase_rab[lbl_r == i] = 255
                erase_rab[rab_red_pink] = 255
                if erase_rab.any():
                    erase_rab = cv2.dilate(erase_rab, np.ones((19, 19), np.uint8)) > 0
                    out[erase_rab] = src_bg
                dx, dy = fawn_traj.get(n, (0, 0))
                m_aff = np.float32([[1.0, 0.0, float(dx)], [0.0, 1.0, float(dy)]])
                warped_fawn = cv2.warpAffine(a_0850, m_aff, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(int(c) for c in canonical_bg))
                warped_mask = cv2.warpAffine(fawn_mask.astype(np.uint8) * 255, m_aff, (W, H), flags=cv2.INTER_NEAREST) > 127
                out[warped_mask] = warped_fawn[warped_mask]
                lm = gold_lyrics_mask(src, [(0, 680, 260, H)])
                out[lm] = src[lm]
        elif n < 901:
            # TRUE A/B hand-redrawn boiling linework every 6 frames!
            use_b = ((n - 862) // 6) % 2 == 1
            out = (b_0888 if use_b else a_0888).copy()
            lm = gold_lyrics_mask(src, [(0, 0, 1750, 210)])
            out[lm] = src[lm]
            sp = white_sparkles_mask(src)
            out[sp] = src[sp]
        elif n < 930:
            # TRUE A/B boiling-line Flannel Max holding mini fawn!
            use_b = ((n - 901) // 6) % 2 == 1
            out = (b_0912 if use_b else a_0912).copy()
            lm = gold_lyrics_mask(src, [(0, 0, 1250, 200), (1100, 860, W, H)])
            out[lm] = src[lm]
        elif n < 939:
            out = a_0930.copy()
        elif n < 948:
            out = a_0939.copy()
        elif n < 958:
            out = a_0948.copy()
        elif n < 982:
            out = (b_0960 if 964 <= n < 975 else a_0960).copy()
            bm = banner_box_mask(src, [(0, 0, 620, H)])
            out[bm] = src[bm]
        elif n < 1036:
            if n < 1020:
                # TRUE A/B sleepy mini fawn close-up every 6 frames + exact original lyric strips!
                use_b = ((n - 982) // 6) % 2 == 1
                out = (b_0984 if use_b else a_0984).copy()
            else:
                # 1020..1035: Native bare hand poking head-top mini fawn with magic wand!
                out = a_1028_poke.copy()
            bm = banner_box_mask(src, [(0, 0, 620, H)])
            out[bm] = src[bm]
            lm = gold_lyrics_mask(src, [(0, 0, 1250, 210)])
            out[lm] = src[lm]
        elif n < 1065:
            out = a_1056.copy()
            lm = gold_lyrics_mask(src, [(0, 0, 1250, 210), (1050, 840, W, H)])
            out[lm] = src[lm]
        elif n < 1078:
            # V3-#6: S22 card-flip puff: burst white smoke ring ONLY on 1065..1072; on 1073..1077 ONLY small white sparks (NEVER touch bare fingers!)
            out = h_1075.copy()
            rs, gs, bs = src.astype(np.int16).transpose(2, 0, 1)
            if n <= 1072:
                smoke_raw = (rs > 224) & (gs > 224) & (bs > 224) & (np.abs(rs - bs) < 12)
                smoke_raw[775:, :] = False
                smoke_mask = cv2.dilate(smoke_raw.astype(np.uint8) * 255, np.ones((7, 7), np.uint8)) > 0
                out[smoke_mask] = src[smoke_mask]
            else:
                sp = white_sparkles_mask(src)
                # Exclude hand region so gloved fingers never leak in
                sp[520:H, 460:1220] = False
                out[sp] = src[sp]
            lm = gold_lyrics_mask(src, [(0, 0, 1250, 220), (1050, 830, W, H)])
            out[lm] = src[lm]
        elif n < 1091:
            # S22 mini fawn swooping down from top-right to snatch the orange card from Max's bare hand!
            out = a_1085_nom.copy()
            lm = gold_lyrics_mask(src, [(0, 0, 1250, 220), (1050, 830, W, H)])
            out[lm] = src[lm]
        elif n < 1095:
            out = src.copy()
            inner = frame_inner_mask(src)
            out[inner] = a_0787_clean[inner]
        elif n < 1130:
            # S23: 1095..1102 curious leaning-in peek (v2_1099_peek) -> 1103..1121 smile (a_1104) -> 1122..1129 big grin (a_1140), ZERO fake zoom!
            out = src.copy()
            inner = frame_inner_mask(src)
            if n < 1103:
                base = a_1099_peek
            elif n < 1122:
                base = a_1104
            else:
                base = a_1140
            out[inner] = base[inner]
        elif n < 1154:
            out = src.copy()
            inner = frame_inner_mask(src)
            out[inner] = a_1140[inner]
        elif n < 1174:
            # S25: TRUE A/B Flannel Max tapping cheek (ZERO fake zoom!)
            out = src.copy()
            inner = frame_inner_mask(src)
            use_b = ((n - 1154) // 6) % 2 == 1
            out[inner] = (b_1158 if use_b else a_1158)[inner]
        elif n < 1208:
            # S26: TRUE A/B Casual Max star-eyes clenched fists (ZERO fake zoom!)
            out = src.copy()
            inner = frame_inner_mask(src)
            use_b = ((n - 1174) // 6) % 2 == 1
            out[inner] = (b_1188 if use_b else a_1188)[inner]
        elif n < 1224:
            # V3-#7: S27 1:1 authentic hexagon speech-bubble elastic pop-in (1208 empty -> 1209 0.96 -> 1210 1.085 overshoot -> 1211..1223 1.00!)
            out = src.copy()
            inner = frame_inner_mask(src)
            if n == 1208:
                out[inner] = canonical_bg
            elif n == 1209:
                out[inner] = zoom_pan(a_1209, scale=0.955, border_rgb=canonical_bg)[inner]
            elif n == 1210:
                out[inner] = zoom_pan(a_1209, scale=1.085, border_rgb=canonical_bg)[inner]
            else:
                out[inner] = a_1209[inner]
        elif n < 1244:
            # S28: 1224..1231 hands on hip (a_1224) -> 1232..1243 confident closed-eye hand on chest (v2_1236_chest), ZERO fake zoom!
            out = src.copy()
            inner = frame_inner_mask(src)
            out[inner] = (a_1224 if n < 1232 else a_1236_chest)[inner]
        elif n < 1281:
            # S29 Pigeon trick (ZERO fake zoom!)
            out = src.copy()
            inner = frame_inner_mask(src)
            out[inner] = a_1260_no_pigeon[inner]
            p_src = src[40:540, 1410:1890]
            p_nonbg = np.max(np.abs(p_src.astype(np.int16) - canonical_bg.astype(np.int16)), axis=2) > 28
            out[40:540, 1410:1890][p_nonbg] = p_src[p_nonbg]
        elif n < 1308:
            out = src.copy()
        elif n < 1328:
            # Dual polygonal comic panels (1308..1327): right flannel panel pops in first (1308..1317), left casual panel joins at 1318!
            out = paste_polygon_panel(src, a_1319, (990, 130, 1875, 1025), canonical_bg)
            if n >= 1318:
                out = paste_polygon_panel(out, a_1319, (60, 50, 945, 1020), canonical_bg)
        else:
            # 1328..1400 transition pass
            out = src.copy()

        Image.fromarray(out).save(OUT_FRAMES / f"{idx:05d}.png")

        cmp = Image.new("RGB", (1920, 580), "#14161d")
        cmp.paste(Image.fromarray(src).resize((960, 540), Image.Resampling.LANCZOS), (0, 40))
        cmp.paste(Image.fromarray(out).resize((960, 540), Image.Resampling.LANCZOS), (960, 40))
        d = ImageDraw.Draw(cmp)
        d.text((14, 7), f"本家原片  Frame {n:04d} ({n/FPS:.2f}s)", fill="#e5e7eb", font=font)
        d.text((974, 7), f"麦克斯《魔术之心》Phase 3 完整版 (33s-58s)  Frame {n:04d}", fill="#86efac", font=font)
        cmp.save(cmp_dir / f"{idx:05d}.png")

        if (idx + 1) % 150 == 0 or idx + 1 == total:
            print(f"  rendered {idx + 1}/{total}", flush=True)

    ss = START_FRAME / FPS
    dur = total / FPS
    out_mp4 = REVIEW_DIR / "max_phase3_033_058s_1080p.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(OUT_FRAMES / "%05d.png"),
        "-ss", f"{ss:.6f}", "-t", f"{dur:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(out_mp4),
    ], check=True)

    cmp_mp4 = REVIEW_DIR / "compare_phase3_033_058s_side_by_side.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(cmp_dir / "%05d.png"),
        "-ss", f"{ss:.6f}", "-t", f"{dur:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(cmp_mp4),
    ], check=True)

    print(f"DONE COMPLETE Phase 3! Main: {out_mp4}")
    print(f"DONE COMPLETE Phase 3 Compare: {cmp_mp4}")


if __name__ == "__main__":
    main()
