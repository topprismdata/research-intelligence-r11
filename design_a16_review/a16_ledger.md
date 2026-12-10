# A16 候选准备 · 盲评扣分台账（3 席，K = A16，M = A7 冻结参考件）

每条席位说法 → DOM 实测 → 分类（实 / 部分成立 / 不成立 / 共有特征 / 误读）。
**判据与仪器**：真实 Chrome（Playwright，`executable_path=Google Chrome`），三视口
1440×900 / 1024×768 / 390×844；实测脚本 `adjudicate_claims.py`，
原始结果 `claims_measured.json`（K=A16、RED=A15、M=A7 三方对照）。

**关键纪律**：席位说法先测后用。凡"K 特有"的指控，必须在 K 与 M 上跑**同一把尺**；
若两边数值相同 ⇒ 共有特征，**不得**记为 K 的缺陷，也**不得**为迎合席位而改 K。

## 席 A（`adv_a16_a1.txt`）K 均值 8.72 / M 8.20 / K−M **+0.52**

| # | 席 | 维度 | 原文（逐字） | 实测 | 分类 | A16 处置 |
|---|---|---|---|---|---|---|
| A1 | A | D2(M) | "raw tokens leak into Chinese copy: the empty-state footnote reads '资格 UNKNOWN 不表示符合资格', the detail/mobile show '台账 checked_on 2026-12-04'" | M_A7 三条路由均含裸 token：overview `未在R12`/`未在R12重新查证`、opportunities `UNKNOWN`/`未在R12`、record `checked_on`/`未在 R12`；**K_A16 与 RED_A15 全部为空** | **实（属 M 侧）** | 不改。K 的业务面本就无裸 token（冻结判据 `CHROME_no_raw_tokens` 覆盖），A16 未破坏 |
| A2 | A | D2(M) | "the search field is visibly taller than the adjacent selects, breaking control alignment" | 控件高度：搜索 **37.2px**、下拉 36px、重置 35.2px —— **三个候选完全同值** | **共有特征** | 不改（改它会同时动 A12 的等宽筛选成果，且与 K−M 无关） |
| A3 | A | D4/D5(M) | "the orphaned '重置' button at 1024 and on mobile breaks the filter-bar rhythm" | 「重置」与各 label 的 top 差：1440 K/M 同为 355 vs 336；1024 同为 399 vs 336；390 同为 442 vs 380 ⇒ **K 与 M 逐视口同值** | **共有特征** | 不改（A15 早已披露为共有遗留） |
| A4 | A | D1(M) | "the footer line is clipped at the 900px fold" | M home `.a-foot` 底边 **848 < 900 ⇒ 在首屏内**；K 为 812（更靠上） | **不成立** | — |
| A5 | A | D5(M) | "the 1024 layout shows only three rows before the fold" | @1440 三候选**均为 7 行可见**（共 24 行）；该席位未实测 1024 | **不成立** | — |
| A6 | A | D3 | "the persistent amber 'Track B · HOLD' band plus the detail page's right rail … makes the unverified≠eligible boundary unmistakable" | K 的 HOLD 横幅与「核验阻断」右栏实测存在且文案一致（与 M 同构） | **成立（共有）** | 不改 |
| A7 | A | D5 | "the keyboard focus ring on 'FrontierOR Challenge' is clearly visible" | 焦点环 K `2px solid rgb(23,101,144) offset **-2px**`、M `offset **3px**`，均可见 | **成立（共有）** | 不改；K 的 −2px 是 A9 起的内嵌环（A7 的 3px 为外扩，视觉上更靠外） |

## 席 B（`adv_a16_a2.txt`）K 均值 8.46 / M 8.22 / K−M **+0.24**

| # | 席 | 维度 | 原文（逐字） | 实测 | 分类 | A16 处置 |
|---|---|---|---|---|---|---|
| B1 | B | D2/D4(K) | "the product name is misspelled as 'Huawei IPCP Online Challenge 2' in the H1, the tab label, the preview panel and the focus row" | **证伪**：三个文件的原始字节中 `IPCP` 出现 **0 次**、`ICPC` 出现 3 次；渲染 DOM 文本为 `Huawei ICPC Online Challenge 2` | **不成立（席位读图误读字形）** | 不改（无缺陷可改；数据层为 `ICPC`） |
| B2 | B | D1/D4(M) | "on the home screen both 总览 and 机会管理 read as highlighted in the left rail" | 首页 `#nav .navbtn.active`：**K = ['总览']、M = ['总览']**（无双高亮） | **不成立** | — |
| B3 | B | D4(M) | "on 候选列表 screens (M_2, M_3) the 机会管理 entry is active yet its sub-items 候选列表/管线检查/截止日历 are absent" | 列表页子项：K = `['机会列表','管线检查','截止日历']`、**M 同值** ⇒ 席位所指的"缺失"不存在 | **不成立** | — |
| B4 | B | D2(M) | "the footnote '资格 UNKNOWN 不表示符合资格' — an English enum token leaking into a Chinese sentence" | 同 A1：M 有、K 无 | **实（属 M 侧）** | 不改 |
| B5 | B | D5(M) | "at 390px the list cards drop all field labels … and the filter block wastes a row with 重置 alone" | @390 K 的 `td[data-label]` 单元格 **96 个全带标签**（冻结判据 `CHROME_mobile_field_captions` 全绿）；M 为 **0 个** ⇒ **K ≠ M**，M 才是缺标签的一方（该主张对 M 成立） | **实（M 侧）** | 不改 |
| B6 | B | D5(K) | "the visible table is caught mid-scroll with the last row clipped"（1024 视图） | 抓包脚本对两候选用**同一脚本**、同一视口、同一交互序列；A15 轮的 `CHROME_selected_row_fully_visible` 判据在 A16 三视口全绿 | **不成立（抓包状态描述，非缺陷）** | — |

## 席 C′（`adv_a16_a3.txt`）K 均值 8.72 / M 8.32 / K−M **+0.40**

> 席位更换记录：原席 C（`AdvisorC-2`）读图途中因宿主 Token Plan 额度耗尽（HTTP 429）失败，
> transcript 内无任何判决段（仅一条 "I'll read all 16 images."）⇒ 按协议作**缺席**处理；
> 补派同型号同 brief 席 C′（`AdvisorC3`）。仪器：`claims_measured_seatC{,2,3}.json`。

| # | 席 | 维度 | 原文（逐字） | 实测 | 分类 | A16 处置 |
|---|---|---|---|---|---|---|
| C1 | C′ | D2(M) | "the filter bar is unbalanced (very wide 搜索候选 field against narrow selects)" | @1440 控件宽：K = **[176, 176, 176]（等宽）**；M = **[90, 160, 77]** ⇒ M 确实不均衡，K 已均衡 | **实（M 侧）** | 不改（K 侧已由 A12 修复，`CHROME_filter_uniform_controls` 全绿） |
| C2 | C′ | D2(M) | "the 重置 control orphans onto its own line at 1024" | @1024「重置」top：K = **371**、M = **399**；两者相对同组其它控件（K 296/353、M 336/337）**都独占一行** | **实，但为共有特征** | 不改（K 同样有；A15 已披露为共有遗留） |
| C3 | C′ | D2(M) | "the last table row is clipped mid-height at the 1440 fold" | @1440 表内可见行：K = **7/25**、M = **8/25**；末行完整可见：K = False、**M = False** ⇒ 两边同状态 | **实（描述成立），但为共有特征** | 不改 |
| C4 | C′ | D3/D4(M) | "user-facing copy leaks internal identifiers ('未在 R12 重新查证', '资格 UNKNOWN 不表示符合资格')" | 按**冻结判据的 token 清单**（`UNKNOWN`/`checked_on`/`未在R12`/`未在 R12`）实测：K = **0 命中**，M = **`未在R12` 命中**（上下文「官方索引摘要 · 未在R12重新查证」）⇒ M 泄漏未确认状态字段 | **实（M 侧）** | 不改（K 的 `CHROME_no_raw_tokens` 全绿） |
| C5 | C′ | D4(M) | "the untranslated raw tokens R12/UNKNOWN in user-facing strings read as unfinished copy next to the polished 'R12 / 设计原型' prototype stamp" | 席位把 `R12` 也列为"未翻译裸 token"，但 `R12` **不在**冻结清单内，且 K/M 的 `R12` 都只出现在页脚原型戳（"DESIGN A · R12"、"R12 / 设计原型"）⇒ 席位这一半**不成立**；成立的一半只有 M 的 `未在R12` | **部分成立（M 侧；R12 部分不成立）** | 不改 |
| C6 | C′ | D5(M) | "on 390 the three selects (拟议优先级/领域/排序) are squeezed into one row" | @390 M 三个 select 宽 [90, 120, 77]、间隙 8px，合计 303px；容器 366px ⇒ **无溢出、无裁剪**（K 分两行，容器 342px） | **部分成立（事实成立，"squeezed"为误描述）** | 不改（M 实际无挤压） |
| C7 | C′ | D5(M) | "the first mobile card drops the 下一步核验 line that its sibling cards show" | M 的"下一步核验"格 **24/24 全部有值**（空值 = 0），K 同；M 缺的是**字段标签**（`data-label` = 0，K = 96）。分母 25 = 1 表头 + 24 数据行（`dataLen=24`） | **事实不成立（值未丢失）；标签缺失属 M 侧** | 不改 |
| C8 | C′ | D5(K) | "at 1024 the filter row and 重置 stay on one line with no orphaned control" | @1024「重置」top = **371**，其它控件 296/353 ⇒ **K 的重置同样独占一行** | **不成立（对 K 反了）** | 不改（K 与 M 同状态） |
| C9 | C′ | D1(K) | "The home view leads with 今日经营 title" | K 与 M 的 H1 均为 `今日经营` ⇒ 非候选特有 | **共有特征** | 不改 |
| C10 | C′ | D2(K) | "a few 下一步核验 cells truncate with an ellipsis" | @1440 与 @390，K 的下一步核验格**截断数 = 0**（`clampedNext=0`）；实际存在的是 3 行截断判据 `CHROME_next_step_clamped_3_lines`（clamped 5/24，1440） | **不成立（席位把截断与省略号混谈）** | 不改 |
| C11 | C′ | D4(K) | "the only rough edge is unused whitespace at the bottom of the detail page's left evidence column" | 与 #20 同一现象。**可见**：band（内容底边 → 右栏卡底边）= **96px@1440 / 96px@1024**（A7 仅 16px）；**逐段色带枚举**证实 band 中段**左栏 738px = `#ffffff`、右栏 463px = `#f8fafb` ⇒ 左白右灰的强色差带**（早期记录"左右同色"是取样点落在右栏 1px `border-left` 上的取样错误，已更正）。成因：主栏卡自然高 372、右栏 453，`align-items:stretch` 拉平 ⇒ band 由**右栏**高度决定。整卡口径 A16 = **130** vs A7 = **116** ⇒ 持平 | **实（结构性留白）** | **不改** —— 所有者 2026-12-08 裁决保持 A16；实测 5 个方案：B / D 均为 **0 px**（不消除 band），C 以 URL/日期断行换 35px；E 已在 2026-12-08 授权下细分为 **V1/V2/V3/V4 四形态**实测（判据各 82/82 PASS），差异属风格取舍 ⇒ **待所有者裁决**。见 `../design_a17_review/REJECTED_A17.md` §3.5 |
| C12 | C′ | D3(K) | 证据→阻断→缺口的阅读顺序、边界文案、空态可恢复 | 与实测一致（`不能认定可参赛或可执行`、`尚未选中候选`、`清除筛选` 均在） | **成立（共有）** | 不改 |

## 汇总

三席完整子主张：**席 A 7 条 + 席 B 6 条 + 席 C′ 12 条 = 25 条**，四桶互斥且穷尽。

- **真实且候选特有（K 独有）的未处理缺陷：0 条。**
  A16 相对 A15 的唯一可见变化是 #19 的分隔符绑定（行尾悬空「·」 3→0，已实测），
  属**修复**而非新缺陷；盲评包为 file:// 离线态，机器面在此形态下**不存在**（有桥接才挂载），
  故盲评看不到该特性 —— 这是协议的必然结果，不是遗漏。

| 桶 | 条数 | 成员 |
|---|---:|---|
| **席位误读 / 不成立** | **8** | A4、A5、B1（IPCP 字形误读）、B2、B3、B6、C8、C10 |
| **成立 · 共有特征**（K 与 M 实测同值，不改） | **8** | A2、A3、A6、A7、C2、C3、C9、C12 |
| **参考件一侧的真实缺陷**（不改 K） | **8** | A1、B4、**B5**、C1、C4、C5、C6、C7 |
| **已知遗留**（需所有者裁决） | **1** | C11 = #20 |
| **合计** | **25** | 无一条是 K 特有的未处理缺陷 |

**B5 的归桶**（曾被错列为共有特征）：席位主张是"D5(M) —— 390px 下卡片丢掉字段标签"。
实测 K 的 `td[data-label]` 单元格 **96 个全带标签**、M 为 **0 个** ⇒ **K ≠ M**，
按"两边同值才算共有"的纪律，它属于**参考件一侧的真实缺陷**（M 缺标签），不是共有特征。
该主张**本身对 M 成立**（先前标"反了"不准确——席位的原话就是关于 M 的，不是关于 K 的）。

**C6 / C7 的描述订正**（advisory 指出，实测确认）：

- C6「390px 三个 select 挤在一行」——**"squeezed" 是误描述**：M 的 select 宽
  [90, 120, 77]、间隙 8px，合计 303px，容器 366px ⇒ **无溢出、无裁剪**；
  K 分两行（容器 342px）。事实部分成立，评价词不成立 ⇒ 标「部分成立（描述不准）」。
- C7「首卡掉了「下一步核验」行」——**事实不成立**：M 的"下一步核验"格
  **24/24 全部有值**（空值数 = 0），K 同为 24/24。
  先前"含下一步核验文本的行 M=16/25"是探针用文本正则匹配的**假象**，
  且分母 25 = **1 表头 + 24 数据行**（`dataLen=24`）⇒ 台账已订正。
  M 真正缺的是**字段标签**（0 个 `data-label`），不是值。

## 三席分数与 K−M 差（仅同轮可比）

| 席 | K 均值 | K 最低 | M 均值 | M 最低 | **K−M** |
|---|---:|---:|---:|---:|---:|
| A | 8.72 | 8.3 | 8.20 | 7.8 | **+0.52** |
| B | 8.46 | 8.3 | 8.22 | 8.0 | **+0.24** |
| C′ | 8.72 | 8.6 | 8.32 | 8.2 | **+0.40** |
| **均值** | **8.63** | | **8.25** | | **+0.39** |

席间 K 均值极差 **0.26**（8.46–8.72）、M 均值极差 **0.12**。
三席方向一致（K−M 全为正，+0.24…+0.52）。
按 §0 的冻结门禁：均值**只作方向性信号**，跨轮不可比；本轮**无治理状态晋级**。

## 本轮修的东西（与盲评无关，来自 closeout 指令）

| 项 | 来源 | 实测 | 处置 |
|---|---|---|---|
| #19 标题行尾悬空「·」 | A15 closeout §6 指定"解冻重开须先做" | A15 @1024 3 处（O016/O017/O024）；A7 同位置 2 处 ⇒ O024 候选特有；反事实实测 NBSP 两侧 ⇒ 3→0、裁剪 0 | **已修**（3 处名称渲染点全部绑定） |
| #20 详情主列留白 96px | A15 closeout §6 | `space-between` / `stretch` 均溢出卡片 −28px ⇒ 只能两栏宽度再平衡，属**设计决策** | **未修**（须所有者先裁决） |
| 竖切片集成进控制台 | 所有者 2026-12-07 选择"集成进控制台" | 端到端真实 OMP 会话 `completed`、Agent 逐字给出字段、已读路径 `opportunity.json`、默认 profile 零写入 | **已做** |
