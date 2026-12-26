# TOPIC_GUIDE · 夜间自动推进施工规范（IB DP Physics Visualization）

> 每晚 23:50 自动执行；目标：把 `_工具/topic_tool.py next` 队列清空（全书 24 节）。
> 每晚做 **2–3 节**（质量优先，至少 2 节）；做完立即 `build_index.py` + `validate.py` + 截图检查。
> 全部完成后 `topic_tool.py next` 打印 `ALL_DONE`，此时只做一次全站复核并在回复里说明已完成。

## 0. 路径与只读边界

- 项目根：本目录（`IB DP Physics Visualization/`）
- 只允许写：本项目目录；不要改 `NC Visualization` / `Boas` / `Griffiths` / `Thermal` 任何文件（这些不在本项目内）。
- 只读：原书 PDF（`_工具/plan.json` 里的 `pdf` 路径）、`~/Desktop/EDU/_真题分类库/IB物理`、`~/Desktop/EDU/_IB真题库/IB DP Physics`（`pastpapers.py` 已处理）。
- 禁止：删文件、改 plan.json 的已有条目（只允许在必要时修正错字）、引入任何外网资源（`http(s)://` 会被 validate 判失败）。

## 1. 每节的标准流程

```bash
cd "<项目根>"
python3 _工具/topic_tool.py status                 # 看进度
python3 _工具/topic_tool.py next --count 3         # 取待做主题 id / slug / 书页
python3 _工具/topic_tool.py text c1                # 抽该节 PDF 文本（含 SYLLABUS CONTENT / 标题 / 例题）
python3 _工具/topic_tool.py render c1 --first 4    # 需要核对公式/图时渲染书页 PNG 查看
python3 _工具/pastpapers.py show c1                # 看该节真题推荐摘要（确认主题匹配）
python3 _工具/pastpapers.py fragment c1            # 生成真题 <a class="pp"> HTML 片段
```

1. **读相邻参考页**：`topics/a1-kinematics.html`（3 labs + 6 题 + 完整结构）、`topics/b2-greenhouse-effect.html`（2 labs 紧凑版）、`topics/b4-thermodynamics.html`（复杂模拟）。
2. 从 `plan.json` 拿 `id / title_en / title_zh / pages / sims(3 个建议模拟名) / level`。
3. 写 `topics/<slug>.html`（下一节「页面骨架与必查项」）。
4. 把 `pastpapers.py fragment <id>` 的输出替换到 `__PASTPAPERS__`（若页面里直接留占位符，validate 会报 `@@`/`TODO`? 不会，但 `a.pp` 会缺 → 必须替换）。
5. 运行：
   ```bash
   python3 _工具/build_index.py     # 重建 index.html、进度.md、注入上下节
   python3 _工具/validate.py        # 必须全 OK；失败就修
   ```
6. **视觉检查**（必做）：无头 Chrome 截图整页（`--window-size=1300,9000`，`--virtual-time-budget=6000`），用 PIL 裁段或 `ViewImage` 看：首屏、每个 lab 的初始帧、中文版（URL 末尾加 `#lang=zh`，或检查 `.zh` 文案不溢出）。也可用 `--enable-logging=stderr` 抓 JS 报错。
7. 如果 lab 有交互，按键/变量合理性自查（例：加热曲线平台位置、PV 循环效率 < 卡诺、分压器 25°C 输出 8.0 V 等）。心算或写一小段 Node/Python 验算。
8. 收尾：`python3 _工具/validate.py` 再跑一遍；`进度.md` 已自动更新。

## 2. 页面骨架与必查项（validate.py 硬性要求）

- `<html lang="en" data-lang="en" data-theme="X">`（X = A/B/C/D/E），`<body data-theme="X">`。
- `<head>` 顺序：
  1. charset / viewport / `<title>§{id} {title_en} · {title_zh} | IB DP Physics · Visual Lab</title>`
  2. 防闪烁内联脚本：`(function(){try{var l=localStorage.getItem('ibphys_lang_v1');if(l==='zh'||l==='en')document.documentElement.setAttribute('data-lang',l);}catch(e){}})();`
  3. `<link rel="stylesheet" href="../vendor/katex/katex.min.css">`
  4. `<link rel="stylesheet" href="../assets/ibphys.css">`
