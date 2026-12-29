# 字体配置说明

`acadpaper` 将文档字体拆分为五个相互独立的选项：中文字体（`cjkfont`）、独立楷体覆盖（`kaifont`，用于单独指定传统印刷楷体如 `simkai`、`STKaiti` 或 `Adobe Kaiti Std`）、西文衬线正文（`textfont`）、西文无衬线（`sansfont`）以及数学公式（`mathfont` 与 `cal`）。使用 `font=...` 可以同时设置一组配套的西文与数学字体；若同时单独指定了 `textfont`、`sansfont`、`mathfont` 或 `kaifont`，单独指定的选项始终优先。

---

## 1. 中文字体配置与选择规则（`cjkfont`）

全部公开基础模板都在文档类选项中写入 `UTF8,fontset=none`，将中文字体配置交由 `acadpaper` 统一处理。若作者未在文档类中写 `fontset=none`（即由 `ctexart` 自行加载了中文字体），传入 `cjkfont=auto` 或与文档类一致的字体名时，宏包会直接沿用文档类已加载的字体，同时显式传入的 `kaifont=...`（如 `kaifont=kaiti`）依然会正常覆盖楷体轨道（pdfLaTeX 下传入仅支持 XeLaTeX 的 `kaifont` 会明确报错）；若请求的 `cjkfont` 与文档类冲突，宏包会报错并提示添加 `fontset=none`。

| `cjkfont` | XeLaTeX 行为 | pdfLaTeX（PDF 模式）行为 | 实测状态 |
|---|---|---|---|
| `auto`（默认） | 优先检测官方 CTeX 饮水字体（2025/06/01 及之后支持 `yinshui` 的 CTeX 版本）；其次尝试饮水 6 个 TrueType 字体文件直接映射（`yinshui-xe-direct`）；缺少时发出警告并自动改用开源 Fandol 字体 | 检测 `ctex-fontset-yinshui.def`；若缺失且同时存在 `ctex-fontset-windows.def` 与 `zhwinfonts.tex`，发出警告并改用 `windows` 字体集 | **XeLaTeX 与 pdfLaTeX 都已实测通过**（含本机 Windows / TeX Live 2024，以及 GitHub Actions CI 的 Ubuntu / Windows + TeX Live 2026） |
| `yinshui` | 严格要求全部 6 个饮水字体文件（`YinshuiSong-Regular/Bold`、`YinshuiHei-Regular/Bold`、`YinshuiWenKai-Regular`、`YinshuiZhuqueFang-Regular`），缺少任何文件即报错 | 严格要求 `ctex-fontset-yinshui.def`，缺失时报错 | **本机（TeX Live 2024）与 CI（Ubuntu / Windows + TeX Live 2026）都已实测通过** |
| `fandol` | 手动加载开源 Fandol 字体（注：TeX Live 2026 上游已移除该包，改由 `yinshui` 替代） | **明确报错拒绝**（pdfLaTeX 直接生成 PDF 不支持 OpenType Fandol 字体） | XeLaTeX：编译与 PyMuPDF 均通过（本机 Windows Poppler 缺 `Adobe-GB1` 编码包）；pdfLaTeX：**按预期报错拒绝** |
| `songhei` | **跨平台传统“宋体 + 黑体 + 楷体”一键组合**：优先加载 Windows `SimSun` + `SimHei` + `KaiTi` + `FangSong`（零伪粗，加粗与标题自动用纯净 `SimHei`）；若系统无中易字体则自动探测 macOS 原生 `Songti SC` + `Heiti SC`/`STHeiti`/`PingFang SC` + `Kaiti SC` + `STFangsong` | 加载 `ctex` `windows` 字体集（`simsun.ttc` + `simhei.ttf` + `simkai.ttf` + `simfang.ttf`），并将粗体标题精准映射至 `c70rm.fd` 无伪粗的 `simhei.ttf` | **Windows 11（XeLaTeX 与 pdfLaTeX）均已实测通过（零伪粗）**；macOS 分支尚未在真机实测 |
| `windows` | 严格检测 Windows 传统中易字体（`SimSun` + `SimHei` + `KaiTi` + `FangSong`），采用纯净宋配黑（`BoldFont=SimHei`）与无伪粗黑体，与 pdfLaTeX 外观一致 | 要求 `ctex-fontset-windows.def` 与 `zhwinfonts.tex` 均存在，标题与加粗走 `c70rm.fd` 无伪粗 `simhei.ttf` | **本机 Windows 11 下 XeLaTeX 与 pdfLaTeX 都已实测通过** |
| `adobe` | 依次按系统字族名（`Adobe Song Std`、`Adobe Heiti Std`、`Adobe Kaiti Std`、`Adobe Fangsong Std`，兼容带版本号后缀如 `(v5.010).otf` 的本机安装文件）及标准文件名探测加载；正文 Adobe 宋体、加粗与标题纯净 Adobe 黑体、定理与斜体 Adobe 楷体（闭源授权字体，不随仓库分发） | **明确报错拒绝**（需改用 XeLaTeX） | **本机已装 Adobe 中文字体时 XeLaTeX 已实测通过**（配 `font=minion` 与 `font=libertinus` 均通过）；pdfLaTeX 按预期拒绝 |
| `lxgw` | 检测本机是否安装 `LXGW Neo ZhiSong CHS` 与 `LXGW Neo XiHei` | 明确报错拒绝（需改用 XeLaTeX） | 本机安装霞鹜字库时 **XeLaTeX 已实测通过** |
| `sourcehan` | 检测本机是否安装 `Source Han Serif SC` 与 `Source Han Sans SC` | 明确报错拒绝（需改用 XeLaTeX） | 未安装思源字体时，**XeLaTeX 的缺失字体报错与 pdfLaTeX 的拒绝机制均测试通过** |
| `mac` | 检测 macOS 的 `Songti SC`、`PingFang SC`、`Kaiti SC` | 明确报错拒绝 | Windows 下按预期拒绝；**macOS 本机未实测** |
| `custom` | 由作者在导言区自行配置中文字体（宏包保留 `\songti`、`\heiti`、`\kaishu`、`\fangsong` 的默认定义以防未定义报错） | 由作者自行配置 | **XeLaTeX 已实测通过** |

