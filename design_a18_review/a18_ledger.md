# A18 轮 · 盲评席位子主张裁决账本（2026-12-09）

> **范围声明（先读）**：本账本枚举的是三席**带缺陷主张**（断言某处存在缺陷/不足）的**每一次出现**，
> 共 **40 条**（席 A 16 / 席 B 16 / 席 C 8）。
> **不计**的是：纯褒奖句、纯偏好句（无缺陷断言）、以及同一断言的**同一措辞重复**。
> 例：席 A 的 D1「逾期与结算」是褒奖，不计；席 C 的 D3「K 的网格顺序不如线性链」是偏好，不计
> （席 B 在 M 侧做了相反的偏好陈述，两者都不是缺陷断言）。
> 逐条原文见 `adv_a18_a.txt` / `adv_a18_b.txt` / `adv_a18_c.txt`（逐字归档）。
> **所有测量**见 `a18_claims_measured{,2,3,4,5,6,7}.json`，每一行都标注了出处文件与视口。

## 0. 分桶定义（互斥且穷尽；决定动作）

| 桶 | 含义 | 动作 |
|---|---|---|
| `candidate-specific` | 真实缺陷，**只在 K(A18)** 存在 | 修候选 |
| `shared-K-and-M` | 真实，K 与 M **实测同值** | 不修（为迎合席位改 K 就是去追参考件自己的毛病） |
| `reference-side` | 真实缺陷，**只在 M(A7 参考件)** 一侧 | 不修（不是候选的活） |
| `advisor-misread` | 席位描述与实测不符 / 不成立 | 无缺陷 |
| `inherited-from-parent` | 真实，且 **K 与父候选 P(A16) 逐像素相同** | 本轮未引入；父候选已在 A16 轮裁定 |
| `known-leftover` | 真实残留，所有者**已裁决接受** | 无需新动作 |

**本轮新增桶 `inherited-from-parent` 的理由**：A18 与 A16 在 8 个盲评视口中**只有 view 4 不同**
（其余 7 个视图逐像素 0 px 差，见 `a18_packet_diffs.json`）。
⇒ 任何关于 K 在**非 detail 视图**的主张，若 K 与 P 同值，则它**不是本轮改动的证据**，
必须与「本轮引入」区分开，否则会为不存在的缺陷改候选。

## 1. 席位分数（同一轮内可比；跨轮不可比）

**各席子主张数**（逐条明细见 §2；合计 = 枚举总数 40）：
席 A：16 条子主张 · 席 B：16 条子主张 · 席 C：8 条子主张

| seat | K 均值 | K 最低 | M 均值 | M 最低 | K−M | 子主张数 |
|---|---|---|---|---|---|---|
| seatA | 8.94 | 8.7 | 8.42 | 8.1 | +0.52 | 16 |
| seatB | 8.28 | 7.6 | 8.32 | 7.9 | -0.04 | 16 |
| seatC | 8.50 | 8.3 | 8.30 | 8.1 | +0.20 | 8 |
| **均值** | **8.57** | | **8.35** | | **+0.23** | **40** |

**席位与型号**（同轮可比；跨轮不可比）：3 席均为 `scout` 座、同一 brief
（`advisor_brief_local_a18.txt`）、同一模型 `minimax-code-cn/MiniMax-M3.1-Flash`（medium）。
三席全部产出完整判决段，**无缺席席**（与 A16 轮的 HTTP 429 缺席不同）。
**模型可读图已核**：`omp models minimax-code-cn` 的 `images` 列为 `yes`。

**方向性信号解读（重要）**：
- K−M 差：**+0.52 / −0.04 / +0.20**，**三席中两席为正、一席为负**。
- 席间 K 均值极差 **0.66**（A16 轮为 0.26）；M 均值极差 0.12。
- 按已冻结的验收规则，**盲评均值只作方向性信号**，判停靠「绿套件 + 每条扣分实测裁定」。
- ⇒ **本轮不能引用均值作结论**；结论建立在像素差 + 逐条实测上（见 §4）。

## 2. 逐条子主张表

