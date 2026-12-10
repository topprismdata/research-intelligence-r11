# ROI R12 · Design A · A19 轮评审记录

**轮次**：A19（2026-12-10 开启）
**性质**：**在 A18 冻结态之上**做三项所有者裁决的修复（F1 / F2 / F3）。
**A18 冻结态不变**：`A18.html` / `A16_parent.html` / `A7_baseline.html` 三件字节未动，A18 包清单与根 registry 全绿。

---

## 1. 本轮字节范围

| 项 | 值 |
|---|---|
| 父候选 | `design_a18_review/A18.html` = `9357eb42981a6e0eeeb2cecafed305f7831278097bb425bd458158a4772d7974` |
| 参考件（M） | `design_a19_review/A7_baseline.html` = `b73d2de55ace80114911cd886562cf15f28c1565b45aa342b6966dce7918a101`（= `A7_baseline.html`，与 A18/A16 各轮**同一份**） |
| 本轮候选 | `design_a19_review/A19.html` = `faa33f9166905c844d75cc800aa1aaf7362b3fe19852cb6937efed9a757f5f2a` |
| 字节范围 | **7 处源内枚举编辑**（F1 ×1、F2 ×5、F3 ×1） |
| 字节域证明 | 把 7 处编辑**反向**执行后**逐字节还原 A18**（`build_a19.py` 内断言） |

**构建纪律**（承 `roi-design-a-candidate-round` §5 / §6）：每处替换断言命中次数为 1；载荷经 `repr` 往返自证；反向还原断言；替换后另断言三处**不在范围内**的 `<h3>` 原样保留。

### 1.1 七处编辑逐条

| # | 位置 | 旧 | 新 | 归属 |
|---|---|---|---|---|
| 1 | `A18.html:441` `renderAgent` | `let k=R11K.find(k=>k.id===knowledgeId);document.getElementById('ctx').innerHTML=` | 同句后加 `if(!k){document.getElementById('ctx').innerHTML='';return;}` | **F1** |
| 2 | `.footer{…}` | `color:#7e92a0` | `color:#62727d` | **F2** |
| 3 | `th{…}` | `color:#637a8b` | `color:#5d7383` | **F2** |
| 4 | `.kpi span{…}` | `color:#657c8b` | `color:#627887` | **F2** |
| 5 | `.badge.warn{…}` | `color:#976319` | `color:#956219` | **F2** |
| 6 | `.lcstage small{…}` | `color:#718797` | `color:#5e707d` | **F2** |
| 7 | `pipeline()` 卡片标题 | `<h3>${E(k)}</h3>` | `<h2>${E(k)}</h2>` | **F3** |

**F2 为什么是「改源色值」而不是注入覆盖**：实测按选择器一刀切（`th{color:…!important}`）只覆盖 359/368，残留 9 个，其中 **8 个 `th` 原本合规**（由另一条规则管辖、表背景也不同），被一刀切打到 4.38 < 4.5。改源规则色值则只影响该规则**实际管辖**的元素。新色值由 `plan_f2.py` 按「该规则管辖元素出现的全部背景」实算。

**F3 为什么只改一处**：全文共 **4 处 `<h3>` 模板** —— `assets`/`history` 的 2 处与 `detail` 的 1 处**都没有跳级**（实测层级分别为 `[1]`、`[1,2,…,2]`），改动它们只会制造无谓像素变动；唯一有跳级的是 `pipeline()` 的卡片标题（层级 `[1,3,3,3,3,3]`），而 `perfpipe` 路由**复用同一函数**（`case'perfpipe':return pipeline()`）⇒ 一处即覆盖两条路由。

---

## 2. 所有者签署的裁决

**裁决文件**：`design_a19_review/scope_decision.md`（2026-12-10，附全部实测依据）

| 项 | 裁决 |
|---|---|
| **F1** `renderAgent` 空值守卫缺失 | **修** —— 1 处守卫 + 1 条新增「路由级非崩溃」判据 |
| **F2** 对比度未达 WCAG AA | **全修** —— 按 (前景,背景) 组合逐处改源色值 |
| **F3** 标题层级跳级 | **修 · 换标签 `h3`→`h2`** —— 语义正确；代价落在盲评包外的两条路由 |

**明确不在本轮范围**：F2 若仍有未覆盖的组合只能作已知遗留（不得为让判据变绿而放宽阈值）；F3 的 ARIA 覆盖变体未采纳；A18 §12.9 披露的其余「未做」不在本轮。

---

## 3. 改了什么：实测前后

### 3.1 F1 —— 路由级崩溃（真缺陷，UI 不可达）

