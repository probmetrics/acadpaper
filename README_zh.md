# acadpaper

[English README](README.md) · [完整使用指南](docs/user-guide.md) · [LyX 使用与模块指南](docs/lyx-guide.md) · [版式图鉴与参数](docs/layouts.md) · [字体配方手册](docs/fonts.md) · [更新日志](CHANGELOG.md)

**`acadpaper`** 是一套面向**经济学、管理学与社会科学**中文学术论文（支持双语摘要与双语图表题；纯英文 `article` 模式留待后续版本）的开源 LaTeX & LyX 排版宏包，隶属 **[`AcadPub Suite`](#acadpub-suite-学术出版工具家族)** 学术写作与出版工具家族（与学术幻灯片模板 **`acadtalk-beamer`** 及 Stata 出版级绘图工具包 **`acadfig-stata`** 配套使用）。宏包采用单入口与正交模块化设计：在同一引擎与同一输入前端下，作者只需改动导言区的 `layout` 与 `ornament`，即可在 **5 套版式（9 个有效变体）** 之间无侵入切换，无需修改正文文本、公式、原生表格、引文与附录。

---

## 核心特性

- **唯一入口、正交切换**：导言区仅写一条 `\usepackage[layout=..., ornament=..., palette=..., cjkfont=..., font=..., ...]{acadpaper}`，选项顺序无关，切换版式正文零改动。
- **五套版式 × 九个有效变体**：
  - `oxford`（默认 `minimal` 简约档，另有 `refined` 修饰档）：居中全衬线古典书卷派，题名下置 32 mm 勃艮第短锚线，无节标题下线与摘要侧线。
  - `minimal`（极简工作论文派）：独立无框封面页（含居中“摘要”、隐藏眉脚、主摘要后自动换页），与 `oxford`/`moss` 统一的 159 mm 版心与 1.39 行距，默认无页眉，2 em 缩进无框楷体定理与证明。
  - `moss`（`minimal` / `refined`）：页顶非对称 30%/70% 双段深苔墨标尺、左齐现代刊头与 `2em` 缩进一级节标；修饰档提供暖苔石微底与从 `2em` 起排的 `22 mm` 节下双段标尺。
  - `swiss`（`minimal` / `refined`）：精工黑宋混排，一级节号与正文严格对齐 `2em` 垂直主轴，深冷靛灰竖杠 `▌` 悬挂在左缘外侧（绝不污染页眉与 PDF 书签）；修饰档提供浅冷雪灰表头与左齐全宽定理标题带。
  - `classic`（`minimal` / `refined`）：经典藏青结构，默认引文与公式双色链接；`refined` 配微底卡片与节下细线，`minimal` 保留藏青层级与纯白底右齐左细线。
- **三轨字体完全解耦**：中文（`cjkfont`）、西文正文（`textfont`）、无衬线（`sansfont`）与数学（`mathfont`）独立组合；开源默认 `cjkfont=auto` + `font=libertinus` 开箱即用，亦支持本机授权 `MinionPro` + `MyriadPro`（本仓库及发行包不含任何闭源字体文件）。
- **双引擎与双前端（LyX 2.3 & 2.4 通用）**：同一套 14 个 `.sty` 运行时文件同时兼容 **XeLaTeX** 与 **pdfLaTeX（直出 PDF）**，提供纯 LaTeX（`.tex`）与免装模块、零 ERT 的原生 **LyX（`.lyx`）** 开箱模板（默认启用国标 GB/T 7714-2015 作者—年份 `biblatex` 参考文献，开箱兼容 `\citep`/`\citet` 且无中英文 `and` 混用），以及可选的 [acadpaper.module](templates/lyx/modules/acadpaper.module) 10 项组件可视化增强模块。
- **内置四层解耦行距与智能排版守护**：
  - 自动隔离中文正文（`1.38–1.39` 倍）、多行数学与矩阵环境（严格在公式盒子内部收紧至 `1.06` 倍，绝不影响前段正文行距与 `\intertext`）、基线对齐的圈码脚注（`1.45–1.47` 倍）与学术表格（默认 `9.4pt` 配合等宽对齐数字），**无需另载 `zhlineskip` 或 `setspace`**；
  - 启用 `microtype` 微排版标点悬挂、坐标感知页眉（半页参考文献/英文摘要绝不串页、多节附录与跨页长表页眉精准定位）、单次进入守卫附录（`\acadappendix` 与 `appendixnum=eq|all`）以及统一圆径的标准 Unicode `①`–`⑳` 圈码脚注。
- **经管社科投稿与实证研究套件（零重型强依赖）**：
  - **一键双盲评审（`anonymous=true`）**：自动隐藏作者、单位、`\thanks`、首页题注、PDF 作者元数据、`acadnonblind` 区块及 `[blindhide]` 文末声明，并脱敏正文 `\acadblind[替代文案]{公开文案}`。
  - **实证回归表与全链路工作流衔接**：提供多面板标题行（`\acadpanelhead` / `\acadpanel`）、自动测宽齐边且深度校准的炭灰表注/图注（`#3D3D3D`，窄表/单图自动居中齐边）、`siunitx` 按需对齐钩子（支持 `(标准误)` 与 `[t/p 值]` 及 `***` 星号），原生支持 `\input` 直接导入 Stata `esttab` / R `modelsummary` 外部回归表，并可无缝嵌入 **`acadfig-stata`** 导出的矢量 PDF / 高清 PNG 实证图形。
  - **横排宽表、双语图表题、子图与克制框体**：支持 `acadlandscape` 90° 横排页（自动隐藏纵页眉、物理纸张底缘居中直立排印页码并在退出后复原）、零依赖皮肤联动双语副题 `\acadbien` 及 `subcaption`/`bicaption` 按需协同、文末标准声明 `acadstatement` 与克制要点框 `acadcallout`。

---

## 版式图鉴

以下图鉴均由同一份匿名合成示范正文（`examples/showcase_body.tex`）在 **XeLaTeX + 饮水字体 + Libertinus** 开源配方下生成：

![五套简约版首页对照](examples/gallery/01_five_minimal_p1.png)

![四套修饰版首页对照](examples/gallery/02_four_refined_p1.png)

![四套修饰版增强回归表表头 300 DPI 对照](examples/gallery/03_refined_tables_300dpi.png)

![实证多面板回归表、双语图表题、横排宽表、要点框与双盲脱敏预览](examples/gallery/06_empirical_and_components.png)

---

## 5 分钟快速开始

### 1. 选择并下载开箱模板（最低要求：TeX Live $\ge$ 2022）

| 你的环境 | 推荐下载压缩包（解压即用，免装宏包） | 平台适用说明 / 仓库源模板 |
|---|---|---|
| 纯 LaTeX + XeLaTeX（**全平台首选**） | `acadpaper-latex-xelatex-v1.0.0.zip` | Windows / macOS / Linux / **Overleaf** · [`paper_xelatex.tex`](templates/latex/paper_xelatex.tex) |
| 纯 LaTeX + pdfLaTeX | `acadpaper-latex-pdflatex-v1.0.0.zip` | **仅限 Windows 本机**（macOS/Linux/Overleaf 请选 XeLaTeX）· [`paper_pdflatex.tex`](templates/latex/paper_pdflatex.tex) |
| LyX 2.3 / 2.4 + XeLaTeX（**LyX 全平台首选**） | `acadpaper-lyx-xelatex-v1.0.0.zip` | Windows / macOS / Linux · [`paper_xelatex.lyx`](templates/lyx/paper_xelatex.lyx) |
| LyX 2.3 / 2.4 + pdfLaTeX | `acadpaper-lyx-pdflatex-v1.0.0.zip` | **仅限 Windows 本机** · [`paper_pdflatex.lyx`](templates/lyx/paper_pdflatex.lyx) |
| 多稿长期复用（全局 TDS 安装） | `acadpaper-tds-v1.0.0.zip` | 解压至个人 `TEXMFHOME`（保留 `tex/latex/acadpaper/` 层级，内含 `acadpaper.module`） |

**Overleaf 3 步快速上手**：上传 `acadpaper-latex-xelatex-v1.0.0.zip` 新建项目 → 点击左上角 **Menu** 将 **Compiler** 改为 **`XeLaTeX`** → 点击 **Recompile**（Overleaf 会自动运行 Biber；若环境未装饮水字体，`cjkfont=auto` 会自动平滑回退至开源 Fandol 字族并正常出稿）。

**本机推荐编译命令**（开箱模板默认启用国标 `biblatex` + `gb7714-2015ay` 文献引擎；完整说明见 [完整使用指南 第 1 节](docs/user-guide.md#1-环境要求安装方式overleaf-与编译命令)）：
```bash
# 方式一（推荐）：latexmk 自动识别 Biber/BibTeX 并完成多遍收敛
latexmk -xelatex paper_xelatex.tex

# 方式二：手动分步编译（开箱模板默认 Biber；若改用 bib=natbib 则将 biber 换为 bibtex）
xelatex paper_xelatex.tex && biber paper_xelatex && xelatex paper_xelatex.tex && xelatex paper_xelatex.tex
```

### 2. 最小纯 LaTeX 用法

```latex
\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}
\usepackage[layout=oxford,ornament=auto,cjkfont=auto,font=libertinus,bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
\addbibresource{refs.bib}

\acadsetup{
  shorttitle     = {经管社科定量研究排版示范},
  affiliation    = {1. 示例大学经济学院\quad 2. 示例大学管理学院},
  authornote     = {本文获示例基金项目资助，感谢匿名审稿人的宝贵建议。},
  keywords       = {政策评估；双重差分；福利分析},
  jel            = {C14, C88},
  classification = {F224.0},
  documentcode   = {A}
}

\begin{document}
\title{经管与社科中文学术论文的统一排版框架}
\author{示例作者甲\acadaffilmark{1}\acadcorr\thanks{通讯作者，邮箱：author@example.edu。}\and 示例作者乙\acadaffilmark{2}}
\date{2026年12月}
\maketitle

\begin{abstract}
这里是中文摘要。
\end{abstract}

\section{引言}
仅改动导言区 \texttt{layout=...} 与 \texttt{ornament=...} 即可无侵入切换九个版式变体；加上 \texttt{anonymous=true} 即可一键生成双盲送审稿\citep{chen2022a}。

\printbibliography
\end{document}
```

### 3. 文档导航与更多示例

- **文档手册**：
  - [LaTeX 完整使用与实证写作指南](docs/user-guide.md)：全部 22 项选项速查、`\acadsetup` 与题注辨析、9 组定理/假说、4 种文献模式、外部 `esttab`/`modelsummary` 多面板回归表、`acadfig-stata` 组图、双盲与常见排障。
  - [LyX 使用与增强模块实战指南](docs/lyx-guide.md)：零 ERT 基础模板、可选参数操作法、10 项组件中英文菜单路径、5 大科研工作流嵌套示意图、实拍预览与排障表。
  - [版式图鉴与排版参数手册](docs/layouts.md)：五套版式选型表、九套 sRGB 色板与四层行距微调命令。
  - [字体配方与双引擎配置手册](docs/fonts.md)：中/西/数三轨配方、五组常用组合抄录与缺字排障。
- **仓库自带示范稿**：
  - 极简工作论文封面模板：[`templates/latex/paper_minimal_cover.tex`](templates/latex/paper_minimal_cover.tex)
  - 四份经管与社科范例：[`examples/disciplines/economics.tex`](examples/disciplines/economics.tex)（经济学 JEL + 中图号）、[`management.tex`](examples/disciplines/management.tex)（管理学假说 + `appendixnum=all`）、[`social_science.tex`](examples/disciplines/social_science.tex)（社会科学无分类号）、[`empirical_workflow.tex`](examples/disciplines/empirical_workflow.tex)（实证全链路：双盲评审、外部 `\input` 多面板 `siunitx` 回归表、窄表齐边、适配 `acadfig-stata` 的多面板子图与双语图题、横排宽表、要点框与声明块）。
  - LyX 10/10 全组件增强示例：[`templates/lyx/modules/acadpaper.module`](templates/lyx/modules/acadpaper.module) 与 [`templates/lyx/paper_enhanced_xelatex.lyx`](templates/lyx/paper_enhanced_xelatex.lyx)。

---

## 实测支持矩阵（如实标注）

下表严格区分已完成磁盘实测的环境与尚未实测的环境，绝不将未测组合提前记为通过。

| 操作系统 / 发行版 | 引擎与路径 | 中文提供者 | 验证状态 | 说明 |
|---|---|---|---|---|
| Windows 11 + TeX Live 2024（LaTeX2e 2023-11-01p1，CTeX 2.5.10） | XeLaTeX（`ctexart`） | 饮水六字重直接映射（`yinshui-xe-direct`） | **已实测通过** | 九版核心 PDF、双引擎扩展字体、21 条圈码脚注双提取器全通。 |
| Windows 11 + TeX Live 2024 | XeLaTeX（`ctexart`） | Fandol（`cjkfont=fandol`） | **编译与 PyMuPDF 通过 / Poppler GB1 待补工具** | 本机 Windows Poppler 缺 `Adobe-GB1` 语言包；PyMuPDF 确认 5 个 Fandol 字族与正文提取完整。 |
| Windows 11 + TeX Live 2024 | pdfLaTeX（`ctexart`） | 本机 `TEXMFCONFIG` 饮水适配 / `windows` | **已实测通过** | 本机适配提供真实粗宋；上游 `zhmetrics`/`windows` 将粗宋映为黑体（需保证真实粗宋时推荐使用 XeLaTeX）。 |
| Windows 11 + TeX Live 2024 | pdfLaTeX（`ctexart`） | `cjkfont=fandol` | **预期拒绝** | pdfLaTeX 直出不支持 Fandol，宏包给出清晰报错与替代建议。 |
| Windows 11 + LyX 2.4.4 | XeLaTeX（`xetex`/`pdf4`）与 pdfLaTeX（`pdflatex`/`pdf2`） | 同上 | **已实测通过** | 18 份真实 LyX 实导（9 变体 × 双引擎，正文 SHA-256 逐字节一致）、免模块基础母版与 10/10 增强模块另存往返零警告全通。 |
| Windows 11 + LyX 2.3.5.2 | XeLaTeX（`xetex`/`pdf4`）与 pdfLaTeX（`pdflatex`/`pdf2`） | 同上 | **已实测通过** | 隔离 `-userdir` 实测两份扁平发布包直导、五套版式切换、`-E lyx` 另存往返及 `Format 66` 增强模块零警告全通。 |
| Windows 11 + TeX Live 2024（本机授权复刻） | XeLaTeX 与 pdfLaTeX | 饮水 + `MinionPro`（+ `MyriadPro`） | **本机已实测通过** | 严格零回退复刻；任何商业字体文件均不随仓库或压缩包分发。 |
| TeX Live 2026（上游 CTeX >= 2.6.8 / xeCJK >= 3.11.0） | XeLaTeX / pdfLaTeX | 官方 `fontset=yinshui` | **未实测** | 已内置官方版本优先探测分支，待对应发行版实测。 |
| Linux / macOS / Overleaf | 任意 | 任意 | **未实测** | `.github/workflows/ci.yml` 已配置 Linux Xe 与 Windows pdf 作业，但尚未执行远端运行。 |
| 纯英文 `article` 模式（`lang=en`） | 任意 | — | **后续版本规划** | v1.0.0 明确拒绝 `lang=en` 及非 `ctexart` 文档类。 |

---

## AcadPub Suite 学术出版工具家族

本项目属于 **`AcadPub Suite`** 学术写作与出版工具家族（统一采用 `acad<载体>[-<后端>]` 命名规范，`AcadPub` 作为整套家族总称），面向经济学、管理学与社会科学定量研究全流程：

| 成员模块 | 定位与覆盖环节 | 载体 / 引擎 |
| :--- | :--- | :--- |
| **`acadpaper`**（本仓） | 经管与社科学术论文排版模板（中英文期刊与工作论文） | LaTeX / LyX |
| **`acadtalk-beamer`** | 学术报告与组会演示幻灯片模板 | Beamer / LyX |
| **`acadfig-stata`** | 实证研究出版级图表主题（`acadfig`）与 `figset` 工具包 | Stata 16.0+（零第三方依赖） |

---

## 开源许可

本仓库全部原创代码、模板、LyX 模块与文档均采用 [MIT 协议](LICENSE) 发布。第三方字体与上游宏包遵循其各自原始许可，本仓库及所有发行压缩包不包含任何闭源授权字体文件。
