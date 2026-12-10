# ROI 第2轮整改回写报告

裁决：PARTIAL（回写已实施，未获正式关闭）；R12 限定设计原型 APPROVE_WITH_CONDITIONS，正式实施交接及 Track B 实际投入 HOLD。复审点 2026-12-07。未授予执行权限。

## 对等更正
- Q5：原评审稿实际为 FAIL_REPORTED，与 D12 一致；第一轮答复误读。原稿及 D12 均保持原字节，不登记为评审稿修正。
- Q4：4项完全未映射 M04/M05/M09/M15；2项部分映射 M07（K03-02 PASS 子集）/M12（K07-01 到账）。不更改指标字典或创建指标。

## 1. 撤回奖金头条（已回写）
涉及 R12 Snapshot、Market Evidence、Opportunity Registry、内嵌数据、HTML 驾驶舱/地图/趋势、Change and Acceptance。保留逐条原始奖励事实，撤回派生严格资格标记（原 true/false → null，新增 RETRACTED）；不改变原始奖金额。

原文：
```json
"nominal_cash_subset": {"USD": 185000, "CNY": 50000},
"cash_subset_ids": ["O016", "O017", "O018", "O021"]
```
改后：
```json
"nominal_cash_subset": null,
"cash_subset_ids": [],
"cash_subset_status": "RETRACTED"
```
原界面函数：
```js
function r12cash(){return `<div class="fields">${Object.entries(R12S.nominal_cash_subset).map(([c,a])=>field('R12 明确现金奖池 · '+c,Number(a).toLocaleString())).join('')}</div>${notice(E(R12S.cash_subset_scope))}${btn('查看四项组成',r12mk(R12S.cash_subset_ids,'R12现金奖池子集'))}`}
```
改后：
```js
function r12cash(){return notice(E(R12S.cash_subset_scope),true)}
```
改后 scope 原文：已撤销：不是有效现金奖池、不是当前可争取额，无对应 metric_id；“选定样本历史及当前名义公布现金额”定义本身亦未获得 metric_id。
原验收段落及修改后逐字文本见 exact diff。五张旧截图移至 review/historical_R12_previews，字节不变，仅供历史溯源，不能作为当前界面截图。

## 2. 证据状态（部分完成）
R10 23 项 PASS_REPORTED、1 项 INCONCLUSIVE（file:// 被策略阻断）；R12 25 项 PASS_REPORTED（含撤销主张的历史自报，不可用作有效性证明）。每项补齐字段名，缺失事实明确 UNKNOWN；独立复核者 UNASSIGNED，阻断 VERIFIED_PASS。历史报告与改后版本不绑定，当前版本历史检查 NOT_RUN。test_id 是本地证据追踪 ID，不是新 TRS 门禁编号。
R11 原独立 Browser_Checks、验收 MD、原型及原 ZIP 未附；不得根据评审转述制造21条检查。需补原件后回写。R12 旧 MANIFEST 缺失依赖原文：
```
61eb082ab17f1bc1c97bfc03b10c371bd1f185d1c0d2f471578d3d78d21772a9  Research_Intelligence_R11_Review_Package.zip
```
新 R12 MANIFEST 只覆盖当前实际存在的 R12 文件，不宣称缺失依赖已恢复。

## 3. 三轮项目裁决（部分完成）
R10/R12 报告已追加同一正式评审范围、理由、证据、条件和复审点。原文与追加内容见 exact diff；R11 独立报告缺失，裁决适用 R11 但不能宣称已落盘原报告。

## 4. 生命周期（R12 继承实现已改；R11 原件阻断）
原 `state:'DISCOVERED'` → `state:'DEMO-DISCOVERED'`；其余教学状态同样加 DEMO- 前缀。新增 DECLINED（筛查）、EXPIRED（发现/筛查/选择）、TERMINATED（模拟授权至未结项阶段）教学退出分支，终态不得继续。界面明确“非 D07 权威迁移”“不构成 D08 职责分离验证”。这些仍是教学投影，不是 D07 权威状态机；不补造真实授权、评测身份或有效性事件。完整函数前后原文见 exact diff。

## 5. makeProposal（已回写 R10/R12）
原 `status:'PROPOSED',receipt:null` → `status:'HOLD',required_authorization:'UNKNOWN',expiry:'UNKNOWN',receipt:null`。原批准/应用入口增加 UNKNOWN 拒绝条件，当前无授权提案无可执行状态。UI 显示 R08 缺失字段及 UNKNOWN，不宣称已完成 R08；旧模拟批准/应用测试只能作为历史申报。本地代码路径检查不等于实际授权。R11 独立原件缺失。

## 本轮验证边界
Node 语法检查通过；Chromium set_content 隔离本地探针结果见 round2_local_checks.json，网络请求阻断；file:// 首次运行受 ERR_BLOCKED_BY_ADMINISTRATOR 阻断。使用独立页面重新测试后 10 项探针通过、无 pageerror（自测 PASS_REPORTED），包含正负演练、退出分支、奖金撤回及提案阻断。探针不是逐按钮完整回归，不是独立 D12 验收。

