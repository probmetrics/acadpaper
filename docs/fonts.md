# 字体配置说明

`acadpaper` 将文档字体拆分为四个相互独立的选项：中文字体（`cjkfont`）、西文衬线正文（`textfont`）、西文无衬线（`sansfont`）以及数学公式（`mathfont` 与 `cal`）。使用 `font=...` 可以同时设置一组配套的西文与数学字体；若同时单独指定了 `textfont`、`sansfont` 或 `mathfont`，单独指定的选项始终优先。

---

## 1. 中文字体配置与选择规则（`cjkfont`）

全部公开基础模板都在文档类选项中写入 `UTF8,fontset=none`，将中文字体配置交由 `acadpaper` 统一处理。若作者未在文档类中写 `fontset=none`（即由 `ctexart` 自行加载了中文字体），传入 `cjkfont=auto` 或与文档类一致的字体名时，宏包会直接沿用文档类已加载的字体；若请求的字体集与文档类冲突，宏包会报错并提示添加 `fontset=none`。

| `cjkfont` | XeLaTeX 行为 | pdfLaTeX（PDF 模式）行为 | 实测状态 |
|---|---|---|---|
| `auto`（默认） | 优先检测官方 CTeX 饮水字体（2025/06/01 及之后支持 `yinshui` 的 CTeX 版本）；其次尝试饮水 6 个 TrueType 字体文件直接映射（`yinshui-xe-direct`）；缺少时发出警告并自动改用开源 Fandol 字体 | 检测 `ctex-fontset-yinshui.def`；若缺失且同时存在 `ctex-fontset-windows.def` 与 `zhwinfonts.tex`，发出警告并改用 `windows` 字体集 | **XeLaTeX 与 pdfLaTeX 都已实测通过**（含本机 Windows / TeX Live 2024，以及 GitHub Actions CI 的 Ubuntu / Windows + TeX Live 2026） |
| `yinshui` | 严格要求全部 6 个饮水字体文件（`YinshuiSong-Regular/Bold`、`YinshuiHei-Regular/Bold`、`YinshuiWenKai-Regular`、`YinshuiZhuqueFang-Regular`），缺少任何文件即报错 | 严格要求 `ctex-fontset-yinshui.def`，缺失时报错 | **本机（TeX Live 2024）与 CI（Ubuntu / Windows + TeX Live 2026）都已实测通过** |
| `fandol` | 手动加载开源 Fandol 字体（注：TeX Live 2026 上游已移除该包，改由 `yinshui` 替代） | **明确报错拒绝**（pdfLaTeX 直接生成 PDF 不支持 OpenType Fandol 字体） | XeLaTeX：编译与 PyMuPDF 均通过（本机 Windows Poppler 缺 `Adobe-GB1` 编码包）；pdfLaTeX：**按预期报错拒绝** |
| `windows` | 依次检测本机是否安装 `SimSun`、`SimHei`、`KaiTi`、`FangSong` 后加载 | 要求 `ctex-fontset-windows.def` 与 `zhwinfonts.tex` 均存在（且系统已安装中文补充字体） | **本机 Windows 11 下 XeLaTeX 与 pdfLaTeX 都已实测通过** |
| `lxgw` | 检测本机是否安装 `LXGW Neo ZhiSong CHS` 与 `LXGW Neo XiHei` | 明确报错拒绝（需改用 XeLaTeX） | 本机安装霞鹜字库时 **XeLaTeX 已实测通过** |
| `sourcehan` | 检测本机是否安装 `Source Han Serif SC` 与 `Source Han Sans SC` | 明确报错拒绝（需改用 XeLaTeX） | 未安装思源字体时，**XeLaTeX 的缺失字体报错与 pdfLaTeX 的拒绝机制均测试通过** |
| `mac` | 检测 macOS 的 `Songti SC`、`PingFang SC`、`Kaiti SC` | 明确报错拒绝 | Windows 下按预期拒绝；**macOS 本机未实测** |
| `custom` | 由作者在导言区自行配置中文字体（宏包保留 `\songti`、`\heiti`、`\kaishu`、`\fangsong` 的默认定义以防未定义报错） | 由作者自行配置 | **XeLaTeX 已实测通过** |

### 关于 pdfLaTeX 下粗宋体的说明
- 在 pdfLaTeX 下，上游 CTeX `zhmetrics` 与 `windows` 字体集通常将粗宋体（`\songti\bfseries`）映射为黑体；而在 XeLaTeX 下，`YinshuiSong-Bold.ttf` 可以直接输出真正的粗宋体。
- 若稿件或版式（如 `oxford`、`minimal`、`moss`）看重真实粗宋体标题，**建议优先使用 XeLaTeX**。

---

## 2. 西文正文、无衬线与数学字体选项

下表列出全部西文与数学字体选项。这些选项都在本机 Windows 11 + TeX Live 2024 下实测通过，字体正常嵌入且 PDF 文本可准确复制：

