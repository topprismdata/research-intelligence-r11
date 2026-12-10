# A19 范围裁决（所有者）

**日期**：2026-12-10
**状态**：**范围已裁决，尚未开工构建**（本文件是 A19 的开工依据，不是交付记录）
**父候选**：`design_a18_review/A18.html`，sha256 `9357eb42981a6e0eeeb2cecafed305f7831278097bb425bd458158a4772d7974`（A18 冻结态，全程未动）
**参考件**：`design_a18_review/A7_baseline.html`，sha256 `b73d2de55ace80114911cd886562cf15f28c1565b45aa342b6966dce7918a101`
**证据**：`design_a19_review/scope_probe.py` + `capture_scope.py`，产物 `scope_A18.json` 与 `shots/`

---

## 0. 裁决

| 项 | 裁决 | 形态 |
|---|---|---|
| **F1** `renderAgent` 空值守卫缺失 | **修** | 1 处空值守卫 + 1 条新增「路由级非崩溃」判据 |
| **F2** 对比度未达 WCAG AA | **全修** | 按 (前景,背景) 组合逐处处理（含深色底提亮） |
| **F3** 标题层级跳级（pipeline/perfpipe） | **修 · 换标签 h3→h2** | 语义正确；代价落在盲评包外的两条路由 |

**明确不在本轮范围**（沿用 §12 口径记为已知遗留，不在 A19 重开）：
- F2 若仍有未覆盖的 (前景,背景) 组合 ⇒ 只能作 A19 内的已知遗留，**不得**为了让判据变绿而放宽阈值。
- F3 的 ARIA 覆盖变体**未采纳**（判据口径不改，仍读 DOM 标签层级）。
- A18 §12.9 披露的其余「未做」（Safari/Firefox/Edge、屏幕阅读器、axe-core、逐元素 Tab 序录制、打印/reduced-motion/暗色/高缩放/触控）**不在本轮范围**。

---

## 1. 裁决依据（全部实测，非推断）

### F1 —— 真缺陷，UI 不可达
- 崩溃复现：真机 Chrome / `file://`，`TypeError: Cannot read properties of undefined (reading 'title')`，栈顶 `renderAgent (A18.html:441:690)`；1440 与 390 两视口一致。
- 根因：`A18.html:441` 的 `let k=R11K.find(k=>k.id===knowledgeId); … E(k.title)`，`knowledgeId=null` ⇒ `k` 为 undefined。
  **注意**：`knowledgeDetail()`（第 430 行）**已有**守卫 `if(!k)return knowledgePage();`；缺守卫的是 `renderAgent`。
- 合法入口：`openKnowledge('K001')` **不抛**，且 `knowledgeId` 先赋值再跳转。
- UI 可达性：遍历 31 路由 × **997 个可点击元素**；引用 knowledge 的处理器共 **13 个，全部是 `openKnowledge('K0xx')`**，**直接 `go('knowledge-record')` 的 0 个**；逐个真实点击 ⇒ 进入 `knowledge-record` 时 `knowledgeId` **恒非空**。
- 像素代价：**0 px**（不可达路径；合法路径行为不变）。
- 判定：**真缺陷但 UI 不可达** ⇒ 修的是「潜在崩溃」而非「用户可见故障」。

### F2 —— 共有 trait，但修法不是「改 5 个色值」
- 量：**368 个违规元素实例**（各测量点之和）/ **5 类 (前景,背景) 组合**；A18、A16、A7 **逐测量点完全相同** ⇒ 共有 trait。
- 主导项：`.footer` `rgb(126,146,160)` on `rgb(243,245,247)` ⇒ **2.95**（最差）。
- **修法陷阱（已实测）**：按选择器一刀切改色只覆盖 **359/368**，残留 **9** 个：
  - 8 个 `th` 被**误伤**（表背景 `rgb(237,242,244)` 与被测背景不同，一刀切后掉到 4.38 < 4.5）——**真实**：它们由**另一条规则**管辖，一刀切的 `!important` 覆盖了原本合规的表头；
  - 1 个 `.lcstage small`（深色底 `rgb(37,75,99)`，比值 1.81）——**更正**：这是**一刀切实验自己造成的伪影**，不是 A18 的性质。定向复核：该元素 fg 为 `rgb(200,219,229)`、bg `rgb(37,75,99)` ⇒ 比值 **6.5**，**本来就合规**，且由**另一条规则**管辖；`.lcstage small` 实际只管 9 个浅底元素（唯一背景 `rgb(237,242,245)`）。
  ⇒ **必须按 (前景,背景) 组合逐处处理**，且**改源规则色值**而非注入覆盖。
