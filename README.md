# acadpaper

[LaTeX 使用指南](docs/user-guide.md) · [LyX 使用指南](docs/lyx-guide.md) · [版式与参数说明](docs/layouts.md) · [字体配置说明](docs/fonts.md) · [更新日志](CHANGELOG.md) · [English](README_en.md)

**`acadpaper`** 是一套适用于经济学、管理学与社会科学中文学术论文的开源 LaTeX 与 LyX 排版宏包，支持中英文双语摘要及双语图表标题（纯英文 `article` 模式留待后续版本）。本项目与学术演示模板 **`acadtalk-beamer`** 及 Stata 绘图工具包 **`acadfig-stata`** 同属 **[`AcadPub Suite`](#acadpub-suite-学术出版工具系列)**。

全部设置集中在导言区的一条 `\usepackage` 命令中。在同一编译引擎和编辑方式（纯 LaTeX 或 LyX）下，作者只需调整 `layout` 与 `ornament` 选项，即可在 **6 套版式（共 11 种有效组合）** 与 **10 套 sRGB 色板** 之间切换，无需修改正文文字、数学公式、表格、引文与附录。

---

## 主要特点

- **统一配置，选项独立**：导言区只需写一条 `\usepackage[layout=..., ornament=..., palette=..., cjkfont=..., font=..., ...]{acadpaper}`。各选项互不干扰，书写顺序不限；切换版式时，正文内容保持不变。
- **6 套版式，11 种有效组合**：
  - `academy`（**全局默认 `minimal` 简约版**，另提供 `refined` 修饰版）：居中全衬线学院派，承袭 `oxford` 居中骨架、32 mm 锚线与纯黑正文，默认配 `cobalt` 钴蓝色板与蓝/莫兰迪灰藤紫双色链接（钴蓝主标题与锚线、深钴蓝一级节标与表题、莫兰迪灰藤紫单线假设左杠与内部交叉引用、冷灰单位与表注）；`refined` 增配浅蓝与淡紫微底及浅蓝表头带。
  - `oxford`（`minimal` / `refined`）：居中衬线传统版式，全纯黑标题与正文，标题下方设 32 mm 深红色短横线，节标题不加下划线，摘要不设左右边线。
  - `minimal`（极简工作论文版式）：独立无框封面页（居中排印“摘 要”，首页不显示页眉与页脚，摘要后自动换页），版心宽 159 mm、正文 1.39 倍行距（与 `oxford`、`moss` 一致），默认关闭页眉，假设与定理采用 2 em 缩进无框楷体，证明采用 2 em 缩进宋体。
  - `moss`（`minimal` / `refined`）：页顶设 30% 与 70% 两段深绿色装饰横线，标题与作者信息左对齐，一级节标题首行缩进 2 em；修饰版为摘要、定理与要点框增加浅灰绿色底纹，并在一级节标题下方绘制通栏浅灰细线，同时在距左缘 2 em 处叠加 22 mm 深绿色强调段。
  - `swiss`（`minimal` / `refined`）：黑体与宋体混排，一级节标题编号与正文首行对齐 2 em 垂直基准线，靛蓝色竖杠 `▌` 悬挂在基准线左侧（不进入页眉与 PDF 书签）；修饰版采用浅灰蓝色表头与左对齐通栏定理标题带。
  - `classic`（`minimal` / `refined`）：以藏青色为主色的传统版式，默认区分引文与内部交叉引用两类链接颜色；`refined` 配浅色底纹摘要框、定理框与节标题下细线，`minimal` 保持纯白底色并仅保留左侧细线装饰。
- **中文字体、楷体、西文字体与数学字体各自独立**：中文主字体（`cjkfont`）、独立楷体（`kaifont`）、西文衬线（`textfont`）、西文无衬线（`sansfont`）与数学公式（`mathfont`）均可分开指定或自由组合。默认使用开源配置 `cjkfont=auto`（饮水字体）与 `font=libertinus`，下载解压即可编译；习惯传统中文字体的作者可一行切换为 `cjkfont=songhei`（Windows 与 macOS 通用传统“宋体 + 黑体 + 楷体”，零伪粗）或 `kaifont=kaiti`（仅将定理与单位楷体切换为传统中易楷体）；本机已装 Adobe 中文字体或 `MinionPro`/`MyriadPro` 时，可直接写 `cjkfont=adobe,font=minion`（本仓库与发行压缩包不含任何闭源字体文件）。全部 6 套版式的假设、定理、命题正文默认采用楷体（`thmfont=kai|song`），定义与证明保持正文宋体。
- **同时支持 XeLaTeX 与 pdfLaTeX，并兼容 LyX 2.3 / 2.4**：全部 15 个 `.sty` 宏包文件同时支持 **XeLaTeX** 与 **pdfLaTeX（PDF 模式）**。项目附带纯 LaTeX（`.tex`）和原生 **LyX（`.lyx`）** 基础模板，无需安装额外 LyX 模块，也不含原始 TeX 代码框（ERT）。基础模板默认采用国标 GB/T 7714-2015 作者—年份 `biblatex` 参考文献格式，兼容 `\citep` 与 `\citet`，避免中英文混排出现 `and`。需要图形化插入更多组件时，可按需安装 [acadpaper.module](templates/lyx/modules/acadpaper.module) 增强模块（含 10 项组件）。
- **正文、公式、脚注与表格四类行距相互独立**：
  - 宏包自动分开控制中文正文（1.38–1.39 倍）、多行公式与矩阵（仅在公式内部收紧为 1.06 倍，不影响前段正文行距与 `\intertext` 说明文字）、基线对齐的圈码脚注（1.45–1.46 倍）以及学术表格（默认 9.4 pt 字号配合等宽对齐数字），**不需要额外加载 `zhlineskip` 或 `setspace`**。
  - 内置 `microtype` 标点悬挂、按页面位置判定的页眉（防止半页参考文献或英文摘要影响上方正文页眉，准确识别多节附录与跨页长表）、防重复调用的附录命令（`\acadappendix` 与 `appendixnum=eq|all`），以及圆圈大小一致的标准 Unicode 圈码脚注（`①`–`⑳`）。
- **针对经济学、管理学与社会科学投稿的常用排版功能（无需额外安装大型宏包）**：
  - **双盲评审切换（`anonymous=true`）**：开启后自动隐藏作者、单位、`\thanks`、首页题注、PDF 作者属性、`acadnonblind` 段落以及带 `[blindhide]` 标记的文末声明，并将正文中的 `\acadblind[替代文字]{公开文字}` 替换为匿名文字。
  - **实证回归表与统计软件配合**：提供多面板标题行（`\acadpanelhead` 与 `\acadpanel`）、按表格或图形实际宽度自动对齐的深灰色注记（`#3D3D3D`，窄表与单幅插图自动居中），以及按需生效的 `siunitx` 小数点对齐配置（同时支持括号标准误 `(SE)`、方括号 `[t/p 值]` 与 `***` 显著性星号）。可直接通过 `\input` 导入 Stata `esttab` 或 R `modelsummary` 导出的回归表片段，并配合 **`acadfig-stata`** 导出的矢量 PDF 或高分辨率 PNG 插图。
  - **横向页面、双语图表标题、子图与要点框**：提供 90 度旋转横向页面环境 `acadlandscape`（自动隐藏纵向页眉、在横向页面底边居中排印页码且方向与宽表一致，退出后自动恢复纵向版式）；同时内置双语英文标题命令 `\acadbien`（无需额外宏包），并支持与 `subcaption`、`bicaption` 配合使用，另提供文末声明环境 `acadstatement` 与可跨页要点框 `acadcallout`。

---

## 版式预览

以下预览图均由同一份示例正文（`examples/showcase_body.tex`）在 **XeLaTeX + 饮水字体 + Libertinus** 开源配置下生成：

![六套简约版首页对照](examples/gallery/01_six_minimal_p1.png)

![五套修饰版首页对照](examples/gallery/02_five_refined_p1.png)

![五套修饰版带浅底表头的回归表 300 DPI 对照](examples/gallery/03_refined_tables_300dpi.png)

![实证多面板回归表、双语图表标题、横向宽表、要点框与双盲评审效果预览](examples/gallery/06_empirical_and_components.png)

以下对比 `layout=academy` 下 4 组常用中文字体与独立楷体配置（默认饮水、`kaifont=kaiti` 传统中易楷体、`cjkfont=songhei` 传统宋黑楷、`cjkfont=adobe` + `Minion Pro`），并展示假设/定理/命题楷体与定义/证明宋体的默认区分（双引擎 `songhei` 零伪粗对照见 [字体配置说明](docs/fonts.md#中文字体独立楷体与双引擎零伪粗实排预览)）：

![四组中文字体与独立楷体组合及定理楷体实排对照](examples/gallery/09_cjkfont_and_theorems.png)

---

## 5 分钟快速上手

### 1. 选择并下载对应压缩包（最低要求：TeX Live 2022 及以上）

| 使用环境 | 推荐下载压缩包（解压即编译，无需安装宏包） | 适用平台与仓库源模板 |
|---|---|---|
| 纯 LaTeX + XeLaTeX（**全平台首选**） | `acadpaper-latex-xelatex-v1.0.0.zip` | Windows / macOS / Linux / **Overleaf** · [`paper_xelatex.tex`](templates/latex/paper_xelatex.tex) |
| 纯 LaTeX + pdfLaTeX | `acadpaper-latex-pdflatex-v1.0.0.zip` | **仅限 Windows 本机**（macOS / Linux / Overleaf 请选 XeLaTeX）· [`paper_pdflatex.tex`](templates/latex/paper_pdflatex.tex) |
| LyX 2.3 / 2.4 + XeLaTeX（**LyX 首选**） | `acadpaper-lyx-xelatex-v1.0.0.zip` | Windows / macOS / Linux · [`paper_xelatex.lyx`](templates/lyx/paper_xelatex.lyx) |
| LyX 2.3 / 2.4 + pdfLaTeX | `acadpaper-lyx-pdflatex-v1.0.0.zip` | **仅限 Windows 本机** · [`paper_pdflatex.lyx`](templates/lyx/paper_pdflatex.lyx) |
| 多篇论文长期复用（全局 TDS 安装） | `acadpaper-tds-v1.0.0.zip` | 解压至个人 `TEXMFHOME`（保留 `tex/latex/acadpaper/` 目录结构；压缩包内另附 `doc/latex/acadpaper/lyx/acadpaper.module`） |

**Overleaf 三步使用方法**：上传 `acadpaper-latex-xelatex-v1.0.0.zip` 新建项目 → 点击左上角 **Menu** 将 **Compiler** 改为 **`XeLaTeX`** → 点击 **Recompile**（Overleaf 会自动运行 Biber；若云端未预装饮水字体，`cjkfont=auto` 会自动改用内置开源 Fandol 字体并正常生成 PDF）。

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
\author{示例作者甲\acadaffilmark{1}\acadcorr\thanks{通讯作者，邮箱：author@example.edu。}\and 示例作者乙\acadaffilmark{2}}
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

### 3. 文档导航与仓库示例

- **配套手册**：
  - [LaTeX 使用指南](docs/user-guide.md)：涵盖 25 项导言区选项、`\acadsetup` 元数据、9 组定理与假说环境及 4 种常用参考文献模式（含默认 `auto` 自动识别），并附 Stata `esttab`、R `modelsummary` 与 `acadfig-stata` 实证示例、双盲评审和常见报错排查。
  - [LyX 使用指南](docs/lyx-guide.md)：介绍免装模块的基础模板与调出可选参数的方法，附 10 项组件中英文菜单对照、5 类写作场景步骤图、渲染预览与排查速查表。
  - [版式与参数说明](docs/layouts.md)：6 套版式选择建议、10 套 sRGB 色板与四类行距微调命令。
  - [字体配置说明](docs/fonts.md)：10 套中文字体预设（含跨平台传统宋黑楷 `songhei` 与 XeLaTeX `adobe`）、独立楷体 `kaifont`、定理字体 `thmfont`、西文与数学字体选项、7 组常用配置与实排对照。
- **仓库自带示范文件**：
  - 极简工作论文封面模板：[`templates/latex/paper_minimal_cover.tex`](templates/latex/paper_minimal_cover.tex)
  - 4 份学科与实证范例：[`examples/disciplines/economics.tex`](examples/disciplines/economics.tex)（经济学 JEL 分类号与中图分类号）、[`management.tex`](examples/disciplines/management.tex)（管理学研究假说与 `appendixnum=all`）、[`social_science.tex`](examples/disciplines/social_science.tex)（社会科学无分类号）、[`empirical_workflow.tex`](examples/disciplines/empirical_workflow.tex)（完整实证范例，涵盖双盲评审、外部 `\input` 多面板 `siunitx` 回归表、窄表表注对齐、配合 `acadfig-stata` 的多面板子图与双语标题、横向宽表、要点框与文末声明）。
  - LyX 全部 10 项组件增强模板：[`templates/lyx/modules/acadpaper.module`](templates/lyx/modules/acadpaper.module) 与 [`templates/lyx/paper_enhanced_xelatex.lyx`](templates/lyx/paper_enhanced_xelatex.lyx)。

---

## 实测支持矩阵

下表列出各环境的测试状态，尚未实测的平台和组合已单独标明。

| 操作系统与发行版 | 编译引擎与编辑工具 | 字体配置 | 验证状态 | 说明 |
|---|---|---|---|---|
| Windows 11 + TeX Live 2024（LaTeX2e 2023-11-01p1，CTeX 2.5.10） | XeLaTeX（`ctexart`） | 饮水 6 个字体文件直接映射（`yinshui-xe-direct`） | **本机已实测通过** | 全部 11 种版式组合、扩展西文与数学字体、5 种通讯作者符号及 21 条圈码脚注（Poppler 与 pypdf 文本提取核验）全部通过。 |
| Windows 11 + TeX Live 2024 | XeLaTeX（`ctexart`） | Fandol（`cjkfont=fandol`） | **编译与 PyMuPDF 通过 / Poppler 待补编码包** | 本机 Windows 版 Poppler 缺少 `Adobe-GB1` 编码包；PyMuPDF 确认 5 个 Fandol 字族与正文提取完整。 |
| Windows 11 + TeX Live 2024 | pdfLaTeX（`ctexart`） | 本机 `TEXMFCONFIG` 饮水适配 / `windows` | **本机已实测通过** | 本机适配提供真实粗宋体；上游 `zhmetrics` 与 `windows` 字体集将粗宋体映射为黑体（需要真实粗宋体时建议使用 XeLaTeX）。 |
| Windows 11 + TeX Live 2024 | pdfLaTeX（`ctexart`） | `cjkfont=fandol` | **按预期报错拒绝** | pdfLaTeX 直接生成 PDF 不支持 Fandol，宏包输出明确报错与替代建议。 |
| Windows 11 + LyX 2.4.4 | XeLaTeX（`xetex`/`pdf4`）与 pdfLaTeX（`pdflatex`/`pdf2`） | 同上 | **本机已实测通过** | `v1.0.0` 9 种版式 × 双引擎（正文 SHA-256 逐字节一致）及新增 `academy` 模板与全部 10 项增强模块组件另存后重新导出 PDF 均无警告通过。 |
| Windows 11 + LyX 2.3.5.2 | XeLaTeX（`xetex`/`pdf4`）与 pdfLaTeX（`pdflatex`/`pdf2`） | 同上 | **本机已实测通过** | 在隔离 `-userdir` 目录下实测 `v1.0.0` 两份独立发布包、版式切换、`-E lyx` 另存后重新导出及 `Format 66` 增强模块，均无警告通过。 |
| Windows 11 + TeX Live 2024（本机授权字体） | XeLaTeX 与 pdfLaTeX | 饮水 / `songhei` / `adobe`（XeLaTeX）+ `MinionPro`（+ `MyriadPro`） | **本机已实测通过** | 确认未发生默认字体替代且 `cjkfont=songhei` / `windows` 双引擎零伪粗；任何商业字体文件均不随仓库或压缩包分发。 |
| Ubuntu Linux + TeX Live 2026（GitHub Actions CI） | XeLaTeX（`ctexart`） | 官方 `yinshui`（`cjkfont=yinshui` / `auto`） | **CI 已实测通过（`v1.0.0`）** | 远端 CI 已验证 `v1.0.0` 全部 9 种版式组合、`paper_xelatex.tex`（Biber 三次编译）与 `empirical_workflow.tex`；当前工作流已扩展至 11 种版式组合（待下次推送触发 CI）。 |
| Windows Server + TeX Live 2026（GitHub Actions CI） | pdfLaTeX（`ctexart`） | 官方 `yinshui`（`cjkfont=yinshui` / `auto`） | **CI 已实测通过（`v1.0.0`）** | 远端 CI 已验证 `v1.0.0` 全部 9 种版式组合、`paper_pdflatex.tex`（Biber 三次编译）与 `cjkfont=fandol` 拒绝行为；当前工作流已扩展至 11 种版式组合（待下次推送触发 CI）。 |
| macOS / Overleaf | 任意 | 任意 | **未实测** | 尚未在 macOS 本机与 Overleaf 平台做完整编译测试。 |
| 纯英文 `article` 模式（`lang=en`） | 任意 | — | **后续版本规划** | v1.0.0 报错拒绝 `lang=en` 及非 `ctexart` 文档类。 |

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
