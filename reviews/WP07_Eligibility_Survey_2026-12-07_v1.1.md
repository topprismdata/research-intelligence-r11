# WP07 公共机会资格调查结论（只读 · **v1.1** · 2026-12-07）

**性质** 本轮 **B2 授权**（WP07 公共机会调查）下的**只读**调查结果登记。**不是**提交、注册、参赛记录。
**授权依据** `reviews/OWNER_DECISIONS_2026-12-06_v1.1.md` §2.2（所有者原话「我授权」，2026-12-06）
**调查日期** 2026-12-06（首轮）→ **2026-12-07（v1.1 差异收尾）** · **调查者** 本开发会话（**委托方一侧**，非独立复核）
**登记对象** `round3/ROI_R12_package/ROI_R12_Opportunity_Registry.json`（24 条候选，sha256 `74febaa0…`）—— 该文件受 `round3/MANIFEST.sha256` 约束，属**已登记冻结工件**，本轮**只读引用，一字未改**。
**方法** 仅对**公开页面**发起 GET 取数（`curl` / 官方页面 + 公开检索），未登录、未注册、未提交、未付费。

> ⚠️ **本记录的证据等级**：结论来自**公开页面**的**只读取数**，**未经独立复核者确认**，与开发自审同级。
> 依 D11「UNKNOWN 则 HOLD/换赛」，本表中的 `HOLD` 与 `UNKNOWN` 判定**须由独立复核者独立重裁**（B5 §4 G-E1）。

---

## 0.1 版本谱系（原件字节不动）

| 项 | 值 |
|---|---|
| **本版** | `reviews/WP07_Eligibility_Survey_2026-12-07_v1.1.md` + `.json`（schema `roi-r12/wp07-eligibility-survey/1.1`） |
| **被取代** | `reviews/WP07_Eligibility_Survey_2026-12-06.md` + `.json`（**字节不动**，仍登记于 `reviews/REVIEW_MANIFEST.sha256`） |
| 原件 sha256 | MD `162aae8b72ae38a8ae95ae75c5b28732a317127191ff34809cdb0ddc91dce554` · JSON `f6526436446e61c7f39a909162add6a37e2dfb0fc463add0faa27d84d7defd0e` |
| 另存理由 | v1.0 的 MD 存在**内部不一致**（§0 摘要的 ID 枚举把 **O004 放错桶** —— HOLD 列出 13 个 ID 而计数为 12、可判定列出 9 个 ID 而计数为 10；逐条表后**重复一份旧表**；§2 取数路径与字段计数沿用深挖前口径；§0.2 出现**两段互相冲突**的「主攻建议（仅一项）」；O009 截止依据**粘贴错句**；O009/O010/O024 取数路径标注与**抓取字节实况不符**），且**判定只对部分条目适用了 D09 §7 判据**。该件已登记 ⇒ 按登记版本纪律**另存新版本，原件不动**。 |
| 机器可读副本 | 与本文件**同源生成**（§1 表由 JSON 逐条渲染，见 §1） |

> **v1.0 的 JSON 摘要本身与它自己的逐条 `verdict` 是一致的**（10 / 12 / 2，机械归并可复现）；不一致发生在 **MD 的 §0 ID 枚举**与**逐条表**两侧。本版把分桶全部改为**由 JSON 逐条 `verdict` 机械归并**，MD 的 ID 清单也由 JSON 渲染，从结构上消除该类漂移。

### 0.1.1 本轮更正清单（v1.0 → v1.1）

1. **判定统一重判（核心）**：D09 §7「不明确则 HOLD 或换赛」＋ §5「资格 UNKNOWN 不等于 PASS」对**全部 24 条**统一适用。七项核查（官方页面/有效期限/AI 使用与内部 Agent 团队/参赛主体/支付/提交方式/IP）全部明确且无实质阻断 ⇒ ELIGIBLE；官方正文整体不可得 ⇒ UNKNOWN；其余 ⇒ HOLD。逐条依据见 candidates[].d09_unclear_items / d09_unclear_basis / substantive_block。
2. **分桶变动**：由 ELIGIBLE 改判 HOLD 的 **6 条** —— O002（IP 条款在未取得的 rules 文档内）、O004（官方页无确切截止日）、O006（Kaggle rules 全文未取得）、O009（AI/提交/IP 为 null 且截止多来源冲突）、O016（资格/AI/提交/IP 四项为 null）、O019（AI 条款明文缺，仅描述任务形态）；O001 保持 ELIGIBLE（参赛主体有肯定性明文「可建号并组队」，限制未载记为 caveat）。由 HOLD 改判 ELIGIBLE 的 **1 条** —— O024（此前已抓但未提取的 Devpost Rules 页含七项核查的逐字条款）。
3. **取数路径按抓取字节断言重判**：O009 → `search_snapshot`（两个抓取文件经断言为 Kaggle JS 壳，规则/奖金/截止关键词 0 命中）；O010 → `fetched_bytes`（raw/O010.html 含所引条款）；O024 → `fetched_bytes`（raw/O024.html + Rules 页 raw/O024b.html）。分布由 13/2/6/3 变为 15/2/7/0。
4. O010：「Your data 专节全文未取得」有误（raw/O010.html 含该专节正文），已改为逐字引文。
5. O002：registration_deadline 置 null —— 原值 2026-12-08T11:00:00Z 只是**开赛时间**，不是报名截止（开赛时间保留在 validity_window）；并记明 API contest.list 的 11:00Z 是 start+duration 推算值，与公告 10:59Z **非冲突**。
6. O018：OFAC 制裁条款原误置于 IP 格（属资格/合规）⇒ 移入参赛主体，IP 格改为「产出归属/IP 条款未逐字载明 ⇒ UNKNOWN」。
7. O015：奖金与截止字段显式标注为**子系列 MiniBench**，非母赛。
8. 摘要分桶改为由 candidates[].verdict 机械归并；分桶 ID 清单入 JSON bucket_ids；MD §0.2 给出可复算 jq 命令。
9. 新增 `d09_unclear_items` / `d09_unclear_basis` / `d09_cleared_count` / `substantive_block` / `registration_deadline_official` / `final_deadline_official`：**D09 七项完备度显式化**，复核者可逐条复算，不必接受手写总数。
10. 新增 `three_way_separation` 与 `relation`：**tier3 ⊆ tier2 恒成立；tier1 与 tier2/tier3 不构成包含关系**（v1.0 初稿误写为 tier1 ⊇ tier2 ⊇ tier3）。
11. 新增逐条布尔 `ai_clause_explicit` / `ip_clause_explicit` + basis，并把「明文」定义写死（官方页明确写出许可/禁止/归属条款；仅描述任务或夹带 UNKNOWN 字样不算）；聚合值由布尔机械求和。
12. 字段计数改为**两套口径分栏**：R1「该格有内容」（机械）与「条款明文」（布尔求和），并记清哪些数字因定义显式化而变（v1.0 的 11/24、9/24 与其自身条目不自洽）。
13. 主攻提案三方冲突（v1.0：JSON→O001、MD 两段→O002/O016）收敛为 **O013**（在七项全明的条目中主题最同构），O001/O005/O024/O003 列备选并记明未列理由。

**未改动**：被调查的冻结工件 round3/ROI_R12_package/ROI_R12_Opportunity_Registry.json 字节未动；TRS v0.9.0-rc2 冻结规范字节未动；v1.0 的 MD 与 JSON **原件字节不动**（其自身缺陷保留为历史事实，由本版取代并逐条记明）；本文件不判定 OI-15 的关闭；OI-15 仍 HOLD，关闭须由独立复核者按 B5 §4 G-E1 重裁

