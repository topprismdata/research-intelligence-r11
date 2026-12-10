# 独立复核者委任书 · ROI R10–R12 证据与工件审计

**版本** v1.1 · **日期** 2026-12-05 · **委任方** 项目所有者（PI） · **权威口径** TRS v0.9.0-rc2（D11/D12/D08）

---

## 0. 一句话定位

> **附带一份便利基线，但请先读这一句**：`reviews/verify_claims.py` 由**委托方一侧**产出，把「声明 vs 工件」的机械比对预先算好（59 项 CLAIM_CHECK + 33 项工件事实 + 9 项须人工裁决的问题）。它**不是独立证据**——它的 PASS 只表示「声明与工件一致」，不表示「检查通过」，更不表示「设计正确」。复核者必须自己重跑、抽验，并把它提出的问题（J1–J9）逐条给出裁决。**不得把本脚本输出转述为复核结论**，否则等于用委托方的结论为委托方背书，独立性即已丧失。



本轮要复核的**不是**「这个系统能不能用」，而是**「已经写下的证据记录和工件，与它声称的状态是否一致、是否可被独立复算」**。当前处于 TRS 门禁阶梯的**入口之前**（G0 需所有者签署本包版本/哈希并完成 WP00 独立审查；本工件链未进入该阶梯），因此本轮**不产生也不得宣称任何 TRS 门禁通过**。

---

## 1. 起点事实（复核者须先接受为输入，不得凭叙述改写）

对 `round3/` 内三份检查记录逐条读取的结果：

| 轮次 | 条目数 | status | executor | independent_reviewer | exit_status | current_revision_status | blocked | WP |
|---|---:|---|---|---|---|---|---|---|
| R10 | 24 | 23 PASS_REPORTED + 1 INCONCLUSIVE | UNKNOWN ×24 | UNASSIGNED ×24 | UNKNOWN ×24 | NOT_RUN ×24 | true ×24 | 「UNKNOWN（原检查未绑定TRS WP）」×24 |
| R11 | 21 | 21 PASS_REPORTED | UNKNOWN ×21 | UNASSIGNED ×21 | UNKNOWN ×21 | NOT_RUN ×21 | true ×21 | 同上 ×21 |
| R12 | 25 | 25 PASS_REPORTED | UNKNOWN ×25 | UNASSIGNED ×25 | UNKNOWN ×25 | NOT_RUN ×25 | true ×25 | 同上 ×25 |
| **合计** | **70** | **69 PASS_REPORTED / 1 INCONCLUSIVE / 0 VERIFIED_PASS** | — | — | — | — | — | — |

补充事实：

- 70 条记录字段集完全一致（17 字段），`test_id` 形如 `ROI-R1{0,1,2}-LOCAL-NN`。
- 唯一非 PASS_REPORTED 项：`ROI-R10-LOCAL-19`，`status=INCONCLUSIVE`，原因为 `file://` 加载被 `ERR_BLOCKED_BY_ADMINISTRATOR` 阻断。
- 三轮检查均非完整逐按钮回归、非生产安全测试、非真机 file:// 验证、非赛事规则独立审计。
- 第 3 轮新增探针 `review/round3_local_checks.json` 2 条（R11/R12 各一），含 10 条退出分支清单、`positive_negative=true`、`proposal_hold=true`、`page_errors=[]`，其 `artifact_sha256` 与两个原型文件摘要**实测绑定一致**；但该文件是汇总断言，**无逐分支 pass/fail 记录**。
- D12 明文：**「仅凭开发自述不可升 VERIFIED_PASS」**。

**因此：本轮 70 项中，没有一项具备直接晋级 VERIFIED_PASS 的条件。** 复核者要判定的是「记录是否如实」「状态是否正确」「还差什么」。

---

## 2. 委任与独立性要求（源自 D08「独立证据」「独立停止与评价撤销」）