- 顶栏：品牌（link `../index.html`）、crumb（Theme X / §id / 标题 en+zh）、返回目录链接、语言切换按钮 `data-lang-btn="en"` / `data-lang-btn="zh"`。
- `.page > aside.sidebar > .sidebox`：`本页目录` 锚点（精讲 3–5 + 每个 lab + exam + practice + pastpapers）；`.sidefoot` 写 `Book §id · pp.a–b`、`N interactive labs · 6 exam-style questions`。
- `<main class="maincol">`：
  1. `section.thero`：kicker（id chip + level chip SL+HL / HL only + 一句主题语）、`<h1><span class="en">…</span><span class="zh">…</span></h1>`、`.tlead` 双语、`.tmeta` 4 个 chip。
  2. **精讲卡片** 3–4 张 `section.card`（id 对应侧栏）：概念/公式/表格/易错点。所有段落成对 `.en` / `.zh`（`<p class="en">…</p><p class="zh">…</p>` 或行内 span），公式 `$...$` / `$$...$$`。每张卡至少 1 个 `.eq` 或 `.tbl` 或 `.grid2/.grid3`。
  3. **模拟** 2–3 个 `section.lab`：结构照抄 a1：
     ```html
     <section class="lab" id="lab1">
       <div class="labhead"><div class="labnum">01</div><div class="labt">
         <div class="labk"><span class="en">Interactive Lab · …</span><span class="zh">互动实验 · …</span></div>
         <h3><span class="en">…</span><span class="zh">…</span></h3>
         <p><span class="en">…</span><span class="zh">…</span></p></div></div>
       <div class="stagewrap"><div class="stage">
         <canvas id="cv1"></canvas>
         <div class="overlay" style="left:auto;right:12px"><span class="badge amber" id="b1x">…</span></div>
       </div></div>
       <div class="controls">… sliders (.ctl + input[type=range] + .v 读数) / 按钮 .lbtn (.amber 主按钮, .ghost 次按钮) …</div>
       <div class="readout"><div class="ro"><div class="rl">label</div><div class="rv" id="…">…</div></div>…</div>
       <div class="labnote">…试试…</div>
     </section>
     ```
     画布逻辑尺寸用 **820×400~440**；`IBP.stage(cv, 820, 430, draw)`；`draw(ctx, W, H)` 内用逻辑坐标；开头 `IBP.bg(c, W, H, {grid:40})`。深色底上的文字用 `IBP.label(ctx, text, x, y, {color:'#cbd5e1', size:12, align:'left'})`，语言切换：`IBP.t('EN','中文')`。
  4. **Exam toolkit** 卡片：`Do` / `Traps` 两栏（双语）+ 末尾 `.eq` 公式条。
  5. **Practice** 卡片：`div.qlist` 里 6 个 `.q`：
     ```html
     <div class="q">
       <div class="qhead"><span class="qno">Q1</span><span class="qtag">MCQ · 1 mark</span><span class="qtag ao">AO1</span></div>
       <div class="qtext"><p class="en">…</p><p class="zh">…</p><ul class="choices"><li><b>A</b> …</li>…</ul></div>
       <details class="sol"><summary><span class="en">Show answer</span><span class="zh">查看答案</span></summary>
         <div class="solbody"><p><span class="ansline">Ans X</span></p><p class="en">…</p><p class="zh">…</p></div></details>
     </div>
     ```
     题目要覆盖：1 道 MCQ、2–3 道结构化计算（给分值 + mark points）、1 道 AO3 Explain。数字要验算正确。
  6. **Past-paper picks** 卡片：`div.pplist` 内放 `pastpapers.py fragment <id>` 的输出；卡片头两行双语说明；可加一句 `.pastnote` 提示。不要在页面里内嵌 EDU 以外的链接。
  7. `<nav class="pagenav" id="pagenav"><!-- PAGENAV:START --><!-- PAGENAV:END --></nav>`
