# A18 真机 `file://` 导航门禁 + 全路由可访问性 / 对比度审计

**日期**：2026-12-10
**补的事**：A18 冻结追记（`design_a18_review/Review.md` §11.6）诚实披露的两项「未做」——真机 `file://` 导航门禁、全路由可访问性与对比度审计。
**性质**：**冻结后的只读审计**。不改 A18.html 一个字节、不改任何判据、不改任何治理状态、不新建候选。

> **本报告是 v4。** v1 的「A18≡A7≡A16 对比度相同」是**漏测造成的假恒等**；v2 的「0 console error」是**坏掉的监听器造成的空洞为真**；两处都已作废并修正，见 §6。**v4 只做了一件结构性的事**：把本目录从仓根的 `design_a18_gate/` 迁入冻结包内的 `design_a18_review/gate/`，让只拿到 `ROI_R12_Design_A18_Frozen.zip` 的复核者也能复跑本报告（此前证据落在冻结包之外，zip 里只有嵌入的摘要）。**迁移后已从新位置完整重跑：5 份 JSON 与 18 张截图与迁移前逐字节相同。**

---

## 0. 一句话结论

**门禁通过，且这次每个「0」都有可证明的检测器背书。** A18.html 在真机 Chrome 下从 `file://` 直开**零外部依赖、零 console 消息、零页面异常、零请求失败**；每视口 **79 个测量点**覆盖 31 路由 × 2 模式 + 8 个真实点击导航 + 7 步设计线点击流 + 详情屏 + 知识项；可访问性 **0 命中**；**A18 相对 A16 的候选特有差异 = 0 / 79 个计数型测量点**。
**但「计数相同」不等于「逐元素相同」**：变更屏上 **20 / 64 个元素的对比度比值确实变了**（A18 底色由白改页灰，比值一律略低于 A16），**跨过 AA 阈值的元素 = 0** ⇒ 无回归，但必须把这两句一起说，不能只说前半句。

---

## 1. 门禁对象与工具

| 项 | 值 |
|---|---|
| 受测件 | `design_a18_review/A18.html`，sha256 `9357eb42981a6e0eeeb2cecafed305f7831278097bb425bd458158a4772d7974`（= 根 registry 登记值） |
| 同尺对照件 | `A16_parent.html`（`894e4e6e…`，A18 的父候选）、`A7_baseline.html`（`b73d2de5…`，每轮不变的参考文件） |
| 浏览器 | 真 Chrome，`executable_path=/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`；外部 http 由 `ctx.route('http**')` **abort**（与 `capture_packet_a18.py` 同一约定） |
| 视口 | 1440×900、390×844（变更屏定向探针另加 1024×768） |
| 门禁脚本 | `gate_a18_file_nav.py`（v3）、`measure_v4_detail_contrast.py`（变更屏定向探针）、`gate_negative_control.py`（**文件级负控制**） |
| 原始结果 | `gate_A18_candidate_file_nav.json` / `gate_A16_parent_file_nav.json` / `gate_A7_reference_file_nav.json` / `v4_detail_contrast.json` / `gate_negative_control.json` |
| 证据截图 | `shots/A18_candidate/`、`shots/A16_parent/`、`shots/A7_reference/`（每件 6 张，共 18 张） |

**复跑**：

```bash
cd design_a18_review/gate
python3 gate_a18_file_nav.py                                       # A18 → gate_A18_candidate_file_nav.json
python3 gate_a18_file_nav.py ../A16_parent.html A16_parent
python3 gate_a18_file_nav.py ../A7_baseline.html A7_reference
python3 measure_v4_detail_contrast.py                              # 变更屏定向
python3 gate_negative_control.py                                   # 文件级负控制（必须全 PASS）

# 复跑后校验本目录：清单由父级 A18 manifest 统一持有（本目录不再自带第二份）
cd .. && awk '$2 ~ /^gate\//' MANIFEST.sha256 | sha256sum -c -
```

