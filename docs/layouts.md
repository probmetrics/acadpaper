# 版式与参数说明

本文档说明 `acadpaper` v1.0.0 全部 **5 套版式（9 种有效组合）**、**9 套 sRGB 色板**、超链接配色模式、四类行距独立控制方法以及常用开关。完整命令写法与实证写作示例见 [LaTeX 使用指南](user-guide.md)。

---

## 1. 五套版式选择建议

| 稿件用途 | 推荐配置 | 版式与视觉特点 |
|---|---|---|
| 经济学、管理学与社会科学中文期刊投稿（默认） | `layout=oxford, ornament=minimal`（或 `refined`） | 居中衬线传统版式，标题下方设 32 mm 深红色短横线，节标题不加下划线 |
| 国内经管期刊传统配色（引文与内部交叉引用双色链接） | `layout=classic, ornament=refined`（或 `minimal`） | 以藏青色为主色的传统版式与双色链接；`refined` 配浅色底纹摘要框、定理框与节标题下细线，`minimal` 保持纯白底色并仅留左侧细线 |
| 工作论文传阅、讨论会打印与审稿批注 | `layout=minimal` | 独立无框封面页（居中排印“摘 要”），159 mm 版心与 1.39 倍行距，默认无页眉，无框 2 em 缩进定理（楷体）与证明（宋体） |
| 左对齐现代排版、政策评估与管理研究报告 | `layout=moss, ornament=minimal`（或 `refined`） | 页顶设 30% 与 70% 两段深绿色装饰横线，题头左对齐；修饰版为摘要、定理与要点框增加浅灰绿色底纹，并在一级节标题下方加通栏强调细线 |
| 图表密集、强调层级区分的现代论文 | `layout=swiss, ornament=minimal`（或 `refined`） | 黑体与宋体混排，一级节标题左缘外侧悬挂靛蓝色竖杠 `▌`；修饰版配浅灰蓝色表头与左对齐通栏定理标题带 |
| 黑白打印或完全无彩色投稿要求 | 任意 `layout` + `palette=mono`（或 `linkmode=black`） | `palette=mono` 将全稿所有配色转为灰度；`linkmode=black` 仅将超链接设为纯黑，保留版式装饰线颜色 |

---

## 2. 五套版式与九种有效组合参数表

默认选项为 `layout=oxford, ornament=auto, palette=auto`，默认启用 `oxford/minimal` 与 `oxblood` 色板。`minimal` 版式仅设简约一档；手动传入 `layout=minimal, ornament=refined` 时，宏包会发出警告并自动改用 `minimal/minimal`。

| 有效组合 | 左右 / 上 / 下边距（mm） | 正文行距倍率 | 页眉距 / 页脚距（pt） | 标题字号 / 行距（pt） | 主要视觉与结构特征 |
|---|---:|---:|---:|---:|---|
| `classic/refined` | 23.5 / 24.8 / 24.8 | 1.38 | 13 / 23 | 18.2 / 25.0 | 居中藏青粗宋体标题，摘要左侧 2.8 pt 竖线配浅色底纹，节标题下 0.60 pt 细线，页眉线 0.55 pt，正文颜色 `#1E242B` |
| `classic/minimal` | 23.5 / 24.8 / 24.8 | 1.38 | 13 / 23 | 18.2 / 25.0 | 保留藏青色标题层级与双色链接，取消背景底纹、外框与默认节标题下划线，仅保留左侧细线装饰（摘要 1.8 pt、假设 1.4 pt、定理 1.6 pt） |
| `minimal/minimal` | 25.5 / 23.8 / 24.0 | 1.39 | 关闭（开启时 11）/ 23 | 19.5 / 25.5 | 159 mm 版心与 1.39 倍行距（与 `oxford`、`moss` 统一），独立无框封面页（顶部留白 20 mm、居中“摘 要”、隐藏页眉页脚、主摘要后换页），假设与定理采用 2 em 缩进无框楷体，证明采用 2 em 缩进宋体，对称缩进加左侧浅灰细线要点框 |
| `oxford/minimal` | 25.5 / 22.8 / 23.0 | 1.39 | 13 / 22 | 17.4 / 24.0 | 居中衬线版式，标题下方设 32 mm × 0.80 pt 深红色短横线，91% 宽度无侧线摘要，节标题无下划线 |
| `oxford/refined` | 25.5 / 22.6 / 22.8 | 1.38 | 13 / 22 | 17.4 / 23.8 | 32 mm × 0.85 pt 深红色短横线，96% 宽度浅米色底纹中英文摘要（上下 0.85 / 0.55 pt 横线，无左右边线），节标题无下划线 |
| `moss/minimal` | 25.5 / 23.8 / 24.0 | 1.39 | 12 / 23 | 17.8 / 24.5 | 页顶 30% / 70% 两段深绿色装饰横线（1.8 / 0.45 pt），题头左对齐，一级节标题首行缩进 2 em |
| `moss/refined` | 25.5 / 22.8 / 23.0 | 1.38 | 13 / 22 | 17.6 / 24.5 | 页顶两段装饰横线（2.0 / 0.48 pt），一级节标题下方绘制通栏浅灰细线并在距左缘 2 em 处叠加 22 mm 深绿色强调段，摘要、定理与要点框采用浅灰绿色底纹 |
| `swiss/minimal` | 25.0 / 23.6 / 23.8 | 1.39 | 12 / 23 | 17.8 / 24.5 | 居中黑体标题，摘要上下 0.90 pt 纯黑横线，一级节标题编号对齐 2 em 基准线并在左缘外侧悬挂 2.5 pt 靛蓝色竖杠 `▌`，图表与算法标题以竖线分隔，定理采用白底左对齐标题带与中文括号附注 |
| `swiss/refined` | 25.0 / 22.8 / 23.0 | 1.38 | 13 / 22 | 17.6 / 24.5 | 摘要上下 0.95 pt 深灰黑色横线配浅灰蓝色底纹，一级节标题左缘外侧悬挂 2.6 pt 竖杠并配浅灰下划线，定理采用通栏左对齐浅灰标题带，要点框配浅灰蓝色底纹与左侧靛蓝色强调线 |

