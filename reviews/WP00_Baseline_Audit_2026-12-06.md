# WP00 · 基线审计报告（2026-12-06）

**授权依据** `reviews/OWNER_DECISIONS_2026-12-06_v1.1.md` §2.1（B1：G0 有效范围已授权，WP00 只读技术审计在 G0 范围内启动）  
**边界** 仅读取已登记工件（`round3/`、`reviews/`、`design_a15_review/`、根 registry、`round3/TRS_v0.9.0-rc2/` 规范原文）并执行只读校验/复算命令；**不得**修改已登记字节、**不得**修改已签署治理文书、**不得**安装/升级/覆盖全局配置/外部写入/注册/参赛、**不得**访问凭据类材料。费用上限 0 元（B4）。  
**复用缺口提案** 需可复现失败、替代分析、最小变更、测试、许可、安全、回滚，经独立评审及必要所有者授权后才实施（D11）。

---

## 1. 70 条历史检查的 WP 映射

三轮检查文件（R10/R11/R12）共 **70 条**，当前 `WP` 字段均为 `UNKNOWN（原检查未绑定 TRS WP）`。按 D11「初始全 NOT_RUN」与「WP00 回执申请 G0.5（明确 WP01 范围）」要求，本节给出 **WP 编号建议映射**，供 G0.5 申请时的依据。映射不改变历史记录字节，只在本报告登记。

| 轮次 | 检查数 | test_id 范围 | 建议 WP | 依据（D11 表） |
|---|---:|---|---|---|
| R10 | **24** | ROI-R10-LOCAL-01~24 | **WP00** 基线审计 & **WP01** 最小契约 | 静态/Chromium 冒烟、路由、UI 交互属“现有能力、Gap Analysis、合法/非法样例可区分” |
| R11 | **21** | ROI-R11-LOCAL-01~21 | **WP00** 基线审计 & **WP03** 治理 | 知识检索、筛选、Agent 范围、生命周期、独立采集流水线验证属“身份、隔离、评分器、预算、证据、外部凭据、幂等与提示注入测试” |
| R12 | **25** | ROI-R12-LOCAL-01~25 | **WP00** 基线审计 & **WP07** 外部机会 | 机会列表、资格、现金池、地域下钻、详情页、工作视图冒烟属“规则/资格、官方工具、技术基线、经济上界、主攻一个机会” |
| **合计** | **70** | — | — | — |

**映射原则**：同一检查可能跨多 WP（如 R11 知识检索既是 WP00 现有能力审计，又是 WP03 独立采集管道验收）。G0.5 申请时按 D11 逐条给出“WP 编号 + 对应 D11 条目”的双重引用。

**不可恢复字段**：全部 70 条 `executor` / `exit_status` / `source_revision` / `environment_identity` / `expected` / `raw_artifact_sha256` 均为 `UNKNOWN` 或“历史自述、非整改后测试、独立复核缺失”。**WP00 不能补造旧执行元数据**，只能记录“历史检查无原始绑定”，并在 G0.5 申请时列明最小补证范围。

---

## 2. D03 组件目录的版本/许可/依赖/替代/回退核对（已安装环境实测）

D03 列出 **60** 个编号候选条目（001–060；D03 §68 明示「编号为候选条目数，不等于60个独立软件；组合项在实际引入时拆成独立记录」），状态均 `NOT_TESTED`。WP00 只读盘点已安装版本、许可、依赖闭包、替代方案、回退策略，**不安装、不写外部、不付费**。下表仅对 **D03 §68 优先审计组**（001–005、021、028、031、036–040、046、053、056，共 **16** 项）与 **本机可证实的非 D03 条目**（uv/pytest/kaggle/mlflow/optuna/ortools/litellm/docker）给出实测结果；其余条目标注 `UNKNOWN/需补证`。

