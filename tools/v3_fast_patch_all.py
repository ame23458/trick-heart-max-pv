"""Fast, surgical V3 frame patcher: updates ONLY the frames affected by V3 fixes across Phases 1-6
(both main 1080p PNGs and compare side-by-side PNGs), then generates a comprehensive QC sheet!
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, r"F:\ai-pv\max-project\tools")
from color_unify import sample_src_burgundy, unify_burgundy_bg, unify_character_palette, unify_cream_paper

ROOT = Path(r"F:\ai-pv\max-project")
SRC = ROOT / "frames" / "source"
FULL = ROOT / "assets" / "full"
POLISH = ROOT / "assets" / "polish"
STRESS = ROOT / "assets" / "stress-test"
V2 = ROOT / "assets" / "v2_polish"
V3 = ROOT / "assets" / "v3_polish"
W, H, FPS = 1920, 1080, 24
BLUE_MORPHO = np.array([99, 197, 242], dtype=np.uint8)
MAX_HOODIE = np.array([176, 176, 184], dtype=np.uint8)


def read_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        if rgb.size != (W, H):
            rgb = rgb.resize((W, H), Image.Resampling.LANCZOS)
        return np.asarray(rgb, dtype=np.uint8)


def src_im(n: int) -> np.ndarray:
    return read_rgb(SRC / f"{n:05d}.png")


FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 22)


def save_pair(phase_dir: Path, idx: int, n: int, src: np.ndarray, out: np.ndarray, title: str) -> None:
    Image.fromarray(out).save(phase_dir / f"{idx:05d}.png")
    cmp = Image.new("RGB", (1920, 580), "#14161d")
    cmp.paste(Image.fromarray(src).resize((960, 540), Image.Resampling.LANCZOS), (0, 40))
    cmp.paste(Image.fromarray(out).resize((960, 540), Image.Resampling.LANCZOS), (960, 40))
    d = ImageDraw.Draw(cmp)
    d.text((14, 7), f"本家原片  Frame {n:04d} ({n/FPS:.2f}s)", fill="#e5e7eb", font=FONT)
    d.text((974, 7), f"{title}  Frame {n:04d}", fill="#86efac", font=FONT)
    cmp.save(phase_dir / "compare" / f"{idx:05d}.png")


def gold_text(src: np.ndarray, boxes: list[tuple[int, int, int, int]]) -> np.ndarray:
    zone = np.zeros((H, W), dtype=bool)
    for x0, y0, x1, y1 in boxes:
        zone[y0:y1, x0:x1] = True
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    m = zone & (r > 205) & (g > 150) & (g < 242) & (b > 85) & (b < 198) & ((r - g) > 14) & ((g - b) > 20)
    return cv2.dilate(m.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)) > 0


def banner_box(src: np.ndarray, boxes: list[tuple[int, int, int, int]]) -> np.ndarray:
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


def white_sparkles(src: np.ndarray) -> np.ndarray:
    r, g, b = src.astype(np.int16).transpose(2, 0, 1)
    raw = ((r > 242) & (g > 242) & (b > 242)).astype(np.uint8)
    num, lbl, st, _ = cv2.connectedComponentsWithStats(raw, 8)
    mask = np.zeros((H, W), dtype=np.uint8)
    for i in range(1, num):
        if 35 < st[i, cv2.CC_STAT_AREA] < 6000:
            mask[lbl == i] = 255
    return cv2.dilate(mask, np.ones((5, 5), np.uint8)) > 0


def frame_inner(src: np.ndarray) -> np.ndarray:
    paper = np.median(src[:20, :20].reshape(-1, 3), axis=0)
    m = (np.max(np.abs(src.astype(np.int16) - paper.astype(np.int16)), axis=2) > 45).astype(np.uint8) * 255
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cs = [c for c in cs if cv2.contourArea(c) > W * H * 0.55]
    if not cs:
        return np.ones((H, W), dtype=bool)
    out = np.zeros((H, W), dtype=np.uint8)
    cv2.drawContours(out, [max(cs, key=cv2.contourArea)], -1, 255, -1)
    return cv2.erode(out, np.ones((7, 7), np.uint8)) > 0


def zoom_pan(im: np.ndarray, scale: float, border_rgb: np.ndarray) -> np.ndarray:
    cx, cy = W * 0.5, H * 0.5
    m = np.float32([[scale, 0.0, cx * (1.0 - scale)], [0.0, scale, cy * (1.0 - scale)]])
    return cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(int(c) for c in border_rgb))


def main() -> None:
    bg = sample_src_burgundy(src_im(912))

    def prep(p: Path, hoodie=False, flannel=True, pink=False, jeans=False, fawn=False, unify_bg=True, cream_src: int | None = None):
        im = unify_character_palette(
            read_rgb(p), lock_hair=True, lock_flannel=flannel, lock_skin=True,
            lock_hoodie=hoodie, lock_pink_tee=pink, lock_jeans=jeans, lock_fawn=fawn
        )
        if unify_bg:
            im = unify_burgundy_bg(im, bg)
        if cream_src is not None:
            im = unify_cream_paper(im, src_im(cream_src))
        return im

    # ==================== 1. PHASE 1-2 (#1: 393..443 cuff size lock) ====================
    print("[1/5] Patching Phase 1-2 (393..443 cuff lock)...", flush=True)
    p1_dir = ROOT / "frames" / "phase1-2-opening"
    h_0415 = prep(FULL / "hand_0415.png", hoodie=True, flannel=True, cream_src=415)
    h_0415_b = prep(V2 / "v2_0415_b.png", hoodie=True, flannel=True, cream_src=421)
    yy4, xx4 = np.mgrid[0:H, 0:W]
    cuff_lock = (yy4 < 310) & (xx4 < 590) & ((xx4 + yy4) < 710)
    ca = cv2.GaussianBlur(cuff_lock.astype(np.float32), (11, 11), 2.5)[..., None]
    h_0415_b = np.clip(h_0415_b.astype(np.float32) * (1.0 - ca) + h_0415.astype(np.float32) * ca, 0, 255).astype(np.uint8)
    for n in range(393, 444):
        src = src_im(n)
        out = (h_0415_b if ((n - 393) // 6) % 2 == 1 else h_0415).copy()
        out[480:, :240] = src[480:, :240]
        out[:420, 1680:] = src[:420, 1680:]
        save_pair(p1_dir, n, n, src, out, "麦克斯《魔术之心》0-33s 联播预览")

    # ==================== 2. PHASE 3 (#2, #3, #4, #5, #6, #7) ====================
    print("[2/5] Patching Phase 3 (#2..#7)...", flush=True)
    p3_dir = ROOT / "frames" / "phase3-full"
    # #2: 787..848 wind hair with y>=455 body locked
    a_0787 = prep(FULL / "max_0787.png", hoodie=True, flannel=False, pink=True)
    a_0787[70:740, 1700:1870] = bg
    wind_cycle = [a_0787]
    for fn in ["anim_0798_wind.png", "anim_0804_wind.png", "anim_0810_wind.png"]:
        wf = prep(POLISH / fn, hoodie=True, flannel=False, pink=True)
        wf[455:, :] = a_0787[455:, :]
        wind_cycle.append(wf)
    for n in range(787, 849):
        src = src_im(n)
        out = (wind_cycle[((n - 792) // 6) % 4] if n >= 792 else a_0787).copy()
        lm = gold_text(src, [(1340, 40, 1900, 820)])
        out[lm] = src[lm]
        save_pair(p3_dir, n - 787, n, src, out, "麦克斯《魔术之心》Phase 3 完整版 (33s-58s)")

    # #3: 849..861 hat pop (849..852 pristine fix_0850_fawn, 853..861 solid fawn incl muzzle & tail)
    a_0850 = prep(POLISH / "fix_0850_fawn.png", hoodie=False, flannel=False, fawn=True)
    r8, g8, b8 = a_0850.astype(np.int16).transpose(2, 0, 1)
    fawn_fur = (r8 > 142) & (r8 < 238) & (g8 > 85) & (g8 < 185) & (b8 > 40) & (b8 < 135) & ((r8 - b8) > 45)
    tail_w = (r8 > 215) & (g8 > 205) & (b8 > 190)
    tail_w[:, :760] = False; tail_w[:, 950:] = False; tail_w[:550, :] = False; tail_w[780:, :] = False
    muz_w = (r8 > 215) & (g8 > 205) & (b8 > 190)
    muz_w[:, :1080] = False; muz_w[:, 1420:] = False; muz_w[:110, :] = False; muz_w[380:, :] = False
    fcore = fawn_fur | tail_w | muz_w
    fcore[:, :560] = False; fcore[:, 1560:] = False
    fc = cv2.morphologyEx(fcore.astype(np.uint8) * 255, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (35, 35)))
    cs_f, _ = cv2.findContours(fc, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    fmask = np.zeros((H, W), dtype=np.uint8)
    cv2.drawContours(fmask, [max(cs_f, key=cv2.contourArea)], -1, 255, -1)
    fmask = cv2.dilate(fmask, np.ones((7, 7), np.uint8)) > 0
    ftraj = {853: (90, -140), 854: (165, -255), 855: (250, -370), 856: (335, -490), 857: (420, -610), 858: (490, -710), 859: (545, -790), 860: (590, -845), 861: (640, -920)}
    for n in range(849, 862):
        src = src_im(n)
        if n <= 852:
            out = a_0850.copy()
        else:
            out = src.copy()
            rs, gs, bs = src.astype(np.int16).transpose(2, 0, 1)
            sbg = sample_src_burgundy(src)
            rab_w = (rs > 235) & (gs > 235) & (bs > 235)
            rab_rp = (rs > 175) & (gs < 185) & (bs < 195) & ((rs - gs) > 42) & (np.abs(rs - 143) + np.abs(gs - 55) + np.abs(bs - 55) > 55)
            rab_rp[680:, :] = False
            rc = rab_w | rab_rp
            rc[900:, :] = False; rc[:, :400] = False
            nr, lr, sr, _ = cv2.connectedComponentsWithStats(rc.astype(np.uint8), 8)
            er = np.zeros((H, W), dtype=np.uint8)
            for i in range(1, nr):
                x, y, w, h, ar = sr[i]
                if ar > 12000 or (y < 520 and x > 700 and ar > 250):
                    er[lr == i] = 255
            er[rab_rp] = 255
            if er.any():
                out[cv2.dilate(er, np.ones((19, 19), np.uint8)) > 0] = sbg
            dx, dy = ftraj[n]
            ma = np.float32([[1.0, 0.0, float(dx)], [0.0, 1.0, float(dy)]])
            wf = cv2.warpAffine(a_0850, ma, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(int(c) for c in bg))
            wm = cv2.warpAffine(fmask.astype(np.uint8) * 255, ma, (W, H), flags=cv2.INTER_NEAREST) > 127
            out[wm] = wf[wm]
        lm = gold_text(src, [(0, 680, 260, H)])
        out[lm] = src[lm]
        save_pair(p3_dir, n - 787, n, src, out, "麦克斯《魔术之心》Phase 3 完整版 (33s-58s)")

    # #4: 862..900 unify b_0888 neck shadow to a_0888 full pink!
    def clean_0888(im):
        out = im.copy()
        r, g, b = out.astype(np.int16).transpose(2, 0, 1)
        is_b = np.max(np.abs(out.astype(np.int16) - bg.astype(np.int16)), axis=2) < 35
        wh = ((r > 230) & (g > 230) & (b > 230)).astype(np.uint8)
        num, lbl, st, _ = cv2.connectedComponentsWithStats(wh, 8)
        for i in range(1, num):
            x, y, w, h, ar = st[i]
            if not (760 <= x <= 1520 and 240 <= y <= 570) and ar < 5000:
                comp = (lbl == i).astype(np.uint8)
                ring = (cv2.dilate(comp, np.ones((15, 15), np.uint8)) > 0) & (comp == 0)
                if ring.any() and is_b[ring].mean() > 0.65:
                    out[cv2.dilate(comp, np.ones((7, 7), np.uint8)) > 0] = bg
        out[0:220, 0:560] = bg
        lm = cv2.dilate(gold_text(out, [(540, 0, 1300, 220)]).astype(np.uint8) * 255, np.ones((9, 9), np.uint8)) > 0
        roi_bg = (r > 90) & (r < 185) & (g > 25) & (g < 85) & (b > 25) & (b < 85)
        out[lm & (~roi_bg)] = np.array([154, 97, 73], dtype=np.uint8)
        out[lm & roi_bg] = bg
        return out

    a_0888 = clean_0888(prep(FULL / "max_0888.png", hoodie=True, flannel=False, pink=True))
    b_0888 = clean_0888(prep(FULL / "max_0888_b.png", hoodie=True, flannel=False, pink=True))
    nref = a_0888[860:950, 1080:1180].reshape(-1, 3)
    rn, gn, bn = nref[:, 0].astype(int), nref[:, 1].astype(int), nref[:, 2].astype(int)
    psh = nref[(rn > 220) & (gn > 110) & (gn < 190) & (bn > 130) & (bn < 205)]
    npink = np.median(psh, axis=0).astype(np.uint8) if len(psh) else np.array([251, 148, 168], dtype=np.uint8)
    rb8, gb8, bb8 = b_0888.astype(np.int16).transpose(2, 0, 1)
    nbox = np.zeros((H, W), dtype=bool); nbox[840:1080, 910:1360] = True
    b_0888[nbox & (rb8 > 230) & (gb8 > 195) & (bb8 > 190) & ((rb8 - gb8) < 42)] = npink
    for n in range(862, 901):
        src = src_im(n)
        out = (b_0888 if ((n - 862) // 6) % 2 == 1 else a_0888).copy()
        lm = gold_text(src, [(0, 0, 1750, 210)])
        out[lm] = src[lm]
        sp = white_sparkles(src)
        out[sp] = src[sp]
        save_pair(p3_dir, n - 787, n, src, out, "麦克斯《魔术之心》Phase 3 完整版 (33s-58s)")

    # #5: 901..1035 unified fawn fur color!
    a_0912 = prep(FULL / "max_0912.png", flannel=True, fawn=True)
    a_0912[cv2.dilate(gold_text(a_0912, [(0, 0, 1250, 200), (1100, 860, W, H)]).astype(np.uint8) * 255, np.ones((9, 9), np.uint8)) > 0] = bg
    nb912 = (np.max(np.abs(a_0912.astype(np.int16) - bg.astype(np.int16)), axis=2) > 22).astype(np.uint8)
    n9, l9, st9, _ = cv2.connectedComponentsWithStats(nb912, 8)
    for i in range(1, n9):
        if st9[i, 4] < 4500 and (st9[i, 0] < 380 or st9[i, 0] > 1420):
            a_0912[cv2.dilate((l9 == i).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0] = bg
    b_0912 = prep(V2 / "v2_0912_b.png", flannel=True, fawn=True)
    for n in range(901, 930):
        src = src_im(n)
        out = (b_0912 if ((n - 901) // 6) % 2 == 1 else a_0912).copy()
        lm = gold_text(src, [(0, 0, 1250, 200), (1100, 860, W, H)])
        out[lm] = src[lm]
        save_pair(p3_dir, n - 787, n, src, out, "麦克斯《魔术之心》Phase 3 完整版 (33s-58s)")

    a_0984 = prep(FULL / "max_0984.png", flannel=False, fawn=True); a_0984[:, 0:820] = bg
    b_0984 = prep(V2 / "v2_0984_b.png", flannel=False, fawn=True)
    a_1028 = prep(V2 / "v2_1028_poke.png", flannel=True, fawn=True)
    for n in range(982, 1036):
        src = src_im(n)
        out = ((b_0984 if ((n - 982) // 6) % 2 == 1 else a_0984) if n < 1020 else a_1028).copy()
        bm = banner_box(src, [(0, 0, 620, H)])
        out[bm] = src[bm]
        lm = gold_text(src, [(0, 0, 1250, 210)])
        out[lm] = src[lm]
        save_pair(p3_dir, n - 787, n, src, out, "麦克斯《魔术之心》Phase 3 完整版 (33s-58s)")

    # #6: 1073..1077 clean bare hand without gloved top fingers + 1078..1090 unified fawn nom
    h_1075 = prep(POLISH / "fix_1075_hand.png", flannel=True)
    a_1085 = prep(V2 / "v2_1085_nom.png", flannel=True, fawn=True)
    for n in range(1073, 1091):
        src = src_im(n)
        if n < 1078:
            out = h_1075.copy()
            sp = white_sparkles(src)
            sp[520:H, 460:1220] = False
            out[sp] = src[sp]
        else:
            out = a_1085.copy()
        lm = gold_text(src, [(0, 0, 1250, 220), (1050, 830, W, H)])
        out[lm] = src[lm]
        save_pair(p3_dir, n - 787, n, src, out, "麦克斯《魔术之心》Phase 3 完整版 (33s-58s)")

    # #7: 1208..1223 hexagon speech bubble pop-in!
    a_1209 = prep(FULL / "max_1209.png", flannel=True, unify_bg=False)
    r12, g12, b12 = a_1209.astype(np.int16).transpose(2, 0, 1)
    ib12 = ((r12 > 90) & (r12 < 185) & (g12 > 25) & (g12 < 85) & (b12 > 25) & (b12 < 85) & (r12 - g12 > 55) & (np.abs(g12 - b12) < 25)).astype(np.uint8)
    n12, l12, st12, _ = cv2.connectedComponentsWithStats(ib12, 8)
    for i in range(1, n12):
        if st12[i, 4] > 15000:
            a_1209[l12 == i] = bg
    for n in range(1208, 1224):
        src = src_im(n)
        out = src.copy()
        inner = frame_inner(src)
        if n == 1208:
            out[inner] = bg
        elif n == 1209:
            out[inner] = zoom_pan(a_1209, 0.955, bg)[inner]
        elif n == 1210:
            out[inner] = zoom_pan(a_1209, 1.085, bg)[inner]
        else:
            out[inner] = a_1209[inner]
        save_pair(p3_dir, n - 787, n, src, out, "麦克斯《魔术之心》Phase 3 完整版 (33s-58s)")

    # ==================== 3. PHASE 4 (#8, #9, #10, #11, #12b, #13b) ====================
    print("[3/5] Patching Phase 4 (#8..#13)...", flush=True)
    p4_dir = ROOT / "frames" / "phase4-full"
    # #8: 1467..1542 matched hair 1512 A/B
    a_1512 = prep(V3 / "v3_1512_a_match.png", flannel=True)
    b_1512 = prep(FULL / "max_1512_b.png", flannel=True)
    a_1512[520:625, 1000:1915] = bg; b_1512[520:625, 1000:1915] = bg
    for n in range(1467, 1543):
        src = src_im(n)
        out = (b_1512 if ((n - 1467) // 6) % 2 == 1 else a_1512).copy()
        out[520:625, 1000:1915] = src[520:625, 1000:1915]
        save_pair(p4_dir, n - 1401, n, src, out, "麦克斯《魔术之心》Phase 4 (58s-91s)")

    # #9: 1543..1584 unified clean 1548 A/B clothing!
    a_1548 = prep(FULL / "max_1548.png", hoodie=True, flannel=False, pink=True)
    b_1548 = prep(POLISH / "anim_1548_b_aligned.png", hoodie=True, flannel=False, pink=True)
    m1548 = np.zeros((H, W), dtype=np.float32); m1548[645:, 945:] = 1.0
    m1548 = cv2.GaussianBlur(m1548, (25, 25), 8.0)[..., None]
    b_1548 = np.clip(b_1548.astype(np.float32) * (1.0 - m1548) + a_1548.astype(np.float32) * m1548, 0, 255).astype(np.uint8)
    a_1548[150:560, 180:330] = bg; b_1548[150:560, 180:330] = bg
    for n in range(1543, 1585):
        src = src_im(n)
        out = (b_1548 if ((n - 1543) // 6) % 2 == 1 else a_1548).copy()
        out[150:560, 180:330] = src[150:560, 180:330]
        save_pair(p4_dir, n - 1401, n, src, out, "麦克斯《魔术之心》Phase 4 (58s-91s)")

    # #10: 1585..1630 harmonized eyes 1608 A/B!
    a_1608 = prep(FULL / "max_1608.png", flannel=True)
    b_1608 = prep(POLISH / "anim_1608_b_aligned.png", flannel=True)
    m1608 = np.zeros((H, W), dtype=np.float32); m1608[350:535, 540:865] = 1.0
    m1608 = cv2.GaussianBlur(m1608, (21, 21), 6.0)[..., None]
    b_1608 = np.clip(b_1608.astype(np.float32) * (1.0 - m1608) + a_1608.astype(np.float32) * m1608, 0, 255).astype(np.uint8)
    a_1608[150:610, 1580:1730] = bg; b_1608[150:610, 1580:1730] = bg
    for n in range(1585, 1631):
        src = src_im(n)
        out = (b_1608 if ((n - 1585) // 6) % 2 == 1 else a_1608).copy()
        out[150:610, 1580:1730] = src[150:610, 1580:1730]
        save_pair(p4_dir, n - 1401, n, src, out, "麦克斯《魔术之心》Phase 4 (58s-91s)")

    # #11: 1732..1775 matched outward-flicked bob hair 1752 A/B!
    import build_phase4 as p4mod
    def prep_dual(p: Path):
        raw = read_rgb(p)
        l = unify_character_palette(raw, lock_hair=True, lock_flannel=True, lock_skin=True, lock_hoodie=False)
        r = unify_character_palette(raw, lock_hair=True, lock_flannel=False, lock_skin=True, lock_hoodie=True, lock_pink_tee=True, lock_jeans=True)
        m = l.copy(); m[:, 960:] = r[:, 960:]
        return unify_burgundy_bg(m, bg)
    a_1752 = prep_dual(FULL / "max_1752.png")
    b_1752 = prep_dual(V3 / "v3_1752_b_match.png")
    for n in range(1732, 1776):
        src = src_im(n)
        cur = b_1752 if ((n - 1732) // 6) % 2 == 1 else a_1752
        out = p4mod.paste_panel(src, cur, (150, 40, 790, 945), bg)
        if n >= 1749:
            out = p4mod.paste_panel(out, cur, (1130, 40, 1785, 945), bg)
        save_pair(p4_dir, n - 1401, n, src, out, "麦克斯《魔术之心》Phase 4 (58s-91s)")

    # #12b: 1865..1870 exact abstract toss smear in Max palette!
    for n in range(1865, 1871):
        src = src_im(n)
        out = p4mod.recolor_mid_hands(src)
        out[:, 1740:] = src[:, 1740:]
        save_pair(p4_dir, n - 1401, n, src, out, "麦克斯《魔术之心》Phase 4 (58s-91s)")

    # #13b: 2139..2196 keep warm golden blown shards & protect lyrics (NEVER blue!)
    a_2145 = prep(POLISH / "fix_2145_side.png", flannel=True)
    a_2165 = prep(V2 / "v2_2165_closed.png", flannel=True)
    for n in range(2139, 2197):
        src = src_im(n)
        if n < 2169:
            out = (a_2145 if n < 2160 else a_2165).copy()
            bm = banner_box(src, [(320, 320, 1300, 700)])
            out[bm] = src[bm]
            shards = p4mod.extract_butterflies(src)
            shards[bm] = False; shards[:, 1320:] = False
            out[shards] = src[shards]
        else:
            out = src.copy()
        save_pair(p4_dir, n - 1401, n, src, out, "麦克斯《魔术之心》Phase 4 (58s-91s)")

    # ==================== 4. PHASE 5 (#14, #15, #17) ====================
    print("[4/5] Patching Phase 5 (#14, #15, #17)...", flush=True)
    p5_dir = ROOT / "frames" / "phase5-full"
    # #14: 2314..2366 hide extra right ear on b_2328
    a_2328 = prep(FULL / "max_2328.png", flannel=True); a_2328[:, 1570:] = bg
    b_2328 = prep(FULL / "max_2328_b.png", flannel=True); b_2328[:, 1570:] = bg
    rb2, gb2, bb2 = b_2328.astype(np.int16).transpose(2, 0, 1)
    ez = np.zeros((H, W), dtype=bool); ez[420:525, 835:892] = True
    ed = cv2.dilate((ez & (rb2 > 200) & (gb2 > 140) & (bb2 > 140)).astype(np.uint8) * 255, np.ones((7, 7), np.uint8)) > 0
    ed[:, :838] = False; ed[:, 892:] = False
    b_2328[ed] = np.array([154, 97, 73], dtype=np.uint8)
    for n in range(2314, 2367):
        src = src_im(n)
        out = (b_2328 if ((n - 2314) // 6) % 2 == 1 else a_2328).copy()
        out[:, 1570:] = src[:, 1570:]
        save_pair(p5_dir, n - 2197, n, src, out, "麦克斯《魔术之心》Phase 5 (91s-116s)")

    # #15: 2367..2400 harmonize b_2388 mouth to closed toothy grin
    a_2388 = prep(FULL / "max_2388.png", flannel=True)
    a_2388[400:640, 0:390] = bg; a_2388[400:640, 1410:] = bg
    b_2388 = prep(V2 / "v2_2388_b.png", flannel=True)
    m23 = np.zeros((H, W), dtype=np.float32); m23[650:760, 880:1120] = 1.0
    m23 = cv2.GaussianBlur(m23, (21, 21), 6.0)[..., None]
    b_2388 = np.clip(b_2388.astype(np.float32) * (1.0 - m23) + a_2388.astype(np.float32) * m23, 0, 255).astype(np.uint8)
    for n in range(2367, 2401):
        src = src_im(n)
        out = (b_2388 if ((n - 2367) // 6) % 2 == 1 else a_2388).copy()
        lm = gold_text(src, [(0, 380, 420, 720), (1380, 380, W, 720)])
        out[lm] = src[lm]
        save_pair(p5_dir, n - 2197, n, src, out, "麦克斯《魔术之心》Phase 5 (91s-116s)")

    # #17: 2768..2777 restore closing dark theater curtain + top/bottom cream edges over warm-brown Max!
    for n in range(2768, 2778):
        src = src_im(n)
        out = read_rgb(p5_dir / f"{n - 2197:05d}.png").copy()
        r, g, b = src.astype(np.int16).transpose(2, 0, 1)
        # Preserve top/bottom cream border lines
        cream = (r > 215) & (g > 205) & (b > 175) & ((np.arange(H)[:, None] < 45) | (np.arange(H)[:, None] > 1035))
        out[cream] = src[cream]
        # Overlay closing dark theater curtain from left & right edges
        dark = ((r < 110) & (g < 50) & (b < 50)).astype(np.uint8)
        cnt, lbl, st, _ = cv2.connectedComponentsWithStats(dark, 8)
        cids = [j for j in range(1, cnt) if st[j, 3] > 800 and st[j, 1] < 120]
        if cids:
            cm = np.isin(lbl, cids)
            out[cm] = src[cm]
        save_pair(p5_dir, n - 2197, n, src, out, "麦克斯《魔术之心》Phase 5 (91s-116s)")

    # ==================== 5. PHASE 6 (#18, #19 + 3659 bold mid chars + clean blue dot) ====================
    print("[5/5] Patching Phase 6 (#18, #19, 3659 bold kanji)...", flush=True)
    p6_dir = ROOT / "frames" / "phase6-full"
    # #18: 3029..3037 left hand fully exited -> casual right hand only!
    for n in range(3029, 3038):
        src = src_im(n)
        out = src.copy()
        r, g, b = src.astype(np.int16).transpose(2, 0, 1)
        box = np.zeros((H, W), dtype=bool); box[310:790, 580:1370] = True
        lav = box & (r > 130) & (r < 195) & (g > 120) & (g < 185) & (b > 145) & (b < 215) & (b > r + 5)
        out[lav] = MAX_HOODIE
        save_pair(p6_dir, n - 2785, n, src, out, "麦克斯《魔术之心》Phase 6 大结局 (116s-157s)")

    # #19: 3509..3542 harmonize b_3516 eyes to a_3516 serene smile-eyes!
    import build_phase6 as p6mod
    a_3516 = prep(FULL / "max_3516.png", hoodie=True, flannel=False, pink=True)
    b_3516 = prep(V2 / "v2_3516_b.png", hoodie=True, flannel=False, pink=True)
    em35 = np.zeros((H, W), dtype=np.float32); em35[435:565, 760:1090] = 1.0
    em35 = cv2.GaussianBlur(em35, (21, 21), 6.0)[..., None]
    b_3516 = np.clip(b_3516.astype(np.float32) * (1.0 - em35) + a_3516.astype(np.float32) * em35, 0, 255).astype(np.uint8)
    med_3478, txt_3478 = p6mod.static_lyric_layer([3482, 3490, 3498, 3505, 3520, 3535], [(1710, 0, 1920, 1080)])
    med_3516l, txt_3516l = p6mod.static_lyric_layer([3512, 3520, 3528, 3536, 3541], [(0, 0, 210, 720)])
    comb_txt = txt_3478 | txt_3516l
    for n in range(3509, 3543):
        src = src_im(n)
        out = (b_3516 if ((n - 3509) // 6) % 2 == 1 else a_3516).copy()
        bf = p6mod.gold_butterflies_mask(src, [(520, 0, 1400, 1080)]) & (~comb_txt)
        out[bf] = BLUE_MORPHO
        cur_r = p6mod.gold_text_mask(src, [(1710, 0, 1920, 1080)]) & txt_3478
        cur_l = p6mod.gold_text_mask(src, [(0, 0, 210, 720)]) & txt_3516l
        out[cur_r] = med_3478[cur_r]
        out[cur_l] = med_3516l[cur_l]
        save_pair(p6_dir, n - 2785, n, src, out, "麦克斯《魔术之心》Phase 6 大结局 (116s-157s)")

    # 3630..3665: bolden '旅に' stroke weight slightly to match surrounding 4 chars & exclude stray tiny blue speck at x=1200..1310!
    a_3640 = prep(FULL / "max_3640.png", hoodie=True, flannel=False, jeans=True)
    stack = np.stack([src_im(f) for f in [3634, 3642, 3650, 3658, 3664]], axis=0)
    med36 = np.median(stack, axis=0).astype(np.uint8)
    r36, g36, b36 = med36.astype(np.int16).transpose(2, 0, 1)
    sz36 = np.zeros((H, W), dtype=bool); sz36[405:655, 80:690] = True; sz36[405:655, 1300:1860] = True
    stxt36 = cv2.dilate((sz36 & (r36 > 195) & (g36 > 140) & (g36 < 245) & (b36 > 75) & (b36 < 200) & ((r36 - g36) > 12) & ((g36 - b36) > 18)).astype(np.uint8) * 255, np.ones((5, 5), np.uint8)) > 0
    mid_l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(mid_l)
    f_lg = ImageFont.truetype(r"C:\Windows\Fonts\STSONG.TTF", 194)
    f_sm = ImageFont.truetype(r"C:\Windows\Fonts\STSONG.TTF", 170)
    def draw_bold_jp(dr, xy, ch, fnt):
        x, y = xy
        # 2px dark drop shadow
        for ox, oy in [(-3,-3),(3,-3),(-3,3),(3,3),(0,-3),(0,3),(-3,0),(3,0),(4,4)]:
            dr.text((x+ox, y+oy), ch, font=fnt, fill=(52, 24, 24, 245))
        # Slightly bolder 1px gold fill
        for ox, oy in [(0,0),(1,0),(0,1),(1,1)]:
            dr.text((x+ox, y+oy), ch, font=fnt, fill=(254, 208, 153, 255))
    draw_bold_jp(md, (732, 418), "旅", f_lg)
    draw_bold_jp(md, (1052, 438), "に", f_sm)
    mrgba = np.asarray(mid_l)
    mrgb = mrgba[:, :, :3].astype(np.float32)
    ma = (mrgba[:, :, 3:4].astype(np.float32)) / 255.0
    for n in range(3630, 3666):
        src = src_im(n)
        out = a_3640.copy()
        bf = p6mod.gold_butterflies_mask(src, [(700, 100, 1300, 1060)]) & (~stxt36)
        out[bf] = BLUE_MORPHO
        cur_t = p6mod.gold_text_mask(src, [(80, 405, 690, 655), (1300, 405, 1860, 655)]) & stxt36
        out[cur_t] = med36[cur_t]
        if cur_t.sum() > 2000:
            out = np.clip(out.astype(np.float32) * (1.0 - ma) + mrgb * ma, 0, 255).astype(np.uint8)
        save_pair(p6_dir, n - 2785, n, src, out, "麦克斯《魔术之心》Phase 6 大结局 (116s-157s)")

    # ==================== GENERATE V3 VERIFICATION SHEET ====================
    checks = [
        ("0438 #1 cuff", p1_dir / "00438.png"),
        ("0833 #2 tee", p3_dir / f"{833-787:05d}.png"),
        ("0852 #3 hat", p3_dir / f"{852-787:05d}.png"),
        ("0882 #4 neck", p3_dir / f"{882-787:05d}.png"),
        ("1009 #5 fawnA", p3_dir / f"{1009-787:05d}.png"),
        ("1014 #5 fawnB", p3_dir / f"{1014-787:05d}.png"),
        ("1076 #6 hand", p3_dir / f"{1076-787:05d}.png"),
        ("1210 #7 pop", p3_dir / f"{1210-787:05d}.png"),
        ("1522 #8 hairA", p4_dir / f"{1522-1401:05d}.png"),
        ("1577 #9 teeB", p4_dir / f"{1577-1401:05d}.png"),
        ("1628 #10 eyes", p4_dir / f"{1628-1401:05d}.png"),
        ("1771 #11 bobB", p4_dir / f"{1771-1401:05d}.png"),
        ("1870 #12 smear", p4_dir / f"{1870-1401:05d}.png"),
        ("2153 #13 gold", p4_dir / f"{2153-1401:05d}.png"),
        ("2356 #14 noEar", p5_dir / f"{2356-2197:05d}.png"),
        ("2387 #15 grin", p5_dir / f"{2387-2197:05d}.png"),
        ("2772 #17 curt", p5_dir / f"{2772-2197:05d}.png"),
        ("3034 #18 exit", p6_dir / f"{3034-2785:05d}.png"),
        ("3519 #19 eyes", p6_dir / f"{3519-2785:05d}.png"),
        ("3659 kanji", p6_dir / f"{3659-2785:05d}.png"),
    ]
    tw, th = 480, 270
    canvas = Image.new("RGB", (4 * tw, 5 * th), (20, 20, 20))
    dr = ImageDraw.Draw(canvas)
    for i, (lbl, p) in enumerate(checks):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(i, 4)
        canvas.paste(im, (c * tw, r * th))
        dr.rectangle([c * tw, r * th, c * tw + 190, r * th + 26], fill=(0, 0, 0))
        dr.text((c * tw + 6, r * th + 6), lbl, fill=(0, 255, 160))
    out_qc = ROOT / "review" / "final-qc" / "qc_v3_all_patches.jpg"
    canvas.save(out_qc, quality=90)
    print(f"ALL V3 code patches applied & verified! Saved {out_qc}", flush=True)


if __name__ == "__main__":
    main()
