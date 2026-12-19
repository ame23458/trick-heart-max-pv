"""Phase 7 Grand Master Assembly:
Combine all 3,768 upgraded & polished frames (Phase 1-2: 787 + Phase 3: 614 + Phase 4: 796 + Phase 5: 588 + Phase 6: 983 = 3,768 frames)
into the 3 final broadcast-grade deliverables in F:/ai-pv/max-project/deliverables/:
  1. max_trick_heart_1080p_clean.mp4            (1080p 24fps clean master, CRF 15, lossless original 48kHz audio)
  2. max_trick_heart_1080p_zh_sub.mp4           (1080p 24fps with all 47 frame-exact Simplified Chinese subtitles burned cleanly)
  3. max_trick_heart_compare_side_by_side.mp4   (Original PV vs Max Caulfield final side-by-side comparison)
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(r"F:\ai-pv\max-project")
SRC_VIDEO = PROJECT_ROOT / "source" / "trick-heart-1080p.mp4"
CUES_JSON = Path(r"F:\ai-pv\trick-heart-roxy-pv\subtitles\cues.zh.json")
FRAMES_ROOT = PROJECT_ROOT / "frames"
DELIV_DIR = PROJECT_ROOT / "deliverables"
FFMPEG = Path(r"F:\ai-pv\tools\ffmpeg\ffmpeg.exe")
FFPROBE = Path(r"F:\ai-pv\tools\ffmpeg\ffprobe.exe")

SEGMENTS = [
    ("phase1-2-opening", 787),
    ("phase3-full", 614),
    ("phase4-full", 796),
    ("phase5-full", 588),
    ("phase6-full", 983),
]

ZH_TEXT_BY_CUE_ID: dict[int, str] = {
    1: "就用掌心这张平平无奇的卡牌吧",
    2: "上演仅此一次的秘密幻术",
    3: "你看呀",
    4: "悄悄消失了",
    5: "今夜也在如星光般的开幕里",
    6: "在这本无机关也无秘密的世界中",
    7: "今天能否试着去爱呢",
    8: "宛如谎言一般",
    9: "却真实无比的时光",
    10: "单凭言语无法诉说 痛苦的过往",
    11: "唯独这张卡牌\\N在一无所有的夜晚",
    12: "献上一个宛如魔法咒语般的魔术",
    13: "略带一丝寂寞的泪水",
    14: "满溢而出的终末感 而你却",
    15: "在卡牌的魔法中展露微笑",
    16: "本该毫无机关与秘密的",
    17: "心灵的碎片",
    18: "踏上追寻的旅途 红心A",
    19: "这渺小脆弱的情感容量",
    20: "即便一路以来总是不断失败",
    21: "直到明天的尽头",
    22: "直到能够展颜欢笑为止",
    23: "绝不能揭穿这份秘密的机关",
    24: "纵使些许痛楚在心头亮起",
    25: "也愿与你一同紧紧相拥",
    26: "仿佛从指缝悄然溜走般",
    27: "无趣的未来就用这场魔术彻底改写\\N所以请",
    28: "只愿你能露出笑容",
    29: "想用绚烂的记忆 拉下帷幕",
    30: "纵然真切地感到煎熬疲惫",
    31: "连一直低头走过的过去也",
    32: "不再伪装成谎言\\N愿能紧紧拥抱并原谅",
    33: "本该毫无机关与秘密的",
    34: "心灵的碎片",
    35: "踏上追寻的旅途 红心A",
    36: "缓缓流逝而去 融化进日常之中",
    37: "揭开那份能让结局绽放笑容的秘密吧",
    38: "直到你再度微笑的那一天",
    39: "紧紧拥抱这如梦似幻的真实时光",
    40: "单凭言语无法诉说 痛苦的过往",
    41: "唯独这张卡牌\\N在一无所有的夜晚",
    42: "献上一个宛如魔法咒语般的魔术",
    43: "略带一丝寂寞的泪水",
    44: "满溢而出的终末感 而你却",
    45: "在卡牌的魔法中展露微笑",
    46: "本该毫无机关与秘密的\\N心灵的碎片",
    47: "踏上追寻的旅途 红心A",
}


def frame_to_ass_time(f: int) -> str:
    sec = f / 24.0
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    cs = int(round((s - int(s)) * 100))
    si = int(s)
    if cs >= 100:
        cs -= 100
        si += 1
    return f"{h}:{m:02d}:{si:02d}.{cs:02d}"


def build_ass_file(ass_path: Path) -> None:
    data = json.loads(CUES_JSON.read_text(encoding="utf-8"))
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Microsoft YaHei UI,46,&H00E4F4FF,&H000000FF,&H0014142E,&H64000000,-1,0,0,0,100,100,2,0,1,3.2,1.5,5,40,40,30,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header.rstrip("\n")]
    for c in data["cues"]:
        cid = int(c["id"])
        st = frame_to_ass_time(int(c["start"]))
        en = frame_to_ass_time(int(c["end"]))
        px, py = c["position"]
        txt = ZH_TEXT_BY_CUE_ID[cid]
        # Subtle fade-in/out 80ms + exact pre-placed non-colliding coordinate from cues.zh.json
        lines.append(f"Dialogue: 0,{st},{en},Default,,0,0,0,,{{\\an5\\pos({int(px)},{int(py)})\\fad(80,80)}}{txt}")
    ass_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote 47-cue ASS subtitle file: {ass_path}", flush=True)


def write_concat_list(list_path: Path, is_compare: bool) -> int:
    lines: list[str] = []
    total = 0
    dur = f"{1.0 / 24.0:.10f}"
    for sub, expected in SEGMENTS:
        base = FRAMES_ROOT / sub / ("compare" if is_compare else ".")
        files = sorted(base.glob("*.png"))
        assert len(files) == expected, f"{sub}: got {len(files)}, expected {expected}"
        for f in files:
            p = str(f.resolve()).replace("\\", "/")
            lines.append(f"file '{p}'")
            lines.append(f"duration {dur}")
            total += 1
    last_p = str((FRAMES_ROOT / SEGMENTS[-1][0] / ("compare" if is_compare else ".") / f"{SEGMENTS[-1][1]-1:05d}.png").resolve()).replace("\\", "/")
    lines.append(f"file '{last_p}'")
    list_path.write_text("\n".join(lines), encoding="utf-8")
    return total


def probe_video(path: Path) -> str:
    res = subprocess.run([
        str(FFPROBE), "-v", "error",
        "-count_frames", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_frames,sample_rate,channels",
        "-of", "default=noprint_wrappers=1", str(path),
    ], capture_output=True, text=True, check=True)
    return res.stdout.strip()


def main() -> None:
    DELIV_DIR.mkdir(parents=True, exist_ok=True)
    main_list = DELIV_DIR / "_concat_main_final.txt"
    cmp_list = DELIV_DIR / "_concat_cmp_final.txt"
    ass_path = DELIV_DIR / "max_trick_heart_zh.ass"

    n_main = write_concat_list(main_list, is_compare=False)
    n_cmp = write_concat_list(cmp_list, is_compare=True)
    assert n_main == 3768 and n_cmp == 3768
    print(f"Verified exact 3,768 frames (main={n_main}, cmp={n_cmp})!", flush=True)

    build_ass_file(ass_path)

    # 1. Clean 1080p 24fps Master
    out_clean = DELIV_DIR / "max_trick_heart_1080p_clean.mp4"
    print(f"[1/3] Encoding Clean Master -> {out_clean}", flush=True)
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-f", "concat", "-safe", "0", "-i", str(main_list),
        "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-r", "24", "-fps_mode", "cfr", "-frames:v", "3768",
        "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart",
        str(out_clean),
    ], check=True)

    # 2. 47-cue Simplified Chinese Subtitled 1080p 24fps Master (burn ASS cleanly onto Clean Master!)
    out_zh = DELIV_DIR / "max_trick_heart_1080p_zh_sub.mp4"
    print(f"[2/3] Encoding 47-Cue Chinese Subtitled Master -> {out_zh}", flush=True)
    # Escape Windows drive colon for FFmpeg ass filter
    ass_escaped = str(ass_path).replace("\\", "/").replace(":", "\\:")
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-i", str(out_clean),
        "-vf", f"ass='{ass_escaped}'",
        "-r", "24", "-fps_mode", "cfr", "-frames:v", "3768",
        "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart",
        str(out_zh),
    ], check=True)

    # 3. Side-by-Side Comparison Master
    out_cmp = DELIV_DIR / "max_trick_heart_compare_side_by_side.mp4"
    print(f"[3/3] Encoding Side-by-Side Comparison Master -> {out_cmp}", flush=True)
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y",
        "-f", "concat", "-safe", "0", "-i", str(cmp_list),
        "-i", str(SRC_VIDEO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-r", "24", "-fps_mode", "cfr", "-frames:v", "3768",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart",
        str(out_cmp),
    ], check=True)

    # Clean up temp concat lists
    main_list.unlink(missing_ok=True)
    cmp_list.unlink(missing_ok=True)

    print("\n=== FFPROBE VERIFICATION ===", flush=True)
    for p in (out_clean, out_zh, out_cmp):
        mb = p.stat().st_size / (1024 * 1024)
        print(f"\n--- {p.name} ({mb:.2f} MB) ---\n{probe_video(p)}", flush=True)


if __name__ == "__main__":
    main()
