# WP07 公共机会资格调查结论（只读 · 2026-12-06）

**性质** 本轮 **B2 授权**（WP07 公共机会调查）下的**只读**调查结果登记。**不是**提交、注册、参赛记录。
**授权依据** `reviews/OWNER_DECISIONS_2026-12-06_v1.1.md` §2.2（所有者原话「我授权」，2026-12-06）
**调查日期** 2026-12-06 · **调查者** 本开发会话（**委托方一侧**，非独立复核）
**登记对象** `round3/ROI_R12_package/ROI_R12_Opportunity_Registry.json`（24 条候选，sha256 `74febaa0…`）—— 该文件受 `round3/MANIFEST.sha256` 约束，属**已登记冻结工件**，本轮**只读引用，一字未改**；本文件为**新增**结论记录。
**方法** 仅对**公开页面**发起 GET 取数（`curl` / 官方页面 + 公开检索），未登录、未注册、未提交、未付费。

> ⚠️ **本记录的证据等级**：结论来自**公开页面**的**只读取数**，**未经独立复核者确认**，与开发自审同级。
> 依 D11「UNKNOWN 则 HOLD/换赛」，本表中的 `HOLD` 与 `UNKNOWN` 判定**须由独立复核者独立重裁**（B5 §4 G-E1）。

---

## 0. 结论摘要

| 结论 | 数量 | 说明 |
|---|---:|---|
| **`UNKNOWN`（关键字段不可取得）** | **2** | O017、O022 —— 天池官方正文**被登录墙拦截**（三个竞赛页返回同一份导航模板），字段全为检索快照级 |
| **`HOLD`（可判定但存在实质缺口）** | **12** | O004、O007、O008、O010、O011、O012、O014、O015、O018、O020、O021、O023、O024 —— 资格/期限/AI 或 IP/支付条款有缺口（D09：「不明确则 HOLD 或换赛」） |
| **可判定** | **10** | O001、O002、O003、O005、O006、O009、O013、O016、O019 —— 关键字段可取得（部分来自检索快照，见 §0.1 取数路径分层） |

> 判定桶由 `reviews/WP07_Eligibility_Survey_2026-12-06.json` 的逐条 `verdict` **机械归并**得出（`UNKNOWN*` / `HOLD*` / 其余为 `ELIGIBLE*`），二者**必须一致**（已逐行核对 24/24）。
> **注意**：`UNKNOWN` 与 `HOLD` 的分界是「**关键字段是否取得**」，不是「参赛是否可能」。

### 0.1 取数路径分层（复核者可据此判断哪些引用可自行重取）

| 取数路径 | 条数 | 含义 |
|---|---:|---|
| `fetched_bytes` | **13** | 本轮直接抓到官方页字节 ⇒ 引用句**可在该页逐字复现** |
| `official_api` | **2** | 官方 API 的只读 GET（O002 Codeforces `blogEntry.view` + `contest.list`；O015 Metaculus `api2/questions`）⇒ 官方数据，可复现 |
| `search_snapshot` | **6** | 官方页为 JS 外壳 / API 401 / 登录墙（**未绕障**）⇒ 字段取自公开检索快照指向的官方页，**非本轮抓取字节**，复核者须自行重取 |
| `unknown` | **3** | 官方页不可达且检索快照亦未覆盖 ⇒ 该条**无任何可引用字段** |

### 0.2 深挖结论（对 7 条 UNKNOWN 逐条换官方入口重取）

| 条目 | 深挖结果 | 判定变化 |
|---|---|---|
| **O002** Huawei ICPC | **官方 Codeforces API 取得完整正文**：Start 2026-12-08 11:00Z / Finish 2026-12-22 10:59Z（14 天）；奖金 €12,000 / €8,000 / €3,000 / €800 四级 + World Finals 嘉宾邀请；**「The use of AI tools, including generative AI and AI-assisted coding tools, is permitted」**；单账号且须独立提交 | `UNKNOWN` → **`ELIGIBLE`**（本轮升级最大） |
| **O007** AMD Physical AI | **Zindi 官方页 + rules 取得**（此前是 AMD 博客导航壳）：Phase One 2027-02-14 截止、2,160 ID、每日 10 次共 200 次；**但领奖需 ROCm Associate 认证 + AMD 硬件/软件 + AI Developer Program 会员** | `UNKNOWN` → `HOLD`（资格/技术栈硬限制，非条款缺失） |
| **O023** NIH–NASA QuSAFE | **官方站正文取得**：$7,100,000、2 stages 3 award rounds、Stage 1 申请 2026-12-15 开放；**资格硬限制：仅美国公民/永居/在美实体可领奖**，非美主体只能加入美方团队 | `UNKNOWN` → `HOLD`（**奖金最高但对本组织基本不可行**） |
| **O012** Flick AI Film Festival | 官方域为 **`flick.art`**（非 flick.ai，后者 522）；官方页为**纯客户端渲染**（抓取仅得 6.4KB 壳）⇒ 字段全为检索快照级；奖金 $25,000 与 $27,500 两说并存 | `UNKNOWN` → `HOLD`（IP 条款未取得） |
| **O015** Metaculus FutureEval | **官方 API 取得**：tournament 33121 共 **8068 题**；其下 series「MiniBench」为 **bot-only**（*「This is a bot-only competition where bot-makers attempt to push AI to its limits」*）、prize_pool **$1,000**；赛事级 tournament 端点全 404 | `UNKNOWN` → `HOLD`（**形态最相关**，但官方 series 级奖金 $1,000 与登记 $50,000 **不一致**） |
| **O017** CAD2BIM（天池） | 官方页返回**同一份导航模板**（34,193B），竞赛正文被**登录墙拦截**；检索快照另记「还剩 4 天」与登记 2027-02-22 **冲突** | `UNKNOWN`（**未解**） |
| **O022** 知乎表格识别（天池） | **登记的 `source_url` 指向 `aillmList` 列表页而非竞赛页**；真实竞赛页为 `entrance/532510`（检索快照交叉确认，赛前态含 `Bonus ¥ 20000` / `Team 587`）；正文同样被登录墙拦截 | `UNKNOWN`（**未解**） |

**两条系统性发现**：
1. **天池两条的官方正文在本轮无法取得**（登录墙 + 服务端同模板），且 **O022 的登记 URL 本身指错了页面**（列表页而非竞赛页）⇒ 登记表除 `deadline_candidate` 外，**URL 也需逐条复核**。
2. **「官方页可达」≠「条款可得」**：本轮 6 条走的是检索快照（Kaggle 4 条、flick.art、天池 2 条），复核者须自行重取。