### 版式实测预览（XeLaTeX + 饮水字体 + Libertinus）

![Classic Minimal 首页与第二页](../examples/gallery/04_classic_minimal_p1_p2.png)

![Minimal 独立封面与正文](../examples/gallery/05_minimal_cover_and_body.png)

---

## 3. 九套 sRGB 色板与链接模式

默认 `palette=auto` 按版式自动选用色板：`classic -> navy`、`minimal -> ocean`、`oxford -> oxblood`、`moss -> moss`、`swiss -> indigo`。所有浅色底纹均直接以十六进制 sRGB 值定义，不通过与白色混色近似生成。

| `palette` | 主强调色 `acadaccent` | 深主色 `acaddeep` | 引文色 `acadcite` | 交叉引用色 `acadlink` | 摘要与定理底纹 `acadsurface` | 假设底纹 `acadasmpbg` | 表头与标题带 `acadband` | 中灰细线 `acadrule` |
|---|---|---|---|---|---|---|---|---|
| `navy` | `#1D4E89` | `#14253E` | `#1B4F72` | `#5C486B` | `#F8FAFC` | `#F9F8FB` | `#F1F5F9` | `#CBD5E1` |
| `pine` | `#286555` | `#21483F` | `#225B52` | `#6B513A` | `#F5F8F4` | `#F9F7F1` | `#EAF1EC` | `#BECFC4` |
| `plum` | `#795470` | `#55384E` | `#674460` | `#375F6A` | `#FBF7F9` | `#F3F7F7` | `#F1E9EE` | `#D7C8D2` |
| `graphite` | `#4C5962` | `#293039` | `#3D5360` | `#44464B` | `#FAFAFA` | `#F7F7F7` | `#EFF0F0` | `#BEC2C4` |
| `ocean` | `#1D4B66` | `#143549` | `#1D4B66` | `#4A4A68` | `#F7F9FA` | `#F9FAFB` | `#EEF2F5` | `#C7CFD4` |
| `oxblood` | `#6B1D2F` | `#4A1522` | `#6B1D2F` | `#4A3F55` | `#FAF7F6` | `#FAF9F7` | `#F3ECE9` | `#D5C9C4` |
| `moss` | `#2C4A35` | `#1E3325` | `#2C4A35` | `#5B4B3A` | `#F6F8F6` | `#F8FAF8` | `#EDF1EE` | `#C7CEC8` |
| `indigo` | `#334361` | `#1C1F22` | `#334361` | `#50445C` | `#F7F8F9` | `#F9FAFB` | `#EEF0F2` | `#C6CBCF` |
| `mono` | `#262626` | `#000000` | `#262626` | `#4D4D4D` | `#F7F7F7` | `#FAFAFA` | `#EFEFEF` | `#C4C4C4` |

### 链接与灰度规则
- `linkmode=auto`：`classic` 自动启用 `dual`（区分引文颜色与内部交叉引用颜色），其余版式启用 `mono`（统一采用引文色）。
- `linkmode=black`：仅将全部超链接文字改为纯黑 `#000000`，保留版式原有的装饰线与底纹颜色（例如 `oxford` 标题下方的 32 mm 深红色短横线仍保持 `#6B1D2F`）。
- `palette=mono`：将宏包绘制的全部彩色元素（包括装饰线、浅色底纹与链接）转为灰度。搭配 `linkmode=dual` 时呈 `#262626` 与 `#4D4D4D` 两档灰度；搭配 `linkmode=black` 时链接仍优先保持 `#000000`。

---

## 4. 标题缩进、页眉、四类行距与常用开关