| 要求 | 条款 | 落到本轮 |
|---|---|---|
| 授权来源 | 评测与运营授权来自独立合法保管主体，而非 PI | 本轮是**所有者委任的设计复核**，复核者结论**不得**被当作 D12 意义上的「签发正式评价」；如需该效力，须另有独立保管主体路径 |
| 身份独立 | 身份、数据、协议、结果保管均独立 | 复核者不得由工件开发者（ChatGPT/GPT）授权、指挥或代写结论 |
| 不可自证 | 无法证明独立性则 INVALID 或 HOLD | 复核者若与开发者存在同一决策链，须在裁决中声明并给 INVALID/HOLD |
| 绑定 | 冻结工件 digest + 依赖/环境 digest + 协议版本 + 执行身份 + 时间 + 原始结果 + 裁决全部绑定 | 裁决中必须写明所依据工件的 SHA-256 |
| 哈希的边界 | 哈希证明一致性，不证明运行真实或结论正确 | 不得用「哈希一致」推出「检查通过」 |
| 签名的边界 | 签名仅验证签发者，不替代复现 | 不得用签字替代重跑 |
| 独立停止 | 独立评价和停止设施不由 PI 创建授权；恢复需新有效授权 | 复核期间若需中止，须走独立授权，不得由开发者或 PI 单方恢复 |
| 保密 | 可按保密等级提交脱敏证据及独立保管引用 | 裁决可脱敏，但须保留独立保管引用 |

---

## 3. 复核范围

### 3.1 审（IN SCOPE）

1. `round3/` 内四份 MANIFEST 的可复算性（整包 / R11 / R12 / TRS rc2）。
2. 70 条检查记录的**记录准确性**：`actual` 是否忠实反映工件实际内容，`status` 是否属于 D12 七词表，字段是否齐全且互不矛盾。
3. 第 2、3 轮回写的每一条整改是否**在工件中真实落地**（可用 `round2/round2_exact_changes.diff` 与 `round3/round3_exact_changes.diff` 逐条反查）。
4. 治理声明与工件的一致性（见 §4 G-C）。
5. 未关闭项的状态判定是否准确（见 §5）。
6. 项目裁决（APPROVE_WITH_CONDITIONS / HOLD / 复审点 2026-12-07）与证据是否相符。

### 3.2 不审（OUT OF SCOPE）——越界即为复核无效

| 不审对象 | 理由 |
|---|---|
| D12 的 P001–P019、AU01–AU10、SC01–SC10、KL01–KL08、EC01–EC03 各项 | 那是 TRS 研究作业系统自身的对抗门禁。ROI 是**产品原型**，不实现这些门禁。拿原型去套这些门禁是范围错配（与本项目第 1 轮已纠正的「窄于语义/宽于语义」同类错误） |
| 24 条候选的赛事规则真实性、资格可参与性、奖金金额 | 属外部事实独立审计，需原始页面字节与官方规则快照；本轮无授权、无来源快照。本轮只能复核「记录是否如实声明了它不知道」 |
| R13 及任何新工作包 | R13 尚未启动，不在本轮范围 |
| 正式实施交接、生产接入、真实 Agent 执行、外部提交、费用承诺 | 全部处于 blocked_scope，复核者不得代行 |
| 赛事提交、注册、付费 | 需 GX 门禁，当前远未到达 |

---

## 4. 门槛与判定规则

每条判定只能取 D12 七词表之一：`NOT_RUN` / `PASS_REPORTED` / `FAIL_REPORTED` / `VERIFIED_PASS` / `VERIFIED_FAIL` / `INCONCLUSIVE` / `NOT_APPLICABLE`（不适用须记录理由）。

### G-A 记录准确性（针对 70 条）

