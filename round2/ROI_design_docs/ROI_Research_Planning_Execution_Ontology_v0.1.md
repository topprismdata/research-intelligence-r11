# ROI R04 — Research Planning & Execution Ontology v0.1

状态 PROPOSED；2026-12-04。设计资产，非已开发系统、真实立项、团队分派或执行授权。继承 ROI_Ontology_v0.1 ON04–ON09、ROI_Market_Intelligence_Ontology_v0.1 与 TRS rc2 D02/D06/D07/D08/D09/D10/D12；rc2 自审的运行阻断继续有效。伴随 ROI_Execution_Demo_v0.1.json：完全合成的未来场景，只用来验证显示及统计语义，不与生产台账合并。当前15条种子记录全部资格 UNKNOWN，project_id/team_id/actual_progress/actual_cost/actual_receipt 均为空，不得自动生成实际项目或实际值。

## 1. 经营问题与权威划分

CQ-P01 选中机会之后，何时成为获授权科研项目？CQ-P02 哪些工作按原计划应完成，哪些确实完成？CQ-P03 下一关键节点能否按时交付？CQ-P04 谁承担工作、谁实际执行、谁有资格验收？CQ-P05 进度落后由何事件造成，是否影响交付？CQ-P06 资源不足时如何形成可比较纠偏方案？CQ-P07 工作完成与科研发现为何不同？CQ-P08 规则变更、评价撤销、任务替换如何影响当前状态与历史分析？CQ-P09 如何查询过去某时点当时可知的信息？CQ-P10 如何让 Agent 在业务页面查询、建议、获授权执行并显示真实回执？

五条独立进度线：工作计划、科研进展、资源投入、交付准备、经济结果。不得综合成未经定义的一个百分比。Project、WorkPackage、Task、Dependency、Assignment、ExperimentRun、Candidate、Evaluation、Verdict、ValidityEvent、Decision、Authorization、ResourceReservation、ResourceUsage、CostRecord、Submission、Award、Settlement 等复用 TRS 权威；知识/能力复用 ANF。ROI 不写入另一套业务状态机。下列新对象是经营语义或只读投影，不意味着独立数据库、服务或软件模块。DRTM 适配待 WP00，未验证前采用明确约束与决策记录。

## 2. 实体与关系（逻辑契约）

通用记录字段沿用 ROI 总本体：stable_id, revision, schema_version, recorded_at, actor_ref, evidence_refs, classification；按需 occurred_at, valid_from/until, supersedes, scope。所有版本/摘要引用可解析；时间使用 UTC + 原始时区/精度，日精度不造时分秒；UNKNOWN 与 0 / NOT_APPLICABLE / NOT_YET_OBSERVED 区分。

| 对象 | 定义及关键字段 | 关系 / 基数 / 权威 |
|---|---|---|
| ResearchProject | 已定义目标、研究范围、预算与终止条件的内部项目 | TRS；一个项目关联1..n ProblemInstance、0..n Opportunity；批准前 PROPOSED，不能等同正式执行 |
| PlanTemplate | 按任务族复用的计划结构与验收类别，非实际计划 | 0..n PlanRevision 可由模板派生；必须按真实任务裁剪 |
| PlanRevision | 某项目的范围、工作分解、日历、资源假设与验收标准的不可变版本 | 属于1 Project；含1..n 计划项；引用前版、变更理由、批准裁决/授权、effective_at；草案不成为有效基线 |
| PlanItem | 计划内 Task/WorkPackage/Milestone 的版本化引用，不复制执行对象 | 1 PlanRevision、1 underlying object；stable plan_item_key 跨版对应；start/finish, duration range, remaining estimate, resource demands, dependency refs, completion rule |
| BaselineSelection | 计划版本被正式指定为基线的决定（可映射 TRS Decision） | 1 Project+1 PlanRevision+1 Decision/authorization；原始 B0 不覆盖，当前批准基线 Bk 按明确替代链选择；不得按最新文件名选择 |
| PlannedMilestone | 可判定交付节点，不是工时估计 | 1 Project，0..n PlanItem 版本引用；scope, acceptance_ref, required outputs/dependencies, optional weight；跨版本 identity；里程碑自身零持续时间，验收工作单独列任务 |
| ForecastMilestone | 对里程碑预计可验收时点的预测 | 1 milestone+1 plan rev+as_of+evidence/assumptions；可给最早/基准/最晚情景，非校准概率；数据不全 UNKNOWN；可追加不可覆盖 |
| MilestoneObservation | 实际发生的开始/交付/验收/撤销观察 | 1 milestone，0..n events；actual_at、recorded_at、artifact refs、verdict refs、scope；实际开始、工件交付、有效验收时间分开 |
| Dependency | 工作先后、数据、证据或资源约束 | 复用 TRS；1前置/1后续；type、lag、required evidence、hard/soft；硬前置缺失不运行；MVP仅 FS 硬依赖及明确事件门禁，其他类型待实际需要 |
| Activity | 业务时间线的观察/计划活动投影 | 1权威 Task/Event/Assignment/Run/Decision/Artifact 等引用；关联0..n业务对象；type、actor、due/occurred、recorded、visibility；不可写成第二套执行日志 |
| FollowUpAction | 机会或项目下一步需要完成的具体行动 | 1主要 scope、owner role、due/trigger、policy/decision、acceptance；执行时映射 Task/Assignment；无授权的建议仍为 proposal |
| RiskIssue | 尚未发生的风险 / 已发生的问题 / 已证实阻断 | type, impact, evidence, affected refs, owner, trigger, mitigation, review_at；状态历史与有效性独立；同因事件可关联多个项目而非重复成本 |
| VarianceObservation | 同一计划口径下的时间、工作或资源偏差（派生） | subject, baseline_ref, as_of, comparator_ref, metric, unit, delta, quality, cause_refs；事实与推测原因分开 |
| ChangeProposal | 对范围、计划、资源或方法的纠偏建议 | 1 current revision、0..n alternatives、impact refs、required auth、expected outcome；批准映射 Decision，不直接改计划 |
| ProgressSnapshot | 截至时点的工作/科学/资源/交付/经济投影 | 1 scope +1 metric definition/version + as_of/known_at + input refs；可重算；不是事实源 |
| ResourceAllocation | 计划分配，不等于实际资源承诺 | project/team/assignment、resource、time window、quantity/unit、policy；TRS ResourceReservation 才是承诺，Usage 是实际 |
| ContextBinding / ActionProposal / ActionReceipt | 业务交互与受控操作 | 复用 ROI ON09；绑定当前对象/版本/权限及 idempotency；receipt 引用权威事件，失败/未知不可冒充成功 |

关系补充：Opportunity 0..n Project（候选计划不等于获授权项目）；Project 1..n WorkPackage / Task（任务层级不能循环）；Task 0..n Assignment（顺序替换/明确并行，写责任按工件隔离）；Team 0..n Project（通过有效分派及成员关系表达，非静态唯一归属）；Milestone 1..n acceptance evidence requirements，完成条件允许 AND/OR（明确适用范围、不能事后更改）；Activity 可链接多个对象，计数使用 distinct canonical event；外部 ExternalMilestone 只由来源证据更新，与内部 PlannedMilestone 通过 targets/supports 链接，不被内部重新排期改写。

## 3. 从机会到执行的授权链

DISCOVERED/SCREENED 机会可获得限定调查授权；完成规则、参赛主体资格、能力、评价器、成本与时间核验后形成 OpportunityAssessment 和 Decision。PriorityDecision 重点不等于 SELECTED；SELECTED 不等于 ResearchProject AUTHORIZED。可先生成明确标为 PROPOSED 的项目/计划与角色需求，不触发实际分派。正式立项需有效 Research Contract、预算、授权、批准计划版本、团队资格及适用 TRS 门禁；PI 在授权内启动 ACTIVE。竞赛注册、组队、下载受限数据、正式提交各自检查有效权限；提交走 GX，不能由页面状态替代。历史/现有科研路径独立授权，不能冒充 TRS 验证成果。截止变化触发复查，不能自动扩大预算或授权；UNKNOWN/HOLD 时保留其他合法工作。关闭项目可有负结果或待结算奖励，不允许终态历史被覆写。

## 4. 计划与预测语义

B0=首次批准的冻结基线；Bk=当前正式批准基线（可为B0）；F(t)=基于 as_of 时点最新证据的预测；A(t)=实际事件及有效验收记录。原始计划、正式修订、预测、实际必须分别显示。计划变更记录旧/新 scope 与 dates、原因、影响、证据、申请者/批准者/授权和 revision；只有有效决定可选择新基线；批准改变范围后按新旧分母分别展示，不能用新分母改写旧报表。历史查询同时指定 as_of（业务时点）与 known_at（当时可知的登记时间）；迟到记录不倒填已知时间。当前证据更正应形成重述视图，而非篡改历史快照。

MVP 可复用 OpenProject 等工作包/依赖/基线能力，前提是 WP00/01 审计接口、版本、权限及数据权威；若 OMP/现有 Git 工件足够，仅做读投影。禁止先实现通用项目管理平台。时间计划先使用可审计 DAG/现成排程器：FS 前置、项目日历、角色/算力资源时间窗、外部截止、验收缓冲。关键路径只在依赖及持续时间完整时计算；资源约束可能改变可行日程，不能用无资源限制 CPM 声称可行。遇硬依赖环拒绝；等待外部信息为明确门禁/风险，不设置虚假固定完成时间。重复实验采用有界搜索任务+停止规则+新 run，不在工作 DAG 中制造无限循环。最早/基准/最晚情景须有依据；无校准数据不输出按时完成概率。

## 5. 进度及偏差指标

冻结指标版本、时区、日历、计数粒度、分子分母、证据范围、数据新鲜度和未知项。仅已批准计划可报告正式工作进度；拟议计划可显示排程而不报告执行完成率。对给定基线 B 的里程碑集合 M、正权重 w（预登记且不重复计父子项）：

- PlannedDue(t) = sum(w_i for baseline_due_i <= t) / sum(w_i). 这是里程碑到期权重比例，不是连续工时进度；没有分母/权重/必要日期则 UNKNOWN。
- Accepted(t,k) = sum(w_i for effective acceptance_i as of t and known at k) / sum(w_i). 只计已达到该里程碑验收标准的有效证据；已交付待验收不计。未知保管状态/覆盖不完整时展示已确认下界与未知权重，不伪造完整比例；若证据清单完整、明确无验收，则可计0。失败实验可以完成“提交有效负结果报告”里程碑，但不能完成“独立通过性能门槛”。
- ProgressGap = Accepted - PlannedDue，以百分点报告，两个分母必须一致；撤销可使当前完成率下降。计划缩减不能删除历史延期；终止/取消按明确 scope 与 disposition 分列。
- FinishVarianceActual = actual accepted_at - baseline_finish；未验收时只报告 forecast_finish - baseline_finish（ForecastVariance）；预测未知则 UNKNOWN，实际时间不能取最后一次运行或报告日期。日精度按同一业务日历算日差，瞬时时间按统一时区/单位；不得混用。
- DeadlineBuffer = external hard deadline - forecast delivery ready time（含独立验收与提交缓冲）；同一精度/时区才可算精确数。只有日期时显示自然日级差，非小时级承诺；有冲突或未知时不报告精确 buffer。
- OverdueWork = 未达到完成标准且有效 due 已过的任务/里程碑；已关闭或撤销单列；HOLD 不自动消除到期风险。分别显示计划基线到期与当前批准计划到期。
- Resource status = planned allocation, reserved, actual usage, forecast remaining, authorized limit（分别展示）；同一实际成本 ID 去重，跨项目共享资源经分摊而非重复记账。预算约束包括实际与未结算预留，父子额度与原子承诺依 TRS P008，工作台不得直接批准。
- Science status = 假设/候选/评价/发现及当前有效裁决；开发分数与正式分数分别绘制；不混合不同指标/协议/种子；失败/无结果单列。
- Economics = TRS 实收及成本独立；不能用奖金情景作为挣值。NASA EVM 仅作为范围/进度/成本联合管理参考；R01 无批准的成本加权工作基线不计算 CPI/SPI。即使后续采用 PV/EV/AC，也不是奖池、收入或日期差。

## 6. 活动与纠偏闭环

时间线按业务对象及权限合并 Task/Assignment/Event/ExperimentRun/Review/Decision/SourceSnapshot 等。已计划活动显示 due；实际活动显示 occurred_at；晚录/补录显示 recorded_at；持续运行显示最后心跳与陈旧度；外部不确定回执显示 UNKNOWN。事件类型最小词表：SOURCE_UPDATED、RULE_CHANGED、PLAN_APPROVED、ASSIGNMENT_CREATED/STARTED/DELIVERED/ACCEPTED、RUN_STARTED/COMPLETED/FAILED、VERDICT_ISSUED/INVALIDATED、RESOURCE_RESERVED/SETTLED、RISK_OPENED、DECISION_MADE、SUBMISSION_RECEIPT、AWARD_CONFIRMED、SETTLEMENT_RECORDED；映射 TRS 原事件，不另设可写业务状态。重复事件使用 source namespace + event id/version；消息重复不重复计算进度、费用或提交。过时 assignment generation 不更新当前状态。未接入不能显示“暂无活动”暗示完整覆盖。

FollowUpAction 有触发（外部事实变化、关键节点临近、前置完成、停滞、预算/授权、评价失效）、负责人角色、作用域、due/trigger、关闭标准、授权引用。下一步行动可为调查、执行、独立复核、风险处理、重排建议、HOLD/终止；不能在无事件、无合法下一步时空转。Agent 的自然语言建议仅生成 ChangeProposal/Decision 提议。经营纠偏流程：发现偏差→证据定位→影响分析（外部截止、关键路径、预算、资格、其他项目）→对比继续/重排/缩范围/替代/终止→依据授权选择→批准新计划/分派→核对实际回执→记录偏差后续结果。原因未核验标 HYPOTHESIS。缩范围不得降低正式评分、安全、资格要求。依赖裁决失效时，阻断新增相关操作，重评当前完成，历史保留；现有 TRS 权威代次及撤销竞态须在运行放行前收口。

## 7. 多项目与团队分派

项目计划以角色需求（领域、资格、工件、时间窗、资源、独立性）描述，不写虚构的运行实例。实际 Team Manifest 与 Assignment 使用 TRS D06：profile 稳定身份、instance 实际执行身份、role 职责、qualification 绑定模型/技能/工具/任务条件、assignment 当前分派。PI 负责研究协调，不成为正式验收签发者；独立评测设施不从 PI 获权。跨项目资源先核对单位、时间窗、实际设备容量及已承诺预算；本地统一内存、模型服务并发和远端配额须实测，不能把5个Agent当5台计算机。计划占用>可用容量应产生冲突；若容量未知则 UNKNOWN，不允许自动放行。先规则过滤与最小组队；只有证明手工/现有排程不足才评估 OR-Tools 等成熟工具。替换时保留旧分派历史、撤销写入权、核验资格及剩余资源，迟到结果不覆盖有效代次。

组合分析支持两至三个重点机会的并列视图：候选层（角色需求与拟议计划）、获授权项目层（实际实例与有效计划）、储备层（仅情报跟进）。优先展示所有共同资源的冲突及解决方案，而非分别优化每个项目。跨项目投入不超过同一授权预算；现有研究路径与 TRS 实验路径分别记账。单轮研发验证最多八周；外部报名/决赛/结算可跨研究轮次，必须独立记录，不能自动延长 R01。

## 8. 经营页面及 Agent 交互契约

| 页面 | 权威数据 | 必要交互 |
|---|---|---|
| 项目组合 | Project/Opportunity、有效计划、资源与风险投影 | 筛选、甘特比较、按风险/截止排序、下钻；候选不混入实际项目 |
| 项目工作空间 | Research Contract、Milestone、Task、Assignment、Evidence | 概览、计划与实际、活动时间线、团队、实验与成绩、资源成本、独立评价、交付及知识 |
| 计划与日历 | 外部 milestone、B0/Bk/F/A、依赖与日历 | 基线/当前计划切换、版本比较、路径、预测未知提示 |
| 跟进与异常 | FollowUpAction、RiskIssue、VarianceObservation | 我需要决策、已逾期、阻断、待授权、待验收；规则变化提醒 |
| 团队资源 | Team/Assignment/Qualification/Allocation/Reservation/Usage | 跨项目负载、可用/未知、替换提案；不直接写权限 |
| 历史复盘 | 冻结计划、实验、决策、结算及ANF记录 | 查询当时已知与现时重述、证据下钻、知识迁移边界 |

Agent Workspace 上下文：scope_type/id、plan/evidence revision、as_of、known_at、filters、authorization scope、可见证据引用。查询展示依据及刷新时间；分析输出 proposal 和比较方案；执行须在实际授权入口校验版本、权限、预算、评价有效性，并返回 action receipt；不得用 UI 绕过 TRS。页面端未接后端时仅为演示，显示未连接，禁止假造 Agent 回复或操作成功。审批、停止、恢复、外部提交需经真实受控入口；具体适配待 WP00。无需新 Agent runtime 或聊天状态作为业务权威。

## 9. 验收场景（设计，非已执行）

| ID | 场景 | 预期 |
|---|---|---|
| PE01 | 重点候选尚未授权 | 可见计划草案，无实际项目分派/费用 |
| PE02 | 已交付尚未独立验收 | 显示 DELIVERED，验收权重不计 |
| PE03 | 实验得到有效负结果 | 工作完成与科研结论分别显示 |
| PE04 | 里程碑延期后批准新计划 | B0不变，Bk新版本，两个偏差都可查 |
| PE05 | 延迟上传历史完成证据 | 按发生时间及当时已知时间分别查询 |
| PE06 | 评价撤销 | 当前验收权重重新判定，历史结论保留，依赖阻断 |
| PE07 | 外部截止变更 | 外部规则版本独立更新；触发复评，不自动改内部基线 |
| PE08 | 只知截止日期，不知时区/时间 | 不给精确小时倒计时或按时承诺 |
| PE09 | DAG 存在硬依赖环 | 拒绝排程；不得借预测掩盖阻断 |
| PE10 | 无约束路径可行但共享算力超额 | 标记资源冲突，不能声称排程可行 |
| PE11 | 成员替换后旧结果迟到 | 保留历史，不能覆盖当前分派 |
| PE12 | 同一事件关联多个页面 | 统计去重，副作用不重复 |
| PE13 | 实际记录接入不完整 | 显示 UNKNOWN/下界及覆盖，不把缺失当0 |
| PE14 | 缩减计划范围 | 新旧分母及版本可查，不抹掉历史偏差 |
| PE15 | Agent 建议增加预算 | 仅提案，未授权不执行 |
| PE16 | 正式提交请求崩溃、结果未知 | HOLD，先外部对账，不盲目重发 |
| PE17 | 开发成绩超过基线但正式评价不通过 | 不允许晋级，不误报正式成绩 |
| PE18 | 外部奖励尚未到账 | 实收不因奖项确认增加 |
| PE19 | 父子任务同时纳入权重 | 拒绝重复计权；正式分母只选互斥计量单位 |
| PE20 | 计划未获有效批准或当前授权已撤销 | 无正式进度声称/阻断新增受影响操作 |

## 10. 示例、成熟件与后续验证

伴随演示 JSON 使用合成项目 DEMO-P1，在假设的 2026-12-12 日终快照：四个里程碑权重10/20/40/30，原计划到期12/6、12/10、12/16、12/20；第一项有效验收，第二项仅交付；应完成30%，确认验收10%，差−20个百分点；第二项预测12/14（+4自然日），第三项预测12/19（+3），末项预测12/21（+1）。演示外部截止12/22只有日期，缓冲1个自然日，不代表真实赛事截止或小时级可行。示例成本/科研分数缺失，保持 null。所有合成 ID、日期及证据均不得用于实际经营统计。另列原始 O001/O002/O003 的候选引用：无正式计划、团队、授权或实际进度。演示检验只验证文件及算术一致性，不证明系统、治理或排程已运行。

成熟来源（本轮定位官方网页相关语义，未完成本地接口/许可/版次/行为审计）：
- Salesforce Activity Timeline https://help.salesforce.com/s/articleView?id=xcloud.lex_pro_tips_activity_timeline.htm&language=en_US&type=5
- Microsoft Project baseline https://support.microsoft.com/en-us/project/create-or-update-a-baseline-or-an-interim-plan-in-project-desktop ; critical path https://support.microsoft.com/en-us/project/show-the-critical-path-of-your-project-in-project ; progress https://support.microsoft.com/en-us/project/review-the-progress-of-your-schedule
- OpenProject work packages https://www.openproject.org/docs/user-guide/work-packages/ ; baseline comparison https://www.openproject.org/docs/user-guide/work-packages/baseline-comparison/ ; API https://www.openproject.org/docs/api/baseline-comparisons/ ; scheduling https://www.openproject.org/docs/user-guide/gantt-chart/scheduling/ 。仅候选参考/适配，功能版本及许可需实查；不批准安装。
- NASA EVM tutorial https://www.nasa.gov/ocfo/ppc-corner/evm/tutorial/ 。仅参考管理语义；不把科研效果、奖池当挣值。
- 内部实际读取：ROI_Ontology_v0.1.md、ROI_Market_Intelligence_Ontology_v0.1.md、ROI_Opportunity_Seed_v0.1.json、TRS rc2 D02/D06/D07。未重新核验15项外部赛事当前信息，不修改其种子文件。

后续：R05 Agent Workforce & Resource Ontology（资格、资源、任务/工作负荷、组队、调度、成本口径）；R06 Metric & Decision Ontology；之后统一术语、业务信息架构、交互设计与成熟件选型。实际实现和实验由开发 Agent 承担。此设计未冻结，不授权任何运行。
