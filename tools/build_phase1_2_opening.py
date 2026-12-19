"""Composite and encode Phase 1 + Phase 2 Opening + First Chorus (frames 0..787, 0.0s-32.79s) with genuine A/B cel redraws, bare hands, and pure-flat Blue Morpho butterflies."""
from __future__ import annotations

import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from color_unify import sample_src_burgundy, unify_burgundy_bg, unify_character_palette, unify_cream_paper

PROJECT_ROOT = Path(r"F:\ai-pv\max-project")
SRC_VIDEO = PROJECT_ROOT / "source" / "trick-heart-1080p.mp4"
SRC_FRAMES = PROJECT_ROOT / "frames" / "source"
FULL_ASSETS = PROJECT_ROOT / "assets" / "full"
POLISH_ASSETS = PROJECT_ROOT / "assets" / "polish"
V2_ASSETS = PROJECT_ROOT / "assets" / "v2_polish"
S17_ASSETS = PROJECT_ROOT / "assets" / "chorus-s17"
S17_RENDERED = PROJECT_ROOT / "frames" / "sample-s17-true-ab"
OUT_FRAMES = PROJECT_ROOT / "frames" / "phase1-2-opening"
REVIEW_DIR = PROJECT_ROOT / "review" / "phases"
FFMPEG = Path(r"F:\ai-pv\tools\ffmpeg\ffmpeg.exe")

W, H = 1920, 1080
FPS = 24
END_FRAME = 787  # 0..786 (32.792s)

SKIN_RGB = np.array([255, 224, 212], dtype=np.uint8)
FLANNEL_CUFF_RGB = np.array([192, 75, 81], dtype=np.uint8)
HOODIE_GRAY_RGB = np.array([186, 186, 190], dtype=np.uint8)


def read_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        if rgb.size != (W, H):
            rgb = rgb.resize((W, H), Image.Resampling.LANCZOS)
        return np.asarray(rgb, dtype=np.uint8)


def recolor_hands_frame(src: np.ndarray, n: int) -> np.ndarray:
    """Convert magician's white gloves -> bare skin, yellow cuffs -> brick-red flannel cuffs, purple hoodie -> light-gray hoodie."""
    out = src.copy()
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)

    # Orange-yellow magician cuffs (high R, mid G, low B)
    is_cuff = (r > 215) & (g > 115) & (g < 195) & (b < 75)
    # Exclude golden coin / lyrics (coins are tiny or in specific bands; cuffs are large connected blobs)
    num, lbl, stats, _ = cv2.connectedComponentsWithStats(is_cuff.astype(np.uint8), 8)
    cuff_mask = np.zeros((H, W), dtype=bool)
    for i in range(1, num):
        if stats[i, cv2.CC_STAT_AREA] >= 900:
            cuff_mask |= (lbl == i)
    out[cuff_mask] = FLANNEL_CUFF_RGB

    # White/light-gray gloves: near-neutral bright gray-white (excluding cream paper box which has R>G>B by 15+)
    # In Trick Heart, gloves are RGB ~(235..255, 235..255, 235..255) with |R-B| < 14
    is_glove = (r > 215) & (g > 215) & (b > 215) & (np.abs(r - b) < 14) & (np.abs(r - g) < 10)
    # Keep card edges / pure white card border if any; in S01/S03 card is blue, in S07/S15 only glove is neutral white
    out[is_glove] = SKIN_RGB

    # Purple-gray casual hoodie sleeve in S07 (393..444): RGB ~(165..185, 160..178, 182..205) where B > R+10
    if 393 <= n < 444:
        is_purple_hoodie = (b > r + 8) & (r > 135) & (r < 205) & (g > 130) & (g < 195) & (b > 155)
        out[is_purple_hoodie] = HOODIE_GRAY_RGB

    return out


def bg_color(src: np.ndarray) -> np.ndarray:
    return np.median(src[50:150, 50:200].reshape(-1, 3), axis=0).astype(np.uint8)


def zoom_pan(im: np.ndarray, scale: float = 1.0, dx: float = 0.0, dy: float = 0.0, border_rgb: np.ndarray | None = None) -> np.ndarray:
    cx, cy = W * 0.5, H * 0.5
    m = np.float32([[scale, 0.0, cx * (1.0 - scale) + dx], [0.0, scale, cy * (1.0 - scale) + dy]])
    bv = tuple(int(c) for c in (border_rgb if border_rgb is not None else im[10, 10]))
    return cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=bv)


