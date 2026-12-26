# 字体配方与双引擎配置手册（`docs/fonts.md`）

`acadpaper` 将字体拆分为彼此正交的轨道：中文（`cjkfont`）、西文衬线正文（`textfont`）、西文无衬线（`sansfont`）与数学公式（`mathfont` + `cal`）。通过 `font=...` 可一键设置西文与数学套餐，显式传入的 `textfont`/`sansfont`/`mathfont` 始终优先于套餐。

---

## 1. 中文字体所有权与解析规则（`cjkfont`）

所有公开开箱模板均在文档类选项中传入 `UTF8,fontset=none`，将中文字体控制权交由 `acadpaper` 统一调度。若文档类未写 `fontset=none`（即类已接管中文字体），`cjkfont=auto` 或与类相同的显式值会自动继承类字体，不重复加载；请求冲突字体集时报错并提示改用 `fontset=none`。

| `cjkfont` | XeLaTeX 行为 | pdfLaTeX（直出 PDF）行为 | 本机实测状态（Windows 11 / TL 2024） |
|---|---|---|---|
| `auto`（默认） | 优先官方 CTeX >= 2.6.8 饮水；否则六字重饮水 TTF 直接映射（`yinshui-xe-direct`）；缺件时受控回退 Fandol 并告警 | 探测 `ctex-fontset-yinshui.def`；缺失时若 `ctex-fontset-windows.def` 与 `zhwinfonts.tex` 齐全则受控回退 `windows` 并告警 | **Xe / pdf 均已实测通过**（注：本机 TL 2024 未内置上游饮水 `.def`，Xe 走 6-TTF 直接映射，pdf 走本机 `TEXMFCONFIG` 适配） |
| `yinshui` | 严格要求饮水六字重（`YinshuiSong-Regular/Bold`、`YinshuiHei-Regular/Bold`、`YinshuiWenKai-Regular`、`YinshuiZhuqueFang-Regular`），缺件报错 | 严格要求 `ctex-fontset-yinshui.def`，缺失报错 | **本机已实测通过**（官方 TL 2026 上游包待实测） |
| `fandol` | 显式加载 Fandol 开源字族 | **明确拒绝报错**（直出 pdfLaTeX 不支持 Fandol） | Xe：编译与 PyMuPDF 全通（Windows Poppler 缺 `Adobe-GB1` 语言包）；pdf：**预期拒绝通过** |
| `windows` | 探测 `SimSun`/`SimHei`/`KaiTi`/`FangSong` 后加载 | 要求 `ctex-fontset-windows.def` + `zhwinfonts.tex` | **Xe / pdf 均已实测通过** |
| `lxgw` | 探测 `LXGW Neo ZhiSong CHS` 与 `LXGW Neo XiHei` | 明确拒绝（需使用 XeLaTeX） | 本机安装霞鹜字库时 **Xe 已实测通过** |
| `sourcehan` | 探测 `Source Han Serif SC` 与 `Source Han Sans SC` | 明确拒绝（需使用 XeLaTeX） | 本机未装思源字库：**Xe 缺件拒绝 / pdf 拒绝均通过** |
| `mac` | 探测 macOS `Songti SC`/`PingFang SC`/`Kaiti SC` | 明确拒绝 | Windows 下预期拒绝；**macOS 原生环境未实测** |
| `custom` | 由作者在导言区自配中文字体（宏包保留 `\songti`/`\heiti`/`\kaishu`/`\fangsong` 兜底） | 由作者自配 | **Xe 已实测通过** |

### 关于 pdfLaTeX 下粗宋字重的引擎差异说明
- 上游 CTeX `zhmetrics` 与 `windows` 字体集在 pdfLaTeX 下常将粗宋体（`\songti\bfseries`）映射至黑体，而 XeLaTeX 下 `YinshuiSong-Bold.ttf` 可直接渲染真实粗宋体。
- 若投稿或审美严格要求真实粗宋体标题（如 `oxford`/`minimal`/`moss`），**优先推荐使用 XeLaTeX 引擎**。

---

## 2. 西文正文、无衬线与数学配方

下表列出全部已在本机 Windows 11 + TeX Live 2024 实测通过（全量字体嵌入、Unicode 文本完整可复制）的西文与数学配方：

