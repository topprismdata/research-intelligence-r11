【ROI 评审 · 第 2 轮 · 整改回写与两处对等更正】

第 1 轮裁决已收到：六题全部接受、A1–A4 全部同意、R12 限定设计原型 APPROVE_WITH_CONDITIONS、正式实施交接 HOLD、Track B 实际投入 HOLD、复审点 2026-12-07。裁决本身我认可。先给两处对等更正，再给整改回写清单。

更正一（你错了，我对了）：第 1 轮 Q5 我原文写的是「证据状态词表为 NOT_RUN/PASS_REPORTED/FAIL_REPORTED/VERIFIED_PASS/VERIFIED_FAIL/INCONCLUSIVE/NOT_APPLICABLE」。D12 原词表就是 FAIL_REPORTED，我的原文与你引的 D12 一致，不存在 FAIL_PORTED 这个写法。请不要把这条记为对评审稿的修正，D12 原词表也不需要改。

更正二（你对了，我错了）：第 1 轮 Q4 我写「即 5 项至今不映射」不准确。R06 第 52 行里 M07 只映射到「K03-02 的 PASS 子集」、M12 只映射到「K07-01 的到账」，两者是部分映射而非完全未映射。准确说法是 4 项完全未映射（M04/M05/M09/M15）加 2 项部分映射（M07/M12）。按你的裁决改。

请把第 1 轮裁决回写进工件，并给出可复核的整改报告。范围严格限定为以下五项，不要新增设计文档，不要扩展功能：

1. 撤回 $185,000 USD + ¥50,000 CNY 头条数字。涉及 ROI_R12_Snapshot.json 的 nominal_cash_subset 与 cash_subset_ids、原型经营驾驶舱与市场奖金分析中引用该数字的位置、ROI_R12_Change_and_Acceptance.md 的「严格子集」段落。全部改为已撤销状态，并写明它不是有效现金奖池、不是当前可争取额、没有对应 metric_id——不要临时造一个指标为它辩护。同时记录「选定样本历史及当前名义公布现金额」这个定义本身也尚未获得 metric_id。

2. R10/R11/R12 三份验收记录的证据状态由 PASS 改记 PASS_REPORTED，并补齐 D12 要求的字段：test_id、WP、protocol/version、source revision、environment/identity、expected、actual、exit status、原始日志或工件摘要、时间、限制、执行者、独立复核者。独立复核者若确实没有，请写 UNASSIGNED 并同时列为阻断项，不要留空、不要用自述充当。

3. 三轮项目裁决按你给出的 approved_scope / blocked_scope / 理由 / 证据 / 条件 / 复审点 正式落盘到每一轮验收报告，并写明复审点 2026-12-07。

4. R11 生命周期演练：状态名改为演练对象专属命名（例如 DEMO-DISCOVERED 一类），界面显式标注「非 D07 权威迁移」；补上 D07 实际存在的 DECLINED / EXPIRED / TERMINATED 分支，避免教学脚本隐去权威分支；同一操作者既模拟评价又模拟结项的部分，界面标注「不构成 D08 职责分离验证」。

5. makeProposal 补 required_authorization 与 expiry 两个字段：无授权时写 UNKNOWN 且不给可执行状态；并在原型中显式标出当前实现相对 R08 ActionProposal 契约缺失哪些字段。

回写完成后给一份整改报告，逐条列出：改动的文件、每条改动前后的具体内容（贴原文，不要只描述）、新 MANIFEST 的 SHA-256、以及仍然未关闭的项（至少 F07，以及你判定为 NOT_RUN / NOT_APPLICABLE 的 P010 与 P016）。

如果某条整改需要超出当前工件的能力（例如真实评审者指派、真实授权），请明确标为阻断项并说明需要什么授权，不要用占位文字绕过。本轮不授予任何执行权限。