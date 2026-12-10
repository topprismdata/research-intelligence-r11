# A14 候选准备 · 盲评扣分台账（A13 轮 3 席，K = A13）

每条 K 专属扣分 → DOM 实测 → 分类（实 / 部分成立 / 不成立 / 既定取舍）。
测量脚本：`measure_a14_levers.py`（列表页 + 详情页几何）、`measure_dot_orphan.py`（'·' 行首孤字）。
仪器：真实 Chrome（Playwright），file://，外部 HTTP 中断，3 视口 1440×900 / 1024×768 / 390×844。

## 台账

| # | 席 | 维度 | 原文（逐字） | 实测 | 分类 | A14 处置 |
|---|---|---|---|---|---|---|
| 1 | A | D2 | "minor deductions for multi-line title wrapping and several 下一步核验 cells truncated with ellipsis" | 标题行数：1440 最多 2 行（12/24 行两行，0 行超 2）；1024 最多 3 行（**6 行超 2**）；390 最多 2 行。下一步核验被截断：1440 **5/24**、1024 **9/24**、390 0/24 | 标题换行＝**实**（1024）；截断＝**既定取舍**（2026-12-05 批准的 3 行截断） | 截断深度 → 需你决定（表单第 2 问）；标题换行 → 见第 4、11 条 |
| 2 | A | D4 | "the right preview panel is text-dense and the bottom footnote line sits close to the fold" | 1440：页脚底 850 vs 视口 900 ⇒ **在首屏内**（余 50px） | 1440 **不成立**；1024 页脚底 806 > 768（折叠线下）→ 见第 7 条 | — |
| 3 | B | D2 | "the 1440 detail view splits 关键证据与资格 into a 2×2 sub-grid so the reading path jumps between columns" | 主内容 `.detail-content` 738px、2 列 342.8px、**行优先**流：行1 参赛主体资格｜外部截止候选，行2 日期口径｜官方来源，行3 本轮复核｜外部事件节点 ⇒ 阅读路径跨列跳读 | **实** | `grid-auto-flow:column` ⇒ 左列 资格/截止/日期口径、右列 来源/复核/节点（顺序不跳）；须复跑 `CHROME_detail_right_column_filled` |
| 4 | B | D2 | "titles wrap awkwardly (… over three lines at 1024, a leading '·' orphaned at line start in the list)" | '·' 行首孤字：**1024 1 处**（A12 同样 ⇒ 非本轮回归）；标题 3 行：1024 **6 行** | **实** | 标题渲染时在 '·' 前插 U+2060 word-joiner（消 1 处孤字）；3 行换行需列宽取舍 → 披露为遗留（见下） |
| 5 | B | D3 | "the boundary footnote '资格待确认不表示符合资格' is present in list/empty views but sits below the fold on dense screens" | 该脚注 1024 位于 y 775–806 > 视口 768（页面可滚 83px）；**但同一真实性边界已由首屏常驻 HOLD 横幅承载**（"仅查看候选与历史证据；尚无执行授权，不代表可参赛"） | **部分成立**（边界在首屏；折叠线下的是重复脚注） | 不改：避免为 38px 做刀锋式 wrap 高度调整（A9 曾以 2px 余量过关，不可靠） |
| 6 | B | D4 | "the '打开本地记录查询' button visually attaching to the 市场状态 field instead of the panel's end" | **根因**：A12 载荷的 `.a-detail-content{grid-template-columns:1fr 1fr}` 未限定作用域，**同时命中 463px 宽的右栏**（被切成 205.7×2+16）。右栏行3 = **CTA 按钮（206px，左列，y516）**｜"非 LLM·不请求外部工具"（右列，y520）；按钮顶 y516 紧接"市场状态"块底 y515 ⇒ **视觉粘连** | **实** | 把 2 列规则限定到主内容（`:has(.a-facts)`），右栏恢复单列 ⇒ CTA 落到栏底、全宽 |
| 7 | B | D4 | "clipped row edges" | 1440 行高 74/75px（差 1px）；1024 **83–120px**（5 个值）；390 169–223px | 1440 成立（1px）；1024/390 的行高不齐源于**截断行数不同** | 与表单第 2 问同一杠杆（放宽截断 ⇒ 行高更齐） |
| 8 | B | D5 | "only mildly cramped filter labels" | 1440 筛选高 70px、4 控件均 176px（齐平）；1024 高 126px（搜索 566 + 3×159）；390 高 **138px / 3 行**，最窄控件 77px、caption 24px | **仅 390 部分成立** | 低优先；不改 |
| 9 | C | D2 | "the ragged inline 查看证据 links inside the first column" | 链接左缘在 **24/24 行完全一致**（1440 均 395px、1024 均 110px，spread **0**） | **不成立**（元素本身齐平；参差感来自上方标题文字换行） | 不改 |
| 10 | C | D2 | "ellipsis truncation in 下一步核验" | = 第 1 条 | 既定取舍 | 见表单第 2 问 |

