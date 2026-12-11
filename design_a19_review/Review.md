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

## 15. 追记（2026-12-11：**扩展浏览器门禁** —— 逐项实测 §14.3 携带的六项未测维度）

### 15.1 为什么要做这一轮

§14.3 把六项未测维度按「已接受遗留」**冻结**。本轮把其中**可自动化的部分逐项实测**，
对**不可得**的部分明确记为**未覆盖**并给出实测原因 ——
**环境缺口 ≠ 页面缺陷**，两者在本节**分开记账**，不混装。

顺带补上 A19 侧的 `file://` 门禁证据：包内 `gate_a19_file_nav.py` 此前**只有脚本、没有归档产物**
（A19 的 `file://` 侧证据实际来自 A18 冻结包的门禁，见 §9「限制」）⇒ 本轮把 A19 候选**本身**跑了一遍。

### 15.2 工具与「同一把尺」

- 新脚本 `gate_a19_extended.py`（同包）：**导入** `gate_a19_file_nav.py` 的 `MEASURE_FN`
  （`import`，不复制、不改写）⇒ D1 的对比度 / 标题层级 / 可访问性结论与 A18 冻结包的门禁**同一把尺**。
- 第三方规则集：**axe-core 4.14.1** 随包归档于 `vendor/axe.min.js`
  （653 780 B，sha256 `29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c`）
  ⇒ 门禁**离线可复算**，不依赖网络。
- 候选字节**未动**：`A19.html` sha256 `faa33f9166905c844d75cc800aa1aaf7362b3fe19852cb6937efed9a757f5f2a`
  （与 §14.2 登记值一致）；父件 / 参考件同样未动。
- ⚠️ 包内的 `gate_a19_file_nav.py` 实为 **A18 门禁的拷贝**：其**默认目标**仍是
  `design_a18_review/A18.html`、**默认标签**仍是 `A18_candidate` ⇒ **不带参数直接跑它会静默测成 A18**。
  本轮的新脚本默认目标是**本包** `A19.html`，且只**导入**该脚本的 `MEASURE_FN`（取尺，不用它的默认目标）。

### 15.3 八个维度与结果

| 编号 | 维度 | 口径 | Chromium | WebKit | 判定 |
|---|---|---|---|---|---|
| **D1** | 跨浏览器 × 全路由 × 两模式 | 31 路由 × demo/real × 2 视口 = **62 态/视口** | 0 console 错 / 0 page 错 / 0 对比度违规 / 0 标题跳级 / 0 可访问性问题 / 0 空态 / 0 调用错 | 同左 | **PASS** |
| **D2** | axe-core（WCAG 2.1 A/AA 标签组 `wcag2a`/`wcag2aa`/`wcag21a`/`wcag21aa`） | 62 态/引擎，共 **124 次 axe 运行**（**实际运行数 = 状态数**、**0 错误态**：某条路由上 axe 抛错会被**单列**并判 FAIL，**不得**当成 0 违规） | **0 违规** | **0 违规** | **PASS** |
| **D3** | Tab 序逐元素录制 | 实际 Tab 序列 vs DOM 可聚焦序 | 22 个可聚焦元素、**全部可达**、序列与 DOM 序**一致**、焦点指示 0 处不可见、正 `tabindex` 0 个 | **未覆盖**（见 15.4） | **PASS**（Chromium 腿） |
| **D4** | 打印样式（`@media print`） | 横向溢出 / 内容裁切 | scrollWidth == clientWidth == 1440；正文 1 351 字符 | 同左 | **PASS** |
| **D5** | `prefers-reduced-motion: reduce` | 动效时长归零 | reduce 命中；reduce 下动效元素 **0 个**；但**基线（no-preference）下同样是 0 个** ⇒ 页面**本身没有 CSS 动效**，reduce 项**无可归零者** —— 这是**事实**，**不等于**「已适配 / 尊重 prefers-reduced-motion」 | 同左 | **PASS** |
| **D6** | `prefers-color-scheme: dark` | **记录项**（暗色非 WCAG 要求，不判通过与否） | **记录**：页面**不实现**暗色主题 —— body 背景**不随** `prefers-color-scheme` 变化（仍 rgb(243,245,247)，亮度 0.911），`supportsDark=false`；暗色下对比度违规 0 | 同左 | **RECORDED** |
| **D7** | 高缩放 / 回流（320 CSS px 宽 ＝ 1280 宽下的 400%） | 横向滚动 | scrollWidth == clientWidth == 320；正文 1 252 字符 | 同左 | **PASS** |
| **D8** | 触控（`has_touch` 上下文） | tap 导航 | overview → map，tap 成功且**按预期落到目标路由** | 同左 | **PASS** |