- 页尾脚本顺序固定：
  ```html
  <script src="../vendor/katex/katex.min.js"></script>
  <script src="../vendor/katex/contrib/auto-render.min.js"></script>
  <script src="../assets/ibphys.js"></script>
  <script>IBPInitTopic(); /* 页面各 lab 的 IIFE */</script>
  ```
- validate.py 还会查：文件 >12 KB、`.lab` ≥2、`<canvas>` ≥2、`details.sol` ≥3、`a.pp` 存在、含 `§{id}`、断链、外链 `http(s)://`（不准有）。

## 3. 各 lab 通用写法 & 坑

- 每个 lab 一个 IIFE：`var cv=document.getElementById('cv1'), $=function(id){return document.getElementById(id)};`
- 读取滑块：`+el.value`；滑块的 id 不要与读数框 id 同名！`(例如 slider id=l3T，读数 id=l3lm，徽章 id=b3T)`。
- 更新函数 `update()`（写 readout + 按钮文字）与 `draw()` 分离；`var redraw = IBP.stage(cv, W, H, draw);`
- 语言切换必须重绘与重写 canvas 内文字/徽章：`IBP.onLang(function(){update(); redraw();});`
- 动画用 `requestAnimationFrame`；需要暂停的按钮切换 `playing`；不要让 rAF 在页面隐藏后仍狂算（可接受但保持简单）。
- 滑块的 `input` 事件里要 `update(); redraw();`；`select` 要同时监听 `input` 与 `change`。
- 物理公式核对标准值：
  - g = 9.81；R = 8.31；k = 1.38e-23；N_A = 6.02e23；e = 1.60e-19；σ = 5.67e-8；c = 3.00e8；h = 6.63e-34；hc = 1.99e-25；b(Wien) = 2.898e-3 m K；1 eV = 1.60e-19 J；1 u = 931.5 MeV/c²；地球质量 5.97e24 kg，半径 6.37e6 m；S = 1361 W/m²。
  - 单位换算：kPa×L = J；eV→J ×1.6e-19；°C→K +273.15。
- 每一帧动画都要 `redraw()` 才会动；静态页面初始也要调用一次 `update(); draw 已由 stage 首绘`。
- 小屏不要溢出：canvas 宽 100% 自适应；文字 size ≥10.5（逻辑像素），别写太长单行（用 `IBP.t` 简短版）。
- 视觉审美检查：注意 label 不要互相覆盖、不要溢出画布边界、不要被 `.overlay` 徽章挡住（用 `style="left:auto;right:12px"` 把徽章挪右上）。
- `c.roundRect` 现代 Chrome/Safari 都支持；若需稳妥可自带 helper（a1 里有示例）。

## 4. 剩余 14 节的内容蓝图（每节建议 2–3 个 lab，编号顺序=讲授顺序）

> 每节先 `topic_tool.py text <id>` 对照原书小节标题与例题；以下为最低覆盖要求。

### C.1 Simple harmonic motion（书 p.313–334，SL + HL）
- 精讲：SHM 定义（a ∝ −x，指向平衡位置）；周期/频率/角频率 $\omega=2\pi f=2\pi/T$；$x=x_0\cos\omega t$、$v=\pm\omega\sqrt{x_0^2-x^2}$、$a=-\omega^2x$；弹簧振子 $T=2\pi\sqrt{m/k}$；单摆 $T=2\pi\sqrt{L/g}$；SHM 能量：$E=\tfrac12 k x_0^2=\tfrac12 m\omega^2 x_0^2$，动能/势能转化；阻尼（轻/临界/过阻尼）、共振与受迫振动（HL）。
- Labs：① 弹簧-质量 SHM（滑块 m、k、振幅；实时画 x–t 与 v–t、相图或能量条；周期读数）② 单摆 + 阻尼（L、g、阻尼系数；振幅包络指数衰减、T=2π√(L/g)）③ SHM 能量条（x 滑块显示 Ek/Ep 交换/总能量条形）。
- 题：SHM 方程读 x0/T/ω；弹簧周期比；单摆求 g；最大速度/加速度；能量；共振曲线解释。

