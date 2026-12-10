# 所有者决定 · 路径乙（自用系统口径收口）· 2026-12-07

**日期** 2026-12-07 · **决定方** 项目所有者（PI） · **执行方** 本开发会话
**性质** **所有者的范围与口径决定**。本文不是门禁裁决，不是独立证据，不产生任何 `VERIFIED_PASS`。
**性质边界** 本文只决定「本项目接下来以什么口径交付、不再追什么」，**不修改任何已登记文书的原有行**（本轮对 5 处活文档所加的均为**纯追加追记**，原行一字未改；改前摘要与还原配方记于各追记块内）。

---

## 0. 所有者原话（2026-12-07，会话内）

> 「**乙！这是我自己用的系统！！！！**」

**解读（由本开发会话作出，供复核者核对）**：在「甲 · 指定外部独立主体」与「乙 · 承认单链限制并改口径」两条路之间，所有者选择 **乙**，并明确本系统的用途是**自用**，不是对外交付。

---

## 1. 决定内容（三条，逐条可核）

| 编号 | 决定 | 效力 |
|---|---|---|
| **D-01** | **不再追独立复核者指派**（即 B5 线不再推进）。§9.1 六格 / §7 两格 / §9.2 七格**保持空白**，不再是待办 | `OI-01` **保持未关闭**（不是被关闭，是不再追） |
| **D-02** | **交付口径下调为「自用系统 + 可复算工件」**。对外表述统一为：证据状态 69 `PASS_REPORTED` + 1 `INCONCLUSIVE`、**0 `VERIFIED_PASS`**、**未通过任何门禁** | 立即生效，见 §3 |
| **D-03** | **交付物以 `delivery_selfuse_2026-12-07/` 为准**：冻结 UI（`A15.html`）、第 3 轮原型、4 份 JSON 原样拷贝、README、MANIFEST | 立即生效 |

**D-01 的重要限定**：`OI-01` 的**关闭条件**（独立复核者指派 + 本人签署 + 证据保管安排）**一条都没有满足**，也**不会去满足**。本决定**不关闭 `OI-01`**，只宣布**不再追它**。任何文件若写「`OI-01` 已关闭」，即为错误。

---

## 2. 为什么这条路的代价比看起来小（实测结论）

初稿曾断言「给一个名字 ⇒ 70 条能真正升格」，**该断言经实测证伪**，已在本报告链就地更正并保留记录。实测依据：

| 字段 | 70 条检查的取值 | 意味着什么 |
|---|---|---|
| `executor` | **70/70 `UNKNOWN`** | 谁跑的没记录 |
| `exit_status` | **70/70 `UNKNOWN`** | 退出码没记录 |
| `WP` | **70/70 `UNKNOWN`** | 跑的时候项目还没编号 |
| `independent_reviewer` | **70/70 `UNASSIGNED`** | 没有独立方 |
| `raw_artifact` 指向的原件 | 多数在磁盘上不存在 | 原始产物已不可得 |

D12 L29 明文：「**所有测试需绑定实际运行入口、版本和配置**」。⇒ **缺的是执行身份与原始产物，不是签名。** 独立复核者来了也升不了这 70 条（能审，审不出没发生过的执行）。

⇒ **两条链必须分开算账**：

- **能力链**（WP01 → G1 → G2 → WP04 闭环）：卡在 B5，**随 D-01 一并关闭**。
- **存量链**（那 70 条的账）：卡在 `OI-02` / `OI-03`，**与 B5 无关，且在当前条件下不可关闭**（原执行者与原工件保管者均不可得；登记摘要 `8bd24479…` 经 817 文件全扫复算失败，与 E-04 的「预期失败」一致）。**本决定不追存量，只如实登记。**

---

## 3. 统一口径（D-02 的具体内容，全项目适用）

| 项 | 口径值 | 依据 |
|---|---|---|
| 历史检查总数 | **70** | R10 24 + R11 21 + R12 25 |
| `PASS_REPORTED` | **69** | `round3/**/ROI_R*_Browser_Checks.json` 逐条现读 |
| `INCONCLUSIVE` | **1** | 同上（R10 内） |
| **`VERIFIED_PASS`** | **0** | 同上 |
| 独立复核者 | **`UNASSIGNED`** | 同上 70/70 |
| 门禁通过数 | **0**（阶梯 `G0→G4` 6 级 / 门禁表 7 行含 `GX`） | D11 L25–L31；B5 包 L64「不产生也不得宣称任何门禁通过结论」 |
| `OI-01` | **未关闭**（不再追） | 本决定 D-01 |
| `OI-02` / `OI-03` | **未关闭**（当前条件下不可关闭） | §2 |
| 其余 `OI-04`~`OI-18` | **维持登记表现状** | `reviews/OPEN_ITEMS_ATOMIC_v1.3.md` §1（**该表一字节未动**） |