D8 另**记录**：2 个触点尺寸 < 24×24 CSS px。**WCAG 2.1 AA 无最小点尺寸要求**（2.5.5 Target Size (Enhanced) 属 AAA），
2.5.8（24×24）属 **WCAG 2.2 AA**，不在本项目判据口径内 ⇒ **只记录，不作闸门**。

### 15.4 覆盖缺口（四处，明确区分「环境缺口」与「页面缺陷」）

- **Firefox —— 未覆盖（环境）**：Playwright 的 Firefox 159 在本机 macOS 27.2 上 headless 启动失败，
  报 `Could not find profile folder`；已实测**四种 profile 形态**（空目录 / 带 `profiles.ini` /
  `MOZ_PROFILE_DIR` / 完全不指定 `-profile`）**均失败**，而 `firefox --version` 正常返回 159.0
  ⇒ 属本机环境与该构建的兼容问题，**与候选无关**。8 个维度的 Firefox 腿**全部**记 `NOT_COVERED`。
- **WebKit 的 Tab 序腿 —— 未覆盖（环境）**：Playwright-WebKit 构建在本环境的**键盘 Tab 完全不可用** ——
  最小页面（3 个可聚焦元素、**不含任何候选内容**）连续 4 次 Tab **全部落在 `body`**。
  ⇒ 该腿**不可得**；且 **Playwright-WebKit ≠ Safari 应用本身** ⇒ **不构成对候选的缺陷判定**。
- **Edge —— 未覆盖**：本机未安装 Edge；Chromium 与 Edge 同为 Blink 引擎，但**浏览器本身未测**。
- **屏幕阅读器 —— 仍未做**：VoiceOver / NVDA 需真机与人工朗读，**不可自动化**；本轮不覆盖该结论。

### 15.5 负控制（每个闸门维度都有对应注入对照 ⇒ 探针非空洞）

| 探针 | 注入 | 期望 | 实测 |
|---|---|---|---|
| 对比度 | `.navbtn` 改为近底色 | 违规数 0 → >0 | 0 → **8** |
| axe | 空 `<button>` | 报出规则 | **`button-name`** + `color-contrast` |
| 动效 | 注入 `animation` | 报出且可撤销 | 报出 ✓；撤销后复原 ✓ |
| 回流 | 900 px 固定宽元素 | 报出横向溢出 | 报出 ✓ |
| 暗色 | 深色背景 | 探针能检出 | 检出 ✓ |

两个引擎**各自**通过上述全部对照。

### 15.6 §14.3 六项的逐项处置

| §14.3 项 | 本轮处置 |
|---|---|
| 未测 Safari / Firefox / Edge | **部分闭合**：Safari 的**引擎**已覆盖（WebKit 构建）；Firefox 未覆盖（环境，见 15.4）；Edge 未装 |
| 未做屏幕阅读器实测 | **仍未做**（不可自动化） |
| 未跑 axe-core | **已做**：124 次运行，**0 违规** |
| 未做全键盘流程 Tab 序录制 | **已做（Chromium）**：22 个可聚焦元素全部可达、序列与 DOM 序一致、焦点指示全可见；WebKit 腿未覆盖 |
| 未测打印 / reduced-motion / 暗色 / 高缩放 / 触控 | **全部已做**；其中**两项按事实记录而非「通过」**：暗色 —— 页面**不实现**暗色主题；reduced-motion —— 页面**本身无 CSS 动效**，reduce 项**无可归零者** |
| 未做独立第三方复核 | **仍未做**（所有者 2026-12-07 裁决「不再追」，路径乙终态；见 `reviews/OWNER_DECISION_PATH_B_2026-12-07.md`） |

### 15.7 产物与复现证明

