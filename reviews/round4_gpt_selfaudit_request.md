【ROI 评审 · 第 4 轮 · 开发者自审裁决（J1 / J2 / J8）】

第 3 轮回写包已由外部复算通过：ZIP 摘要一致（`bd200f80…`），四个 MANIFEST 66 / 4 / 6 / 20 全 0 失败，原始 R11 包字节未变（`61eb082a…`），第 2/3 轮五条整改在工件里逐条可定位。现由所有者发起第 4 轮，只做一件事：把尚未裁决的问题分派下去。

## 先划边界

你是工件开发者。**你不裁决治理问题，也不裁决独立性问题。** 分派如下：

| 问题 | 裁决人 | 你要做的事 |
|---|---|---|
| J1 70 条 `actual` 是否忠实反映工件 | **你**（自审） | 逐条对账 |
| J2 第 2/3 轮每条整改是否真实落地 | **你**（自审） | 逐条对账 |
| J8 第 3 轮探针证据形态是否达标 | **你**（自审） | 自审并补证据 |
| J4 未关闭项状态是否准确 | 顾问 | 不裁决（你只能提供事实定位） |
| J6 IA-T17 离线降级是否成立 | 顾问 | 不裁决 |
| J3 能否升 VERIFIED_PASS | 独立复核者 + 所有者 | **不裁决** |
| J5 正式实施交接 / Track B 是否解除 HOLD | 独立复核者 + 所有者 | **不裁决** |
| J7 独立性证明 | 独立复核者本人 | **不裁决** |
| J9 便利基线是否被独立复现 | 独立复核者本人 | **不裁决** |

## 硬规矩

1. 你的输出会被归档为**开发者自述**，并原样交给独立复核者。它不是独立证据。
2. **不要为了让表格干净而隐藏问题。** 报出 MISMATCH 或 UNVERIFIABLE，比报出全部 MATCH 对本项目更有价值。若某条 `actual` 与工件实际内容不符，直接说不符，并说明是否需要修、怎么修；不要自行修改工件。
3. 每条断言给 **文件路径 + 行号或可定位摘要 + 你用的命令**。给不出定位的写 `UNVERIFIABLE` 并说明缺什么才能判。
4. 判定只能取 D12 七词表之一：`NOT_RUN / PASS_REPORTED / FAIL_REPORTED / VERIFIED_PASS / VERIFIED_FAIL / INCONCLUSIVE / NOT_APPLICABLE`。

## J1 — 70 条 `actual` 逐条对账

对象：`round3/` 内三份检查记录（R10 24 条、R11 21 条、R12 25 条）。

要求对**全部 70 条**逐条给出对账结果，输出一张可机读表（制表符分隔，首行表头），列为：

```
test_id<TAB>verdict<TAB>evidence_locator<TAB>command_used<TAB>note
```

- `verdict` ∈ `MATCH` / `MISMATCH` / `UNVERIFIABLE`
- `evidence_locator` 必须是能让第三方独立定位的具体位置（文件路径 + 行号 / JSON 路径 / HTML 元素标识 / 命令输出摘要），不接受「已确认」这类描述
- `command_used` 填你实际执行的命令（可多条，用 `;` 分隔）
- `note` 只在 MISMATCH / UNVERIFIABLE 时填，写清差异是什么、是否需修

`MISMATCH` 的判定口径：`actual` 字段所陈述的内容与工件中的实际内容不一致（数字、状态名、对象存在性、行为断言任一不符）。

另外单独回答三点：

- 70 条里 `executor` 均为 UNKNOWN、`exit_status` 均为 UNKNOWN、`WP` 均为「UNKNOWN（原检查未绑定TRS WP）」。这些历史检查**实际是谁、在什么入口、用什么命令执行的**？如果你能追溯，就给出追溯结果；如果当时没有留存，明确写「未留存、不可追溯」——不要编造执行者身份。
- 70 条里 `current_revision_status` 均为 `NOT_RUN`。请说明这与 `status=PASS_REPORTED` 并存时，正确读法是什么（哪一条才是该轮的当前有效结论）。
- 逐条检查 `actual` 里是否存在**超出当时实际观察范围**的断言（例如把"未观察到错误"写成"无错误"，把"特定视图可见"写成"视图已覆盖"）。这类要单独列出。

## J2 — 第 2/3 轮整改逐条对账

对象：`reviews/round2_exact_changes.diff`（1924 行）与 `reviews/round3_exact_changes.diff`（1132 行）所记载的每一条整改。

对每条整改给出：

```
change_id<TAB>file<TAB>claimed_effect<TAB>present_in_round3_bytes<TAB>evidence_locator<TAB>note
```

`claimed_effect` 取整改报告里的原话（短引用）。`present_in_round3_bytes` ∈ `YES` / `NO` / `PARTIAL`。`PARTIAL` 必须说明差在哪。

需要覆盖的整改条目至少包括：奖金头条撤回（Snapshot / Market Evidence / Opportunity Registry / 原型 / 验收报告五处）、三份验收记录的证据状态与 17 字段补齐、三轮裁决落盘、生命周期演练命名与退出分支、R10 检查记录归位、`makeProposal` 的 `required_authorization` / `expiry`、R07 来源声明撤销、IA 口径 28/1 与 P0=19、P1=10、IA-T17 降级条款、R11 原件恢复与回写、TRS rc2 冻结规范字节不变、历史截图字节不变。

同时回答：两份 diff 里是否存在**记录了改动但当前字节里已不存在**的条目？是否存在**当前字节里被改动但两份 diff 都没记录**的条目？后者是最危险的形态（未申报的改动），请务必查。

## J8 — 第 3 轮探针证据形态

`round3/review/round3_local_checks.json` 只有 2 条记录（R11 / R12 各一），内容是 10 条退出分支清单 + `positive_negative: true` + `proposal_hold: true` + `page_errors: []`，**没有逐分支的 pass/fail**，也未记录实际点击序列。

请回答：

1. 这份记录按 D12「每项证据含 test_id、WP、protocol/version、source revision、environment/identity、expected、actual、exit status、原始日志/工件摘要、时间、限制、执行者及独立复核者」的要求，**缺哪些字段**？逐字段列出。
2. 「10 条退出分支清单」是**期望值**还是**实测结果**？如果你记录的是期望值，该文件的 `actual` 性质是什么？
3. 你实际是怎么执行这 10 条分支点击的（命令 / 脚本路径 / 选择器）？把那段可复现的执行代码贴出来。
4. 若按 D12 口径该证据形态不达标，**请补出逐分支的 pass/fail 记录**：每条分支一行，含 test_id、分支对、expected、actual、exit status、原始日志摘要、时间、限制。你现在能否在当前 `round3` 工件上重新执行并产出？若不能，说明卡在哪一步。

## 交付

以上三部分用一张 Markdown 响应给出，J1 与 J2 的表格请**完整 70 行 / 全条目**，不要抽样、不要省略为「其余同理」。表格长是正常的。

最后附一句：**你认为这轮自审里最不能自证的部分是什么**，以及你是否认为现有证据足以让独立复核者给出 `VERIFIED_PASS`（若认为足够，请逐条给出满足 D12 绑定的具体证据）。
