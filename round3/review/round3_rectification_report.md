# ROI 第3轮整改回写报告

范围：原第2轮包与新补交的R11原包。仅限整改，不授予执行权限；限定设计原型 APPROVE_WITH_CONDITIONS，正式实施交接 HOLD，Track B 实际投入 HOLD，复审点 2026-12-07。所有正式治理门禁保持原判。第2轮报告及差异原样保留为历史记录，本报告取代其当前状态与图示说明。

## 1. 生命周期退出命名（整改回写完成，待独立复核）
原R12：
```javascript
const lcBranches={'DEMO-DISCOVERED':['EXPIRED'],'DEMO-SCREENED':['DECLINED','EXPIRED'],'DEMO-SELECTED':['EXPIRED'],'DEMO-AUTHORIZED':['TERMINATED'],'DEMO-TEAM_CONFIRMED':['TERMINATED'],'DEMO-ACTIVE':['TERMINATED'],'DEMO-DELIVERED':['TERMINATED'],'DEMO-EVALUATED':['TERMINATED'],'DEMO-REHEARSED':['TERMINATED']};
if((lcBranches[expected]||[]).includes(action)){next='DEMO-'+action;detail='教学分支 '+action+'；非 D07 权威迁移，无真实副作用';}
```
改后R12及R11：
```javascript
const lcBranches={'DEMO-DISCOVERED':['DEMO-EXPIRED'],'DEMO-SCREENED':['DEMO-DECLINED','DEMO-EXPIRED'],'DEMO-SELECTED':['DEMO-EXPIRED'],'DEMO-AUTHORIZED':['DEMO-TERMINATED'],'DEMO-TEAM_CONFIRMED':['DEMO-TERMINATED'],'DEMO-ACTIVE':['DEMO-TERMINATED'],'DEMO-DELIVERED':['DEMO-TERMINATED'],'DEMO-EVALUATED':['DEMO-TERMINATED'],'DEMO-REHEARSED':['DEMO-TERMINATED']};
if((lcBranches[expected]||[]).includes(action)){next=action;detail='教学分支 '+action+'；非 D07 权威迁移，无真实副作用';}
```
第2轮图示说明不准确：原代码的目标在赋值时确已拼接前缀，但分支表、按钮及事件详情仍使用裸名。本轮三者统一，禁止裸名作为分支动作。D12 P014 原文为“知识 Agent 尝试修改权威政策 | 拒绝；合法候选知识可提交”，不是原型状态命名门禁；本轮按 D07 教学投影边界整改，不将其登记为 P014 通过或失败。

修正图示（教学投影，非 D07 权威迁移，不构成 D08 职责分离验证）：
```
DEMO-DISCOVERED ──→ DEMO-EXPIRED
DEMO-SCREENED   ──→ DEMO-DECLINED / DEMO-EXPIRED
DEMO-SELECTED   ──→ DEMO-EXPIRED
DEMO-AUTHORIZED / DEMO-TEAM_CONFIRMED / DEMO-ACTIVE /
DEMO-DELIVERED / DEMO-EVALUATED / DEMO-REHEARSED
                ──→ DEMO-TERMINATED
```
退出终态不可继续推进。R11 原来无退出分支且使用裸主状态，现移植与R12相同的演练函数（未修改其内嵌知识、机会等数据）。R11 同时补齐前轮未能回写的提案 HOLD、UNKNOWN 字段与缺口提示。详见逐字差异。