**主攻建议（仅一项）**：按 D09「只选一项主攻现金机会」，在**证据最强**的可判定组中选 **O002 Huawei ICPC Online Challenge 2** —— 官方条款经 **Codeforces API** 取得（可复现）：**AI 工具明确许可**、奖金 €12,000 一档 + World Finals 嘉宾邀请、赛程 14 天（2026-12-08 ~ 12-22）、主题为**异构 AI agent 协作路由**（与本项目 Agent 主线直接同构）、单账号即可个人参赛。
> ⚠️ **两处须由复核者自行确认**：① 官方 blog 提到的「Rules」文档本身未取得（其中含 IP 与提交格式条款）；② 奖金表中的地区发放限制条款（*「If the allocated Huawei Challenge prize cannot be delivered to your region for any reason, it may be replaced by another prize… at the Sponsor's discretion」*）——**对本组织所在地区是否可领奖，须核对 Rules 与赛事方**。
> **证据更弱但奖金更高的备选**：O016（$150,000，官方标题即 AI Agents）——但其**四项字段均为检索快照级**，其中**提交方式与 IP/许可完全未取得**，证据强度**低于** O002；O023（$7.1M）**因美国领奖资格限制对本组织不可行**。
> **本建议不是决定**：D11 规定技术基线需 **G2** 后授权、外部提交需 **GX**；且本项目为**团队**形态参赛时，多数条目的**团队级资格与 AI 使用条款**仍需逐条确认。

**主攻建议（仅一项）**：按 D09「只选一项主攻现金机会」，**Agent 原生 + 奖金最高**者为 **O016 Google Quantum AI · Verifiable Quantum Circuit Compilation**（**$150,000**，官方标题即「…Using **AI Agents**」，提交 zip + 可用开源库 kickmix）；备选为 **O001 FrontierOR Challenge**（$21,000，报名与组队截止 2026-12-27 23:59 EST，Stage 1 于 2027-01-04 开启）。
> ⚠️ **两者均非决定**：D11 规定 Track B 的技术基线需 **G2** 后授权、外部提交需 **GX**；且**参赛主体的开放性在两者均未由官方页确认**（O001 官方页只写「可建号并组队」，未写是否限学生/国籍/机构；O016 为「global open-competition」的检索快照表述）。本轮仅完成只读调查。

---

## 1. 逐条调查结果（24 条）

字段口径依 D09：官方页面 / 有效期限 / AI 使用与内部 Agent 团队 / 参赛主体 / 支付 / 提交方式 / IP。
「页面依据」列为官方页面上的**原文引用**，便于第三方复核。