### C.2 Wave model（p.335–349，SL + HL）
- 精讲：波是振动/扰动的传播，传递能量不传物质；横波/纵波；波前、波峰/波谷、压缩/稀疏；波长、频率、周期、振幅、波速 $v=f\lambda$；波速由介质决定（弦 $v=\sqrt{T/\mu}$、声等）；电磁波谱与真空光速；波的图像（displacement–position vs displacement–time）；强度 $I\propto A^2$。
- Labs：① 横波/纵波动画（A、f、v；粒子在原位振动 vs 波前进；显示 λ、周期；纵波用疏密点）② 波形图 vs 振动图（同一粒子 x–t 与某时刻 y–x 并排，滑块 t/位置）③ 波速/介质探索（弦张力/线密度或 f–λ 关系）。
- 题：v=fλ、周期、波数、图像读 λ 与 A、横纵波辨别、电磁波谱顺序/真空中 c。

### C.3 Wave phenomena（p.350–382，SL + HL）
- 精讲：反射；折射（$n=c/v$，Snell $n_1\sin\theta_1=n_2\sin\theta_2$，折射率与频率/波长关系）；全内反射（临界角 $\sin\theta_c=n_2/n_1$，光密→光疏）；衍射（缝宽≈λ 显著；单缝公式 $\theta\approx\lambda/b$ HL）；叠加原理；干涉（相干条件、光程差 $n\lambda$ 加强 / $(n+\tfrac12)\lambda$ 相消）；双缝 $s=\lambda D/d$；衍射光栅 $d\sin\theta=n\lambda$（$d=1/N$）；偏振（Malus $I=I_0\cos^2\theta$，偏振片/反射起偏）。
- Labs：① 折射与全内反射（θ1 滑块、n1/n2，Snell 定律算 θ2，临界角标记，TIR 提示）② 双缝/单缝干涉（λ、d、D 滑块；屏幕强度图样与条纹间距读数）③ 光栅/偏振（选一个：偏振 Malus 滑块+两个偏振片动画）。
- 题：Snell 计算；临界角；双缝条纹间距；光栅；干涉条件；偏振强度；解释衍射/相干。

### C.4 Standing waves and resonance（p.383–399，SL + HL）
- 精讲：驻波形成（两列反向行波叠加）；节点/波腹；弦/管谐波公式（弦两端固定 $f_n=n v/(2L)$；开管 $f_n=n v/(2L)$；闭管 $f_n=(2n-1)v/(4L)$）；波速 $v=\sqrt{T/\mu}$；共振、自然频率、共振曲线与阻尼（HL）、品质因数 Q?（按书）。
- Labs：① 弦上驻波（n=1..5、T、μ；画面实时显示包络与节点；f_n 读数）② 管中驻波（开管/闭管切换，显示位移/压强包络与允许 n）③ 共振曲线（受迫频率比滑块，振幅/能量响应，阻尼改变峰高宽）。
- 题：基频/谐波计算；闭管长度；节点位置；v=√(T/μ)；共振解释。

### C.5 Doppler effect（p.400–410，SL + HL）
- 精讲：多普勒效应（源/观察者相对运动改变频率）；公式 $f'=f\dfrac{v\pm v_o}{v\mp v_s}$（符号表）；马赫锥/激波（HL）；光的多普勒红移/蓝移（$\Delta\lambda/\lambda\approx v/c$ for v≪c；红移=远离）；宇宙学红移、哈勃定律 $v=H_0d$?（按书；2025 大纲 C.5 含天体红移）。
- Labs：① 运动波源波前动画（源速滑块 0–1.5c 声速；波前圆压缩/拉伸；显示发射/接收频率读数与公式）② 天体红移/蓝移光谱（星系退行速度滑块，吸收线整体位移，示意 Spectrum）；③ 多普勒公式交互（v_s、v_o、f 滑块 + 方向，实时 f′）。
- 题：救护车经过频率变化；公式符号；红移计算速度；解释波前压缩。

