# 第 4 轮开发者自审 · 证据落盘登记

**登记日期** 2026-12-06 · **登记方** 本开发会话（工件开发者一侧） · **性质** 落盘与复算记录，**不是**独立证据

## 1. 落盘对象

| 项 | 值 |
|---|---|
| 来源 ZIP | `~/Downloads/ROI_Round4_Developer_SelfAudit.zip` |
| ZIP sha256 | `4605c3950aaa5cae02501bb62e38b0dbe8a6ae4d1200dfca7e33eb19d5a8b7f4` |
| 落盘目录 | `reviews/round4_selfaudit/`（37 个文件，解压后原样落盘） |
| 包内 MANIFEST | `round4_selfaudit/MANIFEST.sha256`，36 条登记项 |
| 包内 MANIFEST sha256 | `9bc7dac0a35eba55bf80c088c9362ad5ef709ea588d26ff1e253412ab3f0a6cc` |
| 包内 `SelfAudit.md` sha256 | `57a52beb480a4a59e4e22b8ac2dae3117268bcfbea664dac5d4f19c8b7a303dd` |

## 2. 本次复算（从含该 MANIFEST 的目录内执行）

```
cd reviews/round4_selfaudit && shasum -a 256 -c MANIFEST.sha256
→ 36 项 OK，0 项 FAILED
```

三项对外摘要与自审正文声明**逐一相符**：ZIP `4605c395…`、MANIFEST `9bc7dac0…`、正文 `57a52beb…`。

注：`MANIFEST.sha256` 不自引用（36 条登记项中不含自身），这符合本仓「MANIFEST 不含自身」的一贯做法。

## 3. 与 `reviews/round4_gpt_selfaudit.md` 的关系（**两者不是同一份字节**）

| 文件 | sha256 | 行数 | 性质 |
|---|---|---:|---|
| `reviews/round4_gpt_selfaudit.md` | `7644d36943e44f0952082adc235a5b0e7fc93042481827d5115e4598104ce2f6` | 984 | 会话侧归档全文（含 GenUI 卡片标记、对话往返） |
| `reviews/round4_selfaudit/SelfAudit.md` | `57a52beb480a4a59e4e22b8ac2dae3117268bcfbea664dac5d4f19c8b7a303dd` | 387 | 随证据包交付的纯 Markdown 正文 |

两者叙述一致、数字一致，但**不是同一份文件**。复核者以包内 `SelfAudit.md` + `MANIFEST.sha256` 为准；会话归档件仅作过程留痕，不作证据引用。

## 4. 自审结论的机读复核（本会话独立重数 TSV，不采信正文叙述）

| 项 | 自审正文声明 | 本会话重数（TSV） | 相符 |
|---|---|---|:---:|
| J1 逐条对账 | 70 条：49 MATCH / 5 MISMATCH / 16 UNVERIFIABLE | `J1.tsv` 70 行，verdict 分布 49 / 5 / 16 | ✅ |
| J2 整改对账 | 57 项：53 YES / 4 PARTIAL | `J2.tsv` 57 行，`present_in_round3_bytes` 分布 53 YES / 4 PARTIAL | ✅ |
| J8 退出分支 | R11、R12 各 10 条，共 20 条通过 | `J8.tsv` 20 行；`actual` 全部含 `DEMO-TERMINATED`/`DEMO-EXPIRED`/`DEMO-DECLINED` 终态断言（12 / 6 / 2） | ✅ |

**这只证明「自审包内部自洽且落盘无损」，不证明自审结论为真。** 自审的 16 条 `UNVERIFIABLE` 与 5 条 `MISMATCH` 是**开发者自认的证据缺口**，须由独立复核者重算。

## 5. 本轮自审自行披露的四项问题（开发者自述，须独立复核）

| ID | 自述内容 | 对应机读件 |
|---|---|---|
| DEV-01 | R12 的 25 条历史检查 `raw_artifact` 路径指向整改后 JSON，而登记摘要属原始 JSON | `J1.tsv` / `J1_observations.json` |
| DEV-02 | R10 验收报告仍保留旧模拟批准/应用计划/回执路径的描述，局部措辞未说明该路径已主动撤回 | `J2.tsv` 相应行 |
| DEV-03 | 第二轮 diff 第 1847 行 `-}+` 拼接，导致 1 个差异块不能按原始 diff 严格重放 | `J2_malformed_diff_normalization.json` |
| DEV-04 | 第 3 轮退出分支检查只存汇总结果；执行脚本用直接状态注入 + DOM `.click()`，无逐分支原始观察，非完整用户路径 | `j8_replay.py`、`j8_logs/` |

其中 DEV-03 的机读件给出了 293 字节的归一化记录；DEV-04 的补测件（`j8_logs/ROI-R1{1,2}-R4-EXIT-01..10.json`）是**补测**证据，不追溯修正第 3 轮原文件的形态缺陷。

## 6. 边界声明

- 本登记只做**落盘与一致性复算**，不裁决 J1–J9，不改任何工件，不升任何证据状态。
- 第 4 轮自审的 70 条逐条对账、57 条整改对账、20 条退出分支补测，**全部为开发者自测**；其执行身份与独立复核者字段仍为 `UNKNOWN` / `UNASSIGNED`。
- 70 条历史检查仍无一条具备直接晋级 `VERIFIED_PASS` 的条件（D12：仅凭开发自述不可升）。

## 7. 登记摘要（供清单收录）

本文件的 sha256 **只**登记在 `reviews/REVIEW_MANIFEST.sha256`（该清单不自引用）。
**本文件内不内联自身摘要**——自摘要写进被摘要的文件，按构造即不可验证，且任何后续编辑都会使其失效。

核验方式：`cd reviews && shasum -a 256 -c REVIEW_MANIFEST.sha256`（0 失败）。