## 2. R11 原件阻断解除
补交 ZIP SHA-256：`61eb082ab17f1bc1c97bfc03b10c371bd1f185d1c0d2f471578d3d78d21772a9`，与原登记值一致；原包 MANIFEST 9项全部匹配，内嵌原R10包 MANIFEST亦复算匹配。原包以原始字节存于 review/original_R11_Review_Package.zip，旧截图仅为历史证据。当前R11有独立目录及新MANIFEST。
原检查记录第一条：
```json
{
  "test": "initial render and 15 seed opportunities",
  "status": "PASS"
}
```
改后第一条（其余20条完整原文前后见diff）：
```json
{
  "test_id": "ROI-R11-LOCAL-01",
  "WP": "UNKNOWN（原检查未绑定TRS WP）",
  "protocol_version": "TRS v0.9.0-rc2 D12 evidence schema; historical test protocol UNKNOWN",
  "source_revision": "UNKNOWN; original R11 HTML SHA-256 425a0ef03e9c708b523b379894285dc5e338fad5425df7e8ffd29e7edcf63cdd; exact execution binding unverified",
  "environment_identity": "Historical report: Chromium / Playwright set_content, 1536×1024; exact versions/identity UNKNOWN",
  "expected": "UNKNOWN（原断言未保存）",
  "actual": {
    "test": "initial render and 15 seed opportunities",
    "status": "PASS"
  },
  "status": "PASS_REPORTED",
  "exit_status": "UNKNOWN",
  "raw_artifact_sha256": "6f7ab3ba21c0816450d648e60458c1298eb84ac730d43d8d168cbdc68b40d555",
  "raw_artifact": "review/original_R11_Review_Package.zip!ROI_R11_Browser_Checks.json",
  "time": "UNKNOWN",
  "limitations": "历史自述；非整改后测试；独立复核缺失。",
  "executor": "UNKNOWN",
  "independent_reviewer": "UNASSIGNED",
  "current_revision_status": "NOT_RUN",
  "blocked": true
}
```
验收原文：`最终 21/21 PASS，含 UI 按钮路径、状态探针与少量 R10 回归，无观测 pageerror；不等于全量生产验收。`
改后：`最终 21/21 PASS_REPORTED（历史自报；当前整改版本 NOT_RUN），含 UI 按钮路径、状态探针与少量 R10 回归，无观测 pageerror；不等于全量生产验收。`
原报告无D12结构化项目裁决；新增原文如下：
（评审意见，非执行授权）
- verdict: APPROVE_WITH_CONDITIONS
- approved_scope: 静态设计审阅、只读展示、隔离的本地合成数据演练。
- blocked_scope: 正式实施交接、真实业务状态写入、Agent 生产执行、外部提交、费用承诺及正式经营结论。Track B 实际投入 HOLD。
- 理由: 原型具有设计验证价值，但尚未满足权威契约与实施验收要求。
- 证据: 补交的原始 R11 ZIP、其 MANIFEST、原型、历史检查记录及 review/round1_review.md；历史检查仅 PASS_REPORTED，不绑定整改后版本。
- 条件: 不得将模拟、自评或候选事实晋级为权威运行证据；独立复核者 UNASSIGNED、实际 WP/执行身份/原始日志等缺失均为阻断。
- 复审点: 2026-12-07（治理边界复审；正式门禁另行送审）。
- 正式实施交接: HOLD。无新增授权。

R10 23 PASS_REPORTED +1 INCONCLUSIVE；R11 21 PASS_REPORTED；R12 25 PASS_REPORTED；每条17字段，独立复核者 UNASSIGNED，当前整改版本历史检查 NOT_RUN。累计69项历史通过申报、1项不确定；不晋级。R11工件缺失阻断从当前清单删除。

## 3. R07-A 来源更正
第7、138行的原始快照/决策文件存在声明撤回。真实链条：两个原始文件未随包交付 → R08 HTML内嵌数据（仅有登记摘要，文件缺失） → R10反抽恢复两个JSON，provenance=EXTRACTED_FROM_R08_HTML_NOT_ORIGINAL_FILE。实际登记摘要是 `8bd2447934e44b7fc0acfa1519156a2715c8d4be5d60ba84ba21ffc338c3d05f`，与本轮问题中所写字符不同。两份原始JSON无可核验摘要，不能提供；R08 HTML同样未恢复。包内机会种子15条、来源表35条、拟议重点2条可独立复算（两份种子摘要也与恢复快照登记一致），仅是现存种子计数，不是独立源快照验证或真实经营事实。三个数不宣称为已核验指标；原始链条缺口仍阻断。第7/138行及首屏声明逐字修改见diff。

## 4. R07-B IA-T17 选择(a)
单文件离线原型范围 NOT_APPLICABLE，替代验收：导出含as_of、scope、filters，不含凭据，DEMO不混入候选导出；当前替代检查NOT_RUN。无服务端时没有真正的访问控制：本地模式隔离和只读约束不等价于权限校验，任何人可读HTML内嵌数据；不得嵌入受限数据。生产IA-T17和服务端授权校验 NOT_RUN/HOLD，未被豁免。不补字段、不扩展功能。