| 事实 | 值 |
|---|---|
| 崩溃复现 | 真机 Chrome / `file://`：`TypeError: Cannot read properties of undefined (reading 'title')`，栈顶 `renderAgent (A18.html:441:690)`；1440 与 390 一致 |
| 根因 | `let k=R11K.find(k=>k.id===knowledgeId); … E(k.title)`，`knowledgeId=null` ⇒ `k` 为 undefined |
| 注意 | `knowledgeDetail()`（第 430 行）**已有**守卫 `if(!k)return knowledgePage();`；缺守卫的是 `renderAgent` |
| 合法入口 | `openKnowledge('K001')` **不抛**，`knowledgeId` 先赋值再跳转 |
| UI 可达性 | 31 路由 × **997 个可点击元素**：引用 knowledge 的处理器 **13 个全部是 `openKnowledge('K0xx')`**，**直接 `go('knowledge-record')` 的 0 个**；逐个真实点击 ⇒ 进入时 `knowledgeId` **恒非空** |
| 修后 | `A19_route_no_crash` **0 违规 / 31 路由**（两模式） |
| 像素代价 | **0 px**（不可达路径；合法路径行为不变） |

### 3.2 F2 —— 对比度

| 事实 | 值 |
|---|---|
| 改前 | **368** 个违规元素实例（各测量点之和）/ **5 类 (前景,背景) 组合**；A18、A16、A7 **逐测量点完全相同** ⇒ 共有 trait |
| 主导项 | `.footer` `rgb(126,146,160)` on `rgb(243,245,247)` ⇒ **2.95**（最差） |
| 改后 | **0**（同一把尺，31 路由 × 2 模式） |
| 新色值的达标情况 | `.footer` 2.95→**4.55**；`th` 4.13→**4.55**；`.kpi span` 4.37→**4.55**；`.badge.warn` 4.49→**4.55**；`.lcstage small` 3.32→**4.55** |
| 像素代价 | 盲评包 **7 001 px** 合计（1440 四视图各 1 387–1 405 px ≈ **0.108%**；**390 两视图与 1024 视图 0 px**） |
| 标尺对照 | A18 相对 A16 的已知差异 = **327 056 px** ⇒ 本轮代价约为其 **1/47** |
| 连带效应 | 修完**不再是共有 trait**（A19 优于 A7 参考件）。跨轮可比性不丢：§0/§9 只认同轮 K−M 差，**M 侧 A7 本轮逐字节未动**（8 张 M PNG 与 A18 轮同一份，逐字节相同） |

### 3.3 F3 —— 标题层级

| 事实 | 值 |
|---|---|
| 位置 | **仅 `pipeline` 与 `perfpipe`**（real 模式），层级 `[1,3,3,3,3,3]`，h3 文本 `重点/储备/观察/快速筛查/待核验` |
| 共有性 | A18/A16/A7 三件跳级完全相同 ⇒ 共有 trait |
| 盲评包中性（**非空洞**） | 这两条路由**不在**盲评包 8 个视图里；实测包内三个视图状态（overview / opportunities / record）**h3 数量均为 0**、h2 各 2 个 |
| 换标签代价 | pipeline/perfpipe 各 **70 600 px @1440（5.4475%）**、**25 894 px @390（7.8667%）**；**盲评包 0 px** |
| 修后 | `A19_no_heading_jump` **0 跳级**（31 路由 × 2 模式） |
| 语义 | 卡片标题本就是页面的一级分区，`h2` 是正确层级（页内无 `h2` 可继承 ⇒ 引用 h2 不构成跳级） |

---

## 4. 三阶段检查（冻结判据套件）

**套件**：`check_a19.py`，由 `gen_check_a19.py` 从**冻结的** `design_a18_review/check_a18.py` 生成。
**对比度尺**：`MEASURE_FN` 在生成时**从冻结包的门禁源码**（`design_a18_review/gate/gate_a18_file_nav.py`）抽取注入 ⇒ 与 A18 的 file:// 门禁**同一把尺**（抽取时 sha256 `dc0812ab70ea8ab5…`）。

| 相位 | 目标 | 通过 | 说明 |
|---|---|---|---|
| `A7_CONTROL` | A7 参考件 | **54 / 103** | 参考件本身不满足 A18/A19 的判据（预期；它不是本轮候选） |
| `RED_A18` | A18 父候选 | **94 / 103** | 失败 **9 条记录** = 3 条判据 × 3 视口 |
| `GREEN_A19` | A19 本轮候选 | **103 / 103** | 全绿 |

**RED 恰好失败的三条 DISCRIMINATING**：`A19_route_no_crash`、`A19_contrast_aa`、`A19_no_heading_jump`。
**两条 INVARIANT**（本轮范围守卫，RED 与 GREEN 都必须通过）：`A19_invariant_pipeline_cards`（F3 不得动卡片数与标题）、`A19_invariant_footer_present`（F2 不得动页脚存在与文本）。