> 标签 `A18_candidate` / `A16_parent` / `A7_reference` 是**显式固定**的：默认标签取自文件名，
> 会被改名成 `A18_candidate`，且大小写不敏感的文件系统上 `gate_a18_*.json` 与 `gate_A18_*.json`
> 会**同名**——那会让复跑多出一个文件、清单随即验不过。
>
> **盘上与清单的差值**：`__pycache__/`（`gate_negative_control.py` import 门禁模块时生成，
> 头部含源文件 mtime ⇒ 重编译即换摘要）**故意不进清单**，与 A18 包同一惯例。
> 本目录 **27 个文件**（9 个根文件 + 18 张 PNG）全部由父级 `design_a18_review/MANIFEST.sha256`
> 以 `gate/` 前缀登记（本目录不再自带第二份清单，理由见 §9）。

**从 zip 副本复跑会看到什么（已实测，非推断）**：把 `ROI_R12_Design_A18_Frozen.zip` 解包到任意目录后重跑三份门禁，**测量结果逐字段相同**；每个 JSON 只有 **3 处**差异，且全是**位置相关的路径字符串**——`/target` 一处，加两个视口 `measurements[59]/call_error` 里**由 Chrome 生成的堆栈跟踪**各一处（形如 `file:///<解包路径>/design_a18_review/A18.html:441:690`）。**实质差异 = 0**。`target_sha256` / `source_sha256_before` 等**摘要锚点一致**，它们才是身份判据。堆栈跟踪是浏览器输出、无法在不后处理的前提下相对化 ⇒ **本门禁不承诺跨解包位置的逐字节相同**，判据是「实质差异 0 + 摘要锚点一致」。

---

## 2. 覆盖范围（每视口 79 个测量点）

| 组 | 点数 | 进入方式 |
|---|---|---|
| `routes` | **62** | `titleMap` 的 31 条路由 × **real / demo 两模式**，逐条 `go(r); render()` |
| `click_nav` | **8** | **真实鼠标点击** 8 个 `button.navbtn`（不是调函数） |
| `design_a_click` | **7** | **真实点击**：`机会管理` → `#a-row-O002` → 搜索无结果 → 清空筛选 → 再选中 → `.a-preview .a-primary`（**本轮唯一变更屏**）→ `.a-back` |
| `record_route` | **1** | `openRecord('O002')`（旧记录路由，**不在 `titleMap` 里**） |
| `knowledge` | **1** | **真实点击**知识项 `openKnowledge(...)`（合法入口） |

> **`record` 不在 `titleMap` 里** —— 它由 `openRecord()` / `A_detail()` 进入。v1 只遍历 `titleMap` ⇒ **整屏漏测**（§6）。

---

## 3. 门禁项与结果

| # | 门禁项 | 判据 | 结果 |
|---|---|---|---|
| G1 | `file://` 自足性 | 0 外部请求、0 requestfailed、0 console error、0 pageerror | **PASS**（三件 × 两视口全同；**检测器已自证**，见 §5） |
| G2 | 全路由可渲染 | 31 路由 × 2 模式逐条渲染：无抛异常、渲染文本非空、**且不是隔离占位态** | **PASS（real 模式 31/31 实内容）**；demo 模式 9 条是**设计内的隔离占位**（见 §3.2） |
| G3 | 真实点击通道 | 8 个导航按钮 + 7 步设计线 + 知识项，**鼠标点击**驱动；点击后 `route` 必须真的改变 | **PASS**（8/8 导航点击后 route 均改变，两视口） |
| G4 | 变更屏专项 | 详情栅格内**每个文字**的有效背景与对比度（定向探针 + 逐元素清单） | **PASS**（A18 无对比度回归，见 §4） |
| G5 | 可访问性 | 重复 id、无名控件、无 label 表单控件、无 alt 的 img；焦点环 computed 实测；`lang`/`title` | **PASS**（**0 命中**；焦点环 `solid 2px rgb(87,154,192)` offset 2px） |
| G6 | 对比度 | WCAG 2.1 AA：普通文本 ≥ 4.5，大字（≥24px 或 ≥18.66px 且 bold）≥ 3.0 | **FAIL（real 模式 5 类签名；全点 368 个违规元素实例）** —— 共有 trait，见 F2 |
| G7 | 标题层级 | 不得跳级（H1→H3） | **FAIL（2 条路由）** —— 共有 trait，见 F3 |

