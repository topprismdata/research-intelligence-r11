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