| ID | 名称 | 官方页面可达 | 取数路径 | 报名 / 注册截止 | 最终提交截止 | 参赛主体 | AI 使用与内部 Agent 团队 | 支付 | 提交方式 | IP / 许可 | 截止依据（来源与时区核对） | 判定 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **O001** | FrontierOR Challenge | REACHABLE | 抓取字节 | 2026-12-27T23:59:00-05:00 | —（同报名） | 官方页："Create an account and form a team to take part in the challenge" —— 可建号并组队；是否限学生/国籍/机构未载 ⇒ 开放性 UNKNOWN（中文社区站称「学生、社会人员均可参加」属聚合站线索，非官方原文）；主赛道 6 支队伍获奖 | 核心即 Agent workflow；主赛道禁商用求解器与远程服务、沙箱 2vCPU/4GB 禁网；自托管赛道允许商用软件 | $21,000 现金池（主赛道 6 名次共享） | 提交算法代码，对隐藏实例评测 | 主赛道依赖须开源；自托管赛道允许专有软件 | `ELIGIBLE` —— 现金主攻候选；但参赛主体开放性未由官方页确认 |  官方页：Registration and team formation close on 27 December 2026, 23:59 EST（= UTC 2026-12-28T04:59 = 北京 2026-12-28 12:59，与登记值同一时刻，非冲突）  |
| **O002** | Huawei ICPC Online Challenge 2 | OFFICIAL_API_BODY | 官方 API | 2026-12-08T11:00:00Z（比赛开始；注册截止未在 blog 载明） | 2026-12-22T10:59:00Z | 官方 blog：Each participant may use only one account and must submit code independently（多账号可被 Codeforces 封禁并取消领奖）；参赛即同意官方 Rules（rules 文档本身未取得） | 官方 blog：The use of AI tools, including generative AI and AI-assisted coding tools, is permitted during the Challenge（**AI 工具明确许可**）；Participants remain fully responsible for the correctness, originality, and compliance with all applicable rules | 官方 blog 奖金表：Rank 1 €12,000 + 差旅与第 50 届 ICPC World Finals 嘉宾邀请；Ranks 2–6 €8,000；Ranks 7–16 €3,000；Ranks 17–50 €800；若因故无法向该地区发放，赞助方可酌情替换奖品 | 官方 blog：构造异构 AI agent 的协作路由（capability / 成本 / 依赖约束），提交代码；**具体提交格式在 rules 文档，未取得** | 官方 blog 提及 rules 含 IP 条款（Participants remain fully responsible for ... originality ... compliance with all applicable rules），**rules 文档本身未取得 ⇒ IP 具体条款仍 UNKNOWN** | `ELIGIBLE` —— **本轮升级最大的一条**：官方 API 取得完整条款——奖金明细、AI 工具明确许可、单账号规则、14 天赛程。主题为 multi-agent 协作路由，与本项目 Agent 主线高度吻合；仅 IP/提交格式条款在未取得的 rules 文档内 |  官方 Codeforces API blogEntry.view?blogEntryId=159049（只读 GET，正文已存 raw/O002_api_text.txt）+ API contest.list 的 contest 2291 start/duration/phase=BEFORE  |
| **O003** | Vesuvius Progress Prizes | REACHABLE | 抓取字节 | — | 2027-06-25 23:59 太平洋（2027 大奖） | 任何团队或个人 | 可用任何公开信息与第三方预训练模型（须符合各自许可）；训练数据须 CC-BY-NC 4.0 公开；固定并公开随机种子；公开完整实验跟踪 | $2,290,000 奖池；一等 $800,000 | 提交解卷结果（tifxyz 网格 + 墨迹渲染），须集成于 VC3D | 流水线须可复现；获奖前须以宽松许可在 GitHub 公开 | `ELIGIBLE` |  官方页：Deadline: June 25th, 2027 (11:59pm Pacific)  |
| **O004** | AI Agents for RAN Challenge (ITU) | REACHABLE | 抓取字节 | — | — | Open to all；个人或至多 4 人团队 | 强制 Qwen3.6-35B-A3B 基座；Giulia 交互式网络仿真器；每任务限制仿真次数 | 页面标 EUR 30,000（另 10,000 Zindi points） | 提交 solution files（答案 + 执行轨迹），20 题 | 数据共享 CC-BY-SA 4.0；前 10 名交代码审查 48h；禁跨账号共享代码 | `ELIGIBLE` |  官方页未载明确切日期；登记记 2027-02-05（deadline_type「提交选择截止，时区待确认」）  |
| **O005** | TelcoRetrieve Challenge | REACHABLE | 抓取字节 | — | 2027-01-13（提交关闭） | 对所有人开放；个人或团队 | RAG；生成器 Gemma 3n E4B instruct 与 OTel embedding/reranker 固定；可微调或改检索；须附完整 prompt | EUR 25,000 奖池；前三名现金 + MWC 通行证 + 至多 EUR 1,500 差旅 | 提交答案（含引用来源）；<80% 准确率取消资格 | TelcoRetrieve 以 Apache 2.0 发布；须公开外部数据集来源/版本/许可 | `ELIGIBLE` |  官方页：8 – 13 Jan 2027: 200 unseen questions; submissions close on 13 January  |
| **O006** | Santa 2026 - The Elf Calculator | REACHABLE_VIA_SEARCH | 检索快照 | 2027-01-21 23:59 | 2027-01-28 | Kaggle 账号参赛 | 代码型：写程序用 + - x / 生成目标数 | USD 50,000 奖池；一等 $12,000 | 提交程序代码 | Kaggle 标准条款（rules 页全文未取得） | `ELIGIBLE` |  Kaggle 官方页为 JS 外壳且 API 401（reCAPTCHA，未绕障）⇒ 字段取自公开检索快照指向的官方时间线，非抓取字节  |
| **O007** | AMD Global Physical AI Behavioral Safety | REACHABLE | 抓取字节 | Phase One 截止 2027-02-14 前；Phase Two 为 2027-02-14 ~ 03-14（受邀 40 队） | 2027-02-14（Phase One 关闭） | 官方页：Who can compete: Open to all；Max team size of 4；**但领奖资格有硬门槛**：必须完成 AMD ROCm Associate 认证 + 须在提交中体现 AMD 硬件/软件的使用，且须为 AMD AI Developer Program 会员 | 官方页：预测机器人 1/2/3 秒后的安全事件概率（continue / slow to 35% / stop 三种指令），每例提交 9 个概率；Phase Two 需提交使用**实时传感器观测**的代码；**无 AI 使用限制条款**（题面本身即 AI/机器人学习任务） | 官方页：total prize pool of $10,000 USD；进入 Phase Two 争夺该奖池；另有 AMD AI Developer Program 会员可申领 $100 云额度 | 官方页：提交一个 CSV，含全部 2,160 个 ID（顺序同 SampleSubmission.csv），每 ID 9 个 0~1 的有限概率；公开榜 648 episodes(30%)、私有榜 1,512(70%)；每日 10 次、共 200 次；前 40 队须交可复现代码 + 权重 + 依赖版本 + 训练数据来源 | 官方页：须提供 reproducible training code、model weights、dependency versions、training data provenance、standalone inference command，**且**同意 Official Challenge Rules / Zindi 平台条款；**未取得 AI/成果归属条款全文 ⇒ 仍属部分** | `HOLD` —— 官方页已取得（此前为 AMD 博客导航壳）；**但 Phase Two 领奖需 ROCm 认证 + AMD 硬件/软件 + 会员资格**，与本项目技术栈不符 ⇒ 实质受限 |  Zindi 官方页（抓取字节）：Phase One closes on 14 February；Phase Two 14 Feb - 14 Mar 2027  |
| **O008** | Dis-Chem Product Data Enrichment | REACHABLE | 抓取字节 | — | 2026-12-13（阶段提交） | Open to all；个人或至多 4 人团队 | CV + LLM + NLP + RAG | USD 5,000 | Phase 1 提交 10 个产品信息字段；每日 2 次共 20 次 | 前 10 名交代码审查 48h；禁跨账号共享 | `HOLD` |  官方页：Closing soon! (7 days left)；提交细节页未见确切时刻  |
| **O009** | Squares in Squares | REACHABLE_VIA_SEARCH_UNVERIFIED | 不可达 | — | 2027-07-11（Kaggle 官方时间线指向的最终截止；二手来源另记 07-18） | Kaggle Playground 竞赛（Kaggle 标准参赛条款；细则未取得） | — | USD 50,000 奖池（一等 US$12,000；来源为检索快照指向的官方 prizes 页） | — | — | `ELIGIBLE` —— 登记的 deadline_candidate 2027-01-17（deadline_type「阶段奖节点，非最终截止」）与检索快照所指的 2027-07 不符 ⇒ 登记值本身非最终截止 |  Kaggle 官方页为 JS 外壳且 API 401（未绕障）⇒ 字段取自公开检索快照指向的官方 timeline/rules；多个二级来源对确切日（07-11 / 07-12 / 07-18）不一致 ⇒ **以各文件当前实际行数与官方页为准，登记值 2027-01-17 与之不符**  |
| **O010** | Starlight Arena | REACHABLE | 不可达 | — | — | 每人一个账号；免费参赛 | — | USD 50,000 奖池；支付条款见 prize terms（未取得） | 提交 break；练习局不计分 | 规则含「你的数据」专节（全文未取得） | `HOLD` |  官方 rules 页未载绝对截止；登记记 2026-12-13（deadline_type「外部公告日期，与其他渠道存在差异」）  |
| **O011** | OMNI TOKYO 2027 | REACHABLE | 抓取字节 | — | 2027-01-01 16:59:59 JST | 事前登记制；入场免费 | 要求使用生成式 AI 制作影像 | 登记记 500,000 JPY（官方页奖金明细未取得） | 事前登记 + 作品投递 | — | `HOLD` |  官方公告：応募締切は2027年1月1日16:59:59（日本時間）  |
| **O012** | Flick AI Film Festival 2027 | JS_SHELL_RETRIEVAL_BLOCKED | 检索快照 | — | 2027-01-15（官方页眉：SUBMIT BY 1.15.2027） | 官方规则页（检索快照）：全球电影制作者均可参赛；未满 18 岁须经父母/监护人同意；可个人或最多 4 人组队 | 官方页（检索快照）：分类含 AI 短片/AI 长片/AI 动画/AI 音乐视频/AI 竖屏剧/AI 商业广告/AI LGBTQ+ 影片；允许多次参赛，每部须为独立完整作品 | 官方页（检索快照）：$25,000+ 奖金（X 官方帖）；二手来源另记 $27,500 ⇒ **金额本身存在来源分歧，未由官方页字节确认** | 官方页（检索快照）：须为 2026-03-01 或之后完成的合格影片；已发布影片亦可参赛；影片语言要求见规则页；免费提交 | 官方规则页为「Rules and Terms」但正文未取得 ⇒ **IP/许可条款仍 UNKNOWN** | `HOLD` —— 官方域为 flick.art（**非** flick.ai，后者 522）；官方页为客户端渲染、正文未取得 ⇒ 全部字段为检索快照级；奖金金额存在 $25,000 / $27,500 分歧 |  flick.art/festival/rules 与 /festival 官方页为**纯客户端渲染**（本轮抓取仅得 6.4KB 壳）⇒ 字段取自公开检索快照指向的官方页，非本轮抓取字节  |
| **O013** | WSDM Cup 2027 - Agentic Search | REACHABLE | 抓取字节 | 2026-12-27（UTC+8 报名 + 中期提交同时截止） | 2027-02-05（UTC+8 最终提交） | 团队参赛 | 提交方法（检索/组合/改编历史轨迹）给固定 agent；同一 agent 框架/指定模型配置/环境工具；覆盖 ALFWorld/WebShop/HotpotQA | USD 10,000：Gold 1x3000 / Silver 2x2000 / Bronze 3x1000 | 提交方法 + 隐藏测试集评测 | 公共轨迹语料可建索引；可自采数据训练 | `ELIGIBLE` |  官方页：New teams must register by Dec 27, 2026, which is also the mid-term submission cutoff；the final submission deadline is Feb 5, 2027；All dates and deadlines are in Hong Kong local time (UTC+8)  |
| **O014** | WSDM Cup 2027 - Writing Agents for Community Notes | REACHABLE | 抓取字节 | 2026-11-11 报名开放 | 2027-02-05（评分窗口 Dec 12 – Feb 5 结束） | 团队参赛 | 每队一个 agent 对接线上 AI Note Writer API；竞赛专属上限 65 条/日 | 现金奖池 $10k（最多 5 名获奖者）+ 每队 $500+ Grok / X API 额度 | agent 对线上 API 每日提交建议 | 依赖 X 平台线上 API；平台政策适用 | `HOLD` |  官方页：Registration opens Nov 11, 2026；Scoring window Dec 12 – Feb 5；Prize pool $10k Up to 5 recipients；$500+ Grok and X API credits per team  |
| **O015** | Fall 2026 FutureEval Bot Tournament | API_OK_PAGE_403 | 官方 API | — | 赛事级截止未取得（tournament 详情端点 404）；官方 API 的 question_series 级 close_date 2026-12-18T17:45Z 属系列级，非赛事级 | 官方 API 的 series 描述：「This is a **bot-only** competition where bot-makers attempt to push AI to its limits in predicting future events」；default_permission: forecaster；visibility: unlisted | 官方 API：赛事为 **bot-only**（仅机器人参赛）——与「内部 Agent 团队参赛」形态最接近的一条；series 名 MiniBench，prize_pool 1000.00（美元） | 官方 API：question_series prize_pool **$1,000.00**（系列级）；赛事级奖金池未取得 ⇒ **与登记记 50,000 USD 不一致** | 官方 API：题目级 scheduled_close_time / open_time 存在；**bot 提交流程未取得**（/futureeval/participate 403） | 官方 API 未含 IP/许可字段；FutureEval 参与页 403 ⇒ UNKNOWN | `HOLD` —— **形态最相关的一条**（bot-only，与「Agent 团队参赛」同构）且官方 API 可用；但赛事级奖金池未取得，官方 series 级仅 $1,000，与登记的 $50,000 **不一致** ⇒ 须复核者自行确认赛事级奖金 |  官方 Metaculus API（只读 GET）：/api2/questions/?tournament=33121&limit=3 ⇒ 8068 题 + question_series 元数据；**赛事级 tournament 对象端点全部 404**  |
| **O016** | Google Quantum AI - Verifiable Quantum Circuit Compilation | REACHABLE_VIA_SEARCH_UNVERIFIED | 检索快照 | — | 2027-01-13（登记 deadline_candidate 2027-01-13T23:59Z，deadline_type「报名及合并截止（另有阶段奖）」；官方时间线未取得） | — | — | USD 150,000 总奖池（**检索快照级**：官方博客与检索快照一致，未抓取字节） | — | — | `ELIGIBLE` —— **Agent 原生**且奖金最高（$150,000）；但**证据等级最低**：资格/AI/提交/IP 四项均为检索快照级，其中**提交方式与 IP/许可完全未取得**（D09 两项点名缺口之一）⇒ 复核者须自行重取官方 timeline/rules；按证据强度不如 O001（抓取字节级、字段齐全） |  Kaggle 官方页为 JS 外壳且 API 401（未绕障）⇒ 字段取自公开检索快照指向的官方 timeline/rules 与 Google 官方博客（opensource.googleblog.com）  |
| **O017** | 国际工程智能大赛 CAD2BIM (天池) | LOGIN_WALL | 检索快照 | — | 2027-02-22（登记值；检索快照另记「还剩 4 天」推算约 2026-12-11，与登记冲突 ⇒ 未解） | 官方平台层面：页面提供「中国站登录 / International Login」双入口；**竞赛级资格条款未取得** | UNKNOWN（正文未取得） | ¥50,000 CNY（检索快照指向天池 Bonus 字段；本轮未由官方字节确认） | UNKNOWN（正文未取得） | UNKNOWN（正文未取得） | `UNKNOWN` —— 主办方为同济大学工程智能研究院（检索快照），平台为阿里云天池；**官方正文被登录墙拦截**，字段全为检索快照级且截止与登记冲突 |  官方 entrance/532538 页（登录墙模板）；检索快照（聚合站）另记「还剩 4 天」，与登记 2027-02-22 冲突 ⇒ 未解  |
| **O018** | Twilio Voice AI Hackathon | REACHABLE | 抓取字节 | 2026-12-01 09:00 PT（与提交期同起） | 2027-01-25 17:00 PT | 居住地成年年龄的个人 / 合格个人组成的团队 / 已注册成立的组织；须指定 Representative | 开放：可用任意编程语言、框架、AI 模型、API、数据集、开发工具（AI 段未逐字取得） | — | 提交项目（Devpost 流程） | 提交即构成对官方规则的合同；排除受美国 OFAC 全面制裁国家/地区居民与组织（巴西/魁北克/俄罗斯/克里米亚/古巴/伊朗/朝鲜等）及推广方相关方 | `HOLD` |  官方规则页：Registration Period and Submission Period: December 1, 2026 (9:00 am Pacific Time) – January 25, 2027 (5:00 pm Pacific Time)  |
| **O019** | NFL Big Data Bowl 2027 | REACHABLE_VIA_SEARCH | 检索快照 | — | 2027-01-06（最终提交） | Open Track「No eligibility restrictions for entry」；另有大学组赛道 | 传感器数据分析 + 提交报告（评委评审） | 总额 USD 100,000；Open Track $45,000（Finalist $10,000x3、Runner-Up $5,000x3 等） | 提交分析报告（附 notebook / 代码附录） | 报告须可复现；NFL + Kaggle 条款 | `ELIGIBLE` |  Kaggle 官方页为 JS 外壳且 API 401 ⇒ 字段取自公开检索快照指向的官方 prizes/timeline（非抓取字节）  |
| **O020** | GenAI for Good - Cities Edition Phase 1 | REACHABLE | 抓取字节 | — | 2026-12-13（技术评估结束） | Open to all；个人或至多 4 人团队 | NLP / 生成式 AI / QA；Phase 1 为技术评估 | USD 40,000 | Phase 1 技术提交 | 前 10 名交代码审查 48h；禁跨账号共享 | `HOLD` |  官方页：Closing soon! (8 days left)；登记记 2026-12-13  |
| **O021** | Underwater Vessel Noise Challenge | REACHABLE | 抓取字节 | — | 2026-12-13 11:30 UTC（预测提交关闭） | Open to all；个人或团队 | 预测/分类/特征工程/时间序列；提交研究报告 PDF + 可运行代码 | USD 5,000 | 预测（sample_submission.csv，每 ID 一个 0~1 数值）+ 研究报告 PDF + 代码（各 <=10MB） | 须列依赖版本与外部数据集来源/版本/许可 | `HOLD` |  官方页：Submit by 11:30 UTC on 13 December 2026, when prediction submissions close  |
| **O022** | 知乎知学堂 复杂表格识别与内容理解 (天池) | LOGIN_WALL | 检索快照 | 2026-12-31（检索快照指向官方页 Sign up remaining: 17 days 16 hours ⇒ 约 12-31） | 2026-12-31（登记值与检索快照一致） | 官方平台双入口（中国站/国际）；**竞赛级资格未取得**；检索快照称奖金 2 万元（天池赛题页） | 大模型复杂表格识别与内容理解（图片/PDF → 还原表格结构、抽取内容、可自动评分的 Excel）；**是否允许外部大模型 API 调用及团队规模未取得** | ¥20,000 CNY（检索快照指向官方页 Bonus ¥ 20000） | 提交可自动评分的 Excel；**详细格式未取得** | UNKNOWN（正文未取得） | `UNKNOWN` —— **登记 source_url 指向 aillmList 列表页（非竞赛页）**；真实竞赛页为 entrance/532510（由检索快照交叉确认）。官方正文被登录墙拦截，字段为检索快照级 |  检索快照指向官方页 entrance/532510/information（赛前态含 Bonus/Team/Sign up remaining 字段）；本轮抓取仅得登录墙后的模板 ⇒ 检索快照级  |
| **O023** | NIH-NASA QuSAFE Challenge | REACHABLE | 抓取字节 | Stage 1 申请将于 2026-12-15 开放（官方页：Stage 1 applications open on December 15, 2026） | 登记记 2027-07-27；官方页已确认 **Stage 1 尚未开始**（applications opening soon），Stage 2 里程碑日期未取得 | 官方页 Eligibility（**硬限制**）：以团队申请须 **team lead 为美国公民或永久居民**；以机构申请须 **在美国注册且主要营业地在美国**；非美公民/非永居可**加入**合资格团队或机构，NIH 可在公布获奖者时承认其贡献；**但只有美国公民、永居与在美实体有资格领取奖金** | 官方页未取到 AI 使用条款；赛事为量子传感 + 体外 NAM（类器官/MPS）毒理与安全，**面向多学科团队**（官方页：teams that can bring quantum sensing and biology together） | 官方页：$7.1 Million Prize Purse（Total prizes $7,100,000）；2 stages, 3 award rounds；Stage 1 未颁奖的奖金可重分配至 Stage 2；NIH 可取消/暂停/修改赛事或拒发奖金 | 官方页 Submission Requirements / Judging Criteria 为**折叠板块，文本未在 HTML 中展开** ⇒ 具体提交要求未取得 | 官方页未取到 IP/许可条款 | `HOLD` —— **奖金最高（$7.1M）但资格为本项目硬阻断**：仅美国公民/永居/在美实体可领奖，非美主体只能加入美方团队 ⇒ 对本项目组织**基本不可行** |  官方页（抓取字节）：Fill out the form below to be notified when Stage 1 applications open on December 15, 2026；登记 deadline_candidate 2027-07-27（deadline_type「NASA 公布提交关闭日；开赛日期冲突」）  |
| **O024** | MACHINE AGE - Global AI Building | REACHABLE | 不可达 | — | — | 全球开放；个人或至多 5 人；须年满 18 或监护人同意；一人一队 | 开放：可用任意编程语言、框架、AI 模型、API、数据集、开发工具；开源与第三方服务均允许（须遵守各自许可与条款） | — | 提交项目 | 须为原创工作；禁抄袭/复制项目/虚假贡献陈述 | `HOLD` |  官方 rules 页未载绝对截止（仅 90 天赛制）；登记记 2027-03-31  |
| | **O001** | FrontierOR Challenge | ✅ 200 | 抓取字节 | 2026-12-27T23:59:00-05:00 | —（同报名） | 官方页："Create an account and form a team to take part in the challenge" —— 可建号并组队；是否限学生/国籍/机构未载 ⇒ 开放性 UNKNOWN（中文社区站称「学生、社会人员均可参加」属聚合站线索，非官方原文）；主赛道 6 支队伍获奖 | 核心即 Agent workflow；主赛道禁商用求解器与远程服务、沙箱 2vCPU/4GB 禁网；自托管赛道允许商用软件 | $21,000 现金池（主赛道 6 名次共享） | 提交算法代码，对隐藏实例评测 | 主赛道依赖须开源；自托管赛道允许专有软件 | **可判定**（现金主攻候选；但参赛主体开放性未由官方页确认） |
| | **O002** | Huawei ICPC Online Challenge 2 | ❌ 403（codeforces 拒绝非浏览器访问） | 官方 API | 2026-12-08T11:00:00Z（比赛开始）前完成注册（官方页 403，具体注册截止未取得） | 2026-12-22T11:00:00Z（官方 API 的 contest end） | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | 页面不可达 + **赛程状态冲突未解** |
| | **O003** | Vesuvius Progress Prizes | ✅ 200 | 抓取字节 | — | 2027-06-25 23:59 太平洋（2027 大奖） | 任何团队或个人 | 可用任何公开信息与第三方预训练模型（须符合各自许可）；训练数据须 CC-BY-NC 4.0 公开；固定并公开随机种子；公开完整实验跟踪 | $2,290,000 奖池；一等 $800,000 | 提交解卷结果（tifxyz 网格 + 墨迹渲染），须集成于 VC3D | 流水线须可复现；获奖前须以宽松许可在 GitHub 公开 | **可判定**（奖项最高，但周期长、任务为数字重建，非本项目能力匹配） |
| | **O004** | AI Agents for RAN Challenge（ITU） | ✅ 200 | 抓取字节 | — | — | Open to all；个人或至多 4 人团队 | 强制 Qwen3.6-35B-A3B 基座；Giulia 交互式网络仿真器；每任务限制仿真次数 | 页面标 EUR 30,000（另 10,000 Zindi points） | 提交 solution files（答案 + 执行轨迹），20 题 | 数据共享 CC-BY-SA 4.0；前 10 名交代码审查 48h；禁跨账号共享代码 | **可判定**（Agent 主题吻合，但**强制基座模型**，与本项目模型栈冲突 ⇒ 实质受限） |
| | **O005** | TelcoRetrieve Challenge | ✅ 200 | 抓取字节 | — | 2027-01-13（提交关闭） | 对所有人开放；个人或团队 | RAG；生成器 Gemma 3n E4B instruct 与 OTel embedding/reranker 固定；可微调或改检索；须附完整 prompt | EUR 25,000 奖池；前三名现金 + MWC 通行证 + 至多 EUR 1,500 差旅 | 提交答案（含引用来源）；<80% 准确率取消资格 | TelcoRetrieve 以 Apache 2.0 发布；须公开外部数据集来源/版本/许可 | **可判定**（RAG 吻合，但**生成器固定**，微调空间受限） |
| | **O006** | Santa 2026 · The Elf Calculator | ⚠️ 页面为 JS 渲染 + reCAPTCHA（**未绕过**）；经公开检索取官方时间线 | 检索快照 | 2027-01-21 23:59 | 2027-01-28 | Kaggle 账号参赛 | 代码型：写程序用 + - x / 生成目标数 | USD 50,000 奖池；一等 $12,000 | 提交程序代码 | Kaggle 标准条款（rules 页全文未取得） | **可判定**（截止 2027-01-21，但**报名在两周内截止**，且需在 Kaggle 侧完成参赛主体登记） |
| | **O007** | AMD Global Physical AI Behavioral Safety | ⚠️ 抓到的是 AMD 站点导航壳，正文未取得 | 不可达 | — | — | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | **`UNKNOWN`** —— 正文未取得 |
| | **O008** | Dis-Chem Product Data Enrichment | ✅ 200（+ rules 页） | 抓取字节 | — | 2026-12-13（阶段提交） | Open to all；个人或至多 4 人团队 | CV + LLM + NLP + RAG | USD 5,000 | Phase 1 提交 10 个产品信息字段；每日 2 次共 20 次 | 前 10 名交代码审查 48h；禁跨账号共享 | **可判定但须 `HOLD`** —— **截止过近（7 天）**，无法完成技术基线 |
| | **O009** | Squares in Squares | ⚠️ JS 渲染 + reCAPTCHA（未绕过） | 不可达 | — | 2027-07-11（Kaggle 官方时间线指向的最终截止；二手来源另记 07-18） | Kaggle Playground 竞赛（Kaggle 标准参赛条款；细则未取得） | UNKNOWN | USD 50,000 奖池（一等 US$12,000；来源为检索快照指向的官方 prizes 页） | UNKNOWN | UNKNOWN | **`UNKNOWN`** —— 官方页未取得 |
| | **O010** | Starlight Arena | ✅ 200（rules 页） | 不可达 | — | — | 每人一个账号；免费参赛 | UNKNOWN | USD 50,000 奖池；支付条款见 prize terms（未取得） | 提交 break；练习局不计分 | 规则含「你的数据」专节（全文未取得） | **可判定但须 `HOLD`** —— **支付条款与数据/IP 条款未取得**，且截止过近 |
| | **O011** | OMNI TOKYO 2027 | ✅ 200（日文官方公告） | 抓取字节 | — | 2027-01-01 16:59:59 JST | 事前登记制；入场免费 | 要求使用生成式 AI 制作影像 | 登记记 500,000 JPY（官方页奖金明细未取得） | 事前登记 + 作品投递 | UNKNOWN | **可判定但须 `HOLD`** —— **IP/许可条款未取得**，且奖金明细未复核 |
| | **O012** | Flick AI Film Festival 2027 | ✅ 200 | 不可达 | — | — | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | **`UNKNOWN`** —— 页面为目录站，未取得官方规则正文 |
| | **O013** | WSDM Cup 2027 · Agentic Search | ✅ 200 | 抓取字节 | 2026-12-27（UTC+8 报名 + 中期提交同时截止） | 2027-02-05（UTC+8 最终提交） | 团队参赛 | 提交方法（检索/组合/改编历史轨迹）给固定 agent；同一 agent 框架/指定模型配置/环境工具；覆盖 ALFWorld/WebShop/HotpotQA | USD 10,000：Gold 1x3000 / Silver 2x2000 / Bronze 3x1000 | 提交方法 + 隐藏测试集评测 | 公共轨迹语料可建索引；可自采数据训练 | **可判定**（Agent 主题高度吻合；**日期未复核**） |
| | **O014** | WSDM Cup 2027 · Writing Agents for Community Notes | ✅ 200 | 抓取字节 | 2026-11-11 报名开放 | 2027-02-05（评分窗口 Dec 12 – Feb 5 结束） | 团队参赛 | 每队一个 agent 对接线上 AI Note Writer API；竞赛专属上限 65 条/日 | 现金奖池 $10k（最多 5 名获奖者）+ 每队 $500+ Grok / X API 额度 | agent 对线上 API 每日提交建议 | 依赖 X 平台线上 API；平台政策适用 | **可判定但须 `HOLD`** —— **依赖线上 API 且奖金非现金为主**；日期未复核 |
| | **O015** | Fall 2026 FutureEval Bot Tournament | ❌ 403（Metaculus 拒绝非浏览器访问） | 不可达 | — | — | UNKNOWN | bot-only 竞赛 | UNKNOWN | 提交预测 bot | UNKNOWN | **`UNKNOWN`** —— 官方页不可达；**但赛程已确认**（运行中，2027-01-06 结束） |
| | **O016** | Google Quantum AI · Verifiable Quantum Circuit Compilation | ⚠️ JS 渲染 + reCAPTCHA（未绕过） | 不可达 | — | 2027-01-13（登记 deadline_candidate 2027-01-13T23:59Z，deadline_type「报名及合并截止（另有阶段奖）」；官方时间线未取得） | **全球开放竞赛**（官方博客与检索快照表述：global open-competition）；无需量子物理背景 | **明确面向 AI Agents**：官方标题即「Google Quantum AI Launches $150K Kaggle Competition to Compress Fault-Tolerant Quantum Circuits Using AI Agents」；提交 zip（invsqrt.kmb/kmx、dqi.kmb/kmx、dfthcsos/ 目录）；可用开源库 kickmix（Qualtran）构建候选 | USD 150,000 总奖池（官方博客与检索快照一致） | UNKNOWN | UNKNOWN | **`UNKNOWN`** —— 官方页未取得 |
| | **O017** | 国际工程智能大赛 · CAD2BIM（天池） | ⚠️ 抓到天池导航壳，竞赛正文未取得 | 不可达 | — | — | 天池中国站账号体系（页面提供中国站/国际登录） | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | **`UNKNOWN`** —— 官方页正文未取得 |
| | **O018** | Twilio Voice AI Hackathon | ✅ 200（+ rules 页） | 抓取字节 | 2026-12-01 09:00 PT（与提交期同起） | 2027-01-25 17:00 PT | 居住地成年年龄的个人 / 合格个人组成的团队 / 已注册成立的组织；须指定 Representative | 开放：可用任意编程语言、框架、AI 模型、API、数据集、开发工具（AI 段未逐字取得） | UNKNOWN | 提交项目（Devpost 流程） | 提交即构成对官方规则的合同；排除受美国 OFAC 全面制裁国家/地区居民与组织（巴西/魁北克/俄罗斯/克里米亚/古巴/伊朗/朝鲜等）及推广方相关方 | **可判定**（资格开放、期限充裕；**但 IP/产出归属条款未逐字取得** ⇒ 严格说仍须 `HOLD` ⇒ 归入 `HOLD` 组） |
| | **O019** | NFL Big Data Bowl 2027 | ⚠️ JS 渲染 + reCAPTCHA（未绕过）；经公开检索取官方 prizes/timeline | 检索快照 | — | 2027-01-06（最终提交） | Open Track「No eligibility restrictions for entry」；另有大学组赛道 | 传感器数据分析 + 提交报告（评委评审） | 总额 USD 100,000；Open Track $45,000（Finalist $10,000x3、Runner-Up $5,000x3 等） | 提交分析报告（附 notebook / 代码附录） | 报告须可复现；NFL + Kaggle 条款 | **可判定**（**资格无限制**，但为**报告评审赛**，非代码/Agent 赛，与本项目研发主线不符） |
| | **O020** | GenAI for Good · Cities Edition（Phase 1） | ✅ 200（+ rules 页） | 抓取字节 | — | 2026-12-13（技术评估结束） | Open to all；个人或至多 4 人团队 | NLP / 生成式 AI / QA；Phase 1 为技术评估 | USD 40,000 | Phase 1 技术提交 | 前 10 名交代码审查 48h；禁跨账号共享 | **可判定但须 `HOLD`** —— **截止过近（8 天）**；主办方为 IEEE Humanitarian Technologies × UNDP |
| | **O021** | Underwater Vessel Noise Challenge（法国驻南非使馆） | ✅ 200（+ rules 页） | 抓取字节 | — | 2026-12-13 11:30 UTC（预测提交关闭） | Open to all；个人或团队 | 预测/分类/特征工程/时间序列；提交研究报告 PDF + 可运行代码 | USD 5,000 | 预测（sample_submission.csv，每 ID 一个 0~1 数值）+ 研究报告 PDF + 代码（各 <=10MB） | 须列依赖版本与外部数据集来源/版本/许可 | **可判定但须 `HOLD`** —— **截止过近（7 天）**，且为信号预测赛，非本项目匹配 |
| | **O022** | 知乎知学堂 · 复杂表格识别与内容理解（天池） | ⚠️ 抓到天池导航壳，竞赛正文未取得 | 不可达 | — | — | 天池中国站账号体系 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | **`UNKNOWN`** —— 官方页正文未取得 |
| | **O023** | NIH–NASA QuSAFE Challenge | ✅ 200（2.4 MB，官方站） | 不可达 | — | — | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | **`UNKNOWN`** —— 站点可达但**关键条款未提取**（奖金量级异常大，须专门核） |
| | **O024** | MACHINE AGE · Global AI Building | ✅ 200（+ rules 页） | 不可达 | — | — | 全球开放；个人或至多 5 人；须年满 18 或监护人同意；一人一队 | 开放：可用任意编程语言、框架、AI 模型、API、数据集、开发工具；开源与第三方服务均允许（须遵守各自许可与条款） | UNKNOWN | 提交项目 | 须为原创工作；禁抄袭/复制项目/虚假贡献陈述 | **可判定但须 `HOLD`** —— **奖金数未确认**，且赛制为 90 天制（绝对截止日未取得） |