| id | 席 | 维度 | 席位主张（摘） | 实测裁定 | 桶 |
|---|---|---|---|---|---|
| A01 | A | D1·M | 1440 列表溢出视口，底行被切，真实性脚注被挤出屏外 | M bodyOverflow=118px、footerInViewport=False；K 为 0px/True | reference-side |
| A02 | A | D2·M | 重置在 1440 是无边框粗体文字，在 1024 却是带边框按钮 | M@1440 border=1px solid + 白底 ⇒「无边框」不成立 | advisor-misread |
| A03 | A | D2·M | 移动端卡片丢掉字段标签 | M@390 tds=0/withLabel=0；K 96/96 | reference-side |
| A04 | A | D3·M | 1440 列表自身的边界说明被溢出裁掉 | M@1440 footerInViewport=False；K True | reference-side |
| A05 | A | D3·M | 原始字段名「台账 checked_on」漏进中文界面 | M@1440/@390 rawTokens 含 checked_on；K 为空 | reference-side |
| A06 | A | D3·M | 候选台账/演示沙盒 开关看不出选中态 | M 的「候选台账」有 cls=on + 阴影 + 白底，「演示沙盒」透明 ⇒ 差异可见 | advisor-misread |
| A07 | A | D4·M | 1440 列表底行被切一半 | M bodyOverflow=118px；K=0 | reference-side |
| A08 | A | D4·M | 重置按钮在各视口间换形态 | M@1440 与 @1024 同为 1px solid + 白底 ⇒「换形态」不成立（变的是换行位置） | advisor-misread |
| A09 | A | D4·M | 顶部分段控件缺选中态 | 与 A06 同一断言（同一元素、同一性质） | advisor-misread |
| A10 | A | D4·M | 右上控件组渲染成纯文字 | M「演示沙盒」border=0px none + 透明底 + fw400；K 为 1px solid + fw600 | reference-side |
| A11 | A | D4·K | 桌面本地化了「台账核验日期」，移动端却是原始「台账 checked_on」 | K@390 显示「台账核验日期」，rawTokens=[] ⇒ 对 K 不成立 | advisor-misread |
| A12 | A | D5·K | 移动端靠被截断的溢出而非滚动提示 | K@390 bodyScrollable=True、无元素宽于视口、wrapMaxH=none ⇒ 有滚动 | advisor-misread |
| A13 | A | D5·M | 无标签的移动卡片使日期与资格难以区分 | 同 A03 的缺陷（M tds=0） | reference-side |
| A14 | A | D5·M | 重置被孤立到单独一行 | M@390 重置 top=442，其余控件 398 ⇒ 确为独立行 | reference-side |
| A15 | A | D5·M | 焦点环比 K 更细更淡 | 两侧同为 solid 2px rgb(23,101,144)，仅 offset 不同（K −2px / M +3px）⇒「更细更淡」不成立 | advisor-misread |
| A16 | A | D5·M | 1024 选中行只有左边条+底色，没有外框 | 名字按钮 outline 两侧同为 none ⇒ 无外框是共有特征 | shared-K-and-M |
| B01 | B | D2·K | 1440 搜索框相对筛选行偏窄 | K@1440 四个控件均 176px ⇒ 等宽，不窄 | advisor-misread |
| B02 | B | D2·K | 长标题折成两行 | 两行是 .a-name 的 line-clamp:2 设计；CHROME_no_orphan_last_line 通过 | advisor-misread |
| B03 | B | D2·M | 搜索候选比拟议优先级宽约 2 倍 | M@1440 386px vs 90px ⇒ 实测 4.29 倍（方向成立，倍数错） | reference-side |
| B04 | B | D2·M | 排序 select 太窄，「按日期」挤到箭头 | M@1440 innerWidth=57、渲染文字 39px、余量 18px ⇒ 未挤 | advisor-misread |
| B05 | B | D2·M | 390 卡片丢掉字段标签 | 同 A03（M tds=0） | reference-side |
| B06 | B | D3·M | 空态脚注写「资格 UNKNOWN」而徽章写「资格待确认」，口径不一 | 空态文本 K/M/P 完全相同（无 UNKNOWN）；UNKNOWN 在 M 的**列表**脚注，不在空态 | advisor-misread |
| B07 | B | D3·M | 单列详情把「外部事件节点」压到折叠线以下 | M@1440 该块 700–815px、视口 900px ⇒ belowFold=0，未压到线下 | advisor-misread |
| B08 | B | D4·K | 1024 表格从序列中间开始（GenAI 在首行、Dis-Chem/Starlight 缺席） | 区域真实（K@1024 wrapScrollTop=205），但首行是 **Starlight Arena**（Starlight 在场）、GenAI 居第二 ⇒ 细节描述不实；且 K 与 P 同值 | inherited-from-parent |
| B09 | B | D4·M | 列表脚注泄漏原始 UNKNOWN | M rawTokens 含 UNKNOWN；K 为空 | reference-side |
| B10 | B | D4·M | 1440 列表底部半行被切、脚注与数据截止脚注被挤出 | M bodyOverflow=118px、footerInViewport=False | reference-side |
| B11 | B | D4·M | 重置控件在 390 筛选行里独占一行 | M@390 重置 top=442 vs 其余 398 | reference-side |
| B12 | B | D5·K | 1024 视图缺前导行 | 真实，但 K@1024 与 P@1024 逐像素相同 ⇒ 本轮未引入 | inherited-from-parent |
| B13 | B | D5·K | 1024 预览面板最后一行被折线切掉 | K@1024 面板底 790 > 视口 768 ⇒ 切 22px | shared-K-and-M |
| B14 | B | D5·M | 移动端日期/徽章并排且无标签 | M tds=0 | reference-side |
| B15 | B | D5·M | 1024 预览面板文字在底部被切 | M@1024 切 53px（比 K 更严重） | shared-K-and-M |
| B16 | B | D5·M | 1024 选中行掉到折叠线下，而预览面板仍显示它 | M@1024 选中行 850–888、belowFold=120px；K 为 0px | reference-side |
| C01 | C | D2·K | 390 上的排序 select 被裁切 | K@390 clientW=scrollW=75、渲染文字 39px ≤ inner 57px ⇒ 未裁 | advisor-misread |
| C02 | C | D2·K | 1440 筛选行把四个控件挤在一起 | K@1440 四控件各 176px + 重置 52px，等宽 ⇒ 未挤 | advisor-misread |
| C03 | C | D4·K | 详情卡片下半部大片空着 | 真实残留 97px，但占面板 21%（非「大半」），且 A18 已把它画成**页面底色**（与页面 Δ0），不再属于卡片；所有者已裁决接受 | known-leftover |
| C04 | C | D5·K | 390 的排序 select 明显被截断 | 同 C01（textFits=True） | advisor-misread |
| C05 | C | D5·K | 1024 预览栏最后几行被折线切掉 | K@1024 切 22px（同 B13） | shared-K-and-M |
| C06 | C | D5·M | 重置按钮单独占一行 | M@390 top=442 vs 398 | reference-side |
| C07 | C | D5·M | 移动端行没有「外部截止候选 / 资格来源」标签 | M tds=0 | reference-side |
| C08 | C | D5·M | 排序 select 紧贴视口边缘 | M@390 该 select 右缘距视口右缘 63px ⇒ 不「紧贴」 | advisor-misread |

