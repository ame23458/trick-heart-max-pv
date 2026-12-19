import json
import os
import shutil

root = r"F:\ai-pv\max-project"
src_dir = os.path.join(root, "frames", "source")
refs_dir = os.path.join(root, "external-kit", "refs")
full_dir = os.path.join(root, "assets", "full")
kit_dir = os.path.join(root, "external-kit", "v2-polish3")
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
        "id": "v2_1752_b",
        "title": "73.2s 双人竖画框左右对视 真 B 稿（跨姿态防抄袭手绘沸腾线）",
        "files": [
            ["1_src.png", copy_src(1, 1758)],
            ["2_ref_dual.png", os.path.join(refs_dir, "REF_dual_0264.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is Frame B (fresh hand-traced boiling-line twin) of the two vertical cream portrait panels facing each other! "
            "Redraw IMAGE 1 replacing the left red-haired magician with FLANNEL MAX (from left of IMAGE 2) and replacing the right red-haired casual girl with CASUAL MAX (from right of IMAGE 2), "
            "strictly preserving IMAGE 1's exact two vertical cream panels (#F3EEDB) with crisp hand-drawn black outlines, exact side-profile positions facing each other, and classic burgundy outer background (#8F3737)!\n"
            "1. LEFT PANEL (Flannel Max facing right): Short choppy light-brown bob hair (#9A6149 — NO hat, NO twin drills, NO cheek heart!), crisp pure-black side-profile eye + tiny nose freckles + flat pink neck shadow, open BRICK-RED PLAID FLANNEL SHIRT (#C3484E with sparse dark-red double-line checks) over dark charcoal T-shirt (#424243 — NO coat, NO bowtie!).\n"
            "2. RIGHT PANEL (Casual Max facing left): Short choppy light-brown bob hair (#9A6149), curious side-profile eye + tiny open 'o' mouth matching IMAGE 1, open LIGHT-GRAY HOODIE (#B0B0B8) over pale pink T-shirt (#F3C6CF) with thin dark brown camera strap (NO yellow collar!).\n"
            "3. OMIT THE BOTTOM JAPANESE LYRICS (少しの痛みが 灯っても) completely — pure spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_1855_hand",
        "title": "77.3s S40 抛球起势蓄力（原生裸手 + 砖红格子卷袖 + 右侧肩角）",
        "files": [
            ["1_src.png", copy_src(2, 1855)],
            ["2_ref_flannel.png", os.path.join(refs_dir, "REF_flannel_0648.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the white gloved hand & orange magician cuff in the center-bottom with Flannel Max Caulfield's CLEAN BARE HAND, two thin black wrist loops, and rolled BRICK-RED PLAID FLANNEL CUFF from IMAGE 2, "
            "AND replacing the red coat shoulder silhouette on the bottom-right edge with Flannel Max's BRICK-RED PLAID FLANNEL SHOULDER (#C3484E with sparse dark-red double-line checks), strictly preserving IMAGE 1's exact hand gesture, scale, placement, and classic burgundy background (#8F3737)!\n"
            "1. BARE HAND & CUFF: Clean warm skin-toned bare hand (#FEDFD9 — NO white glove, NO glove wrinkles!) in the exact curled finger snap/ready pose of IMAGE 1, two thin black hand-drawn wrist loops on her bare wrist, and rolled BRICK-RED PLAID FLANNEL CUFF (#C3484E with sparse dark-red double-line checks — REMOVE orange cuff completely!).\n"
            "2. RIGHT EDGE SHOULDER: Match IMAGE 1's bottom-right shoulder silhouette in flat BRICK-RED PLAID FLANNEL (#C3484E with subtle dark-red plaid lines).\n"
            "3. Pure spotless burgundy background (#8F3737), NO text.\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_1862_ball",
        "title": "77.6s S40 裸手掌托黄波点杂耍球（砖红格子卷袖 + 去白手套）",
        "files": [
            ["1_src.png", copy_src(3, 1862)],
            ["2_ref_flannel.png", os.path.join(refs_dir, "REF_flannel_0648.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the white gloved hand & orange cuff holding the yellow juggling ball with Flannel Max Caulfield's CLEAN BARE HAND, two thin black wrist loops, and rolled BRICK-RED PLAID FLANNEL CUFF from IMAGE 2, "
            "AND replacing the bottom-right red coat shoulder silhouette with Flannel Max's BRICK-RED PLAID FLANNEL SHOULDER, strictly preserving IMAGE 1's exact hand angle, bright yellow juggling ball with crisp tiny dot pattern, scale, placement, and classic burgundy background (#8F3737)!\n"
            "1. BARE HAND & CUFF: Clean warm skin-toned bare hand (#FEDFD9 — NO white glove, NO glove seam lines!) gently cradling the bright yellow ball from IMAGE 1, two thin black wrist loops around her bare wrist, rolled BRICK-RED PLAID FLANNEL CUFF (#C3484E with sparse dark-red double-line checks — REMOVE orange cuff completely!).\n"
            "2. YELLOW BALL & RIGHT SHOULDER: Keep the exact bright yellow round ball with crisp black outline & clean subtle polka-dot texture in IMAGE 1's exact position; redraw the bottom-right shoulder edge in matching brick-red plaid flannel.\n"
            "3. Pure spotless burgundy background (#8F3737), NO text.\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_1875_toss",
        "title": "78.1s S40 裸手抛球入空放松手型（彻底去手套感与橙袖扣）",
        "files": [
            ["1_src.png", copy_src(4, 1875)],
            ["2_ref_flannel.png", os.path.join(refs_dir, "REF_flannel_0648.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the bottom white gloved hand & orange cuff with Flannel Max Caulfield's CLEAN RELAXED BARE HAND, two thin black wrist loops, and rolled BRICK-RED PLAID FLANNEL CUFF from IMAGE 2, "
            "strictly preserving IMAGE 1's exact floating yellow juggling ball near the top-left, relaxed tossing bare hand at the bottom-left, scale, placement, and classic burgundy background (#8F3737)!\n"
            "1. BARE HAND & CUFF: Clean warm skin-toned bare hand (#FEDFD9 — NO white glove, NO glove creases!) in the exact relaxed downward-tilted tossing pose at the bottom of IMAGE 1, two thin black wrist loops around her bare wrist, rolled BRICK-RED PLAID FLANNEL CUFF (#C3484E with sparse dark-red double-line checks — REMOVE orange cuff completely!).\n"
            "2. YELLOW BALL: Keep the exact bright yellow round juggling ball with crisp black outline and clean polka-dot pattern floating at the exact same spot as IMAGE 1.\n"
            "3. OMIT THE RIGHT VERTICAL JAPANESE LYRICS (解けてくように) completely — pure spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_2001_point",
        "title": "83.4s 站狗旁全身格子衫麦克斯 — 右手食指朝前指向镜头！",
        "files": [
            ["1_src.png", copy_src(5, 2001)],
            ["2_ref_max1944.png", os.path.join(full_dir, "max_1944.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Keep the EXACT full-body Flannel Max Caulfield (short brown bob hair, brick-red plaid flannel shirt, dark charcoal skull T-shirt, dark gray skinny jeans, brown boots), the EXACT sitting black-eared fluffy white dog on the left, exact character scale, and classic burgundy background (#8F3737) from IMAGE 2 — "
            "ONLY change Max's RAISED RIGHT HAND POSE to match IMAGE 1: instead of pointing straight up to the sky, her right bare hand is now POINTING STRAIGHT FORWARD AT THE CAMERA (foreshortened bare hand curled into a loose fist with her index finger pointing directly forward toward the viewer, matching IMAGE 1's exact gesture)!\n"
            "1. EXACT CONTINUITY WITH IMAGE 2: Keep Max's face, hair, brick-red plaid flannel shirt, charcoal skull T-shirt, dark gray jeans, brown boots, left arm hanging straight down, and the sitting white fluffy dog with black ear & black tail in the EXACT SAME pixel positions and sizes as IMAGE 2!\n"
            "2. UPDATED RIGHT HAND (from IMAGE 1): Clean bare right hand (#FEDFD9 — NO white glove, NO orange cuff!) with two thin black wrist loops, held at chest height pointing her index finger DIRECTLY FORWARD toward the viewer (foreshortened forward-pointing gesture exactly like IMAGE 1).\n"
            "3. OMIT ALL JAPANESE LYRICS (つまらない未来は / この手品で) completely — pure spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_2165_closed",
        "title": "90.2s S46 侧颜滑入后温柔闭眼（衔接 fix_2145_side 零跳变）",
        "files": [
            ["1_src.png", copy_src(6, 2165)],
            ["2_ref_flannel.png", os.path.join(refs_dir, "REF_flannel_0648.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the red-haired magician in right-edge side profile with Flannel-outfit Max Caulfield from IMAGE 2, "
            "strictly preserving IMAGE 1's exact right-edge side-profile framing facing left, gentle closed-eye expression with soft blush lines, slightly tilted head, and classic burgundy background (#8F3737)!\n"
            "1. FLANNEL MAX SIDE PROFILE (from IMAGE 2): Short choppy light-brown bob hair (#9A6149 — NO hat, NO twin drills, NO cheek heart!), gentle peaceful closed eye (curved horizontal line with cute slight blush hatch marks matching IMAGE 1), soft calm closed mouth, tiny nose freckles, crisp flat pink neck shadow. "
            "Open BRICK-RED PLAID FLANNEL SHIRT collar (#C3484E with sparse dark-red double-line checks) over dark charcoal T-shirt (#424243 — NO coat, NO bowtie!).\n"
            "2. Pure spotless burgundy background (#8F3737) filling the left three-quarters of the frame, NO text, NO yellow banner.\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_2219_fist",
        "title": "92.5s 变出郁金香前握小拳头蓄力（衔接 max_2200 -> max_2225）",
        "files": [
            ["1_src.png", copy_src(7, 2219)],
            ["2_ref_flannel.png", os.path.join(refs_dir, "REF_flannel_0648.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the red-haired magician with Flannel-outfit Max Caulfield from IMAGE 2, "
            "strictly preserving IMAGE 1's exact right-of-center upper-body framing, focused cute 'o' mouth looking left at her raised clenched fist, and classic burgundy background (#8F3737)!\n"
            "1. FLANNEL MAX (from IMAGE 2): Short choppy light-brown bob hair (#9A6149 — NO hat, NO twin drills, NO cheek heart!), big pure-black eyes glancing left toward her raised fist, cute focused tiny 'o' mouth matching IMAGE 1, 4-6 tiny nose freckles, crisp flat pink neck shadow. "
            "Open BRICK-RED PLAID FLANNEL SHIRT (#C3484E with sparse dark-red double-line checks, rolled sleeves!) over dark charcoal T-shirt (#424243) with tiny centered white cartoon skull icon (NO coat, NO bowtie!).\n"
            "2. RAISED BARE FIST: Her right bare hand (#FEDFD9 — NO white glove, NO orange cuff!) with two thin black wrist loops curled cleanly into a compact upright fist at the exact spot of IMAGE 1 (EMPTY fist — NO flower yet!).\n"
            "3. OMIT THE LEFT VERTICAL JAPANESE LYRICS AND ALL FLOATING PETALS/DEBRIS completely — pure spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_2388_b",
        "title": "99.8s 近景举黄郁金香捧花束露齿笑 真 B 稿（跨姿态手绘沸腾线）",
        "files": [
            ["1_src.png", copy_src(8, 2394)],
            ["2_ref_flannel_crosspose.png", os.path.join(refs_dir, "REF_flannel_crosspose_0624.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is Frame B (fresh hand-traced boiling-line twin) of Flannel Max close-up smiling brightly while holding up a single yellow tulip and hugging a bouquet of tulips! "
            "Redraw IMAGE 1 replacing the red-haired magician with Flannel-outfit Max Caulfield from IMAGE 2, strictly preserving IMAGE 1's exact close-up framing, giant sparkling pure-black eyes, happy toothy grin, raised right bare hand holding a bright yellow tulip, colorful tulip bouquet (pink, white, orange tulips) on the bottom right, and classic burgundy background (#8F3737)!\n"
            "1. FLANNEL MAX CLOSE-UP (from IMAGE 2): Short choppy light-brown bob hair (#9A6149 — NO hat, NO twin drills, NO cheek heart!), giant adorable pure-black eyes, happy open toothy grin matching IMAGE 1, cute pink cheek blush marks, 4-6 tiny nose freckles, crisp flat pink neck shadow. "
            "Open BRICK-RED PLAID FLANNEL SHIRT (#C3484E with sparse dark-red double-line checks) over dark charcoal T-shirt (#424243 — NO coat, NO bowtie!).\n"
            "2. CLEAN BARE HAND & TULIPS: Her right bare hand (#FEDFD9 — NO white glove!) with two thin black wrist loops holding the green stem of the bright yellow tulip on the left; pink, white, and orange tulip bouquet tucked cleanly on the bottom right matching IMAGE 1.\n"
            "3. OMIT ALL JAPANESE LYRICS (心の / 欠片を) completely — pure spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
]

batch = {
    "batch_name": "V2 终极打磨 3/4（中后段 73s–100s · 8 张：双人 B 稿 + 抛球裸手 + 朝前指 + 变花蓄力）",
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
