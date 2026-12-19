import json
import os
import shutil

root = r"F:\ai-pv\max-project"
src_dir = os.path.join(root, "frames", "source")
refs_dir = os.path.join(root, "external-kit", "refs")
kit_dir = os.path.join(root, "external-kit", "v2-polish2")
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
        "id": "v2_0534_smear",
        "title": "22.2s 抬手起势高张力动漫残影帧（麦克斯真实小裸手+砖红格子卷袖干净动漫残影，播 3 帧！）",
        "files": [
            ["1_src.png", copy_src(1, 535)],
            ["2_ref_flannel.png", os.path.join(refs_dir, "REF_flannel_0648.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the red-haired magician with Flannel-outfit Max Caulfield from IMAGE 2, "
            "preserving IMAGE 1's exact centered framing, confident half-lidded playful eyes with cute gentle smile, classic burgundy background (#8F3737), "
            "AND preserving the energetic 2D anime smear-frame motion tension — BUT accurately adapted to Max's true slender bare hands and rolled brick-red plaid flannel sleeves!\n"
            "1. CHARACTER & OUTFIT (Flannel Max from IMAGE 2): Short chin-length choppy light-brown bob hair (#9A6149 — NO twin drills, NO hat, NO cheek heart!), "
            "half-lidded confident playful black eyes + cute smile matching IMAGE 1, 4-6 tiny nose freckles, crisp flat pink neck shadow. "
            "Open BRICK-RED FLANNEL PLAID SHIRT (#C3484E with sparse dark-red double-line checks, rolled sleeves!) over dark charcoal T-shirt (#424243) with tiny centered white cartoon skull icon (NO coat, NO bowtie!).\n"
            "2. CLEAN ANIME SMEAR MOTION (NOT giant flesh claws!): Max is rapidly snapping both slender bare hands (#FEDFD9) upward toward her cheeks/shoulders with index fingers playfully pointing inward like IMAGE 1. "
            "Keep her actual bare hands and fingers slender, cute, and properly proportioned (NO oversized white gloves, NO orange cuffs, NO deformed giant meat claws!), "
            "while adding CRISP, STYLISH 2D HAND-DRAWN ANIME MOTION-SMEAR ARCS & SPEED TRAILS trailing cleanly beneath her wrists and rolled brick-red flannel sleeves to convey explosive snappy upward motion!\n"
            "3. OMIT ALL LEFT AND RIGHT VERTICAL JAPANESE LYRICS completely — pure spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_0912_b",
        "title": "38.6s 格子衫微笑托迷你小鹿 真 B 稿（跨姿态防抄袭手绘沸腾线）",
        "files": [
            ["1_src.png", copy_src(2, 918)],
            ["2_ref_flannel_crosspose.png", os.path.join(refs_dir, "REF_flannel_crosspose_0624.png")],
            ["3_ref_fawn.png", os.path.join(refs_dir, "REF_casual_0960.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is Frame B (fresh hand-traced boiling-line twin) of Flannel Max smiling happily while holding the tiny mini fawn on her palm! "
            "Redraw IMAGE 1 replacing the red-haired magician with Flannel-outfit Max Caulfield from IMAGE 2 and replacing the white rabbit on her left palm with the cute caramel-brown MINI FAWN from IMAGE 3, "
            "strictly preserving IMAGE 1's exact framing, head tilt, joyful closed-eye smile, raised right bare hand pointing one index finger up, outstretched left bare palm holding the mini fawn, and burgundy background (#8F3737)!\n"
            "1. FLANNEL MAX (from IMAGE 2): Short choppy light-brown bob hair (#9A6149 — NO hat, NO twin drills, NO cheek heart!), closed-eye joyful happy smile + 4-6 tiny nose freckles + crisp flat pink neck shadow. "
            "Open BRICK-RED PLAID FLANNEL SHIRT (#C3484E with sparse dark-red double-line checks, rolled sleeves!) over dark charcoal T-shirt (#424243) with tiny centered white cartoon skull icon (NO coat, NO bowtie!). "
            "CLEAN BARE HANDS (#FEDFD9 — NO white gloves, NO orange cuffs!), two thin black wrist loops around her left wrist holding the fawn.\n"
            "2. MINI FAWN ON PALM (from IMAGE 3): Cute tiny flat-colored caramel-brown baby deer (#B67E53) with white belly, tiny white back spots, black dot eyes, cute 'w' mouth, and little upturned tail sitting calmly on Max's outstretched bare palm facing left.\n"
            "3. OMIT ALL JAPANESE LYRICS AND DO NOT ADD ANY RANDOM FLOATING DOTS — pure spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_0984_b",
        "title": "40.9s 头顶瞌睡焦糖迷你小鹿特写 真 B 稿（跨姿态手绘沸腾线）",
        "files": [
            ["1_src.png", copy_src(3, 990)],
            ["2_ref_fawn.png", os.path.join(refs_dir, "REF_casual_0960.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is Frame B (fresh hand-traced boiling-line twin) of the close-up mini fawn loafing sleepily on top of Max's head! "
            "Redraw IMAGE 1 replacing the white-and-red rabbit with the cute caramel-brown MINI FAWN from IMAGE 2, and replacing the crimson hair dome beneath it with Max Caulfield's LIGHT-BROWN BOB HAIR DOME (#9A6149), "
            "strictly preserving IMAGE 1's exact right-side close-up framing, loafing pose, and burgundy background (#8F3737)!\n"
            "1. SLEEPY MINI FAWN (from IMAGE 2): Cute chubby flat-colored caramel-brown baby deer (#B67E53) with cream belly/chin, tiny white spots along its back, cute deer ears, and short white-tipped tail, resting peacefully on top of Max's light-brown hair dome (#9A6149) with SLEEPY HORIZONTAL DASH EYES (nearly closed calm eyes) and tiny cute 'w' mouth!\n"
            "2. OMIT THE TWO VERTICAL CREAM LYRIC BOXES ON THE LEFT COMPLETELY — keep the entire left side pure spotless burgundy background (#8F3737) so Python composites the exact original Japanese lyrics cleanly!\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_1028_poke",
        "title": "42.8s 魔术棒轻戳头顶迷你小鹿抬头张望（原生裸手 + 焦糖小鹿）",
        "files": [
            ["1_src.png", copy_src(4, 1028)],
            ["2_ref_flannel.png", os.path.join(refs_dir, "REF_flannel_0648.png")],
            ["3_ref_fawn.png", os.path.join(refs_dir, "REF_casual_0960.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the white-and-red rabbit with the cute caramel-brown MINI FAWN from IMAGE 3, replacing the crimson hair dome with Max's LIGHT-BROWN BOB HAIR DOME (#9A6149), "
            "and replacing the bottom-left white gloved hand & orange cuff with Flannel Max's CLEAN BARE HAND holding the thin magician wand from IMAGE 2, strictly preserving IMAGE 1's exact composition, wand poking angle, and burgundy background (#8F3737)!\n"
            "1. CURIOUS MINI FAWN (from IMAGE 3): Cute flat-colored caramel-brown baby deer (#B67E53) with cream chin/belly, tiny white back spots, perked deer ears, and short white tail loafing on Max's light-brown hair dome (#9A6149), looking curiously down-left with cute round black dot eyes toward the poking wand!\n"
            "2. BOTTOM-LEFT BARE HAND & WAND (from IMAGE 2): Clean warm skin-toned bare hand (#FEDFD9 — NO white glove, NO orange cuff!) with thin black wrist loops on bare wrist, gently holding the thin white-tipped magic wand angled up-right toward the fawn.\n"
            "3. OMIT THE TOP JAPANESE LYRICS COMPLETELY — pure spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_1085_nom",
        "title": "45.2s 迷你小鹿从右上扑飞一口叼走橙牌 + 左下裸手惊讶松开",
        "files": [
            ["1_src.png", copy_src(5, 1085)],
            ["2_ref_flannel.png", os.path.join(refs_dir, "REF_flannel_0648.png")],
            ["3_ref_fawn.png", os.path.join(refs_dir, "REF_casual_0960.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the white-and-red rabbit swooping from top-right with the cute caramel-brown MINI FAWN from IMAGE 3, "
            "and replacing the bottom-left white gloved hand & orange cuff with Flannel Max's CLEAN BARE HAND, two thin black wrist loops, and rolled BRICK-RED PLAID FLANNEL CUFF from IMAGE 2, "
            "strictly preserving IMAGE 1's exact dynamic composition, swooping angle, tiny orange card corner gripped in the animal's mouth, surprised opening bare hand, and burgundy background (#8F3737)!\n"
            "1. SWOOPING MINI FAWN (from IMAGE 3): Cute flat-colored caramel-brown baby deer (#B67E53) with cream belly, tiny white spots along its back, cute deer ears, and short tail swooping diagonally from top-right, mischievously biting the tiny orange card piece in its mouth with one cute closed wink eye and one round black dot eye matching IMAGE 1!\n"
            "2. BOTTOM-LEFT BARE HAND & CUFF (from IMAGE 2): Clean warm skin-toned bare hand (#FEDFD9 — NO white glove!) splaying open in surprise as the card is snatched, two thin black wrist loops on bare wrist, rolled BRICK-RED PLAID FLANNEL CUFF (#C3484E with sparse dark-red double-line checks — REMOVE orange cuff completely!).\n"
            "3. OMIT ALL TOP AND BOTTOM JAPANESE TEXT COMPLETELY — pure spotless burgundy background (#8F3737).\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_1099_peek",
        "title": "45.8s S23 开头常服麦克斯偏左歪头探身小 o 嘴（米白画框过渡帧）",
        "files": [
            ["1_src.png", copy_src(6, 1099)],
            ["2_ref_casual.png", os.path.join(refs_dir, "REF_casual_0960.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the red-haired girl with Casual-outfit Max Caulfield from IMAGE 2, "
            "strictly preserving IMAGE 1's exact cream outer picture-frame border (#F3EEDB) with thin crisp black inner frame outline, burgundy inner background (#8F3737), left-of-center leaning-in peeking pose, tilted head, curious wide round black eyes, and tiny cute surprised 'o' mouth!\n"
            "1. CASUAL MAX (from IMAGE 2): Short chin-length choppy light-brown bob hair (#9A6149 — NO mini fawn on her head in this shot!), wide curious pure-black eyes looking slightly right with tiny surprised 'o' mouth matching IMAGE 1, 4-6 tiny nose freckles, crisp flat pink neck shadow. "
            "Open LIGHT-GRAY ZIP-UP HOODIE (#B0B0B8) over pale pink T-shirt (#F3C6CF) with dark brown camera straps visible on both shoulders (NO yellow hoodie!).\n"
            "2. KEEP THE EXACT CREAM OUTER BORDER (#F3EEDB) AND CRISP HAND-DRAWN BLACK INNER FRAME RECTANGLE matching IMAGE 1!\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_1158_b",
        "title": "48.3s 格子衫托腮思考开心笑 真 B 稿（米白画框 + 跨姿态手绘沸腾线）",
        "files": [
            ["1_src.png", copy_src(7, 1164)],
            ["2_ref_flannel_crosspose.png", os.path.join(refs_dir, "REF_flannel_crosspose_0624.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is Frame B (fresh hand-traced boiling-line twin) of Flannel Max playfully tapping her cheek with a bright open-mouth smile inside the cream-bordered frame! "
            "Redraw IMAGE 1 replacing the red-haired magician with Flannel-outfit Max Caulfield from IMAGE 2, strictly preserving IMAGE 1's exact cream outer frame border (#F3EEDB) with crisp black inner frame outline, burgundy inner background (#8F3737), right-of-center framing, cheerful open-mouth expression with tiny cheek sweatdrop, and finger tapping her cheek!\n"
            "1. FLANNEL MAX (from IMAGE 2): Short chin-length choppy light-brown bob hair (#9A6149 — NO twin drills, NO hat, NO cheek heart!), big shiny pure-black eyes, happy open pink smiling mouth, tiny sweatdrop on cheek, 4-6 tiny nose freckles, crisp flat pink neck shadow. "
            "Open BRICK-RED PLAID FLANNEL SHIRT (#C3484E with sparse dark-red double-line checks, rolled sleeves!) over dark charcoal T-shirt (#424243 — NO coat, NO bowtie!).\n"
            "2. CLEAN BARE HAND: Her right bare hand (#FEDFD9 — NO white glove, NO orange cuff!) with two thin black wrist loops gently tapping her cheek with her index finger, matching IMAGE 1's exact hand position.\n"
            "3. KEEP THE EXACT CREAM OUTER BORDER (#F3EEDB) AND CRISP HAND-DRAWN BLACK INNER FRAME RECTANGLE matching IMAGE 1!\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_1188_b",
        "title": "49.4s 常服星星眼握双拳 真 B 稿（米白画框 + 跨姿态手绘沸腾线）",
        "files": [
            ["1_src.png", copy_src(8, 1194)],
            ["2_ref_casual_crosspose.png", os.path.join(refs_dir, "REF_casual_crosspose_0787.png")],
            ["3_ref_casual_face.png", os.path.join(refs_dir, "REF_casual_0960.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is Frame B (fresh hand-traced boiling-line twin) of Casual Max with sparkling gold star eyes clenching both fists excitedly inside the cream-bordered frame! "
            "Redraw IMAGE 1 replacing the red-haired girl with Casual-outfit Max Caulfield from IMAGE 2 & IMAGE 3, strictly preserving IMAGE 1's exact cream outer border (#F3EEDB) with crisp black inner frame outline, burgundy inner background (#8F3737), centered close-up framing, giant pure-black eyes with bright GOLDEN FOUR-POINT SPARKLE STARS inside, excited cute smile with blush lines, and both clenched bare fists raised in front of her chest!\n"
            "1. CASUAL MAX (from IMAGE 2 & IMAGE 3): Short chin-length choppy light-brown bob hair (#9A6149 — NO mini fawn on her head!), big pure-black eyes with crisp bright golden 4-point sparkle stars inside, cute excited smile + blush hatch marks + 4-6 tiny nose freckles + crisp flat pink neck shadow. "
            "Open LIGHT-GRAY ZIP-UP HOODIE (#B0B0B8) over pale pink T-shirt (#F3C6CF) with dark brown camera straps on shoulders (NO yellow collar!), raising BOTH CLEAN BARE CLENCHED FISTS (#FEDFD9) happily in front of her chest.\n"
            "2. KEEP THE EXACT CREAM OUTER BORDER (#F3EEDB) AND CRISP HAND-DRAWN BLACK INNER FRAME RECTANGLE matching IMAGE 1!\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v2_1236_chest",
        "title": "51.5s S28 格子衫闭眼微笑拍胸脯（米白画框动作帧）",
        "files": [
            ["1_src.png", copy_src(9, 1236)],
            ["2_ref_flannel.png", os.path.join(refs_dir, "REF_flannel_0648.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1 replacing the red-haired magician with Flannel-outfit Max Caulfield from IMAGE 2, "
            "strictly preserving IMAGE 1's exact cream outer frame border (#F3EEDB) with crisp black inner frame outline, burgundy inner background (#8F3737), centered upper-body framing, gentle confident CLOSED-EYE SMILE, right bare hand placed proudly over her chest ('leave it to me!'), and left hand resting on her hip!\n"
            "1. FLANNEL MAX (from IMAGE 2): Short chin-length choppy light-brown bob hair (#9A6149 — NO hat, NO twin drills, NO cheek heart!), serene confident closed-eye smile matching IMAGE 1, 4-6 tiny nose freckles, crisp flat pink neck shadow. "
            "Open BRICK-RED PLAID FLANNEL SHIRT (#C3484E with sparse dark-red double-line checks, rolled sleeves!) over dark charcoal T-shirt (#424243) with tiny centered white cartoon skull icon (NO coat, NO bowtie!).\n"
            "2. CLEAN BARE HANDS & POSE: Right bare hand (#FEDFD9 — NO white glove, NO orange cuff!) resting gently against her chest; left bare hand with two thin black wrist loops resting on her hip, matching IMAGE 1's exact proportions and scale.\n"
            "3. KEEP THE EXACT CREAM OUTER BORDER (#F3EEDB) AND CRISP HAND-DRAWN BLACK INNER FRAME RECTANGLE matching IMAGE 1!\n"
            "4. " + STYLE_TAIL
        ),
    },
]

batch = {
    "batch_name": "V2 终极打磨 2/4（中段 38s–52s + 22s 动漫残影 · 9 张）",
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
