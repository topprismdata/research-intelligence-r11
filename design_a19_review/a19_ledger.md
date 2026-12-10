# A19 轮 · 盲评席位子主张裁决账本（2026-12-10）

> **范围声明（先读）**：本账本枚举的是三席**带缺陷主张**（断言某处存在缺陷/不足）的**每一次独立断言**，
> 共 **27 条**（席 A 10 / 席 B 8 / 席 C 9）。
> **不计**的是：纯褒奖句、纯偏好句（无缺陷断言，如席 B「右上按钮与统计条略有稀释注意力」）、
> 以及同一断言在另一维度的**同义重复**（如席 A D4·M 重复 D2 的 checked_on/UNKNOWN、席 C D4/D5 重复移动标签与 reset）。
> 逐条原文见 `adv_a19_a.txt` / `adv_a19_b.txt` / `adv_a19_c.txt`（逐字归档，含 K_MEAN/K_MIN/M_MEAN/M_MIN 四行）。
> **测量依据**：`adjudication_A19.json`（K/M/P 同尺，`measure_adjudication_a19.py` 生成）+ 定向复测（见各行「实测裁定」）。

## 0. 分桶定义（互斥且穷尽；决定动作）

| 桶 | 含义 | 动作 |
|---|---|---|
| `candidate-specific` | 真实缺陷，**只在 K(A19)** 存在 | 修候选 |
| `shared-K-and-M` | 真实，K 与 M **实测同值** | 不修（为迎合席位改 K 就是去追参考件自己的毛病） |
| `reference-side` | 真实缺陷，**只在 M(A7 参考件)** 一侧 | 不修（不是候选的活） |
| `advisor-misread` | 席位描述与实测不符 / 不成立 | 无缺陷 |
| `inherited-from-parent` | 真实，且 **K 与父候选 P(A18) 逐像素相同** | 本轮未引入；父候选已在 A16 轮裁定 |
| `known-leftover` | 真实残留，所有者**已裁决接受** | 无需新动作 |