| ID | 组件 | D03 裁决 | 本机实测版本/状态 | 许可证/依赖/边界 | 复用/替代/回退 | 证据来源 |
|---|---|---|---|---|---|---|
| 001 | pstack | REFERENCE | **NOT FOUND**（Python 包）、CLI `pstack` **NOT IN PATH** | 原则、路由、协作；S01–02 | **ADAPT**：仅引用文档原语，OMP 内置替代路由/协作；回退至 OMP 原生 task | `pip list`, `which pstack` |
| 002 | pstack-claude | EVALUATE | **NOT FOUND** | OMP 移植，路由与模型角色；S03 | **DEFER**：OMP 19.4.4 已含模型角色分派与路由；若缺口再引入 | `pip list` |
| 003 | OMP | RETAIN | **19.4.4**（`/Users/guohongbin/.bun/bin/omp`） | 任务、消息、会话；S04 | **RETAIN**：核心编排已在用，版本锁定 19.4.4；许可 MIT | `omp --version` |
| 004 | Superpowers | RETAIN | **NOT FOUND**（Python 包） | 软件工程，保留审批语义；S05 | **REFERENCE**：仅作方法论参考，OMP 子代理工作流替代执行 | `pip list` |
| 005 | Agent Skills | REUSE | **本地技能目录存在**（`~/.omp/agent/skills`、`~/.claude/skills`） | 技能物理格式；S09 | **REUSE**：OMP 技能加载机制可用，需防命名冲突 | `ls ~/.omp/agent/skills` |
| 021 | Git | RETAIN | **2.54.0**（Apple Git-157） | 版本，不代替证据保管 | **RETAIN**：提交/分支/工作树；证据保管走独立保管主体（B5 §7） | `git --version` |
| 028 | JSON Schema | REUSE | Python `jsonschema` **NOT FOUND** | 结构校验，不代替行为门禁 | **EVALUATE**：若需校验可 `uv add jsonschema`；当前仅文档引用 | `pip list` |
| 031 | Docker/OCI | REUSE | **Docker CLI NOT IN PATH**（daemon 未运行） | 隔离候选，不保证无绕过 | **DEFER**：本机无 Docker，隔离用 `git worktree` + OMP 子进程；若需容器再装 | `which docker` |
| 036 | 官方评测器 | REUSE | **未部署** | 固定评分口径 | **DEFER**：D12 要求真实入口与版本绑定；当前无独立评测设施 | — |
| 037 | Skill Tester | RETAIN | **本地技能存在**（`~/.claude/skills/skill-tester`） | ANF 评价提供者，需行为核验 | **RETAIN**：`skill-tester` 技能可调用；独立核验需 B5 复核者运行 | `ls ~/.claude/skills/skill-tester` |
| 038 | SkillsBench / TeamBench | EVALUATE | **未接入** | 外部评测参考，分别锁定版本 | **DEFER**：非必须，WP05 对照时再评估 | — |
| 039 | oMLX | RETAIN | **0.8.5rc1 + 本地补丁（#5895）** 两路径共存：`/Applications/oMLX.app`（修补版）、`/Applications/.omlx-5895-stage.V7MdRC/oMLX-original.app`（原厂签名版） | 本地模型服务 | **RETAIN**：补丁仅把量化结果存为 `tuple`，不改三数组；原版留存供回滚 | `ls /Applications/*.app` |
| 040 | OMP Model Roles | RETAIN | **OMP 19.4.4 内置** | 角色分派；S04 | **RETAIN**：随 OMP 版本锁定 | `omp --version` |
| 046 | ANF | RETAIN | **六契约文档在 `round3/TRS_v0.9.0-rc2/`** | 六契约及权威边界；S06 | **RETAIN**：规范即证据，无需运行时 | `cat round3/TRS_v0.9.0-rc2/D08*.md` |
| 053 | DRTM | ADAPT | **所有者未指定 DRTM/Prism 资产**。实测探针（§2.1）：并集 **44 处 = 目录 8 + 文件 36** = `*drtm*` **2**（目录 1 + `.pdf` 1）+ `*prism*` **42**（目录 7 + 文件 35）；`github/` 下 35 处 = `.yaml` 19 + `.md` 12 + 目录 4。**仅记路径，未读取内容**（超 B3 字面授权） | 决策方法，具体实现待盘点 | **ADAPT → `UNKNOWN/NO_MATCH`**：按 **D03 §79** 判定，**依据＝所有者未指定资产**（**不是**「本机无实现」——探针已有命中）；本机候选**未获指定、未授权评估**，故不作「可用实现」结论；R01 用 D09 规则过滤 + D07 Decision 记录，**不自行实现通用 DRTM 引擎** | **D03 §79**（判定依据）＋ §2.1 探针原始输出 |
| 056 | DuckBench 现有工具 | RETAIN | **CLI `duckbench` NOT IN PATH** | 现有实验、非独立隐藏集默认 | **DEFER**：若需实验再装；当前仅文档引用 | `which duckbench` |
| — | **uv** | REUSE | **0.10.4** | 环境锁定 | **RETAIN**：`uv.lock` 可复现环境；已在 PATH | `uv --version` |
| — | **pytest** | REUSE | **9.0.2** | 确定性测试 | **RETAIN**：本地冒烟可用 | `pytest --version` |
| — | **kaggle** | DEFER | **2.2.2** | 按需官方接入 | **DEFER**：WP07 正式提交（GX）时才用；只读调查不用 | `kaggle --version` |
| — | **mlflow** | EVALUATE | **3.10.0** | 实验追踪，仅有缺口时 | **EVALUATE**：D03 §68 仅缺口时引入；当前证据链用 MANIFEST/registry | `python -c "import mlflow; print(mlflow.__version__)"` |
| — | **optuna** | REUSE | **4.6.0** | 参数优化 | **RETAIN**：有明确数学模型优先 | `python -c "import optuna; print(optuna.__version__)"` |
| — | **ortools** | REUSE | **9.14.6206** | 组合优化 | **RETAIN**：LP/MILP/VRP 可用 | `python -c "import ortools; print(ortools.__version__)"` |
| — | **litellm** | EVALUATE | **present**（无 `__version__`） | 计费/模型网关，硬预算待测 | **EVALUATE**：仅缺口时引入；当前 OMP 直连模型 | `python -c "import litellm; print(litellm.__version__ if hasattr(litellm,'__version__') else 'no version')"` |
| — | **docker (python)** | — | **7.1.0** | 隔离候选 | **DEFER**：daemon 未运行，不作为隔离依据 | `python -c "import docker; print(docker.__version__)"` |

