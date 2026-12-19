"""Composite and encode COMPLETE Phase 5 (frames 2197..2785, 91.54s-116.04s, 24.50s, 588 frames):
Tulip magic (2200 -> 2225 -> bloom -> 2328 TRUE A/B -> 2388) -> Dizzy spiral-eye Max (2424)
-> Amazed card close-up (2448) -> FULL 13-POSE TRACKED JUGGLING SEQUENCE (2472..2784) with
dynamic frame-by-frame yellow dotted juggling balls, camera zoom/pan tracking, credits, & closing curtain!
All assets unified via color_unify.py (canonical burgundy + constant character palette).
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
V3_ASSETS = PROJECT_ROOT / "assets" / "v3_polish"
STRESS_ASSETS = PROJECT_ROOT / "assets" / "stress-test"
JUGGLE_ASSETS = PROJECT_ROOT / "assets" / "juggle"
OUT_FRAMES = PROJECT_ROOT / "frames" / "phase5-full"
REVIEW_DIR = PROJECT_ROOT / "review" / "phases"
FFMPEG = Path(r"F:\ai-pv\tools\ffmpeg\ffmpeg.exe")

W, H = 1920, 1080
FPS = 24
START_FRAME = 2197
END_FRAME = 2785  # 588 frames = 24.50s
BLUE_MORPHO = np.array([99, 197, 242], dtype=np.uint8)
POSE_REFS = (2472, 2478, 2484, 2487, 2490, 2496, 2502, 2508, 2514, 2517, 2520, 2523, 2600)


def read_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        if rgb.size != (W, H):
            rgb = rgb.resize((W, H), Image.Resampling.LANCZOS)
        return np.asarray(rgb, dtype=np.uint8)


@lru_cache(maxsize=64)
def src_frame(n: int) -> np.ndarray:
    return read_rgb(SRC_FRAMES / f"{n:05d}.png")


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


def extract_gold_petals(src: np.ndarray, exclude_boxes: list[tuple[int, int, int, int]]) -> np.ndarray:
    dist = np.max(np.abs(src.astype(np.int16) - np.array([255, 211, 151], dtype=np.int16)), axis=2)
    raw = (dist < 24).astype(np.uint8)
    for x0, y0, x1, y1 in exclude_boxes:
        raw[y0:y1, x0:x1] = 0
    num, lbl, stats, _ = cv2.connectedComponentsWithStats(raw, 8)
    mask = np.zeros((H, W), dtype=bool)
    for i in range(1, num):
        if 15 < stats[i, cv2.CC_STAT_AREA] < 14000:
            mask |= (lbl == i)
    return mask


def gold_text_mask(src: np.ndarray, boxes: list[tuple[int, int, int, int]]) -> np.ndarray:
    zone = np.zeros((H, W), dtype=bool)
    for x0, y0, x1, y1 in boxes:
        zone[y0:y1, x0:x1] = True
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    m = zone & (r > 205) & (g > 150) & (g < 242) & (b > 85) & (b < 198) & (r - g > 14) & (g - b > 20)
    return cv2.dilate(m.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)) > 0


def zoom_pan(im: np.ndarray, scale: float = 1.0, dx: float = 0.0, dy: float = 0.0, border_rgb: np.ndarray | None = None) -> np.ndarray:
    cx, cy = W * 0.5, H * 0.5
    m = np.float32([[scale, 0.0, cx * (1.0 - scale) + dx], [0.0, scale, cy * (1.0 - scale) + dy]])
    bv = tuple(int(c) for c in (border_rgb if border_rgb is not None else im[10, 10]))
    return cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=bv)


def recolor_quick_hands(src: np.ndarray) -> np.ndarray:
    out = src.copy()
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    gray = (r > 195) & (r < 246) & (np.abs(r - g) < 12) & (np.abs(g - b) < 12)
    orange = (r > 220) & (g > 115) & (g < 195) & (b < 85)
    suit = (r > 170) & (g < 90) & (b > 45) & (b < 130)
    out[gray] = np.array([254, 223, 217], dtype=np.uint8)
    out[orange | suit] = np.array([195, 72, 78], dtype=np.uint8)
    return out


# ---------------- JUGGLING ENGINE (13-POSE TRACKED + DYNAMIC BALLS) ----------------
def face_anchor(im: np.ndarray) -> tuple[float, float, float]:
    r, g, b = im.astype(np.int16).transpose(2, 0, 1)
    skin = (r > 240) & (g > 170) & (g < 240) & (b > 175) & (b < 245)
    skin[:170, :] = False
    skin[620:, :] = False
    count, _, stats, centers = cv2.connectedComponentsWithStats(skin.astype(np.uint8), 8)
    ids = [i for i in range(1, count) if stats[i, 4] > 1500 and 75 < stats[i, 2] < 440 and 60 < stats[i, 3] < 400]
    if not ids:
        raise ValueError("face missing")
    i = max(ids, key=lambda j: stats[j, 4])
    return float(centers[i, 0]), float(centers[i, 1]), float(stats[i, 2])


def src_gloves_mask(im: np.ndarray, anchor: tuple[float, float, float]) -> np.ndarray:
    r, g, b = im.astype(np.int16).transpose(2, 0, 1)
    x, y, _ = anchor
    gray = (r > 215) & (r < 251) & (np.abs(r - g) < 9) & (np.abs(g - b) < 9)
    zone = np.zeros((H, W), dtype=bool)
    zone[max(0, int(y - 90)):1060, max(0, int(x - 460)):min(W, int(x + 460))] = True
    raw = (gray & zone).astype(np.uint8)
    num, lbl, stats, _ = cv2.connectedComponentsWithStats(raw, 8)
    ids = [i for i in range(1, num) if stats[i, 4] >= 80]
    return np.isin(lbl, ids).astype(np.uint8) * 255


@lru_cache(maxsize=400)
def juggle_src_info(n: int):
    src = src_frame(n)
    try:
        a = face_anchor(src)
    except ValueError:
        a = juggle_src_info(2768)[0] if n >= 2769 else (1490.0, 360.0, 210.0)
    scale = 120.0 / a[2]
    m = np.float32([[scale, 0, 180.0 - a[0] * scale], [0, scale, 100.0 - a[1] * scale]])
    hands = cv2.warpAffine(src_gloves_mask(src, a), m, (360, 560), flags=cv2.INTER_AREA).astype(np.float32) / 255.0
    face = cv2.warpAffine(src, m, (360, 560), flags=cv2.INTER_AREA)[45:125, 115:245]
    face = cv2.resize(face, (32, 24)).astype(np.float32) / 255.0
    return a, hands, face


def choose_juggle_pose(n: int) -> int:
    if n < 2478:
        return 2472
    if n < 2484:
        return 2478
    _, hands, face = juggle_src_info(min(n, 2768))
    best_ref, best_score = 2484, 1e9
    for ref in POSE_REFS[2:]:
        _, rh, rf = juggle_src_info(ref)
        score = float(np.abs(hands - rh).mean() * 8.0 + np.abs(face - rf).mean() * 0.2)
        if score < best_score:
            best_score, best_ref = score, ref
    return best_ref


def boundary_connected(bg_mask: np.ndarray) -> np.ndarray:
    num, lbl = cv2.connectedComponents(bg_mask.astype(np.uint8), connectivity=4)
    border_ids = set(np.unique(lbl[0, :])) | set(np.unique(lbl[-1, :])) | set(np.unique(lbl[:, 0])) | set(np.unique(lbl[:, -1]))
    border_ids.discard(0)
    return np.isin(lbl, list(border_ids))


def extract_juggle_balls(src: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Copy exact original source pixels (crisp polka-dots + crisp black outline) for every juggling ball — ZERO redraw artifacts!"""
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    yellow = ((r > 225) & (g > 175) & (b < 105)).astype(np.uint8) * 255
    contours, _ = cv2.findContours(yellow, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    ball_alpha = np.zeros((H, W), dtype=np.uint8)
    for c in contours:
        if cv2.contourArea(c) < 280:
            continue
        (bx, by), rad = cv2.minEnclosingCircle(c)
        if not (12 < rad < 105):
            continue
        m = np.zeros((H, W), dtype=np.uint8)
        cv2.drawContours(m, [c], -1, 255, -1)
        # Dilate 3px to include crisp black hand-drawn ball outline while preserving 100% original polka dots inside!
        m = cv2.dilate(m, np.ones((7, 7), np.uint8))
        ball_alpha |= m
    return src, ball_alpha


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

    canonical_bg = sample_src_burgundy(src_frame(2200))
    print(f"Canonical burgundy RGB: {canonical_bg.tolist()}", flush=True)

    def prep(
        path: Path,
        lock_hoodie: bool = False,
        lock_flannel: bool = True,
        lock_pink_tee: bool = False,
        lock_hair_wide: bool = False,
        unify_bg: bool = True,
    ) -> np.ndarray:
        im = unify_character_palette(
            read_rgb(path),
            lock_hair=True,
            lock_flannel=lock_flannel,
            lock_skin=True,
            lock_hoodie=lock_hoodie,
            lock_pink_tee=lock_pink_tee,
            lock_hair_wide=lock_hair_wide,
        )
        return unify_burgundy_bg(im, canonical_bg) if unify_bg else im

    a_2200 = prep(FULL_ASSETS / "max_2200.png", lock_hoodie=False, lock_flannel=True)
    a_2219_fist = prep(V2_ASSETS / "v2_2219_fist.png", lock_hoodie=False, lock_flannel=True)
    a_2225 = prep(FULL_ASSETS / "max_2225.png", lock_hoodie=False, lock_flannel=True)
    a_2328 = prep(FULL_ASSETS / "max_2328.png", lock_hoodie=False, lock_flannel=True)
    b_2328 = prep(FULL_ASSETS / "max_2328_b.png", lock_hoodie=False, lock_flannel=True)
    # V3-#14: Hide stray extra right ear peeking out on b_2328 (x=835..895, y=420..520) with warm brown hair #9A6149!
    rb2, gb2, bb2 = b_2328.astype(np.int16).transpose(2, 0, 1)
    ear_zone = np.zeros((H, W), dtype=bool)
    ear_zone[420:525, 835:892] = True
    is_ear = ear_zone & (rb2 > 200) & (gb2 > 140) & (bb2 > 140)
    ear_dil = cv2.dilate(is_ear.astype(np.uint8) * 255, np.ones((7, 7), np.uint8)) > 0
    ear_dil[:, :838] = False
    ear_dil[:, 892:] = False
    b_2328[ear_dil] = np.array([154, 97, 73], dtype=np.uint8)
    a_2388 = prep(FULL_ASSETS / "max_2388.png", lock_hoodie=False, lock_flannel=True)
    b_2388 = prep(V2_ASSETS / "v2_2388_b.png", lock_hoodie=False, lock_flannel=True)
    # V3-#15: Harmonize b_2388's open pink mouth smoothly to a_2388's closed toothy grin!
    m2388 = np.zeros((H, W), dtype=np.float32)
    m2388[650:760, 880:1120] = 1.0
    m2388 = cv2.GaussianBlur(m2388, (21, 21), 6.0)[..., None]
    b_2388 = np.clip(b_2388.astype(np.float32) * (1.0 - m2388) + a_2388.astype(np.float32) * m2388, 0, 255).astype(np.uint8)
    a_2403_bud = prep(V2_ASSETS / "v2_2403_bud.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_2417_mid = prep(V3_ASSETS / "v3_2417_midbloom.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True) if (V3_ASSETS / "v3_2417_midbloom.png").exists() else None
    a_2424 = prep(STRESS_ASSETS / "max_02424_dizzy.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_2438 = prep(POLISH_ASSETS / "anim_2438_smile.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_2446 = prep(POLISH_ASSETS / "anim_2446_wink.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_2448 = prep(FULL_ASSETS / "max_2448.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)

    # Erase baked lyrics from clean bases so source lyrics appear at exact original timing!
    a_2200[:, 0:155] = canonical_bg
    a_2225[:, 0:155] = canonical_bg
    a_2328[:, 1570:W] = canonical_bg
    b_2328[:, 1570:W] = canonical_bg
    a_2388[400:640, 0:390] = canonical_bg
    a_2388[400:640, 1410:W] = canonical_bg
    a_2424[:, 1680:W] = canonical_bg
    a_2448[:, 0:185] = canonical_bg
    a_2448[:, 1690:W] = canonical_bg

    # Pre-load all 13 juggling sprites (strict single-component cutout FIRST, then palette-unify strictly on character pixels so burgundy interior NEVER shifts hair red!)
    juggle_sprites: dict[int, tuple[np.ndarray, np.ndarray]] = {}
    x0, y0, x1, y1 = 1040, 45, 1880, 1040
    for ref in POSE_REFS:
        raw_full = read_rgb(JUGGLE_ASSETS / f"juggle_{ref}.png")
        crop = raw_full[y0:y1, x0:x1]
        r, g, b = crop.astype(np.int16).transpose(2, 0, 1)
        is_burg = (r > 105) & (r < 175) & (g > 30) & (g < 74) & (b > 30) & (b < 74) & (np.abs(g - b) < 12)
        is_paper = (r > 215) & (g > 205) & (b > 175) & (np.abs(r - g) < 25)
        mask = (~boundary_connected(is_burg | is_paper)).astype(np.uint8) * 255
        mask[:12, :] = 0
        mask[-12:, :] = 0
        mask[:, :12] = 0
        mask[:, -24:] = 0
        # Keep ONLY the single largest connected character component (100% kills stray right-edge vertical frame lines!)
        cnum, clbl, cst, _ = cv2.connectedComponentsWithStats(mask, 8)
        if cnum > 1:
            best_ci = max(range(1, cnum), key=lambda ci: cst[ci, cv2.CC_STAT_AREA])
            mask = (clbl == best_ci).astype(np.uint8) * 255
        # Harmonize character palette strictly inside `mask` (bg excluded!) -> locks all 13 poses to exact warm brown #9A6149!
        crop = unify_character_palette(
            crop,
            exclude_bg_mask=(mask == 0).astype(np.uint8) * 255,
            lock_hair=True,
            lock_flannel=True,
            lock_skin=True,
            lock_hoodie=False,
            lock_hair_wide=True,
        )
        im_full = np.full((H, W, 3), canonical_bg, dtype=np.uint8)
        al_full = np.zeros((H, W), dtype=np.uint8)
        im_full[y0:y1, x0:x1] = crop
        al_full[y0:y1, x0:x1] = mask
        # Extend bottom hem cleanly when scaled up (above bottom border line so no black speck stretches)
        bottom = 990
        im_full[bottom:, :] = im_full[bottom - 1:bottom, :]
        al_full[bottom:, :] = al_full[bottom - 1:bottom, :]
        juggle_sprites[ref] = (im_full, al_full)
    print("Loaded all 13 juggling sprites cleanly!", flush=True)

    font = load_font(22)
    total = END_FRAME - START_FRAME
    print(f"Rendering COMPLETE Phase 5 ({total} frames, {START_FRAME}..{END_FRAME-1}, 24.50s)...", flush=True)

    for idx, n in enumerate(range(START_FRAME, END_FRAME)):
        src = src_frame(n)
        if n < 2216:
            out = a_2200.copy()
            out[:, 0:155] = src[:, 0:155]
            petals = extract_gold_petals(src, [(0, 0, 155, H), (700, 560, 1050, 820)])
            out[petals] = BLUE_MORPHO
        elif n < 2222:
            # S48 fist-clench windup before tulip pops out!
            out = a_2219_fist.copy()
            out[:, 0:155] = src[:, 0:155]
            petals = extract_gold_petals(src, [(0, 0, 155, H), (700, 350, 1050, 820)])
            out[petals] = BLUE_MORPHO
        elif n < 2235:
            out = a_2225.copy()
            out[:, 0:155] = src[:, 0:155]
            petals = extract_gold_petals(src, [(0, 0, 155, H), (680, 120, 1050, 900)])
            out[petals] = BLUE_MORPHO
        elif n < 2314:
            # S50 floating petals interlude: turn floating petals above lyric line pure flat Blue Morpho (#63C5F2)!
            out = src.copy()
            petals = extract_gold_petals(src, [(0, 660, W, H)])
            out[petals] = BLUE_MORPHO
        elif n < 2367:
            use_b = ((n - 2314) // 6) % 2 == 1
            out = (b_2328 if use_b else a_2328).copy()
            out[:, 1570:W] = src[:, 1570:W]
        elif n < 2401:
            # S52 Tulip close-up: TRUE A/B boiling-line every 6 frames (ZERO artificial zoom!)
            use_b = ((n - 2367) // 6) % 2 == 1
            out = (b_2388 if use_b else a_2388).copy()
            lm = gold_text_mask(src, [(0, 380, 420, 720), (1380, 380, W, 720)])
            out[lm] = src[lm]
        elif n < 2437:
            # V3-#16: S53 3-stage bloom shock: 2401..2409 closed bud -> 2410..2419 medium half-bloom surprised -> 2420..2436 giant bloom dizzy!
            if n < 2410:
                out = a_2403_bud.copy()
            elif n < 2420 and a_2417_mid is not None:
                out = a_2417_mid.copy()
            else:
                out = a_2424.copy()
            out[:, 1680:W] = src[:, 1680:W]
            if n >= 2428:
                r, g, b = src.astype(np.int16).transpose(2, 0, 1)
                smoke = (np.minimum(np.minimum(r, g), b) > 220) & (np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b) < 15)
                out[smoke] = src[smoke]
        elif n < 2455:
            # S54 3-frame expression sequence: 2437..2442 squeezed closed eyes + sparkles -> 2443..2447 playful WINK -> 2448..2454 wide-open amazed!
            base = a_2438 if n < 2443 else (a_2446 if n < 2448 else a_2448)
            out = base.copy()
            lm = gold_text_mask(src, [(0, 0, 210, H), (1670, 0, W, H)])
            out[lm] = src[lm]
        elif n < 2472:
            out = recolor_quick_hands(src)
        else:
            # 2472..2784: 13-POSE TRACKED JUGGLING SEQUENCE!
            if n >= 2778:
                out = src.copy()
            else:
                ref = choose_juggle_pose(n)
                (cx, cy, fw), _, _ = juggle_src_info(min(n, 2768))
                (rcx, rcy, rfw), _, _ = juggle_src_info(ref)
                scale = float(np.clip(fw / rfw, 0.72, 1.55))
                mat = np.float32([[scale, 0.0, cx - rcx * scale], [0.0, scale, cy - rcy * scale]])
                sp_im, sp_al = juggle_sprites[ref]
                warped_im = cv2.warpAffine(sp_im, mat, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(int(c) for c in canonical_bg))
                warped_al = cv2.warpAffine(sp_al, mat, (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

                # Start from clean burgundy interior + preserve credits text & outer cream border from src!
                out = np.full((H, W, 3), canonical_bg, dtype=np.uint8)
                # Keep non-character credits text from src (strictly exclude character bounding box around cx!)
                char_x0 = max(45, int(cx - 460 * scale))
                char_x1 = min(1875, int(cx + 460 * scale))
                credits_m = gold_text_mask(src, [(45, 340, W - 45, 720)])
                credits_m[:, char_x0:char_x1] = False
                out[credits_m] = src[credits_m]

                # Composite warped Max sprite cleanly!
                alpha = (warped_al.astype(np.float32) / 255.0)[..., None]
                out = np.clip(out.astype(np.float32) * (1.0 - alpha) + warped_im.astype(np.float32) * alpha, 0, 255).astype(np.uint8)

                # Composite moving yellow dotted juggling balls cleanly on top!
                ball_rgb, ball_al = extract_juggle_balls(src)
                ba = (ball_al.astype(np.float32) / 255.0)[..., None]
                out = np.clip(out.astype(np.float32) * (1.0 - ba) + ball_rgb.astype(np.float32) * ba, 0, 255).astype(np.uint8)

                # Restore dynamic credits text if outside character box
                credits_top = gold_text_mask(src, [(45, 340, W - 45, 720)])
                credits_top[:, char_x0:char_x1] = False
                out[credits_top] = src[credits_top]

                # Restore crisp original cream border around the outer frame!
                if n < 2769:
                    inner = frame_inner_mask(src)
                    out[~inner] = src[~inner]
                else:
                    # Closing dark theater curtain on 2769..2777
                    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
                    dark = ((r < 105) & (g < 65) & (b < 65)).astype(np.uint8)
                    cnt, lbl, st, _ = cv2.connectedComponentsWithStats(dark, 8)
                    curtain_ids = [j for j in range(1, cnt) if st[j, 3] > 850 and st[j, 1] < 120]
                    if curtain_ids:
                        curtain = np.isin(lbl, curtain_ids)
                        out[curtain] = src[curtain]

        Image.fromarray(out).save(OUT_FRAMES / f"{idx:05d}.png")

        cmp = Image.new("RGB", (1920, 580), "#14161d")
        cmp.paste(Image.fromarray(src).resize((960, 540), Image.Resampling.LANCZOS), (0, 40))
        cmp.paste(Image.fromarray(out).resize((960, 540), Image.Resampling.LANCZOS), (960, 40))
        d = ImageDraw.Draw(cmp)
        d.text((14, 7), f"本家原片  Frame {n:04d} ({n/FPS:.2f}s)", fill="#e5e7eb", font=font)
        d.text((974, 7), f"麦克斯《魔术之心》Phase 5 (变花+蚊香眼+13秒杂耍)  Frame {n:04d}", fill="#86efac", font=font)
        cmp.save(cmp_dir / f"{idx:05d}.png")

        if (idx + 1) % 120 == 0 or idx + 1 == total:
            print(f"  rendered {idx + 1}/{total}", flush=True)

    ss = START_FRAME / FPS
    dur = total / FPS
    out_mp4 = REVIEW_DIR / "max_phase5_091_116s_1080p.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(OUT_FRAMES / "%05d.png"),
        "-ss", f"{ss:.6f}", "-t", f"{dur:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(out_mp4),
    ], check=True)

    cmp_mp4 = REVIEW_DIR / "compare_phase5_091_116s_side_by_side.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(cmp_dir / "%05d.png"),
        "-ss", f"{ss:.6f}", "-t", f"{dur:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(cmp_mp4),
    ], check=True)

    print(f"DONE COMPLETE Phase 5! Main: {out_mp4}")
    print(f"DONE COMPLETE Phase 5 Compare: {cmp_mp4}")


if __name__ == "__main__":
    main()