- **产物**：`gate_A19_extended.json`（机器可读）+ `shots/A19/`（4 张：打印与 320 px 回流 × 两引擎）。
- **脚本**：`gate_a19_extended.py`（同包）；**第三方规则集**：`vendor/axe.min.js`（同包）。
- **复现证明**：`python3 gate_a19_extended.py --verify` ⇒ 把全部维度**重跑进临时目录**
  （**不覆盖**归档件），与归档产物**逐字节**比对 ⇒ 实测 **JSON 逐字节相同 + 4 张 PNG 逐字节相同**
  （`VERIFY PASS`）。
- 产物中**不含绝对路径**（`target` / `axe_path` / `harness_dir` 一律相对本包）⇒ 可跨机复算；
  启动失败的引擎只记**稳定归类**（原始 Playwright 报错含临时路径与 pid，每次运行都不同，
  直接归档会让产物**无法逐字节复算**）。
- **本轮未把该门禁加进 `reproduce.sh`**：产物的逐字节同一性依赖**同一套浏览器构建**
  （系统 Chrome + Playwright 的 Firefox / WebKit），而 `reproduce.sh` 其余 7 步是纯 Python 确定性链；
  加一条带浏览器构建依赖的步骤会降低该链的可移植性。复现命令与前置条件记于本节。

### 15.8 字节变化（**条目数变了** —— 与 §14 的「条目数不变」不同，逐条覆盖）

本轮除追记外**新增 7 个证据文件**（脚本 1 + 产物 1 + axe-core 1 + 截图 4）⇒
**A19 包清单条目数 124 → 131**。
（§14.2 写「**124 条**」是 2026-12-10 当时的事实，**就此覆盖**；§14.2 其余口径不受影响。）

本轮**未改动任何既有文件字节**：`A19.html` / `A18_parent.html` / `A7_baseline.html` / 判据套件 /
三相位结果 / 盲评包 / 账本 / 复桶产物 / 门禁脚本**逐个未动**（候选摘要见 15.2）。
包清单与冻结包的**新摘要见根 registry**（不内联，避免「追记改字节 → 清单改摘要 → 摘要回写本文件」的
自指环，同 §14.2 口径）。

### 15.9 还原证明（三段，均可复算）

1. **删除本节**（`## 15.` 至文件末）⇒ `design_a19_review/Review.md` 的 sha256 回到
   `df4b31b9262945db534c0d3ac8343e5f3d40a41725c57b92b60c347fd6cf0ac7`（本节追加前的字节）。
2. **删除本节 + 删除本轮新增的 7 个证据文件** ⇒ A19 包清单回到 **124 条**、
   清单摘要回到 `438c3673704ae736658eebb81541bfc094a0a12ea5f6d7d8123da3a2f6122bdf`、
   冻结包 zip 摘要回到 `b50cfe0ccc905fb313b335ef28de38e812cdcba29935e00f87489fbc4d63eb67`
   —— 与 §14 追记后的根 registry 登记值**逐位相同**。
3. **清单级（锚点是**独立已知的历史值**，不是拿当前状态自算）**：在当前 131 条清单里去掉那 7 行，
   再把 `Review.md` 那一行换回 §14 晋级**前**的摘要 ⇒ 清单摘要回到
   `16e3266deb284e67f5b05683f8f6003e4cbd685e130145b88fd0ff7e2a7c5e21`
   —— §14 晋级当时登记在盘上的清单摘要，**逐位相同**。

复验器 `tools/verify_promotion_a19.py` 的 D 组把上述三段 + 两条冻结锚点
（当前 131 条清单分别换回 §14 前 / §15 前的 `Review.md` 摘要）+ **冻结包内存重打**
（按 §14 态文件集重打 zip ⇒ 回到 `b50cfe0c…`）一并跑。

### 15.10 本轮未做（诚实披露）

- **未做屏幕阅读器实测**；**Firefox / Edge 未覆盖**；**WebKit 的 Tab 序腿未覆盖**。
- **未把 A18 的 `gate/` 门禁迁入 A19 包**：采集口径不同，混装会破坏跨轮可比性（同 §14.4）。
- **未做真机 `file://` 下的「发起只读会话」**：`fetch('/api/session')` 需要服务端（**非阻断**）。
- **未做独立第三方复核**：本文件仍是**开发者一侧**的实测与机器校验，不是独立验收。

## 16. 追记（2026-12-11：**补测 Edge 腿** —— §15.4「Edge 未覆盖」一条就此覆盖）

### 16.0 本节与 §15 的关系（先说清楚，避免误读）

- §15.4 写「**Edge —— 未覆盖**：本机未安装 Edge」—— 那是 **2026-12-11 §15 当时的事实**，**本节据此覆盖该条**：
  本机随后装上了 Edge，Edge 腿**已实测**（见 16.2）。§15.4 的其余三条**不受影响**。
- **候选字节未动**：`A19.html` sha256 `faa33f9166905c844d75cc800aa1aaf7362b3fe19852cb6937efed9a757f5f2a`
  （与 §14.2 / §15.2 登记值一致）；`A18_parent.html` `9357eb42…`、`A7_baseline.html` `b73d2de5…` 同样未动。
  本节只改**门禁脚本与门禁产物**（新增一条腿），**不动候选**。
- 本节**未改动 §15 的任何既有字节**（`Review.md` 是**追加**本节；门禁脚本与产物按 §15.8 口径登记）。

### 16.1 为什么加这一腿（问题来自哪里）

§15.4 把「Edge」与「Firefox」并列为未覆盖。但两者性质不同：**Firefox 是本机环境与该构建不兼容（已定位到具体机制）**，
**Edge 只是「没装」** ⇒ 后者是**可补的**，前者不是。补 Edge 腿的目的是把 §14.3 的「未测 Safari / Firefox / Edge」
从「部分闭合」推到「**Edge 已闭合**」，并让跨浏览器结论多一个**真实 Edge 构建**而不只是 Blink 同源的 Chrome。

### 16.2 Edge 腿的实测结果（**全部 PASS / RECORDED**，与 Chromium 同尺）

Edge 走 `executable_path`（本机 Edge 装在 `~/Applications`，而 Playwright 的 `channel='msedge'` 只查
`/Applications` ⇒ channel 必然失败；见脚本注释）。浏览器版本：**Microsoft Edge 158.0.4370.61**（Chromium 家族）。

| 维度 | Edge 实测 | 与 Chromium 一致？ |
|---|---|---|
| **D1** 跨浏览器 × 全路由 × 两模式 | 31 路由 × demo/real × 2 视口 = **62 态/视口**；0 调用错 / 0 measure 错 / 0 console 错 / 0 page 错 / **0 对比度违规** / 0 标题跳级 / 0 可访问性问题 / 0 空态 | **逐项相同** |
| **D2** axe-core | **62 态 / 62 次运行 / 0 错误态 / 0 违规**（`axe_run_count == state_count`） | **相同** |
| **D3** Tab 序 | DOM 可聚焦 **22** 个；录到序列长 **21**；**全部可达**；序列与 DOM 序**一致**；焦点指示不可见 **0** 处；正 `tabindex` **0** 个 | **相同** |
| **D4** 打印 | PASS（无横向溢出、内容不裁切） | **相同** |
| **D5** reduced-motion | reduce 命中；reduce 下动效元素 **0** 个，**基线（no-preference）同为 0 个** ⇒ 同 §15.3 事实口径：**页面本身无 CSS 动效，此项无可归零者** | **相同** |
| **D6** 暗色 | **RECORDED**：页面**不实现**暗色主题（body 背景 rgb(243,245,247)、亮度 0.911、`supportsDark=false`）；暗色下对比度违规 **0** | **相同** |
| **D7** 回流（320 px） | PASS（scrollWidth == clientWidth == 320） | **相同** |
| **D8** 触控 | PASS（tap 导航按预期落到目标路由） | **相同** |

**D3 的一个易误读点**：Edge 的 `unreached` 里出现「总览」按钮。**这不是缺陷** ——
录制的**起点**是 DOM 序第一个可聚焦元素（脚本显式 `focus()` 设定起点，否则各引擎初始焦点不同、序列不可比），
起点本身不在「按 Tab 录到的序列」里，但判据 `all_dom_tabbables_reached` 把**起点**计入（`| {start_key}`）⇒ 判定为全部可达。
**Chromium 腿的同一字段完全相同** ⇒ 这是**口径**，不是 Edge 独有差异。

**负控制（非空洞性）**：Edge 腿的注入对照**全部被抓到** ——
对比度注入 0 → **8** 处违规；axe 注入空 `<button>` ⇒ 报出 **`button-name`** + `color-contrast`。
⇒ Edge 腿**不是**「没跑所以没报错」，是**探针确实在 Edge 上生效**。