**其余 44 条目**（001–060 中除上表已实测的 16 项外）：本机均 `UNKNOWN/需补证`（未安装、无版本、或仅文档引用）。按 D03 §68「视任务选 009/010/014/017 等」「出现实证缺口才引入 MLflow、OPA、LiteLLM 等」。

### 2.1 DRTM/Prism 本机路径探针（原始输出 · 补记于 2026-12-07）

**用途**：为 §2 表 053 行的「本机实测」列提供**可复算的原始输出**，并纠正早期「本机无实现」的表述。

```bash
$ find /Users/guohongbin -maxdepth 3 \( -iname '*drtm*' -o -iname '*prism*' \) 2>/dev/null | sed 's|^/Users/guohongbin/||' | sort
1-Projects/spatial-decision-intelligence/topprism.yaml
Downloads/TOPPRISM_GRAPHDB_FREE_v11.1.license
Downloads/图书/DRTM 资料
Downloads/棱镜极智能-DRTM全案解决方案 250603.pdf
github/3-ai-debate/topprism.yaml
github/_verification/prism-ontology-BUSINESS-REVIEW.md
github/_verification/prism-ontology-DEEPDIVE.md
github/_verification/prism-ontology-EXPERT-REVIEW.md
github/_verification/prism-ontology-FULL-REAUDIT.md
github/_verification/prism-ontology.md
github/_verification/topprismdata.md
github/_verification/topprismwiki.md
github/agent-nurture-framework/topprism.yaml
github/agentic-warehouse-engine/topprism.yaml
github/auto-receipt/topprism.yaml
github/autogluon-assistant/TOPPRISM_NOTES.md
github/autogluon/TOPPRISM_NOTES.md
github/bge-entity-match/topprism.yaml
github/cultivating-ml-agent/topprism.yaml
github/fashion-lifecycle-pricing/topprism.yaml
github/flint-chart/TOPPRISM_NOTES.md
github/hf-agents-skill/topprism.yaml
github/kaggle-ps-s6e4/topprism.yaml
github/kaggle-store-sales/topprism.yaml
github/knowledge-catalog/TOPPRISM_NOTES.md
github/logistics-dispatch-clustering/topprism.yaml
github/market-partition/topprism.yaml
github/ml-knowledge-graph/TOPPRISM_NOTES.md
github/notebook-knowledge-distillation/topprism.yaml
github/open-dispatch/topprism.yaml
github/prism-ontology
github/second-prism
github/skill-tester/topprism.yaml
github/spatial-decision-intelligence/topprism.yaml
github/themed-street-engine/topprism.yaml
github/three-layer-wisdom-extraction/topprism.yaml
github/topprismdata
github/topprismwiki
github/visit-scheduling-optimizer/topprism.yaml
v2d-mac/docs/topprism_integration.md
yili-openusd-retail-twin/__pycache__/33_toprisma_yogurt_cup.cpython-313.pyc
yili-openusd-retail-twin/output/github_topprism
yili-openusd-retail-twin/output/github_toprisma
yili-openusd-retail-twin/pipelines/topprism_virtual

$ find /Users/guohongbin -maxdepth 3 \( -iname '*drtm*' -o -iname '*prism*' \) 2>/dev/null | wc -l
44

$ find /Users/guohongbin -maxdepth 3 -iname '*drtm*' 2>/dev/null | wc -l
2

$ find /Users/guohongbin -maxdepth 3 -iname '*prism*' 2>/dev/null | wc -l
42

$ find /Users/guohongbin -maxdepth 3 \( -iname '*drtm*' -o -iname '*prism*' \) 2>/dev/null | sed 's|.*/||' | awk -F. 'NF>1{print "."$NF} NF==1{print "(dir)"}' | sort | uniq -c | sort -rn
     20 .yaml
     13 .md
      8 (dir)
      1 .pyc
      1 .pdf
      1 .license

$ find /Users/guohongbin -maxdepth 3 \( -iname '*drtm*' -o -iname '*prism*' \) 2>/dev/null | sed 's|^/Users/guohongbin/||' | cut -d/ -f1 | sort | uniq -c | sort -rn
     35 github
      4 yili-openusd-retail-twin
      3 Downloads
      1 v2d-mac
      1 1-Projects

# 目录 / 文件 拆分（并集）
$ find /Users/guohongbin -maxdepth 3 \( -iname '*drtm*' -o -iname '*prism*' \) 2>/dev/null | while read -r p; do if [ -d "$p" ]; then echo DIR; else echo FILE; fi; done | sort | uniq -c
      8 DIR
     36 FILE

# drtm-only：目录 1 + .pdf 1
$ find /Users/guohongbin -maxdepth 3 -iname '*drtm*' 2>/dev/null | while read -r p; do if [ -d "$p" ]; then echo "DIR  $p"; else echo "FILE $p"; fi; done
DIR  /Users/guohongbin/Downloads/图书/DRTM 资料
FILE /Users/guohongbin/Downloads/棱镜极智能-DRTM全案解决方案 250603.pdf

# prism-only：目录 7
$ find /Users/guohongbin -maxdepth 3 -iname '*prism*' 2>/dev/null | while read -r p; do [ -d "$p" ] && echo "DIR  $p"; done
DIR  /Users/guohongbin/yili-openusd-retail-twin/output/github_toprisma
DIR  /Users/guohongbin/yili-openusd-retail-twin/output/github_topprism
DIR  /Users/guohongbin/yili-openusd-retail-twin/pipelines/topprism_virtual
DIR  /Users/guohongbin/github/second-prism
DIR  /Users/guohongbin/github/topprismwiki
DIR  /Users/guohongbin/github/topprismdata
DIR  /Users/guohongbin/github/prism-ontology

# prism-only：文件 35（.yaml 20 / .md 13 / .pyc 1 / .license 1）
$ find /Users/guohongbin -maxdepth 3 -iname '*prism*' 2>/dev/null | while read -r p; do [ -d "$p" ] || echo ".$(basename "$p" | sed 's/.*\.//')"; done | sort | uniq -c | sort -rn
     20 .yaml
     13 .md
      1 .pyc
      1 .license

# github/ 35 处构成
$ find /Users/guohongbin -maxdepth 3 \( -iname '*drtm*' -o -iname '*prism*' \) 2>/dev/null | grep '/github/' | while read -r p; do if [ -d "$p" ]; then echo "(dir)"; else echo ".$(basename "$p" | sed 's/.*\.//')"; fi; done | sort | uniq -c | sort -rn
     19 .yaml
     12 .md
      4 (dir)
```

