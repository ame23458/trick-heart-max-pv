# 麦克斯的《魔术之心》| Max Caulfield — Trick Heart (トリックハート) 2D 手书 PV

> **“在毫无奇迹的现实里，即便屡屡失败，也要用一场绝不揭穿的温柔魔术，换你展露笑颜。”**  
> 一部以《奇异人生 1（Life is Strange）》主角 **麦克斯·考尔菲尔德（Max Caulfield）** 为主角，全片 **1080p · 24fps · 精确 3,768 帧 / 78 镜头** 逐帧对齐本家《トリックハート / 魔术之心》的 2D 二创手书 PV 完整开源归档。

<p align="center">
  <img src="docs/showcase/showcase_flannel_0648.jpg" width="48%" alt="格子衫麦克斯最高视觉基准帧" />
  <img src="docs/showcase/showcase_casual_0960.jpg" width="48%" alt="常服麦克斯与头顶小鹿最高视觉基准帧" />
</p>
<p align="center">
  <img src="docs/showcase/showcase_star_0888.jpg" width="48%" alt="星光大眼抬头仰望常服麦克斯" />
  <img src="docs/showcase/showcase_v6_ab_qc.jpg" width="48%" alt="终极 V6 真 A/B 沸腾线并排质检图" />
</p>

---

## 项目简介与创作初衷

本项目脱胎于对《奇异人生 1》中麦克斯与克洛伊羁绊的热爱，以及对 MIMI feat. 重音テトSV《トリックハート / 魔术之心》（3774. 手书 PV）温柔童话氛围的共鸣。

经过 **V1 → V6 共六轮逐帧打磨**、沉淀 **174 张 2.7K/1080p 原画** 与 **43 个自研 Python 工程脚本**，全片最终完成广播级 3,768 帧压制并正式投稿至 Bilibili。本仓库不仅用于永久珍藏这段创作历程，更将全流程脚本、提示词规范与血泪踩坑复盘完整开源，希望能帮到未来再次启程的自己，以及更多热爱 2D 二创手书的同好。

> 📖 **强烈推荐阅读**：完整实战经验与避坑手册请见 **[LESSONS_LEARNED.md](LESSONS_LEARNED.md)**（涵盖防 AI 精绘味、真 A/B 沸腾线、代码修图 vs 原生重画边界、蓝蝴蝶与歌词无损分离算法、`quick_helper` 半自动生图工作流等一线总结）。

---

## 视觉与角色彩蛋设计（3774. 纯平涂手书化）

为严格还原 3774. 原片的灵动手绘质感，全片坚持 **1.5–2px 锋利纯黑手绘细线 + 100% 纯平涂大色块（零渐变、零头发高光、零喷枪阴影）**，并融入《奇异人生 1》核心意象：

- **双套服装体系**：
  1. **日常装（沙发醒来、纸杯传声筒等日常镜头）**：纯平涂浅灰拉链连帽卫衣（敞穿）+ 淡粉小白鹿剪影 T 恤 + 深棕相机背带 + 极简拍立得。
  2. **换装（第 3 章借穿瑞秋旧衣，对应舞台/魔术/杂耍镜头）**：纯平涂砖红稀疏双细格纹法兰绒卷袖衬衫 + 炭灰胸口小白骷髅 T 恤 + 两圈纤细手环 + 全程裸手（去除原片白手套、大橘袖与魔术帽）。
- **四大专属彩蛋**：
  1. **复古天蓝大闪蝶（`#63C5F2`）**：Python 逐帧无损提取本家全部动态金色蝴蝶并换色为纯平涂无发光蓝蝴蝶，同时通过细笔画歌词保护层确保蝴蝶与暖金日文歌词交错飞过零互染。
  2. **拍立得红心 A**：原片扑克牌重绘为带有拍立得相纸框感的红心 A。
  3. **头顶迷你小鹿（雌鹿意象）**：替代原片小兔子，呼应麦克斯的精神图腾。
  4. **回溯眩晕蚊香眼**：杂耍翻车后的可爱蚊香眼瘫坐，呼应麦克斯过度使用时间回溯能力后的头晕设定。

---

## 项目核心数据

| 指标 | 数值 |
| :--- | :--- |
| 成片规格 | `1920×1080` · `24 fps` · `157.00 秒` · 精确 `3,768` 帧 |
| 音轨规格 | `AAC 48 kHz` 立体声（无损复用本家原曲） |
| 镜头覆盖 | 全片 `78` 个镜头 · 分 `6` 个 Phase 模块化合成 |
| 原画沉淀 | 共 `174` 张（历经 V1 → V6 六轮精修归档于 `assets/`） |
| 中文字幕 | `47` 条精确帧号中文字幕（`deliverables/max_trick_heart_zh.ass`） |
| 交付成品 | 纯净 1080p 母带 / 中文字幕母带 / 1920×580 本家左右对比审片母带 |

---

## 仓库目录结构

```text
max-project/
├── README.md                  # 项目开源主页（本文件）
├── LESSONS_LEARNED.md         # 🏆 全流程实战经验复盘与避坑手册（核心干货！）
├── PROGRESS.md                # V1 → V6 全阶段生产与迭代里程碑记录
├── PROJECT_HANDOFF.md         # 项目初期方案选型与环境隔离交接文档
├── quick_helper.bat           # 外部高配额渠道一键辅助生图启动器
├── production-queue.json      # 生产任务队列清单
├── source-index.json          # 本家原片 3,768 帧索引表
├── docs/showcase/             # README 精选展示图
├── refs/                      # 麦克斯双服定妆设定参考图
├── assets/                    # 174 张项目原画资产（含全六轮迭代精修归档）
│   ├── stress-test/           # 双服最高基准帧与早期压力测试
│   ├── chorus-s17/            # S17 6.8 秒核心副歌小样原画
│   ├── full/                  # 全片主干原画
│   ├── juggle/                # 13 姿态追踪杂耍原画
│   ├── polish/                # 一轮动态/动作精修原画
│   └── v2_polish ~ v6_polish/ # V2 至 V6 五轮逐帧精修原生重画归档
├── deliverables/              # 外挂字幕（.ass）及终极母带目录
└── tools/                     # 全部 43 个 Python 自动化处理与合成脚本
    ├── color_unify.py         # 全片角色色板 & 8 连通边缘酒红/奶油纸统一引擎
    ├── ab_xray_check.py       # A/B 稿红青透视骨架对齐检测器
    ├── quick_helper.py        # 外部批处理生图助手（剪贴板 + 自动归档）
    ├── pack_v*.py             # 各轮次精准参考图与防漂移提示词打包脚本
    ├── build_phase1_2_opening.py ~ build_phase6.py  # 六阶段核心合成管线
    ├── v3_fast_patch_all.py ~ v6_apply_final3.py    # V3-V6 逐轮手术级精修合帧脚本
    └── build_final_masters.py # 3,768 帧大合龙：三母带压制 + ffprobe 自动校验
```

> **说明**：为遵循版权规范与控制仓库体积，`.gitignore` 已排除本家原片视频（`source/`）、5.76 GB 可自动重建的临时 PNG 逐帧序列（`frames/`）、中间审片视频（`review/`）与临时工作区（`inbox/`、`CURRENT_UPLOAD/`、`external-kit/`）。

---

## 本地复现环境与运行指南

1. **准备依赖环境**（Windows 推荐纯英文路径，避免 OpenCV 中文路径读写异常）：
   - Python 3.11+：`pip install numpy opencv-python-headless Pillow scipy`
   - FFmpeg / FFprobe（通过环境变量 `ROXY_FFMPEG`、`ROXY_FFPROBE` 或系统 PATH 提供）
2. **准备本家原片拆帧**：
   - 自行获取本家 1080p 24fps 原片（Bilibili `BV1ohuu6LEBP`）保存至 `source/trick-heart-1080p.mp4`，运行 `python tools/prepare_source.py` 拆出 3,768 帧源图像至 `frames/source/`。
3. **依次合成六阶段帧序列并应用精修补丁**：
   ```powershell
   python tools/build_phase1_2_opening.py
   python tools/build_phase3.py
   python tools/build_phase4.py
   python tools/build_phase5.py
   python tools/build_phase6.py
   python tools/v3_fast_patch_all.py
   python tools/v4_fast_patch_all.py
   python tools/v4_apply_final4.py
   python tools/v5_apply_final6.py
   python tools/v6_apply_final3.py
   ```
4. **一键压制并校验三套最终母带**：
   ```powershell
   python tools/build_final_masters.py
   ```

---

## 致谢与版权声明

- **原曲与本家 PV**：MIMI feat. 重音テトSV《トリックハート / 魔术之心》（手书原画：3774.，Bilibili `BV1ohuu6LEBP`）
- **工程管线与开源启发**：衷心感谢 B 站 UP 主 `StuG_III` 的开源项目 [StuGRua/trick-heart-roxy-pv](https://github.com/StuGRua/trick-heart-roxy-pv)（MIT License），提供了宝贵的 78 镜头分镜表、中文字幕轴与分层合成架构参考。
- **角色原作**：《Life is Strange / 奇异人生》（DONTNOD Entertainment / Square Enix），本项目仅为非盈利个人同人二创作品与技术复盘归档。
