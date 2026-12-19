"""Composite and encode COMPLETE Phase 4 (frames 1401..2197, 58.38s-91.54s, 33.17s, 796 frames):
Paper cup phone TRUE A/B (1440, 1512) -> 1548/1608 -> Dual Max walking dog TRUE A/B (1680)
-> Staggered vertical profile panels (1728 -> 1752) -> Hands -> Standing dog TRUE A/B (1944)
-> Happy frame (2016) -> Smiling casual + mini fawn paws TRUE A/B (2090) -> Side profile + Blue Morpho butterflies (2145).
All assets unified via color_unify.py (canonical burgundy + constant character palette).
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
V3_ASSETS = PROJECT_ROOT / "assets" / "v3_polish"
OUT_FRAMES = PROJECT_ROOT / "frames" / "phase4-full"
REVIEW_DIR = PROJECT_ROOT / "review" / "phases"
FFMPEG = Path(r"F:\ai-pv\tools\ffmpeg\ffmpeg.exe")

W, H = 1920, 1080
FPS = 24
START_FRAME = 1401
END_FRAME = 2197  # 796 frames = 33.17s
BLUE_MORPHO = np.array([99, 197, 242], dtype=np.uint8)  # #63C5F2 pure flat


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
    m = zone & (r > 205) & (g > 150) & (g < 240) & (b > 90) & (b < 195) & (r - g > 16) & (g - b > 22)
    return cv2.dilate(m.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)) > 0


def paste_panel(src: np.ndarray, gen: np.ndarray, search_box: tuple[int, int, int, int], bg: np.ndarray) -> np.ndarray:
    x0, y0, x1, y1 = search_box
    zone = np.zeros((H, W), dtype=np.uint8)
    zone[y0:y1, x0:x1] = 255
    nonbg = ((np.max(np.abs(src.astype(np.int16) - bg.astype(np.int16)), axis=2) > 42) & (zone > 0)).astype(np.uint8) * 255
    cs, _ = cv2.findContours(nonbg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cs = [c for c in cs if cv2.contourArea(c) > 40000]
    if not cs:
        return src
    chosen = max(cs, key=cv2.contourArea)
    panel = np.zeros((H, W), dtype=np.uint8)
    cv2.drawContours(panel, [chosen], -1, 255, -1)
    inner = cv2.erode(panel, np.ones((7, 7), np.uint8)) > 0
    out = src.copy()
    out[inner] = gen[inner]
    return out


def extract_butterflies(src: np.ndarray) -> np.ndarray:
    dist = np.max(np.abs(src.astype(np.int16) - np.array([255, 211, 151], dtype=np.int16)), axis=2)
    raw = (dist < 24).astype(np.uint8)
    num, lbl, stats, _ = cv2.connectedComponentsWithStats(raw, 8)
    mask = np.zeros((H, W), dtype=bool)
    for i in range(1, num):
        area = stats[i, cv2.CC_STAT_AREA]
        if 12 < area < 15000:
            mask |= (lbl == i)
    return mask


def banner_box_mask(src: np.ndarray, boxes: list[tuple[int, int, int, int]]) -> np.ndarray:
    zone = np.zeros((H, W), dtype=bool)
    for x0, y0, x1, y1 in boxes:
        zone[y0:y1, x0:x1] = True
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    peach = zone & (r > 220) & (g > 175) & (g < 238) & (b > 115) & (b < 190)
    num, lbl, st, _ = cv2.connectedComponentsWithStats(peach.astype(np.uint8), 8)
    out = np.zeros((H, W), dtype=bool)
    for i in range(1, num):
        if st[i, cv2.CC_STAT_AREA] > 15000:
            x, y, w, h, _ = st[i]
            out[max(0, y - 4):min(H, y + h + 8), max(0, x - 4):min(W, x + w + 8)] = True
    return out


def extract_src_yellow_ball(src: np.ndarray) -> np.ndarray:
    """Extract live yellow juggling ball with its crisp black outline from source frame."""
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    yellow = ((r > 220) & (g > 170) & (b < 110)).astype(np.uint8) * 255
    cs, _ = cv2.findContours(yellow, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    mask = np.zeros((H, W), dtype=np.uint8)
    for c in cs:
        if cv2.contourArea(c) > 250:
            cv2.drawContours(mask, [c], -1, 255, -1)
    return cv2.dilate(mask, np.ones((7, 7), np.uint8)) > 0


def recolor_mid_hands(src: np.ndarray) -> np.ndarray:
    out = src.copy()
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    gray = (r > 195) & (r < 246) & (np.abs(r - g) < 12) & (np.abs(g - b) < 12)
    orange = (r > 220) & (g > 115) & (g < 195) & (b < 85)
    suit = (r > 170) & (g < 90) & (b > 45) & (b < 130)
    out[gray] = np.array([254, 223, 217], dtype=np.uint8)
    out[orange | suit] = np.array([195, 72, 78], dtype=np.uint8)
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

    canonical_bg = sample_src_burgundy(read_rgb(SRC_FRAMES / "01440.png"))
    print(f"Canonical burgundy RGB: {canonical_bg.tolist()}", flush=True)

    def prep_path(
        path: Path,
        lock_hoodie: bool = False,
        lock_flannel: bool = True,
        lock_pink_tee: bool = False,
        lock_jeans: bool = False,
    ) -> np.ndarray:
        im = unify_character_palette(
            read_rgb(path),
            lock_hair=True,
            lock_flannel=lock_flannel,
            lock_skin=True,
            lock_hoodie=lock_hoodie,
            lock_pink_tee=lock_pink_tee,
            lock_jeans=lock_jeans,
        )
        return unify_burgundy_bg(im, canonical_bg)

    def prep_dual(path: Path) -> np.ndarray:
        """Process left Flannel Max & right Casual Max independently so flannel never leaks into casual pink tee!"""
        raw = read_rgb(path)
        left = unify_character_palette(raw, lock_hair=True, lock_flannel=True, lock_skin=True, lock_hoodie=False)
        right = unify_character_palette(raw, lock_hair=True, lock_flannel=False, lock_skin=True, lock_hoodie=True, lock_pink_tee=True, lock_jeans=True)
        merged = left.copy()
        merged[:, 960:] = right[:, 960:]
        return unify_burgundy_bg(merged, canonical_bg)

    def prep(
        name: str,
        lock_hoodie: bool = False,
        lock_flannel: bool = True,
        lock_pink_tee: bool = False,
        lock_jeans: bool = False,
    ) -> np.ndarray:
        return prep_path(
            FULL_ASSETS / f"{name}.png",
            lock_hoodie=lock_hoodie,
            lock_flannel=lock_flannel,
            lock_pink_tee=lock_pink_tee,
            lock_jeans=lock_jeans,
        )

    a_1440 = prep("max_1440", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    b_1440 = prep("max_1440_b", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    # V3-#8: Pair v3_1512_a_match with max_1512_b (identical parted choppy bangs, collar & skull!)
    a_1512 = prep_path(V3_ASSETS / "v3_1512_a_match.png", lock_hoodie=False, lock_flannel=True)
    b_1512 = prep("max_1512_b", lock_hoodie=False, lock_flannel=True)
    a_1548 = prep("max_1548", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    b_1548 = prep_path(POLISH_ASSETS / "anim_1548_b_aligned.png", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    # V3-#9: Unify b_1548 clothing (y>=640, x>=940) cleanly to pristine a_1548 (kills pink tee specks & A/B shirt flicker!)
    m1548 = np.zeros((H, W), dtype=np.float32)
    m1548[645:, 945:] = 1.0
    m1548 = cv2.GaussianBlur(m1548, (25, 25), 8.0)[..., None]
    b_1548 = np.clip(b_1548.astype(np.float32) * (1.0 - m1548) + a_1548.astype(np.float32) * m1548, 0, 255).astype(np.uint8)
    a_1608 = prep("max_1608", lock_hoodie=False, lock_flannel=True)
    b_1608 = prep_path(POLISH_ASSETS / "anim_1608_b_aligned.png", lock_hoodie=False, lock_flannel=True)
    # V3-#10: Harmonize b_1608 eye/brow gaze cleanly to a_1608 (ZERO slanted squint jump!)
    m1608 = np.zeros((H, W), dtype=np.float32)
    m1608[350:535, 540:865] = 1.0
    m1608 = cv2.GaussianBlur(m1608, (21, 21), 6.0)[..., None]
    b_1608 = np.clip(b_1608.astype(np.float32) * (1.0 - m1608) + a_1608.astype(np.float32) * m1608, 0, 255).astype(np.uint8)
    a_1680 = prep_dual(FULL_ASSETS / "max_1680.png")
    b_1680 = prep_dual(FULL_ASSETS / "max_1680_b.png")
    a_1728 = prep("max_1728", lock_hoodie=False, lock_flannel=True)
    # V3-#11: Pair original max_1752 with v3_1752_b_match (identical cute outward-flicked bob hair!)
    a_1752 = prep_dual(FULL_ASSETS / "max_1752.png")
    b_1752 = prep_dual(V3_ASSETS / "v3_1752_b_match.png")
    a_1851_smear = prep_path(V3_ASSETS / "v3_1851_smear.png", lock_hoodie=False, lock_flannel=True) if (V3_ASSETS / "v3_1851_smear.png").exists() else None
    a_1855 = prep_path(V2_ASSETS / "v2_1855_hand.png", lock_hoodie=False, lock_flannel=True)
    a_1862 = prep_path(V2_ASSETS / "v2_1862_ball.png", lock_hoodie=False, lock_flannel=True)
    a_1875 = prep_path(V2_ASSETS / "v2_1875_toss.png", lock_hoodie=False, lock_flannel=True)
    a_1875_noball = a_1875.copy()
    a_1875_noball[0:620, :] = canonical_bg
    a_1944 = prep("max_1944", lock_hoodie=False, lock_flannel=True)
    b_1944 = prep("max_1944_b", lock_hoodie=False, lock_flannel=True)
    a_2001 = prep_path(V2_ASSETS / "v2_2001_point.png", lock_hoodie=False, lock_flannel=True)
    a_2016 = prep("max_2016", lock_hoodie=False, lock_flannel=True)
    a_2090 = prep("max_2090", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    b_2090 = prep("max_2090_b", lock_hoodie=True, lock_flannel=False, lock_pink_tee=True)
    a_2145 = prep_path(POLISH_ASSETS / "fix_2145_side.png", lock_hoodie=False, lock_flannel=True)
    a_2153_blow = prep_path(V3_ASSETS / "v3_2153_blow.png", lock_hoodie=False, lock_flannel=True) if (V3_ASSETS / "v3_2153_blow.png").exists() else None
    a_2165 = prep_path(V2_ASSETS / "v2_2165_closed.png", lock_hoodie=False, lock_flannel=True)

    # Erase static lyrics from clean bases so source lyrics appear at exact original timing!
    a_1440[470:615, 40:1110] = canonical_bg
    b_1440[470:615, 40:1110] = canonical_bg
    a_1512[520:625, 1000:1915] = canonical_bg
    b_1512[520:625, 1000:1915] = canonical_bg
    a_1548[150:560, 180:330] = canonical_bg
    a_1608[150:610, 1580:1730] = canonical_bg
    a_1680[60:550, 840:1060] = canonical_bg
    b_1680[60:550, 840:1060] = canonical_bg
    a_1944[250:400, 40:780] = canonical_bg
    b_1944[250:400, 40:780] = canonical_bg
    a_1944[250:400, 1380:1880] = canonical_bg
    b_1944[250:400, 1380:1880] = canonical_bg
    a_2090[460:615, 50:870] = canonical_bg
    b_2090[460:615, 50:870] = canonical_bg

    font = load_font(22)
    total = END_FRAME - START_FRAME
    print(f"Rendering COMPLETE Phase 4 ({total} frames, {START_FRAME}..{END_FRAME-1}, 33.17s)...", flush=True)

    for idx, n in enumerate(range(START_FRAME, END_FRAME)):
        src = read_rgb(SRC_FRAMES / f"{n:05d}.png")
        if n < 1467:
            use_b = ((n - 1401) // 6) % 2 == 1
            out = (b_1440 if use_b else a_1440).copy()
            out[470:615, 40:1110] = src[470:615, 40:1110]
        elif n < 1543:
            use_b = ((n - 1467) // 6) % 2 == 1
            out = (b_1512 if use_b else a_1512).copy()
            out[520:625, 1000:1915] = src[520:625, 1000:1915]
        elif n < 1585:
            use_b = ((n - 1543) // 6) % 2 == 1
            out = (b_1548 if use_b else a_1548).copy()
            out[150:560, 180:330] = src[150:560, 180:330]
        elif n < 1631:
            use_b = ((n - 1585) // 6) % 2 == 1
            out = (b_1608 if use_b else a_1608).copy()
            out[150:610, 1580:1730] = src[150:610, 1580:1730]
        elif n < 1708:
            use_b = ((n - 1631) // 6) % 2 == 1
            out = (b_1680 if use_b else a_1680).copy()
            out[60:550, 840:1060] = src[60:550, 840:1060]
        elif n < 1776:
            # Staggered vertical cream profile panels with TRUE A/B boiling-line redraws!
            use_b = ((n - 1732) // 6) % 2 == 1
            cur_1752 = b_1752 if use_b else a_1752
            gen_left = a_1728 if n < 1732 else cur_1752
            out = paste_panel(src, gen_left, (150, 40, 790, 945), canonical_bg)
            if n >= 1749:
                out = paste_panel(out, cur_1752, (1130, 40, 1785, 945), canonical_bg)
        elif n < 1850:
            out = src.copy()
        elif n < 1930:
            # V3-#12: S40 Full dynamic bare-hand juggling toss with BOTH smear frames (1851 & 1870)!
            if n < 1854 and a_1851_smear is not None:
                out = a_1851_smear.copy()
            elif n < 1857:
                out = a_1855.copy()
            elif n < 1865:
                out = a_1862.copy()
            elif n < 1871:
                # 1865..1870: Exact original sweeping toss smear recolored cleanly to Max's bare skin + brick-red flannel!
                out = recolor_mid_hands(src)
                # Keep right vertical lyric 100% untouched
                out[:, 1740:] = src[:, 1740:]
            elif n < 1882:
                out = a_1875_noball.copy()
                bm = extract_src_yellow_ball(src)
                out[bm] = src[bm]
                out[:, 1740:] = src[:, 1740:]
            else:
                out = src.copy()
        elif n < 2007:
            if n < 1994:
                use_b = ((n - 1930) // 6) % 2 == 1
                out = (b_1944 if use_b else a_1944).copy()
            else:
                # 1994..2006: Flannel Max pointing index finger DIRECTLY FORWARD toward the viewer!
                out = a_2001.copy()
            out[250:400, 40:780] = src[250:400, 40:780]
            out[250:400, 1380:1880] = src[250:400, 1380:1880]
        elif n < 2042:
            out = paste_panel(src, a_2016, (470, 200, 1440, 840), canonical_bg)
        elif n < 2081:
            out = src.copy()
        elif n < 2127:
            use_b = ((n - 2081) // 6) % 2 == 1
            out = (b_2090 if use_b else a_2090).copy()
            out[460:615, 50:870] = src[460:615, 50:870]
        elif n < 2139:
            out = src.copy()
        elif n < 2169:
            # V3-#13: 2139..2149 open-eye -> 2150..2159 cute puckered lips blowing banner -> 2160..2168 gentle closed-eye!
            # Keep blown banner paper shards in their authentic warm golden color (NOT blue!) and strictly protect face!
            if n < 2150:
                out = a_2145.copy()
            elif n < 2160:
                out = (a_2153_blow if a_2153_blow is not None else a_2145).copy()
            else:
                out = a_2165.copy()
            bmask = banner_box_mask(src, [(320, 320, 1300, 700)])
            out[bmask] = src[bmask]
            # Copy blown golden paper shards cleanly on the left (x < 1320) in original warm gold!
            shards = extract_butterflies(src)
            shards[bmask] = False
            shards[:, 1320:] = False
            out[shards] = src[shards]
        else:
            # S47 interlude: keep original warm golden blown shards & vertical lyrics 100% pure (ZERO blue-tinted kanji!)
            out = src.copy()

        Image.fromarray(out).save(OUT_FRAMES / f"{idx:05d}.png")

        cmp = Image.new("RGB", (1920, 580), "#14161d")
        cmp.paste(Image.fromarray(src).resize((960, 540), Image.Resampling.LANCZOS), (0, 40))
        cmp.paste(Image.fromarray(out).resize((960, 540), Image.Resampling.LANCZOS), (960, 40))
        d = ImageDraw.Draw(cmp)
        d.text((14, 7), f"本家原片  Frame {n:04d} ({n/FPS:.2f}s)", fill="#e5e7eb", font=font)
        d.text((974, 7), f"麦克斯《魔术之心》Phase 4 (58s-91s)  Frame {n:04d}", fill="#86efac", font=font)
        cmp.save(cmp_dir / f"{idx:05d}.png")

        if (idx + 1) % 160 == 0 or idx + 1 == total:
            print(f"  rendered {idx + 1}/{total}", flush=True)

    ss = START_FRAME / FPS
    dur = total / FPS
    out_mp4 = REVIEW_DIR / "max_phase4_058_091s_1080p.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(OUT_FRAMES / "%05d.png"),
        "-ss", f"{ss:.6f}", "-t", f"{dur:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(out_mp4),
    ], check=True)

    cmp_mp4 = REVIEW_DIR / "compare_phase4_058_091s_side_by_side.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(cmp_dir / "%05d.png"),
        "-ss", f"{ss:.6f}", "-t", f"{dur:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(cmp_mp4),
    ], check=True)

    print(f"DONE COMPLETE Phase 4! Main: {out_mp4}")
    print(f"DONE COMPLETE Phase 4 Compare: {cmp_mp4}")


if __name__ == "__main__":
    main()