**禁止的表述**（本决定生效后，全项目不得出现）：

1. 「已通过 N 个门禁」（N ≥ 1）
2. 「`OI-01` 已关闭」或「独立复核已完成」
3. 「70 条检查已验证通过」（`PASS_REPORTED` ≠ `VERIFIED_PASS`）
4. 「交付包已通过验收」（交付 ≠ 门禁通过）

---

## 4. 交付物（D-03）

目录：`delivery_selfuse_2026-12-07/`

| 文件 | 角色 |
|---|---|
| `A15.html` | **冻结 UI**（Design A 线冻结件），**日常使用这一份**，完全自包含 |
| `Research_Intelligence_R12_Prototype.html` | 第 3 轮功能原型（较早版本，留档） |
| `ROI_R12_Snapshot.json` | 系统快照 |
| `ROI_R12_Opportunity_Registry.json` | 24 条机会登记（O001–O024） |
| `ROI_R12_Market_Evidence.json` | 市场证据原字节 |
| `ROI_R11_Knowledge_Seed.json` | 知识库种子 |
| `README.md` | 交付口径（含 §3 同口径的对外版） |
| `OPEN_ITEMS_PUBLIC.md` | **18 项未关闭清单（公开版）** —— 随包出具，不藏 |
| `MANIFEST.sha256` | 本包 8 个文件的摘要（6 工件 + README + 公开清单） |

**拷贝纪律**：4 份 JSON 与 2 份 HTML 均为**原样拷贝**，拷贝摘要 = 源工件在各自 manifest / registry 中的登记值，**逐条核对 6/6 一致**。本包不含任何「重新生成」的副本。

---

## 5. 本决定**不**做的事

1. **不关闭 `OI-01`**、不关闭 `OI-02` / `OI-03`、不关闭任何一项 `OI`。
2. **不修改任何已登记文书的原有行**。具体地：
   - **§6 列出的 5 处活文档**（含 B5 包）只加了**纯追加追记** —— 原行一字未改，**改前 sha256 记于追记块内、删块即还原（已实测 5/5）**。
   - **完全未触碰字节**的登记件：委任书 `reviews/INDEPENDENT_REVIEWER_BRIEF.md`、登记表 `reviews/OPEN_ITEMS_ATOMIC_v1.3.md`、计划 `reviews/ROI_R12_STATUS_AND_PLAN_2026-12-07_v1.1.md`、勘误层 `reviews/ERRATA_LAYER_2026-12-06_v1.1.md`、已送出的请求稿 `reviews/ROUND5_REQUEST.md` / `reviews/ROUND6_REQUEST.md`，及全部更早版本。
   - **新建**（不改任何旧件）：`reviews/ROI_R12_STATUS_AND_PLAN_2026-12-07_v1.2.md`、`delivery_selfuse_2026-12-07/` 8 件、本决定书。
3. **不撤销** B1–B4 的既有授权（那些授权是既成事实，效力不变）。
4. **不产生**任何 `VERIFIED_PASS`、任何门禁通过结论、任何独立证据。
5. **不放弃** A15 冻结态与既有工件 —— 它们照旧可复算、可使用。

---

## 6. 已随之更新的活文档（追记，纯追加）

本决定改变了「还差什么」的答案 ⇒ **5 处**仍在催填格的活文档各挂一条**带日期追记**（纯追加，原行一字未改）：

