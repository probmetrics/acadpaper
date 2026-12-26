# 版式图鉴与排版参数手册（`docs/layouts.md`）

本文档说明 `acadpaper` v1.0.0 全部 **5 套版式（9 个有效变体）**、**9 套 sRGB 色板**、链接模式、四层解耦行距控制以及关键开关。完整命令写法与实证写作示例见 [LaTeX 完整使用与实证写作指南](user-guide.md)。

---

## 1. 五套版式怎么选（按投稿与阅读场景）

| 你的稿件场景 | 推荐配置 | 视觉与排版特点 |
|---|---|---|
| 经济学/管理学/社科中文期刊投稿（默认首选） | `layout=oxford, ornament=minimal`（或 `refined`） | 居中全衬线古典书卷感，题名下 32 mm 勃艮第短锚线，无节标题下线 |
| 经典国内经管期刊审美（双色链接 + 藏青微底） | `layout=classic, ornament=refined`（或 `minimal`） | 藏青层级与引文/公式双色链接；`refined` 配微底卡片与节下细线，`minimal` 撤卡片留纯白右齐左线 |
| 工作论文传阅、讨论会打印与审稿批注 | `layout=minimal` | 独立无框封面页（含居中“摘要”），159 mm 统一版心与 1.39 行距，无页眉，无框楷体定理 |
| 现代左齐实证研究、政策评估与管理报告 | `layout=moss, ornament=minimal`（或 `refined`） | 页顶 30%/70% 双段深苔墨标尺、左齐现代刊头，修饰档带暖苔石微底与节下双段标尺 |
| 图表密集、强调结构层次的精工现代稿 | `layout=swiss, ornament=minimal`（或 `refined`） | 黑宋混排、一级节号紧贴深冷靛灰竖杠 `▌`，修饰档配冷雪灰表头与全宽定理标题带 |
| 黑白打印或完全无彩色投稿要求 | 任意 `layout` + `palette=mono`（或 `linkmode=black`） | `palette=mono` 全稿转灰阶；`linkmode=black` 仅将超链接设为纯黑并保留饰线色 |

---

## 2. 五套版式与九个有效变体参数表

默认选项为 `layout=oxford, ornament=auto, palette=auto`，自动解析为 `oxford/minimal` 与 `oxblood` 色板。`minimal` 仅提供极简一档；显式传入 `layout=minimal, ornament=refined` 时会发出警告并归并至 `minimal/minimal`。

| 有效变体 | 左右 / 上 / 下边距（mm） | 正文行距倍率 | 眉距 / 脚距（pt） | 题名（pt） | 核心视觉与结构特征 |
|---|---:|---:|---:|---:|---|
| `classic/refined` | 23.5 / 24.8 / 24.8 | 1.38 | 13 / 23 | 18.2 / 25.0 | 居中藏青粗宋，摘要左线 2.8 pt + 微底卡片，节标题下 0.60 pt 细线，页眉线 0.55 pt，正文墨色 `#1E242B` |
| `classic/minimal` | 23.5 / 24.8 / 24.8 | 1.38 | 13 / 23 | 18.2 / 25.0 | 保留藏青层级、双色链接与纯白纸底右齐左细线（摘要 1.8 pt、假设 1.4 pt、定理 1.6 pt），撤卡片填充、外框与默认节下线 |
| `minimal/minimal` | 25.5 / 23.8 / 24.0 | 1.39 | 无（开启 11）/ 23 | 19.5 / 25.5 | 159 mm 统一版心与 1.39 行距（与 `oxford`/`moss` 对齐），独立无框封面（顶空 20 mm、居中“摘 要”、隐藏眉脚、主摘要后换页），2 em 缩进无框楷体定理与证明，对称缩进 + 左侧浅灰细线要点框 |
| `oxford/minimal` | 25.5 / 22.8 / 23.0 | 1.39 | 13 / 22 | 17.4 / 23.0 | 居中全衬线，题名下置 32 mm × 0.80 pt 勃艮第短锚线，91% 宽度无侧线摘要，无节下线 |
| `oxford/refined` | 25.5 / 22.6 / 22.8 | 1.38 | 13 / 22 | 17.4 / 22.8 | 32 mm × 0.85 pt 短锚线，96% 宽度暖羊皮微底摘要与英文摘要（顶底 0.85 / 0.55 pt，无侧线），无节下线 |
| `moss/minimal` | 25.5 / 23.8 / 24.0 | 1.39 | 12 / 23 | 17.8 / 23.8 | 页顶 30% / 70% 双段深苔墨标尺（1.8 / 0.45 pt），左齐刊头，一级节标 2 em 缩进 |
| `moss/refined` | 25.5 / 22.8 / 23.0 | 1.38 | 13 / 22 | 17.6 / 23.2 | 页顶双段标尺（2.0 / 0.48 pt），节下从 2 em 起排 22 mm 深段 + 浅段标尺，暖苔石微底组件 |
| `swiss/minimal` | 25.0 / 23.6 / 23.8 | 1.39 | 12 / 23 | 17.8 / 23.6 | 居中黑体题名，摘要顶底 0.90 pt 纯黑线，一级节号齐 2 em 主轴且左缘悬挂 2.5 pt 靛灰竖杠 `▌`，图表与算法用竖线分隔，定理配白底左齐标题带与中文括号附注 |
| `swiss/refined` | 25.0 / 22.8 / 23.0 | 1.38 | 13 / 22 | 17.6 / 23.0 | 摘要顶底 0.95 pt 炭黑线 + 冷雪灰微底，左缘悬挂 2.6 pt 竖杠 + 淡灰节下线，定理配全宽左齐浅灰标题带，要点框配冷雪灰微底 + 左侧深冷靛灰强调线 |

