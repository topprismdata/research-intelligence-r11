# ROI R06 — 经营指标与决策分析本体 v0.1

状态：PROPOSED；设计候选，非实施、非授权、非运行验证。承接 R02 总本体、R03 市场情报、R04 计划执行、R05 Workforce，以及 TRS rc2 D02/D07/D08/D09/D10/D12。D09 经济与 D10 科研实验是语义权威，ROI 是经营投影和受控交互入口。DRTM 在此为约束判断及 Decision Memory 的概念映射，具体仓库实现未审计，不声称已有接口可直接调用。ROI 为工作名，非最终产品品牌。

## 1. 经营决策任务与范围

回答：发现了什么、变化发生在哪里、哪个约束阻碍推进、还有多少时间和资源、什么行动可行、下一次实验是否值得、此前决策结果如何。分开描述、诊断、预测、决策；无真实数据不能推导实际经营结果。优先复用已存在指标及数据，禁止另建与 TRS 冲突的评价、任务、授权或成本权威。不得建设通用 BI、预测或决策引擎作为默认前提。

## 2. 成熟知识与复用判断

| 来源（本轮核对公开文档索引） | 语义借鉴 | 裁决 |
|---|---|---|
| [Salesforce Pipeline Inspection Metrics](https://help.salesforce.com/s/articleView?id=sales.pipeline_inspection_metrics_and_fields.htm&language=en_US&type=5), [Charts](https://help.salesforce.com/s/articleView?id=sales.pipeline_inspection_flow.htm&language=en_US&type=5) | 快照、历史字段与变化指标、瀑布下钻 | REFERENCE；不采购 CRM |
| [Tableau Data Model](https://help.tableau.com/current/online/en-us/datasource_datamodel.htm), [Cardinality](https://help.tableau.com/current/pro/desktop/en-us/cardinality_and_ri.htm) | 关系保持原始粒度，防连接扇出 | REFERENCE；不默认引进 Tableau |
| [dbt MetricFlow](https://docs.getdbt.com/docs/build/about-metricflow), [Semantic Layer](https://docs.getdbt.com/docs/use-dbt-semantic-layer/setup-sl) | 指标、实体、维度及集中定义 | EVALUATE；先检查规模、许可证、部署和现有分析能力 |
| [FOCUS 1.4 Billed Cost](https://focus.finops.org/docs/specification/v1-4/columns/cost-and-usage/billed-cost) | 账单成本与有效成本区分 | REFERENCE；TRS D09 完整研发成本范围更广 |
| [W3C PROV-O](https://www.w3.org/TR/prov-o/) | 实体、活动、责任主体及派生证据 | REFERENCE；不强制 RDF |

以上为参考语义，不是已通过本地兼容性测试的组件。后续 WP00 按实际缺口调查，不能以产品知名度代替验证。

## 3. 本体实体与权威

| Entity | Identity / required semantics | 权威 |
|---|---|---|
| MetricDefinition | metric_id, revision, definition, grain, measure/unit, formula, time basis, aggregation policy, admissible dimensions, joins, denominator, evidence requirement, missing policy, owner, valid interval | ROI 指标目录；既有 TRS 指标引用 |
| MetricQuery | definition refs, filter, cohort, as_of(valid), known_at(recorded), interval, timezone, currency_policy, data classification, requesting principal | 只读查询契约 |
| MetricObservation | observation_id, query_ref, definition_revision, input_snapshot_refs, computation_version, value or null, status, numerator/denominator, unknown count, coverage, computed_at, evidence_refs | 可重算派生记录，非原始事实 |
| AnalysisSnapshot | snapshot_id, query refs, as_of, known_at, metric version set, source watermark, access scope | 可重放视图 |
| ChangeEvent | object identity, field, before/after value & revisions, effective/recorded time, source, type, attribution evidence | 权威事件投影 |
| VarianceObservation | comparison definition, reference/baseline, observed value, delta, unit, evidence, applicability | R04 复用 |
| AnalyticalFinding | finding_id, observation refs, explanation, competing explanations, missing evidence, descriptive/associational/causal scope | 派生分析，不自动当成事实 |
| RiskIssue | issue, condition, severity policy, owner, action, evidence | R04 复用 |
| ForecastScenario | forecast_id/revision, target, horizon, assumptions, method, interval, input versions, limitations | 预测，非实际或授权 |
| DecisionQuestion | decision_question_id, subject scope, goal, options requested, deadline, decision owner, evidence refs | DRTM 概念适配 |
| DecisionOption | option_id, action, prerequisites, maximum resource commitment, outcome scenarios, tradeoff, reversible, risks, constraint assessment refs | 提案，非执行 |
| ConstraintAssessment | constraint_id/revision, option_ref, PASS/FAIL/UNKNOWN, evidence, applicable subject/time | 复用既有 DRTM/TRS 权威；缺口才适配 |
| Decision | decision_id, authority/epoch, chosen option, alternatives, evidence/constraint refs, authorization, input version, reason summary, expected outcomes, follow_up | TRS Decision 权威 |
| ActionProposal / ActionReceipt | proposal version, idempotency identity, action scope, authorization, entry point, external outcome, unknown/reconciliation | R02/R05、TRS 复用 |
| OutcomeObservation | decision ref, action receipt refs, time horizon, actual metric refs, observed outcome, confounders | 派生决策反馈 |
| DecisionReview | original decision/expectation, outcome, deviations, hindsight and limitations, lessons, next action | Decision Memory 投影；不修改原决策 |

关系：MetricObservation exactly one MetricDefinition revision and query; query exactly one calculation scope; observation 1..n provenance input refs if computed; snapshot 0..n observations (empty meaningful only with known coverage). Finding 1..n observations, may raise 0..n DecisionQuestion/RiskIssue. Question 1..n option candidates before selection; each option 0..n assessments but mandatory set must be complete for GO. Decision selects 0..1 option (HOLD/STOP valid), records all compared options. An option can be considered in multiple revisions. Decision 0..n receipts and outcome observations; no receipt=no claim of execution. Review can record not executed, inconclusive, adverse outcome; multiple revisions retained. ANF governs conversion from experience into validated capability; no knowledge-to-authority promotion.

## 4. 语义层与查询纪律

- Grain：Source→Lead→Opportunity→Project→Run 各自计数；RewardScheme 与 Settlement、CostRecord 各有独立事实粒度。先在原始粒度聚合，再通过关系过滤；不得连接多个一对多表后直接 SUM 奖金/成本。共享奖池同 ID 一次计数，不能父池加子奖。多地域/多标签使用 distinct 计数或预先批准且守恒分摊；各分组可能非可加，UI 必须标注。不得以 DISTINCT amount 去重不同金额相同的奖励。
- 时间：event_at、valid_from/to、recorded_at、computed_at 分离；as_of 是业务有效时点，known_at 是当时已知证据上限，均须固定。历史重述版与当时快照并存。窗口按批准时区半开区间。仅日期精度不展示精确小时倒计时。来源变更不得覆盖历史原始值。
- 汇总：distinct 重新计数，比例按分子分母重算，快照不跨天相加，峰值取时间区间最大，非加总指标只按同口径比较；项目进度不按简单平均，组织汇总须冻结共同权重/范围，否则列项目分布；科学指标不混合单位和协议。
- 数据状态：OBSERVED / DERIVED / ESTIMATED / UNKNOWN / NOT_APPLICABLE / CONFLICT / STALE，证据有效性独立；真实与 SYNTHETIC_DEMO_ONLY 独立 namespace 和查询范围；不只靠界面标签。未知值不补零；0 仅在定义成立且覆盖完整、确知零时有效；分母为0且定义不适用则 N/A；不完整样本只显示已观察子集和覆盖，不声称完整值。汇率转换只按批准政策，保留原币、日期、汇率来源。未经核验的金额不进入严格总奖池；没有任何合格数据且覆盖未知，值为 null，不是0。
- 权限：网页与 Agent 共用语义查询契约、相同过滤及证据权限；聚合结果本身也可能泄密，隐藏评价、凭据、限制数据遵守 TRS D08；Agent 不获得任意 SQL/shell/秘密。权限检查发生在读入口与写入口，前端隐藏不是权限控制。指标公式变更须审批版本并解释历史变化；避免同名不同义。

指标字典：附 `ROI_Metric_Dictionary_v0.1.csv` 共43项，8域 K01–K08。是设计目录非已实现。R03 的 M01–M15 不废除或另设第二计算权威：M01→K01-01；M02→K01-03；M03→K01-04；M06→K03-01 的 PASS 子集；M07 的有效优先级不可用 K03-02 拟议值代替；M08→K02-02；M10→K03-04；M11→K01-05；M12 的到账→K07-01，确认奖励仍沿 TRS Award 视图；M13→K02-04；M14→K02-05。M04 赛道数、M05 开放窗口数、M09 单次采集新增、M15 渠道有效新增/成本及正式优先级、确认奖励指标保持 R03 权威，待证据和 MVP 需要时统一映射，不声称43项穷尽全部指标。R04 的计划/验收/差异和 R05 容量等已有公式不重复实现；冲突以现有权威和独立评审修订为准。

## 5. 管线分析与经营变化

当前状态与累计转化分离：当前漏斗使用同一时点同一对象集合的互斥投影（项目/提交/奖励可独立视图，不把跨粒度当漏斗）；历史转化以冻结 cohort、首次事件、观察窗口和随访完整性定义，不用当前已提交数除以当前候选数冒充历史转化率。资格 UNKNOWN 独立显示。变化桥：期末=期初+进入−退出±范围/身份修正；事件必须互斥或按明确次序逐事件归因；候选优先级变化、跨阶段流转、延期、重开、撤销均可追溯到对象。举例（合成）：期初12，新增4，重新进入1，到期3，合并去重1，期末13。不同分组的流转用转移矩阵，计量方式固定。金额瀑布仅同一币种、同一奖励口径和同一时间范围，修正与市场实际变化分开。未知值不制造涨跌。

## 6. 决策规则与 Decision Memory

候选决策：FOLLOW_UP/VERIFY/PROPOSE_PROJECT/ALLOCATE/REPLAN/PIVOT/STOP/HOLD；映射 TRS 已有动作和授权，不新增执行状态机。必要约束（资格、AI政策、时间、评价、预算、资源、独立性、授权）逐项 PASS/FAIL/UNKNOWN。FAIL 排除对应行动；UNKNOWN 阻断依赖它的行动但可提出合法调查；PASS 是可比较条件而非授权。可行方案按经济风险、时间余量、能力缺口、资源机会成本和证据价值 Pareto 比较。无校准概率禁止主观获奖概率和加权预期收入；确有模型须登记训练/校准/版本/误差/适用边界。场景比较使用净增量奖励、剩余成本，历史沉没成本另列。继续投入二元简化阈值 C_incremental/R_incremental，只在 R>0、固定成本、风险中性、无遗漏替代收益时使用；不能把阈值当预测。未到账奖金不能作为可用预算。下一实验需给出可区分的观察及不同结果下的行动，无有效区别则停止/重评。决策输出范围、替代方案、资源上界、依据、失效条件、下一检查点；由有效主体批准，真实入口重新检查代次、依赖、授权、父子预算及并发承诺，外部未知状态 HOLD，不盲目重试。

示例（合成）：原预算成本已花50，继续投入150，增量净奖励900，盈亏平衡概率阈值16.67%；若全项目成本200，回本阈值22.22%。均非实际获奖概率或实际投资承诺。

Decision Memory：保存当时已知快照、目标、备选行动、被排除约束、授权、预期结果、执行回执及后续结果；不保存模型内部思维链。未执行、部分执行、失败、正确停止分开。对照预期与实际，评价是信息不足、执行偏差、外部变化或待证；不因事后结果不佳就断言原决策错误，也不因单次获奖就声称决策方法有效。只有受控研究才能支持因果增益，A4−A3 是冻结知识包的效果，不是全部 ANF 效果。负向迁移和撤销反馈保留，经 ANF 验证后才能影响正式能力；不自动改变权威政策。

## 7. 经营页面与 Agent 交互

经营首页：真实 KPI、关键事件、异常待办、数据新鲜度；市场：地图/数量/渠道和趋势；机会：管线、瀑布、资格与跟进；项目：计划/预测/实际及科研评价；团队：资源负载、资格、冲突；经济：现金/完整成本/预留/确认奖金/实收；学习：跨任务验证；决策中心：开放问题、选项、影响、权限、历史结果。每张卡或图可下钻到相同过滤和粒度的事实及证据，不直接暴露受限原始内容。默认无实际账本显示未接入，不显示0、100%或虚构趋势。颜色基于批准阈值和数据状态；未知独立于风险等级。

Agent query contract: metric refs + object refs + filter/time + access scope -> observation/evidence + limitations. Diagnose 返回已测变化与备选解释，Forecast 返回场景/假设/未知，Propose 返回选项与约束。Query 不改状态；ActionProposal 不执行；有效授权后通过 TRS 控制入口执行才产生 ActionReceipt；结果未知必须对账，前端无权擅自提交/重试。页面、Agent、导出共用指标版本与 query_id。历史查询注明截至时间。没有真实后端则只能演示查询/设计，不假装连接 OMP。

## 8. 实际输入检查与演示验证

本轮读取 R01 种子、R03 来源 CSV、R04/05 演示 JSON 及 TRS D09/D10、ROI 总本体等相关内容。实际文件检查：15个唯一候选ID，35个唯一来源ID；优先级2重点/1储备/1快速筛查/10观察/1待核验；15个资格字段UNKNOWN；21 DIRECT/1 DIRECT_SECONDARY/13 REFERENCE；35 NOT_RUN；16 P1/19 P2。项目、团队、实际进度、成本、到账、主办方国家字段非空均为0条；地点非空2条。未做全球普查或实时规则重核；不是已确认有效机会/项目数为零。`ROI_Performance_Seed_Snapshot_v0.1.json` 含文件摘要及可计算值；严格奖金总额、经营收益、实时运行指标均未知。`ROI_Decision_Demo_v0.1.json` 为独立合成数据：已验收10%、计划30%、差−20pp；资源两槽位已满、第三任务不准入；11时边界释放一项，仍需资格/预算/依赖/授权检查。演示时间不与真实台账混合，不声称计划延期由资源冲突造成。实际计算复核仅为文件与示例算术，不是生产系统测试。

## 9. 验收场景（设计，不声称执行）

| ID | 输入/反例 | 必须输出 |
|---|---|---|
| PD01 | 一个机会三个Lead | 3线索、1已解析机会；未解析不得假定1 |
| PD02 | 两赛道共享同一奖金池 | 单一RewardScheme计一次 |
| PD03 | 同额两个不同奖池 | 各计一次，不按金额去重 |
| PD04 | 一个项目多个实验，连接成本表 | 原始成本粒度去重、金额不放大 |
| PD05 | EUR/USD、实物奖励、首奖、下限 | 保留分类及币种，严格总池排除不可比项 |
| PD06 | 成本/收入无接入 | UNKNOWN，不显示零盈利 |
| PD07 | 零分母比率 | N/A；未观测分母UNKNOWN |
| PD08 | 监测失败 | 不报告新增机会为0 |
| PD09 | 同一国家多角色、多地赛事 | 地域角色明确；各组非可加或守恒分摊 |
| PD10 | 规则延期后回看旧决策 | 当时已知视图保留；重述另版 |
| PD11 | 漏斗进出、去重修正 | 期初到期末可复算；修正独立 |
| PD12 | 随访未成熟队列 | 转化率注明截尾与覆盖 |
| PD13 | 原计划变更、验收撤销 | 保留基线，当前有效进度重算 |
| PD14 | 工作完结但无性能提升 | 执行完成与科学裁决分别显示 |
| PD15 | 不同任务分数或协议 | 不盲目加总；任务内比较 |
| PD16 | 父子预算共享、费用未结算 | 保守余额，祖先约束同时满足，未对账不释放 |
| PD17 | 预算阈值16.67% | 不标为获奖概率 |
| PD18 | 资格未知且奖金很高 | 不批准执行；限定调查或 HOLD |
| PD19 | 方案求解可行但未授权 | 只生成提案，不生成执行成功回执 |
| PD20 | 受限隐藏评测指标查询 | 按披露约束返回，不能经聚合旁路 |
| PD21 | Agent与网页同指标同过滤同快照 | 值、单位、未知状态和证据一致 |
| PD22 | 决策执行后未取得结果 | 等待证据/INCONCLUSIVE，不填实际值 |
| PD23 | 合成演示与真实数据一起导入 | 生产经营统计拒绝演示命名空间 |
| PD24 | 评价或阶段授权撤销 | 受影响动作与指标重新核验，历史保留 |

## 10. 落地与未决事项

先支持现有种子/来源的可重算只读查询、过滤与证据下钻；再接一个已授权真实项目的计划、活动和成本；然后接实际 OMP 状态与有授权的提案/回执；最后评估 BI/语义层/预测组件。与 R07 菜单及 R08 交互设计对齐。未接真实系统、未建立获奖预测模型、未重新核验当前赛事日期、未执行正式实验、未安装组件。实际 DRTM 接口、TRS 尚未关闭的权威代次/预算并发/撤销/提交恢复门禁，以及知识治理、权限、公式版本与指标字典均须在对应放行前核验。本文件及伴随字典为设计稿，不能当作生产查询逻辑或开发授权。