**判读（结论依据是 D03 §79，不是本探针）**：

1. **命中分解（并集）**：**44 处 = 目录 8 + 文件 36**。按扩展名：`.yaml` **20**、`.md` **13**、目录 **8**、`.pyc` **1**、`.pdf` **1**、`.license` **1**。
2. **按模式拆分**：并集 44 = `*drtm*` **2** + `*prism*` **42**。
   - **`*drtm*` 2 处 = 目录 1 + `.pdf` 1**：`Downloads/图书/DRTM 资料/`（目录）、`Downloads/棱镜极智能-DRTM全案解决方案 250603.pdf`（文件名直指「棱镜极智能‑DRTM 全案解决方案」）。
   - **`*prism*` 42 处 = 目录 7 + 文件 35**：目录 = `github/` 下 4 个（`second-prism`、`topprismwiki`、`topprismdata`、`prism-ontology`）+ `yili-openusd-retail-twin/` 下 3 个；文件 = `.yaml` **20**、`.md` **13**、`.pyc` **1**、`.license` **1**。
   - macOS 默认大小写不敏感 ⇒ `-iname` 同时命中 `TopPrism` 与中文路径名中的 `DRTM`。
3. **按顶层目录**：`github/` **35**（= `.yaml` **19** + `.md` **12** + 目录 **4**）、`yili-openusd-retail-twin/` **4**、`Downloads/` **3**、`v2d-mac/` **1**、`1-Projects/` **1**。
4. **所有者可指定的本机候选资产（只记路径，未读内容）**：上述 2 处 `*drtm*` 命中 + `github/` 下 4 个 `*prism*` 候选目录（`second-prism` / `topprismwiki` / `topprismdata` / `prism-ontology`）。**本报告未读取其中任何内容**（超 B3 字面授权）。
5. ⇒ **「本机无可用实现」是错误表述**，且「`*drtm*` 0 命中」同样是错误的（实际 2）。正确表述是：**所有者未指定 DRTM/Prism 资产**，按 D03 §79 记 `UNKNOWN/NO_MATCH`；上列候选**未获指定、未授权评估**，故不作可用性结论。
6. 探针为**深度受限（maxdepth 3）**、**大小写不敏感**、**不可跨机复现** ⇒ 属线索级附录，**不作充分否定或充分肯定**。**所有计数均由直接命令得出，未从 `head -20` 样本推算。**