| 配方名（含别名） | XeLaTeX 正文 | XeLaTeX 数学后端 | pdfLaTeX 正文 | pdfLaTeX 数学后端 | 实测结论 |
|---|---|---|---|---|---|
| `libertinus`（默认） | `LibertinusSerif` | `unicode-math` (`LibertinusMath`) | `libertinus-type1` | `newtxmath[libertinus]` | **双引擎 PASS** |
| `stix2` | `STIXTwoText` | `unicode-math` (`STIXTwoMath`) | `stix2`（按轨道单次加载） | `stix2` | **双引擎 PASS** |
| `erewhon`（别名 `utopia`） | `Erewhon` | `unicode-math` (`Erewhon-Math`) | `erewhon[lf]` | `newtxmath[utopia]` | **双引擎 PASS** |
| `sourceserif`（别名 `sourceserifpro`） | `SourceSerif4` 优先，否则 `SourceSerifPro` | `unicode-math` (`LibertinusMath`) | `sourceserifpro` | `newtxmath[libertinus]` | **双引擎 PASS** |
| `cochineal` | `Cochineal` | `unicode-math` (`LibertinusMath + Cochineal` 区间覆盖) | `cochineal[lf]` | `newtxmath[cochineal]` | **双引擎 PASS** |
| `charter` | `XCharter` | `unicode-math` (`XCharter-Math`) | `XCharter` | `newtxmath[xcharter]` | **双引擎 PASS** |
| `palatino`（数学别名 `newpx`） | `texgyrepagella` | `unicode-math` (`texgyrepagella-math`) | `newpxtext` | `newpxmath` | **双引擎 PASS** |
| `times`（数学 `newtx`） | `texgyretermes` | `unicode-math` (`texgyretermes-math`) | `newtxtext` | `newtxmath` | **双引擎 PASS** |
| `minion`（本机授权，不随包分发） | `MinionPro` (Scale 1.03) | `unicode-math` (`LibertinusMath + MinionPro` 区间覆盖) | `MinionPro[lf,onlytext]` | `newtxmath[minion]` | **本机严格零回退 PASS** |

### 无衬线与花体选项
- **无衬线 `sansfont`**：支持 `auto`（双引擎均按套餐智能匹配：`libertinus` 统一配 `LibertinusSans` / `LibertinusSans-TLF`，`sourceserif` 配 `SourceSans3`→`SourceSansPro`，其余默认 `TeXGyreHeros`）、`heros`、`sourcesans`、`libertinus`、`myriad`（仅本机授权 XeLaTeX OTF，pdfLaTeX 缺 `MyriadPro.sty` 时明确拒绝）、`custom`。
- **花体 `cal`**：`boondoxo`（默认）、`cm`、`stix`、`rsfso`，仅适用于传统 `newtxmath`/`newpxmath` 后端；在 `unicode-math` 或 `stix2` 下显式指定时会发出提示告警。

### 2.3 双引擎（XeLaTeX vs pdfLaTeX）已知差异与对齐边界清单
同一份源码在 XeLaTeX 与 pdfLaTeX 下均可稳定出稿，但两套引擎底层字体机制不同，以下边界须提前知晓：

| 维度 | XeLaTeX 表现 | pdfLaTeX 表现 | 建议 |
|---|---|---|---|
| **粗宋体（`\songti\bfseries`）** | 饮水 `YinshuiSong-Bold.ttf` 渲染真实粗宋体 | 上游 `zhmetrics`/`windows` 常将粗宋映为黑体（除非装有专用粗宋 TFM 适配） | 重视真实粗宋标题（`oxford`/`minimal`/`moss`）与 `\acadtblkai` 表头时首选 **XeLaTeX** |
| **数学大写希腊字母** | 统一启用 `math-style=TeX`（正体大写 `\Gamma,\Delta,\Sigma`） | 与 TeX 惯例一致（正体大写） | **双引擎已完全统一** |
| **默认无衬线（`font=libertinus`）** | `LibertinusSans` | `LibertinusSans-TLF` | **双引擎已完全统一** |
| **中文全角标点挤压与 `microtype`** | 启用全角挤压与西文标点悬挂（`protrusion`） | 启用 `ctexset{punct=quanjiao}` 与西文悬挂+字宽微调（`protrusion+expansion`） | 均已自动开启；个别行末微距可能略有 0.5pt 级差异 |
| **数学花体 `cal=`** | 由 OpenType `unicode-math` 字体自带花体决定 | 支持 `boondoxo`/`cm`/`stix`/`rsfso` 四档切换 | 双引擎稿件无需显式设 `cal=` |
| **自定义数学字体（`mathfont=custom`）** | 需自行配数学字体，并在设置后调用 `\acadSyncMathOperators` 同步 `\sin`/`\log` 等算子 | 同左 | 详见 `\acadSyncMathOperators` |

