# LyX 使用与增强模块实战指南（`docs/lyx-guide.md`）

`acadpaper` 为 LyX（**LyX 2.3 与 LyX 2.4 通用**）作者提供两层无缝体验：

1. **零安装基础母版（推荐初次上手）**：直接解压扁平压缩包、双击 `.lyx` 文件即可一键导出 PDF，**无需安装任何 LyX 模块、零 ERT（原始 TeX 代码块）**，即可完成 90% 的学术论文撰写（标题、摘要、三级标题、公式、原生定理、三线表、引文与附录）。
2. **可选增强模块（`acadpaper.module`）**：安装一次后，即可在 LyX 图形界面中零 ERT 可视化插入 **10 项投稿与实证组件**——算法框、结构化英文摘要、图表注、修饰档增强表作用域、双盲行内脱敏、跨 LyX 2.3/2.4 横排宽表页、双语图表题、文末合规声明与克制要点框。

> **双代实测说明**：全部基础母版与可选增强模块（`acadpaper.module`）的导出与另存往返，均已在 **Windows 11 + LyX 2.4.4** 与 **Windows 11 + LyX 2.3.5.2** 隔离环境中零警告通过。

---

## 目录

1. [基础模板：免装模块、零 ERT 快速上手](#1-基础模板免装模块零-ert-快速上手)
2. [安装可选增强模块（`acadpaper.module`）](#2-安装可选增强模块acadpapermodule)
3. [上手必读：LyX 必填参数与“可选参数”操作法](#3-上手必读lyx-必填参数与可选参数操作法)
4. [10 项可视化组件菜单速查表（中英文对照）](#4-10-项可视化组件菜单速查表中英文对照)
5. [五大科研场景手把手操作示例（附嵌套结构图）](#5-五大科研场景手把手操作示例附嵌套结构图)
6. [增强模板 10/10 全组件效果预览](#6-增强模板-1010-全组件效果预览)
7. [LyX 常见操作误区与排障速查表](#7-lyx-常见操作误区与排障速查表)

---

## 1. 基础模板：免装模块、零 ERT 快速上手

直接下载并解压对应压缩包即可打开使用（仓库内路径如下）：

- **XeLaTeX（全平台首选推荐）**：[`templates/lyx/paper_xelatex.lyx`](../templates/lyx/paper_xelatex.lyx)（压缩包 `acadpaper-lyx-xelatex-v1.0.0.zip`，默认导出 `PDF (XeTeX)`）
- **pdfLaTeX（仅限 Windows 本机）**：[`templates/lyx/paper_pdflatex.lyx`](../templates/lyx/paper_pdflatex.lyx)（压缩包 `acadpaper-lyx-pdflatex-v1.0.0.zip`，默认导出 `PDF (pdflatex)`；macOS / Linux 请务必选 XeLaTeX 版）

### 1.1 一键切换九套版式与元数据（正文零改动）
点击 LyX 菜单 **`文档 → 设置 → LaTeX 导言区`（Document → Settings → LaTeX Preamble）**，只需改动 `layout=...`、`ornament=...` 或 `\acadsetup{...}` 中的字段：

```latex
% 示例：切换为瑞士精工修饰版（开启双盲送审只需加 anonymous=true）
\usepackage[lyx,layout=swiss,ornament=refined,cjkfont=auto,font=libertinus]{acadpaper}

\acadsetup{
  shorttitle     = {页眉左侧短题名},
  subtitle       = {副标题（留空隐藏）},
  affiliation    = {1. 示例大学经济学院\quad 2. 示例大学管理学院},
  authornote     = {本文获某基金资助，感谢讨论会学者的宝贵意见。},
  keywords       = {政策评估；双重差分；福利分析},
  jel            = {C14, C88},
  classification = {F224.0},
  documentcode   = {A}
}
```

正文中的标题、作者与脚注、摘要、三级标题、公式、原生定理、白底三线表、参考文献及菜单 **`文档 → 开始附录`（Document → Start Appendix Here）** 完全无需修改。

### 1.2 基础母版预置约定（新建空白稿件时请照此核对）
- **文档类与字体开关**：文档类选 `ctex-article`，自定义类选项填 `UTF8,fontset=none`，基本字号 `11pt`，纸张 `A4`，行距保持 **`单一（Single）`**（正文行距交由 `acadpaper` 单次施加，切勿在 LyX 里选 1.5 倍行距）。在 **`文档 → 设置 → 字体`** 中，XeLaTeX 须勾选 **`使用非 TeX 字体`（Use non-TeX fonts）** 并将默认输出格式设为 `PDF (XeTeX)`；pdfLaTeX 保持**取消勾选**并设为 `PDF (pdflatex)`。
- **数学选项（防宏包冲突必查）**：在 **`文档 → 设置 → 数学选项`（Math Options）** 中，将 **`amsmath`、`amssymb`、`mathtools`、`esint`** 四项均设为 **`不加载`（Do not load）**，统一交由 `acadpaper` 按正确顺序加载（避免 LyX 提前加载 `amssymb`/`esint` 与 `unicode-math`/`newtxmath` 发生符号重定义冲突）。
- **语言与引号设置**：保持全文语言为 **`简体中文`**，**切勿**在正文中通过“文字样式 → 语言”把英文词句局部切换为 `English`（否则 LyX 会自动加载 `babel`/`polyglossia` 并干扰中英文间距与中文标题名称；英文词句直接在中文语言下键入即可）。引号样式在母版中已预设为中文弯引号（`cjk`）。
- **页边距与 PDF 属性**：在 **`页边距`（Page Margins）** 中**保持勾选 `默认边距`（Default Margins）**（使 LyX 不额外输出 `\usepackage{geometry}`），并在 **`PDF 属性`（PDF Properties）** 中取消勾选 **`使用 Hyperref 支持`（Use Hyperref Support）**，统一交由 `acadpaper` 在 LyX 文献包之后安全加载以避免选项冲突。
- **定理与假说模块**：启用内置 **`AMS 定理（按类型编号）`** 与 **`AMS 扩展定理（按类型编号）`**（也兼容共享编号或按节编号版本），全部 16 项定理类环境（含 `公理`、`条件`、`猜想`、`断言`、`事实`、`记号`、`问题` 等）已自动中文化并接入当前版式皮肤。此外，`acadpaper` 在 `lyx=true` 下亦已内置预声明 `hypothesis`（别名 `hyp`）假说环境，管理学与社科作者可直接用轻量 ERT `\begin{hypothesis}...\end{hypothesis}` 书写假说而无需手写 `\newtheorem`。
- **参考文献（开箱国标作者—年份）**：开箱母版已在 **`文档 → 设置 → 参考文献`** 中预配 **`Biblatex` + 样式 `gb7714-2015ay` + 处理器 `biber`**（选项 `maxcitenames=2,mincitenames=1`），确保中文两作者自动排“陈致远和周文博”、英文三作者自动排“Miller et al.”且无 `[1]` 序号；若您偏好 `Natbib` 或手录文献，可在同一菜单自由切换，导言区**不要**硬写与菜单冲突的 `bib=`。

---

## 2. 安装可选增强模块（`acadpaper.module`）

当你希望在 LyX 界面中可视化使用**双盲脱敏、横排宽表、双语图表题、图表注、算法框、英文摘要、文末声明或要点框**时，只需一次性安装 `acadpaper.module`（仅 3 步）：

1. **找到 LyX 用户目录的 `layouts/` 文件夹**：
   - 在 LyX 菜单点击 **`帮助 → 关于 LyX`（Help → About LyX）**，查看其中的 **`用户目录`（User directory）** 路径：
     - **Windows**：通常为 `C:\Users\<用户名>\AppData\Roaming\LyX2.4\layouts\`（LyX 2.3 为 `...\LyX2.3\layouts\`）
     - **macOS**：通常为 `~/Library/Application Support/LyX-2.4/layouts/`
     - **Linux**：通常为 `~/.lyx/layouts/`
   - 将 [`templates/lyx/modules/acadpaper.module`](../templates/lyx/modules/acadpaper.module)（在 LyX 发行压缩包的 `optional-module/` 目录内也有随附副本）复制到该 `layouts/` 目录中。
2. **重新配置并重启 LyX**：
   - 在 LyX 菜单点击 **`工具 → 重新配置`（Tools → Reconfigure）**，待弹窗提示完成后**彻底关闭并重新启动 LyX**。
3. **在文档中启用模块**：
   - 打开你的 `.lyx` 文档，进入 **`文档 → 设置 → 模块`（Document → Settings → Modules）**，在可用列表中找到 **`Acadpaper Enhanced Components`**，点击 **`添加`（Add）** 并 **`确定`**。
   - 也可直接打开 10/10 全组件示例模板 [`templates/lyx/paper_enhanced_xelatex.lyx`](../templates/lyx/paper_enhanced_xelatex.lyx) 对照学习。**扁平压缩包用户提示**：`acadpaper-lyx-xelatex-v1.0.0.zip` 的 `optional-module/` 目录随附了该示例文件；若您尚未全局安装 TDS，打开前请先将 `optional-module/paper_enhanced_xelatex.lyx` 复制到压缩包根目录（与 `acadpaper*.sty`、`refs.bib` 位于同一目录），再双击打开导出。

---

## 3. 上手必读：LyX 必填参数与“可选参数”操作法

这是初次使用 LyX 自定义模块时**最容易卡壳**的一步，记住两条规律即可畅通无阻：

> [!IMPORTANT]
> **必填参数会自动弹出红框；可选参数不会自动出现，须用菜单“插入”手动呼出！**

- **必填参数（自动出现）**：当你插入 `Acad Callout`、`Acad Statement`、`Acad English Abstract` 或切换到 `Acad Algorithm` 段落样式时，LyX 会**自动**在开头生成带标签的输入框（如 `Algorithm Title`、`Statement Title`、`English Title`、`Keywords`、`Classification`），直接往框里填内容，按右方向键 `→` 跳出参数框即可继续写正文。
- **可选参数（手动呼出）**：诸如算法标签 `Algorithm Label`、盲审隐藏开关 `Blind Flag`、盲审替代词 `Replacement`、图表注前缀 `Prefix`、双语图题自定义编号 `Custom Label`、英文摘要分类名 `Class Label`，**默认隐藏以保持界面整洁**。需要填写时，按以下 2 步操作：
  1. 确保**输入光标停留在对应插入件或算法段落的内部**；
  2. 点击顶部菜单 **`插入`（Insert）**（或在插入件内部**直接右键点击**），即可看到对应参数名称（例如 **`插入 → Blind Flag`**、**`插入 → Algorithm Label`**、**`插入 → Replacement`**、**`插入 → Prefix`**、**`插入 → Custom Label`**、**`插入 → Class Label`**），点击后弹出红色参数框，填完按 `→` 回到内容区即可。

---

## 4. 10 项可视化组件菜单速查表（中英文对照）

安装并启用 `Acadpaper Enhanced Components` 后，10 项组件分布在以下菜单位置（LyX 2.4 英文菜单为单数 `Insert → Custom Inset`，LyX 2.3 为复数 `Insert → Custom Insets`，中文版均为 `插入 → 自定义插入件`）。注意下表同时给出**菜单项精确名称**与插入后**画布按钮文字**，方便对照查找：

| 编号 | 菜单项精确名称（画布按钮文字） | 操作入口（中文菜单 / 英文菜单） | 必填参数（自动弹出） | 可选参数（`插入 → ...` 或右键呼出） | 对应 LaTeX 对象 |
|---|---|---|---|---|---|
| 1 | `Acad Algorithm` | **左上角段落样式下拉栏** → `Acadpaper` → `Acad Algorithm` | `Algorithm Title` | `Algorithm Label`（也可直接在 `Algorithm Title` 内插原生标签） | `acadalgorithm` |
| 2 | `Acad English Abstract` | `插入 → 自定义插入件 → Acad English Abstract`<br>`Insert → Custom Inset(s) → Acad English Abstract` | `English Title`、`Keywords`、`Classification`（留空隐藏） | `Class Label`（默认 `Classification`，经济学请填 `JEL Classification`） | `acadenabstract` |
| 3 | `Acad Table Note`<br>（画布显示 `Table Note`） | `插入 → 自定义插入件 → Acad Table Note`<br>`Insert → Custom Inset(s) → Acad Table Note` | — | `Prefix`（默认“注”） | `\acadtablenote` |
| 4 | `Acad Figure Note`<br>（画布显示 `Figure Note`） | `插入 → 自定义插入件 → Acad Figure Note`<br>`Insert → Custom Inset(s) → Acad Figure Note` | — | `Prefix`（默认“注”） | `\acadfignote` |
| 5 | `Acad Enhanced Table`<br>（画布显示 `Acad Enhanced Table Scope`） | `插入 → 自定义插入件 → Acad Enhanced Table`<br>`Insert → Custom Inset(s) → Acad Enhanced Table` | — | — | `acadenhancedtable`（**仅包带 `\acadrowhead` 的微底增强表**） |
| 6 | `Acad Blind Redact`<br>（画布显示 `Blind Redact`） | **先选中正文文字** → `插入 → 自定义插入件 → Acad Blind Redact`<br>`Insert → Custom Inset(s) → Acad Blind Redact` | — | `Replacement`（默认“【匿名隐去】”） | `\acadblind` |
| 7 | `Acad Landscape`<br>（画布显示 `Acad Landscape Page`） | `插入 → 自定义插入件 → Acad Landscape`<br>`Insert → Custom Inset(s) → Acad Landscape` | — | — | `acadlandscape`（自动注入 `pdflscape`） |
| 8 | `Acad BiCaption`<br>（画布显示 `Bilingual Caption (EN)`） | `插入 → 自定义插入件 → Acad BiCaption`<br>`Insert → Custom Inset(s) → Acad BiCaption` | — | `Custom Label`（默认自动 `Table N` / `Figure N`） | `\acadbien` |
| 9 | `Acad Statement` | `插入 → 自定义插入件 → Acad Statement`<br>`Insert → Custom Inset(s) → Acad Statement` | `Statement Title`（如“致谢”） | `Blind Flag`（填 `blindhide` 随盲审隐藏） | `acadstatement` |
| 10 | `Acad Callout` | `插入 → 自定义插入件 → Acad Callout`<br>`Insert → Custom Inset(s) → Acad Callout` | `Callout Title` | — | `acadcallout` |

---

## 5. 五大科研场景手把手操作示例（附嵌套结构图）

### 场景一：一键双盲送审（行内自引脱敏 + 致谢整块隐藏）

1. **正文行内自引脱敏**：
   - 在正文中正常写完公开文字，例如 `作者前期研究（2025）`。
   - 鼠标拖选这几个字，点击 **`插入 → 自定义插入件 → Acad Blind Redact`**（画布显示 `Blind Redact`），文字即被纳入行内脱敏框（并自动继承周围加粗/斜体格式）。
   - 如需自定义替代词（默认输出 `【匿名隐去】`）：将光标放在框内，点击 **`插入 → Replacement`**，输入 `【匿名文献，2025】`。
2. **文末声明设置盲审隐藏**：
   - 新起一段，点击 **`插入 → 自定义插入件 → Acad Statement`**。
   - 在自动弹出的 `Statement Title` 红框内填入 `致谢与资助声明`，按 `→` 写出致谢正文。
   - 光标留在声明框内部，点击 **`插入 → Blind Flag`**，在红框内输入精确字样 **`blindhide`**（拼错会主动报错防止致谢泄漏）。
   - 再插入第二个 `Acad Statement`（如 `数据与代码可获取性`），**不加** `Blind Flag`，使其在盲审稿中正常显示。
3. **送审与定稿一键切换**：
   - 打开 **`文档 → 设置 → LaTeX 导言区`**，在 `\usepackage[...]{acadpaper}` 中加上 `,anonymous=true` 导出即为零泄漏双盲 PDF（自动隐去作者、单位、`\thanks`、`authornote`、PDF 作者元数据、行内自引与 `blindhide` 声明）；录用定稿时改为 `anonymous=false` 或删去该项即可。

---

### 场景二：零 ERT 导入 Stata `esttab` / R `modelsummary` 回归表与 `acadfig-stata` 出版图

**实证回归表（零手抄、全自动更新）**：
1. 在导言区按需加入 `\usepackage{siunitx}`（用于小数点、圆括号标准误、方括号 `[t/p 值]` 与 `***` 星号对齐；若直接导入 Stata `esttab ... fragment` 文件，建议再加一行 `\providecommand{\sym}[1]{#1}`）。
2. 用 Stata `esttab` 或 R `modelsummary`（使用 `kableExtra` + `booktabs` 后端，勿用 `tabularray`）导出不含外层 `table` 环境的表体片段（如 `tables/reg_main.tex`，完整 Stata/R 脚本见 [使用指南 第 6.2 节](user-guide.md#62-多面板回归表--siunitx-对齐--stata-esttab--r-modelsummary-完整导出脚本)）。
3. 在 LyX 中点击 **`插入 → 浮动体 → 表`（Insert → Float → Table）**，按如下**精确上下顺序**在表浮动体内部插入组件（注意：① `Acad BiCaption` 放在 `[表 1:]` 标题框**外部紧接其后**，切勿嵌套进中文标题框内；② 选择 `.tex` 子文档时，在文件选择框右下角将文件类型从 `LyX 文档` 切换为 **`所有文件 (*.*)`** 即可看到 `.tex` 文件）：

```text
┌─ 浮动体：表 (Float: Table) ──────────────────────────────────────────────┐
│  1. [表 1:] 基准双重差分分面板回归结果 [标签: tab:main]                    │
│  2. [Bilingual Caption (EN): Baseline DID Panel Regressions]            │
│  3. ┌─ Acad Enhanced Table Scope（仅当表内含 \acadrowhead 时才需要包裹！）┐ │
│     │  插入 → 文件 → 子文档 → 选 tables/reg_main.tex（包含类型选 Input）│ │
│     └─────────────────────────────────────────────────────────────────┘ │
│  4. [Table Note: 括号内为个体聚类标准误；***、**、* 分别表示 1%、5%、10% 显著。] │
└─────────────────────────────────────────────────────────────────────────┘
```

**实证出版图（衔接 `AcadPub Suite` 姊妹包 `acadfig-stata`）**：
点击 **`插入 → 浮动体 → 图`（Insert → Float → Figure）**，按如下顺序嵌套：

```text
┌─ 浮动体：图 (Float: Figure) ─────────────────────────────────────────────┐
│  1. 插入 → 图形 (Insert → Graphics) → 选择 acadfig-stata 导出的 PDF/PNG   │
│  2. [图 1:] 动态处理效应估计结果 [标签: fig:event]                         │
│  3. [Bilingual Caption (EN): Dynamic Treatment Effect Estimates]        │
│  4. [Figure Note: 图形由 acadfig-stata 导出，误差棒为 95% 置信区间。]      │
└─────────────────────────────────────────────────────────────────────────┘
```

> **适用边界与诚实说明（务必先看）**：
> - **`Acad Enhanced Table` 严禁乱包普通表**：`Acad Enhanced Table`（画布 `Acad Enhanced Table Scope`）**仅用于包裹显式写了 `\acadrowhead` / `\acadmidrule` / `\acadbottomrule` 的修饰档微底增强表**（例如 `examples/tables/empirical_reg_sample.tex`）。普通的 LyX 原生三线表、以及未写 `\acadrowhead` 的普通 `esttab`/`modelsummary` 外部表，请**直接放在 `浮动体：表` 内，切勿包进 `Acad Enhanced Table`**。
> - **9/10 纯零 ERT 与手写微底表边界**：模块 10 项组件中的 9 项均可在 LyX 中完全零 ERT 点选完成；微底增强表在通过外部 `.tex` 子文档（Input）导入时同样零 ERT，仅当作者必须在 LyX 界面内手工编写带微底表头的增强表时（因 LyX 原生 Booktabs 无法在 `\toprule` 之前插入 `\acadtablecolor`），才需将 `tabularx` 代码放进 `Acad Enhanced Table` 内的 ERT 框（见示范文件表 2）。
> - **自动居中与齐边炭灰注记**：所有表格（含原生窄表）与单幅图形都会自动居中，且 `Acad Table Note` / `Acad Figure Note` 自动测算上方图表实际宽度并对称齐边，绝不超出图表边界；默认采用清晰耐印的深炭灰 `#3D3D3D`（如需纯黑，在导言区加 `\acadSetNoteColor{black}`；如需手工覆盖多图宽度，在注记前加 `\acadnotewidth{0.9\linewidth}`）。

---

### 场景三：LyX 2.3 & 2.4 通用横排宽表/宽图（补齐 LyX 2.3 短板）

LyX 2.3 未内置独立的横排页面模块；`acadpaper.module` 的 **`Acad Landscape`**（画布显示 `Acad Landscape Page`）内置按需 `pdflscape` 导言注入，**在 LyX 2.3 与 2.4 下均无需在导言区额外写 `landscape=true`**，直接零 ERT 使用。将内部表浮动体右键设置中的“位置（Placement）”勾选为 **`页面（Page of floats, p）`** 可让宽表在横排页上完美垂直居中，且页码会自动在物理纸张底缘居中直立排印：

```text
┌─ Acad Landscape Page ────────────────────────────────────────────────────┐
│  ┌─ 浮动体：表 (Float: Table，位置选 p；保持默认纵向！勿勾选“旋转浮动体”) ┐ │
│  │  [表 2:] 七组稳健性检验汇总 [标签: tab:wide]                           │ │
│  │  [Bilingual Caption (EN): Seven Robustness Checks]                   │ │
│  │  (居中插入 6–10 列宽表，或“插入 → 文件 → 子文档 Input”)                 │ │
│  │  [Table Note: 横排页自动隐藏纵页眉并将 PDF 旋转 90°，退出后自动复原。]    │ │
│  └──────────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────┘
```

> [!WARNING]
> 在 `Acad Landscape` 内部放入表或图浮动体时，**切勿勾选**浮动体右键设置里的“旋转浮动体（Rotate sideways）”，否则页面与表格会被叠加旋转两次导致版面错乱。

---

### 场景四：带嵌套子列表与原生交叉引用的算法框（`Acad Algorithm`）

1. 在新段落处，打开左上角**段落样式下拉栏**，展开 **`Acadpaper`** 分类并选择 **`Acad Algorithm`**。
2. 在自动出现的 `Algorithm Title` 红框内填入算法标题（如 `交叉拟合双稳健估计流程`）。
   - **推荐零 ERT 原生标签法**：直接在 `Algorithm Title` 红框末尾点击 **`插入 → 标签...`（Insert → Label）**，填入 `alg:main`；这样该标签就会自动绑定到“算法 1”并直接出现在 LyX 的 **`插入 → 交叉引用`** 列表中供鼠标点选，跨页算法续页标题也会自动安全剔除该标签避免重复定义！
   - **备选参数法**：也可将光标停在第 1 步段落内，通过 **`插入 → Algorithm Label`** 填入 `alg:main`（注意勿在步骤 1 正文中直接放原生标签，否则会绑定到步骤序号而非算法序号）。
3. 直接输入第 1 步文字，按 **`Enter`** 即自动生成第 2 步（编号由模块自动连续递增）。
4. 若某一步下需要列出要点子项：回车后按 **`Tab` 键**（或点击工具栏“增加列表深度”），再把该行段落样式切换为普通 **`项目符号列表（Itemize）`** 即可原生嵌套，完成后按 `Shift + Tab` 回到算法主步骤（若 LyX 回到主步骤时自动弹出多余的空 `Algorithm Title` 红框，直接退格删去该空框即可，保留第 1 步里的标题）。

---

### 场景五：结构化英文摘要与克制要点框

- **英文摘要（`Acad English Abstract`）**：
  - 在参考文献之后点击 **`插入 → 自定义插入件 → Acad English Abstract`**。
  - 依次填写自动弹出的 `English Title`、`Keywords`、`Classification` 三个红框；**社会科学等无分类号稿件只需把 `Classification` 红框留空**，导出时即自动隐藏分类行。
  - `Class Label` 留空时默认显示 **`Classification`**；**经济学稿件请将光标留在框内，点击 `插入 → Class Label` 填入 `JEL Classification`**（管理学可填 `CLC / Document Code`，社科可填 `Subject Area`）。
- **克制要点框（`Acad Callout`）**：
  - 点击 **`插入 → 自定义插入件 → Acad Callout`**，填入 `Callout Title` 后可自由书写多个段落（支持自然跨页），切换五套版式自动适配左细线、对称缩进左浅灰细线（`minimal`）或 2%–4.5% 微底风格。

---

## 6. 增强模板 10/10 全组件效果预览

下图由 [`templates/lyx/paper_enhanced_xelatex.lyx`](../templates/lyx/paper_enhanced_xelatex.lyx) 直接经 **LyX + XeLaTeX** 导出渲染（`layout=oxford, ornament=refined`，完整演示模块全部 10 项可视化组件，LyX 2.3.5.2 与 2.4.4 均零警告通过）：

![LyX 增强模块 10 项组件实拍渲染预览](../examples/gallery/07_lyx_enhanced_module.png)

---

## 7. LyX 常见操作误区与排障速查表

| 问题现象 | 常见原因 | 解决方法 |
|---|---|---|
| 复制了 `acadpaper.module` 但在“模块”列表里看不到 | 放错目录，或未执行“重新配置”与重启 | 先通过 `帮助 → 关于 LyX` 核对真实 `用户目录/layouts/`；复制后执行 `工具 → 重新配置` 并**彻底重启 LyX** |
| 插入 `Acad Statement` 或 `Acad Blind Redact` 后找不到 `Blind Flag` / `Replacement` 框 | 可选参数在 LyX 中默认隐藏 | 将光标停在插入件**内部**，点击顶部菜单 **`插入 → Blind Flag`**（或 `插入 → Replacement`）呼出输入框 |
| `Acad Table Note` 或 `Acad BiCaption` 跑到表格外面去了 | 光标放到了浮动体框外 | 务必将两者放在 `浮动体：表` 的红色外框**内部**，按“标题 → 双语副题 → 表身 → 表注”顺序排列 |
| 普通原生表格套进 `Acad Enhanced Table` 后三线间距发紧 | `Acad Enhanced Table` 仅用于含 `\acadrowhead` 的微底增强表 | 解散外层 `Acad Enhanced Table` 框，普通表直接留在 `浮动体：表` 内即可 |
| 横排宽表方向歪了或报错 | 勾选了浮动体“旋转（Sideways）” | 取消勾选“旋转浮动体”，仅保留外层 `Acad Landscape` |
| 导出报 `Command \iint already defined` 或数学符号冲突 | LyX 数学选项中未关闭 `esint`/`amssymb` | 在 `文档 → 设置 → 数学选项` 中将 `amsmath`、`amssymb`、`mathtools`、`esint` 全部设为 `不加载` |
| 导出 PDF 报 `Option clash for package geometry / hyperref` | 取消勾选了 `默认边距` 或勾选了 LyX 的超链接支持 | 在 `文档 → 设置 → 页边距` 中**保持勾选 `默认边距`**，在 `PDF 属性` 中取消勾选 `使用 Hyperref 支持` |
| 导出时提示文献处理器错误或引文为空 | `Biblatex` 模板下未安装或未选用 `biber` | 在 `文档 → 设置 → 参考文献` 中确认“处理器”设为 **`biber`**（或切回 `Natbib` + `bibtex`），且导言区不要硬写矛盾的 `bib=` |
| 外部 `esttab` 表导入后 `S` 列或 `\sym` 报错 | 导言区未加载 `siunitx`、缺 `\sym` 定义，或非数字单元格未加 `{...}` | 在导言区加入 `\usepackage{siunitx}` 与 `\providecommand{\sym}[1]{#1}`，并给 `S` 列里的表头与中文单元格加花括号 |
| 本机已装正版 `MinionPro` 想在 LyX 中启用 | 无需单独模板 | 直接在 `paper_xelatex.lyx` 或 `paper_pdflatex.lyx` 导言区将 `font=libertinus` 改为 `font=minion` 即可（本仓库与压缩包不含任何商业字体文件） |
