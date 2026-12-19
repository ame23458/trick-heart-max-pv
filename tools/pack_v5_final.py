import json
import os
import shutil

root = r"F:\ai-pv\max-project"
src_dir = os.path.join(root, "frames", "source")
full_dir = os.path.join(root, "assets", "full")
stress_dir = os.path.join(root, "assets", "stress-test")
v2_dir = os.path.join(root, "assets", "v2_polish")
kit_dir = os.path.join(root, "external-kit", "v5-final")
os.makedirs(kit_dir, exist_ok=True)

# Clean temporary folder if present
tmp_refs = os.path.join(root, "inbox_v5_refs")
if os.path.exists(tmp_refs):
    shutil.rmtree(tmp_refs)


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
        "id": "v5_0048_b",
        "title": "1.8s 举蓝卡手势真 B 稿（严格锁齐 A 稿袖口形状与宽度，消除袖口忽胖忽瘦！）",
        "files": [
            ["1_src.png", copy_src(1, 54)],
            ["2_ref_hand0048.png", os.path.join(full_dir, "hand_0048.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the fresh hand-traced boiling-line B-frame twin of IMAGE 2! "
            "Redraw IMAGE 2 as a fresh hand-inked animation cel matching IMAGE 1's slight Frame-B line wobble, STRICTLY preserving IMAGE 2's EXACT bare hand holding the tilted blue card inside the cream rectangular box, two thin black wrist loops, "
            "and ESPECIALLY IMAGE 2's EXACT brick-red plaid flannel cuff shape, angular cuff fold width, and sparse dark-red plaid line spacing (DO NOT make the cuff rounder, thicker, wider, or puffier than IMAGE 2!).\n"
            "1. CUFF & BOX LOCK TO IMAGE 2: Identical angular flannel cuff width & height, identical bare fingers, identical tilted blue card, identical cream-paper box size & placement — ONLY introduce tiny organic 2-3px hand-traced boiling-line animation variation!\n"
            "2. OMIT THE BOTTOM JAPANESE LYRICS (この何でもない手のひらのカードでさ) completely — spotless burgundy background (#8F3737).\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v5_0966_blink",
        "title": "40.2s 举双手+头顶小鹿 闭眼弯月甜笑 '^ ^' 原画（与 0958 睁眼无缝构成真眨眼动画！）",
        "files": [
            ["1_src.png", copy_src(2, 966)],
            ["2_ref_0960_open.png", os.path.join(stress_dir, "max_00960_casual_final_clean.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the happy closed-eye blinking frame paired with IMAGE 2, matching the joyful closed-eye smiling expression of IMAGE 1! "
            "Keep IMAGE 2's EXACT framing, head position, light-brown choppy bob hair (#9A6149), tiny nose freckles, cute small smile, raised open bare hands, open light-gray zip hoodie, pale-pink white-doe T-shirt, two dark-brown camera straps, and the cute brown mini fawn perched on top of her head — "
            "ONLY change Max's eyes from open to ADORABLE HAPPY CLOSED CURVED SMILING EYES ('^ ^') strictly matching IMAGE 1's happy curved closed eyes (and subtle 2-3px natural hand-drawn boiling-line variation)!\n"
            "1. LOCK DESIGN & POSITION 100% TO IMAGE 2: Identical mini fawn color & pose, identical hoodie collar/straps/pink doe tee, identical hands, identical face & hair contour — ONLY her eyes are happily closed in crisp black curved '^ ^' arches!\n"
            "2. OMIT THE LEFT VERTICAL YELLOW LYRIC BANNER completely — spotless burgundy background (#8F3737).\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v5_1548_b",
        "title": "65.7s 纸杯电话侧脸常服真 B 稿（彻底锁死浅灰卫衣+淡粉小鹿T恤+背带，零肩部瑕疵！）",
        "files": [
            ["1_src.png", copy_src(3, 1554)],
            ["2_ref_max1548.png", os.path.join(full_dir, "max_1548.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the fresh hand-traced boiling-line B-frame twin of IMAGE 2! "
            "Redraw IMAGE 2 as a fresh hand-inked animation cel matching IMAGE 1's slight Frame-B line wobble, STRICTLY preserving IMAGE 2's EXACT side-profile head, choppy light-brown bob hair with ahoge, anxious side-glancing eye, small sweat drops, yellow paper cup with white string going down-left, "
            "and ESPECIALLY IMAGE 2's EXACT outfit structure!\n"
            "1. CRITICAL OUTFIT LOCK TO IMAGE 2: Open light-gray zip hoodie over a flat pale-pink CREWNECK T-shirt with a tiny white doe silhouette, and two dark-brown camera straps cleanly over her shoulders. NO pink hood, NO extra drawstrings, NO mismatched shoulder collar!\n"
            "2. ONLY introduce tiny organic 2-3px hand-traced boiling-line animation variation compared to IMAGE 2.\n"
            "3. OMIT THE LEFT VERTICAL JAPANESE LYRICS (明日の最後) completely — spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v5_1608_b",
        "title": "67.8s 举纸杯格子衫真 B 稿（100% 锁死大圆眼、眼神与单层眉毛，零重影零变小！）",
        "files": [
            ["1_src.png", copy_src(4, 1614)],
            ["2_ref_max1608.png", os.path.join(full_dir, "max_1608.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the fresh hand-traced boiling-line B-frame twin of IMAGE 2! "
            "Redraw IMAGE 2 as a fresh hand-inked animation cel matching IMAGE 1's slight Frame-B line wobble, STRICTLY preserving IMAGE 2's EXACT light-brown choppy bob hair, brick-red plaid flannel shirt with sparse thin dark-red lines, charcoal T-shirt with centered tiny white cartoon skull icon, bare right wrist with two thin black loops holding the yellow paper cup & white string, "
            "and ESPECIALLY IMAGE 2's EXACT eyes and cheerful expression!\n"
            "1. CRITICAL EYE & EXPRESSION LOCK TO IMAGE 2: Keep the EXACT SAME large cute round pure-black open eyes, exact pupil size & gaze direction, clean single thin eyebrows (NO double eyebrows!), tiny nose freckles, small sweat drop, and cheerful open-mouth smile as IMAGE 2!\n"
            "2. ONLY introduce tiny organic 2-3px hand-traced boiling-line animation variation compared to IMAGE 2.\n"
            "3. OMIT THE RIGHT VERTICAL JAPANESE LYRICS (笑えるまでは) completely — spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v5_3368_lookright",
        "title": "140.3s 沙发坐姿往右转头原生原画（头与头顶小白鸭一起转向画面右侧！）",
        "files": [
            ["1_src.png", copy_src(5, 3368)],
            ["2_ref_max3360.png", os.path.join(full_dir, "max_3360_awake.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the right-looking head-turn frame in the exact same sofa scene as IMAGE 2, matching the head-turn pose of IMAGE 1! "
            "Keep IMAGE 2's EXACT gray sofa, sleeping cream dog with black ear on bottom-left, gray side cabinet with small potted plant on right, Max Caulfield's sitting body pose, open light-gray hoodie, pale-pink T-shirt, blue jeans, black sneakers, and cute tiny brown mini fawn curled up on her lap in the EXACT SAME positions — "
            "ONLY turn Max's head AND the small white duck perched on top of her head to look clearly toward the RIGHT side of the image, strictly matching the 3/4 right-facing head angle and right-pointing duck beak in IMAGE 1!\n"
            "1. EXACT SCENE LOCK TO IMAGE 2 + RIGHT HEAD TURN FROM IMAGE 1: Everything below Max's neck stays 100% locked to IMAGE 2; Max's face (choppy brown bob hair, cute round black eyes looking right) and the perched white duck (orange beak pointing right) cleanly face toward the RIGHT side of the frame!\n"
            "2. OMIT ALL GOLDEN BUTTERFLIES AND ALL JAPANESE LYRICS completely — spotless burgundy background (#8F3737).\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v5_3408_card",
        "title": "142.0s 片尾卡片睁大眼常服麦克斯（100% 统一低眸版干净浅灰卫衣+纯净淡粉T恤，零花斑！）",
        "files": [
            ["1_src.png", copy_src(6, 3408)],
            ["2_ref_3432_clean.png", os.path.join(v2_dir, "v2_3432_softgaze.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Match the EXACT vertical rectangular cream-paper card box placement on the right side and wide-eyed curious expression of IMAGE 1, using Max Caulfield's exact face design, hair, and 100% clean clothing from IMAGE 2! "
            "Inside the crisp 2px black-outlined vertical cream-paper card box (#F3EEDB, exact same size and position as IMAGE 1): draw Max Caulfield with light-brown choppy bob hair (#9A6149), tiny nose freckles, crisp flat pink neck shadow, and LARGE CUTE ROUND PURE-BLACK OPEN EYES looking slightly up-left with a tiny surprised 'o' mouth matching IMAGE 1!\n"
            "1. CRITICAL CLEAN OUTFIT LOCK TO IMAGE 2: Dress her in the EXACT SAME spotless pure-flat pale-pink crewneck T-shirt (#FBBFC6) with crisp black shoulder contour and light-gray hoodie sleeve corner on bottom-left as IMAGE 2! ZERO camera straps, ZERO white patchy artifacts, ZERO smudges!\n"
            "2. OMIT ALL GOLDEN BUTTERFLIES AND ALL JAPANESE LYRICS completely — spotless burgundy background (#8F3737) outside the cream card box.\n"
            "3. " + STYLE_TAIL
        ),
    },
]

batch = {
    "batch_name": "V5 终极原生重画 6 张（彻底告别代码硬修，全部 100% 原生无瑕！）",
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