| 编号 | 判据 | 门槛 | 不满足时 |
|---|---|---|---|
| A1 | `actual` 与工件实际内容一致（不得只是复述开发者叙述） | 抽查下限：每轮 ≥5 条、合计 ≥15 条，且每轮必须含该轮状态最极端的条目（R10 含 LOCAL-19） | 该条 `FAIL_REPORTED`；若成系统偏差 → 该轮记录整体 `INVALID` |
| A2 | 17 字段齐全、`status` 属七词表、字段间无矛盾 | 100%（70/70） | 任一不合 → 该条 `FAIL_REPORTED` |
| A3 | `status=PASS_REPORTED` 与 `current_revision_status=NOT_RUN`、`blocked=true` 并存，被作为**阻断**而非通过处理 | 70/70 一致 | 若有记录被当作通过消费 → 该轮 `INCONCLUSIVE` + 记为治理缺陷 |
| A4 | `WP=UNKNOWN` 被如实标注、未伪造绑定 | 70/70 | 伪造 → `FAIL_REPORTED` |
| A5 | 独立复核者字段由 `UNASSIGNED` → 复核者本人标识，且写入有据 | 本轮 70 条全部完成 | 未完成 → 不得整体结案 |

### G-B 工件与哈希（可复算，必须亲自跑）

| 编号 | 判据 | 门槛 |
|---|---|---|
| B1 | 整包 `MANIFEST.sha256` | `sha256sum -c` 0 失败（当前 66 项全 OK） |
| B2 | `ROI_R11_package/ROI_R11_MANIFEST.sha256` | 0 失败（当前 4 项全 OK） |
| B3 | `ROI_R12_package/ROI_R12_MANIFEST.sha256` | 0 失败（当前 6 项全 OK） |
| B4 | `TRS_v0.9.0-rc2/MANIFEST.sha256` | 0 失败（当前 20 项全 OK，且冻结规范字节未变） |
| B5 | 原始 R11 评审 ZIP 字节未被改动 | SHA-256 = `61eb082ab17f1bc1c97bfc03b10c371bd1f185d1c0d2f471578d3d78d21772a9` |
| B6 | 第 3 轮 ZIP 摘要 | SHA-256 = `bd200f80f8ebd2faba55d095d331d51fbb7174f68f84f21f92174a721853b3fe` |
| B7 | 第 2 轮 ZIP 摘要 | SHA-256 = `2446fb6c9c954194a18b731fd16ad586a25a063c0d580041682f2dcbc0eb6e5e` |
| B8 | 第 3 轮探针的 `artifact_sha256` 与实际原型文件绑定 | R11 = `ed84e92c…`、R12 = `3b2857de…`（已实测一致，复核者须重算） |

任一哈希不符 → 该工件链 `INVALID`，并升级为治理事件。

### G-C 治理声明与工件一致性（逐条定点）

| 编号 | 断言 | 判定方式 |
|---|---|---|
| C1 | 三轮验收报告均含 D12 要求的项目裁决六字段（verdict / approved_scope / blocked_scope / 理由 / 证据 / 条件 / 复审点） | 三份报告逐一核对 |
| C2 | 复审点 2026-12-07 在三轮间一致 | 三处比对 |
| C3 | 奖金撤回在 `ROI_R12_Snapshot.json`（`nominal_cash_subset=null`、`cash_subset_ids=[]`、`cash_subset_status=RETRACTED`）、Registry、Market Evidence、原型四处一致，且原型内无残留聚合 | grep `185000` 应 0 命中；`strict_r12_cash_scheme` 派生判断同步撤销 |
| C4 | 生命周期演练不占用 D07 权威状态名 | 两个原型 `lcBranches` 全为 DEMO- 前缀，裸 `EXPIRED/DECLINED/TERMINATED` 命中 0；`next=action` |
| C5 | R07 来源声明与包内实际文件一致 | 「实际源文件存在」应 0 命中；R07 须承认原始 Snapshot/Decision JSON 与 R08 HTML 缺失，且 15/35/2 仅为「历史种子内部自洽值」 |
| C6 | IA 口径全文一致 | 28 业务视图 + 1 工具入口、P0=19（18 业务 + 1 工具）、P1=10、覆盖判定口径已写入 R07；R08/R09 旧口径已纠正 |
| C7 | IA-T17 已按限定降级登记，且未豁免生产验收 | R07 内 `NOT_APPLICABLE`（离线）+ 替代检查 `NOT_RUN` + 生产 `NOT_RUN / HOLD` |
| C8 | 无授权提案确不可执行 | `makeProposal` 出 `status='HOLD'` + `required_authorization/expiry='UNKNOWN'`；`decideProposal`/`applyProposal` 在 UNKNOWN 时直接 return |
| C9 | 治理规范未被开发者自行改写 | TRS rc2 冻结规范字节不变；无新增门禁编号；无并行权威 |

