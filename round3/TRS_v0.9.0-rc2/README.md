# TopPrism Research Stack (TRS)
## 全 Agent 科研组织 · R01 开发交接候选基线

版本：v0.9.0-rc2 ｜ 日期：2026-12-04 ｜ 状态：DESIGN_REVIEW_READY / OWNER_FREEZE_PENDING

**本包是设计规范，不是实现，不代表任何运行门禁通过。** 所有科研执行角色由 Agent 承担；项目所有者保留政策、预算及法律责任。设计与独立复审由 GPT 承担，开发、安装、测试和实验由其他 Agent 承担。当前不自动授予任何开发、外部写入、付费或参赛权限。

## 开发团队阅读顺序

先读 [AGENTS.md](AGENTS.md)，再读 [D13 交接指令](D13_Handover.md) 与 [D00 章程](D00_Charter.md)，再读 [D11 实施计划](D11_Implementation.md) 和 [D12 验收](D12_Acceptance.md)。按任务读取其他规范。无需回读历史对话。

| ID | 设计资产 | 权威范围 |
|---|---|---|
| D00 | [章程](D00_Charter.md) | 目标、非目标、权威边界 |
| D01 | [研究知识库](D01_Knowledge.md) | 来源、陈述、假设、证据等级 |
| D02 | [科研本体](D02_Ontology.md) | 实体、关系、约束 |
| D03 | [成熟组件目录](D03_Components.md) | 选型、适配及证据要求 |
| D04 | [参考架构](D04_Architecture.md) | 边界、控制权、数据流 |
| D05 | [原则](D05_Principles.md) | 指导原则及约束映射 |
| D06 | [团队](D06_Team.md) | 角色、选拔、协作拓扑 |
| D07 | [工作协议](D07_Protocol.md) | 唯一业务状态机、任务及实验契约 |
| D08 | [治理](D08_Governance.md) | 权限、预算、隔离、ANF 映射 |
| D09 | [经济](D09_Economics.md) | 机会筛选、奖励与成本 |
| D10 | [实验评价](D10_Evaluation.md) | 对照组、统计及科研裁决 |
| D11 | [实施计划](D11_Implementation.md) | 唯一工作包、依赖及放行规则 |
| D12 | [独立验收](D12_Acceptance.md) | 唯一测试编号及证据标准 |
| D13 | [开发交接](D13_Handover.md) | 首批任务、回执模板、授权事项 |

附录：[来源登记](SOURCES.md)；[核心知识证据卡](KNOWLEDGE_CORE.md)；[唯一需求追溯矩阵](REQUIREMENTS.md)；[五轮自审及修订记录](DESIGN_REVIEW.md)；[文件清单与摘要](MANIFEST.sha256)。

## 规范冲突处理

外部法律/规则及有效的人类授权优先；ANF 既有正式契约不得被 TRS 覆盖。D07 是业务状态权威；D10 是实验分组权威；D11 是工作包依赖权威；D12 是门禁权威；REQUIREMENTS 是需求到测试的索引，不另定义测试或状态。AGENTS.md 仅为入口。旧对话中的 WP、G、GV 编号和示例金额均不具执行效力。本包不存在的必需字段或未决条件不得由开发 Agent 默认为通过。发现冲突提交变更请求，停止受影响的操作，不扩大权限。

## 交接状态

所有实施、测试及科学命题均 NOT_RUN/NOT_TESTED；所有新增组件未完成目标环境验证。源码版本与许可证闭包、预算、任务集、统计阈值及正式参赛资格由相应工作包核验并冻结。设计文件哈希仅标识本次交付，不等同于代码、实验或签署证明。