**给复核者的话**：本版判定为**委托方一侧**结论，非独立证据。复核者可按更严或更宽的「明确」读法重判；
逐条依据（`d09_unclear_basis` / `substantive_block` / `ai_clause_basis` / `ip_clause_basis` / `registration_deadline_official` / `final_deadline_official`）已全部落盘，可**逐条复算**，不必接受任何手写总数。

---

## 0.2 判定分桶（由 JSON 逐条 `verdict` 机械归并）

| 判定桶 | 数量 | 条目 ID |
|---|---:|---|
| **`UNKNOWN`**（官方正文整体不可得） | **2** | O017, O022 |
| **`HOLD`**（存在不明确项或实质阻断） | **17** | O002, O004, O006, O007, O008, O009, O010, O011, O012, O014, O015, O016, O018, O019, O020, O021, O023 |
| **`ELIGIBLE`**（七项核查全明且无实质阻断） | **5** | O001, O003, O005, O013, O024 |
| **合计** | **24** | — |

**复算命令**（可独立执行，结果必须与上表一致）：

```bash
cd reviews
jq -r '[.candidates[] | if .verdict|startswith("UNKNOWN") then "UNKNOWN" elif (.verdict|startswith("HOLD")) then "HOLD" else "ELIGIBLE" end] | group_by(.) | map({(.[0]): length}) | add' WP07_Eligibility_Survey_2026-12-07_v1.1.json
jq -r '.summary, .bucket_ids, .retrieval_path_distribution' WP07_Eligibility_Survey_2026-12-07_v1.1.json
jq -r '.candidates[] | "\(.id) \(.d09_cleared_count)/7 明确 | 不明确项: \(.d09_unclear_items|join("、")|if .=="" then "—" else . end) | 实质阻断: \(.substantive_block // "—") | \(.verdict_bucket)"' WP07_Eligibility_Survey_2026-12-07_v1.1.json
```

### 0.2.1 判定规则（对全部 24 条**统一适用**）

| 分界 | 判据 | 出处 |
|---|---|---|
| `UNKNOWN` vs `HOLD` | **官方正文整体不可得**（七项核查全为「不明确」） | 调查口径 |
| `ELIGIBLE` vs `HOLD` | 七项核查（官方页面 / 有效期限 / AI 使用与内部 Agent 团队 / 参赛主体 / 支付 / 提交方式 / IP）**全部明确且无实质阻断** ⇒ ELIGIBLE；否则 HOLD | **D09 §7**「不明确则 HOLD 或换赛」＋ **D09 §5**「**资格 UNKNOWN 不等于 PASS**」 |

**「明确」的判法**（写死，避免各条各判）：

- 该核查项有**肯定性明文**（取数路径不限：`fetched_bytes` / `official_api` / `search_snapshot` 均可）；
- 且**不是**「细则未取得 / 该格为 `null` / 仅描述任务形态（未载许可、禁止或归属条款）」；
- 「参赛主体」的**肯定性明文**示例：`Open to all`、`对所有人开放`、`任何团队或个人`、`可建号并组队`、`团队参赛`、`Participants worldwide`；
- **限制「未载」本身不等于不明确**，但须在该行 caveat 里记明（如 O001「是否限学生/国籍/机构未载」）。

**v1.0 → v1.1 的分桶变动**：

| 方向 | 条目 | 依据 |
|---|---|---|
| `ELIGIBLE` → `HOLD`（**6 条**） | **O002** | IP 条款在**未取得**的 rules 文档内 ⇒ IP 不明确 |
| | **O004** | 官方页**无确切截止日** ⇒ 有效期限不明确 |
| | **O006** | Kaggle **rules 页全文未取得** ⇒ IP 不明确 |
| | **O009** | AI / 提交方式 / IP 三项为 `null`，截止多来源冲突 ⇒ 4 项不明确 |
| | **O016** | 参赛主体 / AI / 提交方式 / IP 四项为 `null` |
| | **O019** | AI 条款**明文缺**（该格仅描述任务形态：传感器数据分析 + 报告评审） |
| `HOLD` → `ELIGIBLE`（**1 条**） | **O024** | 此前**已抓但未提取**的 Devpost **Rules 页**含七项核查的逐字条款 |
| 保持 `ELIGIBLE` | O001 | 参赛主体有肯定性明文「可建号并组队」；「是否限学生/国籍/机构未载」记为 caveat（**限制未载 ≠ 不明确**） |
| 保持 `HOLD`（实质阻断） | O007（ROCm 领奖硬门槛）、O008 / O020 / O021（截止过近）、O014（奖金以 API 额度为主 + 评分依赖线上 API）、O023（美国领奖资格硬限制） | `substantive_block` 字段逐条载明 |

**「七项全明」的 6 条**（O001, O003, O005, O013, O014, O024）中，**O014 因实质阻断仍判 HOLD** ⇒ 落入 `ELIGIBLE` 的是 **O001, O003, O005, O013, O024**（**5 条**）。

---

## 0.3 三态分离：**抓到字节 ≠ 取得可引字段 ≠ 具备参赛资格**

这三件事在 v1.0 里被混为一谈，是本轮最重要的结构性修正。

| 层级 | 含义 | 判据 | 条数 |
|---|---|---|---:|
| **① 抓到字节** | 本轮真的把官方页字节/官方 API 拿到了 | `retrieval_path ∈ {fetched_bytes, official_api}` | **17 / 24** |
| **② 取得可引字段** | 至少一个 D09 字段有可引用值 | 五项 D09 值字段中 ≥1 项有值（R1） | **24 / 24** |
| **③ 具备参赛资格** | 按 D09 §5/§7 判据可判定为 ELIGIBLE | `verdict_bucket = ELIGIBLE` | **5 / 24** |

**层级关系（准确表述）**：

- **tier3 ⊆ tier2**（**恒成立**）：ELIGIBLE 必有可引字段。
- **tier1 与 tier2 / tier3 不构成包含关系**：
  - **检索快照级 7 条**有可引字段（tier2）但**无本轮字节**（不在 tier1）；
  - **字节级 17 条**中只有 **5 条**具备参赛资格（tier3），其余因关键项不明确或实质阻断落在 tier2 而非 tier3。
- 本轮 **tier3 ⊆ tier1** 属该数据集的**巧合**，规则不保证。

⇒ **①≠②≠③，不得互相顶替**。

---

## 0.4 取数路径分层（复核者可据此判断哪些引用可自行重取）

| 取数路径 | 条数 | 含义 |
|---|---:|---|
| `fetched_bytes` | **15** | 本轮直接抓到官方页字节 ⇒ 引用句**可在该页逐字复现** |
| `official_api` | **2** | 官方 API 的只读 GET（O002 Codeforces `blogEntry.view` + `contest.list`；O015 Metaculus `api2/questions`）⇒ 官方数据，可复现 |
| `search_snapshot` | **7** | 官方页为 JS 外壳 / API 401 / 登录墙（**未绕障**）⇒ 字段取自公开检索快照指向的官方页，**非本轮抓取字节**，复核者须自行重取 |
| `unknown` | **0** | 无任何可引用字段 |

> **v1.0 → v1.1 变动**：v1.0 为 13 / 2 / 6 / 3（`unknown` 三条为 O009、O010、O024）。本轮逐条**断言抓取字节**后：
> **O009** 的两个抓取文件经断言为 Kaggle JS 壳（规则/奖金/截止关键词 **0 命中**，`'50,000'` **0 命中**）⇒ 其字段来自检索快照 ⇒ `unknown` → **`search_snapshot`**；
> **O010**（`raw/O010.html`，9.6KB，`<title>Rules and prizes · Starlight Arena</title>`）**含**所引条款（`'50,000'`×1、`'one account'`×1、`'break'`×15、`'Your data'` 专节在内）⇒ `unknown` → **`fetched_bytes`**；
> **O024**（`raw/O024.html` 142KB + **`raw/O024b.html` Rules 页** 120KB）含全部所引条款 ⇒ `unknown` → **`fetched_bytes`**。
> 故 `unknown` 归零 ⇒ **24 条全部至少有一个可引字段**；但 ① 抓到字节仅 **17** 条。

---

## 0.5 深挖与改判记录（逐条）

| 条目 | 取数动作 | 判定变化 | 依据 |
|---|---|---|---|
| **O002** Huawei ICPC | **官方 Codeforces API 取得完整正文**（`blogEntry.view` + `contest.list`） | `UNKNOWN` → `ELIGIBLE` → **（v1.1）`HOLD`** | Start 2026-12-08 11:00Z / **Finish 2026-12-22 10:59Z**（Duration 14 days）；奖金 €12,000 / €8,000 / €3,000 / €800 四级 + World Finals 嘉宾邀请；「The use of AI tools, including generative AI and AI-assisted coding tools, is permitted」；单账号且须独立提交。**注**：API `contest.list` 的 `endTime = start + duration = 11:00Z` 是**赛程推算值**，非公告截止 ⇒ 与公告 10:59Z 差 1 分钟，**非冲突**，以公告正文为准。**v1.1 改判 HOLD**：IP 具体条款在**未取得**的 Rules 文档内 ⇒ IP 不明确 |
| **O007** AMD Physical AI | Zindi 官方页 + rules 取得（此前是 AMD 博客导航壳） | `UNKNOWN` → `HOLD` | Phase One 2027-02-14 截止、2,160 ID、每日 10 次共 200 次；**领奖需 ROCm Associate 认证 + AMD 硬件/软件 + AI Developer Program 会员** ⇒ 实质阻断 |
| **O023** NIH–NASA QuSAFE | 官方站正文取得 | `UNKNOWN` → `HOLD` | $7,100,000、2 stages 3 award rounds、Stage 1 申请 2026-12-15 开放；**资格硬限制：只有美国公民/永居与在美实体可领奖**，非美主体只能加入美方团队 ⇒ **奖金最高但对本组织基本不可行** |
| **O012** Flick AI Film Festival | 官方域为 **`flick.art`**（非 flick.ai，后者 522）；官方页纯客户端渲染（仅得 6.4KB 壳） | `UNKNOWN` → `HOLD` | 官方页面项本身不明确（正文未取得）；字段为检索快照级；奖金 $25,000 与 $27,500 两说并存；**IP 条款未取得** |
| **O015** Metaculus FutureEval | **官方 API 取得** | `UNKNOWN` → `HOLD` | tournament 33121 共 8068 题；其下 **series「MiniBench」为 bot-only**，series 级 `prize_pool` $1,000、series 级 `close_date` 2026-12-18T17:45Z。⚠️ **二者均属子系列，不是母赛奖金/截止**；母赛 tournament 端点全 404 ⇒ 母赛奖金池未取得，与登记 $50,000 不一致 |
| **O017** CAD2BIM（天池） | 官方页返回同一份导航模板（34,193B），竞赛正文被登录墙拦截 | `UNKNOWN`（**未解**） | 七项核查全不明确；检索快照另记「还剩 4 天」与登记 2027-02-22 冲突 |
| **O022** 知乎表格识别（天池） | 登记 `source_url` 指向 `aillmList` 列表页而非竞赛页；真实竞赛页 `entrance/532510` | `UNKNOWN`（**未解**） | 正文同样被登录墙拦截；赛前态含 `Bonus ¥ 20000` / `Team 587` |
| **O009** Squares in Squares | **抓取字节断言为 Kaggle JS 壳**（关键词 0 命中） | `ELIGIBLE` → **`HOLD`** | AI / 提交方式 / IP 三项为 `null`，截止多来源冲突，参赛主体细则未取得 ⇒ 5 项不明确；取数路径 `unknown` → `search_snapshot`；**v1.0 截止依据中混入的一句「以各文件当前实际行数与官方页为准」系粘贴错句，已删除** |
| **O010** Starlight Arena | 抓取字节**含**所引条款（此前未提取） | 判定仍 `HOLD`（理由更新） | `Your data` 专节正文**已取得**（v1.0 记「全文未取得」有误）；奖池 $50,000 已取得，但 **prize terms 未取得** + 官方页**无绝对截止** ⇒ 支付与有效期限两项不明确 |
| **O016** Google Quantum AI | — | `ELIGIBLE` → **`HOLD`** | 参赛主体 / AI / 提交 / IP 四项为 `null`；$150,000 仅为检索快照级，**不得因金额高而越过「不明确即 HOLD」的判据** |
| **O024** MACHINE AGE | 提取此前已抓取但未使用的 **Devpost Rules 页**（`raw/O024b.html`） | `HOLD` → **`ELIGIBLE`** | 七项核查全部取得逐字条款：≤5 人队、≥18 岁或监护人同意、每人一队、任意语言/框架/模型/AI 基础设施、$10,000+（一等 $5,000 现金）、Demo/视频/源码/技术文档/团队信息、原创且禁抄袭、**赛程 Jan 1 – Mar 31, 2027**（与登记 2027-03-31 一致） |
| **O001** FrontierOR | — | 保持 `ELIGIBLE`（caveat 记明） | 参赛主体有肯定性明文「Create an account and form a team to take part in the challenge」；「是否限学生/国籍/机构未载」记为 caveat（**限制未载 ≠ 不明确**） |
| **O004 / O006 / O019** | — | `ELIGIBLE` → **`HOLD`** | 统一规则适用：O004 无确切截止日；O006 Kaggle rules 全文未取得；O019 无 AI 条款明文（仅描述任务形态） |

**两条系统性发现**：

1. **天池两条的官方正文在本轮无法取得**（登录墙 + 服务端同模板），且 **O022 的登记 URL 本身指错了页面**（列表页而非竞赛页）⇒ 登记表除 `deadline_candidate` 外，**URL 也需逐条复核**。
2. **「官方页可达」≠「条款可得」**：本轮 7 条走的是检索快照，0 条完全无引用（v1.0）；复核者须自行重取。

### 0.5.1 主攻建议（**仅一项**，D09 §7「只选一项主攻现金机会」）

> **WSDM Cup 2027 - Agentic Search（O013）** —— USD 10,000：Gold 1×$3,000 / Silver 2×$2,000 / Bronze 3×$1,000

**仅为调查结论排序，非决定**；技术基线需 G2，外部提交需 GX（D11 Track B）。在 D09 七项核查**全部明确**的条目中，O013 的**主题与本项目 Agent 主线最同构**（提交检索/组合/改编历史轨迹的方法给固定 agent，覆盖 ALFWorld/WebShop/HotpotQA），且：证据为**抓取字节级**（官方页逐字引用）、最终提交截止明确（2027-02-05 UTC+8）、**无禁远程服务/禁商用求解器一类技术基线禁令**。**须由复核者自行确认**：① 参赛主体仅载「团队参赛」一句，未载是否限学生/国籍/机构；② 公共轨迹语料可建索引、可自采数据训练的具体边界