⇒ **五件断言全部为 True**：`red_fails_exactly_discriminating` / `green_fully_green` / `red_invariants_pass` / `green_invariants_pass` / `control_fails_all_discriminating`（第五件：A7 基线必须失败全部 DISCRIMINATING 判据；A7 还会额外失败更早轮次判据、属预期，故只断言「DISCRIMINATING 全在其中」而非「恰好只失败 DISCRIMINATING」，见 `scope_decision.md` §4）。
⇒ 冻结判据的 id 与顺序、以及 38 处 `record()` 调用在生成前后**逐条核对未改动**（`gen_check_a19.py` 自证）。
⇒ 失败**记录数**与去重后的**判据 id 数**分别报告（记录数 ≠ 判据数）。

### 4.1 外部常设行为门

`roi-a7-keyboard-gate.py`、`roi-a8-p2-geo.py` **不在本工作集内** ⇒ 本轮**不引用**其结论，也**不把空输出当通过**（沿用 A18 §7 的口径）。

---

## 5. 像素恒等 / 作用域证明（三腿，阈值 0）

抓包脚本 `capture_scope.py` 是冻结盲评包抓包脚本的副本，并已验证「不注入时副本的 K 侧 8 张 PNG 与冻结包**逐像素 0 差**」⇒ 本节数字与冻结包**同尺度**。

| 腿 | 内容 | 结果 |
|---|---|---|
| **腿 1** | 未被改变触达的视口（390 / 1024）上 A19 与 A18 逐像素相同 | **0 px**（390 = 0，1024 = 0） |
| **腿 2** | 确实改变的视口（1440）上 A19 与 A18 **必须不等**（否则腿 1 是空洞的） | **7 001 px** |
| **腿 3** | 字节域：7 处编辑反向执行后逐字节还原 A18 | 通过（`build_a19.py` 断言） |

逐视图差分（K 侧，A19 vs A18）：`home_1440` 1405 · `list_selected_1440` 1397 · `list_empty_1440` 1397 · `detail_1440` 1405 · `list_390` 0 · `detail_390` 0 · `focus_1440` 1397 · `list_1024` 0。
**M 侧（A7 参考件）8 张与 A18 轮逐字节相同** ⇒ 参考件跨轮一致。

---

## 6. 盲评轮

**形式**：K = A19（本轮候选）vs M = A7 参考件；16 张包（`packet/K_1..K_8` / `packet/M_1..M_8`），3 席独立读图评审。
**席位**：3 席均为 `scout` 座、同一 brief（`advisor_brief_local_a19.txt`）、同一模型 `minimax-code-cn/MiniMax-M3.1-Flash`；无缺席席。

**可采信性（机器判定，非相信）**：`check_admissibility_a19.py` 以「页面实际可见文本 token − 简报 token」判席位是否真看了图。三席 seen = **52 / 59 / 58**（阈值 4），全通过；命中样本含 `frontieror` / `hold` / `dis-chem` 等页面特有 token。（上一轮曾出现 `images=no` 席位产出格式合规但未见图的判决 ⇒ 此闸门为强制前置，接入 `check_ledger_a19.py`。）

**分数（同轮 K−M 可比；跨轮不可比）**：

| 席 | K 均值 | K 最低 | M 均值 | M 最低 | K−M |
|---|---|---|---|---|---|
| A | 8.88 | 8.8 | 8.32 | 7.8 | +0.56 |
| B | 8.80 | 8.6 | 7.82 | 7.6 | +0.98 |
| C | 8.78 | 8.5 | 7.78 | 7.5 | +1.00 |

**三席 K−M 全为正** ⇒ K 稳定优于参考件 M。按冻结规则，**均值只作方向性信号**，判停靠绿套件 + 逐条实测裁定（§4 / 账本）。

**子主张裁决**：`a19_ledger.md` 枚举 **27 条**带缺陷主张（席 A 10 / 席 B 8 / 席 C 9），分六桶穷尽：
reference-side **21** · advisor-misread **3** · candidate-specific **0** · shared-K-and-M **2** · known-leftover **1** · inherited-from-parent **0**。
`check_ledger_a19.py` 结构校验 **OK** + 变异测试 **10 / 10 全 caught**。
（桶数经 §13 追记复桶：C01 由 `candidate-specific` 改判 `shared-K-and-M`。）