### 独立楷体轨道（`kaifont`）与定理正文字体（`thmfont`）
- **为何单独拆分 `kaifont`**：默认开源 `cjkfont=auto`（饮水字体）配套的楷体为现代手写风格的饮水文楷（`YinshuiWenKai`），字形与传统印刷中易楷体（`simkai`）差异较大。若希望正文与标题沿用饮水宋体/粗宋（或思源/霞鹜/Adobe），但将定理、假设、命题与作者单位中的楷体单独切换为传统楷体，直接传入 `kaifont=...` 即可，无需改动其他字体轨道：

| `kaifont` | XeLaTeX 行为 | pdfLaTeX（PDF 模式）行为 |
|---|---|---|
| `auto`（默认） | 随当前 `cjkfont` 自动配对楷体 | 随当前 `cjkfont` 自动配对楷体 |
| `kaiti`（别名 `traditional`、`simkai`） | 优先 `simkai.ttf` / `KaiTi` → `STKaiti` → `Kaiti SC` → `Adobe Kaiti Std` → `FandolKai-Regular.otf` | 通过 `shipout/firstpage` 局部映射 `unikai` 至 `simkai.ttf`（需 Windows `zhwinfonts.tex`），**可与 `cjkfont=yinshui` 混搭** |
| `stkaiti` | 加载 `STKaiti`（macOS 兼容 `Kaiti SC`） | 明确报错拒绝（需改用 XeLaTeX） |
| `adobe` | 加载 `Adobe Kaiti Std`（或 `AdobeKaitiStd-Regular.otf`） | 明确报错拒绝（需改用 XeLaTeX） |
| `fandol` | 加载 `FandolKai-Regular.otf` | 明确报错拒绝（需改用 XeLaTeX） |
| `yinshui` | 加载 `YinshuiWenKai-Regular.ttf` | 局部映射 `unikai` 至 `YinshuiWenKai-Regular.ttf`（可与 `cjkfont=songhei` 混搭） |

- **定理类正文字体（`thmfont`）**：遵循 `ctexart` 与 `amsthm` 学术惯例，默认 `thmfont=kai`，全部 6 套版式的**假设、定理、命题、引理、推论、假说、公理、猜想、事实**正文使用楷体（保留英文缩写与数字正体），而**定义（`definition`）、例（`example`）、注记（`remark`）与证明（`proof`）**保持正文宋体。若目标期刊明确要求定理内容改用宋体，传入 `thmfont=song` 即可一键切换。