| 选项名（含别名） | XeLaTeX 西文正文 | XeLaTeX 数学后端 | pdfLaTeX 西文正文 | pdfLaTeX 数学后端 | 实测结果 |
|---|---|---|---|---|---|
| `libertinus`（默认） | `LibertinusSerif` | `unicode-math`（`LibertinusMath`） | `libertinus-type1` | `newtxmath[libertinus]` | **两引擎均通过** |
| `stix2` | `STIXTwoText` | `unicode-math`（`STIXTwoMath`） | `stix2`（按需仅加载一次） | `stix2` | **两引擎均通过** |
| `erewhon`（别名 `utopia`） | `Erewhon` | `unicode-math`（`Erewhon-Math`） | `erewhon[lf]` | `newtxmath[utopia]` | **两引擎均通过** |
| `sourceserif`（别名 `sourceserifpro`） | 优先 `SourceSerif4`，否则 `SourceSerifPro` | `unicode-math`（`LibertinusMath`） | `sourceserifpro` | `newtxmath[libertinus]` | **两引擎均通过** |
| `cochineal` | `Cochineal` | `unicode-math`（`LibertinusMath` + `Cochineal` 字母数字覆盖） | `cochineal[lf]` | `newtxmath[cochineal]` | **两引擎均通过** |
| `charter` | `XCharter` | `unicode-math`（`XCharter-Math`） | `XCharter` | `newtxmath[xcharter]` | **两引擎均通过** |
| `palatino`（数学别名 `newpx`） | `texgyrepagella` | `unicode-math`（`texgyrepagella-math`） | `newpxtext` | `newpxmath` | **两引擎均通过** |
| `times`（数学 `newtx`） | `texgyretermes` | `unicode-math`（`texgyretermes-math`） | `newtxtext` | `newtxmath` | **两引擎均通过** |
| `minion`（本机正版授权，不随包分发） | `MinionPro`（Scale 1.03） | `unicode-math`（`LibertinusMath` + `MinionPro` 字母数字覆盖） | `MinionPro[lf,onlytext]` | `newtxmath[minion]` | **本机实测通过（未发生字体替代）** |

### 无衬线与数学花体选项
- **西文无衬线 `sansfont`**：支持 `auto`（按所选西文组合自动匹配：`libertinus` 统一配 `LibertinusSans` / `LibertinusSans-TLF`，`sourceserif` 优先配 `SourceSans3` 且未安装时自动改用 `SourceSansPro`，其余默认 `TeXGyreHeros`）、`heros`、`sourcesans`、`libertinus`、`myriad`（需本机授权字体：XeLaTeX 使用 Myriad Pro OTF，pdfLaTeX 需 Type 1 宏包 `MyriadPro.sty`，缺失时均明确报错）、`custom`。
- **数学花体 `cal`**：可选 `boondoxo`（默认）、`cm`、`stix`、`rsfso`，仅适用于 pdfLaTeX 下的 `newtxmath` 与 `newpxmath` 后端；在 XeLaTeX `unicode-math` 或 `stix2` 下手动指定该选项时，宏包会发出提示警告。

### XeLaTeX 与 pdfLaTeX 已知差异清单
同一份源码可在 XeLaTeX 与 pdfLaTeX 下共同编译，但两套引擎的底层字体机制存在差异，使用前需留意以下几点：

| 对比维度 | XeLaTeX 表现 | pdfLaTeX 表现 | 使用建议 |
|---|---|---|---|
| **粗宋体（`\songti\bfseries`）** | 饮水 `YinshuiSong-Bold.ttf` 渲染真实粗宋体 | 上游 `zhmetrics` 与 `windows` 字体集通常将粗宋映射为黑体（除非装有专用粗宋 TFM 适配） | 重视真实粗宋体标题（`oxford`、`minimal`、`moss`）与 `\acadtblkai` 表头时，优先使用 **XeLaTeX** |
| **数学大写希腊字母** | 统一启用 `math-style=TeX`（正体大写 `\Gamma, \Delta, \Sigma`） | 遵循 TeX 惯例（正体大写） | **两引擎表现一致** |
| **默认无衬线字体（`font=libertinus`）** | `LibertinusSans` | `LibertinusSans-TLF` | **两引擎表现一致** |
| **中文全角标点挤压与 `microtype`** | 启用全角挤压与西文标点悬挂（`protrusion`） | 启用 `\ctexset{punct=quanjiao}` 与西文标点悬挂、字宽微调（`protrusion` 与 `expansion`） | 均自动启用；个别行尾间距可能存在约 0.5 pt 差异 |
| **数学花体 `cal=`** | 由 OpenType `unicode-math` 字体自带字形决定 | 支持 `boondoxo`、`cm`、`stix`、`rsfso` 四档切换 | 需两引擎兼容的稿件不必手动设置 `cal=` |
| **自定义数学字体（`mathfont=custom`）** | 若自行配置非 `unicode-math` 数学字体，需调用 `\acadSyncMathOperators` 同步 `\sin`、`\log` 等算子字体 | 无需调用（该命令在 pdfLaTeX 下不执行任何操作，按所用数学宏包常规配置即可） | 仅在 XeLaTeX 下自定义非 `unicode-math` 数学字体时使用 |