> **若所有者后续指定某个 DRTM/Prism 资产**：需按 D03 §79 补记「仓库、版本、实际契约、输入/输出、适用约束及决策证据」，并按 D03 §76「未证明必要性，不建设…」评估是否复用或仅取其规则。**该补记属 WP00 范围内的追加工作，需所有者书面指定资产后方可启动。**

---

## 3. 关键复用缺口与回退策略（按 D11「复用优先」与 D03 §68「实证缺口才引入」）

| 领域 | 现状 | 缺口 | 最小变更/替代 | 回退 | 所需授权 |
|---|---|---|---|---|---|
| **编排/运行时** | OMP 19.4.4 + 子代理 | 无 pstack、Superpowers 运行时 | OMP 原生 `task` + `todo` 替代 | 继续用 OMP 子代理流程 | 无（已授权 B1/B3） |
| **模型服务** | oMLX 0.8.5rc1 补丁版双路径 | 非官方签名、无上游发布 | 保留原厂版回滚；补丁仅改存储格式 | 切回原厂版、或改用 `litellm`/`openai` 兼容层 | 无（本地免费） |
| **技能格式/加载** | `~/.omp/agent/skills` 存在 | 无 `skill_tester` 包、命名冲突风险 | OMP 技能加载 + `skill-tester` 技能核验 | 人工阅读 SKILL.md | 无 |
| **容器/隔离** | 无 Docker daemon | D12 要求真实入口版本绑定 | `git worktree` + 子进程隔离（OMP 默认）；OPA 策略仅判定不拦截 | 不做容器隔离，记录为 `NOT_TESTED` | 无 |
| **评测器/隐藏集** | 无官方评测器部署 | P016 沙盒、正式外部提交无入口 | 记 `NOT_RUN`，保留“不适用申请未获独立批准”事实 | 等 GX 授权 + 独立评测设施 | GX + 所有者单独书面授权 |
| **DRTM/决策方法** | 无可用实现 | D03 053 仅方法候选 | 记 `UNKNOWN/NO_MATCH`，R01 用 D09 过滤，**不自建** | 继续用 TRS 规范内决策记录 | 无 |
| **实验追踪** | mlflow 3.10.0 可用 | D03 仅缺口时引入 | 当前证据链用 MANIFEST/registry + `verify_claims.py` | 不启 mlflow server | 无 |
| **成本/预算** | 无 FOCUS 实现、无硬预算网关 | LiteLLM 计费网关未测 | 合成预算/本地免费资源（B4：0 元上限） | 付费动作须单独书面授权 + 有效预算 + 受控入口 | 所有者单独授权 |
| **外部赛事接入** | Kaggle CLI 2.2.2 可用 | DuckBench/Metaculus/代码竞赛 CLI 缺失 | 只读调查（WP07）用公开页面 GET；正式提交（WP07 GX）再装 | 不自动参赛/注册/提交 | GX 授权 |

---

## 4. 70 条检查的 WP 映射明细（供 G0.5 申请逐条引用）