**结论（不依赖盲评均值）**：K 的优势不是席位偏好，而是 **M（参考件）一侧的真实缺陷被 K 修掉 / 本地化**——
`UNKNOWN` / `checked_on` 原始 token、footer 出视口、移动丢字段标签、`重置` 独行**全部只在 M 侧**（reference-side 21 条）；
**K 侧候选特有缺陷 = 0 条**（原记 1 条 C01，经逐特征复算后改判，见 §13 追记）。
K 与父候选 P 在 390 / 1024 视图**逐像素相同** ⇒ 本轮改动未在这些视图引入新缺陷。

---

## 7. 已知遗留

| 项 | 性质 | 处置 |
|---|---|---|
| **F2 改为「不再是共有 trait」** | 本轮**有意**造成：修完后 A19 不再与 A7 参考件共有这 5 类对比度问题 | 已知后果，非缺陷；A19 优于参考件 |
| **F3 的 ARIA 覆盖变体未采纳** | 0 px 但需把跳级判据口径从「DOM 标签」改为「可访问性层级」 | 所有者裁决不采纳；若日后重开，需先改判据口径 |
| **`A19_invariant_pipeline_cards` 把 pipeline 卡片数写死为 5** | 判据的护栏是「数量 + 标题非空且唯一」 | 若日后数据源增删优先级类别，该 INVARIANT 需随数据更新 |
| **A18 §12.9 披露的其余未做项** | 跨浏览器、屏幕阅读器、axe-core、Tab 序录制、打印/reduced-motion/暗色/高缩放/触控 | 不在本轮范围（见 §8） |

---

## 8. 本轮明确未做

- **未测 Safari / Firefox / Edge** ⇒ 跨浏览器差异**未知**。
- **未做屏幕阅读器实测**（VoiceOver / NVDA）⇒ ARIA 语义的实际朗读效果**未知**。本轮的 F3 是**语义**修复（`h3`→`h2`），其无障碍收益**未经屏幕阅读器验证**。
- **未跑 axe-core 等第三方规则集** ⇒ 本轮的自建探针**不等于完整无障碍合规**；`A19_contrast_aa` 用的是 WCAG 2.1 AA 的对比度阈值，**未覆盖** axe-core 的其余规则。
- **未做全键盘流程逐元素录制**（Tab 序逐项断言）。
- **未测** 打印样式、`prefers-reduced-motion`、`prefers-color-scheme`（暗色）、高缩放、触控手势。
- **未做真机 `file://` 下的「发起只读会话」** ⇒ `fetch('/api/session')` 需要服务端（**非阻断**）。
- **未做独立第三方复核** ⇒ 本文件是**开发者本地测试记录**，不是独立验收（沿用 A15 closeout §8 / A18 的口径）。
- **未把 A19 登记进根 registry** ⇒ 按 §12 的纪律，registry 跟随所有者关于*何时*登记的决定，不是*是否*；A19 是否晋级由所有者裁决。

---

## 9. 限制

- **跨轮不可比的是席位分数**：盲评均分只认同轮 K−M 差（§0：同一静态特征在两轮分别得 9.0 与 7.8，席内差可达 0.54）。M 侧参考件本轮逐字节未动 ⇒ K−M 差可跨轮读。
- **像素代价只覆盖盲评包的 8 个视图**：F3 的真实影响在 `pipeline`/`perfpipe` 两条**不在包内**的路由上（各 70 600 px @1440），盲评包看不见。
- **对比度按「有效背景 = 沿祖先链第一个 alpha>0.95 的 backgroundColor」判定**，不做两点采样；该口径与 A18 的 file:// 门禁**完全一致**，但与某些像素级采样口径可能有出入。
- **判据套件用 `page.set_content()` 加载 HTML**（沿用 A18 的口径），不是 `file://`；本轮的 `file://` 侧证据来自 A18 冻结包的门禁。

---

## 10. 机器核对表（供 `check_record_a19.py` 对账）

