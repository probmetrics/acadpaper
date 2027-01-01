# LyX 使用指南

[首页](../README.md) · [LaTeX 使用指南](user-guide.md) · [版式与参数说明](layouts.md) · [字体配置说明](fonts.md)

`acadpaper` 同时兼容 **LyX 2.3 与 LyX 2.4**，提供两种使用方式：

1. **免装模块的基础模板（推荐初次使用）**：解压对应压缩包后双击 `.lyx` 文件即可导出 PDF。无需安装任何 LyX 模块，文中也不含原始 TeX 代码框（ERT，即 Evil Red Text），即可完成绝大多数常规学术论文内容（标题、摘要、三级标题、公式、原生定理、三线表、引文与附录）。
2. **可选增强模块（`acadpaper.module`）**：一次安装后，即可在 LyX 界面中通过菜单插入 **10 项投稿与实证组件**。具体涵盖算法框、结构化英文摘要、表注与图注、浅底表头表格环境与双语图表标题，以及双盲行内匿名替换、适用于 LyX 2.3/2.4 的横向宽表页面、文末声明和要点框。

> **跨版本实测说明**：全部基础模板与可选增强模块（`acadpaper.module`）的导出与另存后重新导出，都在 **Windows 11 + LyX 2.4.4** 与 **Windows 11 + LyX 2.3.5.2** 独立新建的用户目录中测试通过，未产生警告。

### 按需要查阅

