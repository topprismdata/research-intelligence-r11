# D09 · 研发经济与赛事机会

## 机会登记与筛选

机会类型：排名、阈值悬赏、首解、周期赛、科学贡献、开源悬赏、企业技术挑战。OpportunityRecord：official_source/version、organizer、task/problem、metric/evaluator、reward_distribution、deadline/timezone、eligibility/identity/region/team、AI use、Agent 内部协作及自动提交规则（分别核验）、IP/数据许可、支付条件/历史、竞争基线、所需能力与资源、风险、核验时间、未决项。资格 UNKNOWN 不等于 PASS。先真实性、合法性、技术可行性、经济可行性，再小验证、投入决策。不得以奖金池替代可获净奖励或绕过规则。

候选：FrontierOR、Huawei ICPC、Vesuvius 等仅作历史调查线索；D13 不冻结其当前状态或规则。WP07 执行时重新核查官方页面、有效期限、AI 使用及内部 Agent 团队、参赛主体、支付、提交方式、IP；不明确则 HOLD 或换赛。只选一项主攻现金机会；无需通用爬虫和提交器。对外提交另行授权 GX，见 D11。

## 投资决策

风险中性、固定成本及二元奖励的简化场景：盈亏平衡概率 p*=C/R（R 为净奖励，R>0）；这是需要达到的概率，不是预测。继续投入应比较剩余成本与增量收益/替代机会，历史沉没成本保留用于总回报；如果已有无需追加投入的获奖机会，应比较继续投入的增量价值，不能用总奖金代替增量奖励。多档排名用情景分析；缺乏校准数据不编造概率或期望收益。下一次实验必须明确可能观测、如何改变行动、最大成本及更便宜替代；无决策区分价值则不优先。组合采用硬约束、预算、Pareto 比较，不固定资金比例；仅在价值输入有可信定义时采用优化器。未到账奖金不能扩大可支配预算。

## 三套账本

Cash Ledger：实际到账与实际现金支出；Research Cost Ledger：实际归属的完整研发成本；Capability Ledger：经验证知识与迁移证据，不凭空折算金额。科研资产不得抵消现金亏损。账本为管理核算，不代替法定会计与税务。

CostRecord 至少包含 cost_id、usage_ref、project/run/assignment、activity_category、resource_type、quantity/unit、unit_price/source/version、currency、amount、billing_period、allocation_method、receipt_ref、status（estimated/reserved/actual/reconciled）、dedup_key。活动归类与成本来源是不同维度，避免模型费用和协调费用重复计入；全体失败、评测、知识、订阅、本地设备电费折旧维护、人工治理及交付费用均按批准规则计入。未能分摊的费用明确列为未决，不伪装成零。现金/有效成本/机会成本分别表达，FOCUS 可作技术计费映射，不强制完整部署。汇率政策保留原币、金额、日期、来源与换算口径。成本边界及计价在任何付费前冻结（WP08-A）。

RewardScheme 为已公布奖励，EligibilityAssessment 为资格，ExternalResult 为排名，Award 仅在第三方确认后创建，Settlement 为支付/冲销/退款凭证；状态机见 D07。奖励只按实际已到账金额扣除冲销计入实收；保留预计、确认、待结算和实收各字段，禁止重复支付记录。Settlement 包含 award_id、external transaction id、amount/currency/date、receipt_ref、type、reversal_ref（适用时）、对账状态。部分到账只计实际部分。收入是否计税及实际扣减遵循批准规则。

## 指标与解释

RealizedRevenue=净实收；CashNetFlow=实收−实际现金支出；FullCostNetReturn=对应范围实收−归属完整成本；CostPerValidCandidate=成本/有效候选数（分母零报告 N/A）；CostPerImprovement=成本/预定义有效改进（无改进不算）；CoordinationCostRatio=归属协调活动成本/完整成本（不重复）；SettlementCycle=确认至到账；MaximumCommittedLoss=未取得收入时最大已承诺损失；KnowledgeTransferBenefit=同任务质量/预算下 A4 与 A3 的实际差异，另列知识构建与维护成本。报告币种和期间一致；成本未完整对账则经济结论 INCONCLUSIVE。一个项目盈利不证明持续经营，多个经营周期包含未获奖失败项目才可研究该命题。

## 双主线经济止损与替代基线
Track B 与 Track A 并行，W1 核实至少一个真实问题和规则来源；W2 检查资格、可计算评价、时间窗口、净奖励/成本上界及现有工具基线；W4 检查可行候选和增量价值。任何一项关键条件 FAIL/UNKNOWN 且无合法低成本取证路线，停止对应投入或 HOLD 至明确触发条件；不可因八周尚未结束继续消耗。若现有工具已足够达目标，保留简单路线，组织实验仅在另有研究价值时进行。正式赛事登记报名、提交、预计结算日期与时区；不得以内部计划延误外部期限。
商业可行性（实收−完整成本）、组织增量价值（与 A-OBS 或受控现状基线比较，非随机历史只作描述）、持续经营（多个经营周期含未获奖项目）分开。比较缺失时标 NOT_TESTED/INCONCLUSIVE；单次盈利不证明 TRS 优于替代路线。Track B 保留有/无 TRS 的可比较基线、实际成本和外部结果；不能双重报名或违反赛事规则，必要时以 DEV 对照替代正式提交对照并明确限制。