| 键 | 值 |
|---|---|
| `A19_sha256` | `faa33f9166905c844d75cc800aa1aaf7362b3fe19852cb6937efed9a757f5f2a` |
| `A18_parent_sha256` | `9357eb42981a6e0eeeb2cecafed305f7831278097bb425bd458158a4772d7974` |
| `A7_baseline_sha256` | `b73d2de55ace80114911cd886562cf15f28c1565b45aa342b6966dce7918a101` |
| `phase_A7_CONTROL_total` | `103` |
| `phase_A7_CONTROL_pass` | `54` |
| `phase_A7_CONTROL_canonical_digest` | `3b35d15181e544b96027cd1e297af87b06428d66015f317a26e4ff3afcf9957b` |
| `phase_A7_CONTROL_failing_ids` | `1ab0f1057c0b85fe` |
| `phase_RED_A18_total` | `103` |
| `phase_RED_A18_pass` | `94` |
| `phase_RED_A18_canonical_digest` | `cc9116d848f0ea60db4f98a8a4d5b44ca525a188cf28b450bf4eef8ef8220af4` |
| `phase_RED_A18_failing_ids` | `0ad59a149b55e82e` |
| `phase_GREEN_A19_total` | `103` |
| `phase_GREEN_A19_pass` | `103` |
| `phase_GREEN_A19_canonical_digest` | `365ecc4dbbeeccaf46209bc6e4926699d8c118b34282115f13bc328f044cb591` |
| `phase_GREEN_A19_failing_ids` | `e3b0c44298fc1c14` |
| `identity_leg1_unscoped_px` | `0` |
| `identity_leg2_scoped_px` | `7001` |
| `identity_view_K_1_home_1440` | `1405` |
| `identity_view_K_2_list_selected_1440` | `1397` |
| `identity_view_K_3_list_empty_1440` | `1397` |
| `identity_view_K_4_detail_1440` | `1405` |
| `identity_view_K_5_list_390` | `0` |
| `identity_view_K_6_detail_390` | `0` |
| `identity_view_K_7_focus_1440` | `1397` |
| `identity_view_K_8_list_1024` | `0` |
| `packet_files` | `16` |

**散文侧的三相位数字**（与上表逐项对上）：
A7_CONTROL 通过 54 / 103；RED_A18 通过 94 / 103；GREEN_A19 通过 103 / 103。

---

## 11. 交付清单

| 项 | 位置 |
|---|---|
| 候选 / 父件 / 参考件 | `A19.html` · `A18_parent.html` · `A7_baseline.html` |
| 构建脚本（枚举替换 + 字节域证明） | `build_a19.py` |
| 判据套件生成器 / 生成物 | `gen_check_a19.py` → `check_a19.py`（判据块 `a19_block.txt`） |
| 逐记录规范化唯一实现 | `a19_records.py`（含固定测试向量，防两份实现漂移） |
| 三相位原始结果 | `results_A7_CONTROL.json` · `results_RED_A18.json` · `results_GREEN_A19.json` |
| 三相位套件截图 | `phase_A7_CONTROL/` · `phase_RED_A18/` · `phase_GREEN_A19/`（各 8 张） |
| 盲评包（**复制**自抓包原件，非重抓） | `packet/`（16 张 + `packet_manifest.sha256`） |
| 像素恒等三腿 | `verify_a19_identity.py` → `a19_identity.json`（截图在 `identity/`） |
| 范围裁剪证据 | `scope_probe.py` → `scope_A18.json`；`plan_f2.py`；`capture_scope.py` |
| 范围裁决 | `scope_decision.md` |
| 盲评简报 | `advisor_brief_local_a19.txt`（与 A18 版**仅差包路径一行**） |
| 盲评裁决账本 | `a19_ledger.md`（27 条子主张分六桶；结构校验 OK + 变异测试 10/10 全 caught） |
| 席位判决原文 | `adv_a19_a.txt` · `adv_a19_b.txt` · `adv_a19_c.txt`（逐字归档，含 K/M 均值与最低分） |
| 可采信性闸门 | `check_admissibility_a19.py`（页面特有 token ≥ 4 ⇒ 席位真看了图；三席 seen = 52 / 59 / 58） |
| 账本校验 / 记录核对 | `check_ledger_a19.py`（含变异测试）· `check_record_a19.py`（含工件级变异测试） |
| 复桶复测仪 / 产物 | `measure_rebuckets_a19.py` → `adjudication_rebucket_A19.json`（K/M/P 同尺：详情列数 · 行内偏移 · 原始值 · 原始 token · 移动标签） |
| 复桶校验器 | `check_rebucket_a19.py`（核对归档实测 ↔ 账本 ↔ 记录，含变异测试 10/10） |
| 裁定测量仪 | `measure_adjudication_a19.py` → `adjudication_A19.json` |
| 包清单 / 复现入口 | `make_manifest_a19.py` · `reproduce.sh` |

---

## 12. 追记（2026-12-10：记录核对器补漏，**裁决与全部数字不变**）

范围裁决（`scope_decision.md` §0：F1 修 / F2 全修 / F3 换标签）**一字未改**；候选、父件、参考件**逐字节未改**。本追记只改**核对器**（`check_record_a19.py`），不改任何被核对物。

### 12.1 发现的两个缺陷

本文件头部所载的核对项「3. 逐记录的规范摘要（与套件写入的 canonical_digest 比对 ⇒ 能发现**状态互换**）」**此前并未真正生效**：