### 16.3 Firefox 腿：**仍未覆盖**，但本轮把原因定位到了机制层（不是「没试」）

§15.4 记的是「已实测四种 profile 形态均失败」。本轮**在此基础上再定位一步**，把「失败」落到**具体机制**：

- 本机 macOS **27.2.0** 拒绝 Playwright Firefox 构建**包内**的辅助应用
  `Nightly.app/Contents/MacOS/plugin-container.app` ⇒
  `sandbox_extension_issue_file_to_process failed for …/plugin-container.app: 1 (Operation not permitted)`
  ⇒ Firefox 主进程起得来但**建不出 profile**（`Could not find profile folder`）。
- **已排除「下载损坏」**：用同一解释器（`/opt/homebrew/Caskroom/miniconda/base/bin/python3`，playwright **1.65.2**，
  其 `browsers.json` 期望 firefox rev **1572**）`playwright install --force firefox` **重下 107.6 MiB**，
  **失败现象逐字相同** ⇒ 不是半个包。
- **已排除「环境变量可绕过」**：`MOZ_DISABLE_CONTENT_SANDBOX` / `+MOZ_DISABLE_GPU_SANDBOX +MOZ_DISABLE_RDD_SANDBOX`
  / `+MOZ_HEADLESS` 三组组合**全部失败**。
- **已排除「解释器用错」**：门禁用的是 miniconda 的 python3 + playwright 1.65.2（其期望 revision 与缓存中的
  `firefox-1572` / `webkit-2388` 一致；缓存里另有 node 侧 playwright 1.62.1 的 `chromium-1234`，
  **与门禁无关**，未被误装）。
⇒ 结论：**这是本机 macOS 27 与 Playwright Firefox 构建的平台级不兼容，与候选无关**；
   该腿**在本机不可得**，记 `NOT_COVERED`，**不构成对候选的缺陷判定**。

### 16.4 顺带修掉的一处**覆盖口径空洞**（本轮自审发现）

门禁原用**固定四引擎列表**反推 `engine_coverage` ⇒ 在**受限运行**（`A19_ENGINES`）里，
**根本没跑过**的引擎会被写成 `covered` —— 典型的**空洞的"已覆盖"**。
现已改为：覆盖表**只对本次真的尝试过的引擎表态**，并单列 `engines_attempted` 与 `engines_skipped_by_filter`。
本次完整运行的产物里 `engines_attempted = [chromium, edge, firefox, webkit]`、`engines_skipped_by_filter = []`。

### 16.5 字节变化（**条目数变了**：131 → 133）

本轮**改动 2 个既有文件**（`gate_a19_extended.py` 加 Edge 腿 + 覆盖口径修正；
`gate_A19_extended.json` 因多一条腿而重算）并**新增 2 个证据文件**
（`shots/A19/print_edge.png`、`shots/A19/reflow320_edge.png`）
⇒ **A19 包清单条目数 131 → 133**（§15.8 写的「131 条」是 §15 当时的事实，**就此覆盖**）。
**候选 / 判据套件 / 三相位结果 / 盲评包 / 账本 / 复桶产物逐个未动。**

### 16.6 复现证明

- `python3 gate_a19_extended.py --verify` ⇒ 全维度**重跑进临时目录**（不覆盖归档件），与归档产物比对：
  实测 **JSON 逐字节相同 + 6 张 PNG 逐字节相同**（`VERIFY PASS`）。
- 产物中**不含绝对路径**、**不含浏览器版本号**（`target`/`axe_path`/`harness_dir` 一律相对本包）⇒ 可跨机复算；
  启动失败的引擎只记**稳定归类**（原始 Playwright 报错含临时 profile 路径与 pid，每次不同）。
- **仍然未把该门禁加进 `reproduce.sh`**：其逐字节同一性依赖**同一套浏览器构建**
  （系统 Chrome + 本机 Edge + Playwright 的 WebKit），而 `reproduce.sh` 其余步骤是纯 Python 确定性链；
  加一条带浏览器构建依赖的步骤会降低该链的可移植性（同 §15.7 口径）。

### 16.7 本轮未做（诚实披露）

- **屏幕阅读器实测仍未做**（不可自动化）；**Firefox 腿仍未覆盖**（原因已定位到平台级，见 16.3）；
  **WebKit 的 Tab 序腿仍未覆盖**（Playwright-WebKit 构建在本环境键盘 Tab 不可用）。