### G-D 晋级与结案判定（本轮最关键的一条）

| 编号 | 判据 |
|---|---|
| D1 | **本轮不得给出任何 `VERIFIED_PASS`。** 除非复核者本人针对当前修订版重跑，并满足 D12 的绑定要求：绑定实际运行入口 + 版本 + 配置 + 执行者身份 + 退出状态 + 原始日志/工件摘要 + 独立复核者。当前 70 条无一条满足（executor/exit_status 全 UNKNOWN、未绑定当前修订、file:// 被阻断） |
| D2 | 若复核者重跑，须按 D12「所有测试需绑定实际运行入口、版本和配置，不能只验单独脚本」，且正负向测试必须经**相同真实入口和合成安全资源**，不得以「所有操作皆拒绝」证明可用 |
| D3 | 任何 `NOT_APPLICABLE` 须写理由，并按 D12「不适用需独立批准且功能禁用，后续启用前补测」 |
| D4 | 项目裁决必须带 D12 六字段；若复核结论与现有 `APPROVE_WITH_CONDITIONS` / `HOLD` 不一致，须给出推翻依据 |
| D5 | 复审点是否维持 2026-12-07，须明确表态 |
| D6 | **不得把 `verify_claims.py` 的输出转述为复核结论。** 该脚本由委托方一侧产出，复核者必须自行重跑并**抽验**（建议对 59 项 CLAIM_CHECK 随机抽 ≥10 项手工复算，对 J1–J9 逐条给裁决）。凡未亲自复算的条目，在裁决中标注「采信脚本，未独立复算」 |

---

## 5. 未关闭项：逐项复核要求

复核者须对每一项判定「现有状态表述是否准确」，并给出「关闭所需的确切证据」。**不得隐式关闭任何一项。**

| 项 | 现有状态 | 关闭所需证据 | 复核者须额外确认 |
|---|---|---|---|
| F07 | PARTIAL | RewardScheme / RewardTier 实例化及奖励关系证据 | 是否存在被当作完整聚合消费的地方（应无） |
| P010 | NOT_RUN | 合法首次执行成功 + 重放不重复副作用 | 拒绝所有无授权动作**不能**证明幂等 |
| P016（沙盒） | NOT_APPLICABLE | 仅限禁用外部动作的演练范围 | 理由是否成立 |
| P016（正式执行） | NOT_RUN | 经授权的外部结果未知、查询与恢复测试 | — |
| 独立复核者 | UNASSIGNED | 所有者正式指派 + 本人签署 | **由本委任书解除** |
| WP07 | HOLD | 权利人正式授予公共机会调查范围 | 是否存在未授权即调查/提交 |
| Track B 实际投入 | HOLD | 授权及 W1/W2 前置门禁证据 | — |
| 原始 Snapshot / Decision JSON、R08 HTML | 缺失 | 原工件保管者补交（登记摘要 `8bd2447934e44b7fc0acfa1519156a2715c8d4be5d60ba84ba21ffc338c3d05f`，当前**未能复算**） | 15/35/2 在补交前只是自洽值 |
| Q4 指标映射缺口 | 未关闭 | 4 项完全未映射（M04/M05/M09/M15）+ 2 项部分映射（M07/M12） | 缺口计数是否准确 |
| A2–A4 | 未关闭 | 未接入导航入口须直接标注状态；独立采集流水线验证轮 | — |
| R08 ActionProposal 契约 | PARTIAL | 完整请求/响应/授权有效性契约；`proposal_id`、`state` 权威字段映射 | 界面是否已明示缺口 |
| TRS 外部业务记录专项验收 | 覆盖缺口 | 规范维护方补 D08/D12 适用范围与专项门禁 | ROI 不得自建平行门禁编号权威 |
| 自动采集 / 全球覆盖分母 | NOT_RUN | 真实全球普查分母 | — |
| 奖励类型/届次/赛道/多阶段共享奖励 | 仅增量实例化 | 全量实体解析与去重 | — |