### 3.1 `file://` 自足性（G1）

三件 × 两视口，逐项全为 0：`external_requests_blocked=[]`、`request_failures=0`、`console_errors=0`、`page_errors=0`，且 **`console_all=0`**（页面**一条 console 消息都不产生**，不只是没有 error 级）。

A18.html **没有任何 `<script src>` / `<link href>` / `<img src>` 外部引用**，数据（`O`/`S`/`D`/`DP`/`LK`/`LST`/`R11K`）全部内嵌为 JS 字面量。
两个 `fetch()`（`/api/session`、`/api/session/<id>/abort`）只出现在 **OMP 只读会话面板**，需服务端，file:// 下不自动触发 ⇒ **不是 file:// 交付阻断项**（限制见 §8）。

> **这一行在 v2 里是「空洞为真」**：v2 的监听器把 `ConsoleMessage.type` 当方法调用，而它是 **property** ⇒ 监听器抛 TypeError ⇒ 计数器恒为空；而 A18 恰好不产生任何 console 消息 ⇒ 坏掉的监听器**从未被触发** ⇒ 「0 console error」什么也没证明。v3 改正写法，并由 §5 的负控制 M3/M4 **证明这些监听器确实会触发**。

### 3.2 路由遍历（G2）—— 模式感知

**real 模式（实内容）**：31 条路由逐条渲染，**0 异常、0 隔离占位** ⇒ 全路由实内容成立。
**demo 模式**：13 条路由在 A18.html:362 被设计为**隔离占位**（`DEMO / ISOLATED` / 「当前演示命名空间不读取候选台账」）。本门禁用**占位文本探测**把它们标出来，而不是把「渲染非空」当成通过：

```
demo 模式占位 9 条（实测）：map, sources, trends, changes, opportunities,
                           pipeline, calendar, perfpipe, capabilities
real 模式占位 0 条
```

⇒ 「全路由」claim 的准确表述：**real 模式下 31/31 路由渲染实内容**；demo 模式下其中 9 条按设计渲染隔离占位（这是**数据隔离**，不是缺陷），其余 22 条渲染实内容。

### 3.3 真实点击通道（G3）

8 个 `button.navbtn` 逐个**鼠标点击**，点击后读回 `route`：

| 点击 | 期望 route | 实测 route | 结论 |
|---|---|---|---|
| `go('overview')` | overview | overview | ✅ |
| `go('map')` | map | map | ✅ |
| `go('opportunities')` | opportunities | opportunities | ✅ |
| `go('projects')` | projects | projects | ✅ |
| `go('workforce')` | workforce | workforce | ✅ |
| `go('perfpipe')` | perfpipe | perfpipe | ✅ |
| `go('history')` | history | history | ✅ |
| `go('decisions')` | decisions | decisions | ✅ |

**8/8 点击后 route 均改变**（1440 与 390 两视口均是）⇒ 这是**真导航**，不是渲染派发。
7 步设计线点击流与知识项点击：**0 异常、0 console error**。设计线七步实测文本长度（1440）：`机会管理`→候选列表 3641 → `#a-row-O002` 3641 → 搜索无结果 575 → 清空筛选 3639 → 再选中 3641 → **`.a-preview .a-primary`（变更屏）746** → `.a-back` 3668。变更屏的 `route` 实测为 **`record`**。

### 3.4 可访问性（G5）

