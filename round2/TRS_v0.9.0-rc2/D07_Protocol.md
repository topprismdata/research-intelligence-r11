# D07 · 科研工作协议（业务状态权威）

## 循环与路由

L01 机会循环：定时/新来源→筛选→选中或归档；L02 项目循环：授权/状态变化→分派、决策；L03 实验循环：假设→协议→执行→观测→候选；L04 保障循环：冻结候选→独立评价→裁决；L05 学习循环：新证据/反证→ANF 提炼、验证或争议。没有事件即休眠；HOLD 保存原因、触发及期限。

| PB | 场景 | 复用候选与扩展 |
|---|---|---|
| PB01 | 机会筛选 | DRTM；资格、奖金及能力匹配 |
| PB02 | 问题定义 | pstack 调查/第一性原理；问题本体、假设 |
| PB03 | 文献调查 | How/Why/Swarm；原始来源、成熟件、反证 |
| PB04 | 建立基线 | Prove It Works；冻结评分与基线 |
| PB05 | 假设竞争 | Arena；独立候选、选择规则、融合重新验证 |
| PB06 | 并行研究 | Swarm；独立切片、预算与写入边界 |
| PB07 | 科学优化 | Hillclimb；噪声、泛化、停止 |
| PB08 | 研究协调 | Orchestrate；状态、依赖、证据 |
| PB09 | 科学保障 | Interrogate/独立评价；复现与反证 |
| PB10 | 外部交付 | Shipping 类方法；赛事/外部授权 |
| PB11 | 知识提炼 | Reflect/Correct + ANF；资格及迁移 |
| PB12 | 恢复/停止 | Session Pickup/Pause；故障、预算、停滞 |

逻辑场景名不是实际 Skill/命令。WP00 核对目标版本路由与扩展入口；一个任务只有一个流程控制者；Superpowers 仅负责授权的软件工程阶段，原审批语义不被静默绕过。先项目级扩展，禁止提前建设 research-mode 路由引擎。

## 状态机（唯一权威）

| 对象 | 合法迁移（未列迁移默认拒绝） | 写入与门禁 |
|---|---|---|
| Opportunity | DISCOVERED→SCREENED→SELECTED/DECLINED；DISCOVERED/SCREENED/SELECTED→EXPIRED；SELECTED→SCREENED（规则变化） | Scout 登记；Portfolio 选择；到期/规则事件触发复查 |
| ResearchProject | PROPOSED→AUTHORIZED→ACTIVE→CLOSED；非终态→TERMINATED | 授权设施确认；PI 开始；独立结项裁决；结项可为负结果，允许奖金待决 |
| Assignment | QUEUED→RUNNING→DELIVERED→ACCEPTED/REJECTED；QUEUED/RUNNING→CANCELLED/FAILED | 协调者分派；有效代次提交；接收者验收；整改创建新分派 |
| ExperimentRun | PLANNED→RUNNING→COMPLETED/FAILED/ABORTED；PLANNED→ABORTED | 启动须登记协议与预留；运行记录不可覆盖，重试新 run ID |
| Candidate | DRAFT→FROZEN→SUPERSEDED；DRAFT→SUPERSEDED（新版本独立创建） | 研发冻结；工件状态不含评测结论；冻结工件不得修改 |
| EvaluationVerdict | 初次签发 conclusion=VERIFIED/REJECTED/INCONCLUSIVE；validity=ACTIVE→DISPUTED→ACTIVE 或 REVOKED；ACTIVE→REVOKED；REVOKED 终态 | 仅独立保管方写有效性事件；恢复 ACTIVE 必须追加独立复核证据，不改变原 conclusion；重测创建新 verdict ID |
| Submission | PREPARED→AUTHORIZED→SENDING→RECEIPT_CONFIRMED/UNKNOWN/REJECTED；UNKNOWN→RECEIPT_CONFIRMED/REJECTED（外部核实） | 运营入口独立授权；UNKNOWN 禁止盲重试，确认未提交且仍获授权才创建新请求 |
| Award | CONFIRMED→PAYMENT_PENDING→PARTIALLY_SETTLED/SETTLED；CONFIRMED/PAYMENT_PENDING/PARTIALLY_SETTLED/SETTLED→DISPUTED；争议核实后按有效结算余额回到对应状态 | 仅外部确认才创建 Award；每次结算/冲销独立记录，余额决定状态；可直接从 CONFIRMED 至部分/全部结算 |

HOLD 是覆盖原状态的暂停标记，不改变对象身份；保存 paused_from、cause、resume_condition、review_deadline、actor、evidence，恢复必须重新校验授权。PIVOT、REWORK、GO、MERGE 是决策事件，不是业务状态。CONFIRMED 奖励不是现金；已公布奖金是 RewardScheme；资格是 EligibilityAssessment；排名是 ExternalResult。ANF 生命周期不在此定义。所有迁移含旧/新 revision、身份、时间、证据、幂等键；越权、过期代次、未知状态拒绝。项目截止时停止新增工作并登记未决事项。

## 最小契约（逻辑字段，非运行语法）

所有记录须有 id/revision、schema_version、created_at UTC、actor_ref、project_ref（适用时）、classification、evidence_refs。引用须明确版本或摘要；私有评测引用只能提供非敏感标识，访问另行授权。

| 契约 | 必要字段 |
|---|---|
| Research | research_question、problem_instance、objective/metric、constraints、baseline_ref、budget_ref、authorization_ref、acceptance_ref、deadline、stopping_rule、allowed_scope |
| Assignment | assignment_id、generation、task/role/recipient、input_refs、expected_output、acceptance_ref、budget_ref、authorization_ref、deadline、owner、status、idempotency_key |
| Hypothesis | question_ref、statement、mechanism、predicted_observation、falsification_condition、alternative_explanations、support/contradiction refs、decision_branches、resource_limit |
| ExperimentProtocol | hypothesis_ref、phase、baseline、candidate selection/generation rule、evaluator/metric/dataset refs、variables、confounders、comparison/repetitions、limits、stopping、expected_artifacts |
| ExperimentRun | protocol_version、actual_candidate_digest、input/config/seed/environment refs、start/end、status、raw_observation refs、cost refs、exit/failure |
| Evidence | subject/claim、support/contradict、observation/artifact refs、measurement_protocol、actor、provenance、limitations；能力证据映射 ANF envelope |
| Decision | current_state_ref、considered_actions、selected_action、decision_summary、evidence/constraints、authorization、expected_outcome、resource_commitment、next_checkpoint |
| Handoff/Event | event_id、source/target、assignment generation、input/output refs、expected revision、event type、idempotency_key、ack/status |
| Authorization | 见 D08 |
| Economics | 见 D09 |

探索协议先固定允许的搜索空间、候选生成规则和预算；每次运行前锁定实际候选摘要。确认协议在候选冻结且看隐藏结果之前冻结，不能要求探索前预知最终候选。探索可版本化调整；确认变更需要新协议和独立数据适用性审查。迁移使用差异性任务，不仅换随机种子。任何结果都保留原始记录，不能删除失败以提高平均值。

## 决策与停滞

允许行动 EXPLORE/EXECUTE/PROMOTE/REPLICATE/REWORK/PIVOT/MERGE/HOLD/TERMINATE/ESCALATE。PROMOTE 受独立评价门禁；探索阶段选择仅表示开发晋级，不得称正式 VERIFIED。正式晋级要求冻结候选及当前有效、结论 VERIFIED 的独立评价；不得按候选工件状态推断已通过。每轮产生新证据、基于证据的决策或进入有恢复条件的暂停/终止。实验指纹用于识别重复（协议、候选、种子、配置、数据、环境）；预登记的重复/复现是合法例外，不应被误拦。连续失败阈值按任务预登记；触发共同前提诊断而非强行再试；无合法新行动则停。恢复依赖权威记录、有效代次和预算预留；不确定外部副作用先核对外部记录。

## 评价有效性与级联撤销
EvaluationVerdict 绑定 verdict_id、candidate digest、evaluator/environment/protocol/dataset refs、依赖裁决、结论、签发者、valid_from/valid_until、recorded_at 与证据；ValidityEvent 追加 old/new validity、原因、影响范围、签发者和证据。失效发现→独立保管方即时标记 DISPUTED 或 REVOKED→使依赖该裁决的晋级、资格、GX 授权及 ANF 证据待复核→阻断未发生的操作。已产生外部副作用不得假定可撤回，运营记录并按有效规则与授权处置；保留旧裁决、旧工件和外部回执。若需重评，须新请求、有效查询额度和协议；原撤销裁决不复活。过期或依赖 UNKNOWN 也阻断使用；历史报告显示当时结论与现时有效性。执行入口在副作用前重新检查有效性（D08/P019）；并发撤销与提交按可证明顺序处理，已在途进入核对流程。
