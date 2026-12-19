"""Composite and encode COMPLETE Phase 6 (frames 2785..3768, 116.04s-157.00s, 40.96s, 983 frames):
Dual Max sofa nap A/B -> Cinema strips (2952/2976) -> Hand letting go -> Single Max sofa nap A/B
-> Blue Morpho butterflies + Wake-up 3-frame blink (3321->3330->3338) -> Awake on sofa (3360)
-> Moving vertical frame (3408) -> Card smile (3516) -> Canvas sneakers step (3550) -> Hair tuck (3588)
-> Walking away (3640) -> Grand Finale running group shot A/B with leaping chibi mini fawn (3675)
-> Ending Polaroid Ace of Hearts charm & original title with flat Blue Morpho butterflies (3720)!
"""
from __future__ import annotations

import subprocess
from functools import lru_cache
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
OUT_FRAMES = PROJECT_ROOT / "frames" / "phase6-full"
REVIEW_DIR = PROJECT_ROOT / "review" / "phases"
FFMPEG = Path(r"F:\ai-pv\tools\ffmpeg\ffmpeg.exe")

W, H = 1920, 1080
FPS = 24
START_FRAME = 2785
END_FRAME = 3768  # 983 frames = 40.96s
BLUE_MORPHO = np.array([99, 197, 242], dtype=np.uint8)
MAX_HAIR = np.array([154, 97, 73], dtype=np.uint8)
MAX_HOODIE = np.array([176, 176, 184], dtype=np.uint8)
MAX_SKIN = np.array([254, 223, 217], dtype=np.uint8)


def read_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        if rgb.size != (W, H):
            rgb = rgb.resize((W, H), Image.Resampling.LANCZOS)
        return np.asarray(rgb, dtype=np.uint8)


@lru_cache(maxsize=64)
def src_frame(n: int) -> np.ndarray:
    return read_rgb(SRC_FRAMES / f"{n:05d}.png")


def gold_butterflies_mask(src: np.ndarray, exclude_boxes: list[tuple[int, int, int, int]]) -> np.ndarray:
    """Detect pure flat golden-cream butterflies (#FFD397) cleanly without hitting text or skin."""
    dist = np.max(np.abs(src.astype(np.int16) - np.array([255, 211, 151], dtype=np.int16)), axis=2)
    raw = (dist < 26).astype(np.uint8)
    for x0, y0, x1, y1 in exclude_boxes:
        raw[y0:y1, x0:x1] = 0
    num, lbl, stats, _ = cv2.connectedComponentsWithStats(raw, 8)
    mask = np.zeros((H, W), dtype=bool)
    for i in range(1, num):
        area = stats[i, cv2.CC_STAT_AREA]
        if 35 < area < 55000:
            mask |= (lbl == i)
    return mask


def gold_text_mask(src: np.ndarray, boxes: list[tuple[int, int, int, int]]) -> np.ndarray:
    zone = np.zeros((H, W), dtype=bool)
    for x0, y0, x1, y1 in boxes:
        zone[y0:y1, x0:x1] = True
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    gold = zone & (r > 195) & (g > 140) & (g < 245) & (b > 75) & (b < 200) & (r - g > 12) & (g - b > 18)
    return cv2.dilate(gold.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)) > 0


