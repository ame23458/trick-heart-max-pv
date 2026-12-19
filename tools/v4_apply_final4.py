"""Apply the final 4 V4 approved artworks into frames/phase*-full/ and compare/,
and generate `qc_v4_final_render.jpg` for visual sign-off before final master encode.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, r"F:\ai-pv\max-project\tools")
import build_phase3 as p3mod
import build_phase6 as p6mod
import v3_fast_patch_all as vp
from color_unify import sample_src_burgundy, unify_burgundy_bg, unify_character_palette, unify_cream_paper

ROOT = Path(r"F:\ai-pv\max-project")
FULL = ROOT / "assets" / "full"
V2 = ROOT / "assets" / "v2_polish"
V4 = ROOT / "assets" / "v4_polish"
W, H = 1920, 1080


def main() -> None:
    bg = sample_src_burgundy(vp.src_im(912))
    dark_bg = np.median(vp.src_im(2880)[:100, :100].reshape(-1, 3), axis=0).astype(np.uint8)

    def prep(
        p: Path,
        target_bg=None,
        hoodie: bool = False,
        flannel: bool = True,
        pink: bool = False,
        jeans: bool = False,
        fawn: bool = False,
        cream_src: int | None = None,
    ) -> np.ndarray:
        im = unify_character_palette(
            vp.read_rgb(p),
            lock_hair=True,
            lock_flannel=flannel,
            lock_skin=True,
            lock_hoodie=hoodie,
            lock_pink_tee=pink,
            lock_jeans=jeans,
            lock_fawn=fawn,
        )
        im = unify_burgundy_bg(im, bg if target_bg is None else target_bg)
        if cream_src is not None:
            im = unify_cream_paper(im, vp.src_im(cream_src))
        return im

    p1_dir = ROOT / "frames" / "phase1-2-opening"
    p3_dir = ROOT / "frames" / "phase3-full"
    p4_dir = ROOT / "frames" / "phase4-full"
    p6_dir = ROOT / "frames" / "phase6-full"

    # 1. [0599..0620] 3-stage catching coin animation:
    #    591..598 fist (already rendered) -> 599..604 half-open hand_0600 -> 605..620 flat open palm v4_0606_hand!
    print("[1/4] Patching 0599..0620 (3-stage hand opening -> v4_0606_hand)...", flush=True)
    h_0600 = prep(FULL / "hand_0600.png", flannel=True)
    h_0606 = prep(V4 / "v4_0606_hand.png", flannel=True)
    # Clean left lyric zone on base assets so source lyrics paste cleanly
    h_0600[:, :820] = bg
    h_0606[:, :820] = bg
    for n in range(599, 621):
        src = vp.src_im(n)
        out = (h_0600 if n < 605 else h_0606).copy()
        out[:, :820] = src[:, :820]
        vp.save_pair(p1_dir, n, n, src, out, "麦克斯《魔术之心》0-33s 联播预览")

    # 2. [1059..1064] Bare-hand two-finger card-flip readiness pose (v4_1060_flip) right before smoke puff (1065)!
    print("[2/4] Patching 1059..1064 (v4_1060_flip two-finger prep pose)...", flush=True)
    h_1060 = prep(V4 / "v4_1060_flip.png", flannel=True)
    # Clean baked lyric zones on h_1060 (top & bottom-right)
    h_1060[0:215, 0:1250] = bg
    h_1060[830:1080, 1050:1920] = bg
    for n in range(1059, 1065):
        src = vp.src_im(n)
        out = h_1060.copy()
        lm = p3mod.gold_lyrics_mask(src, [(0, 0, 1250, 210), (1050, 840, W, H)])
        out[lm] = src[lm]
        vp.save_pair(p3_dir, n - 787, n, src, out, "麦克斯《魔术之心》Phase 3 完整版 (33s-58s)")

    # 3. [1467..1542] Matched TRUE A/B paper-cup phone: max_1512.png (A) + v4_1512_b_match.png (B)
    print("[3/4] Patching 1467..1542 (max_1512 A + v4_1512_b_match B, matched natural bangs)...", flush=True)
    a_1512 = prep(FULL / "max_1512.png", flannel=True)
    b_1512 = prep(V4 / "v4_1512_b_match.png", flannel=True)
    a_1512[520:625, 1000:1915] = bg
    b_1512[520:625, 1000:1915] = bg
    for n in range(1467, 1543):
        src = vp.src_im(n)
        # Source toggles at 1472, 1478, 1484... -> ((n - 1466) // 6) % 2 == 1
        use_b = ((n - 1466) // 6) % 2 == 1
        out = (b_1512 if use_b else a_1512).copy()
        out[520:625, 1000:1915] = src[520:625, 1000:1915]
        vp.save_pair(p4_dir, n - 1401, n, src, out, "麦克斯《魔术之心》Phase 4 (58s-91s)")

    # 4. [2939..2969] TRUE 3-stage cinema-strip waking eyes:
    #    2939..2942 closed (v4_2940_closed) -> 2943..2950 half-open (v2_2948_half) -> 2951..2969 wide open (max_2939)
    print("[4/4] Patching 2939..2969 (3-stage waking eyes: closed -> half -> open)...", flush=True)
    a_2940_closed = prep(V4 / "v4_2940_closed.png", target_bg=dark_bg, flannel=True, cream_src=2940)
    a_2948_half = prep(V2 / "v2_2948_half.png", target_bg=dark_bg, flannel=True, cream_src=2947)
    a_2939_open = prep(FULL / "max_2939.png", target_bg=dark_bg, flannel=True, cream_src=2952)
    # Clean bottom lyric area so source golden lyrics stay sharp
    for im in (a_2940_closed, a_2948_half, a_2939_open):
        im[880:1050, 500:1420] = dark_bg
    for n in range(2939, 2970):
        src = vp.src_im(n)
        if n <= 2942:
            out = a_2940_closed.copy()
        elif n <= 2950:
            out = a_2948_half.copy()
        else:
            out = a_2939_open.copy()
        lm = p6mod.gold_text_mask(src, [(500, 880, 1420, 1050)])
        out[lm] = src[lm]
        vp.save_pair(p6_dir, n - 2785, n, src, out, "麦克斯《魔术之心》Phase 6 大结局 (116s-157s)")

    # Build 8-cell final visual inspection sheet (4x2)
    checks = [
        ("0599 half-open", p1_dir / "00599.png"),
        ("0606 v4_0606_hand", p1_dir / "00606.png"),
        ("1058 ace card", p3_dir / f"{1058 - 787:05d}.png"),
        ("1060 v4_1060_flip", p3_dir / f"{1060 - 787:05d}.png"),
        ("1510 1512-A (orig)", p4_dir / f"{1510 - 1401:05d}.png"),
        ("1516 1512-B (v4 match)", p4_dir / f"{1516 - 1401:05d}.png"),
        ("2940 v4_2940_closed", p6_dir / f"{2940 - 2785:05d}.png"),
        ("2947 half -> 2955 open", p6_dir / f"{2947 - 2785:05d}.png"),
    ]
    cw, ch = 640, 360
    cols, rows = 4, 2
    canvas = Image.new("RGB", (cols * cw, rows * ch), (18, 18, 18))
    draw = ImageDraw.Draw(canvas)
    for i, (lbl, path) in enumerate(checks):
        r, c = divmod(i, cols)
        pil = Image.open(path).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        canvas.paste(pil, (c * cw, r * ch))
        draw.rectangle([c * cw, r * ch, c * cw + 260, r * ch + 30], fill=(0, 0, 0))
        draw.text((c * cw + 8, r * ch + 6), lbl, fill=(100, 255, 160))

    out_qc = ROOT / "review" / "final-qc" / "qc_v4_final_render.jpg"
    out_qc.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_qc, quality=92)
    print(f"ALL 4 FINAL V4 PATCHES APPLIED! QC sheet saved -> {out_qc}", flush=True)


if __name__ == "__main__":
    main()