### D.1 Gravitational fields（p.411–441，SL + HL）
- 精讲：场与引力场；牛顿万有引力 $F=Gm_1m_2/r^2$；场强 $g=F/m=GM/r^2$；点质量/球形均匀行星（外同点质量）；引力势能 $E_p=-GMm/r$（选 0 在无穷远）；引力势 $V=-GM/r$；等势面；轨道（开普勒三定律 + 圆轨道 $v=\sqrt{GM/r}$、$T^2\propto r^3$）；能量（总能量 $E=-GMm/(2r)$，逃逸速度 $\sqrt{2GM/R}$）；卫星（同步/极轨）；HL 补充（按书：双星/位力? 用书的覆盖）。
- Labs：① 轨道实验室（中心天体质量 M、轨道半径 r 滑块；圆轨道动画；v、T、g、E_k、E_p、E_total 读数 + 能量井图）② 引力场/势曲线（g(r) 与 V(r) 随 r 图，双滑块对比两个天体或 T²–r³ 线）③ 逃逸速度/发射（给定初速的轨迹或能量条：E_total<0 束缚/≥0 逃逸）。
- 题：g 随高度；轨道速度与周期；Kepler 第三定律；(b) 卫星能量；逃逸速度；解释失重（自由落体/轨道）。

### D.2 Electric and magnetic fields（p.442–470，SL + HL）
- 精讲：电荷、守恒；库仑定律 $F=kQq/r^2$；电场 $E=F/q=kQ/r^2$；点电荷/平行板匀强场 $E=V/d$；电偶极?（按书）；电场线/等势面；电势 $V=kQ/r$；电势能；磁场：磁极、电流的磁场（右手螺旋定则）、长直导线 $B=\mu_0I/(2\pi r)$、螺线管 $B=\mu_0 n I$、平行导线受力 $F/L=\mu_0I_1I_2/(2\pi d)$；匀强磁场；洛伦兹力 $F=qvB\sin\theta$（D.3 重点）。
- Labs：① 电场线/等势线探索（两个点电荷，正/负/同号可选，打开等势线开关，场矢量小箭头）② 平行板电场与带电粒子受力/电势差（V、d 滑块，显示 E=V/d，电势分布）③ 直导线/螺线管磁场（电流方向/大小滑块，磁场圆/轴向分布示意）。
- 题：库仑力；E=V/d；点电荷场强；电势能；平行导线力；右手定则。

### D.3 Motion in electromagnetic fields（p.471–486，SL + HL）
- 精讲：匀强电场中带电粒子（a=qE/m，类平抛：偏转 y 与 v）；匀强磁场中（F⊥v，匀速圆周运动 $r=mv/(qB)$，$T=2\pi m/(qB)$，周期与 v 无关；螺旋?）；复合场速度选择器（$v=E/B$）；质谱仪（加速+偏转）；霍尔效应（HL：$V_H=IB/(nqe)$ 按书）。
- Labs：① 带电粒子在匀强电场中（初速 v、场强 E、板长/间距；抛物线轨迹，偏转距离读数，出界则提示）② 匀强磁场中圆周运动（B、v、q/m 滑块；半径与周期读数，v 改变但 T 不变高亮）③ 速度选择器（E、B、v 滑块；通过/偏转判断 $v=E/B$）。
- 题：电场偏转；r=mv/qB；回旋周期；速度选择器；质谱仪比荷。

### D.4 Induction（p.487–506，HL only）
- 精讲：磁通 $\Phi=BA\cos\theta$、磁链 $N\Phi$；法拉第定律 $\varepsilon=-N\Delta\Phi/\Delta t$（直线导体切割 $\varepsilon=BLv$）；楞次定律；动生 vs 感生；旋转线圈发电机（$\varepsilon=\varepsilon_0\sin\omega t$，$\varepsilon_0=NBA\omega$，rms）；交流与峰值/有效值（$V_{rms}=V_0/\sqrt2$）；变压器 $\dfrac{V_s}{V_p}=\dfrac{N_s}{N_p}$、$I_pV_p=I_sV_s$（理想）；自感（HL，按书）；能量损耗。
- Labs：① 磁铁穿过线圈 / 直线导体切割（滑块 v、B、L，显示 ε、电流方向/楞次箭头、感应电流随时间）② 旋转线圈交流发电机（ω、B、N、A 滑块，输出正弦波，峰值与 rms 读数，转速同步）③ 变压器（Np/Ns 滑块，Vp 输入，Vs 输出、Is、效率理想/损耗）。
- 题：ΔΦ/Δt；BLv；Lenz 方向；发电机峰值/rms；变压器比值；解释能量损耗。