| 检查项 | A18 | A16 | A7 |
|---|---|---|---|
| 重复 id | 0 | 0 | 0 |
| 无可访问名控件 | 0 | 0 | 0 |
| 无 label 的表单控件 | 0 | 0 | 0 |
| 无 alt 的 img | 0 | 0 | 0 |
| `<html lang>` | `zh-CN` | `zh-CN` | `zh-CN` |
| `<title>` | `TopPrism \| Research Intelligence` | 同 | 同 |

焦点环实测（`getComputedStyle`，非截图推断）：`.navbtn` 聚焦后 `outline-style: solid`、`outline-width: 2px`、`outline-color: rgb(87,154,192)`、`outline-offset: 2px` ⇒ **焦点可见**。

### 3.5 对比度（G6）

**采样口径**：逐个「自身含文本」的**可见**元素，取 computed `color` 作前景，沿祖先链找**第一个 alpha > 0.95 的 backgroundColor** 作有效背景（不做两点采样，避免把 1px 分隔线读成填充色）。
**规模**：79 点合计 **368 个违规元素实例**（routes 320 = demo 178 + real 142；click_nav 30；design_a_click 14；record 2；knowledge 2）。**两个视口数字完全相同**。

**real 模式 31 路由点的签名表**（全部是次级文字，**无一条是正文**）：

| # | 前景 | 有效背景 | 比值 | 字号/字重 | 需 | 出现路由数 | 样例 |
|---|---|---|---|---|---|---|---|
| C1 | `#7e92a0` | `#f3f5f7` | **2.95** | 10px / 400 | 4.5 | 29 | `候选数据 · 截至 2026-12-05` |
| C2 | `#7e92a0` | `#f5f7f8` | **3.00** | 10px / 400 | 4.5 | 2 | 同类次级说明（另一底色） |
| C3 | `#637a8b` | `#f3f6f8` | **4.13** | 11px / 600 | 4.5 | 11 | 表头 `记录` |
| C4 | `#657c8b` | `#ffffff` | **4.37** | 11px / 400 | 4.5 | 6 | `登记来源` |
| C5 | `#976319` | `#fbefda` | **4.49** | 10px / 600 | 4.5 | 1 | `.badge.warn` `UNKNOWN` |

另有 **1 类仅出现在 demo 模式**：`#718797` on `#edf2f5`，比值 **3.32**，样例 `02`（序号小字）。
6 类全是**擦线未过**（2.95 / 3.00 / 3.32 / 4.13 / 4.37 / 4.49），不是数量级问题。

### 3.6 标题层级（G7）

`pipeline` 与 `perfpipe` 两条路由存在 `H1 → H3` 跳级（`1->3 "重点"`）。三件**完全一致**。

---

## 4. 变更屏专项（A18 相对 A16 唯一改动的屏）

### 4.1 为什么必须单独测

`a18_packet_diffs.json`：`A18_vs_A16` **仅** `4_detail_1440` 有 327 056 px 差异（bbox `[214,275,951,727]`），其余视图 0 px。
`a18_identity.json`：1440 差 327 056 px、1024 差 256 798 px、**390 差 0 px**。
`a18_geometry.json`：A16 `gridBg=rgb(255,255,255)`（白卡）→ A18 `gridBg=rgba(0,0,0,0)`（透明＝页面底色），主列不再拉伸（slack 96 → 17）。
⇒ **详情栅格内每个文字的有效背景都从白变成 `#f5f7f8`** ⇒ 其对比度**必然**随候选变化 ⇒ 必须逐元素量。

### 4.2 逐元素实测（`contrastAll`，每元素记 fg / 有效背景 / 比值 / 是否达标）

**@1440 / @1024**：