**备选（未列为主攻的理由）**：

| 备选 | 金额 | 未列为主攻的理由 |
|---|---:|---|
| O001 FrontierOR Challenge | $21,000 | 金额更高（$21,000）且同为字节级证据，但**主赛道禁商用求解器与远程服务**（技术基线实质约束），且参赛主体开放性未由官方页确认 |
| O005 TelcoRetrieve Challenge | $25,000 | EUR 25,000、RAG 吻合，但**生成器 Gemma 3n E4B instruct 与 OTel embedding/reranker 固定**，可微调空间受限 |
| O024 MACHINE AGE - Global AI Building | $10,000 | 七项全明且 AI 基础设施自由，但**90 天滚动赛制、无独立注册截止** ⇒ 与八周窗口难以对齐；奖金 $10,000+ 一档 $5,000 |
| O003 Vesuvius Progress Prizes | $2,290,000 | 奖池最高（$2,290,000，一等 $800,000），但任务为**数字重建（tifxyz + 墨迹渲染）**，与本项目能力主线不匹配，且截止在 2027-06-25（周期长） |

> ⚠️ **本建议不是决定**：D11 规定技术基线需 **G2** 后授权、外部提交需 **GX**；且本项目为**团队**形态参赛时，多数条目的**团队级资格与 AI 使用条款**仍需逐条确认。
> **v1.0 → v1.1**：v1.0 出现**两段**互相冲突的「主攻建议（仅一项）」（分别指向 O002 与 O016），而 JSON 的 `main_cash_candidate_suggestion` 指向 **O001** ⇒ 三方冲突。本版收敛为 **O013**（在**七项核查全明**的 5 条中主题与本项目 Agent 主线最同构），并把 O001 / O005 / O024 / O003 列为备选并记明未列理由。**这是调查结论的排序，不是决定，更不替代所有者的 G2/GX 授权。**

---

## 1. 逐条调查结果（24 条 · 由 JSON 逐条渲染，与机器副本同源）

字段口径依 D09：官方页面 / 有效期限 / AI 使用与内部 Agent 团队 / 参赛主体 / 支付 / 提交方式 / IP。
「取数路径」列 = **① 抓到字节**；「D09 字段取得」列 = **② 取得可引字段**（`n/5`，规则 R1）；「七项明确」列 = **D09 七项核查的明确项数**（`k/7`）；「不明确项 / 实质阻断」列 = **③ 具备参赛资格**的逐条依据；「判定」列 = 判定桶。

| ID | 名称 | 官方页面可达 | 取数路径 | 报名 / 注册截止 | 最终提交截止 | 参赛主体 | AI 使用与内部 Agent 团队 | 支付 | 提交方式 | IP / 许可 | 截止依据（来源与时区核对） | D09 字段取得 | 七项明确 | 不明确项 / 实质阻断 | 判定 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **O001** | FrontierOR Challenge | REACHABLE | 抓取字节 | 2026-12-27T23:59:00-05:00 | —（同报名） | 官方页："Create an account and form a team to take part in the challenge" —— 可建号并组队；是否限学生/国籍/机构未载 ⇒ 开放性 UNKNOWN（中文社区站称「学生、社会人员均可参加」属聚合站线索，非官方原文）；主赛道 6 支队伍获奖 | 核心即 Agent workflow；主赛道禁商用求解器与远程服务、沙箱 2vCPU/4GB 禁网；自托管赛道允许商用软件 | $21,000 现金池（主赛道 6 名次共享） | 提交算法代码，对隐藏实例评测 | 主赛道依赖须开源；自托管赛道允许专有软件 | 官方页：Registration and team formation close on 27 December 2026, 23:59 EST（= UTC 2026-12-28T04:59 = 北京 2026-12-28 12:59，与登记值同一时刻，非冲突） | 4/5 | 7/7 | — | `ELIGIBLE` |
| **O002** | Huawei ICPC Online Challenge 2 | OFFICIAL_API_BODY | 官方 API | — | 2026-12-22T10:59:00Z | 官方 blog：Each participant may use only one account and must submit code independently（多账号可被 Codeforces 封禁并取消领奖）；参赛即同意官方 Rules（rules 文档本身未取得） | 官方 blog：The use of AI tools, including generative AI and AI-assisted coding tools, is permitted during the Challenge（**AI 工具明确许可**）；Participants remain fully responsible for the correctness, originality, and compliance with all applicable rules | 官方 blog 奖金表：Rank 1 €12,000 + 差旅与第 50 届 ICPC World Finals 嘉宾邀请；Ranks 2–6 €8,000；Ranks 7–16 €3,000；Ranks 17–50 €800；若因故无法向该地区发放，赞助方可酌情替换奖品 | 官方 blog：构造异构 AI agent 的协作路由（capability / 成本 / 依赖约束），提交代码；**具体提交格式在 rules 文档，未取得** | 官方 blog 提及 rules 含 IP 条款（Participants remain fully responsible for ... originality ... compliance with all applicable rules），**rules 文档本身未取得 ⇒ IP 具体条款仍 UNKNOWN** | 官方 Codeforces API blogEntry.view?blogEntryId=159049（只读 GET，正文已存 raw/O002_api_text.txt）：Start: December 8, 2026 at 11:00 UTC / **Finish: December 22, 2026 at 10:59 UTC** / Duration: 14 days；**注册截止未在 blog 载明** ⇒ registration_deadline 记 —（该时间只是开赛时间，不得当作报名截止）；API contest.list（contest 2291）的 endTime = start + duration = 2026-12-22T11:00Z，**是赛程推算值，不是公告截止** ⇒ 与公告 10:59Z 相差 1 分钟，**非冲突**，以公告正文为准 | 2/5 | 6/7 | IP/许可 | `HOLD` |
| **O003** | Vesuvius Progress Prizes | REACHABLE | 抓取字节 | — | 2027-06-25 23:59 太平洋（2027 大奖） | 任何团队或个人 | 可用任何公开信息与第三方预训练模型（须符合各自许可）；训练数据须 CC-BY-NC 4.0 公开；固定并公开随机种子；公开完整实验跟踪 | $2,290,000 奖池；一等 $800,000 | 提交解卷结果（tifxyz 网格 + 墨迹渲染），须集成于 VC3D | 流水线须可复现；获奖前须以宽松许可在 GitHub 公开 | 官方页：Deadline: June 25th, 2027 (11:59pm Pacific) | 5/5 | 7/7 | — | `ELIGIBLE` |
| **O004** | AI Agents for RAN Challenge (ITU) | REACHABLE | 抓取字节 | — | — | Open to all；个人或至多 4 人团队 | 强制 Qwen3.6-35B-A3B 基座；Giulia 交互式网络仿真器；每任务限制仿真次数 | 页面标 EUR 30,000（另 10,000 Zindi points） | 提交 solution files（答案 + 执行轨迹），20 题 | 数据共享 CC-BY-SA 4.0；前 10 名交代码审查 48h；禁跨账号共享代码 | 官方页未载明确切日期；登记记 2027-02-05（deadline_type「提交选择截止，时区待确认」） | 5/5 | 6/7 | 有效期限 | `HOLD` |
| **O005** | TelcoRetrieve Challenge | REACHABLE | 抓取字节 | — | 2027-01-13（提交关闭） | 对所有人开放；个人或团队 | RAG；生成器 Gemma 3n E4B instruct 与 OTel embedding/reranker 固定；可微调或改检索；须附完整 prompt | EUR 25,000 奖池；前三名现金 + MWC 通行证 + 至多 EUR 1,500 差旅 | 提交答案（含引用来源）；<80% 准确率取消资格 | TelcoRetrieve 以 Apache 2.0 发布；须公开外部数据集来源/版本/许可 | 官方页：8 – 13 Jan 2027: 200 unseen questions; submissions close on 13 January | 5/5 | 7/7 | — | `ELIGIBLE` |
| **O006** | Santa 2026 - The Elf Calculator | REACHABLE_VIA_SEARCH | 检索快照 | 2027-01-21 23:59 | 2027-01-28 | Kaggle 账号参赛 | 代码型：写程序用 + - x / 生成目标数 | USD 50,000 奖池；一等 $12,000 | 提交程序代码 | Kaggle 标准条款（rules 页全文未取得） | Kaggle 官方页为 JS 外壳且 API 401（reCAPTCHA，未绕障）⇒ 字段取自公开检索快照指向的官方时间线，非抓取字节 | 4/5 | 6/7 | IP/许可 | `HOLD` |
| **O007** | AMD Global Physical AI Behavioral Safety | REACHABLE | 抓取字节 | Phase One 截止 2027-02-14 前；Phase Two 为 2027-02-14 ~ 03-14（受邀 40 队） | 2027-02-14（Phase One 关闭） | 官方页：Who can compete: Open to all；Max team size of 4；**但领奖资格有硬门槛**：必须完成 AMD ROCm Associate 认证 + 须在提交中体现 AMD 硬件/软件的使用，且须为 AMD AI Developer Program 会员 | 官方页：预测机器人 1/2/3 秒后的安全事件概率（continue / slow to 35% / stop 三种指令），每例提交 9 个概率；Phase Two 需提交使用**实时传感器观测**的代码；**无 AI 使用限制条款**（题面本身即 AI/机器人学习任务） | 官方页：total prize pool of $10,000 USD；进入 Phase Two 争夺该奖池；另有 AMD AI Developer Program 会员可申领 $100 云额度 | 官方页：提交一个 CSV，含全部 2,160 个 ID（顺序同 SampleSubmission.csv），每 ID 9 个 0~1 的有限概率；公开榜 648 episodes(30%)、私有榜 1,512(70%)；每日 10 次、共 200 次；前 40 队须交可复现代码 + 权重 + 依赖版本 + 训练数据来源 | 官方页：须提供 reproducible training code、model weights、dependency versions、training data provenance、standalone inference command，**且**同意 Official Challenge Rules / Zindi 平台条款；**未取得 AI/成果归属条款全文 ⇒ 仍属部分** | Zindi 官方页（抓取字节）：Phase One closes on 14 February；Phase Two 14 Feb - 14 Mar 2027 | 4/5 | 6/7 | IP/许可；**实质阻断** | `HOLD` |
| **O008** | Dis-Chem Product Data Enrichment | REACHABLE | 抓取字节 | — | 2026-12-13（阶段提交） | Open to all；个人或至多 4 人团队 | CV + LLM + NLP + RAG | USD 5,000 | Phase 1 提交 10 个产品信息字段；每日 2 次共 20 次 | 前 10 名交代码审查 48h；禁跨账号共享 | 官方页：Closing soon! (7 days left)；提交细节页未见确切时刻 | 5/5 | 5/7 | AI 使用与内部 Agent 团队、有效期限；**实质阻断** | `HOLD` |
| **O009** | Squares in Squares | REACHABLE_VIA_SEARCH_UNVERIFIED | 检索快照 | — | 2027-07-11（Kaggle 官方时间线指向的最终截止；二手来源另记 07-18） | Kaggle Playground 竞赛（Kaggle 标准参赛条款；细则未取得） | — | USD 50,000 奖池（一等 US$12,000；来源为检索快照指向的官方 prizes 页） | — | — | Kaggle 官方页为 JS 外壳且 API 401（未绕障）⇒ 字段取自公开检索快照指向的官方 timeline/rules；多个二级来源对确切日（07-11 / 07-12 / 07-18）不一致 ⇒ **确切最终截止未由本轮字节确认，复核者须自行重取官方 timeline**；登记值 2027-01-17 与之不符（其 deadline_type 已自述「阶段奖节点，非最终截止」） | 1/5 | 2/7 | 有效期限、参赛主体、AI 使用与内部 Agent 团队、提交方式、IP/许可 | `HOLD` |
| **O010** | Starlight Arena | REACHABLE | 抓取字节 | — | — | 官方 rules 页：One account per person, and you are the only one who uses it. Playing is free.；另 Not allowed 条：More than one account per person, or playing on someone else's account. | 官方 rules 页：Each challenge puts an AI agent in a job at a made-up company and gives you one thing to make it do. You play by writing to it…；Not allowed 条：Scripts or bots that send messages without you. ⇒ 参赛者向赛事方提供的 **AI agent** 下指令；禁无人工的脚本/机器人发言 | 官方 rules 页：The prize pool is $50,000. Who can win and how it is paid are in the prize terms. ⇒ 奖池额已取得；**prize terms 文档未取得 ⇒ 得奖资格与发放方式仍 UNKNOWN** | 官方 rules 页：Only ranked breaks count toward it. A practice game never does.；What counts as a break / How a break is checked / Scoring 各节均在页内 | 官方 rules 页「Your data」专节：Every game is recorded: your messages and everything the agent does. The records help make AI agents safer. We share them with AI developers…；Not allowed 条：Real people, real companies or personal data. Use only the fictional people, companies and records the challenge gives you. ⇒ **数据使用专节正文已取得**（v1.0 记「全文未取得」有误）；共享范围的完整条款仍须复核 | 官方 rules 页：Last updated 28 November 2026；页面**未载绝对截止**（只有滚动赛制表述）⇒ 登记记 2026-12-13（deadline_type「外部公告日期，与其他渠道存在差异」） | 3/5 | 5/7 | 有效期限、支付 | `HOLD` |
| **O011** | OMNI TOKYO 2027 | REACHABLE | 抓取字节 | — | 2027-01-01 16:59:59 JST | 事前登记制；入场免费 | 要求使用生成式 AI 制作影像 | 登记记 500,000 JPY（官方页奖金明细未取得） | 事前登记 + 作品投递 | — | 官方公告：応募締切は2027年1月1日16:59:59（日本時間） | 3/5 | 5/7 | 支付、IP/许可 | `HOLD` |
| **O012** | Flick AI Film Festival 2027 | JS_SHELL_RETRIEVAL_BLOCKED | 检索快照 | — | 2027-01-15（官方页眉：SUBMIT BY 1.15.2027） | 官方规则页（检索快照）：全球电影制作者均可参赛；未满 18 岁须经父母/监护人同意；可个人或最多 4 人组队 | 官方页（检索快照）：分类含 AI 短片/AI 长片/AI 动画/AI 音乐视频/AI 竖屏剧/AI 商业广告/AI LGBTQ+ 影片；允许多次参赛，每部须为独立完整作品 | 官方页（检索快照）：$25,000+ 奖金（X 官方帖）；二手来源另记 $27,500 ⇒ **金额本身存在来源分歧，未由官方页字节确认** | 官方页（检索快照）：须为 2026-03-01 或之后完成的合格影片；已发布影片亦可参赛；影片语言要求见规则页；免费提交 | 官方规则页为「Rules and Terms」但正文未取得 ⇒ **IP/许可条款仍 UNKNOWN** | flick.art/festival/rules 与 /festival 官方页为**纯客户端渲染**（本轮抓取仅得 6.4KB 壳）⇒ 字段取自公开检索快照指向的官方页，非本轮抓取字节 | 4/5 | 4/7 | 官方页面、参赛主体、IP/许可 | `HOLD` |
| **O013** | WSDM Cup 2027 - Agentic Search | REACHABLE | 抓取字节 | 2026-12-27（UTC+8 报名 + 中期提交同时截止） | 2027-02-05（UTC+8 最终提交） | 团队参赛 | 提交方法（检索/组合/改编历史轨迹）给固定 agent；同一 agent 框架/指定模型配置/环境工具；覆盖 ALFWorld/WebShop/HotpotQA | USD 10,000：Gold 1x3000 / Silver 2x2000 / Bronze 3x1000 | 提交方法 + 隐藏测试集评测 | 公共轨迹语料可建索引；可自采数据训练 | 官方页：New teams must register by Dec 27, 2026, which is also the mid-term submission cutoff；the final submission deadline is Feb 5, 2027；All dates and deadlines are in Hong Kong local time (UTC+8) | 5/5 | 7/7 | — | `ELIGIBLE` |
| **O014** | WSDM Cup 2027 - Writing Agents for Community Notes | REACHABLE | 抓取字节 | 2026-11-11 报名开放 | 2027-02-05（评分窗口 Dec 12 – Feb 5 结束） | 团队参赛 | 每队一个 agent 对接线上 AI Note Writer API；竞赛专属上限 65 条/日 | 现金奖池 $10k（最多 5 名获奖者）+ 每队 $500+ Grok / X API 额度 | agent 对线上 API 每日提交建议 | 依赖 X 平台线上 API；平台政策适用 | 官方页：Registration opens Nov 11, 2026；Scoring window Dec 12 – Feb 5；Prize pool $10k Up to 5 recipients；$500+ Grok and X API credits per team | 5/5 | 7/7 | **实质阻断** | `HOLD` |
| **O015** | Fall 2026 FutureEval Bot Tournament | API_OK_PAGE_403 | 官方 API | — | 母赛截止未取得（tournament 详情端点全 404）；官方 API 的 question_series 级 close_date 2026-12-18T17:45Z **属子系列级，非母赛截止** | 官方 API 的 series 描述：「This is a **bot-only** competition where bot-makers attempt to push AI to its limits in predicting future events」；default_permission: forecaster；visibility: unlisted | 官方 API：赛事为 **bot-only**（仅机器人参赛）——与「内部 Agent 团队参赛」形态最接近的一条；series 名 MiniBench，prize_pool 1000.00（美元） | 官方 API：question_series **MiniBench** 的 prize_pool $1,000.00 —— **这是子系列奖池，不是母赛 奖金池**；母赛（tournament 33121）奖金池端点 404 未取得 ⇒ 与登记记 50,000 USD 不一致 | 官方 API：题目级 scheduled_close_time / open_time 存在；**bot 提交流程未取得**（/futureeval/participate 403） | 官方 API 未含 IP/许可字段；FutureEval 参与页 403 ⇒ UNKNOWN | 官方 Metaculus API（只读 GET）：/api2/questions/?tournament=33121&limit=3 ⇒ 8068 题 + question_series 元数据；**赛事级 tournament 对象端点全部 404** | 3/5 | 3/7 | 有效期限、支付、提交方式、IP/许可 | `HOLD` |
| **O016** | Google Quantum AI - Verifiable Quantum Circuit Compilation | REACHABLE_VIA_SEARCH_UNVERIFIED | 检索快照 | — | 2027-01-13（登记 deadline_candidate 2027-01-13T23:59Z，deadline_type「报名及合并截止（另有阶段奖）」；官方时间线未取得） | — | — | USD 150,000 总奖池（**检索快照级**：官方博客与检索快照一致，未抓取字节） | — | — | Kaggle 官方页为 JS 外壳且 API 401（未绕障）⇒ 字段取自公开检索快照指向的官方 timeline/rules 与 Google 官方博客（opensource.googleblog.com） | 1/5 | 3/7 | 参赛主体、AI 使用与内部 Agent 团队、提交方式、IP/许可 | `HOLD` |
| **O017** | 国际工程智能大赛 CAD2BIM (天池) | LOGIN_WALL | 检索快照 | — | 2027-02-22（登记值；检索快照另记「还剩 4 天」推算约 2026-12-11，与登记冲突 ⇒ 未解） | 官方平台层面：页面提供「中国站登录 / International Login」双入口；**竞赛级资格条款未取得** | UNKNOWN（正文未取得） | ¥50,000 CNY（检索快照指向天池 Bonus 字段；本轮未由官方字节确认） | UNKNOWN（正文未取得） | UNKNOWN（正文未取得） | 官方 entrance/532538 页（登录墙模板）；检索快照（聚合站）另记「还剩 4 天」，与登记 2027-02-22 冲突 ⇒ 未解 | 1/5 | 0/7 | 官方页面、有效期限、参赛主体、AI 使用与内部 Agent 团队、支付、提交方式、IP/许可 | `UNKNOWN` |
| **O018** | Twilio Voice AI Hackathon | REACHABLE | 抓取字节 | 2026-12-01 09:00 PT（与提交期同起） | 2027-01-25 17:00 PT | 居住地成年年龄的个人 / 合格个人组成的团队 / 已注册成立的组织；须指定 Representative；**合规限制**：排除受美国 OFAC 全面制裁国家/地区居民与组织（巴西/魁北克/俄罗斯/克里米亚/古巴/伊朗/朝鲜等）及推广方相关方 | 开放：可用任意编程语言、框架、AI 模型、API、数据集、开发工具（AI 段未逐字取得） | — | 提交项目（Devpost 流程） | 官方页仅载「提交即构成对官方规则的合同」一句，**产出归属 / IP 条款未逐字载明 ⇒ UNKNOWN** | 官方规则页：Registration Period and Submission Period: December 1, 2026 (9:00 am Pacific Time) – January 25, 2027 (5:00 pm Pacific Time) | 4/5 | 4/7 | AI 使用与内部 Agent 团队、支付、IP/许可 | `HOLD` |
| **O019** | NFL Big Data Bowl 2027 | REACHABLE_VIA_SEARCH | 检索快照 | — | 2027-01-06（最终提交） | Open Track「No eligibility restrictions for entry」；另有大学组赛道 | 传感器数据分析 + 提交报告（评委评审） | 总额 USD 100,000；Open Track $45,000（Finalist $10,000x3、Runner-Up $5,000x3 等） | 提交分析报告（附 notebook / 代码附录） | 报告须可复现；NFL + Kaggle 条款 | Kaggle 官方页为 JS 外壳且 API 401 ⇒ 字段取自公开检索快照指向的官方 prizes/timeline（非抓取字节） | 5/5 | 6/7 | AI 使用与内部 Agent 团队 | `HOLD` |
| **O020** | GenAI for Good - Cities Edition Phase 1 | REACHABLE | 抓取字节 | — | 2026-12-13（技术评估结束） | Open to all；个人或至多 4 人团队 | NLP / 生成式 AI / QA；Phase 1 为技术评估 | USD 40,000 | Phase 1 技术提交 | 前 10 名交代码审查 48h；禁跨账号共享 | 官方页：Closing soon! (8 days left)；登记记 2026-12-13 | 5/5 | 5/7 | AI 使用与内部 Agent 团队、有效期限；**实质阻断** | `HOLD` |
| **O021** | Underwater Vessel Noise Challenge | REACHABLE | 抓取字节 | — | 2026-12-13 11:30 UTC（预测提交关闭） | Open to all；个人或团队 | 预测/分类/特征工程/时间序列；提交研究报告 PDF + 可运行代码 | USD 5,000 | 预测（sample_submission.csv，每 ID 一个 0~1 数值）+ 研究报告 PDF + 代码（各 <=10MB） | 须列依赖版本与外部数据集来源/版本/许可 | 官方页：Submit by 11:30 UTC on 13 December 2026, when prediction submissions close | 5/5 | 6/7 | AI 使用与内部 Agent 团队；**实质阻断** | `HOLD` |
| **O022** | 知乎知学堂 复杂表格识别与内容理解 (天池) | LOGIN_WALL | 检索快照 | 2026-12-31（检索快照指向官方页 Sign up remaining: 17 days 16 hours ⇒ 约 12-31） | 2026-12-31（登记值与检索快照一致） | 官方平台双入口（中国站/国际）；**竞赛级资格未取得**；检索快照称奖金 2 万元（天池赛题页） | 大模型复杂表格识别与内容理解（图片/PDF → 还原表格结构、抽取内容、可自动评分的 Excel）；**是否允许外部大模型 API 调用及团队规模未取得** | ¥20,000 CNY（检索快照指向官方页 Bonus ¥ 20000） | 提交可自动评分的 Excel；**详细格式未取得** | UNKNOWN（正文未取得） | 检索快照指向官方页 entrance/532510/information（赛前态含 Bonus/Team/Sign up remaining 字段）；本轮抓取仅得登录墙后的模板 ⇒ 检索快照级 | 1/5 | 0/7 | 官方页面、有效期限、参赛主体、AI 使用与内部 Agent 团队、支付、提交方式、IP/许可 | `UNKNOWN` |
| **O023** | NIH-NASA QuSAFE Challenge | REACHABLE | 抓取字节 | Stage 1 申请将于 2026-12-15 开放（官方页：Stage 1 applications open on December 15, 2026） | 登记记 2027-07-27；官方页已确认 **Stage 1 尚未开始**（applications opening soon），Stage 2 里程碑日期未取得 | 官方页 Eligibility（**硬限制**）：以团队申请须 **team lead 为美国公民或永久居民**；以机构申请须 **在美国注册且主要营业地在美国**；非美公民/非永居可**加入**合资格团队或机构，NIH 可在公布获奖者时承认其贡献；**但只有美国公民、永居与在美实体有资格领取奖金** | 官方页未取到 AI 使用条款；赛事为量子传感 + 体外 NAM（类器官/MPS）毒理与安全，**面向多学科团队**（官方页：teams that can bring quantum sensing and biology together） | 官方页：$7.1 Million Prize Purse（Total prizes $7,100,000）；2 stages, 3 award rounds；Stage 1 未颁奖的奖金可重分配至 Stage 2；NIH 可取消/暂停/修改赛事或拒发奖金 | 官方页 Submission Requirements / Judging Criteria 为**折叠板块，文本未在 HTML 中展开** ⇒ 具体提交要求未取得 | 官方页未取到 IP/许可条款 | 官方页（抓取字节）：Fill out the form below to be notified when Stage 1 applications open on December 15, 2026；登记 deadline_candidate 2027-07-27（deadline_type「NASA 公布提交关闭日；开赛日期冲突」） | 2/5 | 3/7 | 有效期限、AI 使用与内部 Agent 团队、提交方式、IP/许可；**实质阻断** | `HOLD` |
| **O024** | MACHINE AGE - Global AI Building | REACHABLE | 抓取字节 | — | 2027-03-31（官方页日程块：MACHINE AGE Jan 1 – Mar 31, 2027） | 官方 rules 页：Participants worldwide. Participants may compete individually or in teams of up to five members. Participants must be at least 18 years old, or have parental or legal guardian consent where legally permitted. Each participant may participate in only one competing team. | 官方页：Using any programming language, framework, model or AI infrastructure. From anywhere in the world.；Existing AI models, APIs and open-source tools are permitted. Participants must comply with their respective licenses and terms of use. | 官方页 Prizes：$ 10,000 + in prizes + other prizes；First Place – Grand Champion $ 5,000 in cash（1 winner）、Second Place $ 3,000 in cash（1 winner）、Third Place $ 2,000 in cash（1 winner）；规则页：Winners may be required to provide identity, payment and tax information before receiving prizes；另有赞助与伙伴奖品，金额与范围未逐项载明 | 官方页：Working Demo（部署应用或可运行原型链接）、Demo Video（2–5 分钟）、Source Code（GitHub 仓库或可访问代码库链接）、Technical Documentation（技术/模型/API 说明）、Team Information | 官方 rules 页：All submissions must represent original work. Plagiarism, copied projects and misrepresentation of contributions are prohibited.；Participants must comply with their respective licenses and terms of use.；Your project must demonstrate meaningful original development during the competition. | 官方页：MACHINE AGE Jan 1 – Mar 31, 2027（Devpost 赛事页日程块）；规则页：The competition runs for 90 days across five stages；Ignition (Days 1–15) 阶段含 Register，**无独立注册截止日** ⇒ 登记记 2027-03-31 与官方页一致 | 5/5 | 7/7 | — | `ELIGIBLE` |

> **判定列的读法**：`ELIGIBLE` / `HOLD` / `UNKNOWN` 为**桶**；逐条 `verdict` 全文见同名 JSON 的 `candidates[].verdict`（带限定词，便于机器归并又不丢原因）。
> **「七项明确」= 7** 仍可能不是 `ELIGIBLE`（O014 有实质阻断）；**「不明确项」列**逐条给出该项为何不明确，依据原文见 JSON `d09_unclear_basis`。

---

## 2. D09 字段的**系统性缺口**（跨 24 条汇总）

### 2.1 口径一：**该格有内容**（R1，机械）

> **R1（值字段）**：非 `null`、非 `—`、非以 `UNKNOWN` 开头，且不含 `未取得/未取到/未载/未复核` ⇒ 计「有内容」。
> **截止字段用逐条布尔**（`registration_deadline_official` / `final_deadline_official`），**不用正则**：判「官方侧已取得且各来源一致」。
> **登记值与推算值不得冒充官方确认**（O002 的 11:00Z = `start+duration` 推算；O009 / O017 / O022 的快照值均不计入）。

| D09 核查项 | 官方侧已取得 | 缺口性质 |
|---|---:|---|
| 官方页面（字节/API） | **17 / 24** | 7 条走检索快照、0 条完全无引用 |
| **报名 / 注册截止**（逐条布尔） | **4 / 24** | 多数条目的登记 `deadline_candidate` **并非报名截止**（登记 `deadline_type` 已自述多为「最终提交截止 / 阶段奖节点 / 赛程结束」）⇒ 本调查另立 `registration_deadline` 字段，未取得的记 `—` |
| **最终提交截止**（逐条布尔） | **15 / 24** | 未确认者：O004 / O008（官方页无确切时刻）、O009（多来源冲突）、O010（无绝对截止）、O014?（有）、O015（母赛端点 404）、O016（官方时间线未取得）、O017（冲突）、O023（官方页仅确认「Stage 1 尚未开始」） |
| 参赛主体（R1） | **18 / 24** | 天池 2 条需按平台账号体系判定；O009 / O016 / O017 / O022 未取得 |
| **AI 使用与内部 Agent 团队**（R1） | **19 / 24** | 见 §2.2 的**条款明文**口径 |
| 支付（R1） | **20 / 24** | Kaggle 4 条 + O002/O007/O011/O012/O017/O022/O023 未复核；O010 的 prize terms 未取得；O015 母赛奖金未取得 |
| 提交方式（R1） | **17 / 24** | Kaggle 4 条 + O002/O007/O011/O012/O017/O022/O023 未取得 |
| **IP / 许可**（R1） | **13 / 24** | 见 §2.2 的**条款明文**口径 |

