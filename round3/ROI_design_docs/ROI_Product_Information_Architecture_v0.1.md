# Research Intelligence · R07 产品信息架构 v0.1

状态：PROPOSED（产品设计候选，不是已实现界面、运行授权或 TRS 冻结修订）。日期：2026-12-05。ROI 为前序工作名，正式英文名称仍待所有者确认。目标用户：科研组织经营者；桌面 Web 优先。Agent 承担日常科研工作，人保留组织权威。开发及实际实验由其他 Agent 承担。

## 1. 输入与权威

本轮读取的设计输入：`ROI_Ontology_v0.1.md`（ON01–ON09）、`ROI_Market_Intelligence_Ontology_v0.1.md`、`ROI_Research_Planning_Execution_Ontology_v0.1.md`、`ROI_Agent_Workforce_Ontology_v0.1.md`、`ROI_Performance_Decision_Ontology_v0.1.md`、`ROI_Metric_Dictionary_v0.1.csv`。候选数据来自 `ROI_Opportunity_Seed_v0.1.json`、`ROI_Source_Registry_v0.1.csv`。演示输入 `ROI_Execution_Demo_v0.1.json`、`ROI_Workforce_Demo_v0.1.json` 必须另置 DEMO 命名空间。原始 `ROI_Performance_Seed_Snapshot_v0.1.json` 与 `ROI_Decision_Demo_v0.1.json` 未随包交付；据 R10 恢复文件 provenance，自 R08 HTML 内嵌数据反向抽取为 `ROI_R10_Recovered_snapshot.json` / `ROI_R10_Recovered_decision.json`，非原始文件；R08 HTML 亦缺失，登记 SHA-256 为 8bd2447934e44b7fc0acfa1519156a2715c8d4be5d60ba84ba21ffc338c3d05f，未能复算。K01-02=15、K02-01=35、K03-02 重点=2 仅为历史种子内部自洽值，不是经独立源文件验证的事实。包内机会种子与渠道登记表可复算对应的15/35及2个拟议重点，但这只证明现有种子计数，不恢复原始快照或决策文件，也不证明正式优先级/外部真实性。TRS/ANF 为科研和能力治理权威；DRTM 为决策语义，实际接入仍待审计。工作台是投影、查询及受控操作入口，不是第二份执行账本。页面设计不能放行 TRS 的未决门禁。

## 2. 成熟设计证据与取舍

| 来源 | 已核对的设计机制 | 本产品映射及不照搬之处 |
|---|---|---|
| [Salesforce Trailhead: Navigate Lightning Experience Effectively](https://trailhead.salesforce.com/en/content/learn/modules/lightning-experience-for-salesforce-classic-users/navigate-around) | workspace tabs、subtabs、split view、favorites | 多比赛切换，保留列表筛选、记录上下文；不引入 Salesforce 运行时 |
| [Work with your data](https://trailhead.salesforce.com/en/content/learn/modules/lightning-experience-for-salesforce-classic-users/work-with-your-data) | 列表工作与记录工作区 | 稳定对象 ID；列表、看板、日历为同一查询的不同视图 |
| [Guide Users with Path](https://help.salesforce.com/s/articleView?id=path_overview.htm&language=en_US&type=5) | 阶段字段及阶段指导 | 显示阶段证据、门禁与下一步；不能点击阶段标签直接晋级 |
| [Activities View](https://help.salesforce.com/s/articleView?id=xcloud.customize_records_record_activities_view.htm&language=en_US&type=5) | 展开式活动时间线 | 区分发现、实验、验收、授权、外部提交；真实事件不由 UI 改写 |
| [Pipeline Inspection](https://help.salesforce.com/s/articleView?id=sales.pipeline_inspection.htm&language=en_US&type=5) / [Metrics and Fields](https://help.salesforce.com/s/articleView?id=sales.pipeline_inspection_metrics_and_fields.htm&language=en_US&type=5) / [Charts](https://help.salesforce.com/s/articleView?id=sales.pipeline_inspection_flow.htm&language=en_US&type=5) | 管线指标、近期活动、下一步、变化筛选、瀑布 | 市场与组织选择分开；不用未经校准的获奖概率替代销售预测 |
| [Agent Quick Actions](https://help.salesforce.com/s/articleView?id=platform.agent_quick_actions.htm&language=en_US&type=5) / [Agentforce considerations](https://help.salesforce.com/s/articleView?id=ai.agent_default_considerations.htm&language=en_US&type=5) | 记录级 Agent 快捷行动、上下文限制 | 每次请求显式绑定对象/版本/范围；切换记录不继承旧执行意图 |

本轮核对官方文档文本，未进行 Salesforce 实际账户操作、界面复刻或可用性测试。产品设计优先使用成熟列表、图表、地图、时间线及工作区组件；具体前端框架、许可和接口由后续成熟件审计确定。

## 3. 导航与页面层次

采用桌面三部分：可收起的业务导航（左），主工作区（中，记录标签/分析/列表），可收起且可扩展至全页的 Agent 面板（右）。窄视窗不强行三栏：导航收起，Agent 与记录按页切换。顶部全局搜索、工作区标签、数据截至时间、数据模式（真实候选/演示）、待处理入口；底部或设置入口展示数据健康和连接状态。默认不显示终端、token 日志或开发调试信息；有权限时从运行详情下钻。菜单是用户任务分类，不是数据库表目录。八个一级入口，以下 29 个 IA 条目包含 28 个业务视图及 1 个工具入口（IA29）。P0=19（18 业务+1 工具），P1=10（均为业务）；允许共享页面模板。覆盖判定：对应路由可达且呈现该 IA 项规定的核心对象或明确标注未接入及缺失原因（后者仅计导航覆盖，不计功能覆盖）；共享模板允许，真实数据非必要，DEMO 必须显式隔离；工具入口不计业务视图。 P0 为首个原型可导航闭环；P1 为后续按真实数据和组件可用性扩展；未接入的视图显示具体缺失而不是空白假统计。

| ID | 一级/工作视图 | 建议路由 | 主对象与指标域 | 优先级 |
|---|---|---|---|---|
| IA01 | 总览 / 今日经营 | /overview | K01–K08 摘要、DecisionQuestion、ExternalMilestone | P0 |
| IA02 | 市场洞察 / 全球地图 | /market/map | ON03 GeoAssociation、K01-03/04/05、K02-04 | P0 |
| IA03 | 市场洞察 / 来源管理 | /market/sources | ON01 Source、SourceChannel、CollectionRun、K02 | P0 |
| IA04 | 市场洞察 / 市场趋势 | /market/trends | RewardScheme、历史快照、K01 | P1 |
| IA05 | 市场洞察 / 情报动态 | /market/changes | Claim、SourceSnapshot、LeadResolution | P1 |
| IA06 | 机会管理 / 机会列表 | /opportunities | Opportunity、K01-02/03、K03 | P0 |
| IA07 | 机会管理 / 管线检查 | /opportunities/pipeline | PriorityDecision、EligibilityAssessment、K03 | P0 |
| IA08 | 机会管理 / 截止日历 | /opportunities/calendar | ExternalMilestone、FollowUpAction、K03-04 | P0 |
| IA09 | 机会管理 / 机会工作区 | /opportunities/:id | Opportunity、RuleSet、RewardScheme、Assessment | P0 |
| IA10 | 科研项目 / 项目组合 | /projects | ResearchProject、Portfolio、K04–K07 | P0 |
| IA11 | 科研项目 / 项目工作区 | /projects/:id | PlanRevision、Assignment、Candidate、Verdict | P0 |
| IA12 | 科研项目 / 组合计划 | /projects/schedule | PlannedMilestone、ForecastMilestone、Dependency、K04 | P1 |
| IA13 | 科研项目 / 异常事项 | /projects/exceptions | RiskIssue、VarianceObservation、DecisionQuestion | P1 |
| IA14 | 科研团队 / 组织与团队 | /workforce | Team、TeamMembership、ResearcherProfile | P0 |
| IA15 | 科研团队 / 专业档案 | /workforce/profiles | ResearcherProfile、Qualification、Capability、K06-04 | P1 |
| IA16 | 科研团队 / 分派与组队 | /workforce/assignments | ResourceDemand、Assignment、TeamManifest、K06-01 | P0 |
| IA17 | 科研团队 / 资源排程 | /workforce/resources | ResourceReservation、ResourceUsage、K06-02/03 | P0 |
| IA18 | 科研团队 / 执行监控 | /workforce/runs | AgentInstance、Assignment、ActionReceipt | P0 |
| IA19 | 经营分析 / 机会与转化 | /performance/pipeline | K01–K03、管线变化桥 | P1 |
| IA20 | 经营分析 / 研究与交付 | /performance/research | K04–K05 | P1 |
| IA21 | 经营分析 / 团队与资源 | /performance/workforce | K06 | P1 |
| IA22 | 经营分析 / 成本与收益 | /performance/economics | CostRecord、Award、Settlement、K07 | P0 |
| IA23 | 知识中心 / 历史赛事 | /knowledge/competitions | CompetitionSeries、Edition、HistoricalSolution | P0 |
| IA24 | 知识中心 / 科研资产 | /knowledge/assets | Problem、Knowledge、Artifact、Failure、KnowledgeLink | P0 |
| IA25 | 知识中心 / 能力与迁移 | /knowledge/capabilities | ANF Capability、TransferEvaluation、K08 | P1 |
| IA26 | 决策中心 / 待办与授权 | /decisions | DecisionQuestion、ActionProposal、Authorization | P0 |
| IA27 | 决策中心 / 方案比较 | /decisions/:id | DecisionOption、约束、Decision、K07-08 | P0 |
| IA28 | 决策中心 / 决策历史 | /decisions/history | OutcomeObservation、Decision Memory、K08-04/05 | P1 |
| IA29 | 全局搜索（工具入口） | /search | 全域对象与受控检索 | P0 |

Agent 为跨页面工作区而不是第九个一级菜单。能力培养属于知识中心的能力与迁移视图，科研团队专业档案提供链接；项目异常列表属于项目中心，授权和决策在决策中心处理。重复主题是链接/过滤视图，不复制对象。Market 首页采用地图+分布和来源摘要，不再单独创建一个重复驾驶舱。设置、连接诊断、数据字典为工具入口，不增加一级业务菜单。路由具体技术语法待选型，静态路径优先于动态 :id。

## 4. 全局交互契约

- 全局模式 REAL_CANDIDATE/DEMO 独立，候选不冒充已核验或已执行；DEMO 的所有派生结果和动作回执只能在 DEMO 内存在。全局搜索及导出同样隔离。
- 页面上下文 ContextBinding：workspace_id, selected_object_type/id/revision, query_id, filter_refs, metric_definition_versions, as_of, data_mode, access_scope, locale, display_timezone, currency_policy_ref；未绑定对象不得默认为上一对象。筛选范围、数据时间与地理角色始终可见。记录切换保留各工作区草稿及筛选，但切换或版本变化后须重绑交互，不携带旧动作授权。
- 导航：一级入口保留当前视图；搜索结果、表格行、地图下钻可打开记录标签；相关项目/团队/工件可打开关联子页；关闭标签不得取消真实运行；返回列表恢复排序、筛选和滚动位置。URL/深链接包含可公开对象和过滤参数，不暴露凭据、隐藏数据或私有原始证据。服务端仍校验访问权限（生产契约；单文件离线范围见 IA-T17 降级条款）。
- 通用对象页：标识/当前状态/数据时间/来源和关键字段（Highlights）；阶段及未通过约束（Path，只读投影）；主工作区标签；关联记录、活动时间线、Agent 快捷入口。候选、项目、评价、提交及奖励分别显示状态；不把其串成一条可直接点击的状态机。
- 通用列表：保存视图、多维筛选、排序、列配置、搜索、分页；支持列表/管线/日历同查询切换；行级操作有明确目标，批量操作仅在权限和范围明确时启用。未知独立于 0/空/不适用，过期或冲突有标签和原始证据入口。不能凭借拖拽看板完成授权或验收。
- 分析：图表点击下钻保持 query_id 对应过滤条件、指标版本、时间窗及粒度。页面、导出和 Agent 查询必须一致。图表不是证据，点击能定位原始记录与受授权的证据。不同币种、共享池及非现金权益不得不加区分相加。
- Agent：查询、诊断、模拟、操作提案四类；快捷入口传业务对象 ID/版本，不拼接不受信任资料成指令。提案需列明动作目标、范围、依据、预算/外部副作用、待授权项；执行请求必须走 TRS 受控入口。显示 proposal/receipt 的真实状态（含 UNKNOWN/HOLD），不将聊天文本当成功回执。重试须遵守幂等和外部对账。

## 5. 首屏与关键页面蓝图

### IA01 总览：经营者的每天起点
上方显示候选记录、在册来源、拟议重点、资格判断、已批准项目、预算/实收（后者没有账本即“未接入”）；中部左侧地图/市场覆盖（未知地域单列），右侧未来关键事件及跟进；下部重点机会列表、项目偏差及需授权事项。Agent 简报只基于真实数据与可追溯计算，不以模型编造风险或预测。K01-02=15、K02-01=35、K03-02 重点=2 为历史种子自洽值，原始快照未获独立验证；资格 UNKNOWN=15；不显示真实已立项数或费用为0。每个 KPI 进入具体工作视图。

### IA02–05 市场洞察
地图默认地域角色 ORGANIZER；由于现有种子无已核验主办方国家，不着色、不伪造热力图；显示未知 15 条种子记录及补证动作，举办地/会议关联需分开显示。切换举办/主办/参赛/全球在线/渠道覆盖图层时改变计数语义；共享奖励按唯一方案、时间窗、币种汇总，全球在线不复制到国家。选区域联动同粒度记录列表。来源表显示状态、入口、分类、拟议频率、最后采集、失败及优先级；未采集 35 条。变化页显示真实采集差异与纠错，不将空白快照解释成无变化。

### IA06–09 机会管理
默认表列：机会名称/赛道、类别、来源证据、外部窗口及精度、奖励及口径、资格、拟议或有效优先级、下一步/负责人、关联项目。列表按关注、资格、期限、来源筛选，选中在 split view 打开详情；记录工作区内标签：概览｜规则与资格｜奖励与日期｜活动与跟进｜相关知识｜决策与项目。候选 PriorityProposal 与有效 PriorityDecision 分开；项目/团队缺失显示未分派/未接入并注明范围。外部开放与组织阶段独立，管线支持候选优先级视图及经过验证的真实阶段视图；当前只有候选分布，不绘制虚假转化率。日历按节点（报名/组队/提交/阶段奖等）而非每机会单一 deadline，保留原时区、时间精度和证据；冲突/过期需核验，不强行倒计时。跟进动作完成凭回执，情报关注不自动启动研发。

### IA10–13 科研项目
组合列表以真实批准项目为范围；无接入记录显示“尚未接入项目账本”，另有清晰的候选立项入口。项目详情标签：概览｜计划与进度｜活动｜科研团队｜实验与成绩｜资源与成本｜独立评价与交付｜知识。顶部五条进度线分别呈现工作、科研、资源、交付、经济。计划甘特保留原始基线/当前基线/预测/实际及依赖；进度依据有效验收权重，失效后复核；计划修订不覆盖原始基线。科研成绩只按同一评价协议比较，不能由工作进度推断成功。异常视图列出偏差、证据、影响与下一步，不从无数据推断绿灯。

### IA14–18 科研团队
组织树/成员列表/专业档案，区分档案、配置、实例、分派与资格。组队工作区按需求→匹配→提案→资源承诺→分派；仅有效分派视为真正工作责任。资源排程使用带时区的半开区间、容量、实际用量/硬预留/计划需求；模型共享容量未知时不可假定空闲。执行监控只展示实际执行端状态，心跳中断未知；运行结束非任务验收。关联项目、任务及工件，详细日志按权限下钻；取消/恢复只通过治理入口，不由页面伪造结果。

### IA19–22 经营分析
数据集粒度受 43 项指标定义约束。显示现金实收、已确认奖金、潜在奖励、现金支出、完整成本和预留余额的独立视图；不得用知识资产主观估值冲抵亏损。历史趋势没有完整快照时不绘制推算曲线。科研成绩与成本效率可按协议、任务族比较；不生成脱离任务难度的 Agent 排行。变化桥区分真实新增、规则变更、纠错与身份合并。

### IA23–25 知识中心
历史赛事按系列→届次→赛道→公开方案；科研资产按抽象问题、方法、工具、知识、实验与失败分类检索；能力与迁移按 ANF 有效证据与适用边界显示。历史参赛与外部冠军研究分开；知识链接不自动等同于已经验证的能力。支持从机会页打开相似任务/失败及成熟方法，再返回原机会。

### IA26–28 决策中心
待办分为需补证、待判断、待授权、执行中、待对账和已结案（投影而非新权威状态机）。决策详情显示候选方案、硬约束 PASS/FAIL/UNKNOWN、影响范围、最大成本、替代方案、依据版本及授权。可接受方案不等于授权；决策回执与实际结果连接 Decision Memory，保留未选择方案、后续偏差及解释边界。切换、撤销、过期均重新校验。

## 6. 端到端用户路径（原型必须展示）

F01 发现机会：总览候选数 → IA06 列表 → IA09 规则与资格 → 查看来源证据 → 生成调查提案（不参赛）。
F02 选两项重点：候选筛选 → 比较时间/奖励口径/资格/能力 → IA27 方案比较 → 待授权 → 真实模式不生成已立项状态，DEMO 内演示回执。
F03 团队计划：机会 → 拟议项目 → IA11 计划 → IA16 组队 → IA17 资源冲突 → 改期/替代/停止提案 → 再核验；资格 UNKNOWN 不分派。
F04 经营偏差：IA01 异常 → IA11 基线/预测/实际 → 原始里程碑证据 → IA27 纠偏提案 → Decision Memory。
F05 历史复用：机会 → 抽象研究问题 → IA24 历史实验/成熟件/反证 → IA25 已验证能力适用范围 → 回到机会；候选知识不能自行授权。
F06 Agent 跨页交互：在项目 A 发起查询 → 切到项目 B → 明示上下文变更 → 对 B 新查询；对 A 的未决提案不继承执行权限，回执仍归 A。
F07 全球地图：选择地域关系→筛选类别→点击已核验地区→对应同查询机会表→打开详情；未知类别可下钻补证，无数据时不画假热图。

## 7. R08 交接：先做五类可复用页面模板

T1 总览/分析（摘要卡、图表、同查询下钻）；T2 列表+详情（机会、来源、项目、档案、知识）；T3 记录工作区（详情标签、活动、证据）；T4 日历/计划/资源（时间精度、基线、冲突）；T5 决策+Agent（方案、约束、提案、回执）。首个 HTML 原型只需覆盖 IA P0 的可导航视图和 F01–F07 代表路径，允许共享模板及有限演示数据，不需建立 29 套独立实现（28 个业务视图+1 工具入口；P0 分母19条、业务分母18条）。覆盖判定：对应路由可达且呈现该 IA 项规定的核心对象或明确标注未接入及缺失原因（后者仅计导航覆盖，不计功能覆盖）；共享模板允许，真实数据非必要，DEMO 必须显式隔离；工具入口不计业务视图。原型需能筛选、切换工作区、下钻真实种子、切换 DEMO、回看计划与资源冲突；实际 Agent 执行适配须独立完成接口与权限审计，不伪造连接。对无法连接的功能明确标为未接入，可展示仅在 DEMO 的预定义交互。真实数据不能写回、运行或触发外部副作用。

## 8. 验收场景（设计门禁，未运行）

| ID | 场景 | 必须观察到的行为 |
|---|---|---|
| IA-T01 | 总览 15 候选、35 来源 | 与真实文件及指标字典一致；范围可见 |
| IA-T02 | 点击候选数 | 同粒度/同筛选的 15 条记录，不混入 DEMO |
| IA-T03 | 资格未核验 | UNKNOWN 不显示为可参与、不得正式立项执行 |
| IA-T04 | 切换地图角色 | 地理统计口径变化，未知地域独立，全球线上不重复 |
| IA-T05 | 共享奖金、首奖、混合权益 | 不作同一现金总池加总，保留币种与证据 |
| IA-T06 | 同时打开两个比赛 | 保留列表筛选、记录标签及分别的 Agent 上下文 |
| IA-T07 | 多外部节点/日期冲突 | 分别显示类型、时区、精度、未知及来源 |
| IA-T08 | 操作阶段条或拖拽卡片 | 不直接改变权威阶段；生成受控提案或拒绝 |
| IA-T09 | 无真实项目/成本账本 | 未接入，不填0、100%或虚构趋势 |
| IA-T10 | DEMO 进度例 | 计划30%、实际验收10%、偏差−20pp；注明演示时点 |
| IA-T11 | 修订计划或撤销验收 | 原始基线仍可见，当前有效完成量重算 |
| IA-T12 | DEMO 资源例 | 容量2、已承诺2、再申请1触发冲突；不冒充本地设备 |
| IA-T13 | 模型/资格变化 | 资格待复核，不自动继承历史通过 |
| IA-T14 | Agent 心跳丢失 | 状态未知，不等同于空闲或任务完成 |
| IA-T15 | Agent 切换记录 | 重新绑定 ID/版本，旧操作不得误作用于新记录 |
| IA-T16 | 提案未授权、结果未知 | 不显示已执行；UNKNOWN/HOLD，不自动重发外部提交 |
| IA-T17 | 指标、图表、Agent 与导出 | 同 query_id、时间窗及指标版本一致，隐藏原始数据仍受限 |
| IA-T18 | 真实/演示模式切换 | 搜索、列表、图表、回执和导出均不串数据 |
| IA-T19 | 失效/冲突/过期来源 | 保留历史，允许补证，不将未采集解释为无机会 |
| IA-T20 | 键盘、窄窗和导航 | 可操作、可返回、未知不依赖颜色表达，Agent 面板可收起 |
| IA-T21 | 执行端未接入 | 只显示未接入与演示，不提供虚假在线状态或执行回执 |

IA-T17 在单文件离线原型范围 NOT_APPLICABLE（无服务端、深链接、统一 query_id / 指标版本 / access_scope）；替代检查：导出载荷含 as_of、scope、filters，不含凭据，DEMO 不进入候选导出。替代检查当前 NOT_RUN；本地模式隔离及只读限制仅承担演示边界，不承担访问控制，任何人可读取文件内数据，不得嵌入受限信息；生产服务端权限校验及 IA-T17 仍 NOT_RUN / HOLD。

## 9. 未决事项与设计范围

原始 `ROI_Performance_Seed_Snapshot_v0.1.json` 与 `ROI_Decision_Demo_v0.1.json` 未随包交付；据 R10 恢复文件 provenance，自 R08 HTML 内嵌数据反向抽取为 `ROI_R10_Recovered_snapshot.json` / `ROI_R10_Recovered_decision.json`，非原始文件；R08 HTML 亦缺失，登记 SHA-256 为 8bd2447934e44b7fc0acfa1519156a2715c8d4be5d60ba84ba21ffc338c3d05f，未能复算。K01-02=15、K02-01=35、K03-02 重点=2 仅为历史种子内部自洽值，不是经独立源文件验证的事实。包内机会种子与渠道登记表可复算对应的15/35及2个拟议重点，但这只证明现有种子计数，不恢复原始快照或决策文件，也不证明正式优先级/外部真实性。历史种子为 2026-12-04 快照，不保证当前仍有效；本轮不更新赛事信息、不开展自动采集、不启动/分派 Agent。页面目录、P0/P1、桌面布局与建议路由为设计者提出的初稿，尚未经用户可用性测试。R08 需研究 Web Agent 现有组件、OMP 实际可接入接口及可靠事件映射，明确 PEP、身份、预算、授权和回执边界，再进行独立原型交付。本文件不声称实际开发、真实操作或上述21项验收通过。