### E.1 Structure of the atom（p.507–527，SL + HL）
- 精讲：原子模型（Thomson→Rutherford 散射→Bohr）；核半径 $R=R_0A^{1/3}$；α 粒子散射结论；卢瑟福公式?（按书）；玻尔模型假设（定态/角动量量子化 $mvr=nh/2\pi$）；氢能级 $E_n=-13.6/n^2$ eV；跃迁 $h f=E_2-E_1$；$hf=hc/\lambda$；发射/吸收线状谱；电离能；连续谱/黑体?（已在 B）；德布罗意与驻波/概率（新大纲把物质波放 E.2？按书）。
- Labs：① α 粒子散射（卢瑟福：大量粒子穿过原子，少数大角偏转；可调探测角/计数或概率模拟）② 能级与跃迁（氢能级图 + n_i/n_j 选择，显示光子能量/波长颜色，光谱线出现位置）③ 光谱仪（氢发射谱/吸收谱切换，波长→颜色条，标线）。
- 题：能级差波长/频率；电离能；ν 与 λ；Rutherford 结论；线谱产生机制。

### E.2 Quantum physics（p.528–540，HL only）
- 精讲：光电效应（$E=hf$，逸出功 $W=\Phi$，$eV_s=hf-\Phi$，截止频率 $f_0=\Phi/h$；强度→光电子数，频率→最大动能；瞬时性）；光子 $E=hf=hc/\lambda$，$p=h/\lambda$；物质波德布罗意 $\lambda=h/p$；电子衍射/显微镜；不确定性原理 $\Delta x\Delta p\ge h/4\pi$（或 $\ge\hbar/2$，按书）；康普顿散射（$\Delta\lambda=\frac{h}{mc}(1-\cos\theta)$）；一维势箱（HL，按书：$E_n=n^2h^2/(8mL^2)$、零点能）；隧穿（按书）。
- Labs：① 光电效应（f 滑块、金属选择（Φ）、光强滑块；显示电流/截止电压、最大动能；绘制 Ek–f 直线与斜率 h，截止频率）② 德布罗意/电子衍射（加速电压 V 滑块，λ=h/√(2meV)，观察屏/环半径示意）③ 势箱能级（n 能级图 + ψ² 概率分布；L 滑块）。
- 题：光电方程；逸出功/截止频率；λ=h/p；能级箱；不确定性估算；康普顿。

### E.3 Radioactive decay（p.541–574，SL + HL）
- 精讲：放射性/核素/同位素；α、β−、β+、γ 性质（电荷、质量、穿透、电离、偏转）；衰变方程守恒（A、Z）；随机性/不可预测；衰变常数 λ、半衰期 $T_{1/2}=\ln2/\lambda$、$N=N_0e^{-\lambda t}$、活动度 $A=\lambda N$、单位 Bq；衰变链；碳定年；辐射剂量/吸收剂量/等效剂量（按书）；质能关系 $E=\Delta m c^2$、原子质量单位 u、结合能/质量亏损、$E/A$ 曲线（E.3/E.4 归属以书为准）。
- Labs：① 放射性衰变模拟（大量核格子逐帧衰变/半衰期与随机性；活动度曲线与理论指数拟合，显示 T1/2）② 半衰期骰子/图解（N0、λ/T1/2 滑块，N–t 与 logN–t 图；ln2/λ）③ 辐射穿透/偏转（α/β/γ 穿过纸/铝/铅或进入磁场，按书选）。
- 题：半衰期计算（剩余比例、活度、时间）；衰变方程配平；E=Δmc²；解释随机性/半衰期。

