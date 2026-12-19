# 麦克斯《魔术之心》手书项目交接档案（Project Handoff）

> 本文件完整记录前期调研、参考仓库拆解、角色方案选型与环境验收结果，配合根目录自动加载的 `F:\ai-pv\GEMINI.md` 确保任何新对话都能 100% 继承全部进度。

---

## 一、参考仓库核心技术沉淀（`F:\ai-pv\trick-heart-roxy-pv\`）

参考来源：B 站 UP 主 `StuG_III` 开源项目 `https://github.com/StuGRua/trick-heart-roxy-pv`（洛琪希版《魔术之心》，MIT 代码协议；原曲本家 `https://www.bilibili.com/video/BV1ohuu6LEBP`，MIMI feat. 重音テトSV《トリックハート》）。

### 1. 标准 7 步工程流水线（来自 `docs/production-guide.md`）
1. **锁定输入**：原 PV 1920×1080 24fps（共 3,768 帧 / 157.00 秒）与 48kHz 立体声音频，锁定角色双服装母版。
2. **分镜与动作事件表**：直接复用/适配 `full-shot-map.json`（78 个半开整数区间 `[start, end)`）和 `templates/pv-planning/`（`shots.csv`、`pose-events.csv`、`layers.csv`、`reviews.csv`）。
3. **分层设计**：明确每一帧对象的唯一来源（`source_video` / `generated_cel` / `reconstructed_background` / `subtitle`）与 `z_order`，避免双道具叠加造成重影。
4. **高难镜头原型验证（先小样后量产）**：优先验证接触点、移动画框、杂耍循环、前景遮挡等硬骨头。
5. **受控批量生图**：每次生成均记录参考图、裁剪框、提示词、SHA256 与消费镜头到 JSON manifest；提示词采用 `precise-object-edit` 思路（锁死 16:9 画布、构图与机位，只改指定局部）。
6. **全片审片与逐帧验片**：使用 `tools/review_server.py` 启动 `review.html` 本地审片器，检查帧边界与运动连贯性。
7. **压制与验证**：`libx264 -crf 15 -preset slow -pix_fmt yuv420p` 无损复用原音轨 `-c:a copy`，同步生成中文字幕版与 `原片 vs 自制` 左右对比版。

### 2. 关键避坑经验（来自仓库 `docs/` 与 `tools/`）
- **边缘连通抠图**（`tools/revision4_layers.py`）：通过 8 连通域仅从画布边缘向内去背，防止误抠人物脸颊/嘴唇的同色阴影。
- **裸手处理**（`opening_hand`）：本项目麦克斯第二套衣服为裸手，可直接参考仓库中 `opening_hand` 的裸手前景手指遮挡逻辑。
- **动态跟踪不要用脸宽做缩放基准**：角色脸型不同或被道具遮挡时，应以头发/衣服稳定区域配准跟踪。
- **中文路径避坑**：Windows 下 OpenCV 读写中文路径易出错，本项目统一保持 `F:\ai-pv\` 纯英文路径。

---

## 二、麦克斯（Max Caulfield）已定稿视觉方案

### 1. 选角与主题契合点
- **主题对应**：《魔术之心》讲述“在毫无奇迹的现实中，即便屡屡失败，也用一场绝不能揭穿秘密的温柔小魔术改写未来、只为让你展露笑颜”——与麦克斯不断回溯时间拯救克洛伊（Chloe）的故事高度契合。
- **角色备忘（未来第二弹意向）**：用户还非常喜欢《Demons Roots》的**波琉卡 / 戴斯波丽卡**（若未来制作第二弹，不使用使徒形态服装，改用常服/便服），以及《海市蜃楼之馆》的**吉赛尔**。

### 2. 参考图归档位置（`F:\ai-pv\max-project\refs\`）
- **最终母版定妆图**：`F:\ai-pv\max-project\refs\max_master_sheet_v1.jpg`
  - 画风：《魔术之心》原 PV 同款复古细线 2D 手绘风（暖米白纸底 + 深酒红画框）。
  - 左侧日常装：灰色拉链连帽卫衣 + 粉色小鹿剪影 T 恤 + 挂脖拍立得 + 黄色纸杯电话 + 头顶迷你小鹿 + 蓝蝴蝶。
  - 右侧换装（《奇异人生 1》第 3 章克洛伊家借穿瑞秋旧衣）：暗红黑格子法兰绒衬衫（卷袖敞穿）+ 深灰骷髅乌鸦印花 T 恤 + 编织手环 + 裸手拿拍立得红心 A 牌 + 3 只蓝蝴蝶。
- **前期 3 套试稿存档**：`F:\ai-pv\max-project\refs\archive\`（保留 A/B/C 三套早期对比方案备查）。

---

## 三、本地隔离环境清单

| 组件 | 路径 / 版本 | 备注 |
| :--- | :--- | :--- |
| 项目工作区 | `F:\ai-pv` | F 盘剩约 86.9 GB；严禁向 C 盘（仅剩 5.8 GB）写缓存 |
| Python 虚拟环境 | `F:\ai-pv\.venv\Scripts\python.exe` | Python 3.13.14；已装 `numpy 2.5.3`、`opencv-python-headless 5.0.0.93`、`Pillow 12.3.0`、`scipy 1.18.1` |
| FFmpeg / FFprobe | `F:\ai-pv\tools\ffmpeg\ffmpeg.exe` & `ffprobe.exe` | 绿色便携版 v9.1；运行仓库脚本时设置环境变量 `ROXY_FFMPEG` 和 `ROXY_FFPROBE` 指向此处 |
| 参考开源仓库 | `F:\ai-pv\trick-heart-roxy-pv\` | 完整 clone 自 `StuGRua/trick-heart-roxy-pv` |
| 本家原 PV 源 | `F:\ai-pv\max-project\source\trick-heart-1080p.mp4` | AV1 1920×1080 24fps 实测 3,768 帧 + AAC 48kHz 立体声 7,360 帧（11.87 MB，与参考基准 100% 对齐） |
| 本项目目录 | `F:\ai-pv\max-project\` | 后续自制代码、素材清单、生成图、临时帧缓存（`frames/`）均放在这里，做完可一键删 `frames/` 腾空间 |

### 激活环境参考命令（PowerShell）
```powershell
$env:ROXY_FFMPEG  = "F:\ai-pv\tools\ffmpeg\ffmpeg.exe"
$env:ROXY_FFPROBE = "F:\ai-pv\tools\ffmpeg\ffprobe.exe"
F:\ai-pv\.venv\Scripts\python.exe --version
```
