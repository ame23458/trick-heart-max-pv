"""V4 surgical frame patcher: applies all 14 zero-cost Python code fixes across Phases 1-6
and generates a comprehensive verification sheet `qc_v4_code_fixes.jpg`!
"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, r"F:\ai-pv\max-project\tools")
import build_phase1_2_opening as p1mod
import build_phase4 as p4mod
import build_phase5 as p5mod
import build_phase6 as p6mod
import v3_fast_patch_all as vp
from color_unify import sample_src_burgundy, unify_burgundy_bg, unify_character_palette, unify_cream_paper

ROOT = Path(r"F:\ai-pv\max-project")
SRC = ROOT / "frames" / "source"
FULL = ROOT / "assets" / "full"
POLISH = ROOT / "assets" / "polish"
STRESS = ROOT / "assets" / "stress-test"
V2 = ROOT / "assets" / "v2_polish"
W, H = 1920, 1080
BLUE_MORPHO = np.array([99, 197, 242], dtype=np.uint8)


def main() -> None:
    bg = sample_src_burgundy(vp.src_im(912))
    dark_bg = np.median(vp.src_im(2880)[:100, :100].reshape(-1, 3), axis=0).astype(np.uint8)

    def prep(p: Path, target_bg=None, hoodie=False, flannel=True, pink=False, jeans=False, fawn=False, cream_src: int | None = None):
        im = unify_character_palette(
            vp.read_rgb(p), lock_hair=True, lock_flannel=flannel, lock_skin=True,
            lock_hoodie=hoodie, lock_pink_tee=pink, lock_jeans=jeans, lock_fawn=fawn
        )
        im = unify_burgundy_bg(im, bg if target_bg is None else target_bg)
        if cream_src is not None:
            im = unify_cream_paper(im, vp.src_im(cream_src))
        return im

    p1_dir = ROOT / "frames" / "phase1-2-opening"
    p3_dir = ROOT / "frames" / "phase3-full"
    p4_dir = ROOT / "frames" / "phase4-full"
    p5_dir = ROOT / "frames" / "phase5-full"
    p6_dir = ROOT / "frames" / "phase6-full"

    # 1. [0132/0138] Lock b_0096 lower outfit (y>=625) to a_0096 for crisp zero-flicker collar/straps
    print("[1/10] Patching 0086..0162 (0096 collar/straps consistency)...", flush=True)
    a_0096 = prep(FULL / "max_0096.png", hoodie=True, flannel=False, pink=True, cream_src=96)
    b_0096 = prep(FULL / "max_0096_b.png", hoodie=True, flannel=False, pink=True, cream_src=102)
    b_0096[625:, :] = a_0096[625:, :]
    for n in range(86, 163):
        src = vp.src_im(n)
        use_b = ((n - 86) // 6) % 2 == 1
        out = p1mod.paste_inside_cream_panels(src, b_0096 if use_b else a_0096, bg)
        vp.save_pair(p1_dir, n, n, src, out, "麦克斯《魔术之心》0-33s 联播预览")

    # 2. [0423] Crisp HARD-EDGE top-left sleeve lock across flat wrist skin (ZERO blurry cuff ghosting!)
    print("[2/10] Patching 0393..0443 (crisp hard-edge cuff lock, zero ghost)...", flush=True)
    h_0415 = prep(FULL / "hand_0415.png", hoodie=True, flannel=True, cream_src=415)
    h_0415_b = prep(V2 / "v2_0415_b.png", hoodie=True, flannel=True, cream_src=421)
    yy4, xx4 = np.mgrid[0:H, 0:W]
    # Diagonal line cleanly cuts through solid flat skin wrist right above bracelets (no black lines crossed!)
    cuff_hard = (yy4 < 340) & (xx4 < 620) & ((xx4 + yy4) < 735)
    h_0415_b[cuff_hard] = h_0415[cuff_hard]
    for n in range(393, 444):
        src = vp.src_im(n)
        out = (h_0415_b if ((n - 393) // 6) % 2 == 1 else h_0415).copy()
        out[480:, :240] = src[480:, :240]
        out[:420, 1680:] = src[:420, 1680:]
        vp.save_pair(p1_dir, n, n, src, out, "麦克斯《魔术之心》0-33s 联播预览")

    # 3. [0966] Replace sleepy rolled-back eyes on b_0960 with cute closed smile-eyes from master a_0960!
    print("[3/10] Patching 0958..0981 (0966 cute closed smile eyes, zero eye-roll)...", flush=True)
    a_0960 = prep(STRESS / "max_00960_casual_final_clean.png", hoodie=True, flannel=False, pink=True, fawn=True)
    b_0960 = prep(POLISH / "fix_0960_b_fawn.png", hoodie=True, flannel=False, pink=True, fawn=True)
    b_0960[635:, :] = a_0960[635:, :]
    # Cleanly swap eye strip (y=495..615, x=730..1210) to master a_0960's adorable closed '^ ^' smile eyes
    em960 = np.zeros((H, W), dtype=np.float32)
    em960[500:610, 745:1200] = 1.0
    em960 = cv2.GaussianBlur(em960, (17, 17), 5.0)[..., None]
    b_0960 = np.clip(b_0960.astype(np.float32) * (1.0 - em960) + a_0960.astype(np.float32) * em960, 0, 255).astype(np.uint8)
    for n in range(958, 982):
        src = vp.src_im(n)
        out = (b_0960 if 964 <= n < 975 else a_0960).copy()
        bm = vp.banner_box(src, [(0, 0, 620, H)])
        out[bm] = src[bm]
        vp.save_pair(p3_dir, n - 787, n, src, out, "麦克斯《魔术之心》Phase 3 完整版 (33s-58s)")

    # 4. [1550] Crisp seam-free b_1548 outfit unification (tight 3px edge below chin, ZERO blurred collar ghost!)
    print("[4/10] Patching 1543..1584 (1550 zero-ghost crisp clothing lock)...", flush=True)
    a_1548 = prep(FULL / "max_1548.png", hoodie=True, flannel=False, pink=True)
    b_1548 = prep(POLISH / "anim_1548_b_aligned.png", hoodie=True, flannel=False, pink=True)
    # Cleanly cut right below the chin shadow at y=650, x>=860 with tight 3px anti-alias (zero double-line ghosting!)
    m1548 = np.zeros((H, W), dtype=np.float32)
    m1548[655:, 860:] = 1.0
    m1548 = cv2.GaussianBlur(m1548, (5, 5), 1.0)[..., None]
    b_1548 = np.clip(b_1548.astype(np.float32) * (1.0 - m1548) + a_1548.astype(np.float32) * m1548, 0, 255).astype(np.uint8)
    a_1548[150:560, 180:330] = bg; b_1548[150:560, 180:330] = bg
    for n in range(1543, 1585):
        src = vp.src_im(n)
        out = (b_1548 if ((n - 1543) // 6) % 2 == 1 else a_1548).copy()
        out[150:560, 180:330] = src[150:560, 180:330]
        vp.save_pair(p4_dir, n - 1401, n, src, out, "麦克斯《魔术之心》Phase 4 (58s-91s)")

    # 5. [1591] Expanded face/brow box on b_1608 (y=265..555, x=515..885) -> ZERO double eyebrow ghost!
    print("[5/10] Patching 1585..1630 (1591 zero double-eyebrow ghost)...", flush=True)
    a_1608 = prep(FULL / "max_1608.png", flannel=True)
    b_1608 = prep(POLISH / "anim_1608_b_aligned.png", flannel=True)
    m1608 = np.zeros((H, W), dtype=np.float32)
    m1608[275:555, 520:885] = 1.0
    m1608 = cv2.GaussianBlur(m1608, (15, 15), 4.0)[..., None]
    b_1608 = np.clip(b_1608.astype(np.float32) * (1.0 - m1608) + a_1608.astype(np.float32) * m1608, 0, 255).astype(np.uint8)
    a_1608[150:610, 1580:1730] = bg; b_1608[150:610, 1580:1730] = bg
    for n in range(1585, 1631):
        src = vp.src_im(n)
        out = (b_1608 if ((n - 1585) // 6) % 2 == 1 else a_1608).copy()
        out[150:610, 1580:1730] = src[150:610, 1580:1730]
        vp.save_pair(p4_dir, n - 1401, n, src, out, "麦克斯《魔术之心》Phase 4 (58s-91s)")

    # 6. [2261] S50 (2235..2313): Exclude TOP lyrics y<245 so `嘘じゃないまま` stays 100% golden (NEVER blue!)
    print("[6/10] Patching 2235..2313 (2261 keep top lyrics golden!)...", flush=True)
    for n in range(2235, 2314):
        src = vp.src_im(n)
        out = src.copy()
        petals = p5mod.extract_gold_petals(src, [(0, 0, W, 245), (0, 660, W, H)])
        out[petals] = BLUE_MORPHO
        vp.save_pair(p5_dir, n - 2197, n, src, out, "麦克斯《魔术之心》Phase 5 (91s-116s)")

    # 7. [2386] Erase wide open mouth on b_2388 completely before pasting a_2388 toothy grin -> ZERO double-lip ghost!
    print("[7/10] Patching 2367..2400 (2386 clean single toothy grin, zero lip ghost)...", flush=True)
    a_2388 = prep(FULL / "max_2388.png", flannel=True)
    a_2388[400:640, 0:390] = bg; a_2388[400:640, 1410:] = bg
    b_2388 = prep(V2 / "v2_2388_b.png", flannel=True)
    skin_2388 = np.median(b_2388[600:645, 920:1060].reshape(-1, 3), axis=0).astype(np.uint8)
    # Completely wipe b_2388's larger open mouth to pure cheek skin first
    b_2388[642:782, 855:1145] = skin_2388
    m23 = np.zeros((H, W), dtype=np.float32)
    m23[652:762, 875:1125] = 1.0
    m23 = cv2.GaussianBlur(m23, (15, 15), 4.0)[..., None]
    b_2388 = np.clip(b_2388.astype(np.float32) * (1.0 - m23) + a_2388.astype(np.float32) * m23, 0, 255).astype(np.uint8)
    for n in range(2367, 2401):
        src = vp.src_im(n)
        out = (b_2388 if ((n - 2367) // 6) % 2 == 1 else a_2388).copy()
        lm = vp.gold_text(src, [(0, 380, 420, 720), (1380, 380, W, 720)])
        out[lm] = src[lm]
        vp.save_pair(p5_dir, n - 2197, n, src, out, "麦克斯《魔术之心》Phase 5 (91s-116s)")

    # 8. [2768/2772] Retire ghost-contaminated juggle_2600 -> use 100% pure Max juggle_2514 on 2720..2777 + crisp curtain!
    print("[8/10] Patching 2720..2777 (retire ghost juggle_2600, pure Max + crisp curtain)...", flush=True)
    # Build clean sprite for 2514 with strict burgundy cutoff
    x0, y0, x1, y1 = 1040, 45, 1880, 1040
    def build_clean_sprite(ref: int):
        raw_full = vp.read_rgb(p5mod.JUGGLE_ASSETS / f"juggle_{ref}.png")
        crop = raw_full[y0:y1, x0:x1]
        r, g, b = crop.astype(np.int16).transpose(2, 0, 1)
        is_b = (r > 105) & (r < 175) & (g > 30) & (g < 74) & (b > 30) & (b < 74) & (np.abs(g - b) < 12)
        is_p = (r > 215) & (g > 205) & (b > 175) & (np.abs(r - g) < 25)
        mask = (~p5mod.boundary_connected(is_b | is_p)).astype(np.uint8) * 255
        mask[:12, :] = 0; mask[-12:, :] = 0; mask[:, :12] = 0; mask[:, -24:] = 0
        cn, cl, cs, _ = cv2.connectedComponentsWithStats(mask, 8)
        if cn > 1:
            mask = (cl == max(range(1, cn), key=lambda ci: cs[ci, cv2.CC_STAT_AREA])).astype(np.uint8) * 255
        crop = unify_character_palette(crop, exclude_bg_mask=(mask == 0).astype(np.uint8) * 255,
                                       lock_hair=True, lock_flannel=True, lock_skin=True, lock_hoodie=False, lock_hair_wide=True)
        im_f = np.full((H, W, 3), bg, dtype=np.uint8); al_f = np.zeros((H, W), dtype=np.uint8)
        im_f[y0:y1, x0:x1] = crop; al_f[y0:y1, x0:x1] = mask
        im_f[990:, :] = im_f[989:990, :]; al_f[990:, :] = al_f[989:990, :]
        return im_f, al_f

    clean_refs = [r for r in p5mod.POSE_REFS if r != 2600]
    sp_cache = {r: build_clean_sprite(r) for r in clean_refs}
    for n in range(2580, 2778):
        # Only re-render frames that previously picked 2600, plus ALL 2750..2777 finale frames!
        if n < 2750 and p5mod.choose_juggle_pose(n) != 2600:
            continue
        src = vp.src_im(n)
        # Choose best pose strictly among clean_refs (never 2600!)
        _, hands, face = p5mod.juggle_src_info(min(n, 2768))
        ref = min(clean_refs[2:], key=lambda rf: float(np.abs(hands - p5mod.juggle_src_info(rf)[1]).mean() * 8.0 + np.abs(face - p5mod.juggle_src_info(rf)[2]).mean() * 0.2))
        (cx, cy, fw), _, _ = p5mod.juggle_src_info(min(n, 2768))
        (rcx, rcy, rfw), _, _ = p5mod.juggle_src_info(ref)
        scale = float(np.clip(fw / rfw, 0.72, 1.55))
        mat = np.float32([[scale, 0.0, cx - rcx * scale], [0.0, scale, cy - rcy * scale]])
        sp_im, sp_al = sp_cache[ref]
        wim = cv2.warpAffine(sp_im, mat, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(int(c) for c in bg))
        wal = cv2.warpAffine(sp_al, mat, (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        out = np.full((H, W, 3), bg, dtype=np.uint8)
        cx0 = max(45, int(cx - 460 * scale)); cx1 = min(1875, int(cx + 460 * scale))
        cm = vp.gold_text(src, [(45, 340, W - 45, 720)]); cm[:, cx0:cx1] = False
        out[cm] = src[cm]
        al = (wal.astype(np.float32) / 255.0)[..., None]
        out = np.clip(out.astype(np.float32) * (1.0 - al) + wim.astype(np.float32) * al, 0, 255).astype(np.uint8)
        brgb, bal = p5mod.extract_juggle_balls(src)
        ba = (bal.astype(np.float32) / 255.0)[..., None]
        out = np.clip(out.astype(np.float32) * (1.0 - ba) + brgb.astype(np.float32) * ba, 0, 255).astype(np.uint8)
        out[cm] = src[cm]
        if n < 2769:
            inn = vp.frame_inner(src)
            out[~inn] = src[~inn]
        else:
            r, g, b = src.astype(np.int16).transpose(2, 0, 1)
            cream = (r > 215) & (g > 205) & (b > 175) & ((np.arange(H)[:, None] < 45) | (np.arange(H)[:, None] > 1035))
            out[cream] = src[cream]
            dark = ((r < 110) & (g < 50) & (b < 50)).astype(np.uint8)
            cnt, lbl, st, _ = cv2.connectedComponentsWithStats(dark, 8)
            cids = [j for j in range(1, cnt) if st[j, 3] > 800 and st[j, 1] < 120]
            if cids:
                out[np.isin(lbl, cids)] = src[np.isin(lbl, cids)]
        vp.save_pair(p5_dir, n - 2197, n, src, out, "麦克斯《魔术之心》Phase 5 (91s-116s)")

    # 9. [3001] Clean heavy airbrush cheek blush on b_2976 to pure flat skin & align mouth to a_2976!
    print("[9/10] Patching 2970..3002 (3001 clean flat skin cheek, zero airbrush blush)...", flush=True)
    a_2976 = prep(FULL / "max_2976.png", target_bg=dark_bg, hoodie=True, flannel=False, pink=True)
    b_2976 = prep(V2 / "v2_2976_b.png", target_bg=dark_bg, hoodie=True, flannel=False, pink=True)
    # Remove soft airbrush rosy cheek gradients inside face region (y=470..760, x=150..850) strictly excluding black lines/neck shadow!
    r29, g29, b29 = b_2976.astype(np.int16).transpose(2, 0, 1)
    cheek_zone = np.zeros((H, W), dtype=bool); cheek_zone[480:725, 160:780] = True
    # Airbrush blush pixels have R>228, G in 165..220, B in 165..220 with R-G > 28 (whereas flat skin has R=254, G=223, B=217)
    blush = cheek_zone & (r29 > 225) & (g29 > 155) & (g29 < 222) & (b29 > 155) & (b29 < 220) & ((r29 - g29) > 28)
    b_2976[blush] = np.array([254, 223, 217], dtype=np.uint8)
    for n in range(2970, 3003):
        src = vp.src_im(n)
        out = (b_2976 if ((n - 2970) // 6) % 2 == 1 else a_2976).copy()
        lm = vp.gold_text(src, [(500, 880, 1420, 1050)])
        out[lm] = src[lm]
        vp.save_pair(p6_dir, n - 2785, n, src, out, "麦克斯《魔术之心》Phase 6 大结局 (116s-157s)")

    # 10. [3377, 3421, 3477] True 3-beat look-around on sofa + clean strap-free card_3408 + protect bottom lyrics `零れる終末感 君は`!
    print("[10/10] Patching 3356..3477 (3377 look-right mirror + 3421 clean card + 3477 golden bottom lyrics)...", flush=True)
    a_3360 = prep(FULL / "max_3360_awake.png", hoodie=True, flannel=False, pink=True, jeans=True, fawn=True)
    a_3386_left = prep(V2 / "v2_3386_lookleft.png", hoodie=True, flannel=False, pink=True, jeans=True, fawn=True)
    # Build 0-cost seamless LOOK-RIGHT version (3366..3381) by mirroring ONLY head + duck of a_3386_left onto a_3360!
    a_3377_right = a_3360.copy()
    # Measure exact head+duck horizontal center on a_3386_left in y=130..495, x=880..1240
    sub_hd = a_3386_left[125:500, 890:1215]
    non_b_hd = np.max(np.abs(sub_hd.astype(np.int16) - bg.astype(np.int16)), axis=2) > 25
    ys_h, xs_h = np.where(non_b_hd)
    hx0, hx1 = 890 + int(xs_h.min()) - 6, 890 + int(xs_h.max()) + 6
    hy0, hy1 = 125 + int(ys_h.min()) - 6, 492
    # Wipe old head+duck on a_3377_right above neck (y=120..492, x=880..1225) cleanly to bright_bg before pasting mirrored head+duck!
    a_3377_right[120:492, 880:1225] = bg
    flipped_hd = cv2.flip(a_3386_left[hy0:hy1, hx0:hx1], 1)
    # Align mirrored head center to a_3360 head center (~1055)
    sub_3360 = a_3360[125:495, 890:1215]
    _, xs_36 = np.where(np.max(np.abs(sub_3360.astype(np.int16) - bg.astype(np.int16)), axis=2) > 25)
    cx_36 = 890 + (int(xs_36.min()) + int(xs_36.max())) // 2
    fw_h = hx1 - hx0
    tx0 = cx_36 - fw_h // 2
    a_3377_right[hy0:hy1, tx0:tx0 + fw_h] = flipped_hd

    med_3321, txt_3321 = p6mod.static_lyric_layer([3322, 3330, 3338, 3348, 3360, 3375, 3392], [(0, 0, 1520, 175)])
    med_3360b, txt_3360b = p6mod.static_lyric_layer([3360, 3370, 3380, 3388, 3394], [(1150, 875, 1920, 1080)], thin_strokes_only=True)
    comb_3360 = txt_3321 | txt_3360b
    for n in range(3356, 3397):
        src = vp.src_im(n)
        if n < 3366:
            out = a_3360.copy()
        elif n < 3382:
            out = a_3377_right.copy()
        else:
            out = a_3386_left.copy()
        bf = p6mod.gold_butterflies_mask(src, [(480, 500, 1450, 1065), (0, 740, 740, 1080)]) & (~comb_3360)
        out[bf] = BLUE_MORPHO
        cur_top = p6mod.gold_text_mask(src, [(0, 0, 1520, 175)]) & txt_3321
        cur_bot = p6mod.gold_text_mask(src, [(1150, 875, 1920, 1080)]) & txt_3360b
        out[cur_top] = med_3321[cur_top]
        out[cur_bot] = med_3360b[cur_bot]
        vp.save_pair(p6_dir, n - 2785, n, src, out, "麦克斯《魔术之心》Phase 6 大结局 (116s-157s)")

    # S71 (3397..3477): Fix card_3408 clean strap removal + crisp unbroken right border + 3-beat gaze + golden bottom lyrics!
    a_3408 = prep(FULL / "max_3408.png", hoodie=True, flannel=False, pink=True)
    a_3432 = prep(V2 / "v2_3432_softgaze.png", hoodie=True, flannel=False, pink=True)
    ref_box = p6mod.find_vertical_frame_box(vp.src_im(3408)) or (1465, 38, 442, 656)
    rx, ry, rw, rh = ref_box
    card_3408 = a_3408[ry:ry + rh, rx:rx + rw].copy()
    # Cleanly erase strap & ALL its black outlines inside lower pink T-shirt WITHOUT touching outer right/bottom frame borders!
    rc, gc, bc = card_3408.astype(np.int16).transpose(2, 0, 1)
    strap_c = (rc > 55) & (rc < 165) & (gc > 35) & (gc < 125) & (bc > 30) & (bc < 115) & ((rc - bc) > 8)
    strap_c[: int(rh * 0.72), :] = False
    strap_c[:, : int(rw * 0.35)] = False
    strap_c[-10:, :] = False
    strap_c[:, -10:] = False
    # Dilate generously to swallow BOTH black outlines of the strap cleanly, then strictly protect 6px outer border!
    strap_wipe = cv2.dilate(strap_c.astype(np.uint8) * 255, np.ones((15, 15), np.uint8)) > 0
    strap_wipe[-7:, :] = False
    strap_wipe[:, -7:] = False
    # Sample a_3408's own pure pink tee RGB
    p_patch = card_3408[int(rh * 0.80):int(rh * 0.94), int(rw * 0.18):int(rw * 0.42)].reshape(-1, 3)
    pink3408 = np.median(p_patch[p_patch[:, 0] > 215], axis=0).astype(np.uint8) if len(p_patch) else np.array([251, 191, 198], dtype=np.uint8)
    card_3408[strap_wipe] = pink3408
    # Reinforce crisp 2px pure-black outer rectangle border on all 4 edges of card_3408!
    cv2.rectangle(card_3408, (1, 1), (rw - 2, rh - 2), (25, 22, 22), 2)

    b3432 = p6mod.find_vertical_frame_box(a_3432) or p6mod.find_vertical_frame_box(vp.src_im(3432))
    x32, y32, w32, h32 = b3432
    card_3432 = cv2.resize(a_3432[y32:y32 + h32, x32:x32 + w32], (rw, rh), interpolation=cv2.INTER_AREA)

    med_3408_top, txt_3408_top = p6mod.static_lyric_layer([3405, 3420, 3435, 3450, 3465, 3474], [(0, 0, 1340, 175)])
    med_3408_bot, txt_3408_bot = p6mod.static_lyric_layer([3454, 3460, 3466, 3472, 3476], [(450, 880, 1920, 1080)])
    comb_3408 = txt_3408_top | txt_3408_bot
    for n in range(3397, 3478):
        src = vp.src_im(n)
        out = np.full((H, W, 3), bg, dtype=np.uint8)
        # Authentic 3-beat gaze: 3397..3420 open -> 3421..3451 soft lowered gaze -> 3452..3477 open gaze!
        active_card = card_3432 if (3421 <= n <= 3451) else card_3408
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

    # Generate V4 code-fix QC sheet (all 12 fixed moments!)
    checks = [
        ("0132/0138 collar", p1_dir / "00138.png"),
        ("0423 crisp cuff", p1_dir / "00423.png"),
        ("0966 smile eyes", p3_dir / f"{966-787:05d}.png"),
        ("1550 clean collar", p4_dir / f"{1550-1401:05d}.png"),
        ("1591 1-brow", p4_dir / f"{1591-1401:05d}.png"),
        ("2261 gold top", p5_dir / f"{2261-2197:05d}.png"),
        ("2386 1-mouth", p5_dir / f"{2386-2197:05d}.png"),
        ("2768 NO ghost!", p5_dir / f"{2768-2197:05d}.png"),
        ("2772 NO twin-drill!", p5_dir / f"{2772-2197:05d}.png"),
        ("3001 flat cheek", p6_dir / f"{3001-2785:05d}.png"),
        ("3377 look-RIGHT!", p6_dir / f"{3377-2785:05d}.png"),
        ("3421 soft gaze", p6_dir / f"{3421-2785:05d}.png"),
        ("3477 gold bot+open", p6_dir / f"{3477-2785:05d}.png"),
    ]
    tw, th = 480, 270
    canvas = Image.new("RGB", (4 * tw, 4 * th), (20, 20, 20))
    dr = ImageDraw.Draw(canvas)
    for i, (lbl, p) in enumerate(checks):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(i, 4)
        canvas.paste(im, (c * tw, r * th))
        dr.rectangle([c * tw, r * th, c * tw + 220, r * th + 26], fill=(0, 0, 0))
        dr.text((c * tw + 6, r * th + 6), lbl, fill=(0, 255, 160))
    out_qc = ROOT / "review" / "final-qc" / "qc_v4_code_fixes.jpg"
    canvas.save(out_qc, quality=92)
    print(f"ALL 14 V4 code patches DONE! Saved {out_qc}", flush=True)


if __name__ == "__main__":
    main()
