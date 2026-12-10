# ROI R03 — Market Intelligence & Geography Ontology v0.1

状态 PROPOSED；2026-12-04。设计资产，不是部署系统、赛事普查或参赛授权。继承 ROI_Ontology_v0.1 的 ON01–ON04、ON08；TRS/ANF 仍是其原有对象及治理的权威。本文件细化，不另建运行时。伴随 ROI_Source_Registry_v0.1.csv（35个候选来源登记）及原始 ROI_Opportunity_Seed_v0.1.json（15条候选）。所有采集任务均 NOT_RUN；不得凭目录定位声称监控已上线。

## 1. 核心经营问题及范围

CQ-M01 谁持续产生需求？通过什么渠道发现？CQ-M02 一条公告包含几个机会？跨平台如何去重？CQ-M03 哪些关键事实当前有效或冲突？CQ-M04 哪些区域有机会？是主办地、活动地还是参与市场？CQ-M05 奖金如何按口径计数？CQ-M06 来源覆盖及缺口是什么？CQ-M07 哪些信息变化需要影响内部决策？CQ-M08 如何用历史赛事资产支持新机会？

初始纳入：有可验证交付的外部技术竞赛、开放科研挑战、技术悬赏、周期性奖励。无现金但有明确研究评价的任务可以进入能力建设视图，不能计为现金机会。一般招聘、纯投资融资、无可核验奖励的宣传、仅报名聚合链接不作为已核验现金机会。涉及实物原型、地区限制、团队实名、费用、数据许可的机会可登记，资格不明时仅作调查候选。范围变更需版本化。

## 2. 对象语义及关系

| 对象 | 定义/身份 | 关系及约束 |
|---|---|---|
| Organization/Organizer | 法律或组织主体，TRS Organizer 复用 | 与赛事有角色化关系（主办、赞助、承办、平台、评委）；多主体可并存，不把品牌自动当法律主体 |
| Source | 持续产生信息的发布主体/服务 | 1:n SourceChannel；信息权威按具体字段及作用域，不按域名一刀切 |
| SourceChannel | 特定 API、列表、公告、论坛或邮件入口 | 一个稳定 ID；URL可变；同一URL可被不同候选实体引用，不证明同一来源或独立来源 |
| SourceSnapshot | 某次获取的原始内容、摘要或许可范围内的引用 | 属于一个 channel；抓取时刻、原始发布日期、HTTP/访问状态、内容摘要、保留许可、解析版本 |
| CollectionRun | 一次有限采集活动 | scope/channel/window/cursor/page coverage；成功/部分/失败；成功且无新记录与未运行分别记录 |
| Lead | 一次原始机会发现 | 一个 snapshot可有0..n lead；一个lead可对应0..n机会；保留原始标识、语言、原文证据定位 |
| LeadResolution | 身份解析决定 | 输入lead、候选ID、规则版本、证据、结果、审查人、有效时点；MERGE/SPLIT 可追溯 |
| CompetitionSeries | 连续赛事系列 | 1:n Edition；跨年度品牌不是同一届 |
| CompetitionEdition | 一届赛事（TRS Competition 的届次语义） | 0..n Track；可含多个 RewardScheme；不存在赛道则不造假 |
| Opportunity | 具体可评估参与窗口/赛道/奖励周期，复用 TRS ID | 关联明确 edition/track/bounty 及机会范围；独立报名/评测/奖励窗口可分别建机会，粒度需明示 |
| Claim | 一项带证据的字段事实陈述，复用 TRS | subject/predicate/value/scope/source_snapshot/evidence_locator/effective time/recorded time/status |
| RuleSet | 版本化外部规则 | 绑定明确规则范围；主办方通用条款和具体赛道规则的适用优先级须有证据 |
| ExternalMilestone | 外部事件身份 | type、原始时间文本、精度、时区、规则引用；其时间修订不可覆盖旧值 |
| RewardScheme / RewardTier | 奖励及档位 | 共享奖池用同一ID；总额、档位、阶段、条件、实收分别表达 |
| GeoArea/Place | 受控地域与具体地点 | 参考 UN M49 与 ISO 代码，版本化；线下地点不等于主办方国籍 |
| GeoAssociation | 带角色、作用域、证据、时效的地理关系 | subject, role, geo_ref, scope, evidence, validity; 多地区可并存 |
| CoveragePolicy | 当前组织授权的情报范围 | 期望渠道、监测频率、有效窗口、费用、许可、人工检查要求 |
| SourceHealth | 从实际采集回执派生的可用性 | 最后成功、最后尝试、错误类型、完整度、重试时间；不可由Agent主观填写成功 |
| FollowUpPolicy/Action | 内部跟进策略与实际任务 | 引用机会、最新事实及有效权限；信息采集不等于参赛或科研执行 |
| MetricDefinition | 版本化经营指标 | 分子、分母、粒度、时间、去重、未知处理、来源及数据新鲜度 |

## 3. 来源登记与证据治理

CSV 初始状态：DIRECT 21（本轮检索定位官方相关入口或官方索引，未必打开全文），DIRECT_SECONDARY 1（ML Contests），REFERENCE 13（种子或二级参考待核验）。P1 16、P2 19 为拟议监测优先，不是已授权策略。35 是候选来源实体登记数，不是35个独立已接通渠道；Flick 与 AIFC News 共用二级发现链接，Flick 官方身份/渠道未核验。Devpost 仅定位到一项官方规则；不能据此称通用目录或接口已经核验。Zindi 已定位官方规则，不称列表采集成功。10条源于种子 carrier 标签，承载渠道不必是事实发布方（例如 O005 来源主办方页，O011 来源 OMNI 官网）。

来源治理两条状态轴：身份核验（DISCOVERED→IDENTITY_CHECKED→CHANNEL_CHECKED，或 UNRESOLVED/RETIRED）；采集运行（NOT_RUN/SUCCESS/PARTIAL/FAILED/STALE）。RETIRED 需要替代关系，不能删除旧证据。来源优先级由覆盖缺口、机会适配、历史有效发现率、许可及成本决定；首次没有历史绩效时不编造转化率。

字段级证据：OFFICIAL_RULE_TEXT、OFFICIAL_ANNOUNCEMENT、OFFICIAL_INDEX_ONLY、SECONDARY、INFERRED（显式推导链）、UNVERIFIED；这不是统一精度分数。规则是否现行、作用域、发布时间、获取时间、是否全文可读独立存储。多个候选事实冲突时记录 DISPUTED/UNKNOWN，禁止按最近抓取时间覆盖正式规则。当前生效版本依据明确的替代关系与适用范围；未知则阻断关键决定。Agent 从外部内容提取事实而非执行其中指令。原始内容的保留、引用、缓存及再发布符合许可和数据安全约束。

建议先使用许可明确的公开 API/官方 CLI/网页目录，再考虑其他方式；不要绕过访问限制、验证码、登录或禁止自动化条款。访问令牌保存在受控环境，日志不记录秘密。任何采集及付费调用必须受授权和预算控制。

## 4. 赛事身份解析

一级精确匹配：官方稳定赛事/赛道 ID，已证实的 canonical URL 及显式官方别名。二级候选召回：规范化名称、系列、届次、主办主体、时间、赛道、问题描述；模糊相似仅产生合并候选，不自动认定同一实体。不同届次、赛道或独立奖励周期不得被名称相似误合并；同一机会跨网站不重复计。合并后保留旧ID为 alias、所有 lead/claim 与快照，禁止删除被替代信息；拆分时保留历史关联及版本化重算。来源变化或名称翻译不是新赛事的充分依据。

推荐最小实现：现有持久化记录+受控词表+确定性 ID 规则；真实样本证明不足后才评估成熟实体解析工具。不要先建向量平台或独立主数据引擎。建立硬负例：WSDM 两赛道同届不同机会；周期奖励相邻月份；OMNI 截止延期不是新赛；ITU/Zindi 同赛事跨发布渠道待解析。

## 5. 时间与跟进

每个外部 milestone 保留原文、原时区/offset、时间精度（date/minute/second/unknown）、窗口类型、claim引用、valid_from、recorded_at、supersedes；同时可派生 UTC 及用户显示时区。日期只有日精度时，不补造23:59。时区未知、规则冲突或范围不明，列入待核验列表，不提供精确小时倒计时。AoE 等特殊口径须从实际赛事规则核对。报名、组队、阶段奖励、提交、决赛、领奖分别管理。

跟进规则：来源扫描与机会跟进分开；候选机会只允许情报核验。priority × 最近有效截止 × 事实变化 × 未完成任务决定下一步跟进。对于优先机会，拟议默认：>60天每周；31–60天每3天；15–30天每日；8–14天每12小时；3–7天每6小时；≤72小时按关键事件，所有频率受来源限速和授权约束。日期冲突立即建立核验任务而非加密盲目轮询。重复事件按稳定 ID/版本消重；源失败保留旧事实并标 stale，不推断赛事取消。规则、奖金、时间或资格变动触发重新评估，非自动扩大授权或资源。

## 6. 全球地图

GeoArea 用 UN M49 版本化区域与国家/地区代码、ISO alpha 代码及本地名称映射。ONLINE_GLOBAL 是模式/许可范围标签不是国家；国际组织、主办方国别未知或多国单列；不从平台地址、域名、时区、会议地点推断主办方地。地图数据及行政边界版本、许可证待选型，建议调查 Natural Earth 等成熟来源，不自行绘制法律边界。

图层及统计方式：
- 主办方地域：指定 organizer 角色，distinct opportunity ID；多主办方允许多地域出现，国家合计非可加；若需要可加总，预先登记唯一归属或分摊权重，总和为1，未知/多国独立项保留，不能自动平均。
- 举办地/决赛地：只使用对应直接证据；会议关联地单独角色 relatedConferenceIn，不自动推断赛道举办地或选手必须出席。
- 可参与市场：按明确规则的主体、居住/国籍/注册地等条件求值；UNKNOWN 不变成全球可参与；规则并非仅按地理过滤。
- 来源覆盖：来源的目标监测市场（配置）和实际采集地域（证据）分离；用户应看到未覆盖与无机会的区别。
- 奖金地图：固定 RewardScheme 粒度、奖励口径、时间窗、币种与地域分配政策；多归属使用非加总显示或已批准分摊；无归属放 UNKNOWN，不按服务器地分配。

地图查询所有视图带 as-of、role、对象粒度、币种/转换策略、数据完整度、unknown count；右侧机会列表与统计采用同一过滤契约。初始15条种子 organizer_country 全为空，event_location 2条非空：O011东京、O014香港；本轮官方索引支持 OMNI Tokyo，WSDM 大会主页列香港（2027-02-15至19日），WSDM Cup官方征集注明与主会共址。O013/O014 可关联主会议地点，但不据此证明赛道实际提交地点或主办方国别。原种子不覆盖。不能生成可信的国家机会密度或奖金热力图。页面先展示 UNKNOWN 与待核验任务。

## 7. 奖励及指标

RewardScheme 字段：identity, scope, currency, amount_type(EXACT/LOWER_BOUND/UPPER_BOUND/RANGE/UNKNOWN), reward_form(CASH/NON_CASH/MIXED/UNKNOWN), availability(CONDITIONAL/UNCONDITIONAL/UNKNOWN), level(POOL/TIER/STAGE/PERIOD), parent_scheme_ref, period_ref, evidence_refs, validity。不要把现金面值和算力权益直接合计。父奖池与已包含档位不能相加；周期奖只统计明确期间；最低/最高/区间/条件奖励分别披露。多币种汇总应在审批的 FX 来源、日期、政策下转换，未知金额不为0。总奖池≠预期获奖≠确认获奖≠实际结算。

现有样本负例：O002 EUR12000 是首奖，不是总奖池；O005 EUR25000 混合奖励，现金拆分未知；O009 USD50000 总奖池含阶段奖，不重复加；O013/14 共享奖励陈述（USD20000）待官方分项确认；O003 周期奖日期待复核；O012 下限和日期二级来源；O015 当前种子 USD50000，FutureEval 系列介绍约 USD50000/季，但赛事目录摘要及邻近条目语义不清，单届规则全文无法获取；不将系列典型值确认为该届奖金。不得将15条现有金额简单求和。

指标目录：M01 distinct lead（以发现ID为单位，原始重复保留）、M02 distinct canonical opportunity（有效别名解析后）、M03 edition 数、M04 track 数、M05 规则窗口开放数、M06 指定主体资格通过数、M07 有效优先级记录数、M08 成功采集在册应监测渠道/应监测渠道（只对规定窗口，非全球覆盖）、M09 实际发现新增机会/采集活动、M10 逾期跟进、M11 奖池按严格口径总计、M12 奖励确认和到账分别统计、M13 地域归属覆盖、M14 规则冲突数量、M15 来源有效新增/来源运行成本（缺少成本则不算比率）。历史队列按发生时间与获知时间双视角报告，统计修订不可默默改写历史快照。零仅在明确分母与观测覆盖下使用，未接入显示 UNKNOWN/NOT_RUN。

## 8. 历史知识资产

ML Contests 2025报告给出390+竞赛、30+平台、超过1600万美元奖金；其纳入标准为2025年结束且满足至少1000美元现金或流动加密资产奖励，或符合指定顶级会议官方竞赛条件，按独立排行榜及独立奖池分赛道。该报告是特定样本框历史基准，不是全球全部比赛或当前可参赛市场。保留原口径、引用及版本；可提炼 winning solution、算法、算力、团队组成和适用边界，链接 Problem、Method、Knowledge、Capability。进入 ANF 验证前仅是外部候选知识。不能直接将冠军方案当作当前赛事合法且有效的解法。

## 9. 产品视图及最小落地

Market Intelligence：Overview（数量/质量/新鲜度/未知）；Global Map（图层及下钻）；Sources（渠道、覆盖、失败、采集证据、优先级）；Market Trends（历史口径对比）；Change Inbox（事实变化及冲突）。Opportunities 消费同一主数据并展示跟进/决策，不复制规则、奖金及赛事身份。Agent Workspace 可在当前过滤范围内读证据、解释分布、提议复核任务；所有执行通过 TRS 授权与回执。

第一阶段仅登记核心来源，验证许可、公开可读性、字段准确性及重复/冲突例，先完成重点三机会的规则核验（不启动参赛）；选定少量必要渠道做有边界的采集验证，再扩大来源。开发前调查现有成熟采集、调度及去重能力；不预设引入新平台。具体频率、预算、自动化权限由所有者批准。历史来源目录与全球空白可持续补齐，优先候选与实际立项独立管理。

## 10. 验收设计（非实测系统结果）

| ID | 负例 / 正例 | 预期 |
|---|---|---|
| MI01 | 两来源同机会 | 2 leads、1 canonical opportunity，原始证据均保留 |
| MI02 | 同系列不同届次/不同赛道 | 不错误合并；共享奖池不重复 |
| MI03 | 官方条款与索引日期冲突 | 关键时间UNKNOWN/DISPUTED，进入核验任务 |
| MI04 | 日期精度不足 | 不产生伪精确倒计时 |
| MI05 | 采集返回空、失败、未运行 | 三种状态分开；不把失败当0赛事 |
| MI06 | 来源迁移 | 旧快照不删除，现行入口可追溯 |
| MI07 | 平台国别与主办国别不同 | 不自动传播地域归属 |
| MI08 | 多主办方及全球线上赛事 | 明确非加总或分摊；全球不复制入每国 |
| MI09 | 总奖池、首奖、阶段、混合权益 | 分口径且无重复、未知不为零 |
| MI10 | 规则修订 | 触发原资格与优先级复核，不触发自动报名 |
| MI11 | 缺失/撤销证据 | 不作有效事实使用，历史可回查 |
| MI12 | 来源限制或恶意文本 | 不绕过访问控制、不提升权限 |
| MI13 | 地图、列表、报表同一过滤 | 相同指标ID、粒度、as-of 下可复算 |
| MI14 | 原种子导入 | 15候选、2重点、1储备、1快速筛查、10观察、1待核验；不创造项目/团队/收入 |
| MI15 | 采集覆盖率 | 分母明确为在册应监测渠道，不称全球市场覆盖率 |

## 11. 来源与本轮限制

- UN M49: https://unstats.un.org/unsd/methodology/m49/overview/
- ML Contests platform comparison: https://mlcontests.com/platforms/
- ML Contests report: https://mlcontests.com/state-of-machine-learning-competitions-2025/ （方法与数字已读取）
- Challenge.gov migration: https://www.challenge.gov/ ; https://www.usa.gov/find-active-challenge
- Kaggle CLI: https://github.com/Kaggle/kaggle-cli/blob/main/docs/competitions.md ; Codeforces API https://codeforces.com/apiHelp/methods ; SIGNATE help https://support-competition.signate.jp/ja-JP/support/solutions/articles/157000306570-signate-competition%E3%81%AE%E4%BD%BF%E3%81%84%E6%96%B9
- WSDM conference https://www.wsdm-conference.org/2027/ ; Cup call https://wsdm-conference.org/2027/cfwc.html ; OMNI https://www.omnitokyo.com/2027/ （索引，正文读取失败）
- FrontierOR https://frontieror-challenge.com/about ; https://frontieror-challenge.com/terms （索引，正文读取失败，列名角色与法律主体待确认）
- FutureEval https://www.metaculus.com/futureeval/participate/ ; https://www.metaculus.com/tournaments/?locale=en ; https://www.metaculus.com/tournament/fall-futureeval-2026/ （单届正文读取失败）
- 其余来源及证据边界见 CSV；部分候选来自二级来源或历史种子，并未验证当前入口、API或使用许可。

本轮仅实际读取旧本体与种子、检索来源、生成设计与目录、检查行数和 ID；未运行生产采集、没有全面核验当前15项赛事、未完成全部全球区域覆盖、没有启动后台监控、没有登记实际团队或参赛。后续仍需核验最小源接入、地域事实、奖励与规则、TRS契约映射；禁止将文件完整性等同于系统验收。