- 正确修法（改源色值，逐组合实算）：违规 **368 → 0**；盲评包像素代价 **7 001 px** 合计（1440 四视图各 **1 387–1 405 px ≈ 0.108%**；**390 两视图与 1024 视图 0 px**）。
- 标尺对照：A18 相对 A16 的已知差异 = **327 056 px** ⇒ F2 代价约为其 **1/47**。
- 连带效应：修完**不再是共有 trait**（A19 优于 A7 参考件）。跨轮可比性不丢（§0/§9 只认同轮 K−M 差，M 侧 A7 未动）。

### F3 —— 共有 trait，盲评包中性
- 位置：**只有 pipeline 与 perfpipe 两条路由**（real 模式），标题层级 `[1,3,3,3,3,3]`；A18/A16/A7 三件跳级完全相同 ⇒ 共有 trait。
- 盲评包中性（**非空洞**）：这两条路由不在盲评包 8 个视图里；实测包内三个视图状态（overview / opportunities / record）**h3 数量均为 0**、h2 各 2 个。
- 换标签代价：pipeline/perfpipe 各 **70 600 px @1440（5.4475%）**、**25 894 px @390（7.8667%）**；**盲评包 0 px**；跳级检测归零。
- 未采纳的变体：ARIA 覆盖 `role="heading" aria-level="2"` ⇒ 0 px，但**现有跳级检测器仍报跳级**（它读 DOM 标签，不读可访问性层级）⇒ 需改判据口径，与「不改判据」相悖，故不采纳。

---

## 2. 判据影响（冻结套件的核对结果）

冻结套件 **28 个唯一判据 id** 全部是几何 / 排版 / 间距 / 命名类，**没有一条是对比度或标题层级**（已逐条 grep 核对）⇒ 三项修复**都不翻掉任何既有冻结判据**。

A19 的判据集按 §8.1 拆分：

| 类别 | 内容 | RED(A18) | GREEN(A19) |
|---|---|---|---|
| **DISCRIMINATING** | `A19_route_no_crash`（路由级非崩溃） | **失败** | 通过 |
| **DISCRIMINATING** | `A19_contrast_aa`（对比度 0 违规） | **失败** | 通过 |
| **DISCRIMINATING** | `A19_no_heading_jump`（标题层级无跳级） | **失败** | 通过 |
| **INVARIANT** | `A19_invariant_pipeline_cards`（F3 不得动卡片数与标题） | 通过 | 通过 |
| **INVARIANT** | `A19_invariant_footer_present`（F2 不得动页脚存在与文本） | 通过 | 通过 |
| **INVARIANT** | A18 既有 43 个判据 id（原样继承） | 全绿 | 全绿 |

**实测三相位结果**（`check_a19.py`，每相位 103 条记录）：

| 相位 | 通过 | 失败记录 | 失败判据 id |
|---|---|---|---|
| `A7_CONTROL`（A7 参考件） | 54 / 103 | 49 | 见 `results_A7_CONTROL.json` |
| `RED_A18`（父候选） | 94 / 103 | **9** | `A19_route_no_crash`、`A19_contrast_aa`、`A19_no_heading_jump` |
| `GREEN_A19`（本轮候选） | **103 / 103** | **0** | 无 |

⇒ 四件断言**全部为 True**：`red_fails_exactly_discriminating` / `green_fully_green` / `red_invariants_pass` / `green_invariants_pass`（§8.1：只报计数的检查器不算证明非空洞）。
⇒ RED 的 9 条失败记录 = 3 条判据 × 3 视口（§8.3：记录数 ≠ 判据数，两者分别报告）。

---

## 3. 与冻结链的关系

- **A18 冻结态不变**：`A18.html` / `A16_parent.html` / `A7_baseline.html` 三件字节不动。
- A19 新包**不进根 registry**，直至所有者另行裁决「何时登记」（沿用 §12 末段：registry 跟随所有者关于*何时*的决定，不是*是否*）。
- A19 晋级与否**不由本记录代决**。