### E.4 Fission（p.575–584，SL + HL）
- 精讲：核裂变（重核分裂为中等质量片+中子，释放能量，质量亏损）；链式反应（临界质量、倍增系数、慢中子/减速剂、控制棒）；反应堆结构；核能密度与燃料比较；结合能/核子曲线解释裂变放能；质量亏损计算 $E=\Delta m c^2$。
- Labs：① 链式反应（减速剂/吸收棒滑块控制倍增系数 k；粒子动画展示链式/次临界/超临界与能量读数；安全阈值提示）② 结合能曲线（A=1–240 的 E/A 曲线，标 Fe-56 峰，可点选核素显示裂变/聚变都朝峰移动）③ 质量亏损计算器（选裂变反应或自定义质量，计算 E 与能量密度）。
- 题：裂变方程；Δm 计算释放能；结合能对比；反应堆组件功能；临界质量解释。

### E.5 Fusion and stars（p.585–601，SL + HL）
- 精讲：核聚变（轻核结合，质子-质子链/氘-氚，释放能量）；恒星形成与稳定（引力 vs 核聚变辐射压）；主序星、红巨星、白矮星、中子星、黑洞、星云、超新星；核合成（元素的起源）；恒星性质（光度 $L=4πR^2σT^4$、黑体谱、颜色与温度、Wien）；赫罗图（HR diagram）／恒星分类（按书）；聚变作为未来能源（托卡马克/惯性约束，条件）。
- Labs：① 恒星平衡/演化（质量滑块决定命运路径：主序→红巨星→白矮星/中子星/黑洞；时间轴动画与 HR 示意位置）② 赫罗图（HR 图上标主序带/巨星/白矮星，选星或滑块 T、L、R 显示位置；同时显示 Wien 颜色）③ 聚变能量/质量亏损（质子-质子链或 D-T 反应，计算 E，与裂变/化石燃料能量密度对比条）。
- 题：聚变方程；Δm 能量；恒星平衡；HR 图读温度/颜色/光度/半径关系；恒星演化阶段；聚变条件。

## 5. 质量红线

- 每页必须：**双语、3 个（至少 2 个）真正可交互的模拟、6 道带答案的仿真题、真题推荐、公式正确且符号统一**。
- 不可用纯静态图代替 canvas 模拟；不可留 TODO/占位符；不可引用外网。
- 数字与公式自查一遍（尤其单位换算与符号约定：热力学 ΔU=Q+W 取 W 为外界对气体做功；相对论 γ；库仑常数 $k=8.99\times10^9$；$G=6.67\times10^{-11}$）。
- 每节完成后立刻 `build_index.py` + `validate.py`，确保任何时刻 index 都能点开已完成的页。
- 如果某一节实在无法一晚完成：先把该页做到能过 `validate.py` 且无 JS 报错（可用 2 个 lab），下一晚再补第 3 个；不要留半截 HTML。

## 6. 收尾汇报格式（自动化回复用）

- 今晚完成：`C.1 · C.2 · C.3`（页面路径），各多少 labs/题。
- 校验：`validate.py` 全部 OK（列出 count）。
- 进度：`X / 24`，下一节 `${next}`。
- 无需要用户确认的事项；全部完成后回复 `ALL_DONE · 24/24`。

## 7. 视觉与漫画规范（2026-12-25 起）

- 每节在精讲卡之后加一张 **四格概念漫画** `.comic`（`<div class="comic"><div class="cgrid">` + 4 × `.panel` 内联 SVG + `.cbar` 双语图注），样式在 `assets/ibphys.css` 末尾；描边用 #1f2937、平涂主题色、保留大字号短标签。
- 每页至少 2 个 Canvas lab（目标 3 个），优先用渐变、发光/阴影、真实比例标注、可暂停动画；文字不得互相遮挡或溢出，标签要互相错位。
- 新建页一律带 comic；A–C 旧页的漫画回填列入后续质量迭代。

## 8. 公式推导与用法要求（2026-12-25 起，硬性）

