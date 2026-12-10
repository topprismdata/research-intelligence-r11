# 核心来源登记（非完整历史研究档案）

本次收口日期 2026-12-04。D = 本轮公开原始页面/搜索可见文档复核；H = 前序研究/标准候选，需 WP00 重核；B = 前序直接读取的 ANF blob 记录，本轮公开入口复核，未重新拉取全部文件。文档来源不等于运行验证；main 链接非版本锁。除已记 blob 外，commit 与许可证依赖均待审计。历史研究中的赛事金额、具体论文数据没有全部重新核验，故不作为本包事实冻结。

| ID | 官方/原始来源 | 状态及范围 |
|---|---|---|
| S01 | https://github.com/cursor/plugins/blob/main/pstack/README.md | D，原则与路由、工作剧本索引 |
| S02 | https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/SKILL.md ; https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/orchestrate.md ; https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/hillclimb.md | D，路由、项目协调、逐次验证；不能假定移植等价 |
| S03 | https://github.com/michael-denyer/pstack-claude/blob/main/README.md ; https://github.com/michael-denyer/pstack-claude/blob/main/plugins/pstack/README.md | D，OMP 支持声明、路由注入；端口许可范围需核对 |
| S04 | https://github.com/can1357/oh-my-pi/blob/main/docs/tools/task.md ; https://github.com/can1357/oh-my-pi/blob/main/docs/task-agent-discovery.md | D，Task、隔离后端、模型分派；本地版本待核 |
| S05 | https://github.com/obra/superpowers | H，工程流程、审批要求待版本审计 |
| S06 | https://github.com/topprismdata/agent-nurture-framework | D/B，见下方 blob 登记 |
| S07 | https://www.w3.org/TR/prov-o/ | D，溯源语义；标准不证明运行真实性 |
| S08 | https://www.researchobject.org/workflow-run-crate/ | D，运行工件封装；非强制依赖 |
| S09 | https://agentskills.io/specification | H，技能格式 |
| S10 | https://github.com/SakanaAI/ShinkaEvolve | D，程序进化、候选评测 |
| S11 | https://github.com/Optima-CityU/LLM4AD_Next | D，OpenLoopX 算法设计和评价 |
| S12 | https://pubmed.ncbi.nlm.nih.gov/26250683/ | H，Dwork 等 Reusable Holdout，测试适应性 |
| S13 | https://arxiv.org/abs/2602.01011 ; https://arxiv.org/abs/2503.13657 | H，多 Agent 协作及失败分类；不冻结实验数字 |
| S14 | https://www.openpolicyagent.org/docs/ | H，策略决策与执行分离 |
| S15 | https://focus.finops.org/ | H，技术费用语义 |
| S16 | https://neurips.cc/public/guides/PaperChecklist | H，实验报告与限制 |
| S17 | https://github.com/topprismdata/skill-tester | H，ANF 指定评价提供者，实际行为能力待核 |
| S18 | https://frontieror-challenge.com/ ; https://scrollprize.org/prizes ; https://codeforces.com/ | H，机会调查入口，不声称仍开放、奖金或资格 |

## ANF 前序直接读取记录（blob SHA，非仓库 commit）

| 路径 | Blob SHA |
|---|---|
| README.md | 9b25cd6f1ad59527bfdcaca1c1c213538ffb9883 |
| docs/02_ADR-001_PROTOCOL_NOT_RUNTIME.md | 674774c16849472c3ec539c8213bb57783d039f6 |
| docs/knowledge-architecture.md | 03eba59821e68a2cc91f09ee7f23cb49cd160b8d |
| docs/03_EXTERNAL_CAPABILITY_MAP.md | cb12d8c8e426d3a512e81435c78cfbe50e555882 |
| docs/00_PROJECT_DIRECTION_CHARTER.md | c20a8a1a3e469658326da3d6e708798b40dacf55 |
| docs/crystallization-cycle.md | 567c4f16413abb5b81d69c23d8c9a41fc5ba8d07 |

WP00 必须锁定实际 ANF commit，核对所有适用规范优先级及生命周期枚举；不从前序摘要反推未读取的完整契约。

## rc2 说明
本轮设计整改未重新抓取外部资料；D/H/B 为 rc1 核验记录，不是 rc2 新实测。见 [核心知识证据卡](KNOWLEDGE_CORE.md)。实际采用组件和决定性科研/赛事依据须在各自门禁前按 D01 补齐。DRTM 真实仓库和版本尚待所有者指定/ WP00 定位；不虚构链接。
