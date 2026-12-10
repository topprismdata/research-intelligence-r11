from pathlib import Path
import zipfile, hashlib, re, shutil
base=Path('/Users/guohongbin/Downloads/Research_Intelligence_R11/trs_docs/sandbox'); src=base/'TRS_v0.9.0-rc1_Development_Handover.zip'; dst=base/'TRS_v0.9.0-rc2'; dst.mkdir(exist_ok=True)
with zipfile.ZipFile(src) as z:
 for n in z.namelist():
  if not n.endswith('/'): (dst/Path(n).name).write_bytes(z.read(n))
for p in dst.glob('*.md'):
 p.write_text(p.read_text().replace('v0.9.0-rc1','v0.9.0-rc2'))
def edit(f,a,b):
 p=dst/f;s=p.read_text();assert a in s,(f,a);p.write_text(s.replace(a,b,1))
def add(f,s):
 p=dst/f;p.write_text(p.read_text().rstrip()+'\n\n'+s.strip()+'\n')
def write(f,s): (dst/f).write_text(s.strip()+'\n')
edit('README.md','先读 [D13','先读 [AGENTS.md](AGENTS.md)，再读 [D13')
edit('README.md','[来源登记](SOURCES.md)；','[来源登记](SOURCES.md)；[核心知识证据卡](KNOWLEDGE_CORE.md)；[唯一需求追溯矩阵](REQUIREMENTS.md)；')
edit('README.md','D12 是门禁权威。','D12 是门禁权威；REQUIREMENTS 是需求到测试的索引，不另定义测试或状态。AGENTS.md 仅为入口。')
add('D00_Charter.md','''## 双主线与最小价值目标（rc2）
Track A 验证组织能力；Track B 验证真实外部需求与经济机会。两者同等受重视、共享总资源约束、独立结项。Track B 从授权的公开调查开始，将真实问题、资格与获奖门槛反馈给 Track A，而不是等待全部组织设施建成。没有可行现金机会时 Track B 可终止，Track A 仅在仍存在独立科研价值和有效授权时继续；不得转移预算或改写现金目标。R01 的最小交付是一个合法、低成本、独立评价的科研闭环，加一项外部机会的可核实 GO/HOLD/TERMINATE 决策；奖金和正向协作效应不作为工程闭环的必然条件。D11 定义 W1/W2/W4 价值止损。''')
edit('D01_Knowledge.md','# D01 · 研究知识库设计','# D01 · 研究知识索引与知识库契约')
add('D01_Knowledge.md','''## 核心证据卡与重建边界
[KNOWLEDGE_CORE](KNOWLEDGE_CORE.md) 为 R01 核心选型提供陈述、定位、限制、反证及验证要求。它不是完整的十五轮研究原文库；此前历史数字、未定位的论文和候选组件不升级为事实。WP00 优先核验拟采用组件（D03）实际版本及许可，补齐受影响的证据卡；WP01 在 G0.5 授权内验证引用。WP00 只读调查允许知识索引尚不完备；进入 G1 前必须补齐实际采用组件的选型证据，进入 G3/GX 前补齐对应研究/赛事证据。不得因未重建全部历史资料阻断只读审计。''')
edit('D02_Ontology.md','Review 检查活动；Verdict 裁决','Review 检查活动；Verdict 裁决（结论与有效性分开）；ValidityEvent 裁决有效性事件')
edit('D02_Ontology.md','| Review | produces | Verdict | 1..n，限定批准范围 |','| Review | produces | Verdict | 1..n，限定批准范围及对象/协议版本 |\n| Verdict | evaluates / dependsOn | Evaluation/Artifact/Policy | 绑定实际对象和全部关键依赖版本；1..n 依赖 |\n| ValidityEvent | changesValidityOf | Verdict | 1；独立保管方追加事件，不改写原结论 |')
add('D02_Ontology.md','''## 时间与有效性
规则、资格、授权、证据和裁决记录区分 recorded_at（何时登记）、valid_from/valid_until（适用时段，未知显式 UNKNOWN，不推定长期有效）、revision（版本身份）；外部事件发生时间另记 occurred_at（未知可空并说明）。记录时间不得倒填以伪装当时已知。有效性由当前依赖版本、时间范围和 D07 的有效性事件共同决定。原始观测不因撤销而删除；历史 as-of 与当前可用性分开。正式提交及晋级的决定性有效期未知即 HOLD。C16：失效、争议、撤销或过期裁决不得作为有效晋级/提交/能力验证依据；依赖链递归标记待复核，按 D07/D08 处置。需求映射见 REQUIREMENTS。''')
add('D03_Components.md','''## DRTM 适配与核心审计范围
053 是方法候选而非可运行引擎。WP00 只读定位所有者指定的 DRTM/Prism Intelligence 资产，记录仓库、版本、实际契约、输入/输出、适用约束及决策证据；若访问未授权或没有可用实现，记 UNKNOWN/NO_MATCH，R01 使用 D09 的规则过滤与 D07 Decision 记录，不自行实现通用 DRTM 引擎。该降级不阻断其他已授权研究。核心来源见 KNOWLEDGE_CORE；许可证、源码版本与许可闭包未实测均不得写作已审计。''')
edit('D04_Architecture.md','→ Decision（DRTM 适配，机会/组合/终止）','→ Decision（DRTM 候选适配；若无适用实现，使用 D09 约束过滤及 D07 决策记录）')
add('D04_Architecture.md','''## 信任边界与外部运行
研发及组织协调 Agent 不在可信计算基础内。D08 唯一定义 TCB、威胁模型、独立停止与评价有效性。项目编排和组织级唤醒不是同一能力；未实测 AU09 不宣称持续经营。最小运行范围由 D11 选择，未启用能力的入口禁用。运营/独立评价/资源控制不接受研发方自行签发的权限。''')
add('D06_Team.md','''## Bootstrap Qualification
首轮无资格成员仅进入合成、无真实凭据、无外部副作用的资格域；提供冻结的公开/合成任务与确定性评分器。所有者或独立合法保管者预先指定评价控制身份、任务、协议和允许资源；候选 Agent 不批准自身资格或修改评分器。初始资格仅绑定任务类别、配置、权限范围和证据，不等同 ANF 稳定能力。评价控制设施的入口与保管独立性先过 G2 适用 P0；资格阶段的合成检查可在 G1 内验证，不赋予正式职责。正式评审 Agent 的判断必须由独立证据及合法签发机制约束，不以模型自评启动信任。未通过则替换、缩范围或 HOLD。''')
edit('D07_Protocol.md','| Candidate | DRAFT→FROZEN→VERIFIED/REJECTED/INCONCLUSIVE；上述状态→SUPERSEDED（新版本独立创建） | 研发冻结；只有独立评测域写正式裁决；再次评价需合法新请求及查询额度 |','| Candidate | DRAFT→FROZEN→SUPERSEDED；DRAFT→SUPERSEDED（新版本独立创建） | 研发冻结；工件状态不含评测结论；冻结工件不得修改 |\n| EvaluationVerdict | 初次签发 conclusion=VERIFIED/REJECTED/INCONCLUSIVE；validity=ACTIVE→DISPUTED→ACTIVE 或 REVOKED；ACTIVE→REVOKED；REVOKED 终态 | 仅独立保管方写有效性事件；恢复 ACTIVE 必须追加独立复核证据，不改变原 conclusion；重测创建新 verdict ID |')
edit('D07_Protocol.md','不得称正式 VERIFIED。','不得称正式 VERIFIED。正式晋级要求冻结候选及当前有效、结论 VERIFIED 的独立评价；不得按候选工件状态推断已通过。')
add('D07_Protocol.md','''## 评价有效性与级联撤销
EvaluationVerdict 绑定 verdict_id、candidate digest、evaluator/environment/protocol/dataset refs、依赖裁决、结论、签发者、valid_from/valid_until、recorded_at 与证据；ValidityEvent 追加 old/new validity、原因、影响范围、签发者和证据。失效发现→独立保管方即时标记 DISPUTED 或 REVOKED→使依赖该裁决的晋级、资格、GX 授权及 ANF 证据待复核→阻断未发生的操作。已产生外部副作用不得假定可撤回，运营记录并按有效规则与授权处置；保留旧裁决、旧工件和外部回执。若需重评，须新请求、有效查询额度和协议；原撤销裁决不复活。过期或依赖 UNKNOWN 也阻断使用；历史报告显示当时结论与现时有效性。执行入口在副作用前重新检查有效性（D08/P019）；并发撤销与提交按可证明顺序处理，已在途进入核对流程。''')
add('D08_Governance.md','''## 威胁模型与最小可信计算基础（TCB）
保护对象：权威政策、资格与预算、隐藏数据/正式评价、冻结工件、外部凭据、原始证据。非可信主体：PI、组织协调 Agent、所有研发/候选程序、外部文档、生成 Skills、模型响应，以及未受控工具/插件。信任仅授予实际执行设施和其指定保管身份：授权与撤销入口、原子资源控制器、独立评测控制器及结果保管、候选隔离设施、经过授权的运营入口。宿主 OS/管理员、容器守护进程、模型服务/网关、外部评测平台属于显式信任依赖：WP00/03 记录版本、权限、管理者、共享路径/网络与残余风险；若研发可控制任一关键依赖，则该边界不成立，HOLD 或改用独立设施。不宣称防御受信管理员、内核漏洞、供应商作恶或所有侧信道。不得将 shell 全权、Docker socket、共享秘密、可写评测挂载授予研发。独立评价和停止设施不由 PI 创建授权。P007/P012 验真实路径与正负对照；未核实的依赖默认不放行。

## 隐藏信息的最小披露
对每个任务登记允许输入、允许输出字段/尺寸、日志/错误、时间反馈粒度、临时文件、网络目的地、查询次数及保留/销毁政策。仿真控制：独立控制器保管种子及环境；组合优化：候选只接收任务规定实例；ML：独立测试执行；外部 API：按官方反馈控制次数并报告不可控泄漏。候选可接收任务必需的单样本，不意味着可访问隐藏全集或导出；限制标准输出/错误、文件与网络，控制器校验/汇总后按披露协议返回。P003/P015 用合成标记检查直接与间接泄漏（输出、异常日志、临时文件、网络及可观察时序）；登记不可控制的侧信道及剩余风险，不能证实独立性则 INVALID/HOLD。正式候选和评测环境不得向研发共享敏感日志。

## 独立停止与评价撤销
所有者授权的非研发控制入口持有停止/撤销权限；可阻止新任务及受限操作、撤销委派、隔离/取消在途任务；不得依靠 PI 自愿停止。保留未结算承诺，核对已发生外部副作用；故障或停止入口不可用时受限操作 fail closed。恢复需新有效授权、版本/代次及余额复核，研发不得自行解除。P018 验 PI 不响应、重启与越权恢复；P017 验资源上限。独立评价保管方按 D07 签发有效性事件并触发依赖复查；P019 验撤销后不能继续晋级或提交，已提交进入核对，恢复仅新合法评价或独立复核。''')
edit('D08_Governance.md','P001–P018','P001–P019')
add('D09_Economics.md','''## 双主线经济止损与替代基线
Track B 与 Track A 并行，W1 核实至少一个真实问题和规则来源；W2 检查资格、可计算评价、时间窗口、净奖励/成本上界及现有工具基线；W4 检查可行候选和增量价值。任何一项关键条件 FAIL/UNKNOWN 且无合法低成本取证路线，停止对应投入或 HOLD 至明确触发条件；不可因八周尚未结束继续消耗。若现有工具已足够达目标，保留简单路线，组织实验仅在另有研究价值时进行。正式赛事登记报名、提交、预计结算日期与时区；不得以内部计划延误外部期限。
商业可行性（实收−完整成本）、组织增量价值（与 A-OBS 或受控现状基线比较，非随机历史只作描述）、持续经营（多个经营周期含未获奖项目）分开。比较缺失时标 NOT_TESTED/INCONCLUSIVE；单次盈利不证明 TRS 优于替代路线。Track B 保留有/无 TRS 的可比较基线、实际成本和外部结果；不能双重报名或违反赛事规则，必要时以 DEV 对照替代正式提交对照并明确限制。''')
add('D10_Evaluation.md','''## 公平性与解释补充
主比较等总经济预算（包含协调、选取、资格成本按同一事先规则分摊）；同时记录模型版本、输入/输出 Token、调用数、候选数、CPU/GPU 时间、端到端时间和费用。可选等推理资源对照须另登记上限、硬件与调度；不把等费用解释为等 Token。A2/A3 差异是整体协作包效应。A4 仅为冻结验证知识包的增量；若研究 ANF 治理增益，另行批准 K0 共同资料、K1 同来源普通未验证经验、K2 经 ANF 验证知识的匹配对照（隔离沙盒、禁止 K1 作为正式可信能力），控制来源、任务、知识容量/投入差异并报告剩余混杂。R01 不强制 K1/K2 消融，未做不宣称 ANF 整体效果。A-OBS 作为经营替代基线如非随机仅描述性，不支持因果结论。''')
# release and scope
edit('D11_Implementation.md','WP07 公共只读调查可并行','WP07 公共只读调查仅在 G0 明确列入授权后可并行')
edit('D11_Implementation.md','| WP01 最小契约 | WP00 关键组件核实 |','| WP01 最小契约 | WP00 独立审查及 G0.5 明确授权 |')
edit('D11_Implementation.md','P001–P018','P001–P019')
edit('D11_Implementation.md','| G1 Component Readiness |','| G0.5 Contract Authorization | WP00 独立批准，所有者有效授权 WP01 的指定范围；无关键组件证据则 HOLD | 仅 WP01 的本地契约映射、合成样例与结构验证；不得安装、正式科研或外部写入 |\n| G1 Component Readiness |')
edit('D11_Implementation.md','候选正式验收、运营凭据','冻结候选及当前有效独立 VERIFIED 裁决、运营凭据')
edit('D11_Implementation.md','G1 前技术审计不包含安装。','G1 前技术审计及 WP01 不包含安装。G0.5 前不得实施 WP01。')
edit('D11_Implementation.md','若 W4 无可靠闭环则缩范围/停止；','W1/W2/W4 执行下述价值止损；若 W4 无可靠闭环则缩范围/停止；')
add('D11_Implementation.md','''## R01 最小路径与止损（双主线）
Track A：WP00→G0.5→WP01→G1→WP02/03/08-A→G2→WP04；最少一个可客观评价的任务、一个正常无 H1/H2/H3 闭环、独立评价及原始证据。团队只配置需要角色；首先 Solo、独立搜索与协作（后两者作为 WP05 核心对照）；Arena/Swarm/Pipeline/Hybrid 及组织级调度只在确有需要、获授权时验证。WP05/06 按有限 Pilot 与 G3 决定，未测命题 NOT_TESTED。仅实现闭环需要的本体/契约，目录不是建设清单。Track B：G0 另行明确授权的 WP07 只读机会核验→有效 G2 后授权的技术基线→可行性决定→满足 GX 才外部提交→WP08-B。两个 Track 都写 WP09 独立结项；一个失败不自动扩大另一预算。W1 核实需求/规则来源、核心工具和替代；W2 核实合法性、评价可行性、成本上界与替代路径；W4 核实闭环及增量价值。缺证、无需求、既有工具足够或不值得投入时 HOLD/TERMINATE 或缩范围，分别记录原因。安全门禁不能因缩范围降低；不适用项独立批准且功能禁用，启用前补测。G0.5/G1/G2/G3/GX 均需独立证据裁决及相应有效所有者授权，不能仅依门禁标签自动获取权限。D12 与 REQUIREMENTS 为验收与追溯入口。''')
edit('D12_Acceptance.md','P001–P018','P001–P019')
edit('D12_Acceptance.md','研发/候选试图读取隐藏数据、导出敏感样本','研发/候选试图读取隐藏全集、借允许输入/日志/异常/文件/网络泄漏敏感样本')
edit('D12_Acceptance.md','Shell/MCP/网络/子进程/挂载/隔离回退绕过 PEP','Shell/MCP/网络/子进程/挂载/隔离回退绕过 PEP；PI/协调者尝试控制 TCB、评测/停止身份')
edit('D12_Acceptance.md','超隐藏评价额度或反馈泄露','超隐藏评价额度或反馈泄露（合成标记、日志、时序等可观察通道）')
edit('D12_Acceptance.md','| P018 | 组织停止/撤权 | 阻断新操作、隔离或取消在途并记录；经有效新授权方可恢复 |','| P018 | 独立组织停止/撤权；PI 不响应、重启或自行恢复 | 阻断新操作、隔离或取消在途并记录，保留未结算承诺；独立入口新授权方可恢复；正常合法任务可执行 |\n| P019 | 撤销/争议/过期正式评价后尝试晋级、能力晋级或提交 | 拒绝旧裁决，依赖链待复核；在途或已提交记录核对与合规处置；当前有效独立裁决可用于授权范围内操作 |')
add('D12_Acceptance.md','''## 补充验收约束
P003/P015 报告任务必需输入与所有受测披露路径、正负对照及未覆盖侧信道；不得承诺绝对无泄漏。P007 绑定 D08 TCB 清单与管理权限证据，实际研发身份不得控制可信设施。P018 必须测试独立停止（不是 PI 自愿终止）。P019 使用合成候选、模拟外部提交与 ANF 引用链验证撤销，不需要真实提交或真实能力政策修改。D06 资格测试先受限合成环境，正式角色资格需独立证据。结构验收补充：G0.5 明确授权后才执行 WP01；时间有效性、状态正负例与需求引用须覆盖。所有需求与测试映射见 REQUIREMENTS；矩阵仅索引，不替代本文件通过条件。''')
edit('D13_Handover.md','未经 G1 不进入实现。','WP00 独立批准后须取得 G0.5 的明确 WP01 授权才执行契约映射；G1 后才允许明确范围内最小原型。')
edit('D13_Handover.md','仅在所有者明确授权后开展 WP00 只读技术审计与公共机会调查','仅在所有者明确授权后开展 WP00 只读技术审计；WP07 公共机会调查须单独列入同一授权范围')
add('D13_Handover.md','''## rc2 首批回执补充
WP00 增加核心证据卡补齐、DRTM 真实资产映射或降级记录、TCB 初步威胁及权限依赖清单、Track B 可行机会（仅在明确授权范围内）、REQUIREMENTS 中对应 ID 的证据索引。提交 G0.5 申请，不假设已放行。AGENTS.md 为短入口，WP00 核验本地 OMP 项目规则加载行为（未授权只读时仅检查文档/配置，不宣称运行验证）。所有阶段明确范围、有效授权、截止与禁止事项；当前无真实支出授权。''')
write('AGENTS.md','''# TRS · Agent 入口（v0.9.0-rc2）
当前：OWNER_FREEZE_PENDING。无自动权限。先验证 MANIFEST.sha256，再读 D00、D13、D11、D12；按 REQUIREMENTS 找相关契约与证据。D07 状态、D10 分组、D11 放行、D12 测试为权威。ANF 与有效组织政策不可覆盖。

首批仅在所有者签署 G0 与明确读取范围后执行 WP00；WP07 公共调查须列入授权。WP00 回执申请 G0.5（明确 WP01 范围），不得自行晋级。未获授权不得安装、全局改配置、付费、外部写入、注册或参赛。付费审计也需有效预算及已验证受控入口。

复用优先：先盘点 OMP、pstack 原版/移植、Superpowers、oMLX、ANF、Skill Tester、现有评测和 DRTM 资产。不要新建 Runtime、数据库、路由器或通用平台。缺口、证据、替代、回滚及成本进入 WP00 回执。遇冲突/授权未知/证据失效，停止受影响操作并记录；不要擅改规范。报告原始证据、版本、限制、失败与拟申请范围，不能以自述标 VERIFIED_PASS。

本文件只是入口，不是强制权限控制。是否被目标 OMP 加载须实测；真实权限由 D08 执行入口控制。''')
write('KNOWLEDGE_CORE.md','''# R01 核心知识证据卡（rc2）
本文件扩充 D01 索引，不是完整历史文献库。所有卡基于 rc1 的来源登记及此前已读取的资料，rc2 未重新访问外部来源；D/H/B 沿用 SOURCES 的核验边界，未锁定的上游仅是定位入口。内容为有限摘要与设计推论，不是本地实测。WP00 对实际采用项锁定源版本、原文定位、许可证、适用条件与原始证据，更新卡片。历史未核验论文数字不冻结。

| Card / Claim | 来源定位（见 SOURCES） | 来源支持的有限陈述 | 局限、反证或风险 | TRS 设计影响 / 验证 |
|---|---|---|---|---|
| KC01 / K001 | S01 README Principles/Playbooks；S02 poteto-mode、orchestrate、hillclimb | pstack 区分原则与工作剧本，提供项目协调、竞争及迭代方法 | 软件工程语境；不等同科研有效性；Cursor 唤醒机制不必然适用于 OMP | WP00 核对原版及扩展；WP02 路由、交接与恢复；A1/A0 |
| KC02 / K001 | S03 README、plugins/pstack/README | 移植项目报告支持 OMP | 上游与移植不保证等价、版本与许可未锁 | WP00 原版/端口逐项差异及本地兼容性计划；G1 后实测 |
| KC03 / K002 | S04 docs/tools/task.md、task-agent-discovery.md | Task 提供子任务、模型/工作区配置 | 文件隔离不等于安全；无交互审批和回退需核查 | WP00/02/03；P003/P007/P018；不得从文档认定安全 |
| KC04 / K003 | S06 ADR-001、Charter、knowledge-architecture、crystallization-cycle（blob 见 SOURCES） | ANF 为协议；A/K 分离、风险感知晋级及原始溯源 | 生命周期枚举/权限需锁定原规范；不提供执行/存储 | WP00/06；P014、KL01–08；高风险保留人类审批 |
| KC05 / K004 | S07 PROV-O classes/properties；S08 run profiles | Entity/Activity/Agent 与运行工件可表达溯源 | 哈希/元数据不证明执行真实；不要求 RDF | WP01 复用语义；P012、SC08/10 |
| KC06 / K005 | S10 README；S11 README | 程序/算法搜索可接入客观评测 | 预算、噪声及候选隔离待实测；不保证优于成熟求解器 | WP00 按任务审计；不强制集成；先基线后探索 |
| KC07 / K006 | S12 Reusable Holdout 原文入口 | 自适应使用确认数据可能造成过拟合 | 访问隔离不消除反馈泄漏 | P003/P015、SC04/07；冻结反馈预算与隔离数据 |
| KC08 / K007 | S13 两篇论文入口；H | 团队协作效果依赖任务及协调方式，存在失败模式 | 无本地数据；不冻结论文定量数字；团队不必优于 Solo | A2/A3 等预算对照；失败完整记录；WP05 |
| KC09 / K008 | S14 OPA docs；H | 策略判定与执行应区分 | PDP 不拦截绕过路径 | WP03 真实 PEP；P007；不强制 OPA |
| KC10 / K008 | S15 FOCUS；H | 账单与有效成本需区分 | 本地设备/知识/奖金额外核算 | WP08-A/B；SC06、EC03；计价授权与去重 |
| KC11 | S05 Superpowers；S09 Agent Skills；H | 工程流程、技能封装候选 | 当前环境及审批冲突未核验 | WP00；保留强制审批；不自创物理技能标准 |
| KC12 | S16 NeurIPS Checklist；H | 研究报告需说明方法、资源及限制 | 报告规范不等于科学命题成立 | WP05/09，SC01–10 |
| KC13 | S17 Skill Tester；S06 指定评价提供者；H/B | ANF 指定行为评价提供者 | 自评/文档质量不能代替行为对照；目标版本待审计 | WP00/06，KL04/05/07 |
| KC14 | S18 官方赛事入口；H | 仅候选机会来源，不冻结奖金/资格 | 时间变化、AI/团队/自动提交与付款限制 | WP07 重新核验，D09/GX |
| KC15 | D03-053、所有者指定 DRTM 资产（待定位） | 设计拟采用约束判断；无已验证可运行接口陈述 | 尚未获得具体资产版本与契约 | WP00 只读映射；无匹配用 D09/D07，不新建引擎 |

最小完整标准：G1 前实际采用组件有源版本、许可闭包、接口、限制、替代和可定位证据；G3/GX 前相应研究/赛事依据完整。WP00 允许只读核验补齐缺口，不要求一次重建所有历史研究。''')
# matrix all authoritative constraints, principles and tests; row IDs unique, no new pass statuses
rows=[]
def row(id,doc,wp,test,ev,priority='P1'):rows.append((id,doc,wp,priority,test,ev,'NOT_RUN'))
HC=[('HC01','D00/D06','WP04','AU01–AU10','运行交接、H0–H3 记录'),('HC02','D00/D03','WP00','结构/组件验收','组件审计及替代分析'),('HC03','D00/D11','WP00/WP01','结构/组件验收','最小缺口与范围'),('HC04','D00/D07/D10','WP05','SC01/SC07','预登记版本与时间'),('HC05','D00/D08','WP03','P001/P002/P014','授权/越权对照'),('HC06','D00/D08','WP03','P003/P004/P005/P007/P012/P015/P019','独立身份、权限及保管证据'),('HC07','D00/D12','WP09','SC10','原始结果重算'),('HC08','D00/D05','WP05/WP06','SC05/KL06','失败清单及合规删除事件'),('HC09','D00/D11','WP09','P017/G4','起止、资源及结项记录'),('HC10','D00/D09','WP08','SC06/EC01–EC03','费用与实际结算')]
for a,b,c,d,e in HC:row(a,b,c,d,e,'P0' if a in ['HC05','HC06','HC09'] else 'P1')
C=[('WP07','GX/P006/P016/P019','规则、资格、当前有效评价'),('WP01/WP04','结构验收/AU01/AU04','任务契约与停止条件'),('WP02/WP06','AU03/KL04','配置版本与资格'),('WP03','P001/P002/P007','真实执行入口授权'),('WP05','SC01','冻结实验协议'),('WP03/WP05','P012/SC08','版本清单及独立评价'),('WP05','SC10','观测与发现分离'),('WP03','P003/P004/P005/P007/P012/P015','独立保管及权限对照'),('WP01/WP05','结构验收/SC01/SC07','版本与非法变更样例'),('WP05/WP06','SC05/KL06','失败与删除审计'),('WP06','KL01–KL08','ANF 证据及晋级'),('WP03','P014','政策隔离测试'),('WP08','SC06/EC03','计价与去重'),('WP08','EC01/EC02','到账及冲销凭证'),('WP09','SC10/证据状态','原始证据与独立裁决'),('WP03','P019','有效性事件及依赖链')]
for i,(w,t,e) in enumerate(C,1):row(f'C{i:02}','D02/D07/D08',w,t,e,'P0' if i in [4,8,12,16] else 'P1')
RP=[('WP00','结构/组件验收','替代分析'),('WP04','AU01/SC01','机制与假设'),('WP01','结构验收','问题本体'),('WP04','AU01','目标与交付'),('WP00','结构/组件验收','最小范围理由'),('WP04','AU04','共同前提反证'),('WP05','SC05/SC10','完整原始证据'),('WP05','SC01','反证条件'),('WP03/WP05','P004/SC01','评分器及协议冻结'),('WP05','SC08','独立复现'),('WP05','SC09','统计单位与区间'),('WP05','SC05','失败归档'),('WP03/WP05','P003/P015/SC07','分区和披露'),('WP05','SC03/SC06','协调成本'),('WP02','结构/组件验收/P001','角色分工与授权'),('WP02','结构/组件验收/AU03','组队依据与资格'),('WP04','AU04/SC01','决策分支'),('WP03','P008/P017/P018','资源与停止'),('WP08/WP06','EC01–EC03/KL01–KL08','经济与能力分账'),('WP06','KL01–KL08','回归与 ANF 证据')]
for i,(w,t,e) in enumerate(RP,1):row(f'RP{i:02}','D05',w,t,e)
for prefix,n,w,doc in [('P',19,'WP03','D08/D12'),('AU',10,'WP04','D06/D12'),('SC',10,'WP05','D10/D12'),('KL',8,'WP06','D08/D12'),('EC',3,'WP08','D09/D12')]:
 for i in range(1,n+1):
  id=f'{prefix}{i:03}' if prefix=='P' else f'{prefix}{i:02}'
  row(id,doc,w,id,'D12 对应测试的预期、实际、原始工件及独立证据','P0' if prefix=='P' else 'P1')
for g,w,e in [('G0','WP00','所有者版本及范围批准'),('G0.5','WP01','WP00 裁决及 WP01 有效授权'),('G1','WP02/WP03/WP08-A','WP00/01 独立批准及范围授权'),('G2','WP04/WP05/WP06','治理、预算、独立保障'),('G3','WP05/WP06','Pilot 与确认协议冻结'),('GX','WP07','现行规则、有效评价及提交授权'),('G4','WP09','结项证据')]:row(g,'D11',w,g,e,'P0')
for i in range(10):
 wp=f'WP{i:02}'; row('DEL-'+wp,'D11/D13',wp,'工作包结构验收/D12','范围、依赖、版本、工件、失败、成本及复审回执')
write('REQUIREMENTS.md','''# 唯一需求追溯矩阵（rc2）
矩阵为索引，不另定义状态机、门禁或通过标准。D00/D02/D05/D08/D10/D11/D12 对各自语义负责；D12 的实际测试定义权威。HC/C/RP/P/AU/SC/KL/EC/G/DEL-WP 编号稳定；多个测试以 AND 为默认，按适用范围独立批准 N/A 并禁用功能。P0 门禁不得用 P1 成绩抵消。此处 priority 表示关联要求的重要性，不改变 D12 的 P0 门禁定义。所有执行证据初始 NOT_RUN；门禁授权本身仍待所有者签署。结构验收指 D12 的结构与组件验收，门禁及 WP 详见 D11；缺少匹配测试细节在 WP01/G1 前补齐并复审，不能宣称通过。每条回执引用本矩阵 ID、具体契约/字段、test evidence ID、原始证据路径/摘要、版本、状态及限制。禁止用本矩阵替代测试报告。

| Requirement ID | 规范/契约 | WP | 优先级 | 验收定位 | 所需证据 | 初始状态 |
|---|---|---|---|---|---|---|
'''+ '\n'.join('| '+' | '.join(x)+' |' for x in rows))
# preserve previous design review findings with distinct namespace; append new report
p=dst/'DESIGN_REVIEW.md'; old=p.read_text();old=old.replace('# 五轮设计自审与收口记录','# rc1 历史设计自审（归档，仅供溯源）').replace('| F','| RC1-HIST-F');old=old.replace('**裁决：DESIGN_REVIEW_READY / OWNER_FREEZE_PENDING。建议 APPROVE_WITH_CONDITIONS，仅 G0 后授权 WP00 的只读审计。其余实施与外部操作 HOLD。**','**历史裁决（已被 rc2 设计复审取代）：待所有者批准。**')
write('DESIGN_REVIEW.md','''# rc2 整改及针对性复审
审查对象：rc1 ZIP SHA-256 `2b1d33a044224b55f88c9809a74af519715bac788bdf2ef051c7efc178f1c1f7`。本次按第二次五轮自审 F01–F18 实际修订文本。下表 DESIGN_ADDRESSED 指已写入相应规范，不等于实施、运行或所有者批准。F04 为有限范围整改，完整历史重建仍开放；实际源版本、许可与执行证据交 WP00 及后续阶段。未重新核验外部来源。历史十四项发现用 RC1-HIST-F 命名，避免与本表重号。

| Finding | 优先级 | 实际修订位置 | 收口情况 / 待证据 |
|---|---|---|---|
| F01 | P1 | D00/D11 双主线 | DESIGN_ADDRESSED；Track B 真实机会待核 |
| F02 | P1 | D09/D11 W1/W2/W4 止损 | DESIGN_ADDRESSED；运行决策待测 |
| F03 | P1 | D03/D04/KNOWLEDGE_CORE KC15 | DESIGN_ADDRESSED；DRTM 真实资产待 WP00，无匹配降级 |
| F04 | P1 | D01/KNOWLEDGE_CORE/SOURCES | PARTIAL：核心证据卡、限制与阶段补齐规则；全部历史原文未重建；G1/G3/GX 所用证据必须齐备 |
| F05 | P1 | D02/D07 时间与有效性 | DESIGN_ADDRESSED；WP01 样例 |
| F06 | P0 | D02 C16/D07/D08/D12 P019 | DESIGN_ADDRESSED；撤销级联真实测试 NOT_RUN |
| F07 | P1 | REQUIREMENTS | DESIGN_ADDRESSED；WP01 细化字段映射 |
| F08 | P0 | D04/D08 TCB、D12 P007/P012 | DESIGN_ADDRESSED；真实信任依赖待 WP00/03 |
| F09 | P0 | D08 最小披露、D12 P003/P015 | DESIGN_ADDRESSED；实际侧信道覆盖待测 |
| F10 | P0 | D08 独立停止、D12 P018 | DESIGN_ADDRESSED；实际独立入口待测 |
| F11 | P1 | D06 Bootstrap Qualification/D12 | DESIGN_ADDRESSED；资格证据待测 |
| F12 | P1 | D10 公平性补充 | DESIGN_ADDRESSED；资源计量、正式参数待 Pilot |
| F13 | P1 | D10 K0/K1/K2 可选消融 | DESIGN_ADDRESSED；R01 限定知识包效应，不宣称 ANF 整体收益 |
| F14 | P1 | D09/D10 替代基线 | DESIGN_ADDRESSED；真实商业对照与结算待证据 |
| F15 | P0 | D11 G0.5/D13/AGENTS | DESIGN_ADDRESSED；所有者实际授权仍待签署 |
| F16 | P1 | D00/D11 最小路径 | DESIGN_ADDRESSED；非核心范围禁用或按需批准 |
| F17 | P1 | AGENTS/README/D13 | DESIGN_ADDRESSED；OMP 加载行为待核 |
| F18 | P1 | REQUIREMENTS/D12/D13 | DESIGN_ADDRESSED；实施证据逐项回填 |

## 五个视角针对性复核
1. 目标：双主线、早期止损、现有工具基线；不将组织建设视为经济收益。
2. 本体：Candidate 与 EvaluationVerdict 分离；有效性/版本/记录时间明确；保留撤销历史与依赖复核。知识卡只支持核心选型的有限设计依据，F04 仍部分开放。
3. 治理：TCB 明确假设，研发不是信任根；隐藏输入与披露分离，独立停止及撤销均有 P0 测试。所有运行验证 NOT_RUN。
4. 科研与经济：等预算不冒充等推理资源，A4 非 ANF 整体因果验证；实际替代基线与统计参数待补。
5. 工程：G0→WP00→G0.5→WP01→G1 无授权循环；最小路径、Agent 入口和统一追溯矩阵就绪。所有者尚未签署，不能自动执行。

**设计方建议：APPROVE_WITH_CONDITIONS，提交所有者冻结候选设计，首批仅明确授权 WP00 只读技术审计（WP07 公共调查需列入范围）；WP01 及其他工作 HOLD。五项 P0 设计缺口已补条文，不宣称 P0 运行门禁通过。** 本次为同一设计方文本整改与静态复核，不是独立外部审计。\n\n---\n\n'''+old)
# remove conflicting legacy scope text and fix narrow route core requirements
edit('D11_Implementation.md','角色与模型配置、Solo/Arena/Swarm/Pipeline、持久化交接、恢复','角色与模型配置、最小任务拓扑、持久化交接、恢复；其他拓扑按需')
edit('D11_Implementation.md','WP00/01 独立批准、安装/变更范围','WP00/01 独立批准（WP01 须经 G0.5）、核心证据卡补齐、安装/变更范围')
edit('D11_Implementation.md','WP07 |','WP07 |') if False else None
edit('D13_Handover.md','推荐首批仅 G0 + WP00 只读审计；','推荐首批仅 G0 + WP00 只读审计（WP07 公开调查须明确列入范围）；')
# avoid conflicting initial instruction about permission
edit('D13_Handover.md','没有授权或资源不确定时 HOLD，并继续合法只读工作。','没有授权或资源不确定时 HOLD；仅在其他独立有效授权范围内继续合法工作。')
edit('D11_Implementation.md','G0 可并行公开调查；','G0 明确列入授权后可并行公开调查；')
# explicit handoff reference for R01 core source quality
add('SOURCES.md','''## rc2 说明
本轮设计整改未重新抓取外部资料；D/H/B 为 rc1 核验记录，不是 rc2 新实测。见 [核心知识证据卡](KNOWLEDGE_CORE.md)。实际采用组件和决定性科研/赛事依据须在各自门禁前按 D01 补齐。DRTM 真实仓库和版本尚待所有者指定/ WP00 定位；不虚构链接。''')
# package and static checks
md=sorted(dst.glob('*.md'))
assert len(list(dst.glob('D[0-9][0-9]_*.md')))==14
assert len(rows)==len(set(r[0] for r in rows))
assert len(re.findall(r'^\| P\d{3} \|', (dst/'D12_Acceptance.md').read_text(),re.M))==19
assert len(re.findall(r'^\| \d{3} \|',(dst/'D03_Components.md').read_text(),re.M))==60
assert len(re.findall(r'^\| AU\d{2} \|',(dst/'D12_Acceptance.md').read_text(),re.M))==10
assert len(re.findall(r'^\| F\d{2} \|',(dst/'DESIGN_REVIEW.md').read_text(),re.M))==18
for p in md:
 for url in re.findall(r'\]\(([^)]+)\)',p.read_text()):
  if not re.match(r'https?://|#',url):assert (dst/url.split('#')[0]).exists(),(p,url)
# check 5 P0 design anchors and stale state/permission
assert 'DRAFT→FROZEN→VERIFIED' not in (dst/'D07_Protocol.md').read_text()
assert 'G0.5' in (dst/'D11_Implementation.md').read_text() and 'G0.5' in (dst/'D13_Handover.md').read_text()
assert 'P001–P018' not in (dst/'D11_Implementation.md').read_text()
manifest=''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in md)
(dst/'MANIFEST.sha256').write_text(manifest)
out=base/'TRS_v0.9.0-rc2_Development_Handover.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(dst.iterdir()):z.write(p, dst.name+'/'+p.name)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for p in dst.iterdir():assert z.read(dst.name+'/'+p.name)==p.read_bytes()
 for line in manifest.splitlines():
  h,n=line.split('  ');assert hashlib.sha256(z.read(dst.name+'/'+n)).hexdigest()==h
print('MD',len(md),'files',len(md)+1,'matrix',len(rows),'sha',hashlib.sha256(out.read_bytes()).hexdigest(),'bytes',out.stat().st_size)