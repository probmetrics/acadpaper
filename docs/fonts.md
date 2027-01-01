# 字体配置说明

[首页](../README.md) · [LaTeX 使用指南](user-guide.md) · [LyX 使用指南](lyx-guide.md) · [版式与参数说明](layouts.md)

`acadpaper` 将文档字体拆分为五个相互独立的选项：中文字体（`cjkfont`）、独立楷体（`kaifont`，用于单独指定传统印刷楷体，如 `simkai`、`STKaiti` 或 `Adobe Kaiti Std`）、西文衬线正文（`textfont`）、西文无衬线（`sansfont`）以及数学公式（`mathfont` 与 `cal`）。使用 `font=...` 可以同时设置一组配套的西文与数学字体；若同时单独指定了 `textfont`、`sansfont`、`mathfont` 或 `kaifont`，单独指定的选项始终优先。

---

## 1. 中文字体配置与选择规则（`cjkfont`）

全部公开基础模板都在文档类选项中写入 `UTF8,fontset=none`，将中文字体配置交由 `acadpaper` 统一处理。如果作者未在文档类中写 `fontset=none`（即由 `ctexart` 自行加载了中文字体），且导言区传入 `cjkfont=auto` 或与文档类一致的字体名，宏包会直接沿用已加载的字体；此时若手动指定 `kaifont=...`（如 `kaifont=kaiti`），仍会单独替换文档中的楷体字体（在 pdfLaTeX 下若指定仅支持 XeLaTeX 的 `kaifont`，宏包会报错）。如果请求的 `cjkfont` 与文档类冲突，宏包则会报错并提示补写 `fontset=none`。

> **关于饮水字体与旧版 TeX Live / Overleaf 的说明**：官方饮水字库随 TeX Live 2026 提供。若您使用 TeX Live 2022–2025 或 Overleaf，保持默认的 `cjkfont=auto` 即可——缺少饮水字库时，XeLaTeX 会发出一条提示警告并自动改用开源 Fandol 字体（Windows 下的 pdfLaTeX 自动改用中易字体），不影响正常编译。下文提到的“伪粗体”，指中文字体缺少真正粗体字重时，排版引擎通过描边加粗造成的发虚黑边。