def paste_inside_cream_panels(src: np.ndarray, gen: np.ndarray, bg: np.ndarray) -> np.ndarray:
    """Replace only the interior of visible cream rectangular portrait panels (keeps original borders, lyrics, and appearance timing!)."""
    # Cream panels are bright warm areas far from canonical burgundy bg
    nonbg = (np.max(np.abs(src.astype(np.int16) - bg.astype(np.int16)), axis=2) > 45).astype(np.uint8) * 255
    # Restrict above bottom subtitle line (y < 860 for S02, full height for S05)
    num, lbl, stats, _ = cv2.connectedComponentsWithStats(nonbg, 8)
    mask = np.zeros((H, W), dtype=np.uint8)
    for i in range(1, num):
        area = stats[i, cv2.CC_STAT_AREA]
        w_box = stats[i, cv2.CC_STAT_WIDTH]
        h_box = stats[i, cv2.CC_STAT_HEIGHT]
        if area > 120000 and w_box > 350 and h_box > 250:
            # Fill interior of panel contour (eroded 5px so original hand-drawn black border stays 100% intact)
            comp = (lbl == i).astype(np.uint8) * 255
            cs, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(mask, cs, -1, 255, -1)
    if not mask.any():
        return src.copy()
    inner = cv2.erode(mask, np.ones((7, 7), np.uint8))
    alpha = cv2.GaussianBlur(inner.astype(np.float32) / 255.0, (3, 3), 0.5)[..., None]
    out = src.astype(np.float32) * (1.0 - alpha) + gen.astype(np.float32) * alpha
    return np.clip(out, 0, 255).astype(np.uint8)