| # | 缺陷 | 后果 |
|---|---|---|
| ① | `phase_facts(ph)` 读的是**全局** `RESULTS` 映射，而不是 `check(results=…)` 注入的映射 | 变异测试注入的 `results_*.json` 被读进局部变量却从未参与比对 ⇒ **注入的文件根本没被检查** |
| ② | `canonical_digest` 取 `results.json` 里的**字段**（`d.get('canonical_digest')`），未由逐记录表**复算** | 抄字段 = 自证；且 Review.md 记的值与被抄的字段同源 ⇒ 三方比对塌成两方 ⇒ **「状态互换」（FAIL→PASS 同时 PASS→FAIL）骗得过失败集合、也骗得过通过计数** |

⇒ 此前 `RECORD CROSS-CHECK: OK` 的强度**弱于本文件自述**：它证明了摘要、源哈希、盲评包清单、散文↔表格一致、账本结构，**没有**证明**逐记录表本身未被改动**。工件级变异测试里 M3（翻转一条记录的状态）**漏网**，即文档头声称的「非空洞」有一处空洞。

### 12.2 修法

1. `phase_facts(ph, res)` 改用**传入的**映射（不回落到全局）。
2. 由**逐记录表复算** `canonical_digest`，改为**三方**比对：复算值 ↔ `results.json` 内记的值 ↔ 本文件 §10 记的值；复算实现取自唯一实现 `a19_records.py`（自带固定测试向量；**载入失败即失败**，不许静默跳过摘要核对）。
3. 新增变异 **M3b**：**同一 `test_id` 的两个视口互换状态** ⇒ 总数、通过数、失败 id 集合**三者全部不变** ⇒ 只有逐记录表摘要能抓到；并断言除摘要外**不得**出现任何其它错误，以证明摘要确实是唯一探测器（不是碰巧被别的检查抓到）。

### 12.3 证据

`python3 check_record_a19.py --mutation-self-test` ⇒ M1 / M2 / M3 / M3b / M4 **全 caught，uncaught 0**（修前 **4** 个里漏网 1 个；M3b 是本次新增）。

### 12.4 未变（逐条复核）

候选 `faa33f91…`、父件 `9357eb42…`、参考件 `b73d2de5…` 的字节；三相位各 103 条记录、通过数（A7_CONTROL 54、RED_A18 94、GREEN_A19 103）与失败集；逐记录表摘要三方一致（`3b35d151…` / `cc9116d8…` / `365ecc4d…`）；账本 27 条子主张六桶；三席判决原文与 K/M 均值；盲评包 16 张及其清单。**复算是对既有字节的复核，不是重生成。**

### 12.5 交叉引用澄清

本文件 §8「按 §12 的纪律，registry 跟随所有者关于*何时*登记的决定」指的是 **A18 `Review.md` §12**（冻结后追记），**不是**本文件；本文件 §12 即本追记。

---

## 13. 追记（2026-12-10：盲评账本**复桶**，**C01 改判**）

盲评轮的分桶结论经**逐特征复测**后有 **1 条改判**。**候选字节、父件、参考件、三相位结果、像素恒等三腿、
席位判决原文一律未改**；改的只是**账本的一处分桶**与**由此而来的那一句结论**。

### 13.1 改了什么

| 位置 | 原写 | 改后 |
|---|---|---|
| 账本 C01 的桶 | `candidate-specific` | `shared-K-and-M` |
| 桶 A / 桶 B 计数 | 1 / 1 | **0 / 2** |
| 账本 §4 结论 2 | K 侧未处理的候选特有缺陷 = **1** 条 | = **0** 条 |
| 本文件 §6 子主张裁决 | candidate-specific **1** · shared-K-and-M **1** | candidate-specific **0** · shared-K-and-M **2** |

子主张总数仍 **27**，六桶仍穷尽；reference-side 21 / advisor-misread 3 / known-leftover 1 / inherited-from-parent 0 **均不变**。

### 13.2 原来的判错在哪

原依据写的是「K 列表@1440 与 P 异（1397px）⇒ 候选侧形态」。那 1397px **全部**来自 F2 的**颜色**改动，
而颜色**不可能**挪动链接落点 ⇒ 把**视图级**「K≠P」当成了**特征级**「K≠P」。

A19 相对父候选 P 的**全部**改动只有：5 个颜色值 + 1 个 `h3→h2` + 1 个空值守卫 —— **列表行模板逐字节未动**。

### 13.3 复测（可复算）

仪器 `measure_rebuckets_a19.py` → 产物 `adjudication_rebucket_A19.json`（K / M / P 同尺）：

- **C01（改判）**：「查看证据 →」相对**行顶**的偏移 —— K = {31: 12 行, 50: 12 行}；**K 与 P 的逐行图案完全相同**；
  M = {29: 16 行, 48: 8 行}；两侧 spread 同为 **19px** ⇒ 本轮未引入 **且** 非候选独有。
