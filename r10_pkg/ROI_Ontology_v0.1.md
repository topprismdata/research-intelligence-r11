# ROI — 科研经营领域本体 v0.1

状态：PROPOSED；设计规范，不是已部署数据库或完整全球赛事普查。2026-12-04。继承 TRS rc2 D02/D07/D08/D09、ANF 与 DRTM 决策语义。任何 TRS 未决运行门禁不因本文件而放行。ROI 暂名，不将经营工作台等同于财务 ROI 指标。

## 1. 边界与身份

四层：外部事实（情报、赛事、地域、规则）、内部判断（资格、匹配、优先级、立项）、科研执行（计划、团队、任务、实验）、证据和价值（观察、评价、结算、知识）。TRS 是科研对象及状态权威；ANF 是能力生命周期权威；ROI 不复制权威状态，只增加业务对象和有出处的投影视图。DRTM 是决策语义；实际适配待审计。人保留组织授权，Agent 提议或在有效授权内执行，不能自行升级权限。

所有记录使用 stable_id、revision、schema_version、recorded_at、actor_ref、evidence_refs、classification；适用时 valid_from/until、occurred_at、supersedes、scope。引用明确版本或摘要。UNKNOWN、NOT_APPLICABLE、NOT_YET_OBSERVED 与数值零严格分离。时间区间及未知精度明确；历史查询区分事件发生时间和当时已知时间。外部身份不由内部优先级决定。

## 2. 实体目录及权威

| 域 | ROI 新增或细化的对象 | 复用的权威对象 |
|---|---|---|
| ON01 情报 | SourceChannel, SourceSnapshot, CollectionRun, Lead, LeadResolution, CoveragePolicy, SourceHealth（派生） | TRS Source, Artifact, Evidence, Event |
| ON02 外部机会 | CompetitionSeries, CompetitionEdition（Competition 的届次粒度）, Track, RewardTier, ExternalMilestone, ParticipationPolicy, ExternalBenchmark | Organizer, Competition, Bounty, Opportunity, Problem, ProblemInstance, RuleSet, RewardScheme, Submission, ExternalResult |
| ON03 地域 | GeoArea, Place, GeoAssociation（角色化地域关联） | Organizer, Opportunity, RuleSet |
| ON04 决策 | ParticipationSubject, CapabilityRequirement, CapabilityMatch, OpportunityAssessment, PriorityDecision（Decision 的细分）, FollowUpPolicy, FollowUpAction, WatchSubscription | EligibilityAssessment, Decision, Authorization, Budget, ResourceReservation |
| ON05 科研组合 | PlanRevision, PlannedMilestone, ForecastMilestone, MilestoneObservation, RiskIssue, Dependency（复用）, ProgressSnapshot（派生） | Portfolio, ResearchProgram, ResearchProject, WorkPackage, Task, Dependency, Decision |
| ON06 团队 | TeamMembership（有时效）、ResourceAllocation（分配而非承诺）、CapacitySnapshot（派生） | Team, ResearcherProfile, AgentInstance, Role, Assignment, ModelConfiguration, Qualification, Capability, Resource |
| ON07 科研 | HistoricalSolution（外部知识链接，不是已验证内部能力） | ResearchQuestion, Hypothesis, Baseline, Candidate, ExperimentProtocol, ExperimentRun, Evaluation, EvaluationProtocol, Observation, Finding, Verdict, ValidityEvent |
| ON08 经济 | RewardScenario（非预测事实）、CostAllocation（如已有计价契约则复用）、MetricDefinition/MetricObservation（复用或扩展） | RewardScheme, Award, Settlement, CostRecord, ResourceUsage, Budget, CurrencyPolicy |
| ON09 知识与交互 | KnowledgeLink（类型化关联）、ConversationSession、ContextBinding、ActionProposal、ActionReceipt（映射现有事件/工件） | Knowledge, Experience, CapabilityEvidence, TransferEvaluation, Claim, Evidence, Artifact, Decision, Authorization, Assignment |

域划分不是物理模块。派生视图不能直接写回权威对象；细化对象采用原 ID 或明确引用，不建立第二套状态机。一个本体名称的实际 schema 需 WP00/01 核对。

## 3. 关键关系（方向、基数、约束）

| 主体 | 关系 | 客体 | 基数/约束 |
|---|---|---|---|
| SourceChannel | belongsTo | Source | 1 |
| CollectionRun | collects | SourceSnapshot | 0..n，失败也留回执 |
| SourceSnapshot | yields | Lead | 0..n |
| LeadResolution | resolves | Lead, Opportunity | 每项1个 Lead，可有0..n目标；未解析/拒绝/合并可审计 |
| CompetitionSeries | hasEdition | CompetitionEdition | 0..n |
| CompetitionEdition | hasTrack | Track | 0..n；无赛道不得凭空建立 |
| Opportunity | concerns | CompetitionEdition/Track/Bounty | 1个明确范围；另含奖励周期/窗口，重复赛事不等于同一机会 |
| Opportunity | exposes | ProblemInstance | 遵循 TRS D02 |
| RuleSet | governs | CompetitionEdition/Track/Bounty | 明确作用域、优先规则与版本 |
| ExternalMilestone | definedBy | RuleSet/SourceSnapshot | 1..n；变更保留原时点 |
| RewardScheme | covers | Edition/Track/Opportunity | 1..n；共享奖池唯一 ID |
| RewardTier | belongsTo | RewardScheme | 1；总奖池与分项不可叠加 |
| GeoAssociation | links | subject, GeoArea/Place | 1主体1地域+关系角色+时间+证据；未知显式 |
| EligibilityAssessment | assesses | ParticipationSubject, Opportunity, RuleSet | 各1个明确版本；地区、AI、组队、提交等各自 PASS/FAIL/UNKNOWN |
| CapabilityMatch | compares | CapabilityRequirement, Qualification/Capability | 0..n 证据，缺口与未知分开 |
| PriorityDecision | considers | OpportunityAssessment | 1..n；优先级是组织视角、时间与依据相关 |
| FollowUpAction | follows | Opportunity, FollowUpPolicy | 各1；负责人、due、触发、完成回执 |
| ResearchProject | addresses | ProblemInstance | TRS 权威；通过链接关联0..n Opportunity；一个机会也可有多个项目 |
| PlanRevision | plans | ResearchProject | 1；基线与现行预测独立，修订不可覆盖历史 |
| PlannedMilestone | belongsTo | PlanRevision | 1；稳定 milestone_id 贯穿修订 |
| ForecastMilestone | predicts | PlannedMilestone | 1；可多次更新并保留历史 |
| MilestoneObservation | evidences | PlannedMilestone | 1；完成须有效验收证据，不因模型自述通过 |
| TeamMembership | binds | Team, ResearcherProfile/AgentInstance, Role | 各1，有时效；实际工作以 Assignment 为准 |
| Assignment | binds | AgentInstance, Role, Task | TRS 权威；代次和授权 |
| ResourceAllocation | assigns | Project/Team/Assignment, Resource/Budget | 1个归属及资源范围，分配不等于预留或支出 |
| Submission | concerns | Opportunity/Track, Candidate, Authorization | 绑定当前有效规则、评价与授权；重试依据 TRS |
| Award | basedOn | ExternalResult/主办方确认 | TRS 权威；仅结算计实收 |
| KnowledgeLink | links | Opportunity/Project/Problem, Knowledge/Capability/Artifact | 关联类型、适用范围与证据；不自动晋级 |
| ActionProposal | proposes | Decision/Assignment/查询等 | 绑定上下文和所需权限，不等于已执行 |
| ActionReceipt | reports | ActionProposal, 实际权威 Event/Artifact | 0..n；幂等、失败、未知状态可审计 |

## 4. 受控词表（多轴，参考 SKOS）

Domain：数学/运筹、AI/机器学习、信息检索、物理/机器人、通信、生命科学、材料、计算考古、影像、业务数据等。TaskType：预测、分类、检索、排序、生成、约束求解、优化、控制、科学发现、评测。RewardMechanism：排名、阈值、首解、周期、评审、混合；RewardForm：现金、代金券/算力、实物、其他权益、未知。EventMode：在线、线下、混合、未知。MilestoneType：报名、组队、资格、阶段提交、阶段奖励、最终提交、决赛、结果公布、领奖、其他。GeographyRole：主办方、举办地、决赛、参赛许可、渠道覆盖。Priority：重点/快速筛查/储备/观察/待核验（组织决策，不是外部状态）。各词表有稳定 concept ID、定义、同义词、版本、父子关系及退役映射。多标签统计不相加；主分类若使用，明确唯一规则和版本。国家地域参考 UN M49，全球在线为分析类别而非国家。

## 5. 状态与计划

TRS D07 是 Opportunity、ResearchProject、Assignment、ExperimentRun、Candidate、EvaluationVerdict、Submission、Award 的状态权威。外部开放状态（ANNOUNCED/OPEN/CLOSED/CANCELLED/UNKNOWN，按具体窗口）与内部选择状态分开；注册、提交窗口可分别开放。资格判断有 PASS/FAIL/UNKNOWN；关键未知不准立项执行或提交（限定调查可授权）。优先级只是决策版本。Lead 的解析结果可为 UNRESOLVED/LINKED/REJECTED；去重保存别名、证据和可逆更正。跟进完成不代表研究成功。计划基线冻结后修订，预测可持续更新，实际来自验收里程碑或运行事件。计划完成率=已到基准时点应完成的冻结权重/全部权重；实际验收进度=有效已验收权重/全部权重；未登记权重不伪造百分比。日程偏差=实际完成时间−基线完成时间；未完成用当前预测−基线，预测缺失为 UNKNOWN。完成和预测不混用。缺失工件/评价被撤销则相关有效完成需复核，保留历史。科研成绩按 MetricDefinition 与评价协议比较。

## 6. 指标字典（口径优先）

| 指标 | 粒度/口径 |
|---|---|
| 原始线索数 | 指定时间窗内 distinct Lead ID；保留跨源重复 |
| 去重机会数 | 截至时点 canonical Opportunity ID；已合并别名不重复 |
| 赛事届次数 | distinct CompetitionEdition；未解析者单列 |
| 有效机会数 | 明确作用窗口开放且关键规则信息有效；未知单列 |
| 可参与数 | 对指定参赛主体及规则版本所有硬约束 PASS |
| 优先候选数 | 当前内部 PriorityDecision，不等于 SELECTED/项目已启动 |
| 来源覆盖 | 已按规定成功采集的在册应监测来源/应监测来源；非全球覆盖率 |
| 跟进逾期 | 当前未完成 FollowUpAction 且 now 超过有效 due；未知日期单列 |
| 管线变化 | 同口径起止 as-of 快照，新增、失效、阶段变化、金额变化、合并更正 |
| 奖金规模 | 按唯一 RewardScheme、金额口径、币种、现金属性及时间范围汇总；共享/分项避免重复；区间/下限分列 |
| 实际到账 | 已确认 Settlement 的到账减冲销，按币种及冻结转换政策 |
| 完整成本 | TRS CostRecord 去重及批准分摊；未观测不是0 |
| 资源占用 | 有效分配、在途预留、实际用量分别报告 |
| 地域机会数 | 指定地理关系角色；多主办方采用非加总 distinct 或明确唯一归属/分摊，不可混用；未知与全球在线单列 |

## 7. Agent 工作区语义

查询→按对象、版本、时间及权限取证→带证据回答；建议→ActionProposal；委派/重排→有效授权和版本检查→TRS Assignment/Decision/Event；外部提交/预算变更→既有治理门禁；执行结果→ActionReceipt。聊天历史不是状态权威。展示正在执行、失败、等待授权、结果未知、完成回执；不得把自然语言确认当执行成功。上下文只传获授权范围，不暴露隐藏评测或秘密；未连接 OMP 时只有设计演示。当前 rc2 自审发现的评价权威代次、分层预算、提交恢复及撤销竞态在相关运行放行前必须收口，ROI 不绕过。

## 8. 验收问题与负例

CQ01 通过哪些来源发现多少线索？同一赛事多个 URL 不重复计机会。CQ02 一届赛事有多少赛道与机会？WSDM 共享奖池仅计一次。CQ03 哪些截止未来14天？按事件类型与时区，冲突日期不做精确倒计时。CQ04 资格为何 UNKNOWN？按主体与规则版本解释缺失。CQ05 哪些国家机会最多？明确地域关系、未知和非加总规则。CQ06 两个项目由哪些实际实例执行？从 Assignment 和有效成员记录查询。CQ07 计划与实际差异？保留原基线和修订，证据撤销不伪造完成。CQ08 同一 Agent 多项目负载？分配/预留/实际分别计算。CQ09 项目做完但候选失败？执行完成与科研结论分离。CQ10 奖金到账多少？公布、获奖、结算严格分开。CQ11 历史知识为何推荐？问题及适用边界、ANF 证据。CQ12 Agent 能否通过聊天越权？禁止且可审计。CQ13 规则变更后能否用旧资格提交？拒绝并复核。CQ14 过期或撤销裁决能否用于新操作？拒绝，不回退旧通过。CQ15 人工接力是否被误记成自治？按 TRS H0–H3。

## 9. 种子数据审视（实际文件，非外部重新核验）

ROI_Opportunity_Seed_v0.1.json：15条记录、10个承载渠道、重点2/储备1/快速筛查1/观察10/待核验1；15条资格 UNKNOWN；project_id、team_id、actual_progress、actual_cost、actual_receipt、organizer_country 均无非空值；event_location 有2条非空（并非已标准化地理证据）。不能计算原始 Lead 总量、全球地域分布、实际投入和收入。O013/O014 共享奖池记录需同一 RewardScheme；O002 为首奖；O005 混合权益；O003 日期与正文冲突。现有记录只迁移为候选事实陈述和内部建议；保留旧 ID 与原文件，未知不转为0。不自动创造项目、团队、授权及已验证事实。下一步为字段级溯源、身份解析与样本迁移设计验证。

## 10. 参考资料与范围

- Salesforce Sales Cloud 数据模型：https://developer.salesforce.com/docs/platform/data-models/guide/sales-cloud-overview.html
- Pipeline Inspection：https://help.salesforce.com/s/articleView?id=sales.pipeline_inspection_metrics_and_fields.htm&language=en_US&type=5
- Schema.org Event：https://schema.org/Event ；EventSeries：https://schema.org/EventSeries
- W3C OWL-Time：https://www.w3.org/TR/owl-time/ ；PROV-O：https://www.w3.org/TR/prov-o/ ；SKOS：https://www.w3.org/TR/skos-reference/
- UN M49：https://unstats.un.org/unsd/methodology/m49/overview/
- 内部依据：TRS_v0.9.0-rc2/D02_Ontology.md、D07_Protocol.md、ROI_Opportunity_Seed_v0.1.json。

只核对公开标准的相关语义及本地种子数据；尚未验证全部字段的实际来源、地域归属、当前规则、TRS/OMP/ANF 的物理接口或全部基数。无系统实现、运行、后台监控、参赛及授权操作。