- **未测 Safari 应用本身**（只测了 Playwright-WebKit 构建；两者不等同）。
- **未把 A18 的 `gate/` 门禁迁入 A19 包**（采集口径不同，同 §14.4 / §15.10）。
- **未做真机 `file://` 下的「发起只读会话」**（需服务端，非阻断）。
- **未做独立第三方复核**（所有者 2026-12-07 裁决「不再追」，路径乙终态）。

## 17. 追记（2026-12-11：**Firefox 根因的构建/主机二分** + **引擎家族口径** + **跨机复算前提**）

### 17.0 本节与 §16 的关系

§16 的结论**全部保留**；本节做三件事：
①把 Firefox 的根因从「**该构建**不兼容」升级为「**与构建无关**」的**二分实证**；
②把 **Edge 的引擎家族口径**写死（**别读成第三个引擎家族**）；
③补 §16.0 的一处**措辞精度**：§16.0 写「§15.4 的其余三条**不受影响**」——
   精确说法是：**Firefox 一条的结论不变**（仍 `NOT_COVERED` / **环境缺口** / 与候选无关），
   只是 §16.3 **补充了机制层的定位**；WebKit 的 Tab 腿与屏幕阅读器两条**完全未变**。
   本节据此同时**覆盖 §15.7 的两处口径**（见 17.4）。

### 17.1 Firefox：构建 vs 主机 —— **二分实证**（§16.3 的根因定位在此升级）

§16.3 定位到「本机 macOS 27 拒绝 Playwright Firefox 构建包内的 `plugin-container.app`」，
但当时只测了**一个构建**（1572）⇒ 「构建坏了」与「这台机器不让跑」两种解释尚未分离。
本节用**另一个独立构建**做了二分：

| 被测构建 | 来源 | 启动结果 |
|---|---|---|
| **firefox-1572**（Firefox 159.0） | python playwright **1.65.2**（门禁所用解释器）期望的 revision | `sandbox_extension_issue_file_to_process failed for …/firefox-1572/…/plugin-container.app: 1 (Operation not permitted)` ⇒ **同一机制** |
| **firefox-1538**（Firefox 153.0） | **node playwright 1.62.1** 期望的 revision（**另一个 Playwright 版本、另一个 Firefox 构建**） | `sandbox_extension_issue_file_to_process failed for …/firefox-1538/…/plugin-container.app: 1 (Operation not permitted)` ⇒ **逐字相同的机制** |

⇒ **两个互相独立的 Firefox 构建（153.0 与 159.0）在本机失败于同一机制**
  ⇒ 该失败**不是某一个构建的缺陷**，而是**本机（macOS 27.2.0）对 Firefox 包内嵌套辅助应用
  `plugin-container.app` 的沙箱拒绝** ⇒ **主机级**问题，与候选无关，与 Playwright 版本无关。

**本节实测的边界（不夸大）**：
- node playwright 1.62.1 那条**驱动脚本没有真正跑起来**（`npx -p` 未把模块暴露给脚本 ⇒ `ERR_MODULE_NOT_FOUND`），
  故「**两个 Playwright 版本各自驱动**」**未被证明**；被证明的是
  「**两个不同 Firefox 构建**失败于同一机制」+「1538 构建经 **playwright 1.65.2** 以 `executable_path` 启动
  ⇒ **150 s 超时未返回（挂起），同样得不到可用浏览器**」。
- 因此**不声称**「任何 Playwright Firefox 构建在本机都必然失败」——只声称
  「**已试的两个独立构建都失败，且机制相同**」。

### 17.2 Edge 的**引擎家族**口径（**必须写清，否则会被读成填上了 Gecko 缺口**）

| 引擎 | 引擎家族 | 本轮地位 |
|---|---|---|
| Chromium（系统 Google Chrome 158） | **Blink** | 已覆盖 |
| **Edge 158.0.4370.61** | **Blink —— 与 Chromium 同家族** | 已覆盖，但**测的是「浏览器分发版的差异」**（默认设置/集成/UA），**不是**新的引擎家族 |
| Firefox | **Gecko** | **未覆盖**（17.1：主机级不可用） |
| WebKit（Playwright 构建） | **WebKit** | 已覆盖（**≠ Safari 应用本身**） |