## 汇总

- **可修（实测为真，低风险）**：#3 详情阅读路径跳列（1 条 CSS 属性）、#6 右栏 CTA 粘连（2 列规则作用域，1 条选择器）、
  #4 标题 '·' 行首孤字（渲染时插 word-joiner）。
- **不修（实测不成立）**：#9 查看证据链接（24/24 齐平）、#2 页脚贴近折叠线（1440 在首屏内）、#5 边界脚注（边界已在 HOLD 横幅）。
- **需你决定（冻结项）**：下一步核验截断深度——2/3 席的 D2 扣分直接来自它（1024 有 9/24 行被截断），
  但放宽会同时抬高行高（1440 74→约 92px）、并可能与「行高齐整」的目标相冲突。
- **披露为遗留**：1024 的 6 行 3 行标题换行（修它需 col1 30%→约 38%，会把 col4 压到 22%，与截断决定相互拉扯）。

## 未改动的既有事实

- A13 = 62/62 全绿；盲评门禁 9.00 已获批，A13 三评均值 8.82 ⇒ **未过门**（最低维度 8.5 达下限）。
- 同轮 K−M = +0.43（A13 8.82 vs A7 8.39）；评审间最大离散 0.54 ⇒ 该量表噪声与 0.18 的差距同量级，
  A14 是否能跨过 9.00 **不可预测**（这是"改得更好"，不是"保证过门"）。

---

# A15 轮追加裁决（2026-12-06）

| # | 来源 | 原文（逐字） | 实测 | 分类 |
|---|---|---|---|---|
| 11 | A14·A·D4 | "uneven whitespace in the lower half of the detail page's two-column card grid" | A7 面板 526px、右栏留白 117px；A14/A15 面板 453px、主列留白 96px | **共有特征**（A15 更小），不修 |
| 12 | A14·A·D2 | "the filter row … does not line up with the unequal table columns below it" | A7 筛选 = 386/90/160/77（三个下拉不等宽）且同样不对齐；A14 等宽 176px | **共有特征**（A14 更好），不修 |
| 13 | A14·A·D2 | "the table header '候选机会 / 拟议优先级' promises a column the body never shows" | A7 表头逐字相同；正文首列带拟议优先级 | **误读参考件**，不修 |
| 14 | A14·B·D5 | "minor deduction for the two-line mobile H1 wrap" | A7 @390 H1 单行 22px；A14 @390 两行 25px | **真·候选特有** ⇒ A15 修（22px） |
| 15 | A14·A·D5 | "the 1024 … card interior is fairly cramped" | A14 col1 179px vs A7 208px（标题 3 行两者相同）；col4 A14 更宽 | 弱/歧义（A12 列宽取舍，已披露），不修 |
| 16 | A15·A·D2 | K 的详情页漏出 "台账 checked_on 2026-12-04" | A15 列表/详情原始 token 扫描均空；A7 两处都有 | **不成立**（席 A 读了 M 的图） |
| 17 | A15·C·D5 | "the mobile filter row crams 拟议优先级 next to a full-width search box" | A15 搜索 220px 非整宽、筛选 138px、带 caption；A7 搜索 342px 整宽、筛选 182px、无 caption | **反了** |
| 18 | A15·A·D5 | "a faint focus ring … whose 查看证据 link appears to vanish while that row is focused" | 焦点 outline 2px solid #176590 offset −2px；链接可见 62×17、opacity 1 | **不成立** |