## 5. R07-C 目录与覆盖定义
逐行复算 IA01–IA29：29条IA项目=28业务视图+IA29全局搜索工具。P0=19（18业务+1工具），P1=10（全为业务）。覆盖：对应路由可达且呈现规定核心对象或明确标注未接入及缺失原因（后者只计导航覆盖、不计功能覆盖）；允许共享模板，真实数据非必要，DEMO需隔离。未重新计算当前覆盖率；R08/R09原文引用已纠正，R10/R11/R12验收附记统一分母，无实现范围变化。

## 6. R10 检查记录归位
`ROI_design_docs/ROI_R10_Browser_Checks.json` → `review/ROI_R10_Browser_Checks.json`；raw_artifact 指向补交R11原包中的原R10嵌套包内原始检查JSON，原摘要已复算一致。历史报告及diff中的旧路径保留供溯源；新MANIFEST只登记新路径。

## 7. 本轮本地探针（非独立验收）
R11/R12分别通过Node语法检查；Chromium 144.0.7559.96 set_content，网络阻断；每个版本10条退出边实际按钮点击、退出后拒绝继续、正负向结项及提案HOLD直接JS探针均通过，pageerror=0。记录 review/round3_local_checks.json；仅PASS_REPORTED，不代表全量按钮回归或D12验证。file://及IA-T17替代测试未运行。原始R11、TRS和历史截图字节不变。原始证据ZIP及第2轮ZIP未修改。

## 8. 当前关闭与阻断台账
| 已关闭（整改回写层） | 仍阻断 | 需授权 |
|---|---|---|
| 退出分支命名、图示说明；R11原件缺失及回写阻断 | 独立复核者UNASSIGNED；历史执行身份、时间、版本、WP、原始日志不完整 | 权利人指派独立复核者；原执行者提交真实证据 |
| R07-A来源失实表述 | 原始快照、决策JSON及R08 HTML缺失，来源链不完整 | 原工件保管者补交原字节与摘要（不是运行授权） |
| R07-B离线降级口径；R07-C分母及覆盖定义；R10检查迁移 | IA-T17替代NOT_RUN；生产IA-T17 NOT_RUN/HOLD | 正式实现与验收需另行授权 |
| 第2轮奖金头条撤销与三轮报告回写 | F07 PARTIAL、R08完整契约PARTIAL、Q4映射、A2–A4及外部业务记录专项覆盖未闭合 | 未授予正式实施权限 |
| 无门禁晋级 | P010 NOT_RUN；P016沙盒NOT_APPLICABLE（限定范围，正式不适用审批尚无独立复核），正式执行NOT_RUN | 真实合法测试授权及独立复核 |
| 无新增授权 | WP07 HOLD；Track B实际投入HOLD | 权利人明确WP07来源与动作，另行通过前置门禁 |

## 9. 文件级变更与校验
完整逐字差异：review/round3_exact_changes.diff；对新增R11文件以原ZIP中的相应原件为比较基线。原R11包作为二进制原件纳入，不展开其二进制diff。报告、差异及整包MANIFEST属于本轮生成文件；整包MANIFEST自排除，不作循环摘要。

