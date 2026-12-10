# TopPrism · 科研经营工作台（Research Intelligence）· R11 / R12 线

> **性质：自用系统 + 可复算工件链。**
> 这不是「通过了门禁的系统」的宣称材料，是「能跑的系统 + 逐项可复算的证据状态」的公开留档。
> 本 README 的口径与 `delivery_selfuse_2026-12-07/README.md` 一致；两处若有冲突，以 §1 的可复算口径为准。

---

## 1. 证据状态口径（逐项可复算）

| 口径 | 数值 | 复算方式 |
|---|---|---|
| 历史检查总数 | **70** | `round3/**/ROI_R*_Browser_Checks.json` |
| 其中 `PASS_REPORTED` | **69** | 同上逐条统计 |
| 其中 `INCONCLUSIVE` | **1** | 同上 |
| 其中 **`VERIFIED_PASS`** | **0** | 同上 |
| `independent_reviewer = UNASSIGNED` | **70 / 70** | 同上逐条统计 |
| TRS 门禁通过数 | **0 / 7** | D11 L25–L31（6 级阶梯 G0→G4 + 另列的 GX） |
| 未关闭事项 | **18** | `reviews/OPEN_ITEMS_ATOMIC_v1.3.md` §1 |

**`PASS_REPORTED` ≠ `VERIFIED_PASS`**：前者是「开发侧自己跑过并记录为通过」，后者是「独立方重跑、绑定了具体运行入口/版本/配置后确认通过」。历史 70 条全部停在 `PASS_REPORTED` —— 因为原始执行身份与原始日志已不可得（OI-02 不可追补），**本仓不造证**。

### 本仓明确不承诺

1. 不承诺任何门禁通过，也不宣称等价于门禁通过。
2. 不把 70 条历史检查说成「已验证通过」。
3. 不承诺原型通过生产级回归测试 —— 浏览器检查是 `set_content` 局部检查。
4. **不含任何独立第三方结论** —— 全部内容由开发会话一侧产出。

---

## 2. 目录结构

| 路径 | 是什么 |
|---|---|
| `design_a{6..19}_review/` | **Design A 线迭代轮次**。每轮自带 manifest、闸门脚本、三相位检查、盲评包 |
| `design_a18_review/` | **上一冻结态**（A18，2026-12-10 被 A19 取代）。仍在根 registry 中完整登记（链内 6 条） |
| `design_a19_review/` | **当前冻结态**（A19）。已登记进根 registry（链内 6 条）；盲评轮已闭合（3 席 27 条子主张、六桶穷尽），候选特有缺陷 **0** |
| `reviews/` | 治理台账：所有者裁决、勘误层、评审账本、WP 审计 |
| `delivery_selfuse_2026-12-07/` | 自用交付包（冻结 UI + 数据 + README + 公开未关闭清单） |
| `r11_pkg/` `r12_pkg/` `round2/` `round3/` | R11/R12 功能线交付包与整改轮 |
| `tools/` | 重建与校验脚本（manifest / zip / registry 可复算） |
| 根 `*.zip` `ROI_R12_Design_A_Freeze_Registry.sha256` | 冻结包与根冻结 registry |

---

## 3. 怎么校验（不依赖本 README，直接跑）

```bash
# 根冻结 registry（23 条）+ 五个包的 manifest 逐条校验
python3 tools/rebuild_freeze_a19.py --check

# A19 冻结包清单
cd design_a19_review && python3 make_manifest_a19.py --check

# 晋级复验（只读）：成员集 + 五份 manifest + 两个 zip 自洽 + 7 项还原证明
python3 tools/verify_promotion_a19.py
```

`tools/rebuild_freeze_a19.py` 是**幂等**的：不加参数会重建并在摘要漂移时拒绝，只有在显式 `--check` 时做纯校验。截断检测在 `--check` 路径上（比对 registry 成员集），不能只看 `-c` 或只看重建退出码。

**根 registry 的唯一写入方是 `tools/rebuild_freeze_a19.py`**。`tools/rebuild_freeze.py`（A15 链）与 `tools/rebuild_freeze_a18.py`（A18 链）已降级为**链级**重建入口：它们只更新自己那几条登记项，**不会抹掉别的链**（此前两者都是覆盖式写入，跑一次就能把 registry 从 23 条砍回 6 条且退出码仍为 0）。

---

## 4. Design A 线冻结链

根 registry `ROI_R12_Design_A_Freeze_Registry.sha256` 登记 A15 / A16 / A17 / A18 / A19 的 manifest、zip 与关键 HTML（**五链并集 23 条**）。**A19 是当前冻结态**（2026-12-10 所有者裁决，替换 A18）；A18 退位，但它的 6 条登记项**一条不少**地留在 registry 里，候选字节未变。晋级与登记由所有者裁决，不由构建脚本自行决定。

---

## 5. 已知边界（随包公开，不藏）

- **OI-01**（独立复核者指派）不再追（2026-12-07 决定：项目自用，不买这一层）。
- **OI-15 / OI-18** 保持 `HOLD` —— 未获外部提交授权 / 无授权不投入。
- **OI-02 / OI-03** 不可关闭 —— 原始执行身份、原始日志与早期工件已不可得，登记摘要复算失败，不追补造证。
- **29 个历史工件内嵌 `/Users/guohongbin` 家目录路径**：原样保留、未做改写 —— 改写会破坏摘要链（manifest / registry 记的是原字节）。
- 全部 PNG 为**本项目原型自身的界面截图**；仓内无客户照片、无客户印刷素材。

---

## 6. 数据来源

`ROI_R11_Knowledge_Seed.json` 引用的是公开仓库（`topprismdata/*`），每条证据的状态是 `REPOSITORY_REPORTED` —— **引用公开仓库的记录，不等于独立复现**。

---

## 7. 归属与许可

由 `topprismdata` 维护。本仓未附 LICENSE 文件；转载与再分发口径以所有者后续声明为准。