---

## 2. D09 六项的**系统性缺口**（跨 24 条汇总）

| D09 核查项 | 可从公开页取得的条数 | 缺口性质 |
|---|---:|---|
| 官方页面 | **21 / 24**（O002、O015 直接 403；O007/O012/O017/O022 抓到导航壳或目录站） | 站点反爬 + 部分为目录站/壳页 |
| **报名 / 注册截止** | **13 / 24** | 多数条目的登记 `deadline_candidate` **并非报名截止**（登记 `deadline_type` 已自述多为「最终提交截止 / 阶段奖节点 / 赛程结束」）⇒ 本调查另立 `registration_deadline` 字段，未取得的记 `—` |
| **最终提交截止** | **15 / 24** | Kaggle 4 条经**检索快照**取官方时间线；O002 由**官方 API** 确定为 2026-12-22T11:00Z；O007/O010/O012/O015/O017/O022/O023/O024 未取得 |
| 参赛主体 | **17 / 24** | 天池 2 条需按平台账号体系判定；O002/O007/O012/O015/O017/O022/O023 未取得 |
| **AI 使用与内部 Agent 团队** | **11 / 24**（O003/O004/O005/O010/O013/O014/O015/O018/O024 有明文；O001 为核心设定；O011 要求生成式 AI） | **13 条无 AI 条款明文**——D09 显式点名项，本项目最关键：若允许内部 Agent 团队参赛，则「ROI 研发组织以团队身份参赛」在资格上成立；若禁止或限制，Track B 的可行性前提不成立 |
| 支付 | **13 / 24** | Kaggle 4 条 + O002/O007/O011/O012/O017/O022/O023 未复核；O010 的 prize terms 未取得 |
| 提交方式 | **15 / 24** | Kaggle 4 条 + O002/O007/O011/O012/O017/O022/O023 未取得 |
| **IP / 许可** | **9 / 24**（O003 CC-BY-NC 4.0、O004 CC-BY-SA 4.0、O005 Apache 2.0、O001 开源依赖/自托管赛道、O021 须列外部数据许可、O010 数据专节未取全文、O011 未取得） | **15 条无 IP/许可明文**——直接决定**成果归属**与**能否与本项目资产合并** |