| 件 | `gridBg` | 栅格内 20 个文字的有效背景 | 文字数 | **不达 AA** | **最低比值** |
|---|---|---|---|---|---|
| **A18** | `rgba(0,0,0,0)`（页面底色） | `245,247,248` | 34 | **0** | **5.54** ✅ |
| A16 | `rgb(255,255,255)`（白卡） | `255,255,255` | 34 | **0** | 5.96 ✅ |
| A7 参考件 | `rgb(255,255,255)`（白卡） | `255,255,255` | 34 | **0** | 5.96 ✅ |

前景色直方图三件**完全一致** ⇒ **只有背景改了，前景未改**。

### 4.3 逐元素差分（A18 vs A16）—— 计数相同，profile 不同

| 视口 | 元素数 | 元素键集合相同？ | **比值发生变化的元素** | **跨过 AA 阈值的元素** | 不达 AA 的元素集合相同？ |
|---|---|---|---|---|---|
| 1440 | 64 / 64 | **是** | **20 / 64** | **0** | **是**（A18 ≡ A16 ≡ A7） |
| 390 | 50 / 50 | **是** | **0 / 49** | **0** | **是** |

@1440 的 20 个变化元素，**方向全部一致**（没有「一个被修好、另一个被弄坏」的抵消）：

| 前景 | 背景 A18 → A16 | 比值 A18 → A16 | 阈值 |
|---|---|---|---|
| `#536675` | `#f5f7f8` → `#ffffff` | 5.54 → 5.96 | 4.5 |
| `#28658a` | `#f5f7f8` → `#ffffff` | 5.89 → 6.33 | 4.5 |
| `#4b606f` | `#f5f7f8` → `#ffffff` | 6.10 → 6.56 | 4.5 |
| `#455b6a` | `#f5f7f8` → `#ffffff` | 6.61 → 7.10 | 4.5 |
| `#754913` | `#f5f7f8` → `#ffffff` | 7.19 → 7.72 | 4.5 |
| `#203442` | `#f5f7f8` → `#ffffff` | 11.98 → 12.87 | 4.5 / 3.0 |

⇒ **A18 的比值一律低于 A16**（页灰比白暗），但**最低的 5.54 仍高于 4.5** ⇒ **无对比度回归**。
（对照：A16 vs A7 参考件有 3 个元素比值不同 —— A7 是更早的设计，本就不同 ⇒ 「共有 trait」的结论必须靠**同尺逐元素比**，不能靠数数。）

### 4.4 截图佐证

`shots/` 内跨件逐字节比对：**`home` 与 `alist` 在 A18 与 A16 之间逐字节相同**（`5e5f09f8…` / `72f4d0ff…`），**只有 `adetail` 不同**（A18 `0c6fb45e…` vs A16 `0e6e9ebb…`）⇒ 与 packet diff 的结论独立吻合。

---

## 5. 门禁自证（非空转）

### 5.1 页面内注入自证（对比度 / 可访问性检测器）

| 检测器 | 注入 | 期望 | 实测（三件 × 两视口全同） |
|---|---|---|---|
| 对比度 | 前景改成**与其有效背景同色** | 必判违规 | 比值 → **1.00**，判违规 ✅ |
| 对比度 | 改成**已知高对比**前景 | 必不判违规 | 比值 → **14.32**（1440）/ **21.00**（390），不判违规 ✅ |
| 可访问性 | 注入重复 id | 必检出 | 重复 id **0 → 1** ✅ |
| 可访问性 | 注入两个无 label 的 input | 必检出 | 无 label 控件 **0 → 2** ✅ |
| 可访问性 | 注入无名 button | 必检出 | 无名控件 **0 → 1** ✅ |

### 5.2 **文件级**负控制（`gate_negative_control.py`）—— 对副本注入真实缺陷

对 A18.html 的**副本**注入四类缺陷，要求门禁逐条抓到；并验证**原件字节未动**：