def static_lyric_layer(
    frame_nums: list[int],
    boxes: list[tuple[int, int, int, int]],
    thin_strokes_only: bool = False,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute temporal median of source frames to isolate 100% pure static lyrics
    with ZERO moving butterflies. When thin_strokes_only=True, strips thick solid yellow clothing
    blobs (socks/jackets) using morphological top-hat & area filtering while keeping crisp kanji strokes!"""
    stack = np.stack([src_frame(f) for f in frame_nums], axis=0)
    med = np.median(stack, axis=0).astype(np.uint8)
    if thin_strokes_only:
        zone = np.zeros((H, W), dtype=bool)
        for x0, y0, x1, y1 in boxes:
            zone[y0:y1, x0:x1] = True
        r, g, b = med.astype(np.int16).transpose(2, 0, 1)
        raw_gold = (zone & (r > 195) & (g > 140) & (g < 245) & (b > 75) & (b < 200) & (r - g > 12) & (g - b > 18)).astype(np.uint8) * 255
        # Remove thick solid blobs (thickness > 22px, e.g. yellow leg warmers & yellow jacket) via morphological opening!
        thick_blobs = cv2.morphologyEx(raw_gold, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
        thick_blobs = cv2.dilate(thick_blobs, np.ones((15, 15), np.uint8))
        thin_gold = (raw_gold > 0) & (thick_blobs == 0)
        # Keep only stroke-sized components (area < 4500)
        num, lbl, st, _ = cv2.connectedComponentsWithStats(thin_gold.astype(np.uint8), 8)
        clean = np.zeros((H, W), dtype=np.uint8)
        for i in range(1, num):
            if 12 <= st[i, cv2.CC_STAT_AREA] < 4500:
                clean[lbl == i] = 255
        mask = cv2.dilate(clean, np.ones((5, 5), np.uint8)) > 0
    else:
        mask = gold_text_mask(med, boxes)
    return med, mask


def apply_butterflies_and_static_text(
    out: np.ndarray,
    src: np.ndarray,
    excl_char: list[tuple[int, int, int, int]],
    med_img: np.ndarray,
    text_mask: np.ndarray,
    per_frame_text_boxes: list[tuple[int, int, int, int]] | None = None,
) -> np.ndarray:
    """Turn ALL moving golden butterflies 100% flat Blue Morpho (#63C5F2), then overlay clean gold lyrics on top!"""
    bf = gold_butterflies_mask(src, excl_char)
    bf &= (~text_mask)
    out[bf] = BLUE_MORPHO
    if per_frame_text_boxes is not None:
        # Only copy lyric pixels that exist in BOTH current frame and static median (respects fade-in/fade-out timing!)
        cur_t = gold_text_mask(src, per_frame_text_boxes)
        active = text_mask & cur_t
        out[active] = med_img[active]
    else:
        out[text_mask] = med_img[text_mask]
    return out


def banner_box_mask(src: np.ndarray, boxes: list[tuple[int, int, int, int]]) -> np.ndarray:
    """Detect rectangular peach-yellow lyric card banners (like 3552/3600)."""
    zone = np.zeros((H, W), dtype=bool)
    for x0, y0, x1, y1 in boxes:
        zone[y0:y1, x0:x1] = True
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    peach = zone & (r > 225) & (g > 180) & (g < 235) & (b > 120) & (b < 185)
    num, lbl, st, _ = cv2.connectedComponentsWithStats(peach.astype(np.uint8), 8)
    out = np.zeros((H, W), dtype=bool)
    for i in range(1, num):
        if st[i, cv2.CC_STAT_AREA] > 20000:
            x, y, w, h, _ = st[i]
            out[max(0, y - 4):min(H, y + h + 10), max(0, x - 4):min(W, x + w + 10)] = True
    return out


def white_ripples_mask(src: np.ndarray) -> np.ndarray:
    """Detect animated hand-drawn white raindrop/ripple streaks in dark sofa scene (2785..2951)."""
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    bright = (r > 220) & (g > 220) & (b > 220)
    # Exclude sofa/dog/characters/nightstand core zone
    bright[340:1080, 480:1660] = False
    bright[740:1080, 0:740] = False
    return cv2.dilate(bright.astype(np.uint8) * 255, np.ones((3, 3), np.uint8)) > 0


def find_vertical_frame_box(src: np.ndarray) -> tuple[int, int, int, int] | None:
    """Track moving vertical portrait frame in shot 3397..3477 using ONLY the rigid hair/skin/cream interior
    (strictly excludes touching golden butterflies so height NEVER stretches!)."""
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    # Exclude burgundy bg AND exclude pure golden butterflies (#FFD397) so touching butterflies never fuse with the frame!
    is_bg = (np.abs(r - 143) <= 35) & (np.abs(g - 55) <= 35) & (np.abs(b - 55) <= 35)
    is_bf = (np.abs(r - 255) < 28) & (np.abs(g - 211) < 28) & (np.abs(b - 151) < 28)
    non_bg = (~is_bg) & (~is_bf)
    non_bg[:190, :1100] = False
    num, lbl, st, _ = cv2.connectedComponentsWithStats(non_bg.astype(np.uint8), 8)
    best = None
    best_area = 0
    for i in range(1, num):
        x, y, w, h, area = st[i]
        if area > 40000 and 250 < w < 620 and 420 < h < 780:
            if area > best_area:
                best_area = area
                best = (int(x), int(y), int(w), int(h))
    return best


def load_font(size: int = 22) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in [Path(r"C:\Windows\Fonts\msyh.ttc"), Path(r"C:\Windows\Fonts\arial.ttf")]:
        if p.is_file():
            try:
                return ImageFont.truetype(str(p), size)
            except OSError:
                continue
    return ImageFont.load_default()


def zoom_pan(im: np.ndarray, scale: float = 1.0, dx: float = 0.0, dy: float = 0.0, border_rgb: np.ndarray | None = None) -> np.ndarray:
    cx, cy = W * 0.5, H * 0.5
    m = np.float32([[scale, 0.0, cx * (1.0 - scale) + dx], [0.0, scale, cy * (1.0 - scale) + dy]])
    bv = tuple(int(c) for c in (border_rgb if border_rgb is not None else im[10, 10]))
    return cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=bv)


def main() -> None:
    OUT_FRAMES.mkdir(parents=True, exist_ok=True)
    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    cmp_dir = OUT_FRAMES / "compare"
    cmp_dir.mkdir(parents=True, exist_ok=True)

    dark_bg = np.median(src_frame(2880)[:100, :100].reshape(-1, 3), axis=0).astype(np.uint8)
    bright_bg = sample_src_burgundy(src_frame(3120))
    print(f"Dark burgundy: {dark_bg.tolist()} | Bright burgundy: {bright_bg.tolist()}", flush=True)

    def prep(
        path: Path,
        bg: np.ndarray,
        lock_hoodie: bool = True,
        lock_flannel: bool = False,
        lock_pink_tee: bool = False,
        lock_jeans: bool = False,
        lock_fawn: bool = False,
    ) -> np.ndarray:
        im = unify_character_palette(
            read_rgb(path),
            lock_hair=True,
            lock_flannel=lock_flannel,
            lock_skin=True,
            lock_hoodie=lock_hoodie,
            lock_pink_tee=lock_pink_tee,
            lock_jeans=lock_jeans,
            lock_fawn=lock_fawn,
        )
        return unify_burgundy_bg(im, bg)

    a_2880 = prep(FULL_ASSETS / "max_2880.png", dark_bg, lock_hoodie=True, lock_flannel=True, lock_pink_tee=True)
    b_2880 = prep(FULL_ASSETS / "max_2880_b.png", dark_bg, lock_hoodie=True, lock_flannel=True, lock_pink_tee=True)
    a_2948_half = prep(V2_ASSETS / "v2_2948_half.png", dark_bg, lock_hoodie=False, lock_flannel=True)
    a_2939 = prep(FULL_ASSETS / "max_2939.png", dark_bg, lock_hoodie=False, lock_flannel=True)
    a_2976 = prep(FULL_ASSETS / "max_2976.png", dark_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    b_2976 = prep(V2_ASSETS / "v2_2976_b.png", dark_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_3011_hands = prep(V2_ASSETS / "v2_3011_hands.png", dark_bg, lock_hoodie=True, lock_flannel=True)
    a_3020_hands = prep(V2_ASSETS / "v2_3020_hands.png", dark_bg, lock_hoodie=True, lock_flannel=True)

    a_3120 = prep(FULL_ASSETS / "max_3120.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, lock_jeans=True)
    b_3120 = prep(FULL_ASSETS / "max_3120_b.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, lock_jeans=True)
    a_3305 = prep(FULL_ASSETS / "max_3305.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_3321 = prep(FULL_ASSETS / "max_3321.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_3330 = prep(FULL_ASSETS / "max_3330.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_3338 = prep(FULL_ASSETS / "max_3338.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_3352_lookup = prep(V2_ASSETS / "v2_3352_lookup.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_3360 = prep(FULL_ASSETS / "max_3360_awake.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, lock_jeans=True)
    a_3386_lookleft = prep(V2_ASSETS / "v2_3386_lookleft.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, lock_jeans=True)
    a_3408 = prep(FULL_ASSETS / "max_3408.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_3432_softgaze = prep(V2_ASSETS / "v2_3432_softgaze.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_3516 = prep(FULL_ASSETS / "max_3516.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    b_3516 = prep(V2_ASSETS / "v2_3516_b.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    # V3-#19: Harmonize b_3516's eyes smoothly to a_3516's gentle serene smile-eyes (ZERO mischievous squint flicker!)
    eye_m35 = np.zeros((H, W), dtype=np.float32)
    eye_m35[435:565, 760:1090] = 1.0
    eye_m35 = cv2.GaussianBlur(eye_m35, (21, 21), 6.0)[..., None]
    b_3516 = np.clip(b_3516.astype(np.float32) * (1.0 - eye_m35) + a_3516.astype(np.float32) * eye_m35, 0, 255).astype(np.uint8)
    a_3550 = prep(FULL_ASSETS / "max_3550.png", bright_bg, lock_hoodie=False, lock_flannel=False, lock_jeans=True)
    a_3588 = prep(FULL_ASSETS / "max_3588.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_3640 = prep(FULL_ASSETS / "max_3640.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_jeans=True)
    a_3675 = prep(FULL_ASSETS / "max_3675.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, lock_jeans=True)
    b_3675 = prep(FULL_ASSETS / "max_3675_b.png", bright_bg, lock_hoodie=True, lock_flannel=False, lock_pink_tee=True, lock_jeans=True)
    b_3675[640:, 1715:] = bright_bg
    a_3720 = unify_burgundy_bg(read_rgb(FULL_ASSETS / "max_3720.png"), bright_bg)

    # Erase erroneous brown camera strap on a_3408's pink T-shirt so the entire waking vertical frame is 100% strap-free!
    ref_box_3408 = find_vertical_frame_box(src_frame(3408))
    if ref_box_3408 is None:
        ref_box_3408 = (1465, 38, 442, 656)
    rx, ry, rw, rh = ref_box_3408
    card_3408 = a_3408[ry:ry + rh, rx:rx + rw].copy()
    rc, gc, bc = card_3408.astype(np.int16).transpose(2, 0, 1)
    strap_c = (rc > 65) & (rc < 155) & (gc > 45) & (gc < 115) & (bc > 40) & (bc < 105) & ((rc - bc) > 10)
    strap_c[: int(rh * 0.72), :] = False
    strap_c[-8:, :] = False
    strap_c[:, : int(rw * 0.35)] = False
    strap_c_dil = cv2.dilate(strap_c.astype(np.uint8) * 255, np.ones((7, 7), np.uint8)) > 0
    strap_c_dil[-5:, :] = False
    card_3408[strap_c_dil] = np.array([251, 191, 198], dtype=np.uint8)

    # Extract fixed-size card_3432 from v2_3432_softgaze matching EXACT (rw, rh) of card_3408!
    box_3432 = find_vertical_frame_box(a_3432_softgaze)
    if box_3432 is None:
        box_3432 = find_vertical_frame_box(src_frame(3432))
    if box_3432 is not None:
        x32, y32, w32, h32 = box_3432
        card_3432 = cv2.resize(a_3432_softgaze[y32:y32 + h32, x32:x32 + w32], (rw, rh), interpolation=cv2.INTER_AREA)
    else:
        card_3432 = card_3408.copy()

    a_3295 = unify_burgundy_bg(read_rgb(POLISH_ASSETS / "fix_3295_lap_fawn.png"), bright_bg)

    # Pre-compute 100% butterfly-free static lyric masks (split left/right for 3120, and thin_strokes_only for 3360b & 3640!)
    print("Precomputing temporal-median static lyric masks (zero butterfly/clothing bleed)...", flush=True)
    med_3120_r, txt_3120_r = static_lyric_layer([3100, 3120, 3145, 3170, 3195, 3220, 3235], [(1410, 0, 1920, 640)])
    med_3120_l, txt_3120_l = static_lyric_layer([3160, 3175, 3195, 3215, 3232], [(0, 0, 560, 680)])
    med_3239, txt_3239 = static_lyric_layer([3242, 3255, 3270, 3288, 3300, 3310, 3318], [(440, 810, 1500, 975)])
    med_3321, txt_3321 = static_lyric_layer([3322, 3330, 3338, 3348, 3360, 3375, 3392], [(0, 0, 1520, 175)])
    med_3360b, txt_3360b = static_lyric_layer([3360, 3370, 3380, 3388, 3394], [(1100, 870, 1920, 1080)], thin_strokes_only=True)
    med_3408, txt_3408 = static_lyric_layer([3405, 3420, 3435, 3450, 3465, 3474], [(0, 0, 1340, 175)])
    med_3478, txt_3478 = static_lyric_layer([3482, 3490, 3498, 3505, 3520, 3535], [(1710, 0, 1920, 1080)])
    med_3516l, txt_3516l = static_lyric_layer([3512, 3520, 3528, 3536, 3541], [(0, 0, 210, 720)])
    med_3640, txt_3640 = static_lyric_layer([3634, 3642, 3650, 3658, 3664], [(80, 405, 1840, 655)], thin_strokes_only=True)
    med_3675, txt_3675 = static_lyric_layer([3668, 3674, 3680, 3688, 3695], [(1665, 0, 1920, 1080)])
    med_3720, txt_3720 = static_lyric_layer([3704, 3715, 3726, 3738, 3748], [(1020, 370, 1850, 730)])

    font = load_font(22)
    total = END_FRAME - START_FRAME
    print(f"Rendering COMPLETE Phase 6 ({total} frames, {START_FRAME}..{END_FRAME-1}, 40.96s)...", flush=True)

    for idx, n in enumerate(range(START_FRAME, END_FRAME)):
        src = src_frame(n)

        if n < 2939:
            # 2785..2938: Dual Max sleeping on sofa A/B + animated white ripples + lyrics (exact cut at 2939 kills white-eye ghosting!)
            use_b = ((n - 2785) // 6) % 2 == 1
            out = (b_2880 if use_b else a_2880).copy()
            if n < 2802:
                cur_m = float(src[:200, :200].mean())
                ref_m = float(src_frame(2880)[:200, :200].mean())
                if ref_m > 1.0 and cur_m < ref_m * 0.95:
                    out = np.clip(out.astype(np.float32) * (cur_m / ref_m), 0, 255).astype(np.uint8)
            rip = white_ripples_mask(src)
            out[rip] = src[rip]
            lm = gold_text_mask(src, [(80, 290, 650, 460), (1320, 290, 1850, 460)])
            out[lm] = src[lm]

        elif n < 2970:
            # 2939..2969: Wide cinema strip Flannel Max: 2939..2951 sleepy half-open eyes -> 2952..2969 wide open (ZERO artificial left-shift!)
            out = (a_2948_half if n < 2952 else a_2939).copy()
            lm = gold_text_mask(src, [(500, 880, 1420, 1050)])
            out[lm] = src[lm]

        elif n < 3003:
            # 2970..3002: Wide cinema strip Casual Max closed-eye smile TRUE A/B every 6 frames (ZERO artificial zoom!)
            use_b = ((n - 2970) // 6) % 2 == 1
            out = (b_2976 if use_b else a_2976).copy()
            lm = gold_text_mask(src, [(500, 880, 1420, 1050)])
            out[lm] = src[lm]

        elif n < 3038:
            # V3-#18: Native bare hands overlapping (3003..3011) -> parting (3012..3028) -> left hand exited frame (3029..3037, casual right hand only!)
            if n < 3012:
                out = a_3011_hands.copy()
                lm = gold_text_mask(src, [(500, 840, 1420, 1040)])
                out[lm] = src[lm]
            elif n < 3029:
                out = a_3020_hands.copy()
                lm = gold_text_mask(src, [(500, 840, 1420, 1040)])
                out[lm] = src[lm]
            else:
                out = src.copy()
                r, g, b = src.astype(np.int16).transpose(2, 0, 1)
                box = np.zeros((H, W), dtype=bool)
                box[310:790, 580:1370] = True
                lav = box & (r > 130) & (r < 195) & (g > 120) & (g < 185) & (b > 145) & (b < 215) & (b > r + 5)
                out[lav] = MAX_HOODIE

        elif n < 3083:
            # 3038..3082: Pure dark burgundy + vertical lyric 「その時まで」
            out = src.copy()

        elif n < 3239:
            # 3083..3238: Single Casual Max sleeping on sofa A/B + flat Blue Morpho + split left/right lyrics (left only n>=3154!)
            use_b = ((n - 3083) // 6) % 2 == 1
            out = (b_3120 if use_b else a_3120).copy()
            active_txt = txt_3120_r | (txt_3120_l if n >= 3154 else np.zeros((H, W), dtype=bool))
            bf = gold_butterflies_mask(src, [(940, 500, 1315, 1065), (0, 820, 740, 1080)]) & (~active_txt)
            out[bf] = BLUE_MORPHO
            cur_r = gold_text_mask(src, [(1410, 0, 1920, 640)]) & txt_3120_r
            out[cur_r] = med_3120_r[cur_r]
            if n >= 3154:
                cur_l = gold_text_mask(src, [(0, 0, 560, 680)]) & txt_3120_l
                out[cur_l] = med_3120_l[cur_l]

        elif n < 3283:
            # 3239..3282: Centered white duck insert (recolor tiny red hair arc at bottom of frame to brown!)
            out = src.copy()
            r, g, b = src.astype(np.int16).transpose(2, 0, 1)
            hair_zone = np.zeros((H, W), dtype=bool)
            hair_zone[680:795, 800:1365] = True
            red_hair = hair_zone & (r > 165) & (g < 90) & (b > 45) & (b < 130)
            out[red_hair] = MAX_HAIR
            out = apply_butterflies_and_static_text(
                out, src, [(570, 310, 1370, 795)],
                med_3239, txt_3239, [(440, 810, 1500, 975)]
            )

        elif n < 3305:
            # 3283..3304: 2.7K native curled sleeping chibi mini fawn close-up (fix_3295_lap_fawn)!
            out = a_3295.copy()
            out = apply_butterflies_and_static_text(
                out, src, [(570, 305, 1370, 790)],
                med_3239, txt_3239, [(440, 810, 1500, 975)]
            )

        elif n < 3321:
            # 3305..3320: Centered cream frame Casual Max sleeping + Blue Morpho butterflies + bottom lyrics
            out = a_3305.copy()
            out = apply_butterflies_and_static_text(
                out, src, [(570, 300, 1375, 800)],
                med_3239, txt_3239, [(440, 810, 1500, 975)]
            )

        elif n < 3328:
            # 3321..3327: Duck-on-head sleeping close-up + Blue Morpho + top lyrics
            out = a_3321.copy()
            out = apply_butterflies_and_static_text(
                out, src, [(760, 100, 1750, 1080)],
                med_3321, txt_3321, [(0, 0, 1520, 175)]
            )

        elif n < 3335:
            # 3328..3334: Duck-on-head half-open sleepy eyes!
            out = a_3330.copy()
            out = apply_butterflies_and_static_text(
                out, src, [(760, 100, 1750, 1080)],
                med_3321, txt_3321, [(0, 0, 1520, 175)]
            )

        elif n < 3356:
            # 3335..3355: Duck-on-head wide awake + blink (3342..3348) + lifting head to look up-left (3349..3355)!
            if n >= 3349:
                out = a_3352_lookup.copy()
            elif 3344 <= n <= 3346:
                out = a_3321.copy()
            elif n in (3342, 3343, 3347, 3348):
                out = a_3330.copy()
            else:
                out = a_3338.copy()
            out = apply_butterflies_and_static_text(
                out, src, [(760, 100, 1750, 1080)],
                med_3321, txt_3321, [(0, 0, 1520, 175)]
            )

        elif n < 3397:
            # 3356..3396: Wide awake on sofa (3356..3381 forward -> 3382..3396 head & duck look left!) + clean thin-stroke lyrics!
            out = (a_3360 if n < 3382 else a_3386_lookleft).copy()
            comb_txt = txt_3321 | txt_3360b
            bf = gold_butterflies_mask(src, [(480, 500, 1450, 1065), (0, 740, 740, 1080)]) & (~comb_txt)
            out[bf] = BLUE_MORPHO
            cur_top = gold_text_mask(src, [(0, 0, 1520, 175)]) & txt_3321
            cur_bot = gold_text_mask(src, [(1100, 870, 1920, 1080)]) & txt_3360b
            out[cur_top] = med_3321[cur_top]
            out[cur_bot] = med_3360b[cur_bot]

        elif n < 3478:
            # 3397..3477: Moving vertical portrait frame with STRICT LOCKED (rw, rh) (ZERO stretch!)
            # 3397..3429 curious open gaze (card_3408, strap removed) -> 3430..3477 gentle lowered gaze (card_3432)!
            out = np.full((H, W, 3), bright_bg, dtype=np.uint8)
            active_card = card_3408 if n < 3430 else card_3432
            box = find_vertical_frame_box(src)
            if box is not None:
                bx, by, bw, bh = box
                # Center-align using STRICT locked (rw, rh) so touching butterflies NEVER stretch the portrait!
                cx_b = bx + bw // 2
                px0 = max(0, min(W - rw, cx_b - rw // 2))
                py0 = max(0, min(H - rh, by))
                out[py0:py0 + rh, px0:px0 + rw] = active_card
                excl = [(max(0, px0 - 10), max(0, py0 - 10), min(W, px0 + rw + 10), min(H, py0 + rh + 10))]
            else:
                px0, py0 = rx, ry
                out[py0:py0 + rh, px0:px0 + rw] = active_card
                excl = [(max(0, px0 - 10), max(0, py0 - 10), min(W, px0 + rw + 10), min(H, py0 + rh + 10))]
            out = apply_butterflies_and_static_text(
                out, src, excl,
                med_3408, txt_3408, [(0, 0, 1340, 175)]
            )

        elif n < 3509:
            # 3478..3508: Hand picking up blue card + Blue Morpho + right vertical lyric
            out = src.copy()
            r, g, b = src.astype(np.int16).transpose(2, 0, 1)
            box = np.zeros((H, W), dtype=bool)
            box[300:795, 570:1375] = True
            lav = box & (r > 130) & (r < 195) & (g > 120) & (g < 185) & (b > 145) & (b < 215) & (b > r + 5)
            out[lav] = MAX_HOODIE
            out = apply_butterflies_and_static_text(
                out, src, [(570, 300, 1375, 795)],
                med_3478, txt_3478, [(1710, 0, 1920, 1080)]
            )

        elif n < 3543:
            # 3509..3542: Center smiling Max holding blue card with white duck on head TRUE A/B every 6 frames (ZERO artificial zoom!)
            use_b = ((n - 3509) // 6) % 2 == 1
            out = (b_3516 if use_b else a_3516).copy()
            comb_txt = txt_3478 | txt_3516l
            bf = gold_butterflies_mask(src, [(520, 0, 1400, 1080)]) & (~comb_txt)
            out[bf] = BLUE_MORPHO
            cur_r = gold_text_mask(src, [(1710, 0, 1920, 1080)]) & txt_3478
            cur_l = gold_text_mask(src, [(0, 0, 210, 720)]) & txt_3516l
            out[cur_r] = med_3478[cur_r]
            out[cur_l] = med_3516l[cur_l]

        elif n < 3584:
            # 3543..3583: Canvas sneakers stepping inside cream frame + top-left banner + Blue Morpho
            out = a_3550.copy()
            bm = banner_box_mask(src, [(0, 0, 920, 260)])
            bf = gold_butterflies_mask(src, [(570, 300, 1375, 800)]) & (~bm)
            out[bf] = BLUE_MORPHO
            out[bm] = src[bm]

        elif n < 3630:
            # 3584..3629: Tucking brown bob hair inside cream frame + top-left & bottom-right banners + Blue Morpho
            out = a_3588.copy()
            bm = banner_box_mask(src, [(0, 0, 920, 260), (1380, 820, 1920, 1080)])
            bf = gold_butterflies_mask(src, [(570, 300, 1375, 800)]) & (~bm)
            out[bf] = BLUE_MORPHO
            out[bm] = src[bm]

        elif n < 3666:
            # 3630..3665: Back view walking forward + giant center lyric 「探す旅に出る」 + Blue Morpho
            out = a_3640.copy()
            out = apply_butterflies_and_static_text(
                out, src, [(720, 100, 1260, 1060)],
                med_3640, txt_3640, [(80, 405, 1840, 655)]
            )

        elif n < 3698:
            # 3666..3697: GRAND FINALE RUNNING GROUP SHOT A/B (with leaping chibi mini fawn!) + right lyric 「ハートのA」 + Blue Morpho
            use_b = ((n - 3666) // 6) % 2 == 1
            out = (b_3675 if use_b else a_3675).copy()
            out = apply_butterflies_and_static_text(
                out, src, [(90, 150, 1665, 1080)],
                med_3675, txt_3675, [(1665, 0, 1920, 1080)]
            )

        else:
            # 3698..3767: FINAL ENDING SHOT — Polaroid Ace of Hearts bag tag + original title 「トリックハート MIMI」 + Blue Morpho + fade out!
            out = a_3720.copy()
            out = apply_butterflies_and_static_text(
                out, src, [(145, 290, 955, 795)],
                med_3720, txt_3720, [(1020, 370, 1850, 730)]
            )
            cur_m = float(src[:120, :120].mean())
            ref_m = float(src_frame(3720)[:120, :120].mean())
            if ref_m > 1.0 and cur_m < ref_m * 0.95:
                out = np.clip(out.astype(np.float32) * (cur_m / ref_m), 0, 255).astype(np.uint8)

        Image.fromarray(out).save(OUT_FRAMES / f"{idx:05d}.png")

        cmp = Image.new("RGB", (1920, 580), "#14161d")
        cmp.paste(Image.fromarray(src).resize((960, 540), Image.Resampling.LANCZOS), (0, 40))
        cmp.paste(Image.fromarray(out).resize((960, 540), Image.Resampling.LANCZOS), (960, 40))
        d = ImageDraw.Draw(cmp)
        d.text((14, 7), f"本家原片  Frame {n:04d} ({n/FPS:.2f}s)", fill="#e5e7eb", font=font)
        d.text((974, 7), f"麦克斯《魔术之心》Phase 6 大结局 (116s-157s)  Frame {n:04d}", fill="#86efac", font=font)
        cmp.save(cmp_dir / f"{idx:05d}.png")

        if (idx + 1) % 150 == 0 or idx + 1 == total:
            print(f"  rendered {idx + 1}/{total}", flush=True)

    ss = START_FRAME / FPS
    dur = total / FPS
    out_mp4 = REVIEW_DIR / "max_phase6_116_157s_1080p.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(OUT_FRAMES / "%05d.png"),
        "-ss", f"{ss:.6f}", "-t", f"{dur:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(out_mp4),
    ], check=True)

    cmp_mp4 = REVIEW_DIR / "compare_phase6_116_157s_side_by_side.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(cmp_dir / "%05d.png"),
        "-ss", f"{ss:.6f}", "-t", f"{dur:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(cmp_mp4),
    ], check=True)

    print(f"DONE COMPLETE Phase 6! Main: {out_mp4}")
    print(f"DONE COMPLETE Phase 6 Compare: {cmp_mp4}")


if __name__ == "__main__":
    main()
