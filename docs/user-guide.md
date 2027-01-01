# `acadpaper` LaTeX 使用指南

本指南适用于经济学、管理学与社会科学论文作者，涵盖环境准备、导言区配置、正文撰写、参考文献、实证回归表与 `acadfig-stata` 多面板插图、双盲评审以及常见报错排查。文中代码片段均可直接复制使用。

- **首页与快速上手**：见 [README](../README.md)。
- **LyX 用户**：请直接查阅 [LyX 使用指南](lyx-guide.md)。
- **六套版式对照与十套色板参数**：见 [版式与参数说明](layouts.md)。
- **中文字体、西文字体与数学字体配置**：见 [字体配置说明](fonts.md)。

### 按需要查阅

| 想完成的事 | 从这里开始 |
|---|---|
| 装好环境、跑通第一份稿，并做 5 分钟上手练习 | [第 1 节：环境要求、安装与编译](#1-环境要求安装方式overleaf-与编译命令) |
| 选版式、改色板、查 25 项选项或把旧稿迁入 `acadpaper` | [第 2 节：导言区 25 项选项与迁移影响](#2-导言区-25-项选项速查表) |
| 排多作者角标、通讯作者星号、基金题注与 JEL / 中图分类号 | [第 3 节：题名、角标与元数据](#3-题名多作者单位角标作者题注与学术元数据acadsetup) |
| 写定理/假说、跨页算法、交叉引用、英文摘要与附录 | [第 4 节：正文核心组件](#4-正文核心组件定理假说算法引用英文摘要与附录) |
| 在国标 `biblatex`、`natbib` 与手动参考文献之间切换 | [第 5 节：参考文献四种模式](#5-参考文献四种模式说明) |
| 接入 Stata `esttab` / R `modelsummary` 回归表与 `acadfig-stata` 多面板图 | [第 6 节：实证回归表与插图](#6-实证回归表statar-导出脚本longtable-与-acadfig-stata-插图) |
| 切换双盲审稿版、排 90 度横向宽表或写要点框与文末声明 | [第 7 节：双盲评审、横向宽表与声明](#7-双盲评审横向宽表要点框与文末声明) |
| 编译报错、成品版面异常，或投稿前逐项核对与查源码模块 | [第 8 节：报错排查与核对清单](#8-常见报错与排查速查表) · [第 9 节：速查与源码索引](#9-常用命令速查表) |

---

## 目录

0. [六种常见投稿场景配置示例](#0-六种常见投稿场景配置示例)
1. [环境要求、安装方式、Overleaf 与编译命令](#1-环境要求安装方式overleaf-与编译命令)
2. [导言区 25 项选项速查表](#2-导言区-25-项选项速查表)
3. [题名、多作者单位角标、作者题注与学术元数据（`\acadsetup`）](#3-题名多作者单位角标作者题注与学术元数据acadsetup)
4. [正文核心组件：定理、假说、算法、引用、英文摘要与附录](#4-正文核心组件定理假说算法引用英文摘要与附录)
5. [参考文献四种模式说明](#5-参考文献四种模式说明)
6. [实证回归表、Stata/R 导出脚本、`longtable` 与 `acadfig-stata` 插图](#6-实证回归表statar-导出脚本longtable-与-acadfig-stata-插图)
7. [双盲评审、横向宽表、要点框与文末声明](#7-双盲评审横向宽表要点框与文末声明)
8. [常见报错与排查速查表](#8-常见报错与排查速查表)
9. [常用命令速查表](#9-常用命令速查表)

---

## 0. 六种常见投稿场景配置示例

```latex
% 示例 1：默认学院版式简约版（钴蓝色板，国标作者—年份无序号；偏好纯黑标题可改 layout=oxford）
\usepackage[layout=academy,ornament=minimal,cjkfont=auto,font=libertinus,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
\addbibresource{refs.bib}

% 示例 2：藏青色传统版式 + 引文与内部交叉引用双色链接 + 节标题下方细线
\usepackage[layout=classic,ornament=refined,cjkfont=auto,font=libertinus,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
\addbibresource{refs.bib}

% 示例 3：工作论文独立封面传阅（159 mm 版心，无页眉，摘要后自动换页）
\usepackage[layout=minimal,coverabstract=true,cjkfont=auto,font=libertinus,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
\addbibresource{refs.bib}

% 示例 4：任意版式切换为双盲审稿版本（只需加上 anonymous=true）
\usepackage[layout=academy,ornament=minimal,anonymous=true,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
\addbibresource{refs.bib}

% 示例 5：传统“宋体 + 黑体 + 楷体”（Windows 与 macOS 通用，不使用合成伪粗体）或仅改传统中易楷体
\usepackage[layout=academy,cjkfont=songhei,font=stix2,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
\addbibresource{refs.bib}
% 也可保留饮水宋体与黑体，仅将定理与单位楷体改为传统 simkai：cjkfont=auto,kaifont=kaiti
% 本机装有 Adobe 中文字体（仅 XeLaTeX）：cjkfont=adobe,font=minion

% 示例 6：实证回归宽表 + 90 度横向页面 + acadfig-stata 多面板插图
\usepackage[layout=moss,ornament=refined,landscape=true,appendixnum=all,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
\usepackage{siunitx}
\usepackage{subcaption}
\providecommand{\sym}[1]{#1}
\addbibresource{refs.bib}
```

---

## 1. 环境要求、安装方式、Overleaf 与编译命令

### 1.1 最低环境要求
- **TeX 发行版**：TeX Live 2022 及以上（要求 `LaTeX2e >= 2022-06-01`），推荐使用最新 TeX Live。可在终端运行 `xelatex --version` 查看本机版本。
- **编译引擎**：同时支持 **XeLaTeX（全平台首选，支持真实粗宋体及多套开源或系统字体）** 与 **pdfLaTeX（仅限 Windows 本机 PDF 模式）**。
- **文档类**：需要使用 `ctexart`，并在文档类选项中传入 `UTF8,fontset=none`，将中文字体交由 `acadpaper` 统一管理：

```latex
\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}
\usepackage[layout=academy,ornament=auto,cjkfont=auto,font=libertinus,bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
```

**先分清三层分工**（写选项或排错时先确认该项归哪一层管理）：

| 层级 | 写法位置 | 管什么 | 注意事项 |
|---|---|---|---|
| **文档类层** | `\documentclass[...]{ctexart}` | 基本字号（`11pt`/`12pt`）、纸张、单双面、`UTF8`、`fontset=none` | 不可把 `11pt` 或 `a4paper` 写进 `\usepackage{acadpaper}`；漏写 `fontset=none` 会与 `cjkfont` 冲突 |
| **宏包主层** | `\usepackage[...]{acadpaper}` 与 `\acadsetup{...}` | 6 套版式、10 套色板、中/西/数学字体、四类行距、页眉、脚注、双盲、文献模式与论文元数据 | 25 项选项书写顺序不限；**不要**再额外加载 `setspace`、`zhlineskip` 或手动覆盖 `geometry`/`hyperref` |
| **外部扩展层** | 紧接其后的 `\usepackage{...}` | 按需加载 `siunitx`（小数点对齐）、`subcaption`（子图）、`longtable`（跨页长表）、`bicaption`（双语目录） | 不用就不加载，不增加编译耗时；均已与 `acadpaper` 自动协同 |

### 1.2 五份发行压缩包选择说明
请前往 **[GitHub Releases 页面](https://github.com/probmetrics/acadpaper/releases/latest)** 下载对应压缩包（不要点击仓库主页的 `Code → Download ZIP`，否则编译时会提示找不到 `acadpaper.sty`）：

| 使用方式 | 推荐下载 | 适用平台与用法 |
|---|---|---|
| 纯 LaTeX + XeLaTeX，撰写单篇稿件（**全平台首选**） | `acadpaper-latex-xelatex-v1.2.0.zip` | Windows / macOS / Linux / **Overleaf**；解压后直接打开 `paper_xelatex.tex`（或 `paper_minimal_cover.tex`）编译，根目录附 `START_HERE.md`，无需安装宏包 |
| 纯 LaTeX + pdfLaTeX，撰写单篇稿件 | `acadpaper-latex-pdflatex-v1.2.0.zip` | **仅限 Windows 本机**（macOS、Linux 与 Overleaf 请选 XeLaTeX 版）；解压后直接编译 `paper_pdflatex.tex` |
| LyX 2.3 / 2.4 + XeLaTeX（**LyX 首选**） | `acadpaper-lyx-xelatex-v1.2.0.zip` | Windows / macOS / Linux；根目录同时包含 `paper_xelatex.lyx`、`paper_enhanced_xelatex.lyx` 与 `refs.bib`，基础模板解压后即可直接导出 |
| LyX 2.3 / 2.4 + pdfLaTeX | `acadpaper-lyx-pdflatex-v1.2.0.zip` | **仅限 Windows 本机**；解压后打开 `paper_pdflatex.lyx` 导出 PDF |
| 长期撰写多篇论文（全局一次安装） | `acadpaper-tds-v1.2.0.zip` | 按标准 TeX 目录结构（TDS）解压到个人宏包目录 `TEXMFHOME`（运行 `kpsewhich -var-value=TEXMFHOME` 查看路径；若该文件夹尚不存在，请手动新建），保留 `tex/latex/acadpaper/` 后运行 `mktexlsr`；内附 `START_HERE.md` 与 `doc/latex/acadpaper/lyx/acadpaper.module`（不含起步 `.tex`/`.lyx` 模板） |

> 提示：前四份独立模板包将 15 个 `acadpaper*.sty` 文件与模板放在同一目录；如果日后把 `.tex` 移到其他文件夹，请将这 15 个 `.sty` 文件一并复制过去，或改用 TDS 全局安装。

### 1.3 Overleaf 三步使用方法
1. 在 Overleaf 首页点击 **New Project → Upload Project**，直接上传 `acadpaper-latex-xelatex-v1.2.0.zip`。
2. 点击左上角 **Menu**，将 **Compiler** 切换为 **`XeLaTeX`**（不要使用 pdfLaTeX）。
3. 点击 **Recompile** 即可生成 PDF。Overleaf 内置 `latexmk` 会自动调用 Biber 处理国标 `biblatex` 参考文献；若云端未预装饮水字体，`cjkfont=auto` 会发出提示警告并自动改用内置开源 Fandol 字体，不影响正常编译。

### 1.4 推荐编译命令（为何至少编译两次）
交叉引用、按页面位置判定的页眉以及参考文献列表都需要读取辅助文件（`.aux` 与 `.bbl`）。新建稿件，或者修改了章节标题与参考文献后，请完整运行一次以下流程（其中 `biber` 与 `bibtex` 分别是 `biblatex` 与 `natbib` 对应的参考文献处理程序）：

- **基础模板默认配置（`bib=biblatex, bibstyle=gb7714-2015ay` + Biber）**：
  ```bash
  # XeLaTeX 方式 A（推荐）：由 latexmk 自动识别 Biber 并完成多次编译
  latexmk -xelatex paper_xelatex.tex

  # XeLaTeX 方式 B：手动分步编译
  xelatex paper_xelatex.tex
  biber   paper_xelatex
  xelatex paper_xelatex.tex
  xelatex paper_xelatex.tex

  # Windows 本机 pdfLaTeX 编译方式（使用 paper_pdflatex.tex）：
  latexmk -pdf paper_pdflatex.tex
  # 或手动分步：pdflatex -> biber -> pdflatex -> pdflatex
  ```
- **传统 `natbib` 模式（`bib=natbib` 或 `bib=auto` + BibTeX）**：
  ```bash
  xelatex paper.tex
  bibtex  paper
  xelatex paper.tex
  xelatex paper.tex
  ```
- **常用编辑器设置提示**：
  - **TeXstudio**：在“选项 → 设置 → 构建”中将默认编译器设为 `XeLaTeX`，默认文献工具设为 `Biber`（改用 `bib=natbib` 时设为 `BibTeX`）。
  - **VS Code（LaTeX Workshop）**：模板首行已写入 `% !TEX program = xelatex`（pdfLaTeX 模板为 `pdflatex`）注释，在 LaTeX Workshop 中选择 `latexmk (xelatex)` 或 `xelatex -> biber -> xelatex * 2` 构建方案即可。

### 1.5 五分钟上手练习
首次跑通后，建议在 `paper_xelatex.tex` 的副本上花五分钟做以下四处小改动，直接核对预期结果：

1. **切换版式与修饰程度**：把导言区 `layout=academy,ornament=auto` 改为 `layout=swiss,ornament=refined` 并重编。打开 PDF 核对：正文内容一字未改，但一级节标题左边界外侧出现了深蓝灰色短竖条 `▌`，摘要与回归表表头出现了浅灰蓝色底纹。
2. **单独切换楷体**：在同一行追加 `kaifont=kaiti` 并重编。核对：正文、节标题与证明仍为原有宋体，但假设、定理、命题的正文楷体已切换为传统印刷中易楷体（`simkai`）。
3. **测试双盲审稿**：再追加 `anonymous=true` 并重编。核对：首页作者、单位、通讯星号与基金题注均已隐藏；展开 PDF 书签栏与阅读器“文档属性”，确认作者与单位信息已清空。
4. **核对正文、表格与图形数值一致**：把模板表格中的任意一个数值改大并重编。可以看到表内小数点对齐与表注对齐宽度会自动保持；同时请留意，**正文文字里的引用数字与手写 TikZ 图形坐标不会自动跟随表格变动，修改数据时须同步检查正文与插图**。练习完毕改回原选项即可。

---

## 2. 导言区 25 项选项速查表

所有选项统一写在 `\usepackage[...]{acadpaper}` 中，**书写顺序不限**；若同一选项被重复传入不同值，宏包会直接报错提示。

**如何看懂后文语法**（五种写法速认）：

| 写法形态 | 写在哪里 | 怎么理解与使用 |
|---|---|---|
| `key=value`（如 `layout=swiss`、`anonymous=true`） | `\usepackage[...]{acadpaper}` 方括号内 | 布尔项为 `true` 时可简写为键名（如直接写 `anonymous`）；多个选项用英文逗号隔开 |
| `字段 = {内容}`（如 `jel = {C14, C88}`） | 导言区 `\acadsetup{...}` 花括号内 | 留空或省略该行会自动隐藏对应输出，不留多余标点 |
| `\命令[可选]{必填}`（如 `\acadblind[替代]{原文}`） | 正文对应位置 | 方括号参数可省略（取默认值）；花括号参数不可省略，不需要内容时传 `{}` |
| `\begin{环境}[标记]{标题}...\end{环境}` | 正文独立段落或浮动体 | 如 `acadstatement[blindhide]{致谢}`、`acadalgorithm[alg:1]{标题}`；标记拼错会按保守原则报错 |
| `\acadtablecolor` / `\acadrowhead` 等表格宏 | `acadenhancedtable` 内的 `tabularx` | 仅对浅底表头回归表使用；在默认 `ornament=minimal` 下自动退回纯白底三线表 |

### 2.1 版式、色板与版面结构
| 选项 | 默认值 | 可选值 | 说明 |
|---|---|---|---|
| `layout` | `academy` | `academy`、`oxford`、`minimal`、`moss`、`swiss`、`classic` | 6 套不同风格的论文版式（详见 [版式与参数说明](layouts.md)） |
| `ornament` | `auto` | `auto`、`minimal`、`refined` | `auto` 在 `classic` 下默认启用 `refined`，在其余五套版式下启用 `minimal`；`minimal` 版式不提供 `refined`（传入时发出警告并自动改用 `minimal`） |
| `palette` | `auto` | `auto`、`navy`、`pine`、`plum`、`graphite`、`ocean`、`oxblood`、`moss`、`indigo`、`cobalt`、`mono` | 10 套十六进制 sRGB 色板；`mono` 适用于黑白灰打印 |
| `linkmode` | `auto` | `auto`、`mono`、`dual`、`black` | `dual` 区分引文颜色与内部交叉引用（公式、图表、章节、定理）颜色（`academy`、`classic` 与 `swiss` 默认启用）；`black` 仅将全部超链接文字改为纯黑，保留版式装饰线颜色 |
| `corrsymbol` | `star` | `star`、`fullstar`、`hexstar`、`dagger`、`sharp` | 首页通讯作者符号（同时用于 `\thanks` 与 `\acadcorr`）：依次为放大星号 `*`、全角宋体星号 `＊`、粗六角星、剑号 `†` 与井号 `#` |
| `thmfont` | `kai` | `kai`、`song` | 定理、命题、引理、推论、假设、假说等正文默认采用楷体（`kai`，遵循 `ctexart`/`amsthm` 习惯，保留英文缩写正体）；`definition`、`example`、`remark` 与 `proof` 始终为正文宋体；传入 `thmfont=song` 可将全部定理类环境正文改为宋体 |
| `runninghead` | `auto` | `auto`、`true`、`false` | 是否显示页眉；`minimal` 默认关闭，其余版式默认开启 |
| `sectionrule` | `auto` | `auto`、`true`、`false` | 一级节标题下方是否绘制细线；`oxford`、`academy` 与 `minimal` 版式本身不设节标题下划线 |
| `coverabstract` | `true` | `true`、`false`（可简写为 `coverabstract`） | 仅对 `layout=minimal` 生效：首页作为独立封面并在主摘要后自动换页；**若稿件不含摘要，请设为 `coverabstract=false`** |

### 2.2 中文字体、西文字体与数学字体
| 选项 | 默认值 | 可选值 | 说明 |
|---|---|---|---|
| `cjkfont` | `auto` | `auto`、`yinshui`、`songhei`、`windows`、`adobe`、`fandol`、`sourcehan`、`lxgw`、`mac`、`custom` | 中文字体选项；`auto` 优先饮水字体；`songhei` 可在 Windows 与 macOS 上直接切换为传统“宋体 + 黑体 + 楷体”（不使用合成伪粗体）；`adobe` 启用本机 Adobe 中文字体（仅 XeLaTeX） |
| `kaifont` | `auto` | `auto`、`kaiti`（别名 `traditional`、`simkai`）、`stkaiti`、`adobe`、`fandol`、`yinshui` | 单独指定楷体字库（用于定理、命题、假设正文、作者单位与 `\kaishu`），可与默认的 `cjkfont=auto`（饮水宋体与黑体）搭配使用；例如加 `kaifont=kaiti` 可单独改用传统中易楷体（XeLaTeX 与 pdfLaTeX 均支持） |
| `font` | `libertinus` | `libertinus`、`erewhon`（别名 `utopia`）、`sourceserif`（别名 `sourceserifpro`）、`stix2`、`cochineal`、`minion`、`charter`、`palatino`、`times`、`custom` | 西文正文与数学公式的配套预设 |
| `textfont` | 随 `font` | 同 `font` | 单独指定西文衬线正文字体（优先级高于 `font`） |
| `sansfont` | `auto` | `auto`、`heros`、`sourcesans`、`libertinus`、`myriad`、`custom` | 单独指定西文无衬线字体 |
| `mathfont` | 随 `font` | `libertinus`、`erewhon`（`utopia`）、`sourceserif`（`sourceserifpro`）、`stix2`、`cochineal`、`minion`、`charter`、`palatino`（`newpx`）、`newtx`（`times`）、`custom` | 单独指定数学公式字体，可与西文正文字体自由搭配 |
| `cal` | `boondoxo` | `boondoxo`、`cm`、`stix`、`rsfso` | 数学花体样式（控制 `\mathcal{...}`，仅适用于 pdfLaTeX 下的 `newtxmath` 与 `newpxmath` 数学宏包） |

### 2.3 参考文献、分页、附录与投稿控制
| 选项 | 默认值 | 可选值 | 说明 |
|---|---|---|---|
| `bib` | `auto` | `auto`、`natbib`、`biblatex`、`manual`、`none` | `auto` 在未提前加载文献宏包时默认采用 `natbib`，已加载 `biblatex` 时自动配合使用；纯 LaTeX 基础模板在导言区直接写入 `bib=biblatex,bibstyle=gb7714-2015ay`（LyX 基础模板在界面菜单中预设同等配置） |
| `bibnum` | `false` | `false`、`true`（可简写为 `bibnum`） | 仅适用于 `natbib` 与 `manual` 模式（`biblatex` 下忽略并发出警告）：默认 `false` 输出作者—年份无编号悬挂列表（悬挂缩进 `2\ccwd`，即两个中文字符宽度）；设为 `true` 在左侧显示悬挂 `[1]` 序号 |
| `bibstyle` | `gb7714-2015ay` | 任意有效 `biblatex` 样式名 | 仅对 `bib=biblatex` 生效，默认国标作者—年份格式（自动开启 `natbib=true` 与 `maxcitenames=2,mincitenames=1`，同时支持 `\citep`、`\citet` 与 `\parencite`、`\textcite`） |
| `pagebreak` | `strict` | `strict`、`balanced` | `strict` 禁止单条文献跨页断开并严格限制孤寡行；若超长文献导致页尾留白过大或溢出，可改设为 `balanced`（同时放宽防孤寡行限制，将相关分页惩罚值调至 `1500`） |
| `appendixnum` | `eq` | `eq`、`all` | `eq` 仅在附录按节重置公式编号为 `(A1)`；`all` 同步将附录图表编号重置为 `表 A1`、`图 A1` |
| `anonymous` | `false` | `true`、`false`（可简写为 `anonymous`） | 切换双盲评审模式，自动隐藏作者信息、首页题注、PDF 作者属性及带有匿名隐藏标记的段落与声明 |
| `landscape` | `false` | `true`、`false`（可简写为 `landscape`） | 按需加载 `pdflscape`，启用 `acadlandscape` 90 度横向宽表与宽图环境 |
| `lyx` | `false` | `true`、`false`（可简写为 `lyx`） | 供 LyX 模板启用原生定理与文献适配；纯 LaTeX 稿件保持默认 `false` |
| `lang` | `zh` | `zh` | 中文与双语模式（纯英文 `lang=en` 留待后续版本） |

### 2.4 切换版式、换引擎与迁移旧稿影响表
在已有稿件上切换配置或迁入普通 `ctexart` 旧稿时，对照下表即可快速判断哪些内容不用动、哪些必须复核：

| 迁移或切换情形 | 可以直接保留 | 需要重新确认 |
|---|---|---|
| 同引擎切换全部 6 套版式（11 种组合） | 正文文字、公式、定理、普通表、浅底表、引文与附录均无需改动 | 切到 `minimal` 且稿件无摘要时加 `coverabstract=false`；切到 `classic`/`swiss` 后核对长标题断行 |
| XeLaTeX 切换至 pdfLaTeX（仅限 Windows） | 正文、公式、`biblatex`+Biber、`cjkfont=auto`/`songhei`/`windows`、`kaifont=kaiti` | 删除仅限 OpenType 的 `cjkfont=fandol`/`adobe`/`sourcehan`/`lxgw`；先清理旧 `.aux`/`.bcf` 辅助文件；标题粗宋体在自带字体集下会映射为黑体 |
| 纯 LaTeX 模板切换至 LyX 模板 | 同套版式选项、`\acadsetup` 元数据与 `refs.bib` | 导言区加上 `lyx`，并删去与 LyX 菜单冲突的 `bib=`；改由 LyX 菜单设置参考文献与插入件 |
| 普通 `ctexart` 旧稿接入 `acadpaper` | 正文章节、数学公式、原生三线表与参考文献条目 | 文档类补 `UTF8,fontset=none`；删除手动加载的 `geometry`、`hyperref`、`setspace`、`zhlineskip` 与重复 `\newtheorem` 声明；如用旧 `natbib`，导言区写 `bib=natbib` |

---

## 3. 题名、多作者单位角标、作者题注与学术元数据（`\acadsetup`）

### 3.1 常用字段与多作者角标一览
在导言区通过 `\acadsetup{...}` 统一配置元数据（除下方经管社科常用字段外，还支持数学、计算机与物理分类字段 `msc`、`ccs`、`pacs`）；留空或省略任意字段都会自动隐藏对应行，不留多余标点。多位作者分属不同单位时，可用 `\acadaffilmark{<序号>}` 与 `\acadcorr`（通讯作者星号）标注单位上标：

```latex
\acadsetup{
  shorttitle     = {页眉左侧短题名},
  subtitle       = {副标题（留空则不显示）},
  affiliation    = {1. 某某大学经济学院\quad 2. 某某大学管理学院\\
                    3. 某某政策研究院（北京，100871）},
  authornote     = {本文获国家自然科学基金资助，感谢匿名审稿人的宝贵意见。},
  keywords       = {政策评估；双重差分；福利分析},
  jel            = {C14, C21, H53},
  classification = {F224.0},
  documentcode   = {A},
  extrafields    = {{研究方向}{公共经济学},{收稿日期}{2026-12-01}}
}

% 正文中：\thanks 已自动附带 corrsymbol 通讯作者符号，不要与 \acadcorr 叠用；
% 仅在不写 \thanks 但仍需标注通讯作者星号时单独使用 \acadcorr。
\author{示例作者甲\acadaffilmark{1}\thanks{通讯作者，邮箱：author@example.edu。}
  \and 示例作者乙\acadaffilmark{2,3}}
```

> [!WARNING]
> **双盲投稿安全提醒**：`extrafields` 与 `\acadaddmeta` 用于填写学科分类、收稿日期等非身份字段，**在 `anonymous=true` 模式下不会隐藏**。不要将基金编号、作者邮箱或致谢写入 `extrafields`。凡涉及作者身份的信息，请统一放入 `authornote`、`\thanks` 或 `acadstatement[blindhide]`。

- **追加自定义字段**：也可在 `\acadsetup` 之外多次调用 `\acadaddmeta{标签}{内容}`（如 `\acadaddmeta{数据来源}{公开统计年鉴}`），宏包会按调用顺序排在分类字段行末尾。
- **页眉短题名处理规则**：省略 `shorttitle` 时，页眉自动采用 `\title{...}`（自动清除换行 `\\`、`\thanks`、`\footnote`、`\label` 与作者角标）。如果右侧节名单独超过页眉宽度的 88%，宏包会发出警告并隐藏右侧节名；如果左右两栏合起来仍放不下，再发出警告并隐藏左侧题名，此时设置简短的 `shorttitle` 即可。

### 3.2 区分：`\author` 里的 `\thanks{...}`、`authornote` 与 `\acadthanks{...}`
初次使用时，作者常会困惑基金资助与通讯作者信息该写在哪里。一般建议用 `\thanks{...}` 标注通讯作者及邮箱，将基金项目、共同第一作者与致谢统一写入 `authornote`（若有多位作者需要写邮箱，也可合并写入 `authornote`，或在通讯作者名后使用 `\thanks{...}`）：

| 写法 | 位置与编号表现 | 适用内容 | 双盲模式（`anonymous=true`） |
|---|---|---|---|
| `\author{张三\thanks{通讯作者，邮箱：...}\and 李四}` | 作者名右上角带通讯作者符号（`corrsymbol`，默认 `*`），对应首页底部脚注 | 标注通讯作者及其邮箱 | 自动隐藏 |
| `\acadsetup{authornote = {本文获国家自然科学基金...}}` | 首页底部无标记题注，**不占用正文圈码脚注 `①`** | 基金项目、研讨会致谢、共同第一作者说明或全体作者邮箱 | 自动隐藏 |
| 正文中单独调用 `\acadthanks{...}` | 与 `authornote` 相同，生成无编号首页题注 | 仅在需要动态插入无标记首页题注时使用 | 自动隐藏 |

### 3.3 经济学、管理学与社会科学三类典型配置
- **经济学期刊（JEL 分类号 + 中图分类号）**：配置 `jel`、`classification`、`documentcode`（完整范例见 [examples/disciplines/economics.tex](../examples/disciplines/economics.tex)）。
- **管理学期刊（中图分类号 + 文献标识码）**：配置 `classification = {F272}`、`documentcode = {A}`，配合 `appendixnum=all`（范例见 [examples/disciplines/management.tex](../examples/disciplines/management.tex)）。
- **社会科学期刊（无分类号）**：只写 `keywords`，省略 `jel`、`classification` 与 `documentcode`，摘要底部不会留下空白行（范例见 [examples/disciplines/social_science.tex](../examples/disciplines/social_science.tex)）。

---

## 4. 正文核心组件：定理、假说、算法、引用、英文摘要与附录

### 4.1 内置 9 组理论与假说环境（含短别名与无编号 `*` 变体）
纯 LaTeX 模式下可直接使用，样式随 6 套版式自动调整，无需手写 `\newtheorem`。遵循 `ctexart` 与 `amsthm` 传统习惯，**假设、定理、命题、引理、推论、假说**的内容默认使用楷体（英文缩写保持正体，可用 `thmfont=song` 改为宋体，也可用 `kaifont=kaiti` 单独切换为传统中易楷体）；**定义（`definition`）、例（`example`）、注（`remark`）与证明（`proof`）**的内容保持正文宋体：

| 中文名称 | 标准环境名 | 短别名 | 无编号变体 | 常见用途 |
|---|---|---|---|---|
| 假设 | `assumption` | — | `assumption*` | 计量识别假设（如平行趋势、严格重叠） |
| 定理 | `theorem` | `thm` | `theorem*` / `thm*` | 核心理论结果 |
| 命题 | `proposition` | `prop` | `proposition*` / `prop*` | 比较静态与理论命题 |
| 引理 | `lemma` | `lem` | `lemma*` / `lem*` | 辅助推导引理 |
| 推论 | `corollary` | `cor` | `corollary*` / `cor*` | 定理推论 |
| 定义 | `definition` | `defn` | `definition*` / `defn*` | 概念与测度定义 |
| 假说 | `hypothesis` | `hyp` | `hypothesis*` / `hyp*` | 管理学与社会科学论文中的研究假说 |
| 例 | `example` | — | `example*` | 数值或制度案例 |
| 注 | `remark` | `rem` | `remark*` / `rem*` | 补充说明与讨论 |

证明环境使用标准 `\begin{proof}...\end{proof}`。若证明以行间公式结尾，在公式末尾加上 `\qedhere` 即可让证毕符号 `□` 与公式末尾右对齐：

```latex
\begin{hypothesis}[机制假说]\label{hyp:mech}
核心企业数字化水平越高，遭遇外部供给冲击后的库存恢复周期越短。
\end{hypothesis}

\begin{proposition}[边际福利效应]\label{prop:welfare}
在\acadref{假设}{asmp:base}下，定向分配规则的期望净收益严格高于均等分配。
\end{proposition}

\begin{proof}
由条件期望法则，直接展开期望差可得
\[
  \mathbb{E}\bigl[W(\pi^*) - W(\bar{\pi})\bigr]
  = \mathbb{E}\bigl[(\pi^*(X_i) - \bar{\pi})\bigl(\tau(X_i) - c(X_i)\bigr)\bigr] > 0 \qedhere
\]
\end{proof}
```

### 4.2 可跨页多步算法（`acadalgorithm`）
语法为 `\begin{acadalgorithm}[可选标签]{必填标题} ... \end{acadalgorithm}`，每步使用 `\item`，支持自然跨页及内部嵌套 `itemize` 或 `enumerate` 子列表：

```latex
\begin{acadalgorithm}[alg:est]{交叉拟合估计步骤}
  \item \textbf{样本随机分组}：将全样本随机分为 $K = 5$ 个互不重叠的子样本。
  \item \textbf{交叉拟合得分估计}：对每个子样本依次检验以下两项条件：
    \begin{itemize}
      \item 倾向得分是否满足共同支撑条件；
      \item 缩尾处理极端权重前后的均值稳健性。
    \end{itemize}
  \item \textbf{汇总估计量}：计算样本外净收益并输出聚类标准误。
\end{acadalgorithm}
```

### 4.3 统一可点击交叉引用（`\acadref` 与 `\eqref`）
- **`\acadref{前置称谓}{标签}`**：将中文称谓、窄空格与编号合并为一整段可点击超链接，如 `\acadref{表}{tab:reg}`、`\acadref{图}{fig:event}`、`\acadref{假设}{asmp:base}`、`\acadref{算法}{alg:est}`。在 XeLaTeX 下，若链接后紧跟汉字（如 `\acadref{表}{tab:reg}报告了基准结果`），宏包会自动补足中英文间距，无需手动敲空格。
- **`\eqref{eq:obj}`**：全稿统一输出半角圆括号公式编号链接（如 `(1)`、`(A1)`、`(B1)`），点击跳转准确，兼容 `mathtools` 的 `showonlyrefs` 选项，且公式编号跨页时不会导致正文误染超链接颜色。

### 4.4 结构化英文摘要（`acadenabstract`）
语法为 `\begin{acadenabstract}[分类标签]{英文题名}{英文关键词}{分类值} ... \end{acadenabstract}`：
- 第 1 个可选参数 `[分类标签]` 默认为 `Classification`；**经济学稿件请手动传入 `[JEL Classification]`**，管理学与社会科学稿件可按需传入 `[CLC / Document Code]`、`[Subject Area]` 等。
- **第 3 个与第 4 个花括号参数均不可省略**；若不需要英文关键词或分类行，**传入空花括号 `{}`** 即可自动隐藏整行：

```latex
% 经济学带 JEL 分类号：
\begin{acadenabstract}[JEL Classification]{Public Expenditure Targeting and Welfare Gains}{Policy Evaluation; DID}{C14, H53}
This paper evaluates the welfare gains of targeted public expenditure...
\end{acadenabstract}

% 社会科学不显示分类行（末参数传 {}）：
\begin{acadenabstract}{Local Institutional Coordination in Public Service Delivery}{Local Governance; Mixed Methods}{}
This study examines cross-departmental coordination mechanisms...
\end{acadenabstract}
```

### 4.5 附录命令（`\acadappendix`）
- 在正文与参考文献之后调用 `\acadappendix`（与标准 `\appendix` 相比，`\acadappendix` 会自动另起一页并按当前设置重置附录编号），随后书写编号节 `\section{补充推导}`：
  - 默认 `appendixnum=eq`：附录公式编号重置为 `(A1)`、`(B1)`，超链接目标与正文公式相互独立。
  - 若需要附录图表也按节编号为 `表 A1`、`图 A1`，在导言区加上 `appendixnum=all`（正文若也需按节编为 `表 1.1`、`图 1.1`，可在导言区调用 `\acadNumberFloatsBySection`）。
- **注意事项**：第一，全文只能调用一次 `\acadappendix`（或 `\appendix`），重复调用会报错以防编号被意外清空；第二，进入附录后请直接从编号 `\section{...}` 开始，不要在首个 `\section` 之前先用 `\section*` 放置公式或图表，否则宏包会发出警告，提示附录节编号字母尚未生成。

---

## 5. 参考文献四种模式说明

除默认自动识别的 `bib=auto` 外，宏包提供以下四种常用参考文献模式：

| 模式 | 导言区写法 | 适用场景 | 文献工具 |
|---|---|---|---|
| **A. 国标 `biblatex`（基础模板默认）** | `bib=biblatex,bibstyle=gb7714-2015ay` | 推荐：中英文混排国标 GB/T 7714-2015 作者—年份无序号，两位中文作者排为“陈致远和周文博”，三位英文作者排为“Miller et al.”，兼容 `\citep` 与 `\citet` | `biber` |
| **B. 传统 `natbib` + BibTeX** | 省略 `bib`，或直接写 `bib=natbib`（默认 `bibnum=false`；需要 `[1]` 序号则加 `bibnum=true`） | 习惯 BibTeX 的作者；中英文混排推荐搭配 `\bibliographystyle{gbt7714-author-year}` | `bibtex` |
| **C. 手动编写参考文献** | `bib=manual`（默认 `bibnum=false` 悬挂缩进；需要 `[1]` 序号可加 `bibnum=true`） | 短评、政策报告或不使用 `.bib` 数据库的稿件 | 不需要 |
| **D. 自行管理** | `bib=none` | 作者自行加载定制文献宏包 | 视自配宏包而定 |

### 三种常用写法示例

```latex
% ---------- 模式 A（基础模板默认）：国标 biblatex + Biber ----------
\usepackage[layout=academy,bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
\addbibresource{refs.bib}
% 正文引用：\citet{lin2020} / \textcite{lin2020} 发现……；已有研究指出……\citep{smith2021,chen2022a}。
% 文末插入（自动沿用当前版式节标题样式与 2\ccwd 悬挂缩进）：
\printbibliography
% 如需自定义标题，可写 \printbibliography[title={主要参考文献}]

% ---------- 模式 B：natbib + BibTeX（默认无 [1] 序号；要序号加 bibnum=true） ----------
\usepackage[layout=academy,bib=natbib,bibnum=false]{acadpaper}
% 正文引用：\citet{lin2020} 发现……；已有研究指出……\citep{smith2021,chen2022a}。
% 文末插入（中英文推荐 gbt7714-author-year，纯英文可用 plainnat）：
\bibliographystyle{gbt7714-author-year}
\bibliography{refs}

% ---------- 模式 C：手动编写参考文献（默认无序号 2\ccwd 悬挂；加 bibnum=true 显示 [1]） ----------
\usepackage[layout=academy,bib=manual]{acadpaper}
% 文末插入：
\begin{acadbiblist}
  \item 林启明（2020）：《多层级公共项目评估中的异质性识别与规则设计》，《统计与决策研究》，36(4)，18–35。
  \item Smith, A., and M. Rivera (2021), Reproducible Decision Rules, \textit{Journal of Applied Quantitative Methods}, 48(3), 215--248.
\end{acadbiblist}
```

> **提示**：若个别文献条目极长导致跨页留白过大，在导言区加入 `pagebreak=balanced` 即可允许超长条目跨页断开并适度放宽孤寡行限制；默认 `pagebreak=strict` 保证单条文献内部不断页。

---

## 6. 实证回归表、Stata/R 导出脚本、`longtable` 与 `acadfig-stata` 插图

本节完整代码均可对照仓库实证示例 [examples/disciplines/empirical_workflow.tex](../examples/disciplines/empirical_workflow.tex) 与 [examples/tables/empirical_reg_sample.tex](../examples/tables/empirical_reg_sample.tex)。

### 6.1 普通白底三线表与修饰版浅底表头表格（默认 9.4 pt 表格字号）
- **三种表格写法速选**：

| 表格类型 | 推荐写法 | 适用情形 |
|---|---|---|
| 普通白底三线表 | 在 `table` 内直接写 `tabular` / `tabularx` | 绝大多数白底三线表，表注自动按表格宽度对齐 |
| 修饰版浅底表头表格 | 用 `acadenhancedtable` 包裹含 `\acadrowhead` 的 `tabularx` | 修饰版（`ornament=refined`）下显示浅底表头；在默认简约版（`ornament=minimal`）下会自动退回纯白底三线表，切换版式无需改表格代码 |
| 独立窄表环境 | 用 `acadtablebox` 包裹普通白底 `tabular` 与表注（详见第 6.4 节） | 在浮动体外部排版窄表，或将窄表与多条表注组合在一起 |

- **学术表格默认字号**：所有 `table`、`table*` 与 `longtable` 默认采用 `9.4pt / 12.6pt` 字号与等宽对齐数字（`\acadtblnum`），避免 6–8 列回归表超出版心宽度；表内局部使用 `\small` 或 `\footnotesize` 时仍正常生效。如需全局调整，可在导言区调用 `\acadtablesize{\fontsize{9.0pt}{12.0pt}\selectfont}`。
- **普通三线表**：直接书写标准 `tabular` 或 `tabularx`，始终保持纯白底色与纯黑三线。即便紧跟在浅底表头表格之后，宏包也会自动复原黑色线条，避免浅灰或强调色影响后续普通表格边框。
- **修饰版浅底表头表格（`acadenhancedtable`）**：将 `tabularx` 放入 `acadenhancedtable` 环境，表内依次使用 `\acadtablecolor`、`\acadrowhead`、`\acadmidrule`、`\acadsubrule`（浅灰次级分隔线）与 `\acadbottomrule`。在 `ornament=minimal` 下，这些命令会自动呈纯白底三线表，因此只需写一次表格即可适配全部 11 种版式组合：
  ```latex
  \begin{table}[!htbp]
    \centering
    \caption{分样本均值比较}\label{tab:simple_enh}
    \begin{acadenhancedtable}
      \begin{tabularx}{\linewidth}{Xccc}
        \acadtablecolor\toprule\acadrowhead
        \bfseries 变量名 & \bfseries 全样本 & \bfseries 处理组 & \bfseries 对照组 \\
        \acadmidrule
        结果变量 $Y_{it}$ & 1.245 & 1.402 & 1.136 \\
        \acadbottomrule
      \end{tabularx}
    \end{acadenhancedtable}
    \acadtablenote{在 \texttt{ornament=refined} 下表头自动带浅色底纹；在 \texttt{ornament=minimal} 下自动保持纯白底色。}
  \end{table}
  ```
  - **排版细节**：使用 `\acadrowhead` 时，列格式首尾**不要写 `@{}`**，否则浅色底纹与三线左右无法齐平；**不要**将 `acadenhancedtable` 嵌套在 `acadtablebox` 内部（通栏浅底表头表格直接使用浮动体自带的自动对齐表注即可）。
  - **定性表与变量定义表**：在表格环境内部调用 `\acadtblkai`（使表格内容呈楷体），再将表头单独设为 `\songti\bfseries`（粗宋体），便于区分定性说明与定量数值表。

### 6.2 多面板回归表、`siunitx` 对齐与 Stata/R 导出脚本
在导言区按需加入 `\usepackage{siunitx}`（不加载时不增加编译负担），宏包会自动配置小数点、圆括号标准误 `(0.062)`、方括号 `[t 值]` / `[p 值]` 与星号 `***` 对齐（默认 `table-format={(}-1.3{)***}`，表示小数点前 1 位、小数点后 3 位，并预留负号、括号与三星显著性星号的位置）。若某列系数达到两位数，可对该列局部写 `S[table-format={(}-2.3{)***}]`；导入 Stata `esttab` 片段时，建议顺手加上 `\providecommand{\sym}[1]{#1}` 以兼容其输出的显著性星号命令。如需关闭宏包自带的 `siunitx` 自动配置，请在 `\usepackage{acadpaper}` **之后**、`\usepackage{siunitx}` **之前**调用 `\acadDisableSiunitxHook`（若先加载了 `siunitx` 再加载 `acadpaper`，直接在其后调用 `\sisetup{...}` 覆盖即可）。

**第 1 步：由统计软件直接导出纯表格主体 `.tex` 片段**（例如 `tables/reg_main.tex`）：

- **Stata `esttab` 完整脚本（含单面板与多面板 `append`）**：
  ```stata
  * 导言区需配：\usepackage{siunitx} 与 \providecommand{\sym}[1]{#1}
  * 运行 esttab 前，需先为每个存储的模型写入自定义局部标量（例如：estadd local fe "是"）
  * Panel A（新建文件）：
  esttab m1 m2 m3 using "tables/reg_main.tex", replace ///
      booktabs fragment nomtitles nonumbers collabels(none) ///
      b(3) se(3) star(* 0.10 ** 0.05 *** 0.01) nogaps ///
      substitute(\sym{*} * \sym{**} ** \sym{***} ***) ///
      prehead("\begin{tabularx}{\linewidth}{>{\raggedright\arraybackslash}X S S S}" ///
              "\acadtablecolor\toprule\acadrowhead" ///
              "\bfseries 被解释变量 / 回归项 & {\bfseries (1) 全样本} & {\bfseries (2) 高分组} & {\bfseries (3) 低分组} \\" ///
              "\acadmidrule" ///
              "\acadpanelhead{4}{Panel A：基准双重差分估计}") ///
      stats(fe N, fmt(%s %9.0fc) labels("个体与年份固定效应" "观测样本量") ///
            layout("{@}" "{@}")) ///
      postfoot("")

  * Panel B（追加至同一文件末尾并闭合）：
  esttab m4 m5 m6 using "tables/reg_main.tex", append ///
      booktabs fragment nomtitles nonumbers collabels(none) ///
      b(3) se(3) star(* 0.10 ** 0.05 *** 0.01) nogaps ///
      substitute(\sym{*} * \sym{**} ** \sym{***} ***) ///
      prehead("\acadpanel{4}{Panel B：加入行业 $\times$ 年份交互固定效应}") ///
      stats(N, fmt(%9.0fc) labels("观测样本量") layout("{@}")) ///
      postfoot("\acadbottomrule\end{tabularx}")
  ```

- **R `modelsummary`（`kableExtra` + `booktabs` 后端）完整脚本**：
  ```r
  library(modelsummary)
  options(modelsummary_factory_latex = "kableExtra")

  modelsummary(
    list("(1) 全样本" = m1, "(2) 高分组" = m2, "(3) 低分组" = m3),
    output   = "tables/reg_r.tex",
    fmt      = 3,
    stars    = c("*" = 0.10, "**" = 0.05, "***" = 0.01),
    gof_map  = c("nobs", "r.squared"),
    align    = "lSSS",
    escape   = FALSE,
    booktabs = TRUE
  )
  # 提示：1) modelsummary v2 默认的 tinytable/tabularray 输出 \begin{tblr}，
  #          与 acadenhancedtable 不兼容，请保持使用 kableExtra 后端；
  #       2) 上述 reg_r.tex 为标准白底 booktabs 表格（不含 \acadrowhead），
  #          正文直接 \input{tables/reg_r} 放入 table 浮动体即可，无需套用 acadenhancedtable。
  ```

**第 2 步：在论文正文中用 `\input` 引入，配上双语表题与表注**（以下以含 `\acadrowhead` 的 `tables/reg_main.tex` 为例；引入纯白底 `tables/reg_r.tex` 时去掉外层 `acadenhancedtable` 即可）：
```latex
\begin{table}[!htbp]
  \centering
  \caption{基准双重差分与交互固定效应分面板回归结果}
  \acadbien{Baseline DID and Interactive Fixed-Effects Panel Regressions}
  \label{tab:emp_main}
  \begin{acadenhancedtable}
    \input{tables/reg_main}
  \end{acadenhancedtable}
  \acadtablenote{括号内为个体层面聚类标准误；***、**、* 分别表示在 1\%、5\%、10\% 水平上显著。}
\end{table}
```

### 6.3 跨页长表（`longtable`）与续表标题
附录大表或长篇描述性统计表需要跨页时，在导言区加载 `\usepackage{longtable}`，并用宏包提供的 `\acadlongtablecontcaption{总列数}{续表中文标题}` 生成与当前版式一致的续表标题：

```latex
% 导言区需加：\usepackage{longtable}
\begin{longtable}{lccc}
  \caption{分行业样本分布与描述性统计}\label{tab:ind_dist} \\
  \toprule
  \bfseries 行业门类 & \bfseries 样本量 & \bfseries 均值 & \bfseries 标准差 \\
  \midrule
  \endfirsthead
  \acadlongtablecontcaption{4}{分行业样本分布与描述性统计}
  \toprule
  \bfseries 行业门类 & \bfseries 样本量 & \bfseries 均值 & \bfseries 标准差 \\
  \midrule
  \endhead
  \midrule
  \multicolumn{4}{r}{\footnotesize（续下页）} \\
  \endfoot
  \bottomrule
  \endlastfoot
  制造业 & 2,410 & 1.312 & 0.498 \\
  % ... 其余行 ...
\end{longtable}
```

### 6.4 表注与图注自动宽度对齐、字色调整与 `acadtablebox` / `acadfigurebox`
- **按图表宽度与水平位置自动对齐**：在 `table`、`table*`、`figure` 与 `figure*` 浮动体内，表格居中或左右对齐由浮动体自身的 `\centering`、`\raggedright`、`\raggedleft`（或 LyX 对齐设置）决定。宏包会自动测量单张表格（支持 `tabular`、`tabular*`、`tabularx`、`tabulary`）与单幅插图（支持 `\includegraphics`、`\fbox`、`\fcolorbox`、`tikzpicture`）的实际宽度和水平位置，使 `\acadtablenote` 与 `\acadfignote` 自动与图表左右边缘对齐。如果同一 `table` 内并列多张子表，或多个 `subfigure` 并排，注记宽度会自动恢复为通栏宽度（`\linewidth`）。若对插图使用了 `\resizebox` 或 `\scalebox`，将其放入 `\begin{acadfigurebox}...\end{acadfigurebox}` 即可准确获取缩放后的宽度；也可在注记前调用 `\acadnotewidth{0.85\linewidth}` 手动指定宽度。
- **深灰色注记文字**：表注与图注默认采用深灰色（`oxford` 与 `moss` 为 `#3D3D3D`，`minimal` 为 `#3B3B3B`，`academy`、`classic` 与 `swiss` 随色板采用配套深灰色 `acadnote`），黑白打印清晰，同时与纯黑表格数字形成层次区分。若目标期刊要求纯黑表注，在导言区加一行 `\acadSetNoteColor{black}` 即可将“注：”前缀与注记正文在全部 6 套版式下统一切换为纯黑。
- **独立窄表环境 `acadtablebox`**：若在浮动体外部排版窄表，或希望把普通白底窄表与多条表注组合在一起，可使用 `acadtablebox`（无需加载 `threeparttable`）：

```latex
\begin{table}[!htbp]
  \centering
  \caption{核心变量描述性统计}\label{tab:desc}
  \begin{acadtablebox}
    \begin{tabular}{lcc}
      \toprule
      \bfseries 核心变量 & \bfseries 样本均值 & \bfseries 标准差 \\
      \midrule
      结果变量 $Y_{it}$ & 1.245 & 0.512 \\
      处理指标 $D_{it}$ & 0.410 & 0.492 \\
      \bottomrule
    \end{tabular}
    \acadtablenote{样本区间为 2016–2020 年，观测数 $N = 6{,}000$。}
    \acadtablenote[数据来源]{作者基于公开面板数据整理计算。}
  \end{acadtablebox}
\end{table}
```

### 6.5 双语图表标题与 `acadfig-stata` 多面板实证图
- **不依赖外部宏包的双语英文标题 `\acadbien`（别名 `\acadbicaption`）**：紧接 `\caption{中文标题}` 后书写 `\acadbien{English Title}`，宏包会自动识别 `Table N` 或 `Figure N` 并匹配当前版式（如 `swiss` 自动加竖线 `|`）。也可通过可选参数自定义英文编号，如 `\acadbien[Table A1]{Robustness Checks}`。
- **配合 `subcaption` 嵌入 `acadfig-stata` 插图**：在导言区按需加入 `\usepackage{subcaption}`，子图标签 `(a)`、`(b)` 会自动适配当前版式的字号与字体。同属 `AcadPub Suite` 的配套工具 **`acadfig-stata`** 导出的矢量 PDF 或 450 DPI PNG 可直接插入：

```latex
% 导言区需加：\usepackage{subcaption}
\begin{figure}[!htbp]
  \centering
  \begin{subfigure}[b]{0.48\textwidth}
    \centering
    \includegraphics[width=\linewidth]{figures/event_study.pdf}
    \caption{事前平行趋势与动态效应}\label{fig:event_a}
  \end{subfigure}
  \hfill
  \begin{subfigure}[b]{0.48\textwidth}
    \centering
    \includegraphics[width=\linewidth]{figures/placebo_dist.pdf}
    \caption{500 次安慰剂置换分布}\label{fig:event_b}
  \end{subfigure}
  \caption{动态处理效应与安慰剂检验对比}
  \acadbien{Dynamic Treatment Effects and Placebo Permutation Tests}
  \label{fig:event_all}
  \acadfignote{图形由 Stata \texttt{acadfig-stata} 主题导出，误差棒为 95\% 置信区间。}
\end{figure}
```

- **可选外部 `bicaption` 适配**：若期刊要求使用 `bicaption` 宏包生成双语目录条目，在导言区加入 `\usepackage{bicaption}\captionsetup[table][bi-second]{name=Table}` 即可与 `acadpaper` 配合，不会覆盖中文主标题样式。

---

## 7. 双盲评审、横向宽表、要点框与文末声明

### 7.1 双盲评审模式（`anonymous=true`）
投稿送审前，只需在导言区将 `anonymous=false` 改为 `anonymous=true`（或直接写 `anonymous`）并重新编译，即可生成双盲审稿版本：
- **自动隐藏项目**：作者姓名、单位（`affiliation`）、`\thanks`、首页无标记题注（`authornote` 与 `\acadthanks`），以及 PDF 文件属性中的 `pdfauthor`、`pdfcreator` 与 `pdfsubject`（即使开启 `pdfusetitle` 或在导言区后面追加 `\hypersetup{pdfauthor=...}`，宏包也会将其自动清空，仅保留不含作者信息的论文题名 `pdftitle`）。
- **正文与书签行内匿名替换（`\acadblind`）**：语法为 `\acadblind[可选替代文字]{公开文字}`，默认替代文字为 `【匿名隐去】`；置于 `\section` 或 `\caption` 中时，PDF 书签同样自动输出替代文字。注意 `\acadblind` 与 `acadnonblind` 都会将内容作为宏参数读取，**内部均不能直接写 `\verb`**，等宽代码请改用 `\texttt{...}` 或 `\detokenize{...}`。
- **整段非盲审内容（`acadnonblind`）**：用于放置仅在定稿版本中显示的作者简介或致谢段落。
- **可随双盲模式隐藏的文末声明（`acadstatement[blindhide]{标题}`）**：带 `[blindhide]` 标记的声明块（不区分大小写）会在双盲模式下整块隐藏。若标记拼写有误（例如误写为 `[blind-hide]`），或导言区的 `anonymous` 选项值拼写错误（例如误写为 `anonymous=yes`）、互相冲突，宏包都会按保守原则**先隐藏涉及作者身份的内容，再报错中止编译**；**不要将编译报错时生成的残余 PDF 直接送审**。不带该标记的声明块（如数据与代码可获取性、利益冲突声明）则在双盲审稿版本中正常保留。

> [!IMPORTANT]
> **送审前人工核对清单**：宏包只能自动清理自身管理的文档属性以及带有隐藏标记的段落与声明，无法识别外部插图中的水印或文件路径、正文中未用 `\acadblind` 标记的自引机构名，或其他宏包写入的自定义属性。送审前请务必通读 PDF 正文、展开 PDF 书签栏并查看 PDF 阅读器的“文档属性”。

```latex
% 正文行内自引匿名替换：
在延续\acadblind[【匿名文献，2025】]{作者前期方法研究（2025）}的基础上，本文进一步检验了……

% 整段仅非盲审版本显示：
\begin{acadnonblind}
本稿初版曾于某某大学双周研讨会宣读，感谢与会学者评议。
\end{acadnonblind}

% 文末标准声明：
\begin{acadstatement}[blindhide]{致谢与资助声明}
本文获某某基金项目资助，感谢匿名审稿专家的细致建议。
\end{acadstatement}

\begin{acadstatement}{数据与代码可获取性}
本文全部实证分析代码与图形复现脚本将在录用定稿后按期刊要求公开。
\end{acadstatement}
```

### 7.2 横向宽表与宽图（`landscape=true` 与 `acadlandscape`）
当稳健性检验表包含 7–10 列时，在导言区已有的 `\usepackage[...]{acadpaper}` 选项中加上 `landscape=true`，正文将图表浮动体放入 `acadlandscape` 环境即可（浮动体位置建议选 **`[p]`**，使宽表在横向页上垂直居中）。该页会自动将 PDF 旋转 90 度以便横屏阅读，隐藏纵向页眉并在横向页面底边居中排印页码（方向与宽表一致），退出环境后自动恢复纵向版式与页眉。

```latex
% 导言区（在原有选项中补入 landscape=true）：
\usepackage[layout=oxford,ornament=refined,landscape=true,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}

% 正文：
\begin{acadlandscape}
\begin{table}[p]
  \centering
  \caption{七组稳健性检验汇总（横向宽表）}\label{tab:wide}
  % ... tabularx 宽表 ...
  \acadtablenote{括号内为聚类标准误。}
\end{table}
\end{acadlandscape}
```

### 7.3 要点框（`acadcallout`）
用于提炼核心研究发现、政策含义或识别边界，支持多段落与跨页，样式随当前版式自动切换为左侧细线或浅色底纹（`minimal` 版式采用对称缩进与左侧浅灰细线）：

```latex
\begin{acadcallout}{核心实证发现}
控制行业与年份交互固定效应后，政策处理效应稳定在 0.289（$p < 0.01$）。

进一步分样本检验表明，该效应主要由高数字化水平企业驱动。
\end{acadcallout}
```

---

## 8. 常见报错与排查速查表

### 8.1 按四步排查报错与查看本机环境
遇到报错或排版异常时，先按执行顺序判断问题出在哪一步，再查下方速查表，比盲目改导言区快得多：

1. **第 1 步（找不到宏包或模板文件）**：日志提示 `File 'acadpaper.sty' not found` 或缺 `refs.bib`。先确认未误点仓库 `Code → Download ZIP`，并检查 `.tex` 同目录是否有全部 15 个 `.sty` 文件（或已装至 `TEXMFHOME`）。
2. **第 2 步（编辑器与编译顺序不对）**：编译未报宏包错，但引文变成粗体键名、页眉停在旧章节或参考文献为空。核对编辑器是否设为 `XeLaTeX` + `Biber`（而非 `pdfLaTeX` 或 `BibTeX`），并确认已完整编译多轮。
3. **第 3 步（编译中断报错）**：直接查看 `.log` 里**第一条** `!` 开头报错（后续报错常由第一条连锁引起），按第 8.2 节逐条对照。
4. **第 4 步（编出了 PDF，但版面、字体或双盲不对）**：先查导言区是否混入了 `setspace`/`zhlineskip`，再查是否发生字体替代，最后对照第 8.3 节逐项复核成品。

可在终端运行以下三条检查命令，快速核对本机 TeX 版本与实际读入的宏包路径（`kpsewhich -all` 可发现是否同时存在新旧两份同名 `.sty`）：
```bash
xelatex --version
kpsewhich -var-value=TEXMFHOME
kpsewhich -all acadpaper.sty
```

### 8.2 常见报错与排查明细

| 报错或异常现象 | 原因 | 解决方法 |
|---|---|---|
| `File 'acadpaper.sty' not found` | 误下载了仓库 `Code → Download ZIP`，或移动 `.tex` 文件时未一并复制 15 个 `.sty` 文件，或 TDS 解压后未刷新目录索引 | 从 Releases 下载独立模板包并在压缩包根目录编译；若移动 `.tex`，把 15 个 `acadpaper*.sty` 一并复制；若使用 TDS 安装，确认路径为 `TEXMFHOME/tex/latex/acadpaper/` 并运行 `mktexlsr` |
| `Undefined control sequence \addbibresource` | 改写导言区 `\usepackage[...]{acadpaper}` 时漏掉了 `bib=biblatex,bibstyle=gb7714-2015ay`，宏包按默认 `bib=auto` 加载了 `natbib` | 在 `\usepackage[...]{acadpaper}` 中补回 `bib=biblatex,bibstyle=gb7714-2015ay`（若改用 `natbib`，则删去 `\addbibresource` 改写 `\bibliography{refs}`） |
| `LaTeX2e` 版本不足报错 | 本机 TeX 发行版早于 2022 年 | 升级至 TeX Live 2022 及以上（推荐最新 TeX Live） |
| `Unsupported document class` | 未使用 `ctexart` | 改为 `\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}` |
| `cjkfont=fandol` / `adobe` / `sourcehan` / `lxgw` 在 pdfLaTeX 下报错 | pdfLaTeX 直接生成 PDF 不支持 OpenType 字体集 | 改用 `XeLaTeX` 编译，或在 pdfLaTeX 下改用 `cjkfont=auto` / `songhei` / `windows` |
| `Minimal cover page was never closed` | 使用 `layout=minimal` 且稿件没有 `\begin{abstract}` | 在导言区选项中加上 `coverabstract=false` |
| `ACAD-APPENDIX-REENTRY` | 文中调用了两次 `\appendix` 或 `\acadappendix` | 保留第一处即可，删除多余的附录命令 |
| `Environment 'acadlandscape' requires package 'pdflscape'` | 使用了 `acadlandscape` 但未启用横向页面支持 | 在导言区宏包选项中加入 `landscape=true` |
| `Running header left title exceeds available width` | 未设 `shorttitle` 且主标题过长，宏包自动隐藏左侧页眉以防重叠 | 在 `\acadsetup{shorttitle={简短页眉题名}}` 中设置 15 字以内的短题名 |
| 正文页眉章节定位或 `[1]` 文献对齐在首次编译后不准 | 单次编译尚未写入 `.aux` 位置坐标与文献总数 | 按第 1.4 节连续编译至少两次（或直接运行 `latexmk -xelatex`） |
| `siunitx` 表格里中文或表头报数字解析错 | `S` 列默认按数字解析单元格 | 将 `S` 列里的非数字内容（表头、`{是}`、`{6,000}`）用花括号 `{...}` 括起来；数值达到两位数的列局部写 `S[table-format={(}-2.3{)***}]` |
| 引用显示为粗体键名或参考文献为空 | 使用了国标 `biblatex` 模板却运行了 `bibtex` 而非 `biber` | 改用 `latexmk -xelatex`，或按顺序执行 `xelatex -> biber -> xelatex -> xelatex` |
| `Unknown acadstatement flag '...'` | 盲审隐藏标记拼写有误（如误写 `blind-hide`） | 改为精确拼写 `\begin{acadstatement}[blindhide]{...}` |
| 脚注或公式行距被外部宏包破坏 | 额外手动加载了 `setspace` 或 `zhlineskip` | 删除 `setspace` 与 `zhlineskip`；`acadpaper` 已分别管理四类行距，如需微调请用 [版式与参数说明](layouts.md#四类行距独立控制与微调命令) 中的 `\acadSetBodySpread` 与 `\acadSetMathSpread` 等命令 |

### 8.3 投稿与发给合作者前核对清单
定稿投稿或将源文件发给合作者前，建议按以下六条快速过一遍：
1. **清理模板占位字样**：全文搜索 `示例`、`某某`、`author@example`、`TODO` 等占位词，确保无残留。
2. **核查双盲稿件**（若开启 `anonymous=true`）：从头翻看 PDF 正文与外部插图，展开 PDF 书签栏，并打开阅读器“文档属性”确认无作者、单位或自定义属性残留。
3. **核查编译日志收敛**：搜索 `.log` 中的 `Overfull \hbox`、`Warning` 与 `undefined`，确认宽表、长标题与页眉未超界，且所有交叉引用与参考文献均无 `[?]`。
4. **核查字体与灰度打印**：用阅读器属性或 `pdffonts main.pdf` 检查中英文字体是否完整嵌入且无发虚伪粗体；黑白打印投稿时可临时设 `palette=mono` 预览灰度效果。
5. **核对正文与图表数值一致**：改过外部 `esttab`/`modelsummary` 回归表或模拟数据后，确认正文文字、摘要、要点框与插图中的数字已全部同步。
6. **打包发给合作者**：若合作者电脑未做全局 TDS 安装，发送源码文件夹时请一并带上主 `.tex`、`refs.bib`、外部表格/图形子目录以及同版本的全部 15 个 `acadpaper*.sty` 文件。

---

## 9. 常用命令速查表

| 类别 | 命令 / 环境 | 简要用途 |
|---|---|---|
| 元数据与作者 | `\acadsetup{...}` / `\acadaddmeta{标签}{内容}` / `\acadthanks{...}` | 统一配置短题名、单位、题注、关键词、JEL 分类号、中图分类号、自定义字段与无编号首页题注 |
| 多作者上标 | `\acadaffilmark{1}` / `\acadcorr` | 在 `\author{...}` 中标注单位角标与通讯作者星号 |
| 交叉引用 | `\acadref{表}{tab:1}` / `\eqref{eq:1}` | 整段可点击中文称谓引用 / 统一半角公式编号 `(1)` |
| 理论与算法 | `assumption` / `theorem` / `proposition` / `hypothesis` / `proof` / `acadalgorithm` | 9 组内置编号与 `*` 无编号环境，以及可跨页多步算法框 |
| 英文摘要 | `\begin{acadenabstract}[分类标签]{英文题名}{关键词}{分类值}` | 结构化英文摘要；第 3、4 个参数传 `{}` 时自动隐藏对应行 |
| 回归表与注记 | `acadenhancedtable` / `\acadpanelhead` / `\acadpanel` / `\acadtblkai` / `\acadtablenote` / `\acadfignote` | 修饰版浅底表头表格、多面板标题行、楷体定性表格、自动按图表宽度对齐的深灰色表注与图注 |
| 双语标题与长表 | `\acadbien{English}`（`\acadbicaption`）/ `\acadlongtablecontcaption{总列数}{续表标题}` | 不依赖外部宏包的双语英文标题 / `longtable` 续表标题 |
| 缩放图与窄表环境 | `acadfigurebox` / `acadtablebox` / `\acadnotewidth{宽度}` / `\acadSetNoteColor{颜色}` | 获取 `\resizebox` 缩放后的宽度、独立窄表环境，以及注记宽度与颜色调整 |
| 双盲、横向页与文末声明 | `\acadblind[替代文字]{原文}` / `acadnonblind` / `acadlandscape` / `acadstatement[blindhide]{标题}` / `acadcallout{标题}` | 行内与整段匿名替换、90 度横向宽表页面、文末声明与要点框 |
| 版面微调 | `\acadSetBodySpread{1.5}` / `\acadtablesize{...}` / `\acadNumberFloatsBySection` / `\acadappendix` | 调整正文行距倍率、全局表格字号、正文图表按节编号与附录命令（防止重复调用） |

### 进阶查阅：15 个 `.sty` 模块职责索引
如需核查某项默认行为或做深度定制，可直接在 `tex/latex/acadpaper/` 下定位对应源码文件：

| 想核查的行为 | 对应模块文件 |
|---|---|
| 入口选项解析、互斥检查、双盲异常保护与版本号 | `acadpaper.sty` |
| 四类行距独立控制、圈码脚注、页眉位置判定、附录防重入 | `acadpaper-core.sty` |
| 10 套 sRGB 色板定义、`linkmode` 与 `palette=mono` 灰度切换 | `acadpaper-palette.sty` |
| 10 套 `cjkfont`、独立 `kaifont`、`thmfont` 与西文/数学字体 | `acadpaper-fonts.sty` |
| `\acadsetup` 元数据、通讯作者符号 `corrsymbol` 与 PDF 属性清理 | `acadpaper-meta.sty` |
| 四种参考文献模式、`gb7714-2015ay` 与 `pagebreak` 断页控制 | `acadpaper-bib.sty` |
| 定理/算法/英文摘要、回归表与注记测宽、`\acadblind`、横向页与要点框 | `acadpaper-components.sty`、`acadpaper-lang.sty` |
| LyX 原生定理与文献桥接 / 6 套版式几何与装饰细节 | `acadpaper-lyx.sty`、`acadpaper-layout-<版式名>.sty`（共 6 个） |