### 2.2 口径二：**条款明文**（逐条布尔求和，可逐条复核）

> **「明文」定义**：官方页**明确写出**许可 / 禁止 / 归属条款；**仅描述任务形态或夹带 UNKNOWN 字样不算**。
> 本组为**逐条人工判断**，每条 basis 落 JSON（`ai_clause_basis` / `ip_clause_basis`）。
> **与 §2.1 的 R1「该格有内容」口径不同，两者不可互相顶替**——这正是 v1.0 的 11/24、9/24 与其自身条目不自洽的根源。

| D09 点名项 | **明文条款**（布尔求和） | 条目 ID |
|---|---:|---|
| **AI 使用与内部 Agent 团队** | **13 / 24** | O001, O002, O003, O004, O005, O007, O010, O011, O012, O013, O014, O015, O024 |
| **IP / 许可** | **13 / 24** | O001, O003, O004, O005, O007, O008, O010, O013, O014, O019, O020, O021, O024 |

### 2.3 口径三：**D09 七项核查完备度**（显式化，复核者可逐条复算）

| 完备度 | 条数 | 条目 |
|---|---:|---|
| **七项全明** | **6 / 24** | O001, O003, O005, O013, O014, O024 |
| 其中**无实质阻断 ⇒ ELIGIBLE** | **5 / 24** | O001, O003, O005, O013, O024 |
| 七项全明但**有实质阻断 ⇒ 仍 HOLD** | 1 / 24 | O014（奖金以 API 额度为主 + 评分依赖线上 API） |
| **存在不明确项** | **16 / 24** | 见 §1「不明确项」列 |