| `cjkfont` | XeLaTeX 行为 | pdfLaTeX（PDF 模式）行为 | 实测状态 |
|---|---|---|---|
| `auto`（默认） | 优先检测官方 CTeX 饮水字体（2025/06/01 及之后支持 `yinshui` 的 CTeX 版本）；其次尝试直接加载 6 个饮水 TrueType 字体文件；缺少时发出警告并自动改用开源 Fandol 字体 | 检测 `ctex-fontset-yinshui.def`；若缺失且同时存在 `ctex-fontset-windows.def` 与 `zhwinfonts.tex`，发出警告并改用 `windows` 字体集 | **XeLaTeX 与 pdfLaTeX 都已实测通过**（含本机 Windows / TeX Live 2024，以及 GitHub Actions CI 的 Ubuntu / Windows + TeX Live 2026） |
| `yinshui` | 严格要求全部 6 个饮水字体文件（`YinshuiSong-Regular/Bold`、`YinshuiHei-Regular/Bold`、`YinshuiWenKai-Regular`、`YinshuiZhuqueFang-Regular`），缺少任何文件即报错 | 严格要求 `ctex-fontset-yinshui.def`，缺失时报错 | **本机（TeX Live 2024）与 CI（Ubuntu / Windows + TeX Live 2026）都已实测通过** |
| `fandol` | 手动加载开源 Fandol 字体（注：TeX Live 2026 官方已移除该字体包，改由 `yinshui` 替代） | **明确报错拒绝**（pdfLaTeX 直接生成 PDF 不支持 OpenType Fandol 字体） | XeLaTeX：编译与 PDF 文本提取通过（PyMuPDF 验证完整，本机 Windows Poppler 缺 `Adobe-GB1` 编码包）；pdfLaTeX：**按预期报错拒绝** |
| `songhei` | **跨平台传统“宋体 + 黑体 + 楷体”配置**：优先加载 Windows `SimSun`、`SimHei`、`KaiTi`、`FangSong`（不使用合成伪粗体，加粗与标题直接使用黑体 `SimHei`）；若系统未安装中易字体，则自动检测 macOS 原生 `Songti SC`、`Heiti SC`/`STHeiti`/`PingFang SC`、`Kaiti SC` 与 `STFangsong` | 加载 `ctex` 的 `windows` 字体集（`simsun.ttc`、`simhei.ttf`、`simkai.ttf`、`simfang.ttf`），并将粗体标题直接对应到 `simhei.ttf`（不生成伪粗体） | **Windows 11（XeLaTeX 与 pdfLaTeX）均已实测通过（无伪粗体）**；macOS 系统尚未实机测试 |
| `windows` | 严格检测 Windows 传统中易字体（`SimSun`、`SimHei`、`KaiTi`、`FangSong`），正文用宋体、加粗与标题改用黑体（`BoldFont=SimHei`），黑体不使用合成伪粗体，与 pdfLaTeX 外观一致 | 要求 `ctex-fontset-windows.def` 与 `zhwinfonts.tex` 均存在，标题与加粗直接调用 `simhei.ttf`，不使用合成伪粗体 | **本机 Windows 11 下 XeLaTeX 与 pdfLaTeX 都已实测通过** |
| `adobe` | 依次按系统字族名（`Adobe Song Std`、`Adobe Heiti Std`、`Adobe Kaiti Std`、`Adobe Fangsong Std`，兼容带版本号后缀如 `(v5.010).otf` 的本机安装文件）及标准文件名检测并加载；正文用 Adobe 宋体，加粗与标题直接使用 Adobe 黑体（不加伪粗），定理与斜体用 Adobe 楷体（闭源授权字体，不随仓库分发） | **明确报错拒绝**（需改用 XeLaTeX） | **本机已装 Adobe 中文字体时 XeLaTeX 已实测通过**（配 `font=minion` 与 `font=libertinus` 均通过）；pdfLaTeX 按预期拒绝 |
| `lxgw` | 检测本机是否安装 `LXGW Neo ZhiSong CHS` 与 `LXGW Neo XiHei` | 明确报错拒绝（需改用 XeLaTeX） | 本机安装霞鹜字库时 **XeLaTeX 已实测通过** |
| `sourcehan` | 检测本机是否安装 `Source Han Serif SC` 与 `Source Han Sans SC` | 明确报错拒绝（需改用 XeLaTeX） | 未安装思源字体时，**XeLaTeX 的缺失字体报错与 pdfLaTeX 的拒绝机制均测试通过** |
| `mac` | 检测 macOS 的 `Songti SC`、`PingFang SC`、`Kaiti SC` | 明确报错拒绝 | Windows 下按预期拒绝；**macOS 本机未实测** |
| `custom` | 由作者在导言区自行配置中文字体（宏包保留 `\songti`、`\heiti`、`\kaishu`、`\fangsong` 的默认定义以防未定义报错） | 由作者自行配置 | **XeLaTeX 已实测通过** |

### 单独指定楷体（`kaifont`）与定理正文字体（`thmfont`）
- **为何单独拆分 `kaifont`**：默认开源 `cjkfont=auto`（饮水字体）配套的楷体为现代手写风格的饮水文楷（`YinshuiWenKai`），字形与传统印刷中易楷体（`simkai`）差异较大。若希望正文与标题沿用饮水宋体、粗宋体（或思源、霞鹜、Adobe），同时把定理、假设、命题与作者单位中的楷体单独切换为传统楷体，直接传入 `kaifont=...` 即可，无需改动其他字体设置：

| `kaifont` | XeLaTeX 行为 | pdfLaTeX（PDF 模式）行为 |
|---|---|---|
| `auto`（默认） | 随当前 `cjkfont` 自动配对楷体 | 随当前 `cjkfont` 自动配对楷体 |
| `kaiti`（别名 `traditional`、`simkai`） | 优先 `simkai.ttf` / `KaiTi` → `STKaiti` → `Kaiti SC` → `Adobe Kaiti Std` → `FandolKai-Regular.otf` | 单独将文档中的楷体映射为 `simkai.ttf`（不影响宋体与黑体，需 Windows `zhwinfonts.tex`），**可与 `cjkfont=yinshui` 搭配使用** |
| `stkaiti` | 加载 `STKaiti`（macOS 兼容 `Kaiti SC`） | 明确报错拒绝（需改用 XeLaTeX） |
| `adobe` | 加载 `Adobe Kaiti Std`（或 `AdobeKaitiStd-Regular.otf`） | 明确报错拒绝（需改用 XeLaTeX） |
| `fandol` | 加载 `FandolKai-Regular.otf` | 明确报错拒绝（需改用 XeLaTeX） |
| `yinshui` | 加载 `YinshuiWenKai-Regular.ttf` | 单独将文档中的楷体映射为 `YinshuiWenKai-Regular.ttf`（不影响宋体与黑体，可与 `cjkfont=songhei` 搭配使用） |