| 注入 | 对应检测器 | 期望 | 实测 |
|---|---|---|---|
| M1 追加 CSS 把 `.a-label` 改成近底色 | 对比度 | 必抓到 | 详情屏违规 **2 → 3**，最低比值 **3 → 1.01** ✅ |
| M2 改副本里**生效的那一个** `go()`，让 `map` 抛错 | 路由渲染 | 必抓到 | `map_route_error = __MUT_ROUTE__`（baseline 无错）✅ |
| M3 追加 `console.error('__MUT_CONSOLE__')` | console 监听器 | 必抓到 | mutant 捕获到 `__MUT_CONSOLE__`（baseline 为空）✅ |
| M4 追加 `fetch('__mut_missing__.json')` | requestfailed 监听器 | 必抓到 | mutant 捕获到 `net::ERR_FILE_NOT_FOUND` ✅ |

**六项断言全 PASS**（含 `baseline_is_clean`、`original_file_untouched`）⇒ 每个「0」都有**能失败的对应物**。

---

## 6. 三处方法论更正（v1 / v2 的错误，均已作废并修正）

**更正一（v1）—— 漏测变更屏**：v1 只遍历 `titleMap` 的 31 个键。`record`（记录详情）**不是 `titleMap` 的键**，它由 `openRecord()` / `A_detail()` 进入 ⇒ **A18 相对 A16 唯一改动的那一屏被整屏漏测** ⇒ v1 的「A18 ≡ A7 ≡ A16 对比度相同」是**漏测造成的假恒等**（只证明「没测的那屏没问题」）。若 V4 的底色改动把某条文字推过 4.5，v1 会给出「无回归」的**错误结论**。
**修正**：路由扩到 31 × 两模式；新增 `openRecord` 与**真实点击**的变更屏；新增 8 个导航按钮的**鼠标点击**通道；新增逐元素清单与定向探针。

**更正二（v2）—— 坏掉的监听器造成空洞为真**：v2 把 `ConsoleMessage.type` / `Request.failure` 当**方法**调用，而它们在本版 Playwright 是 **property** ⇒ 监听器抛 TypeError ⇒ 计数器恒为空；而 A18 **恰好不产生任何 console 消息** ⇒ 坏掉的监听器从未被触发 ⇒ 「0 console error / 0 request failure」**什么也没证明**。
**修正**：改用属性访问；新增 `console_all` 记录全部消息类型；并由 §5.2 的 M3/M4 负控制**证明监听器确实会触发**。

**更正三（v2）—— home 截图是错帧**：截图循环里 `home` 不做任何导航，拍到的是上一段遗留状态；实测 `home_1440x900.png` 与 `alist_1440x900.png` **逐字节相同** ⇒ 「home」不是 home。
**修正**：拍 home 前 `page.goto(uri)` 重新载入；现在 `home ≠ alist`，且跨件比对显示 home/alist 在 A18≡A16、只有 adetail 不同（§4.4）。

---

## 7. 三项发现的裁定

### F1 —— `knowledge-record` 在**非法入口**下抛 `TypeError`

* **实测**：`go('knowledge-record')` 且 `knowledgeId === null` 时，`renderAgent`（A18.html:441）读 `k.title` 抛 `TypeError`。
* **定位**：`knowledgeId` 声明为 `let knowledgeId=null`（411 行）；真实入口 `openKnowledge(id)`（428 行）**先**赋 `knowledgeId=id` **再** `go('knowledge-record')`；列表项（427 行）走 `openKnowledge('${k.id}')` ⇒ **UI 无任何路径裸调 `go('knowledge-record')`**。
* **合法入口实测**（**真实点击**知识项）：`route=knowledge-record`、`knowledgeId=K001`、渲染 512 字符、**0 异常、0 console error**。
* **裁定**：**不是用户可达缺陷**，是内部状态未校验的潜在脆弱点（缺 `knowledgeId` 为空时的 guard）。**三件共有** ⇒ 非 A18 引入。
* **建议**：补它是一行防御，但属**代码改动**而非门禁整改，**不在本次只读审计范围内**；登记为已知遗留，交所有者决定是否值得为一行防御重开冻结态。