每节在 labs 之后、Exam toolkit 之前必须有 `section.card#derive`，侧栏加 `#derive` 链接：
- 左栏 `Derivation, line by line`：4 步双语推导，写出「由什么公式 → 代数变形 → 结论」并注明适用条件。
- 右栏 `Using the formulas & avoiding slips`：4 条使用/单位/符号/易错点。
- 下方 `.eq` 一条 derivation chain，再接 `.qlist` 两道 `Quick check · 2 marks`（题干 + `details.sol` 答案）。
- 注入后必须用 KaTeX 批量扫描公式（node + vendor/katex），确保 0 parse error；注意 `{}^{4}` 紧接 `\,` 会报 internal，改用 `{}_{1}^{1}\text{H}`。

## 9. 书中例题与追加实验（2026-12-25 起，硬性）

所有页面必须在完成 base 之后继续加两块，直到每页都有：

1. **`section.card.bookex#bookex`**（放在 `#derive` 之后、`#exam` 之前；侧栏在 `#derive` 链接后加「Book worked examples / 教材例题精解」）：
   - 用 `_工具/bookex.py <slug> <fragment.html>` 插入，片段放 `_工具/_frag/<id>-bookex.html`。
   - 每个例题一个 `.bex`：`.bexhead`（`.bexno` = `Worked example A1.1`，`.bexpage` = `p. 6`）、`.bexq`（原题，双语 en/zh 成对）、`.bexans`（`Answer`，分步 p/ol，`.part` 标 a/b/c）、`.bexpunch`（Method point，双语）。
   - **忠实原书**：题号、页码、数据、步骤和结论必须来自 PDF 原页；不要自己改数字或换解法。先用 `python3 -c` + pymupdf 渲染原页 PNG（dpi 108–140）逐页读图核对，文本层有乱码不可直接用。
   - 书例总数（题号到 X.20）：用 `WORKED EXAMPLE` banner 编号统计；每晚至少补 1 页的 3–5 个例题，最终覆盖全书 221 个例题。只做部分时标题写 "Selected/精选"，做完可改。
2. **第四个 Canvas lab `#lab4`**：用 `_工具/addlab.py <slug> <html> <js> "<EN label>" "<ZH label>"`，HTML 插在 `#derive` 前，JS 追加在最后一个 `<script>` 内。
   - 优先做 **Required practical / HL 实验**（打点计时器、胡克定律、弹簧发射器、飞轮惯量、μ 子寿命等），有滑块、动画、记录数据点（至少预置 4 组）、拟合斜率读数、双语说明（实验逻辑 + 自己动手）。
   - 新 canvas id 用 `cv4`；读数 id 用 `l4*`；按钮 `#l4run/#l4drop/#l4fire` 等；所有变化回调 `IBP.onLang` 重绘。
   - 加完后 `bookex.py` 会把 `3 labs → 4 labs`、`3 interactive labs → 4 interactive labs`、`6 exam-style → 7` 等文案更新（仅当 `#lab4` 存在）。若先 addlab 后 bookex，再跑一次 bookex.py 即可。
3. 校验顺序：`python3 _工具/build_index.py && python3 _工具/validate.py && node _工具/check_math.js | tail -1 && python3 _工具/quality_status.py | tail -1`，并用无头 Chrome 截图目视检查新 lab 与 bookex 卡片（无 CONSOLE/Uncaught、无标签重叠/溢出）。
4. 进度记录：每晚在 `每日进度/<date>.md`、`EDU/_工具/AI 迭代台账.md`、`EDU/.workbuddy/memory/<date>.md` 各追加一行；`_工具/quality_status.py` 的 `missing_enrichment=` 是下一晚队列。

## 10. 真题链接（2026-12-26 修复）

- 原卷 PDF 已复制到项目 `papers/`（25 个文件、约 37 MB，ASCII 命名如 `2026-05_P1A_HL_TZ1.pdf`），`pastpapers.py build` 会自动复制并写相对路径 `../papers/...`；`pastpapers.py relink` 可把页面里的旧绝对 `file://` 链接批量改相对路径。
- 卡片点击由 `assets/ibphys.js` 拦截，用页面内 `#ppModal` 全屏 iframe 预览（含「open in new tab ↗」与 Esc/背景关闭），因此 WorkBuddy 预览（http）与直接 file:// 打开都能用；不要改回纯 `file://` 绝对路径。