- **A05（不变）**：24 条记录「原始值：」逐条渲染 **K == M == P**；分隔符为**全角 U+FF1A**，
  半角冒号只出现在 ISO 时间戳**内部**（6 条记录），属数据驱动。
- **A07（不变）**：K/P `.a-facts{display:contents}` ⇒ 六区块 **3+2 两列**；M `.a-facts{display:grid}` ⇒
  **4 块堆在左列**（末块 y=1003 vs K 780），左卡高 962px vs K 770px ⇒ 「单列长条」成立。
- **A04 / B04 / C09（不变）**：`checked_on` M **24/24** 条含、K 0/24、P 0/24。
- **A03 / A06 / B03 / B06 / C08（不变）**：空态脚注 K/P「资格待确认…」、M「资格 **UNKNOWN**…」。
- **A08 / B08 / C05（不变）**：390 端 `td[data-label]` K **96/96**、M **0/96**、P 96/96。

### 13.4 方法论更正

**「K≡P」必须逐特征复算，不能用视图级像素差代替。** 本轮 F2 只改颜色 ⇒ 1440 视图像素差 > 0，
但**布局类**特征与 P 完全相同。⇒ 落在 1440 的 **K 侧布局类**断言，须在 K/M/P 三侧用**同一台仪器**逐特征实测后再分桶。

### 13.5 影响面

C01 的处置从「修候选」改为「不修」。本轮范围（F1 / F2 / F3）本就未含此项 ⇒ **候选字节未改**；
已交付的 `A19.html`、父件、参考件、三相位结果、像素恒等三腿**一律不受影响**。

## 14. 追记（2026-12-10：**A19 晋级为 Design A 冻结态**）

> **追加性质**：本节是**纯追记**——§1–§13 的任何原有结论、表格与数字**一字未改**。
> **删除本节即恢复追记前的字节**：追记前 `design_a19_review/Review.md` 的 sha256 为
> `a6169cd28e694b4fc18c2dd6773c2093bab368dc3904e967506836dede9bcb16`。

### 14.1 所有者裁决与执行位置

- **所有者 2026-12-10 裁决：A19 替换 A18，成为 Design A 线的冻结态**，并要求把 A19 目录一并登记进根 registry。
- ⇒ 本文件 §8 的「**未把 A19 登记进根 registry**」一句是 **A19 轮当时**的状态记录，**已不是当前状态**（该句原文保留，不删改历史）。
- ⇒ 被取代轮（A18）的结案追记见 `design_a18_review/Review.md` §13；根 registry 是冻结态的权威登记处。

### 14.2 冻结态字节（可复算）

| 项 | 值 |
|---|---|
| 冻结候选 | `design_a19_review/A19.html`，sha256 `faa33f91…` |
| 冻结包 | `ROI_R12_Design_A19_Frozen.zip`（确定性打包：条目按路径排序、mtime 固定 1980-01-01、不写目录条目与扩展属性） |
| 包清单 | `design_a19_review/MANIFEST.sha256`，**124 条**（本次追记只改 `Review.md` 的字节 ⇒ **条目数不变**，只有它那一行的摘要变） |
| 根 registry | `ROI_R12_Design_A_Freeze_Registry.sha256`，**五链并集 23 条**（A15 6 / A16 2 / A17 3 / A18 6 / A19 6） |
| 唯一重建入口 | `tools/rebuild_freeze_a19.py`（根 registry 的**唯一写入方**；其自身 sha256 一并登记在根 registry） |

**摘要一律以根 registry 为准，不在本文件内联**：包与清单的 sha256 若内联进本文件，
会形成「追记改字节 → 清单改摘要 → 摘要回写本文件」的自指环 ⇒ 一律从根 registry 逐条复算。

**固定重建顺序**：`A19 manifest → A19 zip → 根 registry`。
`reviews/REVIEW_MANIFEST.sha256`（88 条）**不覆盖** `design_a19_review/` 与 `design_a18_review/`
⇒ 它**不因本包内容而变化**；但本次晋级**确实重建了它**，理由是追记改动了 `reviews/` 下两份追踪文档
（`OWNER_PENDING_DECISIONS.md`、`B5_ASSIGNMENT_PACKAGE.md`），这两份**在它的覆盖范围内**。
重建后实测：`cd reviews && sha256sum -c REVIEW_MANIFEST.sha256` = **88 条 OK / 0 FAILED**（该文件也在本次提交内被改）。
⚠️ **不可**用 `tools/rebuild_manifest.py reviews` 重建它：该脚本硬编码 `root / "MANIFEST.sha256"`（读写同一个名字），
而本层清单的文件名是 `REVIEW_MANIFEST.sha256` ⇒ 那样跑只会**新建**一个错误的 `reviews/MANIFEST.sha256`，
真正的 `REVIEW_MANIFEST.sha256` 原封不动。须按该文件自身格式逐条重算
（`<sha256>␠␠<相对 reviews/ 的路径>`、**排除它自身**、**含嵌套** `round4_selfaudit/MANIFEST.sha256`）。

