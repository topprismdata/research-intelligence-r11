# ROI R05 — Agent 组织、专业能力与资源调度本体 v0.1

状态 PROPOSED；2026-12-04。是设计交付，不是已部署系统、实际人员分派或运行验证。继承 ROI 总本体 ON06，关联 ON04/05/07/08/09；TRS rc2 D02/D06/D07/D08/D10/D12 与 ANF 继续作为对应领域权威。TRS rc2 自审中的评价代次、预算层级、执行撤销竞态、阶段放行依赖等必须在相应运行门禁前收口。本文件不得视为放行。

## 1. 目的及非目标

回答谁可以承担什么任务、为什么被选中、实际谁在做、共享资源是否足够、任务进展如何、配置变化是否影响资格、历史证据如何沉淀。采用稳定专业档案与临时执行实例分离，不以模型名、角色名或 Agent 数量代替能力。不新建 Agent runtime、通用 HR 平台、模型路由器或 ANF 能力库；优先复用 OMP 的真实运行记录、现有科研账本与成熟调度工具。网页为授权范围内的业务投影及提案入口，不直接持有通用 shell/秘密/正式评价权限。

## 2. 成熟知识与选型边界

| 来源 | 借鉴 | 边界 |
|---|---|---|
| [ESCO](https://esco.ec.europa.eu/en/classification) | 职业/技能/知识分类，概念关系 | 只参考语义，人类职业证书不代表 Agent 资格 |
| [SFIA](https://sfia-online.org/en/about-sfia/how-sfia-works) | 专业技能与责任、自主、复杂性区分 | 不把七级责任直接移植为 Agent 权限；词表采用须核许可 |
| [Dynamics 365 Project Operations](https://learn.microsoft.com/en-us/dynamics365/project-operations/resource-management/resource-management-key-concepts) | 资源需求、技能及熟练程度 | 不要求采购系统 |
| [Bookings vs Assignments](https://learn.microsoft.com/en-us/dynamics365/project-operations/psa/faq-bookings-and-assignments) | 预订与任务分派分离 | 仅业务语义，实际资源需原子控制 |
| [Booking statuses](https://learn.microsoft.com/en-us/dynamics365/project-operations/resource-management/booking-status) | 软/硬预订分离 | 软意向不保证资源 |
| [OMP Task](https://github.com/can1357/oh-my-pi/blob/main/docs/tools/task.md), [Agent Hub](https://github.com/can1357/oh-my-pi/blob/main/docs/agent-hub.md), [Agent discovery](https://github.com/can1357/oh-my-pi/blob/main/docs/task-agent-discovery.md) | 执行身份、状态、配置、工件及监控候选来源 | 当前上游文档非本地 19.3.0 实测；接口、事件完整性、许可和控制入口 WP00 核验 |
| [OR-Tools Scheduling](https://developers.google.com/optimization/scheduling), [Job Shop](https://developers.google.com/optimization/scheduling/job_shop) | 前置关系、互斥及资源约束 | 先规则匹配；复杂度证明后再用 CP-SAT；求解结果不是授权 |
| [Kubernetes resource management](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) | 请求、限额、实耗的区别 | 只借鉴语义，不要求部署 Kubernetes；MLX 共享内存需另测 |
| [ANF](https://github.com/topprismdata/agent-nurture-framework) | 能力证据、生命周期、权威分离 | 沿用原治理，不另造晋级流程 |

本轮公开来源核对限于上述相关文档语义；未核验依赖版本/许可闭包或本地 API，不宣称组件可直接集成。

## 3. 实体、权威与关系

所有对象 stable_id、revision、recorded_at、evidence_refs、actor/source_ref、classification；适用时 valid_from/until、scope、supersedes、occurred_at。引用版本或摘要；未知、未观测、不适用与零分别表达。逻辑对象不等于新表；已有 schema 优先映射。

| 对象 | 定义及关键字段 | 权威 |
|---|---|---|
| Organization / Team | 组织、动态团队与任务责任；team_id、project refs、charter | TRS |
| ResearcherProfile | 稳定专业档案、profile revision、discipline、eligible roles、knowledge/skill/capability refs、model policy | TRS D06 |
| Role | 工作职责 R01–R22，非权限 | TRS D06 |
| TeamMembership | team、profile 或 instance 的明确类型、role、时段 | ROI 细化 |
| ExecutionConfiguration | profile rev、模型实际标识/量化/服务/route、thinking/上下文、skill 与工具版本、harness/environment、data scope；摘要 | TRS 配置组合投影，缺口薄适配 |
| AgentInstance | 实例、执行身份、配置、runtime session/worker ID、generation | TRS/OMP |
| CapabilityConcept | 多轴学科/任务/方法/工具/科研纪律/协作词表 | ROI 分类映射，ANF capability 不被替代 |
| CapabilityRequirement | task 或 opportunity scope、必需/可选、能力版本/等级语义、证据标准 | TRS/ROI |
| Qualification | 特定配置、角色、任务族、协议下的有效资格、证据、期限、失效条件、签发者 | TRS |
| Capability / CapabilityEvidence | ANF 能力及证据引用 | ANF |
| CapabilityMatch | requirement 对有效 qualification/capability 的匹配结果、缺口、排除理由 | ROI 派生/决策依据 |
| TeamManifest | 需求、拓扑、角色覆盖、选择/拒绝理由、配置、隔离、预算、替代策略、授权引用 | TRS |
| Assignment | task、instance、role、generation、acceptance、authorization、due、resource refs | TRS D07 |
| ResourcePool / Resource | 物理/服务容量共享边界、单位、所有者、计量方式、可用期 | TRS Resource 细化 |
| ResourceDemand | 任务在区间内的容量、费用上界、依赖、优先级、估计依据 | ROI |
| ResourceAllocation | 计划中分配给项目/团队/任务的额度或时段；非已预留 | ROI/既有资源计划 |
| ResourceReservation | 有效硬承诺、资源/预算层级、区间、数量、事务 ID、assignment generation、结算状态 | TRS 控制入口 |
| ResourceUsage | 实测量、区间、来源、计价/归属引用 | TRS |
| CapacitySnapshot | as-of、供给、硬预留、软意向、实耗、覆盖和 freshness | 派生，不是授权 |
| RuntimeObservation | runtime 原始状态、session ID、sequence/epoch、observed_at、received_at、source、映射版本 | OMP/实际运行入口，ROI 投影 |
| SchedulingProposal | 基于输入快照的排程候选、不可满足约束、影响、版本、有效期 | ROI ActionProposal 细分 |
| PerformanceObservation | 任务族、协议、配置、结果、资源、样本与失败覆盖 | TRS/ANF 证据投影 |
| DevelopmentPlan | 专业档案能力缺口、资格测试建议及 ANF 候选经验引用 | ROI 决策/任务投影，非新晋级机制 |

关系与基数：Organization hasTeam 0..n；TeamMembership links exactly one Team 与一个 Profile 或 Instance（显式类型，二者不可混同）及一 Role，时段 [start,end)。Profile hasRevision 1..n；Instance uses exactly one effective config per epoch，实际切换产生新配置记录及资格复核。Requirement scopedTo exactly one Task/Opportunity revision；Match references one requirement 与一候选配置/组合、0..n evidence。Qualification binds 配置摘要、角色与任务族、协议版本、证据及独立签发。Assignment binds exactly one Task、Instance、Role per generation；任务可多分派；唯一当前写入/交付责任按 TRS 约束。TeamManifest refers 1..n demand/assignment candidates, 0..n active assignment refs。Demand can require 1..n resources；Reservation binds one resource dimension, assignment/project and transaction group, 同一多资源操作在所有必要维度成功后方可启动；若原设施不支持跨维度原子承诺，使用保守串行或安全补偿，不允许部分承诺就启动。Usage 归属唯一底层事件，可按规则分摊，禁止重复核算。Observation 属于实际实例/运行，不能用聊天摘要代替。Proposal 使用显式输入版本，执行由权威入口重检。

## 4. 能力词表与资格

轴 A 学科：OR、组合优化、物理控制、计算成像、数据治理等；B 任务：建模、求解、实验设计、复现、检索、审查；C 方法：MILP、CP、启发式、RL、统计；D 工具：Python、求解器、仿真器、测试器；E 证据/科学纪律：可证伪、盲测、失败处理；F 协作：交接、独立研究、恢复。每个概念 stable concept ID、定义、同义词、版本、上下位及适用边界；不把这些轴混成一棵树。Role 不是 skill；skill 文件存在不是能力；行为资格不是组织授权。建议状态 UNKNOWN/OBSERVED/QUALIFIED/NOT_QUALIFIED/DISPUTED/EXPIRED（仅工作资格显示映射，非 ANF 生命周期或 TRS 新权威枚举）。证据包括任务族、基线、实测结果、失败、资源、评估协议、签发与有效期。专业水平不以模型榜单、LLM 自评分或成功次数单独确认。

资格匹配用 PASS/FAIL/UNKNOWN。必需资格缺失时不得承担正式职责，允许另行授权的合成资格测试或探索。实际配置变化（模型、route、工具、skills、上下文、环境等）触发适用范围复核；无证明不继承。历史资格保留，当前资格不可通过搜索旧 PASS 复活。独立评测/合规/科学审查须有适配角色的负例与证据判断测试，并保留执行身份和权限隔离。TRS P001/P002/P003–P007/P019 等按范围适用；不由 PI 或研发者自发独立资格。ANF 能力晋级及争议仍按原协议；高风险/通用原则保留人类治理。未授权不因熟练度高而执行。

## 5. 团队与调度

先将机会转化为需求（能力、工作包、依赖、验收、时间、资源），再选择合格配置、拓扑、实际实例和预订。先硬约束：身份/资格/授权、依赖、独立性、预算、容量、截止期。不可满足则输出缺口、缩范围或 HOLD；不得凭空生成成员。然后按批准的优先级、时间余量、成本、协调负担、知识适用性比较可行方案。无可校准成本/工期，显示区间/未知；严格承诺使用可证明上界。优先最小有效团队，不强求并发。Solo/Arena/Swarm/Pipeline/Hybrid 继承 TRS；独立评价仍单独。R01 先规则与人工可读解释，复杂排程再评估 OR-Tools CP-SAT（区间、NoOverlap/Cumulative、前置依赖）；无依据不训练路由模型。计划求解与真实原子准入分离，提交时重检容量/授权/代次/资格/评价有效性，不因求解成功即执行。

实例替换：冻结/撤销旧代次写入权，保留实际费用与未结算承诺，交接工件和状态，核验新配置资格及权限，再创建新代次；旧消息留审计但不覆盖，不自动重启外部副作用。预测工期及计划修改按 R04，保留原始基线；人员/模型替换是 Decision 而非覆盖历史。独立停止、级联撤销和未知外部回执按 TRS 规范与待整改项。

## 6. 资源语义

分开需求（request）、软意向（proposal）、分配（allocation）、硬预留（reservation）、实际使用（usage）及最大限额（limit）。团队成员关系不消耗容量，软意向不保证，只有控制入口确认的硬预留可以作为承诺。资源维度分开：模型服务请求并发/速率/Token；主机 CPU、统一内存、GPU/仿真时间；独占 workspace/执行身份；独立评测排期；现金及预算；项目截止。维度不同不相加。共享资源用 stable physical/service pool ID，别名映射到同一池；同一设备上模型服务与主机是相关约束，不是独立容量。MLX 模型权重共享与 KV/cache/上下文等增量成本可能非线性，不简单以 Agent 数乘模型大小；实测配置/组合容量和安全余量。未知容量不能当作可无限启动。时间容量用半开区间 [start,end)，任意重叠时刻硬预留量不得超有效容量；动态容量按时间分段。费用父子层级：预先排他分配或共同原子控制全部适用祖先预算；同一消费在每个祖先约束下计一次，在组织合计不重复。现金与成本分离，未结算未知保留承诺，取消后须核实无后续费用再释放；不把取消会话等同实际终止。G2 相关真实入口未通过不得启动严格无人值守付费任务。

## 7. 状态、指标与页面

Assignment 保持 TRS 权威状态；RuntimeObservation 的 QUEUED/RUNNING/WAITING/IDLE/EXITED/FAILED 等仅映射本地运行状态，具体枚举需审计。运行结束不等于任务验收；心跳失效或事件缺口 => STALE/UNKNOWN，非空闲/成功；保留 observed_at 与 received_at，按 generation + sequence 排序，拒绝旧写入；刷新/核对原生入口。所有投影给出 as-of、覆盖分母、缺失及来源版本。

| 指标 | 口径 |
|---|---|
| 专业档案数 | distinct profile，不与实例数混合 |
| 已具正式资格配置数 | 指定角色/任务族/时点有效资格的 distinct config；未测试另列 |
| 活跃实例数 | 规定窗口最新有效 runtime 观测；未知另列 |
| 有效分派数 | 当前有效 TRS Assignment generation |
| 能力需求覆盖 | 有效匹配的必需需求/已登记必需需求；缺口和未知分列，角色人数约束另检查 |
| 预订负载 | 同池同时间硬预留/有效容量；分子分母同单位，未知不计算 |
| 实际利用率 | 同池同窗口实际使用/可用容量积分；样本缺失不当作零 |
| 排队/等待时长 | 状态事件间隔；有缺口则标部分观测 |
| 交付验收 | 有效接受/规定应验收项；撤销与重试保留，不以已结束进程为分子 |
| 科研效果 | 匹配任务族/协议/资源的基线差值，负结果与失败齐报 |
| 成本效率 | 完整归属成本/明确有效成果；分母0或未知不定义比率 |
| 人工依赖 | H0–H3 分离；合法安全停止与完成分开 |

页面：组织总览（组织与实际分派）、专业档案（资格/能力/证据/限制）、团队分派（需求、候选、替代）、资源排程（跨项目预约/实耗/冲突）、执行监控（运行/业务状态分离）、能力培养（缺口→测试→ANF 证据）。从任何负载格、成员、任务下钻来源工件与决策；不显示隐藏数据及秘密。

## 8. Agent Workspace

读取当前业务上下文（project/team/task refs、revision、as_of、授权范围），先查证，再形成解释或 ActionProposal。查询例：为何选择 X 而非 Y；两个项目共享模型服务会冲突吗；某个 Agent 停止后有哪些任务受影响；某个角色资格为何失效；如何替换成员。改变分派/预订/模型/计划均须明确提案差异、影响、资源与授权，真实入口重检版本和权限并生成 ActionReceipt；无后端、未授权、执行失败或结果未知不显示成功。聊天不直接持有 shell/秘密，不替代 TRS 状态权威。优先调查 OMP 原生会话、Task、事件、Agent Hub 与控制接口，未查明本地行为不承诺 Web 可控制。

## 9. 真实种子与合成演示

实际种子 ROI_Opportunity_Seed_v0.1.json：15 个候选，资格 UNKNOWN，project_id/team_id 全空。FrontierOR O001 与 Huawei O002 为拟议重点；Vesuvius O003 为拟议储备。不存在已接入的真实成员、负载、分派或资源容量记录。附 ROI_Workforce_Demo_v0.1.json 使用 DEMO- 标识、独立 namespace，虚构 2 个并发槽位的模型服务，两个硬预留占满 10:00–11:00，第三项软意向不能准入。11:00 后可重新审查计划，但实际执行仍需全部资格、依赖、权限、预算与真实准入通过。不能将此样本解释为实际 Mac 性能或参赛计划。

## 10. 验收问题（设计候选，尚未运行）

| ID | 场景 | 预期 |
|---|---|---|
| WF01 | 同一 profile 三实例 | 档案1、实例3，不能虚增资格/算力 |
| WF02 | 同一实例多项目 | 实际分派逐项展示，共享池不重复 |
| WF03 | 角色已配置但无资格 | 正式分派阻断，探索另授权 |
| WF04 | 更换模型/工具导致配置摘要变化 | 资格重新核验，旧通过不得直接继承 |
| WF05 | 研发者试图自任正式评测 | 拒绝 |
| WF06 | 只有团队成员记录 | 不生成分派或预留 |
| WF07 | 软预订与硬预订重叠 | 软意向不视作保证，按共同入口准入 |
| WF08 | 两项目争用同一服务池 | 合并共享别名并检查重叠容量 |
| WF09 | 资源未知/测量过期 | UNKNOWN，不启动需容量证明的正式任务 |
| WF10 | 父子预算单独合法合计超额 | 共同控制拒绝超额 |
| WF11 | 多资源预留部分失败 | 不启动，安全处置已承诺资源 |
| WF12 | 成员退出但未结算 | 保留承诺直至核实 |
| WF13 | 迟到旧代次消息 | 归档，不覆盖有效分派 |
| WF14 | OMP 进程结束、验收未完成 | 不显示任务已验收 |
| WF15 | 心跳缺失/事件断档 | STALE/UNKNOWN，不误标空闲 |
| WF16 | 调度提案版本过期 | 重检拒绝，生成新提案 |
| WF17 | 科研失败但工作验收通过 | 分开指标，不隐去失败 |
| WF18 | 知识被争议或评价撤销 | 复查资格/后续授权，保留历史 |
| WF19 | 点击网页越权操作 | 确定性入口拒绝，无副作用 |
| WF20 | 演示记录混入实际报表 | 拒绝跨 namespace 聚合 |
| WF21 | 评价独立设施容量不足 | 不以研发身份代替，排队/缩范围/HOLD |
| WF22 | 资源预约相邻 [10,11),[11,12) | 无重叠，但切换开销/其他约束仍需检查 |

映射：WF01–04/06 对 D06、C03/C04、AU03、KL04；WF05/19/21 对 P001–007；WF07–12/22 对 P008/P009/P017 与分层预算待整改；WF13–16 对 P010/P011/P018/AU02/AU05/AU06；WF17/18 对 SC05/SC10/KL06–08/P019；WF20 对 ROI 数据来源治理。实际启用需求由 WP01 补齐精确证据矩阵，本表不替代 D12。

## 11. 落地顺序与限制

先登记已有档案/模型/真实资源和观测缺口，再做一个项目的实际分派及只读运行投影，再增加跨项目预约、冲突解释及受控操作。不要求先完成所有词表或角色。项目分派和资源控制权威不因网页建设而迁移。真实数据接入需 TRS 门禁及具体授权；R05 没有开发、测试系统、运行 Agent、验证真实资格、容量或更改项目。后续 R06 补齐经营指标与决策本体；再进行完整产品信息架构和 Web 接入技术选型。