## 3. 分桶成员（机器校验用）

### 桶 A：candidate-specific（K 独有，需修）
0 条子主张
### 桶 B：shared-K-and-M（K 与 M 实测同值，不修）— 4 条子主张
- A16
- B13
- B15
- C05
### 桶 C：reference-side（参考件一侧的真实缺陷，不修）— 17 条子主张
- A01
- A03
- A04
- A05
- A07
- A10
- A13
- A14
- B03
- B05
- B09
- B10
- B11
- B14
- B16
- C06
- C07
### 桶 D：advisor-misread（席位误读/不成立，无缺陷）— 16 条子主张
- A02
- A06
- A08
- A09
- A11
- A12
- A15
- B01
- B02
- B04
- B06
- B07
- C01
- C02
- C04
- C08
### 桶 E：inherited-from-parent（K 与父候选 P 逐像素相同，本轮未引入）— 2 条子主张
- B08
- B12
### 桶 F：known-leftover（真实残留，所有者已裁决接受）— 1 条子主张
- C03

## 4. 三条硬结论（不依赖盲评均值）

1. **本轮改动的影响面被精确限定在 detail 视图**：
   A18 vs A16 在 8 个盲评视口中，**7 个逐像素相同（差 0 px）**，唯一差异在
   `4_detail_1440`，bbox `[214, 275, 951, 727]` = **主栏区域**（`a18_packet_diffs.json`）。
   ⇒ **席 B 对 K 的 D4/D5 扣分全部落在 1024 列表视图**，而该视图与父候选 A16 **逐像素相同**
   ⇒ **这些扣分不是本轮改动的证据**（对应 B08/B12 归入 `inherited-from-parent`）。
2. **所选形态在像素上成立**：detail 视图 band 行上，主栏残余像素
   A18 = `[245,247,248]` = 页面底色（Δ0）、A16 = `[255,255,255]` 白（Δ10）、
   A7 = `[255,255,255]` 白（Δ10）⇒ 「残余并入页面底色」由像素支持
   （`a18_detail_contrast.json`）。
3. **K 侧未处理的候选特有缺陷 = 0 条**（桶 A 为 0）。40 条子主张分六桶穷尽：
   reference-side 17、advisor-misread 16、shared-K-and-M 4、inherited-from-parent 2、
   known-leftover 1、candidate-specific 0。

## 5. 机器校验

`check_ledger_a18.py` 解析**本文件**（不信任何汇总表），并断言：
表内 id 唯一；每个 id 恰落一个桶；每桶声明数 = 成员数；桶内成员必在表内且桶一致；
无 id 跨桶；桶成员总数 = 枚举子主张数；各席子主张数之和 = 同一总数；
每席 K−M 差 = 该席 K_MEAN − M_MEAN；K_MIN ≤ K_MEAN、M_MIN ≤ M_MEAN；席数为 3。
结果写入 `a18_ledger_check.json`。
