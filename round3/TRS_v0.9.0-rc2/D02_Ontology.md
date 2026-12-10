# D02 · 科研本体（逻辑模型）

## 对象域

| 域 | 对象及定义 |
|---|---|
| Opportunity | Opportunity 外部机会；Competition 规则型竞赛；Bounty 条件型悬赏；Organizer 主办方；Problem 抽象问题；ProblemInstance 具体数据/约束；RuleSet 版本化规则；RewardScheme 奖励规则；EligibilityAssessment 资格判断；Submission 外部提交；ExternalResult 第三方评价 |
| Organization | Organization 持续主体；Portfolio 研究组合；ResearchProgram 长期研究计划；ResearchProject 有预算与终止条件的研究项目；Team 动态协作单元 |
| Workforce | ResearcherProfile 可重建专业配置；AgentInstance 实际执行身份；Role 职责；Assignment 特定任务分派；ModelConfiguration 模型与参数；Capability ANF 能力引用；Qualification 绑定条件的任务资格 |
| Work | Task 可验收工作单元；WorkPackage 一组交付；Dependency 依赖；Workflow 执行关系；Playbook 工作方法；Principle 指导知识；Skill 可调用技能；Tool 工具；Handoff 交接；WorkEnvironment 执行边界；Event 状态变化 |
| Science | ResearchQuestion 可研究问题；Hypothesis 可证伪陈述；Method 方法；Algorithm 求解过程；Candidate 方案版本；Baseline 冻结比较参照；ExperimentProtocol 实验协议；ExperimentRun 一次实际实验；EvaluationProtocol 评价协议；MetricDefinition 指标口径；Observation 原始测量；Finding 研究发现 |
| Evidence | Source 原始来源；Claim 陈述；Artifact 工件及版本；Evidence 证据及其针对的陈述；Provenance 溯源；Review 检查活动；Verdict 裁决（结论与有效性分开）；ValidityEvent 裁决有效性事件 |
| Decision | Decision 行动选择及依据；AuthorityPolicy ANF 权威引用；Authorization 有限授权；ResourceReservation 原子资源承诺 |
| Economics | Resource 资源；Budget 上限；ResourceUsage 用量；CostRecord 成本；Award 主办方确认奖励；Settlement 实际支付/冲销；CurrencyPolicy 计价与转换政策 |
| Learning | Experience、CapabilityEvidence、Capability、TransferEvaluation 均映射 ANF；Failure 失败结果及边界；Knowledge 领域陈述或 ANF 引用，不成为第二能力权威 |

## 最小关系及基数（R01）

| 主体 | 关系 | 客体 | 基数/约束 |
|---|---|---|---|
| Opportunity | exposes | ProblemInstance | 1..n，可发现后补齐 |
| ProblemInstance | instanceOf | Problem | 1 |
| Competition/Bounty | governedBy | RuleSet | 1..n 历史版，提交绑定一有效版 |
| ResearchProject | addresses | ProblemInstance | 1..n；内部评价任务也可无外部 Opportunity |
| Portfolio | includes | ResearchProject | 0..n |
| ResearchProject | allocates | Budget | 1..n 版本，执行绑定有效授权 |
| Team | executes | WorkPackage | 0..n |
| Assignment | binds | AgentInstance, Role, Task | 各 1，替换生成新分派/代次 |
| AgentInstance | instantiates | ResearcherProfile, ModelConfiguration | 各 1 版本 |
| Qualification | validates | Profile/Model/Skill/Tool/Context/Protocol | 每项明确版本或范围 |
| ExperimentProtocol | tests | Hypothesis | 1..n；探索性描述也须记录目标 |
| ExperimentRun | conformsTo | ExperimentProtocol | 1 版本 |
| ExperimentRun | uses / generates | Artifact/Observation | 1..n 输入，0..n 输出；失败可无成绩 |
| Evaluation | assesses | Candidate, EvaluationProtocol | 各 1 冻结版，评估记录视为活动 |
| Evidence | supports/contradicts | Claim | 1..n，注明上下文及关系方向 |
| Finding | groundedIn | Evidence | 1..n |
| Review | produces | Verdict | 1..n，限定批准范围及对象/协议版本 |
| Verdict | evaluates / dependsOn | Evaluation/Artifact/Policy | 绑定实际对象和全部关键依赖版本；1..n 依赖 |
| ValidityEvent | changesValidityOf | Verdict | 1；独立保管方追加事件，不改写原结论 |
| Decision | considers | Evidence/Verdict | 0..n，必须记约束与理由 |
| Authorization | permits | Subject/Operation/Resource | 明确范围、有效期、预算 |
| ResourceUsage | incurs | CostRecord | 0..n 成本归属，禁止重复计价 |
| Submission | receives | ExternalResult | 0..n，外部 ID 去重 |
| Award | basedOn | ExternalResult/Organizer confirmation | 1..n |
| Settlement | settles | Award | 1；一个 Award 可多次支付/冲销 |
| Experience | derivedFrom | ExperimentRun/Decision | 1..n；ANF 溯源 |

## 约束

C01 正式提交绑定有效规则和资格；C02 任务具备完成与停止条件；C03 模型更换不自动继承资格；C04 所有执行绑定授权；C05 实验绑定登记协议；C06 基线、工件、评测器可追溯；C07 原始观测与发现分离；C08 开发者不控制正式评测；C09 修改产生新版本；C10 保留负结果与合规删除记录；C11 ANF 晋级按原协议；C12 知识不能成为权威；C13 成本有计价来源；C14 结算才计实收；C15 无证据不标已验证。

每个可变对象具有稳定 ID、revision、时间、责任主体、状态权威来源及证据引用；关系若涉及责任、条件或时间，用独立记录表达。逻辑状态机仅见 D07，避免多份定义。PROV-O 映射：工件/数据为 Entity，运行/评审为 Activity，执行者/责任主体为 Agent；`used`、`wasGeneratedBy`、`wasAssociatedWith`、`wasDerivedFrom` 按原语义。格式与存储由 WP00/01 决定，优先现有 JSON/文件而非强制图数据库。

## 时间与有效性
规则、资格、授权、证据和裁决记录区分 recorded_at（何时登记）、valid_from/valid_until（适用时段，未知显式 UNKNOWN，不推定长期有效）、revision（版本身份）；外部事件发生时间另记 occurred_at（未知可空并说明）。记录时间不得倒填以伪装当时已知。有效性由当前依赖版本、时间范围和 D07 的有效性事件共同决定。原始观测不因撤销而删除；历史 as-of 与当前可用性分开。正式提交及晋级的决定性有效期未知即 HOLD。C16：失效、争议、撤销或过期裁决不得作为有效晋级/提交/能力验证依据；依赖链递归标记待复核，按 D07/D08 处置。需求映射见 REQUIREMENTS。