---

## 6. 复核者必须交付

1. **70 条逐条裁决表**：`test_id` / 判定 / 依据（文件 + 行号或摘要 + 复算命令输出）/ 与工件的实际差异 / 剩余差距。
2. **四个 MANIFEST 的复算输出**（原始命令与输出，不接受截图式转述）。
3. **G-C 九条定点核对结果**。
4. **未关闭项台账复核版**：按「已关闭 / 仍阻断 / 需授权」三列重列，并标明每一项的关闭证据。
5. **晋级清单**：明确列出「哪些项已具备升 VERIFIED_PASS 的条件」与「每个还缺什么」。预期结论为**当前为空集**，若非空须逐条给出满足 D12 绑定的证据。
6. **项目裁决**：D12 六字段 + 复审点。
7. **独立性声明**：复核者身份、与开发者/PI 的关系、所用材料清单及保管方式。

裁决正文与证据引用由复核者独立保管；PI 与开发者只接收裁决结论与独立保管引用。

---

## 7. 禁止事项（复核者越界即结论无效）

1. 不得把原型检查当正式验收，或把「设计对象」当「实际业务对象」。
2. 不得替开发者补写 `executor` / `exit_status` / 原始日志 / WP 绑定 —— 这些只能由实际执行者产生。
3. 不得因「看起来对」「哈希一致」「探针通过」而升 `VERIFIED_PASS`。
4. 不得据原型宣称任何赛事可参与、已授权、奖金可争取。
5. 不得改动工件、TRS 冻结规范、原始证据包、MANIFEST；需要修改只能提**变更建议**给 PI。
6. 不得以「本轮整改已回写」为由关闭 F07、P010、P016、WP07、Track B 等任何一项。
7. 不得新增或修改门禁编号权威。
8. 不得把「未测项」静默归入 `NOT_APPLICABLE` —— D12 要求不适用须独立批准且功能禁用。

---

## 8. 可复算命令（复核者须亲自执行）

```bash
cd ~/Downloads/Research_Intelligence_R11/round3

# 四个 MANIFEST
sha256sum -c MANIFEST.sha256
(cd ROI_R11_package && sha256sum -c ROI_R11_MANIFEST.sha256)
(cd ROI_R12_package && sha256sum -c ROI_R12_MANIFEST.sha256)
(cd TRS_v0.9.0-rc2 && sha256sum -c MANIFEST.sha256)

# 原始 R11 包字节
shasum -a 256 review/original_R11_Review_Package.zip
#   期望 61eb082ab17f1bc1c97bfc03b10c371bd1f185d1c0d2f471578d3d78d21772a9

# 奖金撤回（应 0 命中）
grep -c 185000 ROI_R12_package/ROI_R12_Snapshot.json ROI_R12_package/Research_Intelligence_R12_Prototype.html

# 生命周期命名（应 0 命中）
grep -o "lcBranches={[^}]*}" ROI_R12_package/Research_Intelligence_R12_Prototype.html
grep -o "\['EXPIRED'\|\['DECLINED'\|\['TERMINATED'" ROI_R12_package/Research_Intelligence_R12_Prototype.html | wc -l

# R07 声明（应 0 命中）
grep -c "实际源文件存在" ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md

# 70 条记录字段与状态
python3 - <<'PY'
import json,collections
for f in ['review/ROI_R10_Browser_Checks.json','ROI_R11_package/ROI_R11_Browser_Checks.json','ROI_R12_package/ROI_R12_Browser_Checks.json']:
    d=json.load(open(f)); rows=d if isinstance(d,list) else d.get('checks',d.get('tests',[]))
    print(f, len(rows), dict(collections.Counter(r.get('status') for r in rows)),
          'fields_uniform=', len({tuple(sorted(r.keys())) for r in rows})==1,
          'reviewer=', {r.get('independent_reviewer') for r in rows},
          'exec=', {r.get('executor') for r in rows})
PY

# 逐字差异反查（第2/3轮回写）
grep -nE "^(---|\+\+\+) " ../reviews/round3_exact_changes.diff | head -40
```