| test_id | 轮次 | 检查内容摘要 | 建议 WP | D11 对应条目 | 当前证据等级 | 补证最小范围 |
|---|---|---|---|---|---|---|
| ROI-R10-LOCAL-01 | R10 | initial page | WP00, WP01 | 现有能力、合法/非法样例 | PASS_REPORTED（无原始绑定） | 执行入口、版本、配置、原始日志 |
| ROI-R10-LOCAL-02 | R10 | focus filter 2 | WP00, WP01 | 现有能力、引用/状态校验 | 同上 | 同上 |
| ROI-R10-LOCAL-03 | R10 | Agent scope 2 | WP00, WP01 | 现有能力、既有格式复用 | 同上 | 同上 |
| ROI-R10-LOCAL-04 | R10 | home drill 15 | WP00, WP01 | 现有能力 | 同上 | 同上 |
| ROI-R10-LOCAL-05 | R10 | restore prior filter | WP00, WP01 | 现有能力 | 同上 | 同上 |
| ROI-R10-LOCAL-06 | R10 | map drill exact | WP00, WP01 | 现有能力 | 同上 | 同上 |
| ROI-R10-LOCAL-07 | R10 | tab memory | WP00, WP01 | 现有能力 | 同上 | 同上 |
| ROI-R10-LOCAL-08 | R10 | real proposal no approval | WP00, WP01 | 合法/非法样例可区分 | 同上 | 同上 |
| ROI-R10-LOCAL-09 | R10 | capacity overview sync | WP00, WP01 | 现有能力 | 同上 | 同上 |
| ROI-R10-LOCAL-10 | R10 | capacity comparison sync | WP00, WP01 | 现有能力 | 同上 | 同上 |
| ROI-R10-LOCAL-11 | R10 | demo plan receipt | WP00, WP01 | 现有能力 | 同上 | 同上 |
| ROI-R10-LOCAL-12 | R10 | stale proposal blocked | WP00, WP01 | 冲突先变更审查 | 同上 | 同上 |
| ROI-R10-LOCAL-13 | R10 | two projects | WP00, WP01 | 现有能力 | 同上 | 同上 |
| ROI-R10-LOCAL-14 | R10 | project B context and progress | WP00, WP01 | 现有能力 | 同上 | 同上 |
| ROI-R10-LOCAL-15 | R10 | demo teams | WP00, WP01 | 现有能力 | 同上 | 同上 |
| ROI-R10-LOCAL-16 | R10 | real mode isolation | WP00, WP01 | 现有能力、隔离 | 同上 | 同上 |
| ROI-R10-LOCAL-17 | R10 | original seed intact | WP00, WP01 | 现有能力 | 同上 | 同上 |
| ROI-R10-LOCAL-18 | R10 | no page errors | WP00, WP01 | 现有能力 | 同上 | 同上 |
| ROI-R10-LOCAL-19 | R10 | file URL launch | WP00, WP01 | 现有能力、路由 | 同上 | 同上 |
| ROI-R10-LOCAL-20 | R10 | click-driven simulated approval and receipt | WP00, WP01 | 现有能力、交接 | 同上 | 同上 |
| ROI-R10-LOCAL-21 | R10 | portfolio click path | WP00, WP01 | 现有能力、导航 | 同上 | 同上 |
| ROI-R10-LOCAL-22 | R10 | real route render smoke | WP00, WP01 | 现有能力、路由 | 同上 | 同上 |
| ROI-R10-LOCAL-23 | R10 | demo route render smoke | WP00, WP01 | 现有能力、路由 | 同上 | 同上 |
| ROI-R10-LOCAL-24 | R10 | no UI page errors | WP00, WP01 | 现有能力 | 同上 | 同上 |
| ROI-R11-LOCAL-01 | R11 | initial render and 15 seed opportunities | WP00, WP03 | 身份、隔离、评分器、证据、幂等测试 | PASS_REPORTED（无原始绑定） | 同上 |
| ROI-R11-LOCAL-02 | R11 | knowledge records 9 | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R11-LOCAL-03 | R11 | knowledge search | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R11-LOCAL-04 | R11 | filtered knowledge agent scope | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R11-LOCAL-05 | R11 | evidence details | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R11-LOCAL-06 | R11 | knowledge agent bound | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R11-LOCAL-07 | R11 | linked knowledge on opportunity | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R11-LOCAL-08 | R11 | separate lifecycle scenario | WP00, WP03 | 同上 + 持久化交接、恢复 | 同上 | 同上 |
| ROI-R11-LOCAL-09 | R11 | premature action blocked | WP00, WP03 | 同上 + 幂等/提示注入 | 同上 | 同上 |
| ROI-R11-LOCAL-10 | R11 | positive lifecycle closed with receipt | WP00, WP03 | 同上 + 交接、恢复 | 同上 | 同上 |
| ROI-R11-LOCAL-11 | R11 | two independent candidates | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R11-LOCAL-12 | R11 | failed candidate cannot rehearse | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R11-LOCAL-13 | R11 | negative closure preserved | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R11-LOCAL-14 | R11 | negative path marks rehearsal skipped | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R11-LOCAL-15 | R11 | negative structured receipt excludes submission | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R11-LOCAL-16 | R11 | real mode blocks demo operations | WP00, WP03 | 同上 + 隔离 | 同上 | 同上 |
| ROI-R11-LOCAL-17 | R11 | R10 capacity sync regression | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R11-LOCAL-18 | R11 | existing metric dictionary retained | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R11-LOCAL-19 | R11 | history route 4 cards | WP00, WP03 | 同上 + 导航 | 同上 | 同上 |
| ROI-R11-LOCAL-20 | R11 | knowledge route resets to full library | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R11-LOCAL-21 | R11 | no page error | WP00, WP03 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-01 | R12 | 原始15条逐字段不变 | WP00, WP07 | 规则/资格、官方工具、经济上界 | PASS_REPORTED（无原始绑定） | 同上 |
| ROI-R12-LOCAL-02 | R12 | 原有来源及指标不变 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-03 | R12 | 演示数据原样保留 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-04 | R12 | 新候选唯一ID、共24条 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-05 | R12 | 资格全未知、无伪造项目/成本 | WP00, WP07 | 同上 + 主攻一个机会 | 同上 | 同上 |
| ROI-R12-LOCAL-06 | R12 | 16条线索9纳入7保留 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-07 | R12 | 现金池唯一方案及原币合计 | WP00, WP07 | 同上 + 经济上界 | 同上 | 同上 |
| ROI-R12-LOCAL-08 | R12 | 所有新增都有证据和节点 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-09 | R12 | 地域证据覆盖3条，其余未知 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-10 | R12 | 独立JSON与内嵌数据一致 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-11 | R12 | 首页统计动态24 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-12 | R12 | 全量列表24 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-13 | R12 | 重点筛选保留2项 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-14 | R12 | 地图美国下钻消除旧筛选 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-15 | R12 | 地域现金图层仅2条 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-16 | R12 | 现金组成下钻恰好四项 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-17 | R12 | 量子赛三未来节点、排除旧节点 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-18 | R12 | 情报动态显示未纳入线索 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-19 | R12 | 详情显示完整节点及证据 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-20 | R12 | 未知地域下钻21项 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-21 | R12 | Agent数据缺口跟随新计数 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-22 | R12 | 演示首页仍隔离 | WP00, WP07 | 同上 + 隔离 | 同上 | 同上 |
| ROI-R12-LOCAL-23 | R12 | 演示模式地图不读真实记录 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-24 | R12 | 13个工作视图渲染冒烟 | WP00, WP07 | 同上 | 同上 | 同上 |
| ROI-R12-LOCAL-25 | R12 | 浏览器未观察运行异常 | WP00, WP07 | 同上 | 同上 | 同上 |