### 缺少 `MinionPro` 时的替代规则
- 如果只写了快捷组合 `font=minion`，而本机未安装正版 `MinionPro`：宏包会发出警告，并将 `font` 对应的西文正文与数学字体统一改为当前引擎的 Libertinus 基准字体，同时**保留**作者单独指定的其他选项（例如 `sansfont=sourcesans` 不会被修改）。
- 如果**单独**指定了 `textfont=minion`、`mathfont=minion` 或 `sansfont=myriad` 而缺少对应字体：宏包直接报错中止，不会暗中替换为其他字体。

---

## 3. 五组常用字体配置（直接复制）

```latex
% 1. 开源默认配置（XeLaTeX 与 pdfLaTeX 通用，推荐）
\usepackage[layout=oxford,cjkfont=auto,font=libertinus]{acadpaper}

% 2. 宽体衬线风格（Utopia / Erewhon，常用于经济学与计量经济学期刊）
\usepackage[layout=minimal,cjkfont=auto,font=erewhon]{acadpaper}

% 3. 现代无衬线与宋体混排（思源衬线搭配思源无衬线）
\usepackage[layout=swiss,ornament=refined,cjkfont=auto,font=sourceserif,sansfont=sourcesans]{acadpaper}

% 4. 组合搭配示例（Erewhon 西文正文搭配 Libertinus 数学公式）
\usepackage[layout=moss,cjkfont=auto,textfont=erewhon,mathfont=libertinus]{acadpaper}

% 5. 本机已购正版 Adobe Minion Pro（配 Myriad Pro 无衬线，仅 XeLaTeX）
\usepackage[layout=classic,ornament=refined,cjkfont=auto,font=minion,sansfont=myriad]{acadpaper}
```

---

## 4. 圈码脚注与 PDF 文本复制准确性

正文第 1–20 条脚注自动采用标准 Unicode 圈码 `①`–`⑳`（`U+2460`–`U+2473`），第 21 条起自动改为括号数字 `(21)`。首页无标记作者题注（`authornote` 或 `\acadthanks`）不占用正文脚注编号，也不会生成 `(0)` 或无效链接目标。页底脚注使用 `1.85em` 悬挂缩进排印，使圈码与脚注首行文字**基线对齐**（而非缩小悬空的上标），便于阅读。

- **XeLaTeX 方案**：圈码专门采用放大校准后的 `LibertinusSerif-Regular.otf`（`Scale=1.30`）。这样既能保持 20 个圈码的圆圈大小一致，也能保证使用 Poppler 与 pypdf 两种工具提取 PDF 文本时均准确还原标准 `U+2460–U+2473` 码位，避开部分中文字库把 `①`–`⑩` 映射为装饰符号 `U+2780–U+2789` 或 Fandol 缺少 `⑳` 的缺陷；若环境中连 `LibertinusSerif-Regular.otf` 也缺失，则自动改为 `(N)`。
- **pdfLaTeX 方案**：启用 `glyphtounicode.tex` 与 `\pdfgentounicode=1`，保证 PDF 中圈码复制与超链接跳转同样准确。

---

## 5. 常见字体报错排查

| 报错提示 | 原因 | 解决方法 |
|---|---|---|
| `Requested 'cjkfont=yinshui' ... missing` | TeX Live 2022–2025 与 Overleaf 尚未内置上游饮水字库，或本机未安装 6 个饮水字体文件 | 改用 **`cjkfont=auto`**（在 XeLaTeX 下若无饮水字体，会自动改用内置开源 Fandol 字体）；也可升级至 TeX Live 2026、手动将 6 个饮水 TrueType 文件装入系统字体目录，或改用 `cjkfont=sourcehan` / `cjkfont=lxgw` |
| `CTeX 'fandol' fontset is not supported in direct pdfLaTeX PDF mode` | pdfLaTeX 直接生成 PDF 时不支持 OpenType Fandol 字体 | 改用 `XeLaTeX` 编译，或在 pdfLaTeX 下改用 `cjkfont=auto` / `cjkfont=windows` |
| `CJK fontset '<name>' was already loaded by ctexart; cannot switch to 'cjkfont=...'` | `\documentclass` 选项中漏写了 `fontset=none` | 在 `\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}` 中补上 `fontset=none` |
| `Explicit 'textfont=minion' requested, but ...` | 单独指定了商业字体，但本机尚未安装 | 改为开源配置 `font=libertinus` 或 `font=erewhon` |