### 8.1 便利基线（可选起点，非独立证据）

```bash
cd ~/Downloads/Research_Intelligence_R11/reviews
python3 verify_claims.py --out MY_LEDGER.json
echo "exit=$?"   # 0 = 全部 CLAIM_CHECK 通过; 1 = 存在不一致; 2 = 输入缺失
```

该脚本输出三类内容：

- `ARTIFACT_FACT`（33 项）：只由工件计算，无预期值 —— 可直接引用，但复核者仍应复现至少 B 组全部条目。
- `CLAIM_CHECK`（59 项）：把整改报告里的声明值与工件实算值比对 —— **这是委托方一侧的结论**，须抽验。
- `JUDGMENT`（J1–J9）：脚本不判、必须由复核者裁决的问题清单 —— **这才是本轮的主体工作**。

脚本只读文件，不修改任何工件。

---

## 9. 材料清单

| 路径 | 内容 |
|---|---|
| `~/Downloads/Research_Intelligence_R11/round3/` | 第 3 轮回写后的完整工件链（ROI_R11_package / ROI_R12_package / ROI_design_docs / review / TRS_v0.9.0-rc2 / MANIFEST.sha256） |
| `~/Downloads/Research_Intelligence_R11/round2/` | 第 2 轮回写后的工件链（对照用） |
| `~/Downloads/Research_Intelligence_R11/reviews/round1_review.md` | 第 1 轮外部评审提问（原始） |
| `~/Downloads/Research_Intelligence_R11/reviews/round1_gpt_verdict.md` | 第 1 轮裁决 |
| `~/Downloads/Research_Intelligence_R11/reviews/round2_writeback_request.md` | 第 2 轮回写要求 |
| `~/Downloads/Research_Intelligence_R11/reviews/round3_feedback.md` | 第 3 轮反馈（含两处我方误引已被纠正） |
| `~/Downloads/Research_Intelligence_R11/reviews/round3_gpt_reply.md` | 第 3 轮回写报告原文 |
| `~/Downloads/Research_Intelligence_R11/reviews/round2_exact_changes.diff`、`round3_exact_changes.diff` | 逐字修改差异（1924 / 1132 行） |
| `~/Downloads/Research_Intelligence_R11/reviews/round2_rectification_report.md`、`round3_rectification_report.md` | 两轮整改报告 |
| `~/Downloads/Research_Intelligence_R11/ROI_R01_R12_Round3_Rectified.zip` | 第 3 轮交付 ZIP（SHA-256 `bd200f80…`） |
| `~/Downloads/Research_Intelligence_R11/reviews/verify_claims.py` | 便利基线脚本（委托方一侧产出，见 §0 声明与 §8.1） |
| `~/Downloads/Research_Intelligence_R11/reviews/VERIFY_LEDGER.json` | 该脚本在委托方侧的一次运行输出（复核者应自行重跑，不以本文件为据） |

复核会话（裁决可回写至此）：`https://chatgpt.com/c/6b136811-3678-83e9-8470-65ddf28bdb54`

---

## 10. 复核结论**不能**是什么

即使全部检查项无误，以下结论仍**不成立**，复核者不得给出：

- 「ROI 系统已通过验收」
- 「任何门禁（G0.5 / G1 / G2 / G3 / GX / G4）已通过」
- 「D12 P001–P019 等对抗门禁已验证」
- 「24 条候选可报名或奖金可争取」
- 「可用于正式实施交接或生产接入」

本轮复核的**唯一**可交付结论形态是：对「证据记录与工件状态是否自洽、可复算、如实」的独立裁决，以及一份「还缺什么」的清单。
