"""V5 final native-artwork patcher: zero OpenCV face/outfit hacking!
Directly composites all 6 freshly approved 2.7K native artworks with exact single-frame timing,
plus fixes the 3470 bottom-right butterfly/lyric mask overlap.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, r"F:\ai-pv\max-project\tools")
import build_phase6 as p6mod
import v3_fast_patch_all as vp
from color_unify import sample_src_burgundy, unify_burgundy_bg, unify_character_palette, unify_cream_paper

ROOT = Path(r"F:\ai-pv\max-project")
FULL = ROOT / "assets" / "full"
STRESS = ROOT / "assets" / "stress-test"
V2 = ROOT / "assets" / "v2_polish"
V5 = ROOT / "assets" / "v5_polish"
W, H = 1920, 1080
BLUE_MORPHO = np.array([99, 197, 242], dtype=np.uint8)


def main() -> None:
    bg = sample_src_burgundy(vp.src_im(912))

    def prep(
        p: Path,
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
        im = unify_burgundy_bg(im, bg)
        if cream_src is not None:
            im = unify_cream_paper(im, vp.src_im(cream_src))
        return im

    p1_dir = ROOT / "frames" / "phase1-2-opening"
    p3_dir = ROOT / "frames" / "phase3-full"
    p4_dir = ROOT / "frames" / "phase4-full"
    p6_dir = ROOT / "frames" / "phase6-full"

    # 1. [0023..0085] Blue card bare hand TRUE A/B with matched angular plaid cuff (v5_0048_b)
    print("[1/6] Patching 0023..0085 (hand_0048 A + v5_0048_b B, matched cuff)...", flush=True)
    h_0048 = prep(FULL / "hand_0048.png", flannel=True, cream_src=48)
    h_0048_b = prep(V5 / "v5_0048_b.jpeg", flannel=True, cream_src=54)
    for n in range(23, 86):
        src = vp.src_im(n)
        use_b = ((n - 23) // 6) % 2 == 1
        out = (h_0048_b if use_b else h_0048).copy()
        out[850:, :] = src[850:, :]
        vp.save_pair(p1_dir, n, n, src, out, "麦克斯《魔术之心》0-33s 联播预览")

    # 2. [0958..0981] Native open eyes (max_00960_casual_final_clean) <-> native closed smile eyes (v5_0966_blink)!
    print("[2/6] Patching 0958..0981 (TRUE native blink: open -> v5_0966_blink -> open)...", flush=True)
    a_0960_open = prep(STRESS / "max_00960_casual_final_clean.png", hoodie=True, flannel=False, pink=True, fawn=True)
    b_0966_blink = prep(V5 / "v5_0966_blink.jpeg", hoodie=True, flannel=False, pink=True, fawn=True)
    # Clean left banner zone on both base frames
    a_0960_open[:, :620] = bg
    b_0966_blink[:, :620] = bg
    for n in range(958, 982):
        src = vp.src_im(n)
        out = (b_0966_blink if 964 <= n <= 974 else a_0960_open).copy()
        bm = vp.banner_box(src, [(0, 0, 620, H)])
        out[bm] = src[bm]
        vp.save_pair(p3_dir, n - 787, n, src, out, "麦克斯《魔术之心》Phase 3 完整版 (33s-58s)")

    # 3. [1543..1584] Native side-profile paper cup TRUE A/B (max_1548 + v5_1548_b, ZERO splicing!)
    print("[3/6] Patching 1543..1584 (native max_1548 A + v5_1548_b B, zero seams)...", flush=True)
    a_1548 = prep(FULL / "max_1548.png", hoodie=True, flannel=False, pink=True)
    b_1548 = prep(V5 / "v5_1548_b.jpeg", hoodie=True, flannel=False, pink=True)
    a_1548[150:560, 180:330] = bg
    b_1548[150:560, 180:330] = bg
    for n in range(1543, 1585):
        src = vp.src_im(n)
        out = (b_1548 if ((n - 1543) // 6) % 2 == 1 else a_1548).copy()
        out[150:560, 180:330] = src[150:560, 180:330]
        vp.save_pair(p4_dir, n - 1401, n, src, out, "麦克斯《魔术之心》Phase 4 (58s-91s)")

    # 4. [1585..1630] Native raised paper cup Flannel TRUE A/B (max_1608 + v5_1608_b, ZERO face-swapping!)
    print("[4/6] Patching 1585..1630 (native max_1608 A + v5_1608_b B, crisp eyes)...", flush=True)
    a_1608 = prep(FULL / "max_1608.png", flannel=True)
    b_1608 = prep(V5 / "v5_1608_b.jpeg", flannel=True)
    a_1608[150:610, 1580:1730] = bg
    b_1608[150:610, 1580:1730] = bg
    for n in range(1585, 1631):
        src = vp.src_im(n)
        out = (b_1608 if ((n - 1585) // 6) % 2 == 1 else a_1608).copy()
        out[150:610, 1580:1730] = src[150:610, 1580:1730]
        vp.save_pair(p4_dir, n - 1401, n, src, out, "麦克斯《魔术之心》Phase 4 (58s-91s)")

    # 5. [3356..3396] Native 4-beat sofa look-around strictly matching source frame-by-frame:
    #    3356..3365 front -> 3366..3373 RIGHT (v5_3368_lookright) -> 3374..3379 LEFT -> 3380..3381 RIGHT -> 3382..3396 LEFT!
    print("[5/6] Patching 3356..3396 (native front -> RIGHT -> LEFT -> RIGHT -> LEFT)...", flush=True)
    a_3360_front = prep(FULL / "max_3360_awake.png", hoodie=True, flannel=False, pink=True, jeans=True, fawn=True)
    a_3368_right = prep(V5 / "v5_3368_lookright.jpeg", hoodie=True, flannel=False, pink=True, jeans=True, fawn=True)
    a_3386_left = prep(V2 / "v2_3386_lookleft.png", hoodie=True, flannel=False, pink=True, jeans=True, fawn=True)

    med_3321, txt_3321 = p6mod.static_lyric_layer([3322, 3330, 3338, 3348, 3360, 3375, 3392], [(0, 0, 1520, 175)])
    med_3360b, txt_3360b = p6mod.static_lyric_layer([3360, 3370, 3380, 3388, 3394], [(1150, 875, 1920, 1080)], thin_strokes_only=True)
    comb_3360 = txt_3321 | txt_3360b
    for n in range(3356, 3397):
        src = vp.src_im(n)
        if n <= 3365:
            out = a_3360_front.copy()
        elif n <= 3373:
            out = a_3368_right.copy()
        elif n <= 3379:
            out = a_3386_left.copy()
        elif n <= 3381:
            out = a_3368_right.copy()
        else:
            out = a_3386_left.copy()
        bf = p6mod.gold_butterflies_mask(src, [(480, 500, 1450, 1065), (0, 740, 740, 1080)]) & (~comb_3360)
        out[bf] = BLUE_MORPHO
        cur_top = p6mod.gold_text_mask(src, [(0, 0, 1520, 175)]) & txt_3321
        cur_bot = p6mod.gold_text_mask(src, [(1150, 875, 1920, 1080)]) & txt_3360b
        out[cur_top] = med_3321[cur_top]
        out[cur_bot] = med_3360b[cur_bot]
        vp.save_pair(p6_dir, n - 2785, n, src, out, "麦克斯《魔术之心》Phase 6 大结局 (116s-157s)")

    # 6. [3397..3477] Native clean card_3408 (v5_3408_card) + card_3432 (v2_3432_softgaze), exact cuts 3417 & 3457,
    #    and thin_strokes_only=True on bottom lyrics so bottom-right blue butterfly is NEVER sliced half-gold!
    print("[6/6] Patching 3397..3477 (native v5_3408_card + exact gaze cuts + clean blue butterfly)...", flush=True)
    a_3408 = prep(V5 / "v5_3408_card.jpeg", hoodie=True, flannel=False, pink=True, cream_src=3408)
    a_3432 = prep(V2 / "v2_3432_softgaze.png", hoodie=True, flannel=False, pink=True, cream_src=3432)

    ref_box = p6mod.find_vertical_frame_box(vp.src_im(3408)) or (1465, 38, 442, 656)
    rx, ry, rw, rh = ref_box
    b3408 = p6mod.find_vertical_frame_box(a_3408) or ref_box
    x08, y08, w08, h08 = b3408
    card_3408 = cv2.resize(a_3408[y08:y08 + h08, x08:x08 + w08], (rw, rh), interpolation=cv2.INTER_AREA)

    b3432 = p6mod.find_vertical_frame_box(a_3432) or p6mod.find_vertical_frame_box(vp.src_im(3432))
    x32, y32, w32, h32 = b3432
    card_3432 = cv2.resize(a_3432[y32:y32 + h32, x32:x32 + w32], (rw, rh), interpolation=cv2.INTER_AREA)

    # Use thin_strokes_only=True so solid butterfly wings overlapping bottom lyrics are NEVER protected as gold text!
    med_3408_top, txt_3408_top = p6mod.static_lyric_layer([3405, 3420, 3435, 3450, 3465, 3474], [(0, 0, 1340, 175)], thin_strokes_only=True)
    med_3408_bot, txt_3408_bot = p6mod.static_lyric_layer([3454, 3460, 3466, 3472, 3476], [(450, 880, 1920, 1080)], thin_strokes_only=True)
    comb_3408 = txt_3408_top | txt_3408_bot

    for n in range(3397, 3478):
        src = vp.src_im(n)
        out = np.full((H, W, 3), bg, dtype=np.uint8)
        # Exact source timing: 3397..3416 open -> 3417..3456 soft lowered gaze -> 3457..3477 open!
        active_card = card_3432 if (3417 <= n <= 3456) else card_3408
        box = p6mod.find_vertical_frame_box(src)
        if box is not None:
            bx, by, bw, bh = box
            px0 = max(0, min(W - rw, (bx + bw // 2) - rw // 2))
            py0 = max(0, min(H - rh, by))
        else:
            px0, py0 = rx, ry
        out[py0:py0 + rh, px0:px0 + rw] = active_card
        excl = [(max(0, px0 - 10), max(0, py0 - 10), min(W, px0 + rw + 10), min(H, py0 + rh + 10))]
        bf = p6mod.gold_butterflies_mask(src, excl) & (~comb_3408)
        out[bf] = BLUE_MORPHO
        cur_t = p6mod.gold_text_mask(src, [(0, 0, 1340, 175)]) & txt_3408_top
        cur_b = p6mod.gold_text_mask(src, [(450, 880, 1920, 1080)]) & txt_3408_bot
        out[cur_t] = med_3408_top[cur_t]
        out[cur_b] = med_3408_bot[cur_b]
        vp.save_pair(p6_dir, n - 2785, n, src, out, "麦克斯《魔术之心》Phase 6 大结局 (116s-157s)")

    # Build 8-cell final visual inspection sheet (4x2)
    checks = [
        ("0044 v5_0048_b (cuff)", p1_dir / "00044.png"),
        ("0958 open eyes", p3_dir / f"{958 - 787:05d}.png"),
        ("0966 v5_0966_blink", p3_dir / f"{966 - 787:05d}.png"),
        ("1577 v5_1548_b", p4_dir / f"{1577 - 1401:05d}.png"),
        ("1628 v5_1608_b", p4_dir / f"{1628 - 1401:05d}.png"),
        ("3368 v5_3368_lookright", p6_dir / f"{3368 - 2785:05d}.png"),
        ("3420 soft gaze (clean)", p6_dir / f"{3420 - 2785:05d}.png"),
        ("3470 open + full blue bf", p6_dir / f"{3470 - 2785:05d}.png"),
    ]
    cw, ch = 640, 360
    canvas = Image.new("RGB", (4 * cw, 2 * ch), (18, 18, 18))
    draw = ImageDraw.Draw(canvas)
    for i, (lbl, path) in enumerate(checks):
        r, c = divmod(i, 4)
        pil = Image.open(path).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        canvas.paste(pil, (c * cw, r * ch))
        draw.rectangle([c * cw, r * ch, c * cw + 290, r * ch + 30], fill=(0, 0, 0))
        draw.text((c * cw + 8, r * ch + 6), lbl, fill=(100, 255, 160))
    out_qc = ROOT / "review" / "final-qc" / "qc_v5_final_render.jpg"
    canvas.save(out_qc, quality=92)
    print(f"ALL 6 V5 NATIVE PATCHES DONE! QC sheet saved -> {out_qc}", flush=True)


if __name__ == "__main__":
    main()