- **定理类正文字体（`thmfont`）**：遵循 `ctexart` 与 `amsthm` 学术惯例，默认 `thmfont=kai`，全部 6 套版式的**假设、定理、命题、引理、推论、假说**（以及 LyX 扩展定理中的**公理、条件、猜想、断言、事实**）正文使用楷体（保留英文缩写与数字正体），而**定义（`definition`）、例（`example`）、注记（`remark`）、证明（`proof`）**（以及 LyX 中的**记号、问题**）保持正文宋体。若目标期刊要求定理内容使用宋体，传入 `thmfont=song` 即可切换。

### 关于传统“宋体 + 黑体 + 楷体”与粗宋体的说明
- 选择 `cjkfont=songhei` 或 `cjkfont=windows` 时，XeLaTeX 与 pdfLaTeX 均不使用合成伪粗体（正文用 `SimSun` 宋体、标题与加粗用 `SimHei` 黑体、定理与单位用 `KaiTi` 楷体），两种引擎下的排版观感基本一致。
- 若希望标题呈现真实**粗宋体**（而非黑体），保持默认 `cjkfont=auto`（饮水 `YinshuiSong-Bold.ttf`）并使用 **XeLaTeX** 即可。

### 中文字体、独立楷体与双引擎排版对比

下图展示同一份示例稿在 `layout=academy` 下的四组常用中文字体与独立楷体对比。图中假设、定理、命题采用楷体正文，定义、证明与注记保持正文宋体：

![四组中文字体与独立楷体实际排版对照](../examples/gallery/09_cjkfont_and_theorems.png)

下图对比传统“宋体 + 黑体 + 楷体”（`cjkfont=songhei`）在 **XeLaTeX**（左）与 **pdfLaTeX**（右）下的实际排版效果。两种引擎在标题、正文、定理楷体与证明宋体上保持一致，且均不使用合成伪粗体：

![XeLaTeX 与 pdfLaTeX 传统宋体黑体楷体（无伪粗体）并排对照](../examples/gallery/10_songhei_xe_vs_pdf.png)

### 换机器与换引擎字体核对清单
把稿件移到另一台电脑或切换 XeLaTeX / pdfLaTeX 编译后，建议按以下四条快速确认字体未跑偏：
1. **查文档类选项**：确认首行 `\documentclass` 保留了 `UTF8,fontset=none`。
2. **查日志回退提示**：在 TeX Live 2022–2025 或 Overleaf 上，默认 `cjkfont=auto` 提示找不到饮水字库并改用 Fandol / Windows 属于正常情况，不影响编译。
3. **查 PDF 嵌入字体**：在终端运行 `pdffonts main.pdf`（或在 PDF 阅读器“文档属性 → 字体”查看），确认中英文字体已全部嵌入（`emb = yes`）且未出现意外替代。
4. **目检标题与粗体**：放大查看一级节标题与表头，确认笔画边缘清晰，没有因缺少粗体字重导致的描边发虚伪粗体。

---

## 2. 西文正文、无衬线与数学字体选项

下表列出全部西文与数学字体选项。这些选项都在本机 Windows 11 + TeX Live 2024 下实测通过，字体正常嵌入且 PDF 文本可准确复制：

| 选项名（含别名） | XeLaTeX 西文正文 | XeLaTeX 数学字体方案 | pdfLaTeX 西文正文 | pdfLaTeX 数学字体宏包 | 实测结果 |
|---|---|---|---|---|---|
| `libertinus`（默认） | `LibertinusSerif` | `unicode-math`（`LibertinusMath`） | `libertinus-type1` | `newtxmath[libertinus]` | **两引擎均通过** |
| `stix2` | `STIXTwoText` | `unicode-math`（`STIXTwoMath`） | `stix2`（按需仅加载一次） | `stix2` | **两引擎均通过** |
| `erewhon`（别名 `utopia`） | `Erewhon` | `unicode-math`（`Erewhon-Math`） | `erewhon[lf]` | `newtxmath[utopia]` | **两引擎均通过** |
| `sourceserif`（别名 `sourceserifpro`） | 优先 `SourceSerif4`，否则 `SourceSerifPro` | `unicode-math`（`LibertinusMath`） | `sourceserifpro` | `newtxmath[libertinus]` | **两引擎均通过** |
| `cochineal` | `Cochineal` | `unicode-math`（`LibertinusMath`，字母与数字改用 `Cochineal`） | `cochineal[lf]` | `newtxmath[cochineal]` | **两引擎均通过** |
| `charter` | `XCharter` | `unicode-math`（`XCharter-Math`） | `XCharter` | `newtxmath[xcharter]` | **两引擎均通过** |
| `palatino`（数学别名 `newpx`） | `texgyrepagella` | `unicode-math`（`texgyrepagella-math`） | `newpxtext` | `newpxmath` | **两引擎均通过** |
| `times`（数学 `newtx`） | `texgyretermes` | `unicode-math`（`texgyretermes-math`） | `newtxtext` | `newtxmath` | **两引擎均通过** |
| `minion`（本机正版授权，不随包分发） | `MinionPro`（Scale 1.03） | `unicode-math`（`LibertinusMath`，字母与数字改用 `MinionPro`） | `MinionPro[lf,onlytext]` | `newtxmath[minion]` | **本机实测通过（未发生字体替代）** |

### 无衬线与数学花体选项
- **西文无衬线 `sansfont`**：支持 `auto`（按所选西文组合自动匹配：`libertinus` 统一配 `LibertinusSans` / `LibertinusSans-TLF`，`sourceserif` 优先配 `SourceSans3` 且未安装时自动改用 `SourceSansPro`，其余默认 `TeXGyreHeros`）、`heros`、`sourcesans`、`libertinus`、`myriad`（需本机授权字体：XeLaTeX 使用 Myriad Pro OTF，pdfLaTeX 需 Type 1 宏包 `MyriadPro.sty`，缺失时均明确报错）、`custom`。
- **数学花体 `cal`**：控制 `\mathcal{...}` 的花体样式，可选 `boondoxo`（默认）、`cm`、`stix`、`rsfso`，仅适用于 pdfLaTeX 下的 `newtxmath` 与 `newpxmath` 数学宏包；在 XeLaTeX `unicode-math` 或 `stix2` 下手动指定该选项时，宏包会发出提示警告。

### XeLaTeX 与 pdfLaTeX 已知差异清单
同一份源码可在 XeLaTeX 与 pdfLaTeX 下共同编译，但两套引擎的底层字体机制存在差异，使用前需留意以下几点：

| 对比维度 | XeLaTeX 表现 | pdfLaTeX 表现 | 使用建议 |
|---|---|---|---|
| **粗宋体（`\songti\bfseries`）** | 饮水 `YinshuiSong-Bold.ttf` 渲染真实粗宋体 | TeX Live 自带的 `zhmetrics` 与 `windows` 字体集通常将粗宋映射为黑体（除非本机额外装有支持粗宋体的字库适配） | 重视全部 6 套版式的真实粗宋体标题与 `\acadtblkai` 表头时，优先使用 **XeLaTeX** |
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

> [!NOTE]
> 以下配置已保留起步模板默认的 `bib=biblatex,bibstyle=gb7714-2015ay` 选项，可直接替换 `paper_xelatex.tex` 或 `paper_pdflatex.tex` 中的 `\usepackage[...]{acadpaper}`。如果您使用传统 `natbib`，删去 `bib=...` 即可；如果您使用 LyX 模板，请保留选项开头的 `lyx` 并删去 `bib=...`（由 LyX 菜单管理参考文献）。