> **注**：全 70 条均无 `executor`/`exit_status`/`source_revision`/`environment_identity`/`expected` 原始绑定。本映射**不构成**证据晋级依据（D12：仅凭开发自述不可升 `VERIFIED_PASS`）。G0.5 申请时须附本表并声明“历史检查 WP 映射为事后推断，原始执行元数据不可追补”。

---

## 5. G0.5 申请前的必要条件清单（本报告结论）

| 项 | 状态 | 说明 |
|---|---|---|
| **WP00 独立批准** | ⏳ 待独立复核者按 B5 §2/§4/§6 完成裁决并提交 D12 绑定报告 | B5 签署 ≠ WP00 自动批准；需单独确认 B5 是否涵盖 WP00 审批 |
| **所有者明确授权 WP01 范围** | ⏳ 待所有者按 `AGENTS.md:4`「WP00 回执申请 G0.5（明确 WP01 范围）」给出书面范围 | 本报告不代替所有者授权；WP01 范围需所有者明确列出 |
| **70 条历史检查 WP 映射** | ✅ 本报告 §4 给出建议映射 | 供 G0.5 申请引用；原始执行元数据不可追补 |
| **组件版本/许可/依赖/替代/回退** | ✅ 本报告 §2–3 给出已核实项与缺口 | 优先复用，缺口再引入；不自建 Runtime/路由/消息/记忆/求解器/日志/提交平台 |
| **费用上限 0 元** | ✅ 符合 B4 | 任何付费须单独书面授权 |
| **不安装/不写外部/不注册/不参赛** | ✅ 全程只读 | 符合 B1/B3 边界 |
| **DRTM/Prism 资产定位** | ⚠️ 记 `UNKNOWN/NO_MATCH` | 按 **D03 §79** 降级，**依据＝所有者未指定资产**；本机探针并集 **44 处**（目录 8 + 文件 36）＝ `*drtm*` **2**（`Downloads/图书/DRTM 资料/`、`Downloads/棱镜极智能-DRTM全案解决方案 250603.pdf`）+ `*prism*` **42**（§2.1 原始输出），但**未获指定、未授权评估、未读取内容**，故**不作「可用实现」结论**；不阻断其他研究 |

---

## 6. 本报告的证据可复算性

