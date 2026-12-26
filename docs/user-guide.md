# `acadpaper` LaTeX 完整使用与实证写作指南

本指南面向**经济学、管理学与社会科学**论文作者，覆盖从环境准备、导言区配置、正文撰写、参考文献、实证回归表与 `acadfig-stata` 组图，到一键双盲投稿与常见报错排障的全流程。所有代码片段均可直接复制使用。

- **LyX 用户**：请直接阅读 [LyX 使用与增强模块实战指南](lyx-guide.md)。
- **五套版式视觉对照与色板参数**：见 [版式图鉴与排版参数手册](layouts.md)。
- **三轨字体配方与混搭**：见 [字体配方与双引擎配置手册](fonts.md)。

---

## 目录

0. [五种典型投稿场景一键抄录配方](#0-五种典型投稿场景一键抄录配方)
1. [环境要求、安装方式、Overleaf 与编译命令](#1-环境要求安装方式overleaf-与编译命令)
2. [导言区全量选项速查表（22 项）](#2-导言区全量选项速查表22-项)
3. [题名、多作者单位角标、作者题注与学术元数据（`\acadsetup`）](#3-题名多作者单位角标作者题注与学术元数据acadsetup)
4. [正文核心组件：定理、假说、算法、引用、英文摘要与附录](#4-正文核心组件定理假说算法引用英文摘要与附录)
5. [参考文献四种模式指南](#5-参考文献四种模式指南)
6. [实证回归表、Stata/R 脚本、`longtable` 与 `acadfig-stata` 组图实战](#6-实证回归表statar-脚本longtable-与-acadfig-stata-组图实战)
7. [一键双盲评审、横排宽表、要点框与文末声明](#7-一键双盲评审横排宽表要点框与文末声明)
8. [常见报错与排障速查表](#8-常见报错与排障速查表)
9. [一页常用命令速查表](#9-一页常用命令速查表)

---

## 0. 五种典型投稿场景一键抄录配方

```latex
% 配方 1：国内主流经管/社科期刊（国标作者—年份无序号，推荐默认）
\usepackage[layout=oxford,ornament=minimal,cjkfont=auto,font=libertinus,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
\addbibresource{refs.bib}

% 配方 2：经典藏青结构 + 引文/公式双色链接 + 节下细线
\usepackage[layout=classic,ornament=refined,cjkfont=auto,font=libertinus,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
\addbibresource{refs.bib}

% 配方 3：工作论文独立封面传阅（宽畅无页眉）
\usepackage[layout=minimal,coverabstract=true,cjkfont=auto,font=libertinus,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
\addbibresource{refs.bib}

% 配方 4：任意版式一键生成双盲送审稿（只需加 anonymous=true）
\usepackage[layout=oxford,ornament=minimal,anonymous=true,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}

% 配方 5：实证宽表 + 90° 横排页 + acadfig-stata 多面板子图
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
- **TeX 发行版**：TeX Live 2022 及以上（要求 `LaTeX2e >= 2022-06-01`），推荐使用最新 TeX Live。可在终端运行 `xelatex --version` 检查版本。
- **编译引擎**：同时支持 **XeLaTeX（全平台首选，支持真实粗宋与丰富开源/系统字体）** 与 **pdfLaTeX（仅限 Windows 本机直出 PDF）**。
- **文档类**：须使用 `ctexart`，并在文档类选项中写入 `UTF8,fontset=none`，把中文字体交由 `acadpaper` 统一管理：

```latex
\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}
\usepackage[layout=oxford,ornament=auto,cjkfont=auto,font=libertinus,bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
```

### 1.2 五份发行压缩包怎么选
| 你的使用方式 | 推荐下载 | 平台适用范围与用法 |
|---|---|---|
| 纯 LaTeX + XeLaTeX，写单篇稿件（**全平台最推荐**） | `acadpaper-latex-xelatex-v1.0.0.zip` | Windows / macOS / Linux / **Overleaf**；解压后直接打开 `paper_xelatex.tex` 编译，**免安装宏包** |
| 纯 LaTeX + pdfLaTeX，写单篇稿件 | `acadpaper-latex-pdflatex-v1.0.0.zip` | **仅限 Windows 本机**（macOS / Linux / Overleaf 请务必选 XeLaTeX 版）；解压后直接编译 `paper_pdflatex.tex` |
| LyX 2.3 / 2.4 + XeLaTeX（**LyX 全平台首选**） | `acadpaper-lyx-xelatex-v1.0.0.zip` | Windows / macOS / Linux；解压后双击 `paper_xelatex.lyx` 导出 PDF，无需安装模块 |
| LyX 2.3 / 2.4 + pdfLaTeX | `acadpaper-lyx-pdflatex-v1.0.0.zip` | **仅限 Windows 本机**；解压后打开 `paper_pdflatex.lyx` 导出 PDF |
| 电脑上长期写多篇论文（全局一次安装） | `acadpaper-tds-v1.0.0.zip` | 解压到个人 `TEXMFHOME`（运行 `kpsewhich -var-value=TEXMFHOME` 查看），保持 `tex/latex/acadpaper/` 层级不变（内含 `acadpaper.module`） |

### 1.3 Overleaf 3 步快速上手
1. 在 Overleaf 首页点击 **New Project → Upload Project**，直接上传 `acadpaper-latex-xelatex-v1.0.0.zip`。
2. 点击左上角 **Menu**，将 **Compiler** 切换为 **`XeLaTeX`**（请勿使用 pdfLaTeX）。
3. 点击 **Recompile** 即可出稿（Overleaf 内置 `latexmk` 会自动调用 Biber 处理国标 `biblatex` 文献；若云端未装饮水字体，`cjkfont=auto` 会自动回退至 Fandol 开源中文字库并正常输出完整 PDF）。

### 1.4 推荐编译命令（为何至少编译两遍）
由于交叉引用、页眉章节定位以及文献列表收敛均需读取辅助文件（`.aux` / `.bbl`），**新稿或改过章节/文献后请完整跑一遍以下流程**：

- **开箱模板默认（`bib=biblatex, bibstyle=gb7714-2015ay` + Biber）**：
  ```bash
  # 方式 A（最省心）：latexmk 自动识别 Biber 并完成全部多遍收敛
  latexmk -xelatex paper_xelatex.tex

  # 方式 B：手动分步编译
  xelatex paper_xelatex.tex
  biber   paper_xelatex
  xelatex paper_xelatex.tex
  xelatex paper_xelatex.tex
  ```
- **传统 `natbib` 模式（`bib=natbib` 或 `bib=auto` + BibTeX）**：
  ```bash
  xelatex paper.tex
  bibtex  paper
  xelatex paper.tex
  xelatex paper.tex
  ```
- **常见编辑器提示**：
  - **TeXstudio**：在“选项 → 设置 → 构建”中将默认编译器设为 `XeLaTeX`，默认文献工具设为 `Biber`（若改用 `bib=natbib` 则设为 `BibTeX`）。
  - **VS Code（LaTeX Workshop）**：模板首行自带 `% !TEX program = xelatex` 与 `% !BIB program = biber` 魔法注释，直接选 `latexmk (xelatex)` 或 `xelatex -> biber -> xelatex * 2` 构建方案即可。

---

## 2. 导言区全量选项速查表（22 项）

所有选项写在唯一入口 `\usepackage[...]{acadpaper}` 中，**先后顺序无关**；对同一选项重复传入不同值会主动报错拦截。

### 2.1 版式、色板与版面结构
| 选项 | 默认值 | 可选值 | 说明 |
|---|---|---|---|
| `layout` | `oxford` | `oxford`、`minimal`、`moss`、`swiss`、`classic` | 五套迥异论文版式（详见 [版式手册](layouts.md)） |
| `ornament` | `auto` | `auto`、`minimal`、`refined` | `auto` 在 `classic` 下解析为 `refined`，其余四套解析为 `minimal`；`minimal` 版式不支持 `refined`（传入时告警并归并） |
| `palette` | `auto` | `auto`、`navy`、`pine`、`plum`、`graphite`、`ocean`、`oxblood`、`moss`、`indigo`、`mono` | 9 套精确 sRGB 色板；`mono` 为纯黑白灰打印友好方案 |
| `linkmode` | `auto` | `auto`、`mono`、`dual`、`black` | `dual` 区分引文与公式/图表引用颜色；`black` 仅将全部链接文字设为纯黑（保留版式饰线颜色） |
| `runninghead` | `auto` | `auto`、`true`、`false` | 是否显示页眉；`minimal` 默认关闭，其余默认开启 |
| `sectionrule` | `auto` | `auto`、`true`、`false` | 一级节标题下是否绘制细线；`oxford` 与 `minimal` 按美学规范始终关闭 |
| `coverabstract` | `true` | `true`、`false`（可简写为 `coverabstract`） | 仅 `layout=minimal` 生效：首页作为独立封面并在主摘要后自动换页；**若稿件不含摘要，务必设为 `coverabstract=false`** |

### 2.2 三轨解耦字体
| 选项 | 默认值 | 可选值 | 说明 |
|---|---|---|---|
| `cjkfont` | `auto` | `auto`、`yinshui`、`fandol`、`sourcehan`、`lxgw`、`windows`、`mac`、`custom` | 中文字体轨道；`auto` 优先饮水字体，缺件时受控回退 |
| `font` | `libertinus` | `libertinus`、`erewhon`（别名 `utopia`）、`sourceserif`（别名 `sourceserifpro`）、`stix2`、`cochineal`、`minion`、`charter`、`palatino`、`times`、`custom` | 西文正文与数学公式的一键配套套餐 |
| `textfont` | 随 `font` | 同 `font` | 单独覆盖西文衬线正文字体（优先级高于 `font`） |
| `sansfont` | `auto` | `auto`、`heros`、`sourcesans`、`libertinus`、`myriad`、`custom` | 单独指定西文无衬线字体 |
| `mathfont` | 随 `font` | `libertinus`、`erewhon`（`utopia`）、`sourceserif`、`stix2`、`cochineal`、`minion`、`charter`、`palatino`（`newpx`）、`newtx`（`times`）、`custom` | 单独覆盖数学公式字体（支持任意跨轨混搭） |
| `cal` | `boondoxo` | `boondoxo`、`cm`、`stix`、`rsfso` | 数学花体样式（仅用于 pdfLaTeX 下 `newtxmath`/`newpxmath` 后端） |

### 2.3 参考文献、分页、附录与投稿控制
| 选项 | 默认值 | 可选值 | 说明 |
|---|---|---|---|
| `bib` | `auto` | `auto`、`natbib`、`biblatex`、`manual`、`none` | `auto` 在未预载文献包时衔接 `natbib`（若已预载 `biblatex` 则自动衔接 `biblatex`）；全部开箱模板默认显式启用 `bib=biblatex,bibstyle=gb7714-2015ay` |
| `bibnum` | `false` | `false`、`true`（可简写为 `bibnum`） | 适用于 `natbib` 与 `manual`：默认 `false` 输出纯作者—年份无编号悬挂列表（`2\ccwd`）；设 `true` 在左侧显示悬挂 `[1]` 序号 |
| `bibstyle` | `gb7714-2015ay` | 任意有效 `biblatex` 样式名 | 仅对 `bib=biblatex` 生效，默认国标作者—年份格式（自动启用 `natbib=true` 与 `maxcitenames=2,mincitenames=1`，同时支持 `\citep`/`\citet` 与 `\parencite`/`\textcite`） |
| `pagebreak` | `strict` | `strict`、`balanced` | `strict` 禁止单条文献跨页断开并严防孤寡行；若超长文献导致垂直溢出或分页过紧，改设 `balanced`（同时将孤寡行惩罚适度放宽至 `1500`） |
| `appendixnum` | `eq` | `eq`、`all` | `eq` 仅附录公式按节重置为 `(A1)`；`all` 同步将附录图表编号重置为 `表 A1`、`图 A1` |
| `anonymous` | `false` | `true`、`false`（可简写为 `anonymous`） | 一键切换双盲评审模式，自动隐去身份、题注、PDF 作者元数据与盲审标记区块 |
| `landscape` | `false` | `true`、`false`（可简写为 `landscape`） | 按需加载 `pdflscape`，启用 `acadlandscape` 90° 横排宽表/宽图环境 |
| `lyx` | `false` | `true`、`false`（可简写为 `lyx`） | 供 LyX 模板启用原生定理/文献桥接；纯 LaTeX 稿件保持默认 `false` |
| `lang` | `zh` | `zh` | 中文与双语模式（纯英文 `lang=en` 留待后续版本） |

---

## 3. 题名、多作者单位角标、作者题注与学术元数据（`\acadsetup`）

### 3.1 常用字段与多作者角标一览
在导言区通过 `\acadsetup{...}` 一次配置，留空或省略任意字段都会自动隐藏对应行，不留多余标点；多作者分属不同单位时，使用 `\acadaffilmark{<序号>}` 与 `\acadcorr`（通讯作者星号）标注单位上标：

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

% 正文中：
\author{示例作者甲\acadaffilmark{1}\acadcorr\thanks{通讯作者，邮箱：author@example.edu。}
  \and 示例作者乙\acadaffilmark{2,3}}
```

> [!WARNING]
> **双盲投稿安全提醒**：`extrafields` 与 `\acadaddmeta` 用于公开学科分类或收稿日期等非身份字段，**在 `anonymous=true` 模式下不会隐藏**。切勿将基金编号、作者邮箱或致谢写入 `extrafields`——这些身份信息请一律放入 `authornote`、`\thanks` 或 `acadstatement[blindhide]`。

- **递增追加自定义字段**：也可在 `\acadsetup` 之外多次调用 `\acadaddmeta{标签}{内容}`（例如 `\acadaddmeta{数据来源}{公开统计年鉴}`），宏包会将其顺次排在分类字段行末尾。
- **页眉短题名回退规则**：省略 `shorttitle` 时自动取 `\title{...}`（自动清除换行 `\\`、`\thanks`、`\footnote`、`\label` 与作者角标）；若页眉过长导致放不下，宏包会先自动截断过长的右侧节名，若左侧仍过宽再告警并隐去左侧题名，此时设置简短 `shorttitle` 即可。

### 3.2 辨析：`\author` 里的 `\thanks{...}` vs `authornote` vs `\acadthanks{...}`
很多作者初次使用时会疑惑基金和通讯作者信息应该写在哪里：

| 写法 | 位置与编号表现 | 推荐用途 | 盲审模式（`anonymous=true`） |
|---|---|---|---|
| `\author{张三\thanks{通讯作者，邮箱：...}\and 李四}` | 作者名右上角带符号标记，对应首页底部脚注 | 标注**哪位作者**是通讯作者或各自邮箱 | 自动全部隐藏 |
| `\acadsetup{authornote = {本文获国家自然科学基金...}}` | 首页底部**无标记**题注，**不占用正文圈码脚注 `①`** | 写基金项目、讨论会致谢、作者共同一作说明 | 自动全部隐藏 |
| 正文中单独调用 `\acadthanks{...}` | 与 `authornote` 相同，生成无编号首页题注 | 仅在需要动态插入无标记脚注时手工调用 | 自动全部隐藏 |

### 3.3 经管与社科三类典型配置
- **经济学期刊（JEL + 中图分类号）**：配置 `jel`、`classification`、`documentcode`（完整范例见 [examples/disciplines/economics.tex](../examples/disciplines/economics.tex)）。
- **管理学期刊（中图分类号 + 文献标识码）**：配置 `classification = {F272}`、`documentcode = {A}`，配合 `appendixnum=all`（范例见 [examples/disciplines/management.tex](../examples/disciplines/management.tex)）。
- **社会科学期刊（无分类号）**：只写 `keywords`，完全省略 `jel`/`classification`/`documentcode`，摘要底部干干净净不留空白行（范例见 [examples/disciplines/social_science.tex](../examples/disciplines/social_science.tex)）。

---

## 4. 正文核心组件：定理、假说、算法、引用、英文摘要与附录

### 4.1 内置 9 组理论与假说环境（含短别名与无编号 `*` 变体）
纯 LaTeX 模式下开箱即用，自动随五套版式切换微底/左线/无框样式，**无需手写 `\newtheorem`**：

| 中文标题 | 标准环境名 | 短别名 | 无编号变体 | 典型用途 |
|---|---|---|---|---|
| 假设 | `assumption` | — | `assumption*` | 计量识别假设（如平行趋势、严格重叠） |
| 定理 | `theorem` | `thm` | `theorem*` / `thm*` | 核心理论结果 |
| 命题 | `proposition` | `prop` | `proposition*` / `prop*` | 比较静态与理论命题 |
| 引理 | `lemma` | `lem` | `lemma*` / `lem*` | 辅助推导引理 |
| 推论 | `corollary` | `cor` | `corollary*` / `cor*` | 定理推论 |
| 定义 | `definition` | `defn` | `definition*` / `defn*` | 概念与测度定义 |
| 假说 | `hypothesis` | `hyp` | `hypothesis*` / `hyp*` | 经管与社科待检验研究假说 |
| 例 | `example` | — | `example*` | 数值或制度案例 |
| 注 | `remark` | `rem` | `remark*` / `rem*` | 补充讨论与注释 |

证明环境使用标准 `\begin{proof}...\end{proof}`；若证明以行间公式结尾，在公式末尾加上 `\qedhere` 即可让证毕符号 `□` 齐平右对齐：

```latex
\begin{hypothesis}[机制假说]\label{hyp:mech}
核心企业数字化水平越高，遭遇外部供给冲击后的库存恢复周期越短。
\end{hypothesis}

\begin{proposition}[边际福利效应]\label{prop:welfare}
在\acadref{假设}{asmp:base}下，定向分配规则的期望净收益严格高于均等分配。
\end{proposition}

\begin{proof}
由条件期望迭代法则，直接展开期望差可得
\[
  \mathbb{E}\bigl[W(\pi^*) - W(\bar{\pi})\bigr]
  = \mathbb{E}\bigl[(\pi^*(X_i) - \bar{\pi})\bigl(\tau(X_i) - c(X_i)\bigr)\bigr] > 0 \qedhere
\]
\end{proof}
```

### 4.2 可跨页多步算法（`acadalgorithm`）
语法为 `\begin{acadalgorithm}[可选标签]{必填标题} ... \end{acadalgorithm}`，每步使用 `\item`，支持跨页与内部嵌套 `itemize`/`enumerate` 子列表：

```latex
\begin{acadalgorithm}[alg:est]{交叉拟合估计步骤}
  \item \textbf{样本分层折分}：将全样本随机均分为 $K = 5$ 折。
  \item \textbf{留出折得分构造}：对每一折依次检验：
    \begin{itemize}
      \item 倾向得分是否满足共同支撑条件；
      \item 极端权重截断前后的均值稳健性。
    \end{itemize}
  \item \textbf{汇总估计量}：计算样本外净收益并输出聚类标准误。
\end{acadalgorithm}
```

### 4.3 统一可点击交叉引用（`\acadref` 与 `\eqref`）
- **`\acadref{前置称谓}{标签}`**：将中文称谓、窄空格与编号合并为**一整段可点击超链接**，例如 `\acadref{表}{tab:reg}`、`\acadref{图}{fig:event}`、`\acadref{假设}{asmp:base}`、`\acadref{算法}{alg:est}`；在 XeLaTeX 下链接后若紧跟汉字（如 `\acadref{表}{tab:reg}报告了基准结果`），宏包自动补足中西文微距，无需手工敲空格。
- **`\eqref{eq:obj}`**：全稿统一输出半角圆括号公式编号链接（如 `(1)`、`(A1)`、`(B1)`），点击精准跳转、兼容 `mathtools` 的 `showonlyrefs` 选项，且不出现跨页串色。

### 4.4 结构化英文摘要（`acadenabstract`）
语法为 `\begin{acadenabstract}[分类标签]{英文题名}{英文关键词}{分类值} ... \end{acadenabstract}`：
- 第 1 个可选参数 `[分类标签]` 默认为 `Classification`；**经济学稿件请显式传入 `[JEL Classification]`**，管理学与社科稿件可按需传入 `[CLC / Document Code]`、`[Subject Area]` 等。
- **第 3 个与第 4 个花括号参数均不可省略**：若不需要英文关键词或不需要分类行，**传入空花括号 `{}`** 即可自动隐藏整行：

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

### 4.5 单次进入守卫附录（`\acadappendix`）
- 在正文与参考文献之后调用 `\acadappendix`（自动清页并启动附录），随后书写编号节 `\section{补充推导}`：
  - 默认 `appendixnum=eq`：附录公式重置为 `(A1)`、`(B1)`，超链接目标与正文公式严格隔离。
  - 若需要附录图、表也按节编号为 `表 A1`、`图 A1`，在导言区加上 `appendixnum=all`（正文若也需按节编号为 `表 1.1`、`图 1.1`，可在导言区调用 `\acadNumberFloatsBySection`）。
- **注意两点**：① 全文只能调用一次 `\acadappendix`（或 `\appendix`），重复调用会主动报错防止编号清零冲突；② 进入附录后请直接从编号 `\section{...}` 开始，不要在首个 `\section` 之前先用 `\section*` 放公式或图表（否则宏包会告警提示附录字母尚未步进）。

---

## 5. 参考文献四种模式指南

| 模式 | 导言区写法 | 适用场景 | 编译工具 |
|---|---|---|---|
| **A. 国标 `biblatex`（开箱模板默认）** | `bib=biblatex,bibstyle=gb7714-2015ay` | 强烈推荐：中英文混排国标 GB/T 7714-2015 作者—年份无序号，两位中文作者自动排“陈致远和周文博”，三位英文作者自动排“Miller et al.”，自动兼容 `\citep`/`\citet` | `biber` |
| **B. 传统 `natbib` + BibTeX** | 省略 `bib`，或显式 `bib=natbib`（默认 `bibnum=false`；需 `[1]` 序号则加 `bibnum=true`） | 习惯 BibTeX 的作者；中英文混排推荐配 `\bibliographystyle{gbt7714-author-year}` | `bibtex` |
| **C. 手动录入文献** | `bib=manual`（默认 `bibnum=false` 悬挂缩进；需 `[1]` 序号可加 `bibnum=true`） | 短评、政策报告或无需 `.bib` 数据库的稿件 | 无需文献工具 |
| **D. 完全自管** | `bib=none` | 自行加载定制文献宏包 | 视自配宏包而定 |

### 三种最常用写法范例

```latex
% ---------- 模式 A（开箱模板默认）：国标 biblatex + Biber ----------
\usepackage[layout=oxford,bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
\addbibresource{refs.bib}
% 正文引用：\citet{lin2020} / \textcite{lin2020} 发现……；已有研究指出……\citep{smith2021,chen2022a}。
% 文末插入（自动沿用当前版式节标样式与 2\ccwd 悬挂缩进）：
\printbibliography
% 如需自定义标题，可写 \printbibliography[title={主要参考文献}]

% ---------- 模式 B：natbib + BibTeX（默认无 [1] 序号；要序号加 bibnum=true） ----------
\usepackage[layout=oxford,bib=natbib,bibnum=false]{acadpaper}
% 正文引用：\citet{lin2020} 发现……；已有研究指出……\citep{smith2021,chen2022a}。
% 文末插入（中英文推荐 gbt7714-author-year，纯英文可用 plainnat）：
\bibliographystyle{gbt7714-author-year}
\bibliography{refs}

% ---------- 模式 C：手动录入文献（默认无序号 2\ccwd 悬挂；加 bibnum=true 出 [1]） ----------
\usepackage[layout=oxford,bib=manual]{acadpaper}
% 文末插入：
\begin{acadbiblist}
  \item 林启明（2020）：《多层级公共项目评估中的异质性识别与规则设计》，《统计与决策研究》，36(4)，18–35。
  \item Smith, A., and M. Rivera (2021), Reproducible Decision Rules, \textit{Journal of Applied Quantitative Methods}, 48(3), 215--248.
\end{acadbiblist}
```

> **提示**：若文献条目极长导致跨页留白过大，在导言区加入 `pagebreak=balanced` 即可允许超长条目平滑跨页并适度放宽正文孤寡行约束；默认 `pagebreak=strict` 保证单条文献内部不断页。

---

## 6. 实证回归表、Stata/R 脚本、`longtable` 与 `acadfig-stata` 组图实战

本节完整代码均可对照仓库实编示例 [examples/disciplines/empirical_workflow.tex](../examples/disciplines/empirical_workflow.tex) 与 [examples/tables/empirical_reg_sample.tex](../examples/tables/empirical_reg_sample.tex)。

### 6.1 普通白底三线表 vs 修饰档微底增强表（默认 9.4pt 学术表字号）
- **学术表默认字号**：所有 `table` 与 `longtable` 内默认采用紧凑易读的 `9.4pt / 12.6pt` 字号与等宽对齐数字（`\acadtblnum`），避免 6–8 列回归表撑爆版心；如需全局调整，可在导言区调用 `\acadtablesize{\fontsize{9.0pt}{12.0pt}\selectfont}`。
- **普通三线表**：直接写标准 `tabular` 或 `tabularx`，始终保持纯白纸底与纯黑三线（即使紧接在微底增强表之后，宏包也会自动保护并复原黑色线条，杜绝底色或灰线泄漏）。
- **修饰档微底表头（`ornament=refined`）**：把 `tabularx` 包在 `acadenhancedtable` 内，表内依次使用 `\acadtablecolor`、`\acadrowhead`、`\acadmidrule`、`\acadsubrule`（浅灰次级分隔线）、`\acadbottomrule`。
  - **重要细节**：使用 `\acadrowhead` 时，列格式首尾**不要写 `@{}`**，否则微底色与三线左右不齐；**不要**将 `acadenhancedtable` 嵌套在 `acadtablebox` 内部（全宽增强表直接使用浮动体自带的自动齐边表注即可）。
  - **定性/变量定义表样式**：在表格组内调用 `\acadtblkai`（楷体表身），同时将表头显式标为 `\songti\bfseries`（粗宋表头），实现清晰的定性/定量区分。

### 6.2 多面板回归表 + `siunitx` 对齐 + Stata `esttab` / R `modelsummary` 完整导出脚本
在导言区按需加上 `\usepackage{siunitx}`（不写则零额外开销），宏包会自动预置小数点、圆括号标准误 `(0.062)`、方括号 `[t 值]` / `[p 值]` 与星号 `***` 对齐（默认 `table-format={(}-1.3{)***}`；若某列系数超过 10，可对该列局部写 `S[table-format={(}-2.3{)***}]`；若希望彻底关闭自动预置，调用 `\acadDisableSiunitxHook`）。

**第 1 步：由统计软件直接导出纯表体 `.tex` 片段**（例如 `tables/reg_main.tex`）：

- **Stata `esttab` 完整可运行脚本（含单面板与多面板 `append`）**：
  ```stata
  * 导言区需配：\usepackage{siunitx} 与 \providecommand{\sym}[1]{#1}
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
  # 提示：modelsummary v2 默认的 tinytable/tabularray 输出 \begin{tblr}，
  # 与 acadenhancedtable 不兼容，请务必保持 kableExtra 后端。
  ```

**第 2 步：在论文正文中用 `\input` 引入，套上双语表题与表注**：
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

### 6.3 跨页长表（`longtable`）与续页表题
附录大表或几十行描述性统计表跨页时，按需加载 `\usepackage{longtable}`，并使用宏包提供的 `\acadlongtablecontcaption{总列数}{续页中文题名}` 生成与当前皮肤风格一致的续页表头：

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

### 6.4 表注/图注自动齐边、字色校准与 `acadtablebox` / `acadfigurebox`
- **浮动体自动居中并随图表宽度齐边**：在 `table`/`figure` 浮动体内，宏包会自动测算单张表格（`tabular`、`tabular*`、`tabularx`、`tabulary`）与单幅插图（`\includegraphics`、`\fbox`、`\fcolorbox`、`tikzpicture`）的实际宽度，使主体居中且 `\acadtablenote` / `\acadfignote` **自动对称缩进并与图表左右边界对齐，绝不超出表身/图身**；若同一 `table` 内并列多张子表，或多个 `subfigure` 并排，则自动回落至通宽 `\linewidth`。若对插图套用了 `\resizebox` 或 `\scalebox`，将其包入 `\begin{acadfigurebox}...\end{acadfigurebox}` 即可精确追踪缩放后宽度；也可在注记前调用 `\acadnotewidth{0.85\linewidth}` 手工覆盖宽度。
- **高对比深炭灰注记字色**：表注与图注默认采用加深校准的炭灰 `#3D3D3D`（`minimal` 为 `#3B3B3B`，`classic` 为色板灰蓝 `acadnote`），黑白激光打印锐利可读同时与纯黑表内数据拉开层次；若期刊要求纯黑表注，在导言区加一行 `\acadSetNoteColor{black}` 即可切换。
- **显式齐边容器 `acadtablebox`**：若在浮动体外部排版窄表，或希望把普通白底窄表与多条表注作为整体打包，可使用 `acadtablebox`（不依赖 `threeparttable`）：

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

### 6.5 双语图表题与 `acadfig-stata` 多面板实证图
- **零依赖双语副题 `\acadbien`（别名 `\acadbicaption`）**：紧接 `\caption{中文标题}` 后书写 `\acadbien{English Title}`，自动识别 `Table N` / `Figure N` 并继承当前五套皮肤样式（例如 `swiss` 自动加竖杠 `|`）；也可传可选参数自定义英文编号，如 `\acadbien[Table A1]{Robustness Checks}`。
- **与 `subcaption` 协同嵌入 `acadfig-stata` 出版图**：导言区按需加入 `\usepackage{subcaption}`，子图标签 `(a)`/`(b)` 自动适配当前皮肤字号与字族。配套 `AcadPub Suite` 姊妹包 **`acadfig-stata`** 导出的矢量 PDF 或 450 DPI PNG 可直接插入：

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

- **可选外部 `bicaption` 协同**：若期刊明确要求使用 `bicaption` 宏包生成双语目录条目，在导言区加入 `\usepackage{bicaption}\captionsetup[table][bi-second]{name=Table}` 即可与 `acadpaper` 自动协同，不会覆盖中文主标题格式。

---

## 7. 一键双盲评审、横排宽表、要点框与文末声明

### 7.1 一键双盲送审（`anonymous=true`）
投稿送审前，只需在导言区把 `anonymous=false` 改为 `anonymous=true`（或直接写 `anonymous`），重新编译即可完成全稿脱敏：
- **自动隐藏**：作者姓名、单位（`affiliation`）、`\thanks`、首页无标记题注（`authornote` / `\acadthanks`）、PDF 文件属性中的 `pdfauthor` / `pdfcreator` / `pdfsubject`。
- **正文行内脱敏（`\acadblind`）**：`\acadblind[可选替代文案]{公开文案}`，默认替代文案为 `【匿名隐去】`（注意：宏参数内不可直接写 `\verb`，等宽代码请用 `\texttt{...}` 或移入 `acadnonblind` 环境）。
- **整段非盲审内容（`acadnonblind`）**：用于仅在录用定稿显示的作者简介或致谢段落。
- **文末声明联动（`acadstatement[blindhide]{标题}`）**：带 `[blindhide]` 的声明块（不区分大小写）随盲审自动整块隐藏，若误拼为其他非空标记（如 `[blind-hide]`）宏包会主动报错拦截，防止致谢意外泄漏；不带该标记的声明块（如数据与代码可获取性、利益冲突声明）在盲审稿中正常保留。

```latex
% 正文行内自引脱敏：
在延续\acadblind[【匿名文献，2025】]{作者前期方法研究（2025）}的基础上，本文进一步检验了……

% 整段仅非盲审显示：
\begin{acadnonblind}
本稿初版曾于某某大学双周研讨会宣读，感谢与会学者评议。
\end{acadnonblind}

% 文末标准声明：
\begin{acadstatement}[blindhide]{致谢与资助声明}
本文获某某基金项目资助，感谢匿名审稿专家的细致建议。
\end{acadstatement}

\begin{acadstatement}{数据与代码可获取性}
本文全部实证分析代码与 \texttt{acadfig-stata} 绘图脚本随复现包公开。
\end{acadstatement}
```

### 7.2 横排宽表与宽图（`landscape=true` + `acadlandscape`）
当稳健性检验表有 7–10 列时，在导言区启用 `landscape=true`，正文将图表浮动体包入 `acadlandscape` 即可（浮动位置推荐写 **`[p]`** 使宽表在横排页上垂直居中）：PDF 页面自动旋转 90° 方便审稿人横屏阅读，该页自动隐藏纵向页眉并在物理纸张底缘居中直立排印页码，离开环境后自动复原纵向版式与页眉。

```latex
% 导言区：
\usepackage[layout=oxford,ornament=refined,landscape=true]{acadpaper}

% 正文：
\begin{acadlandscape}
\begin{table}[p]
  \centering
  \caption{七组稳健性检验汇总（横排宽表）}\label{tab:wide}
  % ... tabularx 宽表 ...
  \acadtablenote{括号内为聚类标准误。}
\end{table}
\end{acadlandscape}
```

### 7.3 克制要点框（`acadcallout`）
用于提炼核心研究发现、政策启示或识别边界，支持多段落与跨页，严格遵循当前皮肤的左细线或 2%–4.5% 微底风格（`minimal` 版式下呈对称缩进 + 左侧浅灰细线）：

```latex
\begin{acadcallout}{核心实证发现}
控制行业与年份交互固定效应后，政策处理效应稳定在 0.289（$p < 0.01$）。

进一步分样本检验表明，该效应主要由高数字化水平企业驱动。
\end{acadcallout}
```

---

## 8. 常见报错与排障速查表

| 报错或异常现象 | 原因 | 1 步解决方法 |
|---|---|---|
| `LaTeX2e` 版本不足报错 | 本机 TeX 发行版早于 2022 年 | 升级至 TeX Live 2022 及以上（推荐最新 TeX Live） |
| `Unsupported document class` | 未使用 `ctexart` | 改为 `\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}` |
| `cjkfont=fandol` 在 pdfLaTeX 下报错 | 直出 pdfLaTeX 不支持 Fandol 字体 | 改用 `XeLaTeX` 编译，或在 pdfLaTeX 下用 `cjkfont=auto` / `windows` |
| `Minimal cover page was never closed` | 使用 `layout=minimal` 且稿件没有 `\begin{abstract}` | 在导言区选项中加上 `coverabstract=false` |
| `ACAD-APPENDIX-REENTRY` | 文中调用了两次 `\appendix` 或 `\acadappendix` | 保留第一处即可，删除多余的附录命令 |
| `Environment 'acadlandscape' requires package 'pdflscape'` | 使用了 `acadlandscape` 但未启用横排支持 | 在导言区宏包选项中加入 `landscape=true` |
| `Running header left title exceeds available width` | 未设 `shorttitle` 且主标题太长，宏包自动隐去左页眉防撞车 | 在 `\acadsetup{shorttitle={简短页眉题名}}` 中设置 15 字以内的短题名 |
| 正文页眉章节定位或 `[1]` 文献对齐第一次编译看着不准 | 单遍编译尚未写入 `.aux` 坐标与文献总数 | 按第 1.3 节连续编译至少两遍（或用 `latexmk -xelatex`） |
| `siunitx` 表格里中文或表头报数字解析错 | `S` 列默认按数字解析单元格 | 把 `S` 列里的非数字内容（表头、`{是}`、`{6,000}`）用花括号 `{...}` 括起来；超 10 的列局部写 `S[table-format={(}-2.3{)***}]` |
| 引用显示为粗体键名或参考文献为空 | 使用了国标 `biblatex` 模板却运行了 `bibtex` 而非 `biber` | 改用 `latexmk -xelatex` 或执行 `xelatex -> biber -> xelatex -> xelatex` |
| `Unknown optional flag '...' in acadstatement` | 盲审隐藏标记拼写有误（如误写 `blind-hide`） | 改为精确拼写 `\begin{acadstatement}[blindhide]{...}` |
| 脚注或公式行距被外部宏包破坏 | 额外手动加载了 `setspace` 或 `zhlineskip` | 删除 `setspace`/`zhlineskip`；`acadpaper` 已内置四层解耦行距，如需微调请用 [版式手册](layouts.md#四层解耦行距控制与微调命令) 中的 `\acadSetBodySpread` / `\acadSetMathSpread` 等命令 |

---

## 9. 一页常用命令速查表

| 类别 | 命令 / 环境 | 一句话用法 |
|---|---|---|
| 元数据与作者 | `\acadsetup{...}` / `\acadaddmeta{标}{值}` | 统一配置短题名、单位、题注、关键词、JEL/中图号与自定义字段 |
| 多作者上标 | `\acadaffilmark{1}` / `\acadcorr` | 在 `\author{...}` 中标注单位角标与通讯作者星号 |
| 交叉引用 | `\acadref{表}{tab:1}` / `\eqref{eq:1}` | 整段可点击中文称谓引用 / 统一半角公式编号 `(1)` |
| 理论与算法 | `assumption`/`theorem`/`proposition`/`hypothesis`/`proof`/`acadalgorithm` | 9 组内置编号与 `*` 环境，以及可跨页多步算法框 |
| 英文摘要 | `\begin{acadenabstract}[标]{题}{词}{类}` | 结构化英文摘要；第 3/4 参数传 `{}` 自动隐藏对应行 |
| 回归表与注记 | `acadenhancedtable` / `\acadpanelhead` / `\acadpanel` / `\acadtablenote` / `\acadfignote` | 修饰档微底增强表、分面板行、自动测宽齐边炭灰表注与图注 |
| 双语题与长表 | `\acadbien{English}`（`\acadbicaption`）/ `\acadlongtablecontcaption{列}{题}` | 零依赖皮肤联动双语副题 / `longtable` 续页表题 |
| 缩放图与窄表盒 | `acadfigurebox` / `acadtablebox` / `\acadnotewidth{宽}` / `\acadSetNoteColor{色}` | 追踪 `\resizebox` 缩放宽度、独立窄表容器与注记微调 |
| 盲审、横排与文末 | `\acadblind[替]{原}` / `acadnonblind` / `acadlandscape` / `acadstatement[blindhide]{题}` / `acadcallout{题}` | 行内/区块脱敏、90° 横排宽表页、文末合规声明与要点框 |
| 版面微调 | `\acadSetBodySpread{1.5}` / `\acadtablesize{...}` / `\acadNumberFloatsBySection` / `\acadappendix` | 论文盲审大行距、全局表字号、正文按节编图表号与单次守卫附录 |
