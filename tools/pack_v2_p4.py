import json
import os
import shutil

root = r"F:\ai-pv\max-project"
src_dir = os.path.join(root, "frames", "source")
refs_dir = os.path.join(root, "external-kit", "refs")
full_dir = os.path.join(root, "assets", "full")
stress_dir = os.path.join(root, "assets", "stress-test")
kit_dir = os.path.join(root, "external-kit", "v2-polish4")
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
        "id": "v2_2403_bud",
        "title": "100.1s 开花前合拢小郁金香 + 正常大圆眼（无缝衔接 2410 炸开花蚊香眼！）",
        "files": [
            ["1_src.png", copy_src(1, 2403)],
            ["2_ref_dizzy2424.png", os.path.join(stress_dir, "max_02424_dizzy.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the exact frame RIGHT BEFORE the flower blooms in IMAGE 2! "
            "Redraw IMAGE 1 replacing the red-haired casual girl with Casual Max Caulfield from IMAGE 2 (keeping IMAGE 2's exact hair, face proportions, light-gray zip-up hoodie, pale pink deer-silhouette T-shirt, dark brown camera straps, and burgundy background #8F3737) — "
            "EXCEPT Max has NORMAL CUTE BIG ROUND PURE-BLACK EYES (NO dizzy spiral eyes!) looking curiously with a tiny 'o' mouth at the SMALL CLOSED YELLOW TULIP BUD in front of her right cheek, strictly matching IMAGE 1's exact composition, eye expression, and compact tulip bud size!\n"
            "1. EXACT CONTINUITY WITH IMAGE 2: Keep Max's short choppy light-brown bob hair (#9A6149), 4-6 tiny nose freckles, light pink blush, crisp flat pink neck shadow, open LIGHT-GRAY HOODIE (#B0B0B8), pale pink T-shirt (#F3C6CF), and dark brown camera straps matching IMAGE 2!\n"
            "2. NORMAL EYES & CLOSED TULIP BUD (from IMAGE 1): Wide adorable pure-black round eyes with crisp white catchlights (NO spiral dizzy eyes!), cute tiny 'o' mouth, and a SMALL CLOSED BRIGHT YELLOW TULIP BUD on a slender green stem positioned in front of her right cheek/chin exactly like IMAGE 1 (NOT giant bloomed flower!).\n"
            "3. OMIT THE RIGHT VERTICAL JAPANESE LYRICS (探す旅に出る) completely — pure spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_2948_half",
        "title": "122.8s 宽画幅电影条格子衫麦克斯 微微睁眼（无缝衔接 max_2939 零左移！）",
        "files": [
            ["1_src.png", copy_src(2, 2948)],
            ["2_ref_max2939.png", os.path.join(full_dir, "max_2939.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the exact frame RIGHT BEFORE IMAGE 2 inside the horizontal widescreen cream cinema strip! "
            "Keep IMAGE 2's EXACT horizontal cream strip (#F3EEDB), dark deep-maroon top & bottom letterbox bars (#5B1C1B), exact right-of-center Flannel Max Caulfield placement, light-brown bob hair (#9A6149), tiny nose freckles, small calm mouth, and brick-red plaid flannel collar — "
            "ONLY change Max's eyes from wide open to HALF-LIDDED SLEEPILY OPENING EYES (flat upper eyelids half-closed, just gently blinking open to match IMAGE 1's exact half-open gaze)!\n"
            "1. ZERO SHIFT CONTINUITY WITH IMAGE 2: Keep Max's head position, face contour, choppy light-brown bob hair, freckles, mouth, plaid collar, cream cinema strip, and dark maroon top/bottom letterbox bars in the EXACT SAME pixel positions as IMAGE 2!\n"
            "2. HALF-OPEN EYES (from IMAGE 1): Crisp horizontal straight upper eyelids covering the top half of her pure-black eyes (gentle sleepy waking-up gaze matching IMAGE 1).\n"
            "3. OMIT THE BOTTOM JAPANESE LYRICS (最後は笑えるような) completely — spotless dark maroon bar (#5B1C1B).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_2976_b",
        "title": "124.2s 宽画幅电影条常服麦克斯闭眼微笑 真 B 稿（无背带 + 跨姿态沸腾线）",
        "files": [
            ["1_src.png", copy_src(3, 2982)],
            ["2_ref_wakeup.png", os.path.join(refs_dir, "REF_wakeup_3321.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is Frame B (fresh hand-traced boiling-line twin) of Casual Max smiling peacefully with closed eyes on the left side of the horizontal cream cinema strip! "
            "Redraw IMAGE 1 replacing the red-haired girl with Casual-outfit Max Caulfield from IMAGE 2, strictly preserving IMAGE 1's exact horizontal cream cinema strip (#F3EEDB) with crisp hand-drawn black top/bottom edges, deep dark-maroon top & bottom letterbox bars (#5B1C1B), left-of-center tilted head, peaceful closed-eye smile, and soft cheek blush!\n"
            "1. CASUAL MAX (from IMAGE 2 — NO camera straps!): Short choppy light-brown bob hair (#9A6149 — NO mini duck on head!), serene peaceful curved closed eyes, gentle soft smile, tiny nose freckles, crisp flat pink neck shadow. Light-gray hoodie shoulder (#B0B0B8) + pure pale pink T-shirt (#F3C6CF, NO yellow collar, NO brown camera straps!).\n"
            "2. OMIT THE BOTTOM JAPANESE LYRICS (種を明かして) completely — spotless dark maroon bar (#5B1C1B).\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_3011_hands",
        "title": "125.5s 双手轻轻交叠（原生裸手 + 砖红格子卷袖 + 浅灰卫衣袖，去橙袖扣！）",
        "files": [
            ["1_src.png", copy_src(4, 3011)],
            ["2_ref_dual.png", os.path.join(refs_dir, "REF_dual_0264.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the top-left white gloved hand & giant orange magician cuff with Flannel Max's CLEAN BARE HAND, two thin black wrist loops, and rolled BRICK-RED PLAID FLANNEL CUFF (from left of IMAGE 2), "
            "AND replacing the top-right lavender sleeve with Casual Max's LIGHT-GRAY HOODIE SLEEVE (#B0B0B8, from right of IMAGE 2), strictly preserving IMAGE 1's exact centered cream rectangle (#F3EEDB) with crisp black border, deep dark-maroon outer background (#5B1C1B), and exact overlapping gentle hands pose!\n"
            "1. LEFT HAND (Flannel Max): Clean warm skin-toned bare hand (#FEDFD9 — NO white glove!) resting gently over the right hand, two thin black wrist loops on bare wrist, rolled BRICK-RED PLAID FLANNEL CUFF (#C3484E with sparse dark-red double-line checks — COMPLETELY REMOVE THE ORANGE CUFF AND BLACK BUTTON!).\n"
            "2. RIGHT HAND (Casual Max): Clean bare hand (#FEDFD9) resting underneath, wearing Casual Max's LIGHT-GRAY HOODIE SLEEVE (#B0B0B8).\n"
            "3. OMIT THE BOTTOM JAPANESE LYRICS (君がまた微笑む) completely — spotless deep dark-maroon outer background (#5B1C1B).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_3020_hands",
        "title": "125.8s 双手缓缓松开滑离（原生裸手无手套感 + 浅灰卫衣袖）",
        "files": [
            ["1_src.png", copy_src(5, 3020)],
            ["2_ref_dual.png", os.path.join(refs_dir, "REF_dual_0264.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the top-left white gloved hand gently pulling away with Flannel Max's CLEAN BARE HAND (#FEDFD9 — NO white glove, NO glove wrinkles!) and replacing the top-right lavender sleeve with Casual Max's LIGHT-GRAY HOODIE SLEEVE (#B0B0B8, from right of IMAGE 2), "
            "strictly preserving IMAGE 1's exact centered cream rectangle (#F3EEDB) with crisp hand-drawn black outline, deep dark-maroon outer background (#5B1C1B), and exact tender parting fingertips pose!\n"
            "1. LEFT HAND (Flannel Max): Clean warm skin-toned bare hand (#FEDFD9 — NO white glove!) sliding gently up-left with slender bare fingertips barely brushing the right hand.\n"
            "2. RIGHT HAND (Casual Max): Clean bare hand (#FEDFD9) on the bottom right with LIGHT-GRAY HOODIE SLEEVE (#B0B0B8).\n"
            "3. OMIT THE BOTTOM JAPANESE LYRICS (君がまた微笑む) completely — spotless deep dark-maroon outer background (#5B1C1B).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_3352_lookup",
        "title": "139.7s 刚睡醒直起身抬头向左看（头顶小白鸭 + 纯淡粉无背带常服！）",
        "files": [
            ["1_src.png", copy_src(6, 3352)],
            ["2_ref_wakeup.png", os.path.join(refs_dir, "REF_wakeup_3321.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the red-haired girl with newly-awakened Casual Max Caulfield from IMAGE 2, "
            "strictly preserving IMAGE 1's exact right-of-center upper-body framing, sitting up straighter and LIFTING HER HEAD UP to look curiously toward the upper-left with wide pure-black eyes, cute tiny closed dot mouth, chubby white mini duck perched on top of her head, and classic burgundy background (#8F3737)!\n"
            "1. CASUAL MAX (from IMAGE 2 — STRICTLY NO CAMERA STRAPS!): Short choppy light-brown bob hair (#9A6149), cute chubby white duck with bright orange beak resting cleanly on top of her head, wide curious pure-black eyes looking UP-LEFT matching IMAGE 1, 4-6 tiny nose freckles, crisp flat pink neck shadow. "
            "Slipped-off LIGHT-GRAY HOODIE (#B0B0B8) on her left shoulder over a PURE PALE PINK T-SHIRT (#F3C6CF — NO brown camera straps, NO yellow shirt!).\n"
            "2. OMIT ALL TOP JAPANESE LYRICS AND ALL FLOATING BUTTERFLIES completely — pure spotless burgundy background (#8F3737).\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_3386_lookleft",
        "title": "141.1s 沙发醒来全貌 — 麦克斯与头顶小白鸭一起转头向左张望！（无缝衔接 3360）",
        "files": [
            ["1_src.png", copy_src(7, 3386)],
            ["2_ref_sofa3360.png", os.path.join(full_dir, "max_3360_awake.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Keep the ENTIRE sofa living-room scene from IMAGE 2 100% IDENTICAL — the exact gray sofa with pillows, exact sleeping black-eared white dog on the bottom left, exact white bedside nightstand with potted plant on the right, exact Casual Max body sitting on the sofa (light-gray hoodie, pale pink T-shirt, caramel mini fawn curled on her lap, blue jeans, black-and-white canvas sneakers), and classic burgundy background (#8F3737) — "
            "ONLY turn Max's HEAD AND THE WHITE MINI DUCK ON TOP OF HER HEAD TO FACE LEFT (curiously looking left across the room, matching IMAGE 1's exact leftward head & duck profile turn)!\n"
            "1. ZERO SHIFT CONTINUITY WITH IMAGE 2: Keep the sofa, sleeping dog, nightstand, Max's torso, arms, lap mini fawn, blue jeans, and black-and-white canvas sneakers in the EXACT SAME pixel positions and colors as IMAGE 2 (NO yellow leg warmers, NO fuzzy slippers!).\n"
            "2. LEFTWARD HEAD & DUCK TURN (from IMAGE 1): Max turns her face smoothly toward the left with curious dark eyes, and the chubby white mini duck on top of her head turns sideways to the left in crisp profile with its orange beak pointing left, matching IMAGE 1!\n"
            "3. OMIT ALL JAPANESE LYRICS AND ALL FLOATING BUTTERFLIES completely — pure spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_3432_softgaze",
        "title": "143.0s 竖画框常服麦克斯 温柔低眸凝视（无相机背带 + 干净米白竖框！）",
        "files": [
            ["1_src.png", copy_src(8, 3432)],
            ["2_ref_wakeup.png", os.path.join(refs_dir, "REF_wakeup_3321.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the red-haired girl inside the centered vertical cream portrait frame (#F3EEDB) with Casual Max Caulfield from IMAGE 2, "
            "strictly preserving IMAGE 1's exact vertical cream rectangle size/position with crisp thin black border, burgundy outer background (#8F3737), and tender SOFT HALF-LOWERED GAZE looking gently down-left with a quiet tiny mouth!\n"
            "1. CASUAL MAX (from IMAGE 2 — STRICTLY NO CAMERA STRAPS!): Short choppy light-brown bob hair (#9A6149), tender gently lowered half-lidded dark eyes looking softly down-left matching IMAGE 1's wistful gentle expression, 4-6 tiny nose freckles, crisp flat pink neck shadow. "
            "Pure PALE PINK T-SHIRT (#F3C6CF — ABSOLUTELY NO brown camera strap, NO yellow shirt!) with tiny corner of LIGHT-GRAY HOODIE (#B0B0B8) at bottom-left edge.\n"
            "2. KEEP THE EXACT VERTICAL CREAM RECTANGLE (#F3EEDB) & CRISP HAND-DRAWN BLACK FRAME OUTLINE matching IMAGE 1!\n"
            "3. OMIT ALL JAPANESE LYRICS AND ALL FLOATING BUTTERFLIES completely — pure spotless burgundy outer background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_3516_b",
        "title": "147.2s 头顶小白鸭双手举蓝牌微笑 真 B 稿（跨姿态手绘沸腾线）",
        "files": [
            ["1_src.png", copy_src(9, 3534)],
            ["2_ref_wakeup.png", os.path.join(refs_dir, "REF_wakeup_3321.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is Frame B (fresh hand-traced boiling-line twin) of Casual Max smiling gently while holding the small blue-backed card up to her chin with the chubby white duck perched on her head! "
            "Redraw IMAGE 1 replacing the red-haired girl with Casual Max Caulfield from IMAGE 2, strictly preserving IMAGE 1's exact left-of-center upper-body framing, gentle warm half-lidded eyes with cute cheek blush marks, clean bare right hand holding the small tilted blue-backed card with white border in front of her chin, chubby white mini duck sitting on top of her head, and classic burgundy background (#8F3737)!\n"
            "1. CASUAL MAX (from IMAGE 2 — NO camera straps!): Short choppy light-brown bob hair (#9A6149), cute chubby white duck with orange beak perched on top of her head matching IMAGE 1, warm gentle dark eyes looking forward + soft blush hatch marks + tiny nose freckles. "
            "Open oversized LIGHT-GRAY ZIP-UP HOODIE (#B0B0B8) over pale pink T-shirt (#F3C6CF with subtle minimal white deer silhouette on chest — NO yellow sweater, NO camera straps!). Clean bare hand (#FEDFD9) holding the small blue card with white border.\n"
            "2. OMIT ALL LEFT AND RIGHT VERTICAL JAPANESE LYRICS AND ALL FLOATING BUTTERFLIES/DOTS completely — pure spotless burgundy background (#8F3737).\n"
            "3. " + STYLE_TAIL
        ),
    },
]

batch = {
    "batch_name": "V2 终极打磨 4/4（大结局收官 100s–147s · 最后 9 张！）",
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
