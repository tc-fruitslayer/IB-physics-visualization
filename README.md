# IB DP Physics · Visual Lab

《Physics for the IB Diploma》（John Allum，Hodder Education 第 3 版，2023 · 2025 新大纲）全书双语可视化伴读。纯静态站点：HTML + Canvas + 离线 KaTeX，不联网可用。双击 `index.html` 打开。

## 内容

- **24 个子主题**（A.1–E.5，覆盖教材 p.1–601），每节一页
- **98 个互动实验**：每页 4–5 个 Canvas 模拟（D.1 / D.2 另含 3D 实验），其中 24 个为 Required-practical 数据实验（打点计时器、胡克定律、弹簧发射器、飞轮惯量、μ 子寿命、量热法、共鸣管、多普勒测速枪、卫星轨道等）
- **98 道原书 Worked examples**：保留原题号、页码、数据与解法，附双语方法要点
- **192 道练习题**：每页 6 道仿真题（含评分点、AO 标签）+ 2 道 quick check，答案可折叠
- **148 条真题推荐**：2025-05 / 2025-11 / 2026-05 新大纲真题；25 份原卷 PDF 收在 `papers/`，点卡片页内全屏预览（右上角也可新标签打开）
- **双语**：英文为主，顶栏 `EN | 中文` 手动切换（记忆在 `localStorage`）

| 主题 | 子主题 | 实验 | 原书例题 |
|---|---:|---:|---:|
| A · Space, time and motion | 5 | 20 | 20 |
| B · The particulate nature of matter | 5 | 20 | 20 |
| C · Wave behaviour | 5 | 20 | 17 |
| D · Fields | 4 | 18 | 19 |
| E · Nuclear and quantum | 5 | 20 | 22 |
| **合计** | **24** | **98** | **98** |

## 使用

1. 双击 `index.html`（或浏览器打开）；首页可按主题筛选、搜索。
2. 每节页面顺序：本页目录（左侧）→ 精讲卡片 → 互动实验 → 公式推导 → 教材例题 → 考场工具箱 → 练习题 → 真题精选 → 上下节导航。
3. 真题卡片点击后在页面内全屏预览 PDF；Esc 或点背景关闭。
4. 中文版：顶栏点「中文」。

## 目录结构

```
IB DP Physics Visualization/
├── index.html              # 首页（搜索 / 主题筛选 / 24 节入口）
├── topics/                 # 24 个主题页 a1-…html … e5-…html
├── papers/                 # 25 份真题原卷 PDF（题目卡片预览用）
├── assets/
│   ├── ibphys.css          # 设计系统（浅色阅读面 + 深色 lab 舞台 + 主题色 A–E）
│   ├── ibphys.js           # 语言切换、Canvas 舞台、真题弹窗
│   └── k3d.js              # 3D Canvas 内核（D.1 / D.2）
├── vendor/katex/           # 离线 KaTeX
├── data/pastpapers.json    # 各节真题推荐索引
├── 进度.md                 # 自动生成的完成状态
├── README.md
└── _工具/                  # 生成 / 校验脚本（见下）
```

## 维护

```bash
python3 _工具/build_index.py          # 重建首页、进度与上下节导航
python3 _工具/validate.py             # 页面门禁（双语、公式、lab、题目、链接）
node _工具/check_math.js              # 全站 KaTeX 公式扫描
python3 _工具/quality_status.py       # 每页 lab / 原书例题统计
python3 _工具/pastpapers.py build     # 重建真题索引并同步 papers/

python3 _工具/bookex.py <slug> _工具/_frag/<id>-bookex.html    # 插入原书例题
python3 _工具/addlab.py <slug> <lab.html> <lab.js> "<EN>" "<ZH>" # 追加实验
```

- `_工具/_work/` 为 PDF 文本 / 页图缓存，已 gitignore，可删。
- `_工具/_frag/` 保存各节原书例题 HTML 片段。
- 当前状态：`quality_status.py` → `missing_enrichment=none`（24/24 全部完成）。

## 来源与说明

- 教材：John Allum, *Physics for the IB Diploma*, 3rd ed., Hodder Education, 2023（书页 = PDF 页码 − 11）。
- 真题：`EDU/_IB真题库/IB DP Physics/`（原卷）与 `EDU/_真题分类库/IB物理/`（逐题 md）。
- 内部教学使用；第三方教材与真题版权归原出版社 / IB 所有。