⇒ **跨引擎家族覆盖仍是 2 个（Blink + WebKit）**；**Gecko 缺口没有被 Edge 腿填上**。
§16 闭合的是 §15.4 那句「**浏览器本身未测**」，**不是** §14.3 的 Firefox/Gecko 缺口
⇒ **不得**把 §16/§17 读成「跨浏览器已全覆盖」。

### 17.3 门禁脚本 **docstring** 订正（**「文档说 X、代码做 Y」那一类**）

`gate_a19_extended.py` 的模块头部在本轮开始时仍写「**六个维度**」「D1 … **Chromium / Firefox / WebKit 三引擎**」，
而代码实际是**八维度**（D1–D8）、**四引擎**（chromium/edge/firefox/webkit）⇒ 已订正，
并在头部补上 **17.2 的引擎家族口径表**（免得下一个读者把 Edge 当成第三个引擎家族）。
**该改动只动注释**，门禁产物字节**不受影响**（见 17.6 的 `--verify` 逐字节复算）。

### 17.4 补 §15.7 的两处口径（**否则该记录单独读会误导**）

1. **「可跨机复算」的前提**：§15.7 写「产物中不含绝对路径 ⇒ 可跨机复算」。
   **前半句成立**（产物确实无绝对路径、无浏览器版本号），**后半句需要限定**：
   *内容*与机器无关，但**逐字节复算**还要求**同一套浏览器构建** ——
   系统 Chrome 在 `/Applications`、**Edge 在 `~/Applications`**（或 `$A19_EDGE_PATH`）、
   以及 Playwright 的 **WebKit revision**（本轮为 2388）。
   ⇒ **没有 Edge 的机器上，Edge 腿会记 `NOT_COVERED` ⇒ 产物字节必然不同** ⇒
   「可跨机复算」应读作「**产物内容与机器无关**；**逐字节复算需要同一套浏览器构建**」。
2. **截图张数**：§15.7 写「`shots/A19/`（**4 张**：打印与 320 px 回流 × 两引擎）」——
   §16 加了 Edge 腿后是 **6 张**（+ `print_edge.png`、`reflow320_edge.png`）。
   **本节覆盖该计数**（§15.7 是 §15 当时的事实）。

### 17.5 字节变化（**条目数不变**）

本节**只改动 2 个既有文件**：`gate_a19_extended.py`（**仅 docstring**）与 `Review.md`（**追加本节**）；
**新增 0 个文件** ⇒ **A19 包清单条目数 133 → 133 不变**。
**候选 / 判据套件 / 三相位结果 / 盲评包 / 账本 / 复桶产物 / 门禁产物逐个未动**
（`A19.html` sha256 仍为 `faa33f9166905c844d75cc800aa1aaf7362b3fe19852cb6937efed9a757f5f2a`）。

### 17.6 复现与还原证明

- `python3 gate_a19_extended.py --verify` ⇒ 全维度重跑进临时目录，与归档产物**逐字节**比对：
  **JSON 逐字节相同 + 6 张 PNG 逐字节相同**（`VERIFY PASS`）⇒ **docstring 改动不影响产物字节**。
- 新增 **§17 → §16** 的两条还原证明（锚点取自**已推送的 commit `468784a`**，非自算）：
  「把 §17 改动的 2 个文件摘要换回 §16 值 ⇒ 清单回到 `69d697b5…`」
  与「按 §16 态文件集在内存里重打 zip ⇒ 回到 `d4887a12…`」。
- D 组由 **7 段删改 + 5 条清单换摘要 + 2 条冻结包内存重打** 扩到
  **8 段删改 + 6 条清单换摘要 + 3 条冻结包内存重打**。

### 17.7 本轮未做（诚实披露）

- **屏幕阅读器实测仍未做**；**Firefox 腿仍未覆盖**（17.1 定位到主机级）；**WebKit 的 Tab 序腿仍未覆盖**；
  **Gecko 引擎家族仍未覆盖**（17.2）。
- **未测 Safari 应用本身**；**未把 A18 的 `gate/` 迁入 A19**；**未做真机 `file://` 只读会话**（需服务端，非阻断）。
- **未做独立第三方复核**（所有者 2026-12-07 裁决「不再追」，路径乙终态）。