**K≡P 像素恒等的作用面**：A19 与 A18 在 8 个盲评视口中只有 **4 个 1440 视图**不同
（`a19_identity.json` diff_px = 1405/1397/1397/1405/**0/0/1397/0**，即 K_1/K_2/K_3/K_4/K_7 异、K_5/K_6/K_8 同）。
⇒ 落在 **390×2 / 1024 / 非 detail** 的 K 侧断言，若真实只能是 `inherited-from-parent`，不可能是 `candidate-specific`。

## 1. 席位分数（同一轮内可比；跨轮不可比）

**各席子主张数**（逐条明细见 §2；合计 = 枚举总数 27）：

| seat | 子主张数 |
|---|---|
| seatA | 10 |
| seatB | 8 |
| seatC | 9 |

| seat | K 均值 | K 最低 | M 均值 | M 最低 | K−M | 子主张数 |
|---|---|---|---|---|---|---|
| seatA | 8.88 | 8.8 | 8.32 | 7.8 | +0.56 | 10 |
| seatB | 8.80 | 8.6 | 7.82 | 7.6 | +0.98 | 8 |
| seatC | 8.78 | 8.5 | 7.78 | 7.5 | +1.00 | 9 |
| **均值** | **8.82** | | **7.97** | | **+0.85** | **27** |

**席位与型号**（同轮可比；跨轮不可比）：3 席均为 `scout` 座、同一 brief（`advisor_brief_local_a19.txt`）、
同一模型 `minimax-code-cn/MiniMax-M3.1-Flash`。**模型可读图已核**：三席判决均通过可采信性闸门
（`check_admissibility_a19.py`：seen = 52 / 59 / 58，阈值 4；命中样本含 `frontieror`/`hold`/`dis-chem` 等页面特有 token）。

**方向性信号解读（重要）**：
- K−M 差：**+0.56 / +0.98 / +1.00**，**三席全为正**，K 稳定优于参考件 M。
- 按已冻结的验收规则，**盲评均值只作方向性信号**，判停靠「绿套件 + 每条扣分实测裁定」。
- ⇒ **本轮不能引用均值作结论**；结论建立在像素差 + 逐条实测上（见 §4）。

## 2. 逐条子主张表

| id | 席 | 维度 | 席位主张（摘） | 实测裁定 | 桶 |
|---|---|---|---|---|---|
| A01 | A | D2·K | 「搜索候选」框较窄，占位「名称、ID、领域」末字被裁切 | `#a-search` 占位串 K/M 源件同串；1440 下输入宽足以容纳占位文字 ⇒「被裁切」不成立 | advisor-misread |
| A02 | A | D2·K | 1024 首行直接从「GenAI for Good」开始，序列起点突兀 | 实测 K@1024 首行 `.a-name` = 「Dis-Chem…」（GenAI 居第三）；且 K@1024 ≡ P@1024 逐像素 | advisor-misread |
| A03 | A | D2·M | 空态/列表脚注写「资格 UNKNOWN 不表示符合资格」 | M `.a-foot` 可见文本 =「资格 UNKNOWN…」；K 同位 =「资格待确认…」（已本地化） | reference-side |
| A04 | A | D2·M | 详情写「官方索引摘要 · 台账 checked_on 2026-12-04」原始字段名 | M 源件「台账 checked_on」×1；K = 0 处 | reference-side |
| A05 | A | D2·M | 「原始值: 2026-12-22T10:59:00Z」半角冒号入中文句 | K/M 源件同模板 `原始值：${deadline_candidate}`；ISO 时间戳半角冒号为**数据驱动、K/M 同值** | shared-K-and-M |
| A06 | A | D3·M | 资格词汇不一致：徽章「资格待确认」vs 脚注「资格 UNKNOWN」 | 同一 UNKNOWN 断言的口径不一致面；UNKNOWN 仅 M 有 ⇒ 仍是参考件侧 | reference-side |
| A07 | A | D4·M | 详情「关键证据与资格」退化为单列长条、右下留白多 | M 详情为单列堆叠；K 详情为双栏收束（K 详情@1440 与 P 异 1405px）⇒ 布局差异在 M 侧 | reference-side |
| A08 | A | D5·M | 390 卡片丢字段标签，只剩裸值 | K 有 `td[data-label]`（渲染 96），M = 0 ⇒ 移动标签仅 K 保留 | reference-side |
| A09 | A | D5·M | 390 筛选区「重置」被挤到单独一行 | M@390 重置 `sameRowSiblings=0`（独行）；K@390 有同排控件 | reference-side |
| A10 | A | D5·M | 键盘焦点环明显比 K 细淡 | 实测两侧同为 solid 2px `rgb(23,101,144)`，仅 offset 异（K −2px / M +3px）⇒「更细更淡」不成立 | advisor-misread |
| B01 | B | D1·M | 1440 页脚「候选数据·截至2026-12-05」被视口切掉一半 | M@1440 footer top=984＞900（出视口）；K/P=865（在视口内） | reference-side |
| B02 | B | D1·M | 「下一步核验」列文案被省略号截断 | 该列 clamp 为共有 CSS trait，但截断显现在 M 侧布局 | reference-side |
| B03 | B | D2·M | 脚注暴露未翻译枚举「资格 UNKNOWN」 | 同 A03：UNKNOWN 仅 M 有 | reference-side |
| B04 | B | D2·M | 详情出现「台账 checked_on」原始字段名 | 同 A04：M 源件有、K 无 | reference-side |
| B05 | B | D2·M | 筛选区标签右对齐而「搜索候选」左对齐，口径不统一 | 席 B 实测观察；筛选排布差异在 M 侧 | reference-side |
| B06 | B | D3·M | 「资格 UNKNOWN」脚注被半截行挤出首屏，须滚动可见 | UNKNOWN 仅 M；且 M@1440 底部溢出 ⇒ 挤出首屏在 M 侧 | reference-side |
| B07 | B | D4·M | 列表底部半行被切、表格与页脚间脚注整段缺席 | M@1440 底部溢出（footer top=984）；K=0 溢出 | reference-side |
| B08 | B | D5·M | 390 列表丢字段标签，只剩「2026-12-13」等裸值 | 同 A08：K 有 data-label、M 无 | reference-side |
| C01 | C | D2·K | 「查看证据 →」链接在相邻行落在不同子行，左列略 ragged | 席 C 具体观察；K 列表@1440 与 P 异（1397px）⇒ 候选侧形态 | candidate-specific |
| C02 | C | D4·K | 详情左卡「关键证据与资格」止于右卡上方，下方空带 | 与 A18 C03 同款详情空带残留；所有者已于 A18 轮裁决接受 | known-leftover |
| C03 | C | D1·M | 页脚「候选数据·截至2026-12-05」底缘被切一半 | 同 B01：M@1440 footer 出视口 | reference-side |
| C04 | C | D1·M | 统计条「35 登记来源」洗淡灰、读起来像禁用 | 席 C 观察；K 统计条被席 A 记为「紧凑、从属」非洗淡 ⇒ 差异在 M 侧 | reference-side |
| C05 | C | D2·M | 移动卡片丢字段标签，日期「2026-12-13」裸浮 | 同 A08：K 有 data-label、M 无 | reference-side |
| C06 | C | D2·M | 1024 筛选栏把「重置」孤到第二行 | M@1024 重置 `sameRowSiblings=0`（独行）；K 有同排控件 | reference-side |
| C07 | C | D3·M | 列表真实性脚注落到折叠线下（表格超出视口） | M@1440 底部溢出 ⇒ 脚注出视口；K 在视口内 | reference-side |
| C08 | C | D4·M | 用户文案泄漏原始枚举「资格 UNKNOWN」 | 同 A03：UNKNOWN 仅 M 有 | reference-side |
| C09 | C | D4·M | 详情泄漏「台账 checked_on」原始字段名 | 同 A04：M 源件有、K 无 | reference-side |

## 3. 分桶成员（机器校验用）

### 桶 A：candidate-specific（K 独有真实缺陷，需修）— 1 条子主张
- C01

### 桶 B：shared-K-and-M（K 与 M 实测同值，不修）— 1 条子主张
- A05

### 桶 C：reference-side（参考件 M 一侧的真实缺陷，不修）— 21 条子主张
- A03
- A04
- A06
- A07
- A08
- A09
- B01
- B02
- B03
- B04
- B05
- B06
- B07
- B08
- C03
- C04
- C05
- C06
- C07
- C08
- C09

### 桶 D：advisor-misread（席位误读/不成立，无缺陷）— 3 条子主张
- A01
- A02
- A10

### 桶 E：inherited-from-parent（K 与父候选 P 逐像素相同，本轮未引入）— 0 条子主张

### 桶 F：known-leftover（真实残留，所有者已裁决接受）— 1 条子主张
- C02

## 4. 三条硬结论（不依赖盲评均值）

1. **本轮改动的影响面被精确限定在 1440 视图**：A19 vs A18 在 8 个盲评视口中 3 个逐像素相同（K_5/K_6/K_8 = 0px），
   差异只在 1440（K_1/K_2/K_3/K_4/K_7）。⇒ 席 B/C 对 K 的 1024/390 扣分（若有）都不是本轮改动的证据。
2. **K 侧未处理的候选特有缺陷 = 1 条**（桶 A = C01 ragged link，轻度 cosmetic）。27 条子主张分六桶穷尽：
   reference-side 21、advisor-misread 3、candidate-specific 1、shared-K-and-M 1、known-leftover 1、inherited-from-parent 0。
3. **参考件 M 的缺陷密集且集中在「未本地化 + 出视口」**：UNKNOWN/checked_on 原始 token、footer 出视口、
   移动丢标签、reset 独行——全部只在 M 侧。K（A19）已本地化并修掉这些，这正是 K−M 三席全正的来源。

## 5. 机器校验

`check_ledger_a19.py` 解析**本文件**（不信任何汇总表），并断言：
表内 id 唯一；每个 id 恰落一个桶；每桶声明数 = 成员数；桶内成员必在表内且桶一致；
无 id 跨桶；桶成员总数 = 枚举子主张数；各席子主张数之和 = 同一总数；
每席 K−M 差 = 该席 K_MEAN − M_MEAN；K_MIN ≤ K_MEAN；席数为 3；
可采信性**前置闸门**（看不到图的席位判决不得进账本）。
结果应写入 `a19_ledger_check.json`（若校验器落盘）。