# acadpaper

[LaTeX 使用指南](docs/user-guide.md) · [LyX 使用指南](docs/lyx-guide.md) · [版式与参数说明](docs/layouts.md) · [字体配置说明](docs/fonts.md) · [更新日志](CHANGELOG.md) · [English](README_en.md)

**`acadpaper`** 是一套适用于经济学、管理学与社会科学中文学术论文的开源 LaTeX 与 LyX 排版宏包，支持中英文双语摘要和双语图表标题（纯英文 `article` 模式留待后续版本）。本项目与学术演示模板 **`acadtalk-beamer`** 及 Stata 绘图工具包 **`acadfig-stata`** 同属 **[`AcadPub Suite`](#acadpub-suite-学术出版工具系列)**。

全部设置集中在导言区的一条 `\usepackage` 命令中。在同一编译引擎和编辑方式（纯 LaTeX 或 LyX）下，作者只需调整 `layout` 与 `ornament` 选项，就可以在 **6 套版式（共 11 种有效组合）** 与 **10 套 sRGB 色板** 之间切换，无需修改正文文字、数学公式、表格、引文与附录。

> [!NOTE]
> **版本默认设置与盲审范围说明**：已发布的 [`v1.0.0`](https://github.com/probmetrics/acadpaper/releases/tag/v1.0.0) 默认版式为 `oxford`；自 [`v1.1.0`](https://github.com/probmetrics/acadpaper/releases/latest) 起，全局默认版式改为 `academy`（配 `cobalt` 钴蓝色板与双色链接），重绘了 `swiss`（深蓝灰与暗紫红双色配色），并将全部 6 套版式统一为纯黑正文 `#000000` 及宋体、楷体标题层级。开启 `anonymous=true` 后，宏包会自动隐藏自身管理的作者身份信息，替换正文与 PDF 书签中的 `\acadblind` 内容，并清空宏包写入的 PDF 文档属性（即使开启 `pdfusetitle` 或在导言区后面追加 `\hypersetup` 同样生效）。但宏包无法清除外部插图、未用 `\acadblind` 标记的自引文字，或其他宏包写入的自定义文档属性，送审前仍请通读 PDF 正文、展开书签栏并核查文档属性。

---

## 5 分钟快速上手

### 1. 选择并下载对应压缩包（最低要求：TeX Live 2022 及以上）

请前往 **[GitHub Releases 页面](https://github.com/probmetrics/acadpaper/releases/latest)** 下载下列对应压缩包。**不要点击仓库主页绿色的 `Code → Download ZIP`**，因为源码压缩包里的 `.sty` 宏包文件与起步模板不在同一目录，直接编译会提示找不到 `acadpaper.sty`。每份发行压缩包根目录均附带 `START_HERE.md` 使用说明：

| 使用环境 | 推荐下载压缩包（解压后可直接编译，无需安装宏包） | 适用平台与仓库源模板 |
|---|---|---|
| 纯 LaTeX + XeLaTeX（**全平台首选**） | `acadpaper-latex-xelatex-v1.2.0.zip` | Windows / macOS / Linux / **Overleaf** · [`paper_xelatex.tex`](templates/latex/paper_xelatex.tex)（另含 [`paper_minimal_cover.tex`](templates/latex/paper_minimal_cover.tex)） |
| 纯 LaTeX + pdfLaTeX | `acadpaper-latex-pdflatex-v1.2.0.zip` | **仅限 Windows 本机**（macOS、Linux 与 Overleaf 请选 XeLaTeX 版）· [`paper_pdflatex.tex`](templates/latex/paper_pdflatex.tex) |
| LyX 2.3 / 2.4 + XeLaTeX（**LyX 首选**） | `acadpaper-lyx-xelatex-v1.2.0.zip` | Windows / macOS / Linux · 根目录同时包含 [`paper_xelatex.lyx`](templates/lyx/paper_xelatex.lyx)、[`paper_enhanced_xelatex.lyx`](templates/lyx/paper_enhanced_xelatex.lyx) 与 `refs.bib` |
| LyX 2.3 / 2.4 + pdfLaTeX | `acadpaper-lyx-pdflatex-v1.2.0.zip` | **仅限 Windows 本机** · [`paper_pdflatex.lyx`](templates/lyx/paper_pdflatex.lyx) |
| 多篇论文长期复用（全局 TDS 安装） | `acadpaper-tds-v1.2.0.zip` | 按标准 TeX 目录结构（TDS）解压至个人宏包目录 `TEXMFHOME`（保留 `tex/latex/acadpaper/`；内附 `doc/latex/acadpaper/lyx/acadpaper.module`） |

> 提示：前四份独立模板包把 15 个 `acadpaper*.sty` 文件与模板放在同一目录；如果日后将 `.tex` 或 `.lyx` 移到其他文件夹，请把这 15 个 `.sty` 文件一并复制过去，或改用 `acadpaper-tds-v1.2.0.zip` 一次安装到全局目录。五份压缩包均附带 2 页 A4 双面离线速查卡 `acadpaper-quick-reference.pdf`；16 页 A4 图文使用手册 `acadpaper-visual-guide-v1.2.0.pdf` 作为独立阅读附件随 Releases 页面提供。

**Overleaf 三步使用方法**：上传 `acadpaper-latex-xelatex-v1.2.0.zip` 新建项目 → 点击左上角 **Menu** 将 **Compiler** 改为 **`XeLaTeX`** → 点击 **Recompile**（Overleaf 会自动运行 Biber 处理参考文献）。官方饮水字体随 TeX Live 2026 提供；在 TeX Live 2022–2025 或 Overleaf 上，默认 `cjkfont=auto` 会发出提示警告并自动改用开源 Fandol 字体（Windows 下的 pdfLaTeX 自动改用中易字体），可正常生成 PDF。

**本机编译命令**（基础模板默认使用国标 `biblatex` 与 `gb7714-2015ay` 文献样式，完整说明见 [LaTeX 使用指南第 1 节](docs/user-guide.md#1-环境要求安装方式overleaf-与编译命令)）：
```bash
# 方式一（推荐）：使用 latexmk 自动调用 Biber 或 BibTeX 并完成多次编译
latexmk -xelatex paper_xelatex.tex

# 方式二：手动分步编译（模板默认使用 Biber；改用 bib=natbib 时将 biber 换为 bibtex）
xelatex paper_xelatex.tex
biber paper_xelatex
xelatex paper_xelatex.tex
xelatex paper_xelatex.tex
```

### 2. 最小纯 LaTeX 示例

```latex
% fontset=none 表示将中文字体交由 acadpaper 统一配置
\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}
\usepackage[layout=academy,ornament=auto,cjkfont=auto,font=libertinus,bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
\addbibresource{refs.bib}

\acadsetup{
  shorttitle     = {经管与社科定量研究排版示范},
  affiliation    = {1. 示例大学经济学院\quad 2. 示例大学管理学院},
  authornote     = {本文获示例基金项目资助，感谢匿名审稿人的宝贵建议。},
  keywords       = {政策评估；双重差分；福利分析},
  jel            = {C14, C88},
  classification = {F224.0},
  documentcode   = {A}
}

\begin{document}
\title{经济学、管理学与社会科学中文论文排版示范}
\author{示例作者甲\acadaffilmark{1}\thanks{通讯作者，邮箱：author@example.edu。}\and 示例作者乙\acadaffilmark{2}}
\date{2026年12月}
\maketitle

\begin{abstract}
这里是中文摘要。
\end{abstract}

\section{引言}
仅修改导言区 \texttt{layout=...} 与 \texttt{ornament=...} 即可切换全部 11 种版式组合；加入 \texttt{anonymous=true} 即可生成双盲审稿版本\citep{chen2022a}。

\printbibliography
\end{document}
```

> 注：`\thanks{...}` 在作者姓名右上角已自动附带通讯作者符号（通过 `corrsymbol` 选项控制，默认为 `*`），无需再叠加 `\acadcorr`；仅在不写 `\thanks` 但仍需标注通讯作者星号时使用 `\acadcorr`。

---

## 核心效果预览

以下两张预览图均在 **XeLaTeX + 饮水字体 + Libertinus** 开源配置下直接渲染。更多修饰版首页、300 DPI 表头细览、单版式多页对照、四组中文字体与双引擎 `songhei` 对比及 LyX 10 项组件预览，请查阅 [版式与参数说明](docs/layouts.md#版式排版预览)、[字体配置说明](docs/fonts.md#中文字体独立楷体与双引擎排版对比) 与 [LyX 使用指南](docs/lyx-guide.md#6-增强模板全部-10-项组件渲染预览)。

![六套简约版首页对照](examples/gallery/01_six_minimal_p1.png)

![实证多面板回归表、双语图表标题、横向宽表、要点框与双盲评审效果预览](examples/gallery/06_empirical_and_components.png)

---

## 主要特点

- **统一配置，选项独立**：导言区只需写一条 `\usepackage[layout=..., ornament=..., palette=..., cjkfont=..., font=..., ...]{acadpaper}`。各选项互不干扰，书写顺序不限；切换版式时，正文内容保持不变。
- **6 套版式，11 种有效组合（全部统一为纯黑正文 `#000000`）**：
  - `academy`（**全局默认 `minimal` 简约版**，另提供 `refined` 修饰版）：居中对齐的传统衬线风格，沿用 `oxford` 的居中版面结构、标题下方 32 mm 短横线与纯黑正文，默认配 `cobalt` 钴蓝色板以及钴蓝、灰紫双色链接；`refined` 修饰版增加浅蓝与淡紫色底纹以及浅蓝色表头底纹。
  - `oxford`（`minimal` / `refined`）：居中排版的传统衬线版式，标题与正文均为纯黑色，标题下方设 32 mm 深红色短横线，节标题不加下划线，摘要两侧不加竖线。
  - `minimal`（极简工作论文版式）：独立无框封面页（居中排印“摘 要”，首页不显示页眉与页脚，摘要后自动换页），版心宽 159 mm、正文 1.39 倍行距，默认关闭页眉；假设与定理不加边框，缩进 2 em 并用楷体排印，证明缩进 2 em 并用宋体排印。
  - `moss`（`minimal` / `refined`）：页顶设左段 30% 深绿色粗线与右段 70% 浅灰细线，标题与作者信息左对齐，一级节标题首行缩进 2 em；修饰版增加浅灰绿色底纹与一级节标题下方强调细线。
  - `swiss`（`minimal` / `refined`）：深蓝灰与暗紫红双色配色（默认 `indigo` 与双色链接），统一采用与 `academy`、`oxford` 一致的宋体与楷体层级；一级节标题与正文 2 em 缩进线对齐，左边界外侧带有一道深蓝灰色短竖条 `▌`（不进入页眉与 PDF 书签）；摘要与定理上方用深蓝灰色横线、下方用浅灰蓝色细线，配通栏定理标题栏（修饰版带浅灰蓝色底纹）与浅灰色 `|` 分隔线。
  - `classic`（`minimal` / `refined`）：藏青色与灰紫色双色配色，标题区、节标题与图表标题统一采用宋体与楷体层级，自 `v1.1.0` 起与其余五套版式统一为纯黑正文 `#000000`；`refined` 配浅色底纹摘要框、定理框与节标题下细线，`minimal` 保持纯白底色并仅留左侧细线装饰。
- **中文字体、楷体、西文字体与数学字体各自独立**：中文主字体（`cjkfont`）、独立楷体（`kaifont`）、西文衬线（`textfont`）、西文无衬线（`sansfont`）与数学公式（`mathfont`）均可分开指定或自由组合。默认开源配置 `cjkfont=auto`（优先饮水字体，缺失时自动改用内置开源字体）与 `font=libertinus` 无需额外配置即可编译；需要传统“宋体 + 黑体 + 楷体”时可改设 `cjkfont=songhei`（Windows 与 macOS 通用，不使用合成伪粗体）或 `kaifont=kaiti`；本机已装 Adobe 中文字体或 `MinionPro`、`MyriadPro` 时可直接填写 `cjkfont=adobe,font=minion`（本仓库与压缩包不含任何闭源字体文件）。假设、定理、命题正文默认采用楷体（`thmfont=kai|song`），定义与证明保持正文宋体。
- **同时支持 XeLaTeX 与 pdfLaTeX，并兼容 LyX 2.3 / 2.4**：全部 15 个 `.sty` 宏包文件同时支持 **XeLaTeX** 与 **pdfLaTeX（PDF 模式）**。附带纯 LaTeX（`.tex`）以及无需安装额外模块、不含原始 TeX 代码框（ERT）的 **LyX（`.lyx`）** 起步模板（采用 LyX 2.3 与 2.4 通用的 `\lyxformat 544` 格式），默认配置国标 GB/T 7714-2015 作者—年份 `biblatex` + Biber 并兼容 `\citep`、`\citet`；按需可安装 [acadpaper.module](templates/lyx/modules/acadpaper.module)（含 10 项可视化组件）。
- **正文、公式、脚注与表格四类行距相互独立**：自动分开管理中文正文（1.38–1.39 倍）、多行公式与矩阵（仅公式内部 1.06 倍，不影响前段正文与 `\intertext`）、基线对齐的圈码脚注（1.45–1.46 倍）与学术表格（`table`、`table*`、`longtable` 默认 9.4 pt 字号与等宽数字），**无需额外加载 `zhlineskip` 或 `setspace`**。
- **经管与社科投稿常用功能**：
  - **双盲评审切换（`anonymous=true`）**：隐藏作者、单位、`\thanks`、首页题注、宏包写入的 PDF 文档属性（`/Author`、`/Creator`、`/Subject`，仅保留不含作者信息的论文题名）、`acadnonblind` 段落及 `[blindhide]` 声明，正文与 PDF 书签同步替换 `\acadblind`；当 `anonymous` 选项值拼写错误（如误写为 `anonymous=yes`）或互相冲突时，宏包按保守原则先隐藏涉及作者身份的内容，再报错中止编译。
  - **实证回归表与统计软件衔接**：提供多面板标题行（`\acadpanelhead` 与 `\acadpanel`），表注与图注默认深灰色，可随图表实际宽度及左、中、右位置自动对齐（`\acadSetNoteColor{black}` 会同时改变“注：”前缀与正文颜色），另提供按需生效的 `siunitx` 小数点对齐配置，可直接 `\input` Stata `esttab` 或 R `modelsummary` 回归片段并配合 **`acadfig-stata`** 图形使用。
  - **横向页面、双语图表标题、子图与要点框**：`acadlandscape`（90 度旋转横向页并排印正向底边居中页码）、`\acadbien` 双语英文标题、`subcaption` / `bicaption` 协同、`acadstatement` 与可跨页的 `acadcallout`。

---

## 按需要查阅文档与仓库示例

| 想完成的事 | 从这里开始 |
|---|---|
| 第一次用纯 LaTeX 写论文，或做 5 分钟上手练习 | [LaTeX 使用指南 · 第 1 节](docs/user-guide.md#1-环境要求安装方式overleaf-与编译命令) |
| 用 LyX 2.3 / 2.4 写作、装增强模块或调出红色参数框 | [LyX 使用指南](docs/lyx-guide.md) |
| 在 6 套版式（11 种组合）与 10 套 sRGB 色板之间挑选 | [版式与参数说明](docs/layouts.md) |
| 切换传统“宋体+黑体+楷体”、独立中易楷体或本机 Adobe/Minion 字体 | [字体配置说明](docs/fonts.md) |
| 查 25 项导言区选项、语法规则或旧稿迁移影响 | [LaTeX 使用指南 · 第 2 节](docs/user-guide.md#2-导言区-25-项选项速查表) |
| 直接导入 Stata `esttab` / R `modelsummary` 回归表与 `acadfig-stata` 图形 | [LaTeX 使用指南 · 第 6 节](docs/user-guide.md#6-实证回归表statar-导出脚本longtable-与-acadfig-stata-插图) |
| 切换双盲审稿版、排 90 度横向宽表或写文末声明 | [LaTeX 使用指南 · 第 7 节](docs/user-guide.md#7-双盲评审横向宽表要点框与文末声明) |
| 编译报错、页眉/引文异常，或查看投稿前核对清单与源码索引 | [LaTeX 使用指南 · 第 8 节](docs/user-guide.md#8-常见报错与排查速查表) · [第 9 节](docs/user-guide.md#9-常用命令速查表) |
| 打印或分屏查阅离线手册（2 页速查卡 / 16 页图文手册） | 每份发行压缩包均附带 2 页 `acadpaper-quick-reference.pdf`；Releases 另附 16 页 `acadpaper-visual-guide-v1.2.0.pdf`（源码见 `manuals/`） |

- **仓库自带示范文件**：
  - 极简工作论文封面模板：[`templates/latex/paper_minimal_cover.tex`](templates/latex/paper_minimal_cover.tex)
  - 4 份学科与实证范例：[`examples/disciplines/economics.tex`](examples/disciplines/economics.tex)（经济学）、[`management.tex`](examples/disciplines/management.tex)（管理学）、[`social_science.tex`](examples/disciplines/social_science.tex)（社会科学）、[`empirical_workflow.tex`](examples/disciplines/empirical_workflow.tex)（完整实证范例，含外置回归表与双面板实证图）。
  - LyX 10 项组件增强模板：[`templates/lyx/modules/acadpaper.module`](templates/lyx/modules/acadpaper.module) 与 [`templates/lyx/paper_enhanced_xelatex.lyx`](templates/lyx/paper_enhanced_xelatex.lyx)。

---

## 实测支持矩阵

下表列出已在本机或远端持续集成（CI）中实际验证的环境，尚未实测的平台和环节均已标出。

| 操作系统与发行版 | 编译引擎与编辑工具 | 字体配置 | 验证状态 | 说明 |
|---|---|---|---|---|
| Windows 11 + TeX Live 2024（LaTeX2e 2023-11-01p1，CTeX 2.5.10） | XeLaTeX（`ctexart`） | 直接加载 6 个饮水字体文件 | **本机已实测通过（`v1.2.0`）** | 全部 11 种版式组合、57 项回归测试（含双盲元数据与书签清理、章节标题与图表标题内命令安全展开、表格字号与纯黑正文检查）、扩展西文与数学字体、5 种通讯作者符号、21 条圈码脚注、2 页速查卡与 16 页图解手册构建，以及 5 份发行压缩包的独立解压编译测试全部通过。 |
| Windows 11 + TeX Live 2024 | XeLaTeX（`ctexart`） | Fandol（`cjkfont=fandol`） | **编译与 PDF 文本提取通过（Poppler 缺编码包）** | 编译正常，PDF 文本提取经 PyMuPDF 验证完整（本机 Windows 版 Poppler 缺少 `Adobe-GB1` 编码包）。 |
| Windows 11 + TeX Live 2024 | pdfLaTeX（`ctexart`） | 本机自配饮水字库适配 / `windows` | **本机已实测通过（`v1.2.0`）** | 本机适配提供真实粗宋体；TeX Live 自带的 `zhmetrics` 与 `windows` 字体集将粗宋体映射为黑体（需要真实粗宋体时建议使用 XeLaTeX）。 |
| Windows 11 + TeX Live 2024 | pdfLaTeX（`ctexart`） | `cjkfont=fandol` | **按预期报错拒绝** | pdfLaTeX 直接生成 PDF 不支持 Fandol，宏包输出明确报错与替代建议。 |
| Windows 11 + LyX 2.4.4 | XeLaTeX（`PDF (XeTeX)`）与 pdfLaTeX（`PDF (pdflatex)`） | 同上 | **本机已实测通过（`v1.2.0`）** | 全部 11 种版式 × 双引擎（22 份导出，切换版式未改动任何正文内容）、压缩包根目录直接编译增强模板及全部 10 项组件（含 `Acad Blind Redact` 书签保护与图解手册真实 LyX 导出样张）全部通过。 |
| Windows 11 + LyX 2.3.5.2 | XeLaTeX（`PDF (XeTeX)`）与 pdfLaTeX（`PDF (pdflatex)`） | 同上 | **本机已实测通过（`v1.2.0`）** | 在独立新建的用户目录中实测独立发行包、增强模块、另存重新导出与双盲书签保护，均无警告通过。 |
| Windows 11 + TeX Live 2024（本机授权字体） | XeLaTeX 与 pdfLaTeX | 饮水 / `songhei` / `adobe`（XeLaTeX）+ `MinionPro`（+ `MyriadPro`） | **本机已实测通过** | 确认未发生默认字体替代，且 `cjkfont=songhei` 与 `windows` 在两种引擎下均不使用合成伪粗体；任何商业字体文件均不随仓库或压缩包分发。 |
| Ubuntu Linux / Windows Server + TeX Live 2026（GitHub Actions CI） | XeLaTeX / pdfLaTeX（`ctexart`） | 官方 `yinshui`（`cjkfont=yinshui` / `auto`） | **`v1.1.1` 已通过 / `v1.2.0` 随推送自动验证** | 远端 CI 已在 Ubuntu 与 Windows Server 的 TeX Live 2026 环境中验证仓库检查、全部 11 种版式组合、起步模板及双盲元数据与书签自动检查；`v1.2.0` 保持宏包排版逻辑不变，新增离线手册体系与文档升级。 |
| macOS / Overleaf | 任意 | 任意 | **未实测** | 尚未在 macOS 本机与 Overleaf 平台做完整编译测试。 |
| 读者独立盲测与实体纸张打印 | — | — | **未实测** | 当前视觉检查基于本机高分辨率屏幕查看与 `palette=mono` 纯灰度渲染，尚未请未参与开发的读者通读审验，也未做实体纸张打印核对。 |
| 纯英文 `article` 模式（`lang=en`） | 任意 | — | **后续版本规划** | 当前版本仍明确报错拒绝 `lang=en` 及非 `ctexart` 文档类。 |

---

## AcadPub Suite 学术出版工具系列

本项目属于 **`AcadPub Suite`** 学术写作与出版工具系列，服务经济学、管理学与社会科学定量研究：

| 成员工具 | 用途与覆盖环节 | 适用工具 / 引擎 |
| :--- | :--- | :--- |
| **`acadpaper`**（本仓库） | 经济学、管理学与社会科学学术论文模板（期刊稿件与工作论文） | LaTeX / LyX |
| **`acadtalk-beamer`** | 学术报告与研讨会演示幻灯片模板 | Beamer / LyX |
| **`acadfig-stata`** | 实证研究期刊投稿图表样式（`acadfig`）与 `figset` 工具包 | Stata 16.0+（无第三方依赖） |

---

## 开源许可

本仓库全部原创代码、模板、LyX 模块与文档均采用 [MIT 协议](LICENSE) 发布。第三方字体与外部宏包遵循各自原始许可；本仓库及所有发行压缩包不包含任何闭源授权字体文件。
