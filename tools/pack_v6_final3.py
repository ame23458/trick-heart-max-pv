import json
import os
import shutil

root = r"F:\ai-pv\max-project"
src_dir = os.path.join(root, "frames", "source")
full_dir = os.path.join(root, "assets", "full")
kit_dir = os.path.join(root, "external-kit", "v6-final3")
os.makedirs(kit_dir, exist_ok=True)


def copy_src(idx: int, frame_num: int) -> str:
    src = os.path.join(src_dir, f"{frame_num:05d}.png")
    dst = os.path.join(kit_dir, f"{idx:02d}_src_{frame_num:05d}.png")
    shutil.copy2(src, dst)
    return dst


STYLE_TAIL = (
    "STRICT 3774. ART STYLE: 1.5-2px crisp sharp angular pure-black hand-inked lines with subtle corner overshoots, "
    "100% pure flat solid color fills, ZERO gradients, ZERO cel shading, ZERO hair highlights, ZERO glossy AI polish. 16:9 widescreen."
)

tasks = [
    {
        "id": "v6_0096_b",
        "title": "6.3s 奶油窗内常服麦克斯真 B 稿（100% 锁齐 A 稿刘海、脸型、眼睛、卫衣与背带！）",
        "files": [
            ["1_src.png", copy_src(1, 102)],
            ["2_ref_max0096.png", os.path.join(full_dir, "max_0096.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the fresh hand-traced boiling-line B-frame twin of IMAGE 2! "
            "Redraw IMAGE 2 as a fresh hand-inked animation cel matching IMAGE 1's subtle Frame-B line wobble, STRICTLY preserving IMAGE 2's EXACT cream rectangular frame box, "
            "EXACT light-brown choppy bob hair silhouette & bangs, EXACT large cute round black eyes & slightly open surprised mouth, EXACT flat pink neck shadow, "
            "EXACT open light-gray hoodie collar folds, pale-pink T-shirt, and two dark-brown camera straps!\n"
            "1. ZERO DESIGN DRIFT FROM IMAGE 2: Identical hair locks, identical eye size & gaze, identical hoodie folds & camera strap thickness/position — ONLY introduce tiny organic 2-3px hand-traced boiling-line animation jitter!\n"
            "2. OMIT THE BOTTOM JAPANESE LYRICS (1度だけの秘密のイリュージョン) completely — spotless burgundy background (#8F3737).\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v6_0415_b",
        "title": "17.7s 双手伸向相纸框真 B 稿（100% 锁齐 A 稿左上砖红袖口形状与大小，绝不加宽/多褶！）",
        "files": [
            ["1_src.png", copy_src(2, 421)],
            ["2_ref_hand0415.png", os.path.join(full_dir, "hand_0415.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the fresh hand-traced boiling-line B-frame twin of IMAGE 2! "
            "Redraw IMAGE 2 as a fresh hand-inked animation cel matching IMAGE 1's subtle Frame-B line wobble, STRICTLY preserving IMAGE 2's EXACT cream rectangular paper box, "
            "EXACT top-left bare right hand with two thin black wrist loops reaching over the paper, EXACT bottom-right bare left hand with light-gray hoodie sleeve, "
            "and ESPECIALLY IMAGE 2's EXACT top-left brick-red plaid flannel sleeve & cuff shape, cuff opening width, and sparse dark-red plaid lines!\n"
            "1. CRITICAL CUFF LOCK TO IMAGE 2: Keep the top-left brick-red flannel cuff silhouette, width, and angle 100% IDENTICAL to IMAGE 2 — DO NOT add extra rolled flaps, corner triangles, or puffier cuffs! ONLY introduce tiny organic 2-3px hand-traced boiling-line variation!\n"
            "2. OMIT ALL LEFT AND RIGHT VERTICAL JAPANESE LYRICS (愛せるのかな / 今日は) completely — spotless burgundy background (#8F3737).\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v6_2388_b",
        "title": "99.4s 捧郁金香格子衫麦克斯真 B 稿（100% 锁齐 A 稿纯白闭齿弯笑嘴型，绝不张大嘴！）",
        "files": [
            ["1_src.png", copy_src(3, 2394)],
            ["2_ref_max2388.png", os.path.join(full_dir, "max_2388.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the fresh hand-traced boiling-line B-frame twin of IMAGE 2! "
            "Redraw IMAGE 2 as a fresh hand-inked animation cel matching IMAGE 1's subtle Frame-B line wobble, STRICTLY preserving IMAGE 2's EXACT light-brown choppy bob hair, "
            "large cute round black eyes, tiny nose freckles, pink cheeks, right bare hand holding the yellow tulip, colorful tulip bouquet on bottom-right, brick-red plaid flannel shirt, charcoal T-shirt, "
            "and ESPECIALLY IMAGE 2's EXACT HAPPY CLOSED WHITE TOOTHY GRIN!\n"
            "1. CRITICAL MOUTH LOCK TO IMAGE 2: Keep her mouth as the EXACT SAME small curved white closed-teeth grin (matching IMAGE 1 & IMAGE 2's cute white clenched-teeth smile) — DO NOT open her mouth into a wide pink open mouth!\n"
            "2. ONLY introduce tiny organic 2-3px hand-traced boiling-line animation variation compared to IMAGE 2.\n"
            "3. OMIT THE LEFT AND RIGHT JAPANESE LYRICS (心の / 欠片を) completely — spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
]

batch = {
    "batch_name": "V6 终极杀青最后 3 张！（全部原生对齐 A 稿，彻底毕业！）",
    "tasks": tasks,
}

out_json = os.path.join(root, "external-kit", "current_batch.json")
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(batch, f, ensure_ascii=False, indent=2)

missing = []
for t in tasks:
    for lbl, p in t["files"]:
        if not os.path.exists(p):
            missing.append((t["id"], p))
print(f"Wrote {len(tasks)} tasks to {out_json}. Missing files: {missing}")