### 标题缩进、字号适配与页眉
- 非居中一级节标题（`一、`）、二级节标题“（一）”（已按引擎修正全角左括号左侧留白）、三级节标题（`1.`）以及无框“证明：”“注”“例”，统一按正文首行缩进宽度 `2\ccwd`（`\parindent`）左对齐，与正文首行落在同一垂直基准线上。`swiss` 版式的竖杠 `▌` 悬挂在 `2\ccwd` 左侧外缘，不挤占节标题编号位置。
- 5 套版式都内置 `11pt` 与 `12pt` 两档字号阶梯。在默认 `11pt` 文档中，三级标题统一采用 `11.0pt` 以便与正文区分；切换至 `12pt` 文档类时，一、二、三级标题按比例同步放大，不会出现标题小于正文的情况。
- 页眉依据 LaTeX2e 原生位置记录机制判定：当参考文献或英文摘要从正文页下半部分开始排版时，该页页眉保持上半页正文章节名；仅当参考文献从页首开始（含自然换页）或在后续参考文献页时，页眉切换为“参考文献”。跨页 `longtable` 以及附录中以无编号节（`\section*`）开头的页面，页眉均按页首位置判定；同一页同时出现附录 A 与附录 B 时，页眉显示页首的“附录 A”。
- 通过 `runninghead=false` 可关闭任意版式的页眉与页眉线；`oxford` 与 `minimal` 版式按视觉规范不设节标题下划线，手动传入 `sectionrule=true` 时宏包会告警并保持关闭。

### 四类行距独立控制与微调命令
- 宏包已分开设置四类元素的行距，**不需要也不建议额外加载 `zhlineskip` 或 `setspace`**，以免覆盖各版式预设行距或与 `footmisc` 发生冲突：
  1. **中文正文**：按所选版式采用 `1.38` 或 `1.39` 倍行距。若期刊或盲审要求 1.5 倍行距，可在导言区调用 `\acadSetBodySpread{1.5}`，不会连带拉宽公式、脚注或表格行距。
  2. **多行公式、矩阵与分段函数**：仅在多行公式盒子内部将行距收紧至 `1.06` 倍，不影响前一段落的正文行距，也不影响 `\intertext` 穿插说明文字的行距。
  3. **脚注与首页作者题注**：借助 `footmisc` 的 `\footnotelayout`、`1.85em` 悬挂缩进（使圈码与首行文字基线对齐）以及 `\acadthanks`，避免脚注叠加正文行距倍率，使 5 套版式脚注稳定在各自校准的 `1.45–1.46` 倍行距（多数版式为 `8.5pt / 12.3–12.4pt`，`classic` 为 `8.6pt / 12.5pt`）。
  4. **表格与引文等紧凑文本环境**：`table` 与 `longtable` 默认采用 `9.4pt / 12.6pt` 表格字号、等宽对齐数字及 `1.04` 倍行距；`longtable` 的收紧只作用于表格内部，不影响表格前一段正文。
- 如需针对单篇稿件微调，可在导言区调用以下公开命令（多个环境名之间用英文逗号分隔）：
  ```latex
  \acadSetBodySpread{1.5}                             % 调整中文正文行距倍率（如改为 1.5 倍行距）
  \acadtablesize{\fontsize{9.0pt}{12.0pt}\selectfont} % 调整全局表格字号与行距
  \acadNumberFloatsBySection                          % 正文图表改为按节编号（表 1.1、图 1.1）
  \acadSetMathSpread{1.08}                            % 调整多行公式与矩阵行距倍率（默认 1.06）
  \acadSetTextSpread{1.05}                            % 调整表格与紧凑文本环境行距倍率（默认 1.04）
  \acadTightenMathEnv{empheq}                         % 将自定义数学环境纳入数学行距控制
  \acadTightenTextEnv{quote,quotation}                % 将自定义文本环境纳入紧凑行距控制
  ```

### 实证、双盲、横向页面与附录开关
- `coverabstract=true|false`：仅对 `layout=minimal` 生效；若稿件不含摘要，需手动设为 `coverabstract=false`。
- `anonymous=true|false`：切换双盲评审模式，同时控制 `\acadblind`、`acadnonblind` 与 `acadstatement[blindhide]`（完整用法见 [LaTeX 使用指南第 7.1 节](user-guide.md#71-双盲评审模式anonymoustrue)）。
- `landscape=true|false`：按需加载 `pdflscape` 并启用 `acadlandscape` 横向页面环境（完整用法见 [LaTeX 使用指南第 7.2 节](user-guide.md#72-横向宽表与宽图landscapetrue-与-acadlandscape)）。
- `pagebreak=strict|balanced`：默认 `strict` 禁止单条参考文献跨页断开；若个别超长文献造成页面底部大块留白或溢出，可改设为 `balanced`。
- `appendixnum=eq|all`：默认 `eq` 仅在附录按节重置公式编号为 `(A1)`；设为 `all` 时同步将附录图表重置为 `表 A1`、`图 A1`。`\appendix` 与 `\acadappendix` 共享防重复调用检查，第二次调用会在清零计数器前直接报错。
- 实证回归表（`acadenhancedtable`、`\acadpanelhead` 与 `\acadpanel`、表注与图注宽度自动对齐、深灰色注记及 `\acadSetNoteColor` / `\acadnotewidth`、`acadtablebox`、`siunitx`）、双语图表标题（`\acadbien`）、`subcaption` 多面板子图以及 `acadcallout` 要点框的可复制范例，请参阅 [LaTeX 使用指南第 6–7 节](user-guide.md#6-实证回归表statar-导出脚本longtable-与-acadfig-stata-插图)。