### F2 —— 对比度未达 WCAG AA（real 模式 5 类签名）

* **实测**：见 §3.5。real 模式 5 类 + demo 模式独有 1 类；与 A7 参考件、A16 父件**逐测量点相同**。
* **裁定**：**共有 trait**，非 A18 引入。严重度低（全是次级文字，无正文），但真实存在，对外交付时可被指出。
* **不能在本冻结态上就地整改**：改色阶会破坏 Review §2 的三条像素恒等判据与跨轮盲评可比性。
* **建议路径**：作为**下一轮候选（A19）**立项，走本线既有流程（反事实先验 → 三阶段检查 → 盲评包）。属设计/合规取舍，**需所有者裁决**。

### F3 —— 2 条路由 `H1 → H3` 跳级

* **实测**：`pipeline`、`perfpipe`。三件共有。
* **裁定**：共有 trait，不阻断；整改需改 DOM 结构，同样只能走新一轮。

---

## 8. 本次**未做**（诚实披露）

- **只测了 Chrome**（真机 macOS Chrome）。未测 Safari / Firefox / Edge ⇒ 跨浏览器差异**未知**。
- **未做屏幕阅读器实测**（VoiceOver / NVDA）⇒ ARIA 语义的实际朗读效果**未知**。
- **未跑 axe-core 等第三方规则集** ⇒ 本次是**自建探针**，**不等于完整无障碍合规**。
- **未做全键盘流程逐元素录制**（Tab 序逐项断言）⇒ 只实测了单个焦点环的可见性；**未测 390px 下是否有折叠菜单/汉堡**（实测 8 个 navbtn 在 390 仍可点且 route 改变）。
- **未测** 打印样式、`prefers-reduced-motion`、`prefers-color-scheme`（暗色）、高缩放、触控手势。
- **未做真机 `file://` 下的「发起只读会话」** ⇒ `fetch('/api/session')` 需要服务端，file:// 下该功能不可用（**非阻断**，属功能依赖说明）。
- **未做独立第三方复核** ⇒ 本报告是**开发者本地测试记录**，不是独立验收（沿用 A15 closeout §8 的口径）。
- **本审计不构成独立第三方复核**，也**不改变任何治理状态**：未晋级、未解冻、未改判据、未改任何候选字节。

---

## 9. 对冻结态的影响

- **A18 冻结态维持不变**。本次**没有**发现候选特有缺陷（计数型差异 0 / 79；变更屏跨阈值元素 0），**不构成解冻理由**。
- F2（对比度）与 F3（标题跳级）均为**共有 trait**，且整改会破坏 §2 的像素恒等判据与跨轮可比性 ⇒ **只能作为下一轮候选（A19）立项**，需所有者裁决。
- 本门禁结果已作为**日期追记 §12** 追加到 `design_a18_review/Review.md`（§1–§11 逐字节未改，可密码学还原），并按既定顺序重建 **A18 manifest → A18 zip → 根 registry**。
- 本目录已迁入冻结包 **`design_a18_review/gate/`**，由父级 `design_a18_review/MANIFEST.sha256` 统一覆盖，**不再自带第二份 manifest** —— 每个 review 目录恰好一份 manifest 是既定惯例，且重建脚本 `manifest_entries()` 是**按文件名**排除 `MANIFEST.sha256`（不限层级），嵌套的同名清单会被挡在 manifest 与 zip 之外。单独校验本目录见 §1 复跑块末尾那条 `awk` + `sha256sum -c`。
- **根 registry 仍为 17 条，不受本次迁移影响**：`registry_entries()` 按**固定命名清单**登记（`A15_MEMBERS` / `PROVENANCE` / `FIXED_MEMBERS` + manifest + zip + builder），**不随目录内文件数变化**；gate 的 27 个文件经 `MANIFEST.sha256` → registry 第 12 条**传递覆盖**。
