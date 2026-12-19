"""V6 final graduation native patcher: zero OpenCV splicing/wiping/mouth-swapping!
Directly composites the final 3 freshly approved 2.7K native B-frames:
  1. 0086..0162: max_0096.png (A) + v6_0096_b.jpeg (B)
  2. 0393..0443: hand_0415.png (A) + v6_0415_b.jpeg (B)
  3. 2367..2400: max_2388.png (A) + v6_2388_b.jpeg (B)
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, r"F:\ai-pv\max-project\tools")
import build_phase1_2_opening as p1mod
import v3_fast_patch_all as vp
from color_unify import sample_src_burgundy, unify_burgundy_bg, unify_character_palette, unify_cream_paper

ROOT = Path(r"F:\ai-pv\max-project")
FULL = ROOT / "assets" / "full"
V6 = ROOT / "assets" / "v6_polish"
W, H = 1920, 1080


def main() -> None:
    bg = sample_src_burgundy(vp.src_im(912))

    def prep(
        p: Path,
        hoodie: bool = False,
        flannel: bool = True,
        pink: bool = False,
        cream_src: int | None = None,
    ):
        im = unify_character_palette(
            vp.read_rgb(p),
            lock_hair=True,
            lock_flannel=flannel,
            lock_skin=True,
            lock_hoodie=hoodie,
            lock_pink_tee=pink,
        )
        im = unify_burgundy_bg(im, bg)
        if cream_src is not None:
            im = unify_cream_paper(im, vp.src_im(cream_src))
        return im

    p1_dir = ROOT / "frames" / "phase1-2-opening"
    p5_dir = ROOT / "frames" / "phase5-full"

    # 1. [0086..0162] Native cream-window Casual Max TRUE A/B (zero cropping/splicing!)
    print("[1/3] Patching 0086..0162 (native max_0096 A + v6_0096_b B)...", flush=True)
    a_0096 = prep(FULL / "max_0096.png", hoodie=True, flannel=False, pink=True, cream_src=96)
    b_0096 = prep(V6 / "v6_0096_b.jpeg", hoodie=True, flannel=False, pink=True, cream_src=102)
    for n in range(86, 163):
        src = vp.src_im(n)
        use_b = ((n - 86) // 6) % 2 == 1
        out = p1mod.paste_inside_cream_panels(src, b_0096 if use_b else a_0096, bg)
        vp.save_pair(p1_dir, n, n, src, out, "麦克斯《魔术之心》0-33s 联播预览")

    # 2. [0393..0443] Native reaching hands TRUE A/B (zero cuff slicing!)
    print("[2/3] Patching 0393..0443 (native hand_0415 A + v6_0415_b B)...", flush=True)
    h_0415 = prep(FULL / "hand_0415.png", hoodie=True, flannel=True, cream_src=415)
    h_0415_b = prep(V6 / "v6_0415_b.jpeg", hoodie=True, flannel=True, cream_src=421)
    for n in range(393, 444):
        src = vp.src_im(n)
        out = (h_0415_b if ((n - 393) // 6) % 2 == 1 else h_0415).copy()
        out[480:, :240] = src[480:, :240]
        out[:420, 1680:] = src[:420, 1680:]
        vp.save_pair(p1_dir, n, n, src, out, "麦克斯《魔术之心》0-33s 联播预览")

    # 3. [2367..2400] Native tulip Flannel Max TRUE A/B (zero mouth swapping!)
    print("[3/3] Patching 2367..2400 (native max_2388 A + v6_2388_b B)...", flush=True)
    a_2388 = prep(FULL / "max_2388.png", flannel=True)
    b_2388 = prep(V6 / "v6_2388_b.jpeg", flannel=True)
    a_2388[400:640, 0:390] = bg
    a_2388[400:640, 1410:W] = bg
    b_2388[400:640, 0:390] = bg
    b_2388[400:640, 1410:W] = bg
    for n in range(2367, 2401):
        src = vp.src_im(n)
        out = (b_2388 if ((n - 2367) // 6) % 2 == 1 else a_2388).copy()
        lm = vp.gold_text(src, [(0, 400, 390, 640), (1410, 400, W, 640)])
        out[lm] = src[lm]
        vp.save_pair(p5_dir, n - 2197, n, src, out, "麦克斯《魔术之心》Phase 5 (91s-116s)")

    # Build 6-cell A/B final render verification sheet (3x2)
    checks = [
        ("0146 (0096-A)", p1_dir / "00146.png"),
        ("0153 (v6_0096_b)", p1_dir / "00153.png"),
        ("0418 (0415-A)", p1_dir / "00418.png"),
        ("0425 (v6_0415_b)", p1_dir / "00425.png"),
        ("2380 (2388-A)", p5_dir / f"{2380 - 2197:05d}.png"),
        ("2386 (v6_2388_b)", p5_dir / f"{2386 - 2197:05d}.png"),
    ]
    cw, ch = 640, 360
    canvas = Image.new("RGB", (2 * cw, 3 * ch), (18, 18, 18))
    draw = ImageDraw.Draw(canvas)
    for i, (lbl, path) in enumerate(checks):
        r, c = divmod(i, 2)
        pil = Image.open(path).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        canvas.paste(pil, (c * cw, r * ch))
        draw.rectangle([c * cw, r * ch, c * cw + 260, r * ch + 30], fill=(0, 0, 0))
        draw.text((c * cw + 8, r * ch + 6), lbl, fill=(100, 255, 160))
    out_qc = ROOT / "review" / "final-qc" / "qc_v6_final_render.jpg"
    canvas.save(out_qc, quality=92)
    print(f"ALL 3 V6 NATIVE PATCHES DONE! QC sheet saved -> {out_qc}", flush=True)


if __name__ == "__main__":
    main()
