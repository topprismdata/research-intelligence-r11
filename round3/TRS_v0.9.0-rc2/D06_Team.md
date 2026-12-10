# D06 · 全 Agent 团队

## 角色目录

| ID | 职责 | 交付 |
|---|---|---|
| R01 Scout | 机会发现 | 机会及规则来源 |
| R02 Portfolio | 组合选择 | 投入/终止建议或授权内决策 |
| R03 Resource Planner | 资源分配 | 资源计划 |
| R04 Operations | 外部交付 | 合规提交回执 |
| R05 Accounting | 经济核算 | 成本及结算记录 |
| R06 PI | 研究协调 | 研究契约与任务分派 |
| R07 Literature | 文献与成熟件 | 溯源记录 |
| R08 Domain Scientist | 领域理论 | 可证伪假设 |
| R09 Algorithm Scientist | 算法 | 候选方案 |
| R10 Research Engineer | 实现 | 可运行工件 |
| R11 Experiment Designer | 实验设计 | 协议 |
| R12 Experiment Operator | 实验执行 | 原始结果 |
| R13 Performance | 性能优化 | 测量与剖析 |
| R14 Statistician | 不确定性 | 分析记录 |
| R15 Scientific Reviewer | 反证、结论审查 | 科研裁决 |
| R16 Independent Evaluator | 独立评价 | 正式测量 |
| R17 Evidence Custodian | 保管 | 工件索引与披露控制 |
| R18 Compliance | 规则与授权 | 合规裁决 |
| R19 Knowledge Curator | 经验提炼 | 候选知识 |
| R20 Capability Assessor | 能力测试 | ANF 评价证据 |
| R21 Transfer Researcher | 迁移 | 迁移记录 |
| R22 Methodologist | 方法改善 | Playbook 候选 |

22 项逻辑职责，不要求22个进程。最小研究单元：PI、Scientist、Engineer、Independent Assurance、Knowledge 五种配置，按需启动；运营与资源职责共享。Solo 指仅一个研发成员，不取消独立评测。研发/PI 不得兼任同候选最终评价者；知识提炼者不独自批准自身能力；预算申请者不得扩大自身授权；外部提交凭据只在运营受控入口使用。正式评测器维护/规则变更另行授权，独立评测者默认只读。

## ResearcherProfile

稳定 profile_id/revision、学科及专业、eligible_roles、capability_refs（ANF）、skill_refs、knowledge_refs、model_policy（候选模型及资格）、工具需求、授权政策引用、历史测试/失败/迁移/成本记录、适用任务族、限制、资格状态。不含秘密。实际 AgentInstance 绑定 profile/model/tool/environment/assignment 的版本与有效授权。

资格不是人格标签。验证单位 E=(profile, model config, skills, tools, context, evaluation protocol)。维度为领域知识、科学推理、技术执行、证据纪律、协作、自主、资源效率。模型更换不自动继承行为资格，风险对应补测。未认证成员仅可执行授权的探索/资格任务，不能承担需正式认证职责。

## 动态组队

T01 Solo：强顺序依赖、单专家可解决；T02 Arena：互斥路线，独立候选；T03 Swarm：可切分子任务；T04 Pipeline：明确前置依赖；T05 Hybrid：多领域复杂任务。先规则匹配能力覆盖、资格、预算、资源上限、依赖和独立性，再选择最小规模。无法满足则缩范围/HOLD。若规则不足，可评估 OR-Tools CP-SAT；不训练团队路由模型。Team Manifest：任务需求、选择/拒绝候选理由、拓扑、成员/模型/资格、资源约束、权限、替代成员、退出和交接协议。采用等总预算与独立搜索对照，见 D10。

## 培养与替换

能力缺口→候选配置→行为资格测试→受限任务→经验/反证→ANF 评价→独立迁移→档案修订。成员退出时撤销原分派写入资格、保存工件、核验剩余资源、创建新代次；迟到结果归档不得覆盖。现有 Inkling、Qwen、GLM、MiniMax、GPT 等模型仅为历史候选池，不冻结分派，不假定其实际能力。独立评审不是仅换模型名称，而是执行身份、权限、数据和证据的隔离。

## Bootstrap Qualification
首轮无资格成员仅进入合成、无真实凭据、无外部副作用的资格域；提供冻结的公开/合成任务与确定性评分器。所有者或独立合法保管者预先指定评价控制身份、任务、协议和允许资源；候选 Agent 不批准自身资格或修改评分器。初始资格仅绑定任务类别、配置、权限范围和证据，不等同 ANF 稳定能力。评价控制设施的入口与保管独立性先过 G2 适用 P0；资格阶段的合成检查可在 G1 内验证，不赋予正式职责。正式评审 Agent 的判断必须由独立证据及合法签发机制约束，不以模型自评启动信任。未通过则替换、缩范围或 HOLD。