### 版式图鉴预览（XeLaTeX + 饮水字体 + Libertinus）

![Classic Minimal 首页与第二页](../examples/gallery/04_classic_minimal_p1_p2.png)

![Minimal 独立封面与宽边距正文](../examples/gallery/05_minimal_cover_and_body.png)

---

## 3. 九套 sRGB 色板与链接模式

默认 `palette=auto` 按版式自动映射：`classic -> navy`、`minimal -> ocean`、`oxford -> oxblood`、`moss -> moss`、`swiss -> indigo`。所有微底角色均直接采用十六进制 sRGB 定义（不做混白近似）。

| `palette` | 主强调色 `acadaccent` | 深结构色 `acaddeep` | 引文色 `acadcite` | 交叉引用色 `acadlink` | 摘要/定理微底 `acadsurface` | 假设微底 `acadasmpbg` | 表头/标题带 `acadband` | 中灰细线 `acadrule` |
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

### 链接与灰阶规则
- `linkmode=auto`：`classic` 自动选 `dual`（引文与内部链接分色），其余版式选 `mono`（统一引文色）。
- `linkmode=black`：仅将全部超链接设为纯黑 `#000000`，保留版式主饰线与微底色（如 `oxford` 的 32 mm 勃艮第短锚线保持 `#6B1D2F`）。
- `palette=mono`：覆盖宏包绘制的全部彩色层（包括饰线、微底与链接）；配合 `linkmode=dual` 时呈 `#262626` 与 `#4D4D4D` 双灰阶，配合 `linkmode=black` 时链接仍优先为 `#000000`。

---

## 4. 标题缩进、页眉、四层行距与关键开关

### 标题缩进、字号适配与页眉
- 非居中一级节标（`一、`）、二级节标（`（一）`，双引擎自适应补偿全角括号左空白）、三级节标（`1.`）以及无框“证明：”“注”“例”，全部按**正文汉字宽度 `2\ccwd`（`\parindent`）**统一左齐，与正文首行严丝合缝落于同一垂直基准线（`swiss` 竖杠 `▌` 悬挂在 `2\ccwd` 左侧，不挤占节号主轴）。
- 全部五套版式的三级标题（默认 11pt 文档中三级标题统一升至清晰可辨的 `11.0pt`）均已内置 **`11pt` 与 `12pt` 自适应字号阶梯**（在 `12pt` 文档类下自动按比例放大一、二、三级标题，绝不出现标题比正文小的问题）。
- 页眉由 LaTeX2e 原生坐标感知机制驱动：正文半页后起排文献或底部起排英文摘要时，页眉稳守上半页正文章节名；整页起排文献（含自然分页）及纯文献续页显示“参考文献”；跨页 `longtable` 与星号前导节附录页眉均精准定位；同页含附录 A 与附录 B 时精准显示页首的“附录 A”。
- `runninghead=false` 可随时关闭任意版式的页眉与页眉线；`sectionrule=true` 对 `oxford` 与 `minimal` 会发出警告并强制关闭。

### 四层解耦行距控制与微调命令
- 宏包内置四层解耦行距体系，**无需也不建议额外加载 `zhlineskip` 或 `setspace`**（避免覆盖各版式预设行距倍率或与 `footmisc` 冲突）：
  1. **中文正文**：严格按各版式皮肤倍率排布（`1.38` / `1.39`），并可在导言区用 `\acadSetBodySpread{1.5}` 满足部分期刊/盲审要求的 1.5 倍行距，绝不联动破坏公式、脚注或表格行距。
  2. **多行数学、矩阵与分段函数**：严格在多行公式盒子内部（而非前段正文末尾）将矩阵、分段函数与多行公式收紧至 `1.06` 倍行距，完整保护前段正文行距与 `\intertext` 穿插说明行距。
  3. **脚注与首页作者题注**：通过 `footmisc` 官方钩子 `\footnotelayout`、`1.85em` 基线对齐悬挂盒与 `\acadthanks` 彻底解除正文行距的二次拉伸，使全部五套版式脚注精准落回各自校准的 `1.45–1.47` 倍基线（如 `8.5pt / 12.3–12.4pt`，`classic` 为 `8.6pt / 12.5pt`）。
  4. **表格与窄栏文本环境**：`table` 与 `longtable` 默认采用 `9.4pt / 12.6pt` 学术表字号、等宽对齐数字及 `1.04` 倍紧凑行距，且 `longtable` 在表头前收紧而不影响前段正文。
- 若需针对特定稿件微调，可在导言区调用以下公开辅助命令（逗号分隔多个环境名）：
  ```latex
  \acadSetBodySpread{1.5}           % 调整中文正文行距倍率（如期刊要求 1.5 倍行距）
  \acadtablesize{\fontsize{9.0pt}{12.0pt}\selectfont} % 调整全局学术表格字号
  \acadNumberFloatsBySection        % 正文图表改按节编号（表 1.1、图 1.1）
  \acadSetMathSpread{1.08}          % 调整多行公式/矩阵行距倍率（默认 1.06）
  \acadSetTextSpread{1.05}          % 调整表格与紧凑文本环境倍率（默认 1.04）
  \acadTightenMathEnv{empheq}       % 将自定义数学环境纳入数学行距隔离
  \acadTightenTextEnv{quote,quotation} % 将自定义文本环境纳入紧凑行距控制
  ```

### 实证、双盲、横排与附录开关
- `coverabstract=true|false`：仅 `layout=minimal` 生效；无摘要稿须显式设 `coverabstract=false`。
- `anonymous=true|false`：一键切换双盲评审模式，联动 `\acadblind`、`acadnonblind` 与 `acadstatement[blindhide]`（用法与范例见 [完整使用指南 第 7.1 节](user-guide.md#71-一键双盲送审anonymoustrue)）。
- `landscape=true|false`：按需加载 `pdflscape` 并启用 `acadlandscape` 横排页环境（范例见 [完整使用指南 第 7.2 节](user-guide.md#72-横排宽表与宽图landscapetrue--acadlandscape)）。
- `pagebreak=strict|balanced`：默认 `strict` 禁止单条文献跨页断开；超长文献导致垂直溢出时改设 `balanced`。
- `appendixnum=eq|all`：默认 `eq` 仅按附录节重置公式为 `(A1)`、`all` 同步重置图表为 `表 A1`、`图 A1`。`\appendix` 与 `\acadappendix` 共享单次进入守卫，二次调用在清零计数器前即报错拦截。
- 实证回归表（`acadenhancedtable`、`\acadpanelhead`/`\acadpanel`、图表注自动随宽齐边与深炭灰字色 `\acadSetNoteColor`/`\acadnotewidth`、`acadtablebox`、`siunitx`）、双语图表题（`\acadbien`）、`subcaption` 组图与 `acadcallout` 要点框的可复制范例，请统一查阅 [完整使用指南 第 6–7 节](user-guide.md#6-实证回归表statar-脚本longtable-与-acadfig-stata-组图实战)。
