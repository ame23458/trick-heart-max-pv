r"""DPI-aware always-on-top 1-2-3 stepper helper for zero-friction Gemini web generation."""
from __future__ import annotations

import ctypes
import json
import os
import shutil
import subprocess
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog

# Make Tkinter crisp and properly sized on Windows 125%/150% DPI displays
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

ROOT = Path(r"F:\ai-pv\max-project")
BATCH_JSON = ROOT / "external-kit" / "current_batch.json"
UPLOAD_DIR = ROOT / "CURRENT_UPLOAD"
INBOX_DIR = ROOT / "inbox"
DOWNLOADS_DIRS = [Path(r"E:\apex"), Path.home() / "Downloads"]
VALID_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


class QuickHelperApp:
    def __init__(self) -> None:
        self.data = json.loads(BATCH_JSON.read_text(encoding="utf-8"))
        self.tasks: list[dict] = self.data["tasks"]
        self.idx = 0
        self.seen_downloads: set[tuple[str, float]] = self._snapshot_downloads()
        self.done_ids: set[str] = set()

        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        INBOX_DIR.mkdir(parents=True, exist_ok=True)

        self.root = tk.Tk()
        self.root.title("Max PV 接力小助手")
        self.root.attributes("-topmost", True)
        self.root.configure(bg="#151821")
        self.root.resizable(True, True)

        pad_x = 14

        # Header
        hdr = tk.Frame(self.root, bg="#1e2433", padx=12, pady=8)
        hdr.pack(fill="x")
        self.lbl_batch = tk.Label(
            hdr, text=self.data.get("batch_name", "当前批次"),
            fg="#94a3b8", bg="#1e2433", font=("Microsoft YaHei UI", 9), anchor="w"
        )
        self.lbl_batch.pack(fill="x")
        self.lbl_task = tk.Label(
            hdr, text="", fg="#f8fafc", bg="#1e2433",
            font=("Microsoft YaHei UI", 11, "bold"), anchor="w"
        )
        self.lbl_task.pack(fill="x", pady=(2, 0))

        body = tk.Frame(self.root, bg="#151821", padx=pad_x, pady=10)
        body.pack(fill="both", expand=True)

        # STEP 1
        s1 = tk.Frame(body, bg="#1e2230", padx=10, pady=8)
        s1.pack(fill="x", pady=(0, 8))
        self.lbl_step1 = tk.Label(
            s1, text="① 上传图：在 Gemini 点 + 上传（Ctrl+A 全选）",
            fg="#e2e8f0", bg="#1e2230", font=("Microsoft YaHei UI", 9, "bold"), anchor="w", justify="left"
        )
        self.lbl_step1.pack(fill="x")
        s1_btns = tk.Frame(s1, bg="#1e2230")
        s1_btns.pack(fill="x", pady=(6, 0))
        tk.Button(
            s1_btns, text="📂 打开图包(可直接拖进网页)", command=self.open_upload_dir,
            bg="#334155", fg="#f8fafc", activebackground="#475569", activeforeground="white",
            relief="flat", cursor="hand2", font=("Microsoft YaHei UI", 9), padx=8, pady=4
        ).pack(side="left", expand=True, fill="x", padx=(0, 4))
        tk.Button(
            s1_btns, text="📋 复制路径", command=self.copy_upload_path,
            bg="#334155", fg="#fde047", activebackground="#475569", activeforeground="#fde047",
            relief="flat", cursor="hand2", font=("Microsoft YaHei UI", 9), padx=8, pady=4
        ).pack(side="left", padx=(4, 0))

        # STEP 2
        s2 = tk.Frame(body, bg="#1e2230", padx=10, pady=8)
        s2.pack(fill="x", pady=(0, 8))
        s2_top = tk.Frame(s2, bg="#1e2230")
        s2_top.pack(fill="x")
        tk.Label(
            s2_top, text="② 发词：回 Gemini 按 Ctrl+V 回车",
            fg="#e2e8f0", bg="#1e2230", font=("Microsoft YaHei UI", 9, "bold"), anchor="w"
        ).pack(side="left")
        tk.Button(
            s2_top, text="📋 重复制提示词", command=self.copy_prompt,
            bg="#2563eb", fg="white", activebackground="#1d4ed8", activeforeground="white",
            relief="flat", cursor="hand2", font=("Microsoft YaHei UI", 8, "bold"), padx=8, pady=2
        ).pack(side="right")
        tk.Label(
            s2, text="（每切换一张，提示词会自动帮你复制进剪贴板！）",
            fg="#86efac", bg="#1e2230", font=("Microsoft YaHei UI", 8), anchor="w"
        ).pack(fill="x", pady=(3, 0))

        # STEP 3
        s3 = tk.Frame(body, bg="#1e2230", padx=10, pady=8)
        s3.pack(fill="x", pady=(0, 8))
        tk.Label(
            s3, text="③ 收图：出图点 Gemini「下载」后点下方大绿钮",
            fg="#e2e8f0", bg="#1e2230", font=("Microsoft YaHei UI", 9, "bold"), anchor="w"
        ).pack(fill="x", pady=(0, 6))
        self.btn_collect = tk.Button(
            s3, text="✅ 已下载！点我自动收图 → 切下一张",
            command=self.collect_and_next,
            bg="#16a34a", fg="white", activebackground="#15803d", activeforeground="white",
            font=("Microsoft YaHei UI", 10, "bold"), relief="flat", cursor="hand2", pady=8
        )
        self.btn_collect.pack(fill="x")

        # Status + Footer navigation
        self.lbl_status = tk.Label(
            body, text="", fg="#93c5fd", bg="#151821",
            font=("Microsoft YaHei UI", 9), anchor="w", justify="left", wraplength=390
        )
        self.lbl_status.pack(fill="x", pady=(0, 8))

        nav = tk.Frame(body, bg="#151821")
        nav.pack(fill="x")
        tk.Button(
            nav, text="⏮ 上一张", command=self.prev_task,
            bg="#262c3d", fg="#e2e8f0", relief="flat", cursor="hand2",
            font=("Microsoft YaHei UI", 9), pady=5
        ).pack(side="left", expand=True, fill="x", padx=(0, 4))
        tk.Button(
            nav, text="📁 手动选图", command=self.manual_pick,
            bg="#262c3d", fg="#e2e8f0", relief="flat", cursor="hand2",
            font=("Microsoft YaHei UI", 9), pady=5
        ).pack(side="left", expand=True, fill="x", padx=4)
        tk.Button(
            nav, text="⏭ 跳过", command=self.next_task,
            bg="#262c3d", fg="#e2e8f0", relief="flat", cursor="hand2",
            font=("Microsoft YaHei UI", 9), pady=5
        ).pack(side="left", expand=True, fill="x", padx=(4, 0))

        self.load_task(0)

        # Auto-fit window cleanly so NOTHING is ever clipped at any Windows DPI!
        self.root.update_idletasks()
        req_w = max(430, self.root.winfo_reqwidth() + 8)
        req_h = self.root.winfo_reqheight() + 8
        sw = self.root.winfo_screenwidth()
        self.root.geometry(f"{req_w}x{req_h}+{max(20, sw - req_w - 24)}+50")
        self.root.minsize(req_w, req_h)

    def _snapshot_downloads(self) -> set[tuple[str, float]]:
        """Ignore older pre-existing files (>5 min old), while allowing a freshly downloaded Gemini image to be grabbed immediately."""
        snap: set[tuple[str, float]] = set()
        now = time.time()
        for d in DOWNLOADS_DIRS:
            if d.is_dir():
                for p in d.iterdir():
                    if p.is_file() and p.suffix.lower() in VALID_EXTS:
                        mt = p.stat().st_mtime
                        if (now - mt) > 300:
                            snap.add((str(p), mt))
        return snap

    def _set_clipboard(self, text: str) -> None:
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()

    def load_task(self, idx: int) -> None:
        self.idx = max(0, min(len(self.tasks) - 1, idx))
        t = self.tasks[self.idx]

        for old in list(UPLOAD_DIR.iterdir()):
            if old.is_file():
                old.unlink()
        for dst_name, src_path in t["files"]:
            shutil.copy2(src_path, UPLOAD_DIR / dst_name)

        self._set_clipboard(t["prompt"])

        done_mark = " ✅已入库" if t["id"] in self.done_ids else ""
        self.lbl_task.config(text=f"第 {self.idx + 1}/{len(self.tasks)} 张：{t['id']}（{t['title']}）{done_mark}")
        self.lbl_step1.config(
            text=f"① 传图：把 CURRENT_UPLOAD 里这 {len(t['files'])} 张图全选传给 Gemini"
        )
        self.btn_collect.config(
            text=f"✅ 已下载！收图({t['id']}) 并切下一张 ({self.idx + 1}/{len(self.tasks)})"
        )
        self.lbl_status.config(
            text=f"状态：已自动准备好 {len(t['files'])} 张图，且 {t['id']} 的提示词已在剪贴板！",
            fg="#86efac",
        )

    def open_upload_dir(self) -> None:
        subprocess.Popen(["explorer", str(UPLOAD_DIR)])
        self.lbl_status.config(
            text="📂 已打开图包目录！全选里面所有图直接拖进 Gemini 网页框，再按 Ctrl+V 就行！",
            fg="#fde047",
        )

    def copy_prompt(self) -> None:
        t = self.tasks[self.idx]
        self._set_clipboard(t["prompt"])
        self.lbl_status.config(text=f"📋 已重新复制 {t['id']} 的提示词！去 Gemini 按 Ctrl+V", fg="#93c5fd")

    def copy_upload_path(self) -> None:
        self._set_clipboard(str(UPLOAD_DIR))
        self.lbl_status.config(
            text="📋 已复制路径！贴到上传弹窗地址栏回车后，以后记得点一下「重复制提示词」",
            fg="#fde047",
        )

    def _find_newest_download(self) -> Path | None:
        candidates: list[tuple[int, float, Path]] = []
        now = time.time()
        for d in DOWNLOADS_DIRS:
            if not d.is_dir():
                continue
            for p in d.iterdir():
                if p.is_file() and p.suffix.lower() in VALID_EXTS:
                    mt = p.stat().st_mtime
                    if (str(p), mt) not in self.seen_downloads and (now - mt) < 1800:
                        # Strongly prioritize Gemini_Generated_Image_* files!
                        prio = 1 if p.name.startswith("Gemini_Generated_Image") else 0
                        candidates.append((prio, mt, p))
        if not candidates:
            return None
        candidates.sort(key=lambda x: (x[0], x[1]), reverse=True)
        return candidates[0][2]

    def _save_to_inbox(self, src: Path) -> None:
        t = self.tasks[self.idx]
        dst = INBOX_DIR / f"{t['id']}{src.suffix.lower()}"
        mt = src.stat().st_mtime
        if src.name.startswith("Gemini_Generated_Image"):
            shutil.move(str(src), str(dst))
        else:
            shutil.copy2(src, dst)
        self.seen_downloads.add((str(src), mt))
        self.done_ids.add(t["id"])

        if self.idx + 1 < len(self.tasks):
            self.load_task(self.idx + 1)
            self.lbl_status.config(
                text=f"🎉 已收 {t['id']} -> inbox\\！（已顺手清走 E:\\apex 里的原文件）\n下一张 {self.tasks[self.idx]['id']} 的图和提示词已自动换好！",
                fg="#86efac",
            )
        else:
            self.lbl_task.config(text=f"🎊 本批 {len(self.tasks)}/{len(self.tasks)} 张全部完成！")
            self.lbl_status.config(
                text="全部自动改名存入 inbox\\ 了！回 Antigravity 喊一声「第 2 批放好了」就行！",
                fg="#fde047",
            )

    def collect_and_next(self) -> None:
        newest = self._find_newest_download()
        if newest is None:
            self.lbl_status.config(
                text="⚠️ 没在 E:\\apex 或 Downloads 看到新下载的图，请先点 Gemini「下载」（或点「手动选图」）",
                fg="#fca5a5",
            )
            return
        self._save_to_inbox(newest)

    def manual_pick(self) -> None:
        init_dir = str(DOWNLOADS_DIRS[0]) if DOWNLOADS_DIRS[0].is_dir() else str(DOWNLOADS_DIRS[1])
        p = filedialog.askopenfilename(
            title=f"选择 {self.tasks[self.idx]['id']} 的生成图",
            initialdir=init_dir,
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.webp")],
        )
        if p:
            self._save_to_inbox(Path(p))

    def prev_task(self) -> None:
        if self.idx > 0:
            self.load_task(self.idx - 1)

    def next_task(self) -> None:
        if self.idx + 1 < len(self.tasks):
            self.load_task(self.idx + 1)

    def run(self) -> None:
        self.root.mainloop()


if __name__ == "__main__":
    QuickHelperApp().run()