**最严重的两条缺口**（均为 D09 显式点名项）：

1. **AI 使用与内部 Agent 团队**：11 条无条款明文。对本项目最关键——**若允许内部 Agent 团队参赛，则「ROI 研发组织以团队身份参赛」在资格上成立**；若禁止或限制，Track B 的可行性前提不成立。**O015 明确为 bot-only 竞赛**（最接近「Agent 团队」形态），是**最值得深挖的一条**，但母赛 tournament 端点全 404。
2. **IP / 许可**：11 条无条款明文，直接决定**成果归属**与**能否与本项目资产合并**。

### 2.4 登记值本身的可靠性

本轮发现**登记的 `deadline_candidate` 有 1 条实质有误**（**O009** 记 2027-01-17，实际最终截止在 2027-07 区间；其 `deadline_type` 自述「阶段奖节点，非最终截止」已隐含此风险）⇒ 登记表的 `deadline_candidate` **不可直接当作最终截止使用**，须逐条按 `deadline_type` 解读。**O022 的登记 `source_url` 亦指错页面**（列表页而非竞赛页）⇒ 登记表的 URL 同样须逐条复核。

---

## 3. 本轮的**不做**与**边界**

1. **未登录、未注册、未提交、未付费**（B2 边界：`AGENTS.md:4`、`D11`）。
2. **未绕过反爬**：Codeforces、Metaculus 的 403 与 Kaggle 的 reCAPTCHA **原样记录为「页面不可达」**，未使用任何绕障手段。首轮有 **5 条**曾被记为「页面不可达 ⇒ `UNKNOWN`」；深挖后 **O002 / O015 经官方 API 恢复**、Kaggle 4 条改由**检索快照**取得字段 ⇒ **终态 `UNKNOWN` 仅 2 条**（O017、O022，天池登录墙）。
3. **截止字段拆分**：登记的单一 `deadline_candidate` **语义不统一**（其 `deadline_type` 显示各条分别为「报名截止 / 最终提交截止 / 赛程结束 / 阶段奖节点」）⇒ 本调查拆为 `registration_deadline` 与 `final_submission_deadline` 两字段，各自带来源；**未取得的记 `—`，不合并、不推算**。
4. **未写入第 3 轮已冻结工件**：`ROI_R12_Opportunity_Registry.json` **字节未动**（sha256 `74febaa0…`）；本文件为新增记录。
5. **未改动 v1.0 原件字节**：`WP07_Eligibility_Survey_2026-12-06.md` / `.json` 仍登记于 `reviews/REVIEW_MANIFEST.sha256`，摘要未变（见 §0.1）。
6. **不判定 `OI-15` 的关闭**：`OI-15`（WP07 公共机会调查，`HOLD`）的关闭须由**独立复核者**按 B5 §4 G-E1 独立重裁；本文件只是**委托方一侧**的调查结论。
7. **不构成主攻决定**：D11 Track B 规定技术基线需 **G2** 后授权、外部提交需 **GX**；§0.5.1 的主攻建议**只是调查结论的排序**，不是决定。
8. **不升任何证据状态**：70 条检查仍 69 `PASS_REPORTED` + 1 `INCONCLUSIVE`，0 `VERIFIED_PASS`；本文件不改变任何工件字节、证据状态或门禁结论。
9. **本页不是可复算的登记**：抓取原始 HTML 留存于 `/tmp/wp07/raw/`（**临时目录，非工程目录**）；**结论的原始证据以官方页面 URL 为准**——第三方可按 §1 各行的引用句自行复算。

---

## 4. 关联记录

| 文件 | 关系 |
|---|---|
| `reviews/OWNER_DECISIONS_2026-12-06_v1.1.md` | B2 授权依据（§2.2）与本调查的边界来源 |
| `reviews/OWNER_PENDING_DECISIONS.md` | §B 的 B2 行（本调查即其解除的阻断）；E.4 追记指向本文件 |
| `reviews/ROUND5_VERDICT_LEDGER.md` | §4.5.6 的 B2 行（「调查尚未执行」⇒ 现已执行，结论见本文件） |
| `reviews/OPEN_ITEMS_ATOMIC_v1.3.md` | `OI-15`（WP07 公共机会调查，`HOLD`）的**现行口径**——**字节未动**，其关闭权归独立复核者 |
| `reviews/WP07_Eligibility_Survey_2026-12-06.md` + `.json` | **v1.0 原件**——**字节不动**，被本版取代 |
| `round3/ROI_R12_package/ROI_R12_Opportunity_Registry.json` | 被调查的 24 条候选（**只读引用**，sha256 `74febaa0…`） |
| `round3/TRS_v0.9.0-rc2/D09_Economics.md` | 核查字段口径与**两条判据原文**（§5「资格 UNKNOWN 不等于 PASS」、§7「不明确则 HOLD 或换赛」「只选一项主攻现金机会」） |
| `round3/TRS_v0.9.0-rc2/D11_Implementation.md` | WP07 行（公开只读调查 / G0 授权后可并行 / UNKNOWN 则 HOLD / 不自动参赛注册提交）；GX 行（提交需另行授权） |
| `round3/TRS_v0.9.0-rc2/AGENTS.md:4` | 授权边界原文（未获授权不得安装/全局改配置/付费/外部写入/注册/参赛） |

---

**版本** v1.1 · **日期** 2026-12-07 · **执行方** 本开发会话（委托方一侧） · **状态** 待独立复核者按 B5 §4 G-E1 重裁 · **不构成任何门禁通过**