## 未关闭与授权阻断
- F07 PARTIAL：RewardScheme/RewardTier 实例化未完成，禁止 award_amount 聚合/期望收益。
- P010 NOT_RUN：未验证首次合法实际执行与重放无重复副作用；拒绝所有无授权动作不能证明幂等。
- P016 NOT_APPLICABLE（禁用真实外部动作的沙盒，评审限定范围）；正式执行 NOT_RUN，需合法授权的合成外部执行与未知结果查询/恢复测试。
- R11 独立工件缺失，需原始包及校验；真实独立评审者 UNASSIGNED，需所有者指派并由独立评审者复核；原始执行日志、时间、身份、WP、版本绑定需原执行者提交，不能靠占位完成。
- WP07/Track B 无正式授权；真实外部动作、实际参赛、生产接入、费用承诺均 HOLD。真实授权及有效期需权利人通过授权入口签发，本轮不授予。
- Q4 映射缺口、A2–A4、F07 与 R08 完整契约、D12 专项覆盖仍未关闭；本轮不扩展设计或功能。

## 文件变更及校验
以下各文件前后 SHA-256；完整逐字前后（包括 JSON 全部字段与 HTML 原始行）在 `review/round2_exact_changes.diff`，可对照原包核验。

|文件|原 SHA-256|新 SHA-256|
|---|---|---|
|ROI_R12_package/ROI_R12_Browser_Checks.json|`cb33761e48b37922cc5c6165d58719df083400ca1606bce7e70960af3abd668c`|`dfb0da1c26ebc72deb19bf3ee6eb1f24770d44bf73d1eb491a801ad5b351b829`|
|ROI_R12_package/ROI_R12_Change_and_Acceptance.md|`349cce666b37bf73193b29d8cbd8608f1bb9749d548296d6c934deee12e031a1`|`dda9441d926371ac36e2f1c4545f426e9fa2c05dacf72f32b8f4b7bb02bf2281`|
|ROI_R12_package/ROI_R12_MANIFEST.sha256|`7a9a940a70416125240656036162ca1075e7bf3a68c6be58673242435be8125a`|`2f17b2ea6beaa88394a58e1ea4872a96584259e257967981a5d79fa98d0d3b9d`|
|ROI_R12_package/ROI_R12_Market_Evidence.json|`175c879402b35317100f1ff1a00ef122fea60bb62fdfc7fe6be1d25171b476e1`|`f5e42ab95ca62b854e96ffeb529785eda3b9f4fd55e0b278701cb419b8a974b3`|
|ROI_R12_package/ROI_R12_Opportunity_Registry.json|`f02472fce565d034d33172f3d3b6a371a7309306ad3f7c7ef809dc7582cff1a6`|`74febaa0b5fe9ecd7c6751088d8fce0eeff14e4dd3417dc14ee8cf87ef809fb7`|
|ROI_R12_package/ROI_R12_Snapshot.json|`47728887774adf1d699ce826245e2db9718e05f9d1e2d088c64991197e2d47f7`|`90705a257dc97b33d7cb85b2bc0381b1c5416ce98894d161f923fd85eb380410`|
|ROI_R12_package/Research_Intelligence_R12_Prototype.html|`51a5e59382b4c2dbed381669a8111670699761b1fc9e0bd16b07aa3169545678`|`d23386071feaa5479d00a787e0fc75fe5d28124f4e4660872180697bfd7a202a`|
|ROI_design_docs/ROI_R10_Browser_Checks.json|`740ed551d64ae8a70c890abba37b8474d9ef7ae5db128d96a4fd94ca6c6f488e`|`53092170d8848dc99598a94a9eddee106e4dd50e19b74f02338c5fe6ab91323b`|
|ROI_design_docs/ROI_R10_Change_and_Acceptance.md|`2a825f9cbe26bd0f4e1f15a36d57f7b9a44d0d7aabe8869f8febd8d9f3cd6262`|`a1aec950ab6d330e6bf8cf563d44ddc8b2488bbfff5cac3bce6d6e90a6f983c5`|
|ROI_design_docs/Research_Intelligence_R10_Prototype.html|`43ce974d9422e9a2f63b7e3b41287a7b9543e9885e52bbe36f4fdb95a8ad9ab3`|`66122dffc623e2570bfe8bab0afd5110a2a0eb1902c7c5b4cbfba619de1a1557`|

新 R12 MANIFEST SHA-256：`2f17b2ea6beaa88394a58e1ea4872a96584259e257967981a5d79fa98d0d3b9d`。

整包 MANIFEST.sha256 覆盖报告、差异、保留的历史文件及所有实际文件，排除自身；其 SHA-256 另在交付回复中给出，避免自引用。TRS 冻结文件未修改。
