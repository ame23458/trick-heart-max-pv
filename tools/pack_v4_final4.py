import json
import os
import shutil

root = r"F:\ai-pv\max-project"
src_dir = os.path.join(root, "frames", "source")
refs_dir = os.path.join(root, "external-kit", "refs")
full_dir = os.path.join(root, "assets", "full")
kit_dir = os.path.join(root, "external-kit", "v4-final4")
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
        "id": "v4_0606_hand",
        "title": "25.2s 右手向左斜平摊掌接金币（严格对齐原片伸掌角度与位置！）",
        "files": [
            ["1_src.png", copy_src(1, 606)],
            ["2_ref_flannel.png", os.path.join(refs_dir, "REF_flannel_0648.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the white gloved hand & giant orange magician cuff with Flannel Max Caulfield's CLEAN BARE RIGHT HAND, two thin black wrist loops, and rolled BRICK-RED PLAID FLANNEL CUFF from IMAGE 2, "
            "STRICTLY preserving IMAGE 1's EXACT open palm angle tilted diagonally UP-LEFT, exact finger spread, exact small golden coin resting on her palm, exact hand scale and placement (slightly right of center, NOT pushed to far right edge!), and spotless burgundy background (#8F3737)!\n"
            "1. EXACT POSE & PLACEMENT FROM IMAGE 1: Bare warm skin-toned hand (#FEDFD9 — NO white glove!) stretched open diagonally up-left with palm facing up and a small golden coin resting in the center of her palm, matching IMAGE 1's exact silhouette and position!\n"
            "2. WRIST & CUFF (from IMAGE 2): Two thin black hand-drawn wrist loops around her bare wrist, and rolled BRICK-RED PLAID FLANNEL CUFF (#C3484E with sparse dark-red double-line checks — REMOVE orange cuff and black button completely!).\n"
            "3. OMIT THE LEFT JAPANESE LYRICS (言えないから) completely — spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v4_1060_flip",
        "title": "44.2s 藏牌变魔术前竖双指起势手势（原生裸手 + 砖红格子卷袖）",
        "files": [
            ["1_src.png", copy_src(2, 1060)],
            ["2_ref_flannel.png", os.path.join(refs_dir, "REF_flannel_0648.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the white gloved hand & orange magician cuff with Flannel Max Caulfield's CLEAN BARE HAND, two thin black wrist loops, and rolled BRICK-RED PLAID FLANNEL CUFF from IMAGE 2, "
            "STRICTLY preserving IMAGE 1's EXACT upright two-finger-pointing gesture (index and middle fingers extended upward side-by-side, other fingers tucked, card hidden behind fingers!), exact hand scale and left-of-center placement, and spotless burgundy background (#8F3737)!\n"
            "1. BARE HAND & CUFF (from IMAGE 2): Clean warm skin-toned bare hand (#FEDFD9 — NO white glove!) in the EXACT upright two-finger magician gesture of IMAGE 1, two thin black wrist loops around her bare wrist, rolled BRICK-RED PLAID FLANNEL CUFF (#C3484E with sparse dark-red double-line checks — REMOVE orange cuff completely!).\n"
            "2. OMIT ALL TOP-LEFT AND BOTTOM-RIGHT JAPANESE LYRICS (探す旅に出る / ハートのA) completely — spotless burgundy background (#8F3737).\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v4_1512_b_match",
        "title": "64.0s 纸杯电话格子衫 — 严格对齐原版 max_1512 漂亮自然碎刘海与小骷髅 真 B 稿！",
        "files": [
            ["1_src.png", copy_src(3, 1518)],
            ["2_ref_max1512.png", os.path.join(full_dir, "max_1512.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the fresh hand-traced boiling-line B-frame twin of IMAGE 2! "
            "Redraw IMAGE 2 as a fresh hand-inked animation cel matching IMAGE 1's slight Frame-B line wobble, STRICTLY preserving IMAGE 2's EXACT natural airy parted choppy light-brown bob bangs & hair silhouette (DO NOT turn her bangs into thick blunt straight fringe!), "
            "EXACT brick-red plaid flannel collar & plaid line pattern, EXACT charcoal T-shirt with tiny centered white cartoon skull icon, EXACT bare hand with two thin black wrist loops holding the yellow paper cup, closed smiling eyes with cute 'w' mouth, and classic burgundy background (#8F3737)!\n"
            "1. LOCK DESIGN 100% TO IMAGE 2: Identical soft parted choppy bangs, identical hair silhouette, identical flannel collar & plaid lines, identical small skull icon, identical hand & cup — ONLY introduce tiny organic 2-3px hand-traced boiling-line animation variation!\n"
            "2. OMIT THE RIGHT JAPANESE LYRICS AND STRING LINE (失敗ばかりしてきたそれでも) completely — spotless burgundy background (#8F3737) to the right of the cup.\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v4_2940_closed",
        "title": "122.5s 宽画幅电影条格子衫麦克斯 温柔闭眼（零偏移衔接 2948 半睁 -> 2958 全睁！）",
        "files": [
            ["1_src.png", copy_src(4, 2940)],
            ["2_ref_max2939.png", os.path.join(full_dir, "max_2939.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the exact frame RIGHT BEFORE IMAGE 2 inside the horizontal widescreen cream cinema strip! "
            "Keep IMAGE 2's EXACT horizontal cream strip (#F3EEDB), dark deep-maroon top & bottom letterbox bars (#5B1C1B), exact right-of-center Flannel Max Caulfield placement, light-brown bob hair (#9A6149), tiny nose freckles, small calm mouth, and brick-red plaid flannel collar — "
            "ONLY change Max's eyes from open to PEACEFULLY CLOSED SLEEPING EYES (clean curved downward closed eyelash lines matching IMAGE 1's calm closed eyes)!\n"
            "1. ZERO SHIFT CONTINUITY WITH IMAGE 2: Keep Max's head position, face contour, choppy light-brown bob hair, freckles, mouth, plaid collar, cream cinema strip, and dark maroon top/bottom letterbox bars in the EXACT SAME pixel positions as IMAGE 2!\n"
            "2. OMIT THE BOTTOM JAPANESE LYRICS (最後は笑えるような) completely — spotless dark maroon bar (#5B1C1B).\n"
            "3. " + STYLE_TAIL
        ),
    },
]

batch = {
    "batch_name": "V4 终极零瑕疵最后 4 张！（其余 14 项已全部纯代码 0 成本根治！）",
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