| 文档 | 追记位置 | 改前 sha256 | 追记说了什么 |
|---|---|---|---|
| `reviews/OWNER_PENDING_DECISIONS.md` | §B 表 B5 行下方 | `258b7d4a…` | B5 由「待授权」改为**已决定不追**；原「⏳ 仍未授权」半句的替代关系；并点名「现行续行计划 v1.1」一句已过期 |
| `reviews/B5_ASSIGNMENT_PACKAGE.md` | 头部状态段下方 | `e5ba54ab…` | 本包**不再推进**；§9.1 / §7 / §9.2 将保持空白；`OI-01` 保持未关闭 |
| `reviews/OWNER_FILL_GUIDE_2026-12-07.md` | 头部性质段下方 | `321cd5f4…` | **本指引不再适用**（无待填格）；保留作历史件；并更正 §5 的评审目录条目数 |
| `reviews/ROUND5_VERDICT_LEDGER.md` | §4.5.6 授权表 B5 行下方 | `2c3b75a8…` | 同上；Q7「优先关闭 B5」这一裁决**作为当时裁决保留**，其后续状态由本决定取代；并点名「现行续行计划 v1.1」一句已过期 |
| `reviews/ROUND5_REVIEWER_ADDENDUM.md` | §6 追记块内 | `9ab22c2f…` | 增补 §6 内「待你本人签署」与「现行续行计划 v1.1」两处指针已过期；判据组与表内容一律保留 |

**未挂追记的登记件（字节一律不动）**：`reviews/OPEN_ITEMS_ATOMIC_v1.3.md`、`reviews/ROI_R12_STATUS_AND_PLAN_2026-12-07_v1.1.md`、`reviews/INDEPENDENT_REVIEWER_BRIEF.md`、`reviews/ROUND5_REQUEST.md`、`reviews/ROUND6_REQUEST.md`、`reviews/ERRATA_LAYER_2026-12-06_v1.1.md` 及全部更早版本。

**现行续行计划已另立**：`reviews/ROI_R12_STATUS_AND_PLAN_2026-12-07_v1.2.md`（**路径乙收口版**，**新建**文件）。v1.1 的 §3「P0 · B5 委任 / 所有者指派独立复核者」已不是待办 ⇒ 另立 v1.2 取代其「现行计划」身份；**v1.1 原件字节未动**（sha256 `bf89e6c514999680…`，仍登记于 `reviews/REVIEW_MANIFEST.sha256`）。三处引用「现行续行计划 = v1.1」的指针已由上表对应的追记逐一点名取代。

**追记的可复算性**：**5 处**均为**纯追加**，删除追加块即还原原字节（各文件的改前摘要与还原配方记于追记块内；**已实测：删块后 sha256 5/5 精确回到改前值**）。

---

## 7. 复算方法

```bash
# 交付包完整性（从含清单的目录内复算）
cd delivery_selfuse_2026-12-07 && sha256sum -c MANIFEST.sha256

# 拷贝摘要 = 源登记值（逐条核对）
cd /Users/guohongbin/Downloads/Research_Intelligence_R11
python3 - <<'PY'
import hashlib, os
def load(p):
    d={}
    for line in open(p):
        h,f=line.split(None,1); d[f.strip()]=h
    return d
reg={}; reg.update(load('ROI_R12_Design_A_Freeze_Registry.sha256'))
for m in ['round3/ROI_R12_package/ROI_R12_MANIFEST.sha256','round3/ROI_R11_package/ROI_R11_MANIFEST.sha256']:
    for f,h in load(m).items(): reg[os.path.join(os.path.dirname(m),f)]=h
src={'A15.html':'design_a15_review/A15.html',
 'Research_Intelligence_R12_Prototype.html':'round3/ROI_R12_package/Research_Intelligence_R12_Prototype.html',
 'ROI_R11_Knowledge_Seed.json':'round3/ROI_R11_package/ROI_R11_Knowledge_Seed.json',
 'ROI_R12_Market_Evidence.json':'round3/ROI_R12_package/ROI_R12_Market_Evidence.json',
 'ROI_R12_Opportunity_Registry.json':'round3/ROI_R12_package/ROI_R12_Opportunity_Registry.json',
 'ROI_R12_Snapshot.json':'round3/ROI_R12_package/ROI_R12_Snapshot.json'}
ok=sum(hashlib.sha256(open('delivery_selfuse_2026-12-07/'+c,'rb').read()).hexdigest()==reg.get(o) for c,o in src.items())
print(f"{ok}/6 一致")
PY

# 70 条证据状态
python3 - <<'PY'
import json, collections
fs=['round3/review/ROI_R10_Browser_Checks.json','round3/ROI_R11_package/ROI_R11_Browser_Checks.json','round3/ROI_R12_package/ROI_R12_Browser_Checks.json']
c=[]
for f in fs: c+=json.load(open(f))['checks']
print(len(c), dict(collections.Counter(x['status'] for x in c)))
PY
```

**预期输出**：`8/8 OK`（交付包 8 个文件）· `6/6 一致`（拷贝核对）· `70 {'PASS_REPORTED': 69, 'INCONCLUSIVE': 1}`。