### 关于传统宋黑楷与粗宋体的说明
- 选择 `cjkfont=songhei` 或 `cjkfont=windows` 时，XeLaTeX 与 pdfLaTeX 均采用无伪粗的传统排法（正文 `SimSun` 宋体、标题与加粗 `SimHei` 黑体、定理与单位 `KaiTi` 楷体），双引擎观感保持高度一致。
- 若希望标题呈现真实**粗宋体**（而非黑体），保持默认 `cjkfont=auto`（饮水 `YinshuiSong-Bold.ttf`）并使用 **XeLaTeX** 即可。

### 中文字体、独立楷体与双引擎零伪粗实排预览

下图展示同一份示例稿在 `layout=academy` 下切换 4 组常用中文字体与独立楷体选项的实排效果（均可看到假设、定理、命题为楷体正文，定义、证明与注记保持正文宋体）：

![四组中文字体与独立楷体实排对照](../examples/gallery/09_cjkfont_and_theorems.png)

下图对比传统宋黑楷（`cjkfont=songhei`）在 **XeLaTeX**（左）与 **pdfLaTeX**（右）下的实际渲染结果，验证双引擎标题、正文、定理楷体与证明宋体的一致性与零伪粗表现：

![XeLaTeX 与 pdfLaTeX 传统宋黑楷零伪粗并排对照](../examples/gallery/10_songhei_xe_vs_pdf.png)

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
| **粗宋体（`\songti\bfseries`）** | 饮水 `YinshuiSong-Bold.ttf` 渲染真实粗宋体 | 上游 `zhmetrics` 与 `windows` 字体集通常将粗宋映射为黑体（除非装有专用粗宋 TFM 适配） | 重视全部 6 套版式的真实粗宋体标题与 `\acadtblkai` 表头时，优先使用 **XeLaTeX** |
| **数学大写希腊字母** | 统一启用 `math-style=TeX`（正体大写 `\Gamma, \Delta, \Sigma`） | 遵循 TeX 惯例（正体大写） | **两引擎表现一致** |
| **默认无衬线字体（`font=libertinus`）** | `LibertinusSans` | `LibertinusSans-TLF` | **两引擎表现一致** |
| **中文全角标点挤压与 `microtype`** | 启用全角挤压与西文标点悬挂（`protrusion`） | 启用 `\ctexset{punct=quanjiao}` 与西文标点悬挂、字宽微调（`protrusion` 与 `expansion`） | 均自动启用；个别行尾间距可能存在约 0.5 pt 差异 |
| **数学花体 `cal=`** | 由 OpenType `unicode-math` 字体自带字形决定 | 支持 `boondoxo`、`cm`、`stix`、`rsfso` 四档切换 | 需两引擎兼容的稿件不必手动设置 `cal=` |
| **自定义数学字体（`mathfont=custom`）** | 若自行配置非 `unicode-math` 数学字体，需调用 `\acadSyncMathOperators` 同步 `\sin`、`\log` 等算子字体 | 无需调用（该命令在 pdfLaTeX 下不执行任何操作，按所用数学宏包常规配置即可） | 仅在 XeLaTeX 下自定义非 `unicode-math` 数学字体时使用 |

### 缺少 `MinionPro` 时的替代规则
- 如果只写了快捷组合 `font=minion`，而本机未安装正版 `MinionPro`：宏包会发出警告，并将 `font` 对应的西文正文与数学字体统一改为当前引擎的 Libertinus 基准字体，同时**保留**作者单独指定的其他选项（例如 `sansfont=sourcesans` 不会被修改）。
- 如果**单独**指定了 `textfont=minion`、`mathfont=minion` 或 `sansfont=myriad` 而缺少对应字体：宏包直接报错中止，不会暗中替换为其他字体。

---

## 3. 七组常用字体配置（直接复制）