| 想完成的事 | 从这里开始 |
|---|---|
| 解压打开基础模板、切 11 种版式，并做 5 分钟 LyX 练习 | [第 1 节：基础模板快速上手](#1-基础模板免装模块快速上手) |
| 安装 `acadpaper.module` 并启用 10 项菜单组件 | [第 2 节：安装可选增强模块](#2-安装可选增强模块acadpapermodule) |
| 调出隐藏的可选参数红框、用 `Alt+X` 命令条或撤销外框 | [第 3 节：参数框与三种插入方法](#3-lyx-必填参数与可选参数操作方法) |
| 对照查找 10 项组件的中英文菜单入口与编辑区标签 | [第 4 节：10 项组件菜单速查表](#4-10-项可视化组件菜单速查表中英文对照) |
| 切换双盲、导入 Stata/R 表、排横向宽表、算法与英文摘要 | [第 5 节：五类科研场景步骤图](#5-五类科研场景操作步骤附嵌套结构图) |
| 看增强模块实际导出效果、排查常见报错或发给 LyX 2.3 合作者 | [第 6 节：组件渲染预览](#6-增强模板全部-10-项组件渲染预览) · [第 7 节：报错排查与核对清单](#7-lyx-常见操作误区与排查速查表) |

---

## 目录

1. [基础模板：免装模块快速上手](#1-基础模板免装模块快速上手)
2. [安装可选增强模块（`acadpaper.module`）](#2-安装可选增强模块acadpapermodule)
3. [LyX 必填参数与可选参数操作方法](#3-lyx-必填参数与可选参数操作方法)
4. [10 项可视化组件菜单速查表（中英文对照）](#4-10-项可视化组件菜单速查表中英文对照)
5. [五类科研场景操作步骤（附嵌套结构图）](#5-五类科研场景操作步骤附嵌套结构图)
6. [增强模板全部 10 项组件渲染预览](#6-增强模板全部-10-项组件渲染预览)
7. [LyX 常见操作误区与排查速查表](#7-lyx-常见操作误区与排查速查表)

---

## 1. 基础模板：免装模块快速上手

请前往 **[GitHub Releases 页面](https://github.com/probmetrics/acadpaper/releases/latest)** 下载对应压缩包并解压（不要点击仓库主页的 `Code → Download ZIP`），仓库源文件路径如下：

- **XeLaTeX（全平台首选）**：[`templates/lyx/paper_xelatex.lyx`](../templates/lyx/paper_xelatex.lyx)（压缩包 `acadpaper-lyx-xelatex-v1.2.0.zip`，根目录包含 `paper_xelatex.lyx`、`paper_enhanced_xelatex.lyx`、`refs.bib` 与全部 15 个 `.sty` 文件，默认导出 `PDF (XeTeX)`）
- **pdfLaTeX（仅限 Windows 本机）**：[`templates/lyx/paper_pdflatex.lyx`](../templates/lyx/paper_pdflatex.lyx)（压缩包 `acadpaper-lyx-pdflatex-v1.2.0.zip`，默认导出 `PDF (pdflatex)`；macOS 与 Linux 请选 XeLaTeX 版）

> **文件格式与目录提示**：基础模板统一以 LyX 2.3 的文件格式版本号 `\lyxformat 544` 发布，LyX 2.3 与 2.4 均可直接打开。在 LyX 2.4 中直接保存后，文件格式会升级为 `\lyxformat 620`；需要发回给 LyX 2.3 合作者编辑时，点击 **`文件 → 导出 → LyX 2.3.x`** 即可。另外，参考文献库 `refs.bib` 属于单篇稿件文件，需与当前 `.lyx` 放在同一目录（不随 TDS 全局安装）；如果未做 TDS 全局安装，将 `.lyx` 移到其他文件夹时，也请把同目录的 15 个 `acadpaper*.sty` 文件一并复制过去。

**先分清三件东西的分工**（换电脑、新建空白稿或排错时先确认问题在哪一层）：

| 组成部分 | 负责什么 | 存放位置 |
|---|---|---|
| **`.lyx` 基础/增强模板** | 论文正文结构、文档设置与参考文献菜单选项 | 论文所在工作目录（与 `refs.bib` 在同一目录） |
| **`acadpaper.module`（可选）** | 告诉 LyX 菜单里显示哪 10 项组件、编辑区怎样呈现红框 | LyX 用户目录的 `layouts/` 文件夹（全机一次安装） |
| **15 个 `acadpaper*.sty`** | 决定最终导出 PDF 的版式、配色、字体、页眉与双盲清理 | 与 `.lyx` 在同一目录，或经 TDS 全局装入 `TEXMFHOME` |

### 1.1 切换十一种版式组合与论文元数据（无需改动正文）
打开 LyX 菜单 **`文档 → 设置 → LaTeX 导言区`（Document → Settings → LaTeX Preamble）**，只需修改 `layout=...`、`ornament=...` 或 `\acadsetup{...}` 中的字段：

```latex
% 示例：切换为瑞士风格修饰版（开启双盲审稿加 anonymous=true；传统“宋体+黑体+楷体”改 cjkfont=songhei；单独改用传统楷体加 kaifont=kaiti；本机 Adobe 中文字体改 cjkfont=adobe）
\usepackage[lyx,layout=swiss,ornament=refined,cjkfont=auto,font=libertinus]{acadpaper}

\acadsetup{
  shorttitle     = {页眉左侧短题名},
  subtitle       = {副标题（留空隐藏）},
  affiliation    = {1. 示例大学经济学院\quad 2. 示例大学管理学院},
  authornote     = {本文获某基金资助，感谢研讨会学者的宝贵意见。},
  keywords       = {政策评估；双重差分；福利分析},
  jel            = {C14, C88},
  classification = {F224.0},
  documentcode   = {A}
}
```

正文中的标题、作者与脚注、摘要、三级标题、公式、原生定理、白底三线表、参考文献及菜单 **`文档 → 开始附录`（Document → Start Appendix Here）** 均无需修改。

### 1.2 基础模板的关键设置（新建空白文档时请照此核对）
- **文档类与字体设置**：文档类选 `ctex-article`，自定义类选项填 `UTF8,fontset=none`，基本字号 `11pt`，纸张 `A4`，行距保持 **`单一（Single）`**（正文行距由 `acadpaper` 统一设置，不要在 LyX 内改选 1.5 倍行距）。在 **`文档 → 设置 → 字体`** 中，XeLaTeX 需勾选 **`使用非 TeX 字体`（Use non-TeX fonts）** 并将默认输出格式设为 `PDF (XeTeX)`；pdfLaTeX 保持**取消勾选**并设为 `PDF (pdflatex)`。
- **数学选项（避免宏包冲突）**：在 **`文档 → 设置 → 数学选项`（Math Options）** 中，将 **`amsmath`、`amssymb`、`mathtools`、`esint`** 四项均设为 **`不加载`（Do not load）**，统一交由 `acadpaper` 按顺序加载。这样可以避免 LyX 提前加载 `amssymb` 或 `esint`，导致与 `unicode-math`、`newtxmath` 发生符号重定义冲突。
- **语言与引号设置**：保持全文语言为 **`简体中文`**，不要在正文中通过“文字样式 → 语言”把英文词句局部切换为 `English`。局部切换语言会触发 LyX 自动加载 `babel` 或 `polyglossia`，干扰中英文间距和中文标题名称；英文词句直接在中文语言下输入即可。引号样式在模板中已预设为中文弯引号（`cjk`）。
- **页边距与 PDF 属性**：在 **`页边距`（Page Margins）** 中**保持勾选 `默认边距`（Default Margins）**，使 LyX 不额外输出 `\usepackage{geometry}`；在 **`PDF 属性`（PDF Properties）** 中取消勾选 **`使用 Hyperref 支持`（Use Hyperref Support）**，交由 `acadpaper` 在文献宏包之后统一加载以避免选项冲突。
- **定理与假说模块**：基础模板启用内置 **`AMS 定理（按类型编号）`** 与 **`AMS 扩展定理（按类型编号）`**（也兼容共享编号或按节编号版本），15 种定理类环境及证明（共 16 项，含 `公理`、`条件`、`猜想`、`断言`、`事实`、`记号`、`问题` 等）都已中文化并适配当前版式。遵循 `ctexart` 与 `amsthm` 习惯，**假设、定理、命题、引理、推论、公理、条件、猜想、断言与事实**的正文默认排印**楷体**（可用 `thmfont=song` 改为宋体，或用 `kaifont=kaiti` 单独切换为传统中易楷体），**定义（`Definition`）、例、注记、记号、问题与证明（`Proof`）**保持正文宋体。此外，在 `lyx=true` 下 `acadpaper` 已内置 `hypothesis`（别名 `hyp`）假说环境，管理学与社会科学作者只需点击 **`插入 → TeX 代码`**（快捷键 `Ctrl+L`）填入 `\begin{hypothesis}...\end{hypothesis}`，无需手写 `\newtheorem`。
- **参考文献（预设国标作者—年份）**：基础模板已在 **`文档 → 设置 → 参考文献`** 中预设 **`Biblatex` + 样式 `gb7714-2015ay` + 处理器 `biber`**（选项 `maxcitenames=2,mincitenames=1`），中文两位作者自动排为“陈致远和周文博”，英文三位作者自动排为“Miller et al.”，且无 `[1]` 序号。若习惯使用 `Natbib` 或手动编写文献，可在同一菜单自由切换，同时不要在导言区手动写入与菜单设置冲突的 `bib=`。

### 1.3 五分钟 LyX 上手练习
首次打开 `paper_xelatex.lyx` 后，先执行 **`文件 → 另存为`** 保存一份副本，花五分钟做以下四步练习即可摸清 LyX 操作习惯：
1. **改标题并预览**：直接修改正文首行“标题”文字，按 **`Ctrl+R`** 首次生成 PDF（后续修改按 **`Ctrl+Shift+R`** 快速更新），确认封面标题与页眉同步更新。
2. **导言区换版式**：打开 **`文档 → 设置 → LaTeX 导言区`**，把 `layout=academy,ornament=auto` 改为 `layout=swiss,ornament=refined`，点击确定后按 `Ctrl+Shift+R` 刷新，确认正文一字未改而节标题外侧出现深蓝灰色短竖条 `▌`。
3. **打开代码预览栏核对输出**：点击 **`视图 → 代码预览栏`**（View → Code Preview Pane），将光标点进任意定理、引文或表格段落，可直接看到 LyX 实际导出的 LaTeX 代码；日后排错时这是最快的核对工具。
4. **练习套用与撤销外框（装好可选模块后）**：在增强模板中，选中一段文字插入 `Acad Blind Redact` 后，若想去掉外框但保留里面文字，把光标停在框内右键选择 **`解散（Dissolve Inset）`**（或在 `Alt+X` 命令条输入 `inset-dissolve`），不要直接按 `Delete` 误删整段文字。

---

## 2. 安装可选增强模块（`acadpaper.module`）

如果需要在 LyX 界面中通过菜单插入算法框、英文摘要、表注图注与双语图表标题，或使用双盲行内匿名替换、横向宽表页面、文末声明与要点框，按以下三步安装 `acadpaper.module` 即可：

1. **找到 LyX 用户目录下的 `layouts/` 文件夹**：
   - 在 LyX 菜单点击 **`帮助 → 关于 LyX`（Help → About LyX）**，查看其中的 **`用户目录`（User directory）** 路径：
     - **Windows**：通常为 `C:\Users\<用户名>\AppData\Roaming\LyX2.4\layouts\`（LyX 2.3 为 `...\LyX2.3\layouts\`）
     - **macOS**：通常为 `~/Library/Application Support/LyX-2.4/layouts/`（LyX 2.3 为 `LyX-2.3`）
     - **Linux**：通常为 `~/.lyx/layouts/`
   - 将 [`templates/lyx/modules/acadpaper.module`](../templates/lyx/modules/acadpaper.module)（LyX 发行压缩包的 `optional-module/` 目录内也附有该文件）复制到上述 `layouts/` 目录中。
2. **重新配置并重启 LyX**：
   - 点击菜单 **`工具 → 重新配置`（Tools → Reconfigure）**，待弹窗提示完成后**完全退出并重新启动 LyX**。
3. **在文档中启用模块**：
   - 打开 `.lyx` 文档，进入 **`文档 → 设置 → 模块`（Document → Settings → Modules）**，在可用列表中选中 **`Acadpaper Enhanced Components`**，点击 **`添加`（Add）** 并 **`确定`**。
   - 也可直接打开包含全部 10 项组件的示例模板 [`templates/lyx/paper_enhanced_xelatex.lyx`](../templates/lyx/paper_enhanced_xelatex.lyx) 对照查看。在 `acadpaper-lyx-xelatex-v1.2.0.zip` 独立压缩包中，`paper_enhanced_xelatex.lyx` 已直接位于压缩包根目录（与 `refs.bib` 和全部 15 个 `.sty` 在同一目录）；装好 `optional-module/acadpaper.module` 并重新配置后，直接在该目录打开并导出即可，无需移动文件（不要将其移入 `optional-module/` 子目录）。

---

## 3. LyX 必填参数与可选参数操作方法

**三种插入组件的方法（按日常效率排序）**：
1. **复制已有现成整块（最稳）**：直接从 `paper_enhanced_xelatex.lyx` 复制完整的表浮动体、算法或英文摘要外框再改文字，不易漏掉嵌套层级。
2. **通过图形菜单插入**：使用左上角段落样式下拉栏（`Acad Algorithm`）或顶部 **`插入 → 自定义插入件`**（其余 9 项组件）。
3. **用 `Alt+X` 命令条直接输入（熟练后最快）**：按 `Alt+X` 打开窗口底部的命令条，输入 `flex-insert Acad_Callout`、`flex-insert Acad_Blind_Redact`、`flex-insert Acad_Table_Note` 等指令（完整内部名称见第 4 节速查表），按回车即可插入；输入 `inset-dissolve` 可去掉当前外框并保留正文。

初次使用 LyX 自定义模块时，最常见的问题是找不到可选参数输入框。了解以下两条规则，填写参数时会顺手很多：

> [!IMPORTANT]
> **必填参数会自动弹出红色输入框；可选参数默认隐藏，需通过菜单“插入”手动调出。**

- **必填参数（自动出现）**：插入 `Acad Callout`、`Acad Statement`、`Acad English Abstract` 或切换到 `Acad Algorithm` 段落样式时，LyX 会自动在开头生成带标签的红色输入框（如 `Algorithm Title`、`Statement Title`、`English Title`、`Keywords`、`Classification`）。直接填写内容后，按右方向键 `→` 跳出参数框即可继续输入正文。
- **可选参数（手动调出）**：算法标签 `Algorithm Label`、盲审隐藏开关 `Blind Flag`、匿名替代文字 `Replacement`、表注图注前缀 `Prefix`、双语标题自定义编号 `Custom Label`、英文摘要分类名 `Class Label` 默认隐藏，以保持编辑界面整洁。需要填写时按两步操作：
  1. 先将光标停留在对应插入件或算法段落内部；
  2. 点击顶部菜单 **`插入`（Insert）**（或在插入件内部右键点击），即可看到对应的参数项（如 **`插入 → Blind Flag`**、**`插入 → Algorithm Label`**、**`插入 → Replacement`**、**`插入 → Prefix`**、**`插入 → Custom Label`**、**`插入 → Class Label`**）。点击后弹出红色输入框，填完按 `→` 返回内容区即可。

---

## 4. 10 项可视化组件菜单速查表（中英文对照）

安装并启用 `Acadpaper Enhanced Components` 后，10 项组件分布在以下菜单位置（LyX 2.4 英文菜单为单数 `Insert → Custom Inset`，LyX 2.3 为复数 `Insert → Custom Insets`，中文版均为 `插入 → 自定义插入件`）。下表同时列出**菜单项名称**与插入后的**编辑区显示标签**，方便对照查找：

| 编号 | 菜单项名称（编辑区显示标签） | 操作入口（中文菜单 / 英文菜单） | `Alt+X` 命令条指令 | 必填参数（自动弹出） | 可选参数（`插入 → ...` 或右键调出） | 对应 LaTeX 对象 |
|---|---|---|---|---|---|---|
| 1 | `Acad Algorithm` | **左上角段落样式下拉栏** → `Acadpaper` → `Acad Algorithm` | `layout Acad_Algorithm` | `Algorithm Title` | `Algorithm Label`（也可直接在 `Algorithm Title` 内插入原生标签） | `acadalgorithm` |
| 2 | `Acad English Abstract` | `插入 → 自定义插入件 → Acad English Abstract`<br>`Insert → Custom Inset(s) → Acad English Abstract` | `flex-insert Acad_English_Abstract` | `English Title`、`Keywords`、`Classification`（留空隐藏） | `Class Label`（默认 `Classification`，经济学请填 `JEL Classification`） | `acadenabstract` |
| 3 | `Acad Table Note`<br>（编辑区显示 `Table Note`） | `插入 → 自定义插入件 → Acad Table Note`<br>`Insert → Custom Inset(s) → Acad Table Note` | `flex-insert Acad_Table_Note` | — | `Prefix`（默认“注”） | `\acadtablenote` |
| 4 | `Acad Figure Note`<br>（编辑区显示 `Figure Note`） | `插入 → 自定义插入件 → Acad Figure Note`<br>`Insert → Custom Inset(s) → Acad Figure Note` | `flex-insert Acad_Figure_Note` | — | `Prefix`（默认“注”） | `\acadfignote` |
| 5 | `Acad Enhanced Table`<br>（编辑区显示 `Acad Enhanced Table Scope`） | `插入 → 自定义插入件 → Acad Enhanced Table`<br>`Insert → Custom Inset(s) → Acad Enhanced Table` | `flex-insert Acad_Enhanced_Table` | — | — | `acadenhancedtable`（**仅包裹含 `\acadrowhead` 的浅底表头表格**） |
| 6 | `Acad Blind Redact`<br>（编辑区显示 `Blind Redact`） | **先选中正文文字** → `插入 → 自定义插入件 → Acad Blind Redact`<br>`Insert → Custom Inset(s) → Acad Blind Redact` | `flex-insert Acad_Blind_Redact` | — | `Replacement`（默认“【匿名隐去】”） | `\acadblind` |
| 7 | `Acad Landscape`<br>（编辑区显示 `Acad Landscape Page`） | `插入 → 自定义插入件 → Acad Landscape`<br>`Insert → Custom Inset(s) → Acad Landscape` | `flex-insert Acad_Landscape` | — | — | `acadlandscape`（自动加载 `pdflscape`） |
| 8 | `Acad BiCaption`<br>（编辑区显示 `Bilingual Caption (EN)`） | `插入 → 自定义插入件 → Acad BiCaption`<br>`Insert → Custom Inset(s) → Acad BiCaption` | `flex-insert Acad_BiCaption` | — | `Custom Label`（默认自动生成 `Table N` / `Figure N`） | `\acadbien` |
| 9 | `Acad Statement` | `插入 → 自定义插入件 → Acad Statement`<br>`Insert → Custom Inset(s) → Acad Statement` | `flex-insert Acad_Statement` | `Statement Title`（如“致谢”） | `Blind Flag`（填 `blindhide` 随盲审隐藏） | `acadstatement` |
| 10 | `Acad Callout` | `插入 → 自定义插入件 → Acad Callout`<br>`Insert → Custom Inset(s) → Acad Callout` | `flex-insert Acad_Callout` | `Callout Title` | — | `acadcallout` |

---

## 5. 五类科研场景操作步骤（附嵌套结构图）

### 场景一：双盲评审切换（行内自引替换 + 致谢整块隐藏）

1. **正文行内自引匿名替换**：
   - 在正文中正常写完公开文字，例如 `作者前期研究（2025）`。
   - 鼠标拖选这几个字，点击 **`插入 → 自定义插入件 → Acad Blind Redact`**（编辑区显示 `Blind Redact`），文字即被放入行内替换框，并自动保留周围的加粗或斜体格式；将其放在节标题中时，PDF 书签也会同步输出匿名替代文字。
   - 如需自定义替代文字（默认输出 `【匿名隐去】`）：将光标留在框内，点击 **`插入 → Replacement`**，输入 `【匿名文献，2025】`。
2. **文末声明设置盲审隐藏**：
   - 新起一段，点击 **`插入 → 自定义插入件 → Acad Statement`**。
   - 在自动弹出的 `Statement Title` 红框内填入 `致谢与资助声明`，按 `→` 写出致谢正文。
   - 光标留在声明框内部，点击 **`插入 → Blind Flag`**，在红框内输入精确字样 **`blindhide`**（拼错会直接报错以防致谢泄露）。
   - 再插入第二个 `Acad Statement`（如 `数据与代码可获取性`），**不加** `Blind Flag`，使其在双盲审稿版本中正常显示。
3. **审稿版与定稿版切换**：
   - 打开 **`文档 → 设置 → LaTeX 导言区`**，在 `\usepackage[...]{acadpaper}` 中加上 `,anonymous=true`，导出即为双盲审稿 PDF（自动隐藏作者、单位、`\thanks`、`authornote`、宏包写入的 PDF 文档属性、行内及书签中的自引文字与 `blindhide` 声明；送审前仍建议通读 PDF 正文、书签与文档属性）。录用定稿时改为 `anonymous=false` 或删去该项即可。

---

### 场景二：直接导入 Stata `esttab` / R `modelsummary` 回归表与 `acadfig-stata` 插图

**实证回归表（免手工抄录，随统计脚本自动更新）**：
1. 在导言区按需加入 `\usepackage{siunitx}`（用于对齐小数点、圆括号标准误、方括号 `[t/p 值]` 与 `***` 星号）；若直接导入 Stata `esttab ... fragment` 文件，建议再加一行 `\providecommand{\sym}[1]{#1}`。
2. 用 Stata `esttab` 或 R `modelsummary`（使用 `kableExtra` + `booktabs` 后端，不要用 `tabularray`）导出不含外层 `table` 环境的表格主体片段（如 `tables/reg_main.tex`，完整导出脚本见 [LaTeX 使用指南第 6.2 节](user-guide.md#62-多面板回归表siunitx-对齐与-statar-导出脚本)）。
3. 在 LyX 中点击 **`插入 → 浮动体 → 表`（Insert → Float → Table）**，按如下上下顺序在表浮动体内部插入组件。操作时注意两点：第一，`Acad BiCaption` 要放在 `[表 1:]` 标题框**外部紧接其后**，不要嵌套进中文标题框内；第二，选择 `.tex` 子文档时，在文件选择框右下角将文件类型从 `LyX 文档` 切换为 **`所有文件 (*.*)`** 即可看到 `.tex` 文件。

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

**实证插图（配合 `AcadPub Suite` 中的 `acadfig-stata` 工具）**：
点击 **`插入 → 浮动体 → 图`（Insert → Float → Figure）**，按如下顺序嵌套：

```text
┌─ 浮动体：图 (Float: Figure) ─────────────────────────────────────────────┐
│  1. 插入 → 图形 (Insert → Graphics) → 选择 acadfig-stata 导出的 PDF/PNG   │
│  2. [图 1:] 动态处理效应估计结果 [标签: fig:event]                         │
│  3. [Bilingual Caption (EN): Dynamic Treatment Effect Estimates]        │
│  4. [Figure Note: 图形由 acadfig-stata 导出，误差棒为 95% 置信区间。]      │
└─────────────────────────────────────────────────────────────────────────┘
```

> **使用注意事项**：
> - **不要用 `Acad Enhanced Table` 包裹普通表格**：`Acad Enhanced Table`（编辑区显示 `Acad Enhanced Table Scope`）**只用于包裹写了 `\acadrowhead`、`\acadmidrule` 与 `\acadbottomrule` 的修饰版浅底表头表格**（在仓库中位于 `examples/tables/empirical_reg_sample.tex`，在 LyX 发行压缩包中位于 `optional-module/empirical_reg_sample.tex`）。普通 LyX 原生三线表以及未写 `\acadrowhead` 的外部 `esttab`、`modelsummary` 表格，直接放入 `浮动体：表` 内即可，不要套用 `Acad Enhanced Table`。
> - **无需 ERT 的范围与例外**：模块的 10 项组件中，有 9 项可在 LyX 中完全通过点选完成；浅底表头表格在通过外部 `.tex` 子文档（Input）导入时同样不需要 ERT。仅当作者需要在 LyX 界面内手工编写浅底表头表格时（因 LyX 原生 Booktabs 表格无法在 `\toprule` 之前插入 `\acadtablecolor`），才需将 `tabularx` 代码写入 `Acad Enhanced Table` 内的 ERT 框（可参照示例模板表 2）。
> - **图表对齐与深灰色注记**：表格（含窄表）与单幅插图的居中或左右对齐，由浮动体内部的段落对齐方式决定；`Acad Table Note` 与 `Acad Figure Note` 会自动测量上方图表的实际宽度与水平位置，并与图表左右边界对齐，不超出图表宽度。注记默认采用深灰色（`oxford` 与 `moss` 为 `#3D3D3D`，`minimal` 为 `#3B3B3B`，全局默认 `academy` 以及 `classic`、`swiss` 随色板使用配套深灰色）；若期刊要求纯黑，可在导言区加 `\acadSetNoteColor{black}`；如需手动指定多图注记宽度，可在注记前加 `\acadnotewidth{0.9\linewidth}`。

---

### 场景三：LyX 2.3 与 2.4 通用横向宽表与宽图

LyX 2.3 未内置独立的横向页面模块。`acadpaper.module` 的 **`Acad Landscape`**（编辑区显示 `Acad Landscape Page`）会自动在导言区按需加载 `pdflscape`，**在 LyX 2.3 与 2.4 下都无需手工填写 `landscape=true`**。将内部表浮动体右键设置中的“位置（Placement）”设为 **`页面（Page of floats, p）`**，宽表即可在横向页垂直居中，页码自动排印在横向页面底边居中位置（方向与宽表一致）：

```text
┌─ Acad Landscape Page ────────────────────────────────────────────────────┐
│  ┌─ 浮动体：表 (Float: Table，位置选 p；保持默认纵向！不要勾选“旋转浮动体”) ┐ │
│  │  [表 2:] 七组稳健性检验汇总 [标签: tab:wide]                           │ │
│  │  [Bilingual Caption (EN): Seven Robustness Checks]                   │ │
│  │  (居中插入 6–10 列宽表，或“插入 → 文件 → 子文档 Input”)                 │ │
│  │  [Table Note: 横向页自动隐藏纵向页眉并将 PDF 旋转 90°，退出后自动复原。]  │ │
│  └──────────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────┘
```

> [!WARNING]
> 在 `Acad Landscape` 内部放置表格或图形浮动体时，**不要勾选**浮动体右键设置里的“旋转浮动体（Rotate sideways）”，否则页面与表格会被旋转两次导致版面错乱。

---

### 场景四：带嵌套子列表与原生交叉引用的算法框（`Acad Algorithm`）

1. 在新段落处打开左上角**段落样式下拉栏**，展开 **`Acadpaper`** 分类并选择 **`Acad Algorithm`**。
2. 在自动出现的 `Algorithm Title` 红框内填入算法标题（如 `交叉拟合双稳健估计流程`）。
   - **推荐原生标签法**：直接在 `Algorithm Title` 红框末尾点击 **`插入 → 标签...`（Insert → Label）**，填入 `alg:main`。该标签会自动绑定到“算法 1”，并出现在 LyX 的 **`插入 → 交叉引用`** 列表中供直接点选；算法跨页时，续页标题也会自动剔除该标签，避免重复定义。
   - **备选参数法**：也可将光标停在第 1 步段落内，通过 **`插入 → Algorithm Label`** 填入 `alg:main`。注意不要在步骤 1 正文中直接插入原生标签，否则会绑定到步骤序号而非算法编号。
3. 输入第 1 步文字后按 **`Enter`** 即自动生成第 2 步，编号连续递增。
4. 若某一步需要列出子要点：回车后按 **`Tab` 键**（或点击工具栏“增加列表深度”），再将该行段落样式切换为普通 **`项目符号列表（Itemize）`** 即可嵌套。完成后按 `Shift + Tab` 回到算法主步骤；若 LyX 回到主步骤时自动弹出多余的空 `Algorithm Title` 红框，直接退格删去该空框并保留第 1 步中的标题即可。

---

### 场景五：结构化英文摘要与要点框

- **英文摘要（`Acad English Abstract`）**：
  - 在参考文献之后点击 **`插入 → 自定义插入件 → Acad English Abstract`**。
  - 依次填写自动弹出的 `English Title`、`Keywords`、`Classification` 三个红框。社会科学等无分类号稿件只需将 `Classification` 红框留空，导出时会自动隐藏分类行。
  - `Class Label` 留空时默认显示 **`Classification`**；**经济学稿件请将光标留在框内，点击 `插入 → Class Label` 填入 `JEL Classification`**（管理学可填 `CLC / Document Code`，社会科学可填 `Subject Area`）。
- **要点框（`Acad Callout`）**：
  - 点击 **`插入 → 自定义插入件 → Acad Callout`**，填入 `Callout Title` 后可自由书写多段正文并支持跨页，外观随 6 套版式自动切换为左侧细线、对称缩进左侧浅灰细线（`minimal`）或浅色底纹样式。

---

## 6. 增强模板全部 10 项组件渲染预览

下图由 [`templates/lyx/paper_enhanced_xelatex.lyx`](../templates/lyx/paper_enhanced_xelatex.lyx) 经 **LyX 2.4.4 + XeLaTeX** 直接导出渲染（默认 `layout=academy, ornament=refined`，演示全部 10 项可视化组件，在 LyX 2.3.5.2 与 2.4.4 下均无警告通过）：

![LyX 增强模块 10 项组件渲染预览](../examples/gallery/07_lyx_enhanced_module.png)

---

## 7. LyX 常见操作误区与排查速查表

### 7.1 按四步排查常见问题
LyX 导出异常时，先判断问题出在哪一步再查表：
1. **第 1 步（菜单里找不到模块或组件）**：核对 `帮助 → 关于 LyX` 中的用户目录 `layouts/acadpaper.module`，确认已运行 `工具 → 重新配置`、重启 LyX 并在 `文档 → 设置 → 模块` 中点击了“添加”。
2. **第 2 步（LyX 能插，但导出的 TeX 代码不对）**：打开 **`视图 → 代码预览栏`**，核查插入件是否错放到浮动体外部、可选参数是否未填进红色参数框，或导言区是否写了与菜单冲突的 `bib=`。
3. **第 3 步（TeX / Biber 编译报错）**：点击 **`文档 → LaTeX 日志`** 查看第一条错误，重点对照第 1.2 节的数学 4 项不加载、`默认边距`、关闭 `Hyperref` 与 `biber` 设置。
4. **第 4 步（换电脑或发给合作者打不开）**：核对是否把 `refs.bib`、外部图表与 15 个 `acadpaper*.sty` 一并发送；合作者使用 LyX 2.3 时，须在 LyX 2.4 中通过 `文件 → 导出 → LyX 2.3.x` 降级保存。

### 7.2 常见操作误区与排查明细

| 问题现象 | 常见原因 | 解决方法 |
|---|---|---|
| 复制了 `acadpaper.module`，但在“模块”列表中看不到 | 放错目录，或未执行“重新配置”与重启 | 先通过 `帮助 → 关于 LyX` 核对真实的 `用户目录/layouts/` 路径；复制后执行 `工具 → 重新配置` 并**关闭并重新启动 LyX** |
| 插入 `Acad Statement` 或 `Acad Blind Redact` 后找不到 `Blind Flag` 或 `Replacement` 输入框 | 可选参数在 LyX 中默认隐藏 | 将光标停留在插入件内部，点击顶部菜单 **`插入 → Blind Flag`**（或 `插入 → Replacement`）调出输入框 |
| `Acad Table Note` 或 `Acad BiCaption` 跑到了表格外面 | 光标放到了浮动体框外 | 将两者放回 `浮动体：表` 的红色外框内部，按“标题 → 双语英文标题 → 表格主体 → 表注”顺序排列 |
| 普通原生表格套进 `Acad Enhanced Table` 后三线间距偏紧 | `Acad Enhanced Table` 仅用于含 `\acadrowhead` 的浅底表头表格 | 右键点击外层 `Acad Enhanced Table` 框并选择“解散”（Dissolve Inset），保留内部表格即可 |
| 横向宽表方向歪斜或报错 | 勾选了浮动体“旋转（Sideways）” | 取消勾选“旋转浮动体”，仅保留外层 `Acad Landscape` |
| 导出报 `Command \iint already defined` 或数学符号冲突 | LyX 数学选项中未关闭 `esint` 或 `amssymb` | 在 `文档 → 设置 → 数学选项` 中将 `amsmath`、`amssymb`、`mathtools`、`esint` 全部设为 `不加载` |
| 导出 PDF 报 `Option clash for package geometry / hyperref` | 取消勾选了 `默认边距`，或勾选了 LyX 的超链接支持 | 在 `文档 → 设置 → 页边距` 中**保持勾选 `默认边距`**，在 `PDF 属性` 中取消勾选 `使用 Hyperref 支持` |
| 导出时提示文献处理器错误或引文为空 | `Biblatex` 模板下未安装或未选用 `biber` | 在 `文档 → 设置 → 参考文献` 中确认“处理器”设为 **`biber`**（或改回 `Natbib` + `bibtex`），且导言区不要手动写入与菜单冲突的 `bib=` |
| 外部 `esttab` 表格导入后 `S` 列或 `\sym` 报错 | 导言区未加载 `siunitx`、缺少 `\sym` 定义，或非数字单元格未加 `{...}` | 在导言区加入 `\usepackage{siunitx}` 与 `\providecommand{\sym}[1]{#1}`，并将 `S` 列中的表头与中文单元格用花括号括起 |
| 本机已装正版 `MinionPro` 或 Adobe 中文字体，或想使用传统“宋体+黑体+楷体” | 无需单独模板 | 直接在 `paper_xelatex.lyx` 导言区改写选项即可：`cjkfont=songhei`（传统“宋体+黑体+楷体”，XeLaTeX 与 pdfLaTeX 通用）、`cjkfont=adobe`（XeLaTeX 下的 Adobe 宋体、黑体、楷体与仿宋）、`kaifont=kaiti`（仅将楷体切换为传统中易楷体）或 `font=minion`（仓库与压缩包不含任何商业字体文件） |

### 7.3 投稿与发给合作者前核对清单
1. 导出最新 PDF 从头翻看，核对图表顺序、双盲隐藏（正文、书签、文档属性）及占位文字是否已清理。
2. 如合作者使用 LyX 2.3，请通过 **`文件 → 导出 → LyX 2.3.x`** 另存后再发送。
3. 打包发送文件夹时，确认包含 `.lyx`、`refs.bib`、外部表格/图形文件，以及同版本的 15 个 `acadpaper*.sty`（使用增强组件时附带 `acadpaper.module`）。
