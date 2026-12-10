# D03 · 成熟组件目录

所有裁决是候选设计，不是安装许可。RETAIN 保留现有；REUSE 优先复用；ADAPT 薄适配；REFERENCE 仅参考；EVALUATE 受控核验；DEFER 延后；DO NOT BUILD 禁止重复建设。状态与选型分离。下表核心组件标注本轮文档核验 D 或历史候选 H；全部运行状态 NOT_TESTED，实际安装版本需 WP00 盘点。未列许可证不表示不受许可限制。

| ID | 组件 | 裁决 | 需求/边界 | 状态 |
|---|---|---|---|---|
| 001 | pstack | REFERENCE | 原则、路由、协作；S01–02 | D |
| 002 | pstack-claude | EVALUATE | OMP 移植，路由与模型角色；S03 | D |
| 003 | OMP | RETAIN | 任务、消息、会话；S04 | D |
| 004 | Superpowers | RETAIN | 软件工程，保留审批语义；S05 | H |
| 005 | Agent Skills | REUSE | 技能物理格式；S09 | H |
| 006 | Beads | DEFER | 任务账本 | H |
| 007 | MCP Agent Mail | DEFER | 成员通信 | H |
| 008 | Overstory | DEFER | 编排 | H |
| 009 | ShinkaEvolve | EVALUATE | 初始程序+评价器→候选；S10 | D |
| 010 | OpenLoopX/LLM4AD Next | EVALUATE | 算法模板+评价器→候选；S11 | D |
| 011 | OpenEvolve | REFERENCE | 程序进化 | H |
| 012 | MLEvolve | DEFER | ML 自动研究 | H |
| 013 | EvoMaster | REFERENCE | 认知与研发 | H |
| 014 | Optuna | REUSE | 参数优化 | H |
| 015 | Nevergrad | EVALUATE | 黑盒优化 | H |
| 016 | BoTorch | DEFER | 昂贵试验 | H |
| 017 | OR-Tools | REUSE | 组合优化 | H |
| 018 | HiGHS | REUSE | LP/MILP | H |
| 019 | PyVRP | REUSE | VRP | H |
| 020 | pyribs | DEFER | QD 搜索 | H |
| 021 | Git | RETAIN | 版本，不代替证据保管 | H |
| 022 | uv | REUSE | 环境锁定 | H |
| 023 | MLflow | EVALUATE | 实验追踪，仅有缺口时 | H |
| 024 | DVC | EVALUATE | 数据版本，仅有缺口时 | H |
| 025 | PROV-O | REFERENCE | 溯源语义；S07 | D |
| 026 | Workflow Run RO-Crate | EVALUATE | 工件封装；S08 | D |
| 027 | OpenLineage | REFERENCE | 数据血缘 | H |
| 028 | JSON Schema | REUSE | 结构校验，不代替行为门禁 | H |
| 029 | SHACL | DEFER | RDF 约束 | H |
| 030 | OpenTelemetry | REUSE | 优先原有采集及语义 | H |
| 031 | Docker/OCI | REUSE | 隔离候选，不保证无绕过 | H |
| 032 | OPA | EVALUATE | 策略判定，不自动拦截 | H |
| 033 | gVisor | DEFER | 隔离增强 | H |
| 034 | Git Worktree | REUSE | 并行编辑，不是安全域 | H |
| 035 | pytest | REUSE | 确定性测试 | H |
| 036 | 官方评测器 | REUSE | 固定评分口径 | H |
| 037 | Skill Tester | RETAIN | ANF 评价提供者，需行为核验 | H |
| 038 | SkillsBench / TeamBench | EVALUATE | 外部评测参考，分别锁定版本 | H |
| 039 | oMLX | RETAIN | 本地模型服务 | H |
| 040 | OMP Model Roles | RETAIN | 角色分派；S04 | D |
| 041 | LiteLLM | EVALUATE | 计费/模型网关，硬预算待测 | H |
| 042 | RouteLLM | REFERENCE | 模型选择 | H |
| 043 | Langfuse | DEFER | 追踪分析 | H |
| 044 | FOCUS | REFERENCE | 成本语义；S15 | H |
| 045 | ASlib / AutoFolio | REFERENCE | 算法选择 | H |
| 046 | ANF | RETAIN | 六契约及权威边界；S06 | D |
| 047 | cultivating-ml-agent | EVALUATE | ML 经验提炼 | H |
| 048 | notebook-knowledge-distillation | EVALUATE | 外部知识提炼 | H |
| 049 | three-layer-wisdom-extraction | EVALUATE | 知识抽象 | H |
| 050 | topprism-knowledge-graph | RETAIN | 组织资产索引 | H |
| 051 | ProsusAI Prism | EVALUATE | 记忆候选，与 DRTM 不同 | H |
| 052 | Mem0 / Letta | DEFER | 记忆设施 | H |
| 053 | DRTM | ADAPT | 决策方法，具体实现待盘点 | H |
| 054 | FrontierOR Starter | EVALUATE | 官方竞赛接入，资格待核 | H |
| 055 | Kaggle CLI/API | DEFER | 按需官方接入 | H |
| 056 | DuckBench 现有工具 | RETAIN | 现有实验、非独立隐藏集默认 | H |
| 057 | ALE-Bench | EVALUATE | 算法评测参考 | H |
| 058 | MLE-bench | DEFER | ML 研发评测 | H |
| 059 | Metaculus API | DEFER | 预测赛事接入 | H |
| 060 | 赛事发现渠道 | REFERENCE | 情报来源，不是单一组件 | H |

编号为候选条目数，不等于60个独立软件；组合项在实际引入时拆成独立记录。优先审计 001–005、021、028、031、036–040、046、053、056，视任务选 009/010/014/017 等。先用现有状态/工件，出现实证缺口才引入 MLflow、OPA、LiteLLM 等。调度候选 launchd/OMP CLI/RPC；GitHub Actions 只用于合规事件；Temporal/Prefect 暂缓。

## 选型记录要求

component_id、官方 URL、实际 tag/commit/包版本、许可证及传递依赖许可、输入/输出、权限与数据边界、替代方案、限制、测试及原始证据、回退策略、选型裁决与独立验证状态。WP00 必须核对本地已安装版本（历史环境仅作线索）、pstack 原版/移植同步点、自动路由注入和 Skill 命名冲突、Superpowers 审批冲突、OMP 模型/隔离回退。不能将 main 分支当冻结版本。

## 关键限制

单人专业任务先用确定性工具；有明确数学模型优先求解器，数值参数优先 Optuna，结构搜索再考虑进化工具。所有候选评价使用冻结客观评分器；LLM judge 不得替代赛事客观评分。工作区隔离不等于安全隔离；OPA 不等于 PEP；网关限额不等于并发硬预算。未证明必要性，不建设 Runtime、路由引擎、消息服务器、记忆库、求解器、日志平台或提交平台。任何 BUILD 需审查替代方案、原始失败证据、最小适配和回滚计划。

## DRTM 适配与核心审计范围
053 是方法候选而非可运行引擎。WP00 只读定位所有者指定的 DRTM/Prism Intelligence 资产，记录仓库、版本、实际契约、输入/输出、适用约束及决策证据；若访问未授权或没有可用实现，记 UNKNOWN/NO_MATCH，R01 使用 D09 的规则过滤与 D07 Decision 记录，不自行实现通用 DRTM 引擎。该降级不阻断其他已授权研究。核心来源见 KNOWLEDGE_CORE；许可证、源码版本与许可闭包未实测均不得写作已审计。