### `font=minion` 缺件时的安全回退规则
- 若仅写套餐 `font=minion` 且本机未安装授权 `MinionPro`：宏包发出告警，并将**套餐控制**的西文与数学轨道统一回退至本引擎的 Libertinus 基准，同时**完整保留**显式指定的分轨选项（例如 `sansfont=sourcesans` 不会被暗改）。
- 若**显式**指定 `textfont=minion`、`mathfont=minion` 或 `sansfont=myriad` 而字体缺失：宏包直接报错拒绝，绝不静默篡改显式分轨请求。

---

## 3. 五组开箱即用的推荐字体组合（直接复制）

```latex
% 1. 开源默认（双引擎通用，书卷清晰，强烈推荐）
\usepackage[layout=oxford,cjkfont=auto,font=libertinus]{acadpaper}

% 2. 经典经济/计量顶刊质感（Utopia/Erewhon 宽稳字形）
\usepackage[layout=minimal,cjkfont=auto,font=erewhon]{acadpaper}

% 3. 现代瑞士黑宋风格（思源衬线 + 思源无衬线）
\usepackage[layout=swiss,ornament=refined,cjkfont=auto,font=sourceserif,sansfont=sourcesans]{acadpaper}

% 4. 跨轨混搭示例（Erewhon 衬线正文 + Libertinus 数学公式）
\usepackage[layout=moss,cjkfont=auto,textfont=erewhon,mathfont=libertinus]{acadpaper}

% 5. 本机已购正版 Adobe Minion Pro（含 Myriad Pro 无衬线，仅 XeLaTeX）
\usepackage[layout=classic,ornament=refined,cjkfont=auto,font=minion,sansfont=myriad]{acadpaper}
```

---

## 4. 圈码脚注与文本复制保真

正文第 1–20 条脚注自动输出标准 Unicode 圈码 `①`–`⑳`（`U+2460`–`U+2473`），第 21 条起自动切换为括号数字 `(21)`；首页作者无标记题注（`authornote` / `\acadthanks`）不消耗首注计数，也不产生 `(0)` 或空超链接目标。页面底部脚注采用 `1.85em` 悬挂盒使圈码与脚注首行文字**基线平齐**（而非缩小悬空上标），兼顾清晰度与阅读节奏。

- **XeLaTeX 方案**：圈码标记定向取用放大校准的 `LibertinusSerif-Regular.otf`（`Scale=1.30`），在保持 20 枚圈码圆径均衡清晰的同时，确保 Poppler 与 pypdf 双提取器均精确输出标准 `U+2460–U+2473` 码位（规避部分中文字库把 `①`–`⑩` 逆映为 Dingbat `U+2780–U+2789` 或 Fandol 缺 `⑳` 的问题）；极端缺失环境下自动回退为 `(N)`。
- **pdfLaTeX 方案**：启用 `glyphtounicode.tex` + `\pdfgentounicode=1`，保证 PDF 内复制出来的圈码与超链接目标同样完整准确。

---

## 5. 常见字体报错速查

| 报错提示 | 原因 | 解决方法 |
|---|---|---|
| `Requested 'cjkfont=yinshui' ... missing` | TeX Live 2022–2025 与 Overleaf 尚未内置上游饮水字库，或本机尚未安装饮水六字重 TTF | 改用 **`cjkfont=auto`**（XeLaTeX 下自动平滑回退至内置开源 Fandol 字库，无需手工折腾）；或将饮水六字重 TTF 装入系统字体目录，或改用 `cjkfont=sourcehan` / `cjkfont=lxgw` |
| `CTeX 'fandol' fontset is not supported in direct pdfLaTeX PDF mode` | pdfLaTeX 不支持 OpenType Fandol 字体 | 改用 `XeLaTeX` 编译，或在 pdfLaTeX 下改用 `cjkfont=auto` / `cjkfont=windows` |
| `CJK fontset '<name>' was already loaded by ctexart; cannot switch to 'cjkfont=...'` | `\documentclass` 漏写 `fontset=none` | 在 `\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}` 中加上 `fontset=none` |
| `Explicit 'textfont=minion' requested, but ...` | 显式请求了商业字体但本机未安装 | 改回开源 `font=libertinus` 或 `font=erewhon` |