def render_s04_dual(src: np.ndarray, gen: np.ndarray) -> np.ndarray:
    """Composite S04 (240..325) while preserving dynamic bottom-left lyric card '開幕で' when it appears."""
    out = gen.copy()
    # Copy left edge (x < 400) from src so '開幕で' card appears at exact original frame!
    out[:, :400] = src[:, :400]
    # Copy right lyric strip '今夜も星のような' cleanly from src
    out[:620, 1650:] = src[:620, 1650:]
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

    canonical_bg = sample_src_burgundy(read_rgb(SRC_FRAMES / "00264.png"))
    print(f"Canonical source burgundy RGB: {canonical_bg.tolist()}", flush=True)

    def prep(path: Path, cream_src: int | None = None, lock_hoodie: bool = False, lock_pink_tee: bool = False) -> np.ndarray:
        im = unify_character_palette(
            read_rgb(path),
            lock_hair=True,
            lock_flannel=True,
            lock_skin=True,
            lock_hoodie=lock_hoodie,
            lock_pink_tee=lock_pink_tee,
        )
        im = unify_burgundy_bg(im, canonical_bg)
        if cream_src is not None:
            im = unify_cream_paper(im, read_rgb(SRC_FRAMES / f"{cream_src:05d}.png"))
        return im

    a_0096 = prep(FULL_ASSETS / "max_0096.png", cream_src=96, lock_hoodie=True, lock_pink_tee=True)
    b_0096 = prep(FULL_ASSETS / "max_0096_b.png", cream_src=102, lock_hoodie=True, lock_pink_tee=True)
    a_0264 = prep(FULL_ASSETS / "max_0264.png", lock_hoodie=True, lock_pink_tee=True)
    b_0264 = prep(FULL_ASSETS / "max_0264_b.png", lock_hoodie=True, lock_pink_tee=True)
    a_0325 = prep(FULL_ASSETS / "max_0325.png", cream_src=360, lock_hoodie=True, lock_pink_tee=True)
    h_0048 = prep(FULL_ASSETS / "hand_0048.png", cream_src=48)
    h_0048_b = prep(V2_ASSETS / "v2_0048_b.png", cream_src=54)
    h_0212 = prep(V2_ASSETS / "v2_0212_open.png", cream_src=212)
    h_0415 = prep(FULL_ASSETS / "hand_0415.png", cream_src=415, lock_hoodie=True)
    h_0415_b = prep(V2_ASSETS / "v2_0415_b.png", cream_src=421, lock_hoodie=True)
    # V3-#1: Lock top-left flannel sleeve cuff proportions between A & B so cuff size never jumps!
    yy4, xx4 = np.mgrid[0:H, 0:W]
    cuff_lock = (yy4 < 310) & (xx4 < 590) & ((xx4 + yy4) < 710)
    cuff_alpha = cv2.GaussianBlur(cuff_lock.astype(np.float32), (11, 11), 2.5)[..., None]
    h_0415_b = np.clip(h_0415_b.astype(np.float32) * (1.0 - cuff_alpha) + h_0415.astype(np.float32) * cuff_alpha, 0, 255).astype(np.uint8)
    h_0547_fist = prep(V2_ASSETS / "v2_0547_fist.png")
    h_0556_half = prep(V2_ASSETS / "v2_0556_half.png")
    h_0560 = prep(FULL_ASSETS / "hand_0560.png")
    h_0592_fist = prep(V2_ASSETS / "v2_0592_fist.png")
    h_0600 = prep(FULL_ASSETS / "hand_0600.png")
    a_0444 = prep(POLISH_ASSETS / "fix_0444_sneakers.png", lock_hoodie=True)
    a_0449 = prep(FULL_ASSETS / "max_0449.png")
    a_0456 = prep(FULL_ASSETS / "max_0456.png", lock_hoodie=True)
    a_0459 = prep(FULL_ASSETS / "max_0459.png", lock_hoodie=True)
    a_0464 = prep(POLISH_ASSETS / "fix_0464_sneakers.png", lock_hoodie=True)
    a_0534_smear = prep(V2_ASSETS / "v2_0534_smear.png")
    a_0535_clean = prep(V2_ASSETS / "v2_0535_clean.png")
    a_0540 = prep(FULL_ASSETS / "max_0540.png")
    a_0624 = prep(S17_ASSETS / "max_0624.png")
    a_0625_tap = prep(V2_ASSETS / "v2_0625_tap.png")

    # Pre-clean h_0048 without its static tilted blue card so frames 163..192 can composite ONLY live melting blue liquid!
    h_0048_nocard = h_0048.copy()
    rh, gh, bh = h_0048.astype(np.int16).transpose(2, 0, 1)
    blue_card_old = (bh > rh + 32) & (bh > gh + 12) & (bh > 105)
    # Include thin white card border + black card outline strictly above fingertips (y < 515)
    blue_card_dil = cv2.dilate(blue_card_old.astype(np.uint8) * 255, np.ones((19, 19), np.uint8)) > 0
    # Protect Max's warm skin fingertips inside h_0048!
    skin_0048 = (rh > 228) & (gh > 195) & (gh < 240) & (bh > 185) & (bh < 232) & ((rh - gh) >= 10)
    skin_prot = cv2.dilate(skin_0048.astype(np.uint8) * 255, np.ones((7, 7), np.uint8)) > 0
    erase_card = blue_card_dil & (~skin_prot)
    erase_card[520:, :] = False
    cream_rgb_0048 = np.median(h_0048[360:440, 620:720].reshape(-1, 3), axis=0).astype(np.uint8)
    cream_box_0048 = np.zeros((H, W), dtype=bool)
    cream_box_0048[318:782, 584:1368] = True
    # Preserve top black frame border of cream box (y=314..324)
    top_border = (np.max(h_0048, axis=2) < 60)
    top_border[:310, :] = False
    top_border[330:, :] = False
    erase_card &= (~top_border)
    h_0048_nocard[erase_card & (~cream_box_0048)] = canonical_bg
    h_0048_nocard[erase_card & cream_box_0048] = cream_rgb_0048

    font = load_font(22)
    print(f"Rendering full opening + chorus 1 ({END_FRAME} frames, 32.79s)...", flush=True)

    for n in range(END_FRAME):
        src = read_rgb(SRC_FRAMES / f"{n:05d}.png")
        if n < 86:
            if n >= 23:
                # TRUE A/B boiling-line bare hand holding blue card every 6 frames + dynamic bottom lyrics!
                use_b = ((n - 23) // 6) % 2 == 1
                out = (h_0048_b if use_b else h_0048).copy()
                out[850:, :] = src[850:, :]
            else:
                out = recolor_hands_frame(src, n)
        elif n < 163:
            use_b = ((n - 86) // 6) % 2 == 1
            out = paste_inside_cream_panels(src, b_0096 if use_b else a_0096, canonical_bg)
        elif n < 240:
            if n < 193:
                # Keep AI bare hand + plaid cuff (h_0048_nocard) and overlay ONLY live melting blue card pixels (NEVER white glove finger!)
                out = h_0048_nocard.copy()
                out[850:, :] = src[850:, :]
                rs, gs, bs = src.astype(np.int16).transpose(2, 0, 1)
                blue_src = (bs > rs + 35) & (bs > gs + 15) & (bs > 105)
                # Tight 5px dilation keeps crisp black outline around melting blue card without touching white glove!
                blue_src = cv2.dilate(blue_src.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)) > 0
                blue_src[520:, :] = False
                # Never overwrite Max's warm bare fingertips
                blue_src &= (~skin_prot)
                out[blue_src] = src[blue_src]
            else:
                # 193..239: Clean open bare hand (v2_0212_open, all 4 borders intact & 0 baked blue) + live rising blue liquid!
                out = h_0212.copy()
                out[850:, :] = src[850:, :]
                rs, gs, bs = src.astype(np.int16).transpose(2, 0, 1)
                blue_src = (bs > rs + 35) & (bs > gs + 15) & (bs > 105)
                blue_src = cv2.dilate(blue_src.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)) > 0
                blue_src[510:, :] = False
                out[blue_src] = src[blue_src]
        elif n < 325:
            use_b = ((n - 240) // 6) % 2 == 1
            out = render_s04_dual(src, b_0264 if use_b else a_0264)
        elif n < 362:
            out = paste_inside_cream_panels(src, a_0325, canonical_bg)
        elif n < 393:
            out = src
        elif n < 444:
            # S07 reaching hands: TRUE A/B boiling-line every 6 frames (ZERO artificial zoom!) + crisp dynamic lyrics!
            use_b = ((n - 393) // 6) % 2 == 1
            out = (h_0415_b if use_b else h_0415).copy()
            out[480:, :240] = src[480:, :240]
            out[:420, 1680:] = src[:420, 1680:]
        elif n < 449:
            out = a_0444.copy()
            out[480:, :240] = src[480:, :240]
            out[:420, 1680:] = src[:420, 1680:]
        elif n < 454:
            out = a_0449
        elif n < 459:
            out = a_0456
        elif n < 464:
            out = a_0459
        elif n < 472:
            out = a_0464
        elif n < 534:
            out = src
        elif n < 546:
            # S14 3-beat fist punch: 534..536 authentic Max-proportion anime smear -> 537..539 clean cute fists -> 540..545 wide closed-eye fists!
            if n < 537:
                out = a_0534_smear.copy()
            elif n < 540:
                out = a_0535_clean.copy()
            else:
                out = a_0540.copy()
            out[:, :255] = src[:, :255]
            out[:, 1665:] = src[:, 1665:]
        elif n < 591:
            # S15 TRUE 3-stage opening left hand animation: fist (546..553) -> half-open (554..559) -> open palm (560..590)!
            if n < 554:
                out = h_0547_fist.copy()
            elif n < 560:
                out = h_0556_half.copy()
            else:
                out = h_0560.copy()
            out[:, 1060:] = src[:, 1060:]
        elif n < 621:
            # S16 TRUE 2-stage opening right hand animation: fist (591..598) -> open catching coin (599..620)!
            if n < 599:
                out = h_0592_fist.copy()
            else:
                out = h_0600.copy()
            out[:, :820] = src[:, :820]
        elif n < 625:
            out = a_0624.copy()
            # Keep left vertical lyric banner when present
            out[:, :360] = src[:, :360]
        elif n < 632:
            # S17 opening wand tap on coin (625..631) + live magic golden sparkle burst (627..631) + left lyric banner!
            out = a_0625_tap.copy()
            out[:, :360] = src[:, :360]
            if n >= 627:
                rs, gs, bs = src.astype(np.int16).transpose(2, 0, 1)
                spark = (rs > 228) & (gs > 185) & (gs < 238) & (bs > 105) & (bs < 185) & ((rs - bs) > 60)
                spark_zone = np.zeros((H, W), dtype=bool)
                spark_zone[180:880, 480:1160] = True
                sp = cv2.dilate((spark & spark_zone).astype(np.uint8) * 255, np.ones((3, 3), np.uint8)) > 0
                out[sp] = src[sp]
        else:
            # Reuse freshly rendered Phase 1 full true A/B S17 frames (632..786 -> 00008..00162)
            out = read_rgb(S17_RENDERED / f"{n - 624:05d}.png")

        Image.fromarray(out).save(OUT_FRAMES / f"{n:05d}.png")

        cmp = Image.new("RGB", (1920, 580), "#14161d")
        cmp.paste(Image.fromarray(src).resize((960, 540), Image.Resampling.LANCZOS), (0, 40))
        cmp.paste(Image.fromarray(out).resize((960, 540), Image.Resampling.LANCZOS), (960, 40))
        d = ImageDraw.Draw(cmp)
        d.text((14, 7), f"本家原片  Frame {n:04d} ({n/FPS:.2f}s)", fill="#e5e7eb", font=font)
        d.text((974, 7), f"麦克斯《魔术之心》0-33s 联播预览  Frame {n:04d}", fill="#86efac", font=font)
        cmp.save(cmp_dir / f"{n:05d}.png")

        if (n + 1) % 150 == 0 or n + 1 == END_FRAME:
            print(f"  rendered {n + 1}/{END_FRAME}", flush=True)

    dur_sec = END_FRAME / FPS
    out_mp4 = REVIEW_DIR / "max_opening_000_033s_1080p.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(OUT_FRAMES / "%05d.png"),
        "-ss", "0", "-t", f"{dur_sec:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(out_mp4),
    ], check=True)

    cmp_mp4 = REVIEW_DIR / "compare_opening_000_033s_side_by_side.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-framerate", str(FPS), "-start_number", "0", "-i", str(cmp_dir / "%05d.png"),
        "-ss", "0", "-t", f"{dur_sec:.6f}", "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(cmp_mp4),
    ], check=True)

    print(f"DONE 0-33s Opening+Chorus1! Main: {out_mp4}")
    print(f"DONE 0-33s Compare: {cmp_mp4}")


if __name__ == "__main__":
    main()