```latex
% 1. 开源默认配置（XeLaTeX 与 pdfLaTeX 通用，默认学院版式简约版配钴蓝色板）
\usepackage[layout=academy,cjkfont=auto,font=libertinus,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}

% 2. 开源饮水宋体与黑体 + 传统中易楷体（定理与假设改用传统 simkai，双引擎均支持）
\usepackage[layout=academy,cjkfont=auto,kaifont=kaiti,font=libertinus,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}

% 3. 传统“宋体 + 黑体 + 楷体”（Windows 与 macOS 通用，无伪粗体；西文与数学独立选 STIX Two）
\usepackage[layout=academy,cjkfont=songhei,font=stix2,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}

% 4. 本机 Adobe 中文字体（宋体、黑体、楷体、仿宋）+ Adobe Minion Pro（仅 XeLaTeX）
\usepackage[layout=academy,cjkfont=adobe,font=minion,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}

% 5. 宽体衬线风格（Utopia / Erewhon，常用于经济学与计量经济学期刊）
\usepackage[layout=minimal,cjkfont=auto,font=erewhon,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}

% 6. 深蓝灰配色的瑞士风格版式（默认饮水中文字体 + Source Serif / Source Sans 西文；若本机已装思源宋体与黑体，可将 cjkfont=auto 改为 cjkfont=sourcehan）
\usepackage[layout=swiss,ornament=refined,cjkfont=auto,font=sourceserif,sansfont=sourcesans,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}

% 7. 自由组合示例（传统“宋体+黑体+楷体” + Erewhon 西文正文 + Libertinus 数学公式）
\usepackage[layout=moss,cjkfont=songhei,textfont=erewhon,mathfont=libertinus,
            bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
```

---

## 4. 圈码脚注与 PDF 文本复制准确性

正文第 1–20 条脚注自动采用标准 Unicode 圈码 `①`–`⑳`（`U+2460`–`U+2473`），第 21 条起自动改为括号数字 `(21)`。首页无标记作者题注（`authornote` 或 `\acadthanks`）不占用正文脚注编号，也不会生成 `(0)` 或无效链接目标。页底脚注、页脚线与通讯作者符号均与正文左边界对齐，正文圈码使用 `1.45em` 悬挂缩进排印（第 21 条起自动加宽），使圈码与脚注首行文字**基线对齐**（而非缩小悬空的上标），便于阅读。

- **XeLaTeX 方案**：圈码专门使用放大至 1.30 倍的 `LibertinusSerif-Regular.otf`（`Scale=1.30`）。这样既能保持 20 个圈码的圆圈大小一致，也能保证使用 Poppler 与 pypdf 两种工具提取 PDF 文本时均准确还原标准 `U+2460–U+2473` 码位，避开部分中文字库把 `①`–`⑩` 映射为装饰符号 `U+2780–U+2789` 或 Fandol 缺少 `⑳` 的缺陷；若环境中连 `LibertinusSerif-Regular.otf` 也缺失，则自动改为 `(N)`。
- **pdfLaTeX 方案**：启用 `glyphtounicode.tex` 与 `\pdfgentounicode=1`，保证 PDF 中圈码复制与超链接跳转同样准确。

---

## 5. 常见字体报错排查

| 报错提示 | 原因 | 解决方法 |
|---|---|---|
| `Requested 'cjkfont=yinshui' ... missing` | TeX Live 2022–2025 与 Overleaf 尚未内置官方饮水字库，或本机未安装 6 个饮水字体文件 | 改用 **`cjkfont=auto`**（在 XeLaTeX 下若无饮水字体，会自动改用内置开源 Fandol 字体）；也可升级至 TeX Live 2026、手动将 6 个饮水 TrueType 文件装入系统字体目录，或改用 `cjkfont=sourcehan` / `cjkfont=lxgw` |
| `CTeX 'fandol' fontset is not supported in direct pdfLaTeX PDF mode`（或 `adobe` / `sourcehan` / `lxgw` 报错） | pdfLaTeX 直接生成 PDF 不支持 OpenType 字体集 | 改用 `XeLaTeX` 编译，或在 pdfLaTeX 下改用 `cjkfont=auto` / `cjkfont=songhei` / `cjkfont=windows` |
| `Requested 'cjkfont=adobe' ... not found` | 本机未安装 Adobe 宋/黑/楷中文字体 | 安装正版 Adobe 中文字体（支持带版本号后缀的本机系统安装），或改用 `cjkfont=auto` / `cjkfont=songhei` |
| `Option 'kaifont=...' is only supported under XeLaTeX` | pdfLaTeX 下手动指定了 `stkaiti`、`adobe` 或 `fandol` 楷体 | pdfLaTeX 下仅支持 `kaifont=auto`、`kaiti`（`simkai.ttf`）与 `yinshui`；如需其他楷体请改用 XeLaTeX |
| `CJK fontset '<name>' was already loaded by ctexart; cannot switch to 'cjkfont=...'` | `\documentclass` 选项中漏写了 `fontset=none` | 在 `\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}` 中补上 `fontset=none` |
| `Explicit 'textfont=minion' requested, but ...` | 单独指定了商业字体，但本机尚未安装 | 改为开源配置 `font=libertinus` 或 `font=erewhon` |
