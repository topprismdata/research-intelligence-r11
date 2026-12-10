# G-B 哈希/清单层 · 第二遍复算记录（委托方一侧）

**日期** 2026-12-06 · **执行** 本开发会话派出的只读复算代理（`reviewer` 型，独立上下文、只读工具）
**性质** **委托方一侧**的第二遍机械复算 —— **不是独立复核证据**。独立复核者仍须自行重跑（v1.1 §4 G-D6）。

## 1. 结论

| # | 项 | 结果 | 判定 |
|---|---|---|---|
| 1 | `round3/ROI_R11_package/ROI_R11_MANIFEST.sha256` | 4 项，4 OK，0 FAILED，不自引用 | MATCH |
| 2 | `round3/ROI_R12_package/ROI_R12_MANIFEST.sha256` | 6 项，6 OK，0 FAILED，不自引用 | MATCH |
| 3 | `round3/TRS_v0.9.0-rc2/MANIFEST.sha256` | 20 项，20 OK，0 FAILED，不自引用 | MATCH |
| 4 | `round3/MANIFEST.sha256` | 66 项，66 OK，0 FAILED，登记了 3 个子清单，不自引用 | MATCH |
| 5 | 三个轮次 ZIP | 摘要与参考值逐一相符 | MATCH ×3 |
| 6 | round4 自审包（清单 36 项 + 3 个摘要：ZIP / `MANIFEST.sha256` / `SelfAudit.md`） | 36/36 OK，3 个摘要全部相符 | MATCH ×3 |
| 7 | 探针绑定 R11 / R12 | 两个 `artifact_sha256` 与原型实际摘要相符 | MATCH ×2 |

合计：**MISMATCH 0，MISSING 0，FAILED 清单行 0**。

## 2. 逐项摘要

| 对象 | 实算 sha256 | 参考值 | 判定 |
|---|---|---|:---:|
| `Research_Intelligence_R11_Review_Package.zip` | `61eb082ab17f1bc1c97bfc03b10c371bd1f185d1c0d2f471578d3d78d21772a9` | 同 | MATCH |
| `ROI_R01_R12_Round2_Rectified.zip` | `2446fb6c9c954194a18b731fd16ad586a25a063c0d580041682f2dcbc0eb6e5e` | 同 | MATCH |
| `ROI_R01_R12_Round3_Rectified.zip` | `bd200f80f8ebd2faba55d095d331d51fbb7174f68f84f21f92174a721853b3fe` | 同 | MATCH |
| `ROI_Round4_Developer_SelfAudit.zip` | `4605c3950aaa5cae02501bb62e38b0dbe8a6ae4d1200dfca7e33eb19d5a8b7f4` | 同 | MATCH |
| `round4_selfaudit/MANIFEST.sha256` | `9bc7dac0a35eba55bf80c088c9362ad5ef709ea588d26ff1e253412ab3f0a6cc` | 同 | MATCH |
| `round4_selfaudit/SelfAudit.md` | `57a52beb480a4a59e4e22b8ac2dae3117268bcfbea664dac5d4f19c8b7a303dd` | 同 | MATCH |
| `ROI_R11_package/ROI_R11_MANIFEST.sha256` | `826582c7c041f0c4d1851eb85894aa6fe1371b8a02f5f0d5b4a0e0b3f2553f55` | 与 `round3/MANIFEST.sha256` L4 登记值一致 | MATCH |
| `ROI_R12_package/ROI_R12_MANIFEST.sha256` | `cc723aff18703e6208d24253c3fc7c66149fd64ba417e6dbe38cc36d985f6093` | 与 `round3/MANIFEST.sha256` L8 一致 | MATCH |
| `TRS_v0.9.0-rc2/MANIFEST.sha256` | `4916fc9a0343effe99d8acf44105b9ec2135f1ae3ae07d5a439e3c5211f7ea62` | 与 `round3/MANIFEST.sha256` L49 一致 | MATCH |
| `round3/MANIFEST.sha256` | `731e2c53f2631d8b702c2032a848f43283ff74b8b0486ab0242e46226d8d4762` | 与第 3 轮 ZIP 内成员摘要一致 | MATCH |

### 探针绑定（B8）

| 探针 | `round3/review/round3_local_checks.json` 内 `artifact_sha256` | 原型文件实算 | 判定 |
|---|---|---|:---:|
| R11（JSON L4） | `ed84e92cf4fb3d41626618bc302d211b48f405daa23e865e9c4d4b3934b3eaa6` | 同 | MATCH |
| R12（JSON L62） | `3b2857dea18cb1ff549d92d9c4ce5f046b5f611ea41f1de57198aa5882141ac4` | 同 | MATCH |

## 3. 额外的 ZIP↔目录逐成员绑定（超出指派范围，附记）

复算代理额外做了一项未指派的检查——把 ZIP 内每个成员 `unzip -p` 出来单独算摘要，与清单值比对：

| ZIP | 清单项 | OK | BAD | 清单外成员 |
|---|---:|---:|---:|---|
| `ROI_Round4_Developer_SelfAudit.zip`（37 成员） | 36 | 36 | 0 | 仅 `MANIFEST.sha256` |
| `ROI_R01_R12_Round3_Rectified.zip`（67 成员） | 66 | 66 | 0 | 仅 `MANIFEST.sha256` |

即：两个 ZIP 与其目录**逐成员字节一致**，不只是清单自洽。

## 4. 复算过程中的一处自查（诚实记录）

该代理第一版 ZIP↔目录比对脚本打印了 30 / 52 条假 `DIFF`。原因是**它自己的后缀匹配器有 bug**
（`caution: filename not matched`），不是工件问题；修正后为 0 差异。此处如实登记，
因为它正是「同一份输出在修正前后结论相反」的例子——只看第一次输出就会得出错误的工件不一致结论。

## 5. 这份记录**不**证明什么

- 哈希一致 **只**证明字节一致性，**不**证明历史检查真的被这样执行过，也不证明结论正确。
- 本记录由委托方一侧产出，**不得**被转述为独立复核结论（v1.1 §4 G-D6、§7 第 3 条）。
- 70 条历史检查的 `executor` / `exit_status` / `WP` 仍为 `UNKNOWN` / `UNKNOWN` / `UNKNOWN`，
  `independent_reviewer` 仍 `UNASSIGNED`；**本轮仍无一条具备直接升 `VERIFIED_PASS` 的条件**。

## 6. 附：本轮另算的、无参考值的摘要（备独立复核者对照）

| 对象 | sha256 |
|---|---|
| `round3/MANIFEST.sha256` | `731e2c53f2631d8b702c2032a848f43283ff74b8b0486ab0242e46226d8d4762` |
| `round3/review/round3_local_checks.json` | `98a80739f3ffa68b7603e429b1807753d6ddc8822bbd38859a7be51a0cc88111` |
| `ROI_design_docs/Research_Intelligence_R10_Prototype.html` | `66122dffc623e2570bfe8bab0afd5110a2a0eb1902c7c5b4cbfba619de1a1557` |

未算（不在指派路径内）：父目录的 `r10_pkg/`、`r11_pkg/`、`r12_pkg/`、`round2/`、`trs_docs/`、
`design_a*` 各轮目录、`ROI_R01_R12_Review_Evidence.zip`。