**取数路径分层**（复核者可据此判断哪些引用可自行重取）：`fetched_bytes` **11** 条（抓取到官方页字节，引用句可逐字复现）· `official_api` **1** 条（O002，Codeforces 官方 API）· `search_snapshot` **2** 条（O006、O019；官方页为 JS 外壳且 API 401，**未绕障** ⇒ 字段取自检索快照指向的官方页，非本轮抓取字节）· `unknown` **10** 条（无任何可引用字段）。

**最严重的两条缺口**（均为 D09 显式点名项）：
1. **AI 使用与内部 Agent 团队**：13/24 无明文。对本项目最关键——**若允许内部 Agent 团队参赛，则「ROI 研发组织以团队身份参赛」在资格上成立**；若禁止或限制，Track B 的可行性前提不成立。O015 明确为 **bot-only** 竞赛（最接近「Agent 团队」形态），是**最值得深挖的一条**，但官方页 403 不可达。
2. **IP / 许可**：15/24 无明文，直接决定**成果归属**与**能否与本项目资产合并**。

**登记值本身的可靠性**：本轮发现**登记的 `deadline_candidate` 有 1 条实质有误**（O009 记 2027-01-17，实际最终截止在 2027-07；其 `deadline_type` 自述「阶段奖节点，非最终截止」已隐含此风险）⇒ 登记表的 `deadline_candidate` **不可直接当作最终截止使用**，须逐条按 `deadline_type` 解读。