```latex
% 1. 开源默认配置（XeLaTeX 与 pdfLaTeX 通用，默认 layout=academy 学院钴蓝简约版）
\usepackage[layout=academy,cjkfont=auto,font=libertinus]{acadpaper}

% 2. 开源饮水宋黑 + 传统中易楷体（定理/假设改用传统 simkai，双引擎均支持）
\usepackage[layout=academy,cjkfont=auto,kaifont=kaiti,font=libertinus]{acadpaper}

% 3. 传统“宋体 + 黑体 + 楷体”（Windows 与 macOS 通用，零伪粗；西文与数学独立选 STIX Two）
\usepackage[layout=academy,cjkfont=songhei,font=stix2]{acadpaper}

% 4. 本机 Adobe 中文字体（宋体/黑体/楷体/仿宋）+ Adobe Minion Pro（仅 XeLaTeX）
\usepackage[layout=academy,cjkfont=adobe,font=minion]{acadpaper}

% 5. 宽体衬线风格（Utopia / Erewhon，常用于经济学与计量经济学期刊）
\usepackage[layout=minimal,cjkfont=auto,font=erewhon]{acadpaper}

% 6. 巴塞尔青靛瑞士版式（默认饮水中文字体 + Source Serif / Source Sans 西文；若本机已装思源宋体/黑体可将 cjkfont=auto 改为 cjkfont=sourcehan）
\usepackage[layout=swiss,ornament=refined,cjkfont=auto,font=sourceserif,sansfont=sourcesans]{acadpaper}

% 7. 自由混搭示例（传统宋黑楷 + Erewhon 西文正文 + Libertinus 数学公式）
\usepackage[layout=moss,cjkfont=songhei,textfont=erewhon,mathfont=libertinus]{acadpaper}
```

---

## 4. 圈码脚注与 PDF 文本复制准确性

正文第 1–20 条脚注自动采用标准 Unicode 圈码 `①`–`⑳`（`U+2460`–`U+2473`），第 21 条起自动改为括号数字 `(21)`。首页无标记作者题注（`authornote` 或 `\acadthanks`）不占用正文脚注编号，也不会生成 `(0)` 或无效链接目标。页底脚注与页脚线、通讯作者符号统一对齐 `0em` 左缘，正文圈码使用 `1.45em` 紧凑悬挂缩进排印（第 21 条起自动加宽），使圈码与脚注首行文字**基线对齐**（而非缩小悬空的上标），便于阅读。

- **XeLaTeX 方案**：圈码专门采用放大校准后的 `LibertinusSerif-Regular.otf`（`Scale=1.30`）。这样既能保持 20 个圈码的圆圈大小一致，也能保证使用 Poppler 与 pypdf 两种工具提取 PDF 文本时均准确还原标准 `U+2460–U+2473` 码位，避开部分中文字库把 `①`–`⑩` 映射为装饰符号 `U+2780–U+2789` 或 Fandol 缺少 `⑳` 的缺陷；若环境中连 `LibertinusSerif-Regular.otf` 也缺失，则自动改为 `(N)`。
- **pdfLaTeX 方案**：启用 `glyphtounicode.tex` 与 `\pdfgentounicode=1`，保证 PDF 中圈码复制与超链接跳转同样准确。

---

## 5. 常见字体报错排查

| 报错提示 | 原因 | 解决方法 |
|---|---|---|
| `Requested 'cjkfont=yinshui' ... missing` | TeX Live 2022–2025 与 Overleaf 尚未内置上游饮水字库，或本机未安装 6 个饮水字体文件 | 改用 **`cjkfont=auto`**（在 XeLaTeX 下若无饮水字体，会自动改用内置开源 Fandol 字体）；也可升级至 TeX Live 2026、手动将 6 个饮水 TrueType 文件装入系统字体目录，或改用 `cjkfont=sourcehan` / `cjkfont=lxgw` |
| `CTeX 'fandol' fontset is not supported in direct pdfLaTeX PDF mode`（或 `adobe` / `sourcehan` / `lxgw` 报错） | pdfLaTeX 直接生成 PDF 不支持 OpenType 字体集 | 改用 `XeLaTeX` 编译，或在 pdfLaTeX 下改用 `cjkfont=auto` / `cjkfont=songhei` / `cjkfont=windows` |
| `Requested 'cjkfont=adobe' ... not found` | 本机未安装 Adobe 宋/黑/楷中文字体 | 安装正版 Adobe 中文字体（支持带版本号后缀的本机系统安装），或改用 `cjkfont=auto` / `cjkfont=songhei` |
| `Option 'kaifont=...' is only supported under XeLaTeX` | pdfLaTeX 下手动指定了 `stkaiti`、`adobe` 或 `fandol` 楷体 | pdfLaTeX 下仅支持 `kaifont=auto`、`kaiti`（`simkai.ttf`）与 `yinshui`；如需其他楷体请改用 XeLaTeX |
| `CJK fontset '<name>' was already loaded by ctexart; cannot switch to 'cjkfont=...'` | `\documentclass` 选项中漏写了 `fontset=none` | 在 `\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}` 中补上 `fontset=none` |
| `Explicit 'textfont=minion' requested, but ...` | 单独指定了商业字体，但本机尚未安装 | 改为开源配置 `font=libertinus` 或 `font=erewhon` |
