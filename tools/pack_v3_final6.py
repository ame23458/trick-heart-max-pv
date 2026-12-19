import json
import os
import shutil

root = r"F:\ai-pv\max-project"
src_dir = os.path.join(root, "frames", "source")
refs_dir = os.path.join(root, "external-kit", "refs")
full_dir = os.path.join(root, "assets", "full")
polish_dir = os.path.join(root, "assets", "polish")
v2_dir = os.path.join(root, "assets", "v2_polish")
kit_dir = os.path.join(root, "external-kit", "v3-final6")
os.makedirs(kit_dir, exist_ok=True)

# Clean up temporary Chinese-named preview file if present
tmp_cn = os.path.join(root, "review", "final-qc", "v3_补图_preview.jpg")
if os.path.exists(tmp_cn):
    os.remove(tmp_cn)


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
        "id": "v3_1512_a_match",
        "title": "63.0s 纸杯电话格子衫 — 严格同发型/同领口 A/B 伴生稿（对齐 max_1512_b 漂亮碎刘海！）",
        "files": [
            ["1_src.png", copy_src(1, 1512)],
            ["2_ref_1512b.png", os.path.join(full_dir, "max_1512_b.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the fresh hand-traced boiling-line A-frame twin of IMAGE 2! "
            "Redraw IMAGE 2 as a fresh hand-inked animation cel matching IMAGE 1's slight Frame-A line wobble, strictly preserving IMAGE 2's EXACT hairstyle (exact parted choppy light-brown bob bangs & cheek wisps — DO NOT change the bangs!), "
            "EXACT brick-red plaid flannel collar & plaid line pattern, EXACT charcoal T-shirt with tiny centered white cartoon skull icon, EXACT bare hand with two thin black wrist loops holding the yellow paper cup, closed smiling eyes with cute 'w' mouth, and classic burgundy background (#8F3737)!\n"
            "1. LOCK DESIGN 100% TO IMAGE 2: Same choppy parted bob bangs, same hair silhouette, same flannel collar & plaid spacing, same skull size/position, same cup & bare hand — ONLY introduce tiny organic 2-3px hand-traced animation line variation like Frame A vs Frame B in 3774.'s hand-drawn MV!\n"
            "2. OMIT THE RIGHT JAPANESE TEXT AND STRING LINE (失敗ばかりしてきたそれでも) completely — pure spotless burgundy background (#8F3737) to the right of the cup.\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v3_1752_a_match",
        "title": "73.0s 双人竖画框左右对视 — 严格同发型 A/B 伴生稿（对齐 v2_1752_b 利落发型！）",
        "files": [
            ["1_src.png", copy_src(2, 1752)],
            ["2_ref_1752b.png", os.path.join(v2_dir, "v2_1752_b.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the fresh hand-traced boiling-line A-frame twin of IMAGE 2! "
            "Redraw IMAGE 2 as a fresh hand-inked animation cel matching IMAGE 1's slight Frame-A line variation, strictly preserving BOTH characters' EXACT choppy sharp-tipped light-brown bob hairstyles from IMAGE 2 (DO NOT puff up or change the hair tips!), "
            "EXACT two vertical cream panels (#F3EEDB) with crisp black borders, EXACT brick-red plaid flannel shirt on the left Max, EXACT light-gray hoodie + pale pink T-shirt + thin dark brown camera strap on the right Max, and classic burgundy outer background (#8F3737)!\n"
            "1. LOCK BOTH HAIRSTYLES & OUTFITS 100% TO IMAGE 2: Identical sharp choppy hair silhouettes, bangs, eyes, noses, and collars — ONLY introduce tiny organic 2-3px hand-traced boiling-line animation variation!\n"
            "2. OMIT THE BOTTOM JAPANESE LYRICS (少しの痛みが 灯っても) completely — pure spotless burgundy background (#8F3737).\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v3_1851_smear",
        "title": "77.1s 抛球起势高张力锯齿手部残影帧（麦克斯裸手 + 砖红格子卷袖 + 右侧肩角）",
        "files": [
            ["1_src.png", copy_src(3, 1851)],
            ["2_ref_1855.png", os.path.join(v2_dir, "v2_1855_hand.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the energetic 2D anime smear-frame RIGHT BEFORE IMAGE 2! "
            "Redraw IMAGE 1 replacing the jagged white-gloved smear hand & jagged orange cuff with Flannel Max's CLEAN WARM SKIN-TONED BARE HAND SMEAR (#FEDFD9) & rolled BRICK-RED PLAID FLANNEL CUFF SMEAR (#C3484E with sparse dark-red plaid lines and two thin black wrist loops) matching IMAGE 2, "
            "AND replacing the red coat shoulder on the right edge with Max's BRICK-RED PLAID FLANNEL SHOULDER in the exact same position as IMAGE 2!\n"
            "1. AUTHENTIC 3774. HAND SMEAR (from IMAGE 1): Preserve IMAGE 1's exact bold, snappy single-silhouette jagged motion smear (3-4 crisp angular upward-sweeping skin-toned #FEDFD9 finger smear spikes with crisp 1.5-2px pure-black outline — NO white glove, NO orange cuff!), cleanly transitioning into her bare wrist with two thin black loops and her rolled brick-red plaid flannel cuff with matching crisp jagged motion spikes on its trailing edge!\n"
            "2. RIGHT EDGE SHOULDER: Exact same brick-red plaid flannel shoulder silhouette on the far right as IMAGE 2.\n"
            "3. Spotless burgundy background (#8F3737), NO text.\n"
            "4. " + STYLE_TAIL
        ),
    },
    {
        "id": "v3_1870_smear",
        "title": "77.9s 甩手抛球极简纯色块动漫残影帧（暖肤色 + 砖红格子卷袖高速甩手拖影）",
        "files": [
            ["1_src.png", copy_src(4, 1870)],
            ["2_ref_1875.png", os.path.join(v2_dir, "v2_1875_toss.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. Redraw IMAGE 1's bold stylized abstract 2D anime upward-toss hand smear silhouette, replacing the white glove smear & orange/crimson coat smear with Flannel Max's palette from IMAGE 2: "
            "WARM SKIN-TONED BARE HAND SMEAR (#FEDFD9) at the top leading edge sweeping cleanly into a BRICK-RED FLANNEL SLEEVE SMEAR (#C3484E with subtle dark-red plaid motion streaks) below, strictly preserving IMAGE 1's exact dynamic sweeping shape, placement, scale, and spotless burgundy background (#8F3737)!\n"
            "1. EXACT 3774. ABSTRACT SMEAR SHAPE: Keep IMAGE 1's exact bold borderless flat-colored sweeping motion-smear silhouette (NO black outlines on the smear itself, matching IMAGE 1's pure graphic smear look!) — top white layer becomes warm skin peach (#FEDFD9), middle orange + bottom crimson layers merge cleanly into flat brick-red (#C3484E) with 2-3 sleek dark-red diagonal plaid streaks!\n"
            "2. OMIT THE RIGHT VERTICAL JAPANESE LYRICS (解けてくように) completely — pure spotless burgundy background (#8F3737).\n"
            "3. 100% pure flat solid color fills, ZERO gradients, ZERO glow, ZERO blur. 16:9 widescreen."
        ),
    },
    {
        "id": "v3_2153_blow",
        "title": "89.7s S46 侧颜嘟嘴轻轻吹散金色横幅（无缝衔接 fix_2145_side 与 v2_2165_closed！）",
        "files": [
            ["1_src.png", copy_src(5, 2153)],
            ["2_ref_2145.png", os.path.join(polish_dir, "fix_2145_side.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the exact animation beat RIGHT AFTER IMAGE 2! "
            "Keep IMAGE 2's EXACT right-edge side-profile Flannel Max Caulfield (exact short choppy light-brown bob hair #9A6149, exact eye, exact brick-red plaid flannel collar over charcoal T-shirt, exact scale & right-edge position, spotless burgundy background #8F3737) — "
            "ONLY change Max's mouth & chin slightly to match IMAGE 1: gentle CUTE PUCKERED LIPS BLOWING AIR SOFTLY TO THE LEFT (tiny pouty blowing lips with slightly puffed cheek just like IMAGE 1)!\n"
            "1. ZERO SHIFT CONTINUITY WITH IMAGE 2: Same hair, eye, nose frets, pink neck shadow, plaid collar, and exact right-edge framing as IMAGE 2!\n"
            "2. OMIT ALL FLYING GOLDEN PAPER SHARDS ON THE LEFT COMPLETELY — pure spotless burgundy background (#8F3737) across the left three-quarters so Python composites the exact original golden shards cleanly!\n"
            "3. " + STYLE_TAIL
        ),
    },
    {
        "id": "v3_2417_midbloom",
        "title": "100.7s 开花三拍中段 — 中等半开黄花 + 惊讶睁圆眼张嘴（无缝衔接 2403 花苞与 2424 蚊香眼！）",
        "files": [
            ["1_src.png", copy_src(6, 2417)],
            ["2_ref_2403.png", os.path.join(v2_dir, "v2_2403_bud.png")],
        ],
        "prompt": (
            "Generate a 16:9 widescreen image. This is the exact middle animation beat RIGHT AFTER IMAGE 2 (and right before the giant dizzy flower bloom)! "
            "Keep IMAGE 2's EXACT Casual Max Caulfield (exact short choppy light-brown bob hair #9A6149, exact light-gray open hoodie #B0B0B8, exact pale pink deer-silhouette T-shirt #F3C6CF, exact dark brown camera straps, exact head position, spotless burgundy background #8F3737) — "
            "ONLY update the flower and Max's surprised expression to match IMAGE 1: the yellow tulip has now POPPED HALFWAY OPEN INTO A MEDIUM-SIZED BRIGHT YELLOW BLOSSOM (larger than IMAGE 2's closed bud, with a green leaf on the stem, covering her right cheek edge), and Max's normal big pure-black eyes widen slightly in cute surprise with a LARGER OPEN PINK 'O' MOUTH matching IMAGE 1!\n"
            "1. ZERO SHIFT CONTINUITY WITH IMAGE 2: Identical hair silhouette, freckles, hoodie, pink tee, camera straps, and framing — NORMAL BIG ROUND PURE-BLACK EYES (NO dizzy spirals yet!).\n"
            "2. OMIT THE RIGHT VERTICAL JAPANESE LYRICS (探す旅に出る) completely — pure spotless burgundy background (#8F3737).\n"
            "3. " + STYLE_TAIL
        ),
    },
]

batch = {
    "batch_name": "V3 终极零瑕疵收官（真正最后 6 张！其余 13 项全部纯代码 0 成本秒修）",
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