---

## 3. 本轮的**不做**与**边界**

1. **未登录、未注册、未提交、未付费**（B2 边界：`AGENTS.md:4`、`D11`）。
2. **未绕过反爬**：Codeforces、Metaculus 的 403 与 Kaggle 的 reCAPTCHA **原样记录为「页面不可达」**，未使用任何绕障手段；该 5 条的状态据此记为 `UNKNOWN`。
3. **截止字段拆分**：登记的单一 `deadline_candidate` **语义不统一**（其 `deadline_type` 显示各条分别为「报名截止 / 最终提交截止 / 赛程结束 / 阶段奖节点」）⇒ 本调查拆为 `registration_deadline` 与 `final_submission_deadline` 两字段，各自带来源；**未取得的记 `—`，不合并、不推算**。
4. **未写入第 3 轮已冻结工件**：`ROI_R12_Opportunity_Registry.json` **字节未动**（sha256 `74febaa0…`）；本文件为新增记录。
5. **不判定 `OI-15` 的关闭**：`OI-15`（WP07 公共机会调查，`HOLD`）的关闭须由**独立复核者**按 B5 §4 G-E1 独立重裁；本文件只是**委托方一侧**的调查结论。
6. **不构成主攻决定**：D11 Track B 规定技术基线需 **G2** 后授权、外部提交需 **GX**；§0 的主攻建议**只是调查结论的排序**，不是决定。
7. **不升任何证据状态**：70 条检查仍 69 `PASS_REPORTED` + 1 `INCONCLUSIVE`，0 `VERIFIED_PASS`；本文件不改变任何工件字节、证据状态或门禁结论。
8. **本页不是可复算的登记**：抓取原始 HTML 留存于 `/tmp/wp07/raw/`（**临时目录，非工程目录**）；**结论的原始证据以官方页面 URL 为准**——第三方可按 §1「页面依据」列的引用句自行复算。

---

## 4. 关联记录

| 文件 | 关系 |
|---|---|
| `reviews/OWNER_DECISIONS_2026-12-06_v1.1.md` | B2 授权依据（§2.2）与本调查的边界来源 |
| `reviews/OWNER_PENDING_DECISIONS.md` | §B 的 B2 行（本调查即其解除的阻断）；E.4 追记指向本文件 |
| `reviews/ROUND5_VERDICT_LEDGER.md` | §4.5.6 的 B2 行（「调查尚未执行」⇒ 现已执行，结论见本文件） |
| `reviews/OPEN_ITEMS_ATOMIC_v1.3.md` | `OI-15`（WP07 公共机会调查，`HOLD`）的**现行口径**——**字节未动**，其关闭权归独立复核者 |
| `round3/ROI_R12_package/ROI_R12_Opportunity_Registry.json` | 被调查的 24 条候选（**只读引用**，sha256 `74febaa0…`） |
| `round3/TRS_v0.9.0-rc2/D09_Economics.md` | 核查字段口径（官方页面 / 有效期限 / AI 使用及内部 Agent 团队 / 参赛主体 / 支付 / 提交方式 / IP）与「不明确则 HOLD 或换赛」「只选一项主攻现金机会」 |
| `round3/TRS_v0.9.0-rc2/D11_Implementation.md` | WP07 行（公开只读调查 / G0 授权后可并行 / UNKNOWN 则 HOLD / 不自动参赛注册提交）；GX 行（提交需另行授权） |
| `round3/TRS_v0.9.0-rc2/AGENTS.md:4` | 授权边界原文（未获授权不得安装/全局改配置/付费/外部写入/注册/参赛） |
