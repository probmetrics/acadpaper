# acadpaper

[LaTeX 使用指南](docs/user-guide.md) · [LyX 使用指南](docs/lyx-guide.md) · [版式与参数说明](docs/layouts.md) · [字体配置说明](docs/fonts.md) · [更新日志](CHANGELOG.md) · [English](README_en.md)

**`acadpaper`** 是一套适用于经济学、管理学与社会科学中文学术论文的开源 LaTeX 与 LyX 排版宏包，支持中英文双语摘要及双语图表标题（纯英文 `article` 模式留待后续版本）。本项目与学术演示模板 **`acadtalk-beamer`** 及 Stata 绘图工具包 **`acadfig-stata`** 同属 **[`AcadPub Suite`](#acadpub-suite-学术出版工具系列)**。

全部设置集中在导言区的一条 `\usepackage` 命令中。在同一编译引擎和编辑方式（纯 LaTeX 或 LyX）下，作者只需调整 `layout` 与 `ornament` 选项，即可在 **6 套版式（共 11 种有效组合）** 与 **10 套 sRGB 色板** 之间切换，无需修改正文文字、数学公式、表格、引文与附录。

> [!NOTE]
> **版本默认与盲审边界提示**：已发布标签 [`v1.0.0`](https://github.com/probmetrics/acadpaper/releases/tag/v1.0.0) 的默认版式为 `oxford`；自 `v1.1.0` 起全局默认版式调整为 `academy`（`cobalt` 色板 + 双色链接），重构了 `swiss`（巴塞尔青靛与烟梅双色体系），并将全部六套版式统一为纯黑正文 `#000000` 与精炼宋体/楷体标题层级。开启 `anonymous=true` 会自动隐藏模板管理的作者身份信息、替换正文与 PDF 书签中的 `\acadblind` 并清理受管 PDF 属性（含 `pdfusetitle` 与后置 `\hypersetup`），但无法清除外部插图、自定义宏或文件属性残留，送审前仍请务必通读 PDF 正文、书签与文档属性。

---

## 5 分钟快速上手

### 1. 选择并下载对应压缩包（最低要求：TeX Live 2022 及以上）

每份压缩包根目录均附带对应版本的 `START_HERE.md` 与完整依赖说明：

| 使用环境 | 推荐下载压缩包（解压即编译，无需安装宏包） | 适用平台与仓库源模板 |
|---|---|---|
| 纯 LaTeX + XeLaTeX（**全平台首选**） | `acadpaper-latex-xelatex-v1.1.0.zip` | Windows / macOS / Linux / **Overleaf** · [`paper_xelatex.tex`](templates/latex/paper_xelatex.tex)（含 [`paper_minimal_cover.tex`](templates/latex/paper_minimal_cover.tex)） |
| 纯 LaTeX + pdfLaTeX | `acadpaper-latex-pdflatex-v1.1.0.zip` | **仅限 Windows 本机**（macOS / Linux / Overleaf 请选 XeLaTeX）· [`paper_pdflatex.tex`](templates/latex/paper_pdflatex.tex) |
| LyX 2.3 / 2.4 + XeLaTeX（**LyX 首选**） | `acadpaper-lyx-xelatex-v1.1.0.zip` | Windows / macOS / Linux · 包根同含 [`paper_xelatex.lyx`](templates/lyx/paper_xelatex.lyx)、[`paper_enhanced_xelatex.lyx`](templates/lyx/paper_enhanced_xelatex.lyx) 与 `refs.bib` |
| LyX 2.3 / 2.4 + pdfLaTeX | `acadpaper-lyx-pdflatex-v1.1.0.zip` | **仅限 Windows 本机** · [`paper_pdflatex.lyx`](templates/lyx/paper_pdflatex.lyx) |
| 多篇论文长期复用（全局 TDS 安装） | `acadpaper-tds-v1.1.0.zip` | 解压至个人 `TEXMFHOME`（保留 `tex/latex/acadpaper/`；内附 `doc/latex/acadpaper/lyx/acadpaper.module`） |

**Overleaf 三步使用方法**：上传 `acadpaper-latex-xelatex-v1.1.0.zip` 新建项目 → 点击左上角 **Menu** 将 **Compiler** 改为 **`XeLaTeX`** → 点击 **Recompile**（Overleaf 会自动运行 Biber；若云端未预装饮水字体，`cjkfont=auto` 会自动改用内置开源 Fandol 字体并正常生成 PDF）。

**本机编译命令**（基础模板默认使用国标 `biblatex` 与 `gb7714-2015ay` 文献样式，完整说明见 [LaTeX 使用指南第 1 节](docs/user-guide.md#1-环境要求安装方式overleaf-与编译命令)）：
```bash
# 方式一（推荐）：使用 latexmk 自动调用 Biber 或 BibTeX 并完成多次编译
latexmk -xelatex paper_xelatex.tex

# 方式二：手动分步编译（模板默认使用 Biber；改用 bib=natbib 时将 biber 换为 bibtex）
xelatex paper_xelatex.tex && biber paper_xelatex && xelatex paper_xelatex.tex && xelatex paper_xelatex.tex
```

### 2. 最小纯 LaTeX 示例

```latex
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

> 注：`\thanks{...}` 在作者姓名右上角已自动附带 `corrsymbol` 通讯作者符号（默认 `*`），无需再叠加 `\acadcorr`；仅在不写 `\thanks` 但仍需标注通讯作者星号时使用 `\acadcorr`。

---

## 核心效果预览

以下两张主览图均在 **XeLaTeX + 饮水字体 + Libertinus** 开源配置下直接渲染。更多修饰版首页、300 DPI 表头细览、单版式多页对照、四组中文字体与双引擎 `songhei` 零伪粗对比及 LyX 10 项组件预览，请查阅 [版式与参数说明](docs/layouts.md#版式实测预览xelatex--饮水字体--libertinus)、[字体配置说明](docs/fonts.md#中文字体独立楷体与双引擎零伪粗实排预览) 与 [LyX 使用指南](docs/lyx-guide.md#6-增强模板全部-10-项组件渲染预览)。

![六套简约版首页对照](examples/gallery/01_six_minimal_p1.png)

![实证多面板回归表、双语图表标题、横向宽表、要点框与双盲评审效果预览](examples/gallery/06_empirical_and_components.png)

---

## 主要特点

- **统一配置，选项独立**：导言区只需写一条 `\usepackage[layout=..., ornament=..., palette=..., cjkfont=..., font=..., ...]{acadpaper}`。各选项互不干扰，书写顺序不限；切换版式时，正文内容保持不变。
- **6 套版式，11 种有效组合（全部统一纯黑正文 `#000000`）**：
  - `academy`（**全局默认 `minimal` 简约版**，另提供 `refined` 修饰版）：居中全衬线学院派，承袭 `oxford` 居中骨架、32 mm 锚线与纯黑正文，默认配 `cobalt` 钴蓝色板与蓝/莫兰迪灰藤紫双色链接；`refined` 增配浅蓝与淡紫微底及浅蓝表头带。
  - `oxford`（`minimal` / `refined`）：居中衬线传统版式，全纯黑标题与正文，标题下方设 32 mm 深红色短横线，节标题不加下划线，摘要不设左右边线。
  - `minimal`（极简工作论文版式）：独立无框封面页（居中排印“摘 要”，首页不显示页眉与页脚，摘要后自动换页），版心宽 159 mm、正文 1.39 倍行距，默认关闭页眉，假设与定理采用 2 em 缩进无框楷体，证明采用 2 em 缩进宋体。
  - `moss`（`minimal` / `refined`）：页顶设 30% 与 70% 两段深绿色装饰横线，标题与作者信息左对齐，一级节标题首行缩进 2 em；修饰版增配浅灰绿色底纹与一级节标强调下划线。
  - `swiss`（`minimal` / `refined`）：巴塞尔青靛与烟梅双色体系（默认 `indigo` + 双色链接），统一采用与 `academy`/`oxford` 一致的宋体与楷体层级；一级节编号对齐 2 em 垂直基准线并在左缘外侧悬挂青靛竖杠 `▌`（不进入页眉与 PDF 书签），摘要与定理采用上主色、下浅彩轻盈线法并配通栏定理标题带与柔色 `|` 分隔线。
  - `classic`（`minimal` / `refined`）：藏青与灰梅紫双色体系，刊头、节标题与图表题统一采用精炼宋体/楷体层级，自 `v1.1.0` 起与其余五套版式统一纯黑正文 `#000000`；`refined` 配浅色底纹摘要框、定理框与节标题下细线，`minimal` 保持纯白底色并仅留左侧细线装饰。
- **中文字体、楷体、西文字体与数学字体各自独立**：中文主字体（`cjkfont`）、独立楷体（`kaifont`）、西文衬线（`textfont`）、西文无衬线（`sansfont`）与数学公式（`mathfont`）均可分开指定或自由组合。默认开源配置 `cjkfont=auto`（饮水字体）与 `font=libertinus` 解压即用；传统中文字体可一行切换为 `cjkfont=songhei`（Windows/macOS 通用零伪粗宋黑楷）或 `kaifont=kaiti`；本机已装 Adobe 中文字体或 `MinionPro`/`MyriadPro` 时可直写 `cjkfont=adobe,font=minion`（本仓库与压缩包不含任何闭源字体文件）。假设、定理、命题正文默认采用楷体（`thmfont=kai|song`），定义与证明保持正文宋体。
- **同时支持 XeLaTeX 与 pdfLaTeX，并兼容 LyX 2.3 / 2.4**：全部 15 个 `.sty` 宏包文件同时支持 **XeLaTeX** 与 **pdfLaTeX（PDF 模式）**。附带纯 LaTeX（`.tex`）和零模块零 ERT 的原生 **LyX（`.lyx`，`\lyxformat 544`）** 起步模板，默认配置国标 GB/T 7714-2015 作者—年份 `biblatex` + Biber 并兼容 `\citep` / `\citet`；按需可安装 [acadpaper.module](templates/lyx/modules/acadpaper.module)（含 10 项可视化组件）。
- **正文、公式、脚注与表格四类行距相互独立**：自动分开管理中文正文（1.38–1.39 倍）、多行公式与矩阵（仅公式内部 1.06 倍，不影响前段正文与 `\intertext`）、基线对齐圈码脚注（1.45–1.46 倍）与学术表格（`table`/`table*`/`longtable` 默认 9.4 pt 字号与等宽数字），**无需额外加载 `zhlineskip` 或 `setspace`**。
- **面向经管与社科投稿的核心功能**：
  - **双盲评审切换（`anonymous=true`）**：隐藏作者、单位、`\thanks`、首页题注、受管 PDF 属性（`/Author`、`/Creator`、`/Subject`，保留安全标题）、`acadnonblind` 段落及 `[blindhide]` 声明，正文与 PDF 书签同步替换 `\acadblind`；非法或冲突匿名参数按失效安全（fail-closed）先隐藏敏感块再报错中止。
  - **实证回归表与统计软件衔接**：提供多面板标题行（`\acadpanelhead` / `\acadpanel`）、按图表宽度自动对齐并随左/中/右位置匹配的深灰色注记（`\acadSetNoteColor{black}` 同步改变“注：”前缀与正文颜色），以及按需生效的 `siunitx` 小数点对齐配置，可直接 `\input` Stata `esttab` 或 R `modelsummary` 回归片段并衔接 **`acadfig-stata`** 图形。
  - **横向页面、双语图表标题、子图与要点框**：`acadlandscape`（90 度旋转横向页 + 正向底边居中页码）、`\acadbien` 双语英文标题、`subcaption`/`bicaption` 协同、`acadstatement` 与跨页 `acadcallout`。

---

## 文档导航与仓库示例

- **配套手册**：
  - [LaTeX 使用指南](docs/user-guide.md)：25 项导言区选项、`\acadsetup` 元数据、9 组定理与假说环境、4 种参考文献模式、Stata `esttab` / R `modelsummary` 与 `acadfig-stata` 实证示例、双盲评审清单与常见报错排查。
  - [LyX 使用指南](docs/lyx-guide.md)：免装模块基础模板、LyX 2.3/2.4 格式兼容、可选参数调出方法、10 项组件中英文菜单对照、5 类写作场景步骤图与渲染预览。
  - [版式与参数说明](docs/layouts.md)：6 套版式选择建议、全系列版式与 300 DPI 表头图鉴、10 套 sRGB 色板与四类行距微调命令。
  - [字体配置说明](docs/fonts.md)：10 套 `cjkfont` 预设（含 `songhei` 与 `adobe`）、独立楷体 `kaifont`、`thmfont`、西文与数学字体选项、7 组常用配置与实排图鉴。
- **仓库自带示范文件**：
  - 极简工作论文封面模板：[`templates/latex/paper_minimal_cover.tex`](templates/latex/paper_minimal_cover.tex)
  - 4 份学科与实证范例：[`examples/disciplines/economics.tex`](examples/disciplines/economics.tex)（经济学）、[`management.tex`](examples/disciplines/management.tex)（管理学）、[`social_science.tex`](examples/disciplines/social_science.tex)（社会科学）、[`empirical_workflow.tex`](examples/disciplines/empirical_workflow.tex)（完整实证范例，含外置回归表与纯 TikZ 双面板实证图）。
  - LyX 10 项组件增强模板：[`templates/lyx/modules/acadpaper.module`](templates/lyx/modules/acadpaper.module) 与 [`templates/lyx/paper_enhanced_xelatex.lyx`](templates/lyx/paper_enhanced_xelatex.lyx)。

---

## 实测支持矩阵

下表如实记录已在本机或远端 CI 验证的环境，尚未实测的平台和环节均明确标出。

| 操作系统与发行版 | 编译引擎与编辑工具 | 字体配置 | 验证状态 | 说明 |
|---|---|---|---|---|
| Windows 11 + TeX Live 2024（LaTeX2e 2023-11-01p1，CTeX 2.5.10） | XeLaTeX（`ctexart`） | 饮水 6 个字体文件直接映射（`yinshui-xe-direct`） | **本机已实测通过（`v1.1.0`）** | 全部 11 种版式组合、57 项专项回归（含双盲元数据/书签脱敏、移动参数、表格字号与纯黑正文检查）、扩展西文/数学字体、5 种通讯作者符号、21 条圈码脚注及五份发行包净环境验关全部通过。 |
| Windows 11 + TeX Live 2024 | XeLaTeX（`ctexart`） | Fandol（`cjkfont=fandol`） | **编译与 PyMuPDF 通过 / Poppler 待补编码包** | 本机 Windows 版 Poppler 缺少 `Adobe-GB1` 编码包；PyMuPDF 确认 5 个 Fandol 字族与正文提取完整。 |
| Windows 11 + TeX Live 2024 | pdfLaTeX（`ctexart`） | 本机 `TEXMFCONFIG` 饮水适配 / `windows` | **本机已实测通过（`v1.1.0`）** | 本机适配提供真实粗宋体；上游 `zhmetrics` 与 `windows` 字体集将粗宋体映射为黑体（需要真实粗宋体时建议使用 XeLaTeX）。 |
| Windows 11 + TeX Live 2024 | pdfLaTeX（`ctexart`） | `cjkfont=fandol` | **按预期报错拒绝** | pdfLaTeX 直接生成 PDF 不支持 Fandol，宏包输出明确报错与替代建议。 |
| Windows 11 + LyX 2.4.4 | XeLaTeX（`xetex`/`pdf4`）与 pdfLaTeX（`pdflatex`/`pdf2`） | 同上 | **本机已实测通过（`v1.1.0`）** | 全部 11 种版式 × 双引擎（22 份导出，正文 SHA-256 与母版逐字节一致）、包根原地编译增强模板及全部 10 项组件（含 `Acad Blind Redact` 书签保护）全部通过。 |
| Windows 11 + LyX 2.3.5.2 | XeLaTeX（`xetex`/`pdf4`）与 pdfLaTeX（`pdflatex`/`pdf2`） | 同上 | **本机已实测通过（`v1.1.0`）** | 在隔离 `-userdir` 目录下实测独立发布包、`Format 66` 增强模块、`-E lyx` 另存重导与双盲书签保护均无警告通过。 |
| Windows 11 + TeX Live 2024（本机授权字体） | XeLaTeX 与 pdfLaTeX | 饮水 / `songhei` / `adobe`（XeLaTeX）+ `MinionPro`（+ `MyriadPro`） | **本机已实测通过** | 确认未发生默认字体替代且 `cjkfont=songhei` / `windows` 双引擎零伪粗；任何商业字体文件均不随仓库或压缩包分发。 |
| Ubuntu Linux / Windows Server + TeX Live 2026（GitHub Actions CI） | XeLaTeX / pdfLaTeX（`ctexart`） | 官方 `yinshui`（`cjkfont=yinshui` / `auto`） | **`v1.0.0` 已通过 / `v1.1.0` 待推送触发** | 远端 CI 已验证 `v1.0.0` 全部 9 种版式与双引擎起手模板；`.github/workflows/ci.yml` 已更新至 11 种版式及双盲元数据/书签与关键回归冒烟检查，待 `v1.1.0` 推送后运行。 |
| macOS / Overleaf | 任意 | 任意 | **未实测** | 尚未在 macOS 本机与 Overleaf 平台做完整编译测试。 |
| 外部未参与读者盲测与实体纸张打印 | — | — | **未实测** | 当前视觉验收基于本机高分辨率屏幕图检与 `palette=mono` 零彩色像素灰度渲染，尚未开展外部未参与读者盲测或实体纸样打印核验。 |
| 纯英文 `article` 模式（`lang=en`） | 任意 | — | **后续版本规划** | `v1.1.0` 仍明确报错拒绝 `lang=en` 及非 `ctexart` 文档类。 |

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

本仓库全部原创代码、模板、LyX 模块与文档均采用 [MIT 协议](LICENSE) 发布。第三方字体与上游宏包遵循各自原始许可；本仓库及所有发行压缩包不包含任何闭源授权字体文件。