### 14.3 冻结时携带的开放项（全部按「已接受遗留」冻结）

本轮 §7 / §8 已列明的未做项**原样带入冻结态**，逐条未关闭：

- **未测** Safari / Firefox / Edge ⇒ 跨浏览器差异**未知**；
- **未做屏幕阅读器实测**（VoiceOver / NVDA）⇒ 本轮 F3 的 `h3`→`h2` 是**语义**修复，其实际朗读收益**未经屏幕阅读器验证**；
- **未跑 axe-core 等第三方规则集** ⇒ 本轮的自建探针**不等于完整无障碍合规**（`A19_contrast_aa` 用的是 WCAG 2.1 AA 对比度阈值，未覆盖 axe-core 其余规则）；
- **未做全键盘流程逐元素录制**（Tab 序逐项断言）；
- **未测** 打印样式、`prefers-reduced-motion`、`prefers-color-scheme`（暗色）、高缩放、触控手势；
- **未做独立第三方复核** ⇒ 本文件是**开发者本地测试记录**，不是独立验收。

### 14.4 本次冻结未做（诚实披露）

- **未做独立第三方复核**：冻结态的判定依据是开发者一侧的实测与机器校验（§4 / §5 / §6 / §10）。
- **未把 A18 的 `gate/` 门禁迁入 A19 包**：该门禁是 A18 冻结包自带的浏览器实测证据，
  与 A19 侧 `file://` 证据的采集口径不同（见 §9「限制」），**混装会破坏跨轮可比性**；
  A19 的 `file://` 侧证据仍来自 A18 冻结包内（§9 已如实标注这一点）。
- **未改动任何既有判据、阈值、候选或参考件字节**：本次只做「追记 + 打包 + 登记」。

### 14.5 还原证明（两段，均可复算）

1. **删除本节**（`## 14.` 至文件末）⇒ `design_a19_review/Review.md` 的 sha256 回到
   `a6169cd28e694b4fc18c2dd6773c2093bab368dc3904e967506836dede9bcb16`。
2. **在当前 124 条清单上把 `Review.md` 那一行换回上述旧摘要** ⇒ 清单摘要回到
   `16e3266d…` —— 与**追记前盘上** `design_a19_review/MANIFEST.sha256` 的摘要**逐位相同**。
   （A19 链在本次晋级**之前不在**根 registry 内 ⇒ 该值从来不是 registry 登记值；
   晋级后 registry 记的是 §14 之后的**新**清单摘要。此处原写「登记在根 registry 的 A19 清单摘要」属**归属写错**，予以更正。）

两段合起来证明：本次晋级**只动了 `design_a19_review/Review.md` 的 §14**，
包内的候选、父件、参考件、判据套件、三相位结果、盲评包、账本、复桶产物、门禁脚本
**全部逐字节未动**；根 registry 的变化**只来自「多登记 A19 链的 6 条」**。

### 14.6 本次晋级对既有工具链的影响（一处真实隐患已修）

A19 晋级时，根 registry 由 `tools/rebuild_freeze_a19.py` **独占写入权**；
此前 `tools/rebuild_freeze.py`（A15）与 `tools/rebuild_freeze_a18.py`（A18）的
`write_registry()` 都是**覆盖式**的 ⇒ **跑一次 A15 的 builder 会把根 registry 从 23 条
静默砍回 6 条**（A16 / A17 / A18 / A19 链的登记项全部消失），而退出码仍是 0。

⇒ 两个旧 builder 的写入路径已改为**合并式**（只更新自己那几条，绝不抹掉别链），
详见 `design_a18_review/Review.md` §13.4 与 `tools/rebuild_freeze_a19.py` 的文档字符串。

**新增只读复验器** `tools/verify_promotion_a19.py`：把本次晋级的全部可复算断言跑一遍 ——
A. 根 registry **成员集**（23 条）逐条与盘上重算值比对；B. 五份 package manifest 逐条复算；
C. 两个冻结包（A18 / A19）的 **zip 自洽**（zip 内文件集 == 对应 manifest 的名字集，且在 zip 内复算每一条）；
D. **还原证明**（§14.5 的两段 + A18 §13.5 的三段 + reviews 层两处追记块，共 7 项）。
它**不写任何文件**。