⇒ A15 轮结束时的账：真实且候选特有的缺陷 **1 条（#14，已修）**，其余 8 条均为共有特征 / 误读 / 不成立。

---

# 追记（2026-12-06，交付后复测）

| # | 来源 | 原文/现象 | 实测 | 分类与处置 |
|---|---|---|---|---|
| 19 | 自测（A15 复测） | A14 的标题 word-joiner 只禁止「·」**前**断行（`'$1\u2060·'`），断行点被挤到「·」**后** ⇒ 行尾留下悬空分隔符 | A15 @1024：**3 条标题行尾为「·」**（"Google Quantum AI ·" / "Verifiable Quantum" / "Circuit Compilation"；另 2 条同类），行首 0 处，横向裁剪 0 | **真、候选特有**。反事实实测：改用 NBSP 两侧（`'\u00A0·\u00A0'`）⇒ 行首/行尾问题 **3 → 0**、横向裁剪仍 0（单位长度有界，不会撑破格子）⇒ **A16 候选（已验证可行）** |
| 20 | 自测（A15 复测） | 详情主列留白（席 A/B 各提一次） | A7：主列留白 54px + 右栏 117px、面板 526px；A14/A15：主列留白 **96px**、面板 **453px** ⇒ 主列留白因 A14 右栏改单列而**相对变大**（总留白与面板均变小） | **部分候选特有（A14 的副作用）**。反事实实测：`height:100%` + `align-content:space-between` ⇒ 留白 **−28px（溢出卡片）** ✗；`align-content:stretch` ⇒ 同样 **−28px** ✗ ⇒ **不能用拉伸填满**，只能靠两栏宽度再平衡（属设计决策），暂不动 |
| 21 | 判据加固 | 列向化流写死 `grid-template-rows:repeat(3,auto)`（6 项 / 2 列） | 24/24 条记录实测网格项恒为 **6**（2 事实 + 4 块），列序恒为 `(0,0,0,1,1,1)`，`.a-mobile-detail` 为 `display:none` ✓ | 判据已加**项数钉死 6**（`CHROME_detail_reading_order_columnwise`），防将来多出第 7 块静默错位 |
| 22 | 精确化 | 席 A 称 K 的详情页漏 `checked_on` | A15 列表/详情的**渲染文本**扫描均为空；字面量 `checked_on` 只存在于冻结的 script #0（演示沙盒页签）与数据源，不在 design-a 视图里渲染 | **不成立**（席 A 读的是 M 的图，M 两处都有） |

## 追记后的账

- 真实且候选特有、**待修**：#19（标题行尾「·」3 处 @1024，反事实已验证修法可行且不裁剪）⇒ A16 的一号候选。
- 真实但需设计决策：#20（详情主列留白；拉伸/均布两种填法都溢出 28px，只能靠两栏宽度再平衡）。
- 判据加固已完成：#21。误读/共有：#22 及其余各条维持原判。

---

# 追记（2026-12-06，Design A 线冻结于 A15）

**所有者决定：不再开 A16。** 上节「#19 ⇒ A16 的一号候选」是**冻结前**的排序建议，
现按所有者决定**不执行**；本追记使单独阅读本台账者不会把「待修」误读为「待办」。

| # | 冻结时的处置 |
|---|---|
| **#19** | **已裁决 · 已知遗留 · 所有者接受保留**。修法已实测（NBSP 两侧 ⇒ 行首/行尾 3→0，横向裁剪仍 0）。**解冻即可直接修，无需重新论证。** |
| **#20** | **已裁决 · 需设计决策 · 已知遗留**。两种填法均溢出 −28px ⇒ 只能两栏宽度再平衡；**未决，等所有者选择再动。** |
| #21（判据加固） | 已完成并**保留生效**（`CHROME_detail_reading_order_columnwise` 钉死网格项数 = 6） |
| #22 及其余各条 | 维持原判（共有 / 误读 / 不成立） |
| 未裁决项 | **0 条**——冻结口径（套件全绿 + 所有实测扣分项已裁决）成立 |

冻结态字节、验收三相、盲评三轮与冻结包清单见 `DESIGN_A_CLOSEOUT.md`；
本台账**不内联**冻结包摘要（避免自指循环），摘要见仓库根 `ROI_R12_Design_A_Freeze_Registry.sha256`。