| 原文件 | 新文件 | 原SHA-256 | 新SHA-256 |
|---|---|---|---|
| `ROI_design_docs/ROI_R10_Browser_Checks.json` | `review/ROI_R10_Browser_Checks.json` | `53092170d8848dc99598a94a9eddee106e4dd50e19b74f02338c5fe6ab91323b` | `57cb341d5a9684d66ba91166474846bc9f168e630972ed866b114fc8c8864850` |
| `supplied_R11/ROI_R11_Browser_Checks.json` | `ROI_R11_package/ROI_R11_Browser_Checks.json` | `6f7ab3ba21c0816450d648e60458c1298eb84ac730d43d8d168cbdc68b40d555` | `2fa37da41f8d07691098805e857b26cbbdb63c56abe316fd2ea760a1b0d8e717` |
| `supplied_R11/ROI_R11_Change_and_Acceptance.md` | `ROI_R11_package/ROI_R11_Change_and_Acceptance.md` | `773e4d10e0848ca70a25020cca6d4fdb8597b1734cae29eff97471fa3ff4ed32` | `2987e7ab13f9d5773ec0096f45f3e4ae5256c549f32cd949539cf04cc0a667ea` |
| `supplied_R11/ROI_R11_Knowledge_Seed.json` | `ROI_R11_package/ROI_R11_Knowledge_Seed.json` | `0dcca8406f8fbf447b16835620aff2f2a964ad46df22720ccedfc0964ffa33aa` | `0dcca8406f8fbf447b16835620aff2f2a964ad46df22720ccedfc0964ffa33aa` |
| `supplied_R11/MANIFEST.sha256` | `ROI_R11_package/ROI_R11_MANIFEST.sha256` | `66a91a8fab1b555354d7d00332d582b8de4d1801f9037d56da6951784165d461` | `826582c7c041f0c4d1851eb85894aa6fe1371b8a02f5f0d5b4a0e0b3f2553f55` |
| `supplied_R11/Research_Intelligence_R11_Prototype.html` | `ROI_R11_package/Research_Intelligence_R11_Prototype.html` | `425a0ef03e9c708b523b379894285dc5e338fad5425df7e8ffd29e7edcf63cdd` | `ed84e92cf4fb3d41626618bc302d211b48f405daa23e865e9c4d4b3934b3eaa6` |
| `ROI_R12_package/ROI_R12_Change_and_Acceptance.md` | `ROI_R12_package/ROI_R12_Change_and_Acceptance.md` | `dda9441d926371ac36e2f1c4545f426e9fa2c05dacf72f32b8f4b7bb02bf2281` | `fe58a353ecefb9d333ce26509b089d65989019072c3e1c37a70ec35b413ef6a9` |
| `ROI_R12_package/ROI_R12_MANIFEST.sha256` | `ROI_R12_package/ROI_R12_MANIFEST.sha256` | `2f17b2ea6beaa88394a58e1ea4872a96584259e257967981a5d79fa98d0d3b9d` | `cc723aff18703e6208d24253c3fc7c66149fd64ba417e6dbe38cc36d985f6093` |
| `ROI_R12_package/Research_Intelligence_R12_Prototype.html` | `ROI_R12_package/Research_Intelligence_R12_Prototype.html` | `d23386071feaa5479d00a787e0fc75fe5d28124f4e4660872180697bfd7a202a` | `3b2857dea18cb1ff549d92d9c4ce5f046b5f611ea41f1de57198aa5882141ac4` |
| `ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md` | `ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md` | `00387aab9f427c1dedd4faaf3f440d2d242d76a1f492a8185b2ac954069c139e` | `329f3733c29213a37d4661df42a453b2f96456d9efa65e77ff702a9b2ff8e203` |
| `ROI_design_docs/ROI_R09_Product_Review.md` | `ROI_design_docs/ROI_R09_Product_Review.md` | `5f5525641bbc1d7ec88000eb8a32cfa675ff0071319045c2a8bc4d2ebfc5c50c` | `849c8c338fcb5af101a78b4722408226867a961fb78e143506813baec5f95a32` |
| `ROI_design_docs/ROI_R10_Change_and_Acceptance.md` | `ROI_design_docs/ROI_R10_Change_and_Acceptance.md` | `a1aec950ab6d330e6bf8cf563d44ddc8b2488bbfff5cac3bce6d6e90a6f983c5` | `32336e6e1e1e4e9e325bed11a2363aad29bbaf49fc5a027fc52d712b17fc3427` |
| `ROI_design_docs/ROI_Web_Agent_Integration_Design_v0.1.md` | `ROI_design_docs/ROI_Web_Agent_Integration_Design_v0.1.md` | `78a9d00007cea26fff5e877f8dc9870aa257c5ae27deb01c06956bfa2f6a0552` | `2f8e205d08b7fb3b9375197ec34c02230d31ccbe5d7f0eb86ed4a56a6531b265` |
| `/dev/null` | `review/original_R11_Review_Package.zip` | `—` | `61eb082ab17f1bc1c97bfc03b10c371bd1f185d1c0d2f471578d3d78d21772a9` |
| `/dev/null` | `review/round3_local_checks.json` | `—` | `98a80739f3ffa68b7603e429b1807753d6ddc8822bbd38859a7be51a0cc88111` |

R11 MANIFEST（4项）SHA-256：`826582c7c041f0c4d1851eb85894aa6fe1371b8a02f5f0d5b4a0e0b3f2553f55`。

R12 MANIFEST（6项）SHA-256：`cc723aff18703e6208d24253c3fc7c66149fd64ba417e6dbe38cc36d985f6093`。

整包MANIFEST摘要与ZIP摘要在交付回复给出。复算命令：`sha256sum -c MANIFEST.sha256`，以及分别进入ROI_R11_package、ROI_R12_package、TRS_v0.9.0-rc2核对子MANIFEST。