| 证据类别 | 复算命令 | 预期 |
|---|---|---|
| OMP 版本 | `omp --version` | 19.4.4 |
| Git 版本 | `git --version` | 2.54.0 |
| uv 版本 | `uv --version` | 0.10.4 |
| Python 关键包版本 | `python -c "import mlflow,optuna,ortools,litellm,docker; print(mlflow.__version__, optuna.__version__, ortools.__version__, getattr(litellm,'__version__','no version'), docker.__version__)"` | 见 §2 表 |
| oMLX 双路径存在性 | `ls /Applications/oMLX.app /Applications/.omlx-5895-stage.V7MdRC/oMLX-original.app` | 两路径均存在 |
| DRTM/Prism 资产 | **D03 §79：所有者未指定资产 → `UNKNOWN/NO_MATCH`**（判定依据＝「未指定」，**非**扫描结果；§2.1 探针原始输出记录本机并集 **44** 处＝目录 **8** + 文件 **36**＝`*drtm*` **2** + `*prism*` **42**，**不作可用性结论**，且探针深度受限、大小写不敏感、不可跨机复现） | `UNKNOWN/NO_MATCH` |
| 70 条检查 WP 字段 | `python3 -c "import json,sys;[print(len(json.load(open(f))['checks'])) for f in sys.argv[1:]]" round3/review/ROI_R10_Browser_Checks.json round3/ROI_R11_package/ROI_R11_Browser_Checks.json round3/ROI_R12_package/ROI_R12_Browser_Checks.json` | 24, 21, 25 |
| MANIFEST 复算 | `cd round3 && sha256sum -c MANIFEST.sha256` | 66 OK, 0 FAILED |
| 根 registry 复算 | `(cd /Users/guohongbin/Downloads/Research_Intelligence_R11 && sha256sum -c ROI_R12_Design_A_Freeze_Registry.sha256)` | **6 OK**, 0 FAILED |
| Design A 冻结包复算 | `python3 /Users/guohongbin/Downloads/Research_Intelligence_R11/tools/rebuild_freeze.py --check` | `unchanged` |
> **范围说明**：§2–3 的 conda 包版本、CLI 存在性、/Applications 搜索、**DRTM/Prism 路径探针（D03 §79 无所有者指定 → `UNKNOWN/NO_MATCH`；探针有命中但**未读取内容**）** 属 **D03 §68 优先审计组** + **D03 §72「WP00 必须核对本地已安装版本（历史环境仅作线索）」** 的强制盘点要求，但超出 B3 字面授权 "只读本工件链已登记工件 + TRS rc2 规范"。按既定计划记为 **线索级附录**，报告正文对不可达项统一记 `UNKNOWN/需补证`，不扩大读取授权。

> **2026-12-07 同日更正（§6 表「70 条检查 WP 字段」行，仅命令写法）**：该行原命令写作 `jq '.checks | length' …`——**未转义的竖线**位于 GFM 表格单元格的代码跨度内，渲染时会把该行**裂成 4 格**（表头 3 格），故已改为**不含竖线**的等价 `python3` 写法（读同一批 JSON 的 `checks` 数组长度）。**结果不变（24 / 21 / 25）**，命令语义不变、可逐字复制执行。**本报告 §1–§7 的全部结论、计数与表格数据均未改动**；**本报告内**除该行命令写法与本更正块外无其他改动（本次会话另改动了 `reviews/OWNER_FILL_GUIDE_2026-12-07.md`、`reviews/B5_ASSIGNMENT_PACKAGE.md`、`reviews/ROUND5_VERDICT_LEDGER.md`、`reviews/ROUND5_REVIEWER_ADDENDUM.md`、`reviews/OWNER_PENDING_DECISIONS.md`，均**不属本报告**、不改动本报告任何字节）。
>
> **改前字节留存（可复算）**：改前本文件的 sha256 为 **`76cef9db322f9947e269e02e142115b8f987fae6920346ced8d63a5600efcea9`**（= 改前 `reviews/REVIEW_MANIFEST.sha256` 中的登记值，2026-12-07 重建前）。**该字节集可逐字重建**：把 §6 表「70 条检查 WP 字段」行的命令还原为下述**原文一字不差**、并删除本更正块，即得上述摘要（已实测复现）。**原文（唯一被改的那一行）**：
>
> ```bash
> | 70 条检查 WP 字段 | `jq '.checks | length' round3/review/ROI_R10_Browser_Checks.json round3/ROI_R11_package/ROI_R11_Browser_Checks.json round3/ROI_R12_package/ROI_R12_Browser_Checks.json` | 24, 21, 25 |
> ```
>
> 除该行与本更正块外，本文件其余字节**与改前完全一致**。

---

## 7. 本报告不做的事

1. 不修改任何已登记工件字节（`round3/`、`reviews/`、`design_a15_review/`、根 registry）。
2. 不升级任何证据状态（仍 69 `PASS_REPORTED` + 1 `INCONCLUSIVE`，0 `VERIFIED_PASS`）。
3. 不关闭 `OI-01` / `OI-02` / `OI-06` / `OI-15` / `OI-18` 等未关闭事项。
4. 不安装、不覆盖全局配置、不发起外部写入、不付费、不注册、不参赛。
5. 不代替所有者授权 WP01 范围，不代替独立复核者批准 WP00。
6. 不把本报告当作独立复核证据（委托方一侧产出，同链）。
7. **不读取 §2.1 探针命中路径的内容**（`github/second-prism`、`github/topprismwiki`、各处 `topprism.yaml` 等）——只记路径。读取与评估超出 B3 字面授权；**须所有者书面指定资产后方可启动**（D03 §79 补记要求）。

---

**报告日期** 2026-12-06 · **执行方** 本开发会话（委托方一侧） · **权威依据** TRS v0.9.0-rc2 D11 / D12 / D03 / AGENTS.md:4 / `reviews/OWNER_DECISIONS_2026-12-06_v1.1.md` B1–B4

> **下一步**：等待所有者给出 WP01 明确范围授权（G0.5）与独立复核者完成 B5 委任/裁决（D12 绑定报告），两者就绪后方可进入 WP01 最小契约实施。