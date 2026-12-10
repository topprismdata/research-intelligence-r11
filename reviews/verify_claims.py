#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
独立复核基线工具 · ROI R10-R12
================================

用途：把「工件事实」与「上一轮开发者声明」拆开，各自独立计算，供独立复核者使用。

设计原则（对应 INDEPENDENT_REVIEWER_BRIEF.md）：
  * ARTIFACT_FACT  —— 只从文件/字节计算，不含任何预期值。复核者可以无条件信任这一类。
  * CLAIM_CHECK    —— 把某条已声明的值与工件实算值比对。PASS/FAIL 即该声明的判定。
  * JUDGMENT       —— 本脚本不做判断、只列出必须由人/独立代理裁决的项目。

用法：
    python3 verify_claims.py [BASE_DIR] [--out LEDGER.json]

    BASE_DIR 默认指向第 3 轮回写后的工件链目录。
    退出码：0 = 全部 CLAIM_CHECK 通过；1 = 存在不一致；2 = 输入缺失。

本脚本只读文件，不修改任何工件。
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

# --------------------------------------------------------------------------
# 已声明值（来源：round2/round3 整改报告与两轮交付包摘要声明）
# 复核者可自行核对这些值的出处；脚本只负责与工件实算值比对。
# --------------------------------------------------------------------------
CLAIMS = {
    "r11_original_zip_sha256":
        "61eb082ab17f1bc1c97bfc03b10c371bd1f185d1c0d2f471578d3d78d21772a9",
    "round2_zip_sha256":
        "2446fb6c9c954194a18b731fd16ad586a25a063c0d580041682f2dcbc0eb6e5e",
    "round3_zip_sha256":
        "bd200f80f8ebd2faba55d095d331d51fbb7174f68f84f21f92174a721853b3fe",
    "r08_html_sha256_registered":
        "8bd2447934e44b7fc0acfa1519156a2715c8d4be5d60ba84ba21ffc338c3d05f",
    "r11_prototype_sha256_after_round3":
        "ed84e92cf4fb3d41626618bc302d211b48f405daa23e865e9c4d4b3934b3eaa6",
    "r12_prototype_sha256_after_round3":
        "3b2857dea18cb1ff549d92d9c4ce5f046b5f611ea41f1de57198aa5882141ac4",
}

# 委任书 §8 声明的条目数与状态分布（CLAIM_CHECK 用）
EXPECTED_LEDGER = {
    "R10": {"count": 24, "status": {"PASS_REPORTED": 23, "INCONCLUSIVE": 1}},
    "R11": {"count": 21, "status": {"PASS_REPORTED": 21}},
    "R12": {"count": 25, "status": {"PASS_REPORTED": 25}},
}
CHECK_FILES = {
    "R10": "review/ROI_R10_Browser_Checks.json",
    "R11": "ROI_R11_package/ROI_R11_Browser_Checks.json",
    "R12": "ROI_R12_package/ROI_R12_Browser_Checks.json",
}
MANIFESTS = {
    "package": (".", "MANIFEST.sha256"),
    "R11": ("ROI_R11_package", "ROI_R11_MANIFEST.sha256"),
    "R12": ("ROI_R12_package", "ROI_R12_MANIFEST.sha256"),
    "TRS_rc2": ("TRS_v0.9.0-rc2", "MANIFEST.sha256"),
}

ledger = {
    "tool": "verify_claims.py",
    "base_dir": None,
    "artifact_facts": [],
    "claim_checks": [],
    "judgment_items": [],
    "raw_manifest_output": {},
}


def fact(cid, desc, value):
    ledger["artifact_facts"].append({"id": cid, "desc": desc, "value": value})


def check(cid, desc, expected, actual, extra=None):
    ok = (expected == actual)
    row = {"id": cid, "desc": desc, "expected": expected, "actual": actual,
           "result": "PASS" if ok else "FAIL"}
    if extra:
        row["note"] = extra
    ledger["claim_checks"].append(row)
    return ok


def judgment(cid, desc, why):
    ledger["judgment_items"].append({"id": cid, "desc": desc, "why": why})


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_manifest(base: Path, sub: str, mf: str):
    """运行 manifest 自校验，返回 (ok_count, failed_count, raw_tail)。"""
    d = base / sub
    m = d / mf
    if not m.is_file():
        return None, None, "MISSING: %s" % m
    r = subprocess.run(["sha256sum", "-c", mf], cwd=str(d),
                       capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.strip()]
    ok = sum(1 for l in lines if l.endswith(": OK"))
    bad = sum(1 for l in lines if "FAILED" in l)
    raw = "\n".join(lines[-3:]) if lines else "(no output)"
    # 自引用检测
    selfref = 0
    for line in m.read_text(errors="replace").splitlines():
        if not line.strip():
            continue
        parts = line.split(None, 1)
        if len(parts) == 2 and parts[1].strip() == mf:
            selfref += 1
    return ok, bad, raw, selfref


def load_rows(p: Path):
    d = json.loads(p.read_text())
    if isinstance(d, list):
        return d
    for key in ("checks", "tests", "results", "items"):
        if isinstance(d.get(key), list):
            return d[key]
    return []


def grep_count(p: Path, pattern: str) -> int:
    if not p.is_file():
        return -1
    try:
        txt = p.read_text(errors="replace")
    except Exception:
        return -1
    return len(re.findall(pattern, txt))


def main():
    args = []
    out_path = None
    i = 1
    while i < len(sys.argv):
        a = sys.argv[i]
        if a == "--out" and i + 1 < len(sys.argv):
            out_path = sys.argv[i + 1]
            i += 2
            continue
        if a.startswith("--"):
            i += 1
            continue
        args.append(a)
        i += 1
    default = Path.home() / "Downloads/Research_Intelligence_R11/round3"
    base = Path(args[0]).expanduser().resolve() if args else default
    ledger["base_dir"] = str(base)

    if not base.is_dir():
        print("BASE_DIR 不存在: %s" % base, file=sys.stderr)
        return 2

    # ---------------- B1-B4 四个 MANIFEST ----------------
    for name, (sub, mf) in MANIFESTS.items():
        res = run_manifest(base, sub, mf)
        if len(res) == 3:
            fact("B.%s" % name, "MANIFEST %s 自校验" % name,
                 {"status": "MISSING", "path": res[2]})
            continue
        ok, bad, raw, selfref = res
        ledger["raw_manifest_output"][name] = raw
        fact("B.%s" % name, "MANIFEST %s: OK 数 / FAILED 数 / 自引用条数" % name,
             {"ok": ok, "failed": bad, "self_referencing_entries": selfref})
        check("B.%s.zero_failed" % name,
              "MANIFEST %s 无 FAILED 条目" % name, 0, bad)
        check("B.%s.no_self_reference" % name,
              "MANIFEST %s 不自引用" % name, 0, selfref)

    # ---------------- B5-B8 摘要比对 ----------------
    zips = {
        "r11_original_zip_sha256": [
            base / "review/original_R11_Review_Package.zip",
            base.parent / "Research_Intelligence_R11_Review_Package.zip",
        ],
        "round2_zip_sha256": [base.parent / "ROI_R01_R12_Round2_Rectified.zip"],
        "round3_zip_sha256": [base.parent / "ROI_R01_R12_Round3_Rectified.zip"],
    }
    for cid, candidates in zips.items():
        hit = None
        for c in candidates:
            if c.is_file():
                hit = c
                break
        if hit is None:
            check(cid, "找到 %s 对应文件" % cid, "file", "not-found",
                  {"searched": [str(c) for c in candidates]})
            continue
        actual = sha256_file(hit)
        fact(cid, "工件实算摘要 (%s)" % hit.name, actual)
        check(cid, "%s 与声明一致" % cid, CLAIMS[cid], actual)

    # 探针 artifact 绑定
    probe = base / "review/round3_local_checks.json"
    if probe.is_file():
        for entry in json.loads(probe.read_text()):
            v = entry.get("version")
            claimed = entry.get("artifact_sha256")
            tgt = {11: base / "ROI_R11_package/Research_Intelligence_R11_Prototype.html",
                   12: base / "ROI_R12_package/Research_Intelligence_R12_Prototype.html"}.get(v)
            if not tgt or not tgt.is_file():
                continue
            actual = sha256_file(tgt)
            fact("B.probe_bind.v%s" % v,
                 "第3轮探针 artifact_sha256 绑定到实际原型 (v%s)" % v, actual)
            check("B.probe_bind.v%s" % v,
                  "探针 v%s 声明的 artifact_sha256 与实际原型一致" % v, claimed, actual)
    else:
        fact("B.probe_bind", "第3轮探针文件存在", False)

    # ---------------- A 组：70 条记录台账 ----------------
    for rnd, rel in CHECK_FILES.items():
        p = base / rel
        if not p.is_file():
            fact("A.%s" % rnd, "%s 检查记录存在" % rnd, False)
            continue
        rows = load_rows(p)
        field_sets = {tuple(sorted(r.keys())) for r in rows}
        import collections
        st = dict(collections.Counter(r.get("status") for r in rows))
        ex = sorted({str(r.get("executor")) for r in rows})
        rv = sorted({str(r.get("independent_reviewer")) for r in rows})
        es = sorted({str(r.get("exit_status")) for r in rows})
        cr = sorted({str(r.get("current_revision_status")) for r in rows})
        bl = sorted({str(r.get("blocked")) for r in rows})
        wp = sorted({str(r.get("WP")) for r in rows})
        fact("A.%s.ledger" % rnd, "%s 检查记录台账" % rnd, {
            "count": len(rows),
            "status": st,
            "field_count": len(next(iter(field_sets))) if field_sets else 0,
            "field_sets_uniform": len(field_sets) == 1,
            "executor": ex,
            "independent_reviewer": rv,
            "exit_status": es,
            "current_revision_status": cr,
            "blocked": bl,
            "WP": wp,
        })
        exp = EXPECTED_LEDGER[rnd]
        check("A.%s.count" % rnd, "%s 条目数" % rnd, exp["count"], len(rows))
        check("A.%s.status" % rnd, "%s status 分布" % rnd, exp["status"], st)
        check("A.%s.uniform" % rnd, "%s 字段集统一" % rnd, True, len(field_sets) == 1)
        check("A.%s.reviewer_unassigned" % rnd,
              "%s 独立复核者仍为 UNASSIGNED（待本轮委任解除）" % rnd, ["UNASSIGNED"], rv)
        check("A.%s.not_run" % rnd,
              "%s current_revision_status 全部 NOT_RUN" % rnd, ["NOT_RUN"], cr)
        check("A.%s.wp_unbound" % rnd,
              "%s WP 未绑定 TRS 工作包" % rnd, True,
              all("UNKNOWN" in w for w in wp))

    # 汇总：VERIFIED_PASS 计数（本轮必须为 0）
    all_rows = []
    for rel in CHECK_FILES.values():
        p = base / rel
        if p.is_file():
            all_rows += load_rows(p)
    import collections
    total = dict(collections.Counter(r.get("status") for r in all_rows))
    fact("A.total", "三轮检查记录汇总", {"total_items": len(all_rows), "status": total})
    check("A.total.no_verified_pass",
          "现有记录中 VERIFIED_PASS 数量为 0", 0, total.get("VERIFIED_PASS", 0))
    check("A.total.count", "三轮条目合计 70", 70, len(all_rows))

    # ---------------- C 组：治理声明一致性 ----------------
    r11p = base / "ROI_R11_package/Research_Intelligence_R11_Prototype.html"
    r12p = base / "ROI_R12_package/Research_Intelligence_R12_Prototype.html"
    r10p = base / "ROI_design_docs/Research_Intelligence_R10_Prototype.html"
    r07 = base / "ROI_design_docs/ROI_Product_Information_Architecture_v0.1.md"

    # C3 奖金撤回
    snap = base / "ROI_R12_package/ROI_R12_Snapshot.json"
    if snap.is_file():
        d = json.loads(snap.read_text())
        fact("C3.snapshot", "ROI_R12_Snapshot 奖池字段",
             {k: d.get(k) for k in ("nominal_cash_subset", "cash_subset_ids",
                                    "cash_subset_status")})
        check("C3.snapshot.null", "nominal_cash_subset 已置空", None,
              d.get("nominal_cash_subset"))
        check("C3.snapshot.ids_empty", "cash_subset_ids 已清空", [],
              d.get("cash_subset_ids"))
        check("C3.snapshot.retracted", "cash_subset_status=RETRACTED", "RETRACTED",
              d.get("cash_subset_status"))
    for label, p in (("R12 原型", r12p), ("R10 原型", r10p)):
        c = grep_count(p, r"185000|185,000")
        if c >= 0:
            fact("C3.%s.hits" % label, "%s 内奖金头条数字命中数" % label, c)
            check("C3.%s.zero" % label, "%s 无残留 185000 聚合" % label, 0, c)

    # C4 生命周期命名
    for label, p in (("R11", r11p), ("R12", r12p)):
        if not p.is_file():
            continue
        txt = p.read_text(errors="replace")
        bare = len(re.findall(r"\['EXPIRED'|\['DECLINED'|\['TERMINATED'", txt))
        prefixed = sorted(set(re.findall(r"DEMO-(?:EXPIRED|DECLINED|TERMINATED)", txt)))
        nextassign = sorted(set(re.findall(r"next=[A-Za-z'+]+;", txt)))
        fact("C4.%s" % label, "%s 生命周期退出分支命名" % label,
             {"bare_name_hits": bare, "prefixed_states": prefixed,
              "next_assignments": nextassign})
        check("C4.%s.no_bare" % label,
              "%s 原型无裸 EXPIRED/DECLINED/TERMINATED 分支" % label, 0, bare)
        check("C4.%s.three_states" % label,
              "%s 原型含三个 DEMO- 退出状态" % label,
              ["DEMO-DECLINED", "DEMO-EXPIRED", "DEMO-TERMINATED"], prefixed)

    # C5 R07 来源声明
    if r07.is_file():
        txt = r07.read_text(errors="replace")
        c = len(re.findall(r"实际源文件存在", txt))
        fact("C5.r07", "R07『实际源文件存在』出现次数", c)
        check("C5.r07.claim_removed", "R07 无条件来源声明已撤销", 0, c)
        for token, cid in (("NOT_APPLICABLE", "C5.r07.ia_t17_na"),
                           ("未随包交付", "C5.r07.missing_stated"),
                           ("28 个业务视图", "C5.r07.28_views"),
                           ("P0=19", "C5.r07.p0_19"),
                           ("P1=10", "C5.r07.p1_10"),
                           ("覆盖判定", "C5.r07.coverage_rule")):
            hit = token in txt
            fact(cid, "R07 含『%s』" % token, hit)
            check(cid, "R07 写入『%s』" % token, True, hit)
        # R08/R09 旧口径是否已纠正
        for rel in ("ROI_design_docs/ROI_Web_Agent_Integration_Design_v0.1.md",
                    "ROI_design_docs/ROI_R09_Product_Review.md"):
            q = base / rel
            if q.is_file():
                t = q.read_text(errors="replace")
                hit = ("28" in t) and ("工具入口" in t or "P0=19" in t or "19" in t)
                fact("C6.%s" % Path(rel).name, "R08/R09 口径含 28/工具入口/P0", hit)

    # C7 三轮裁决六字段 + 复审点
    for rnd, rel in (("R10", "ROI_design_docs/ROI_R10_Change_and_Acceptance.md"),
                     ("R11", "ROI_R11_package/ROI_R11_Change_and_Acceptance.md"),
                     ("R12", "ROI_R12_package/ROI_R12_Change_and_Acceptance.md")):
        p = base / rel
        if not p.is_file():
            fact("C7.%s" % rnd, "%s 验收报告存在" % rnd, False)
            continue
        t = p.read_text(errors="replace")
        present = {k: (k in t) for k in ("verdict", "approved_scope", "blocked_scope",
                                         "理由", "证据", "条件", "复审点")}
        fact("C7.%s" % rnd, "%s 裁决六字段" % rnd, present)
        missing = [k for k, v in present.items() if not v]
        check("C7.%s.fields" % rnd, "%s 裁决字段齐全" % rnd, [], missing)
        check("C7.%s.review_point" % rnd, "%s 复审点 2026-12-07" % rnd, True,
              "2026-12-07" in t)

    # C8 提案 HOLD
    if r12p.is_file():
        t = r12p.read_text(errors="replace")
        for token, cid in (("required_authorization", "C8.field_auth"),
                           ("expiry", "C8.field_expiry"),
                           ("UNKNOWN", "C8.unknown_value")):
            fact(cid, "R12 原型含 %s" % token, token in t)
            check(cid, "R12 原型含 %s" % token, True, token in t)
        check("C8.status_hold", "makeProposal 产出 status='HOLD'", True,
              "status:'HOLD'" in t.replace(" ", ""))

    # ---------------- JUDGMENT：脚本不判、必须人工裁决 ----------------
    judgment("J1", "70 条 actual 是否忠实反映工件（抽查 ≥15 条，每轮 ≥5，含 R10-LOCAL-19）",
             "需要读工件内容比对，不能靠 grep 计数判定")
    judgment("J2", "第2/3轮回写每条整改是否真实落地（用 round2/round3_exact_changes.diff 逐条反查）",
             "差异文件共 3056 行，需按整改条目逐条对照")
    judgment("J3", "本轮 70 条中是否有任何一条可升 VERIFIED_PASS",
             "D12：仅凭开发自述不可升 VERIFIED_PASS；现有 executor/exit_status/WP 全 UNKNOWN 且未绑定当前修订")
    judgment("J4", "15 条未关闭项的状态表述是否准确、关闭证据为何",
             "F07/P010/P016/WP07/TrackB/原始工件缺失/Q4/A2-A4/R08契约/TRS专项覆盖/采集分母/奖励实体化等")
    judgment("J5", "项目裁决（APPROVE_WITH_CONDITIONS / HOLD / 复审点 2026-12-07）是否维持",
             "需独立裁决，不得默认沿用")
    judgment("J6", "IA-T17 限定降级（离线 NOT_APPLICABLE）理由是否成立、生产是否仍 HOLD",
             "需判断降级是否掩盖了应补实现的工作")
    judgment("J7", "复核者与开发者/PI 的关系能否证明独立（D08）",
             "无法证明独立性则 INVALID 或 HOLD")
    judgment("J8", "第3轮探针 round3_local_checks.json 无逐分支 pass/fail，是否构成证据形态问题",
             "该文件为汇总断言（10 条分支清单 + 3 个布尔量）")
    judgment("J9", "本脚本（verify_claims.py）的 59 项 CLAIM_CHECK 是否已被复核者独立复现",
             "本脚本由委托方一侧产出，不是独立证据。复核者须自行重跑并抽验，"
             "不得把本脚本的 PASS 当作复核结论转述（否则等于用委托方结论背书）")

    # ---------------- 输出 ----------------
    ok_all = all(c["result"] == "PASS" for c in ledger["claim_checks"])
    ledger["summary"] = {
        "artifact_facts": len(ledger["artifact_facts"]),
        "claim_checks_total": len(ledger["claim_checks"]),
        "claim_checks_passed": sum(1 for c in ledger["claim_checks"] if c["result"] == "PASS"),
        "claim_checks_failed": sum(1 for c in ledger["claim_checks"] if c["result"] != "PASS"),
        "judgment_items": len(ledger["judgment_items"]),
        "all_claim_checks_passed": ok_all,
    }

    if out_path:
        Path(out_path).expanduser().write_text(
            json.dumps(ledger, ensure_ascii=False, indent=2))
        print("ledger -> %s" % out_path)

    # 文本报告
    print("=" * 78)
    print("独立复核基线 · ROI R10-R12")
    print("base_dir: %s" % base)
    print("=" * 78)
    print("【来源声明 — 必读】本脚本由委托方一侧产出，属于便利基线，**不是独立证据**。")
    print("  它的 PASS 只表示「声明与工件一致」，不表示「检查通过」，也不表示「设计正确」。")
    print("  复核者必须自行重跑并抽验；不得把本脚本输出转述为复核结论。")
    print("  本脚本只读文件，不修改任何工件。")
    print("-" * 78)
    print("\n## CLAIM_CHECK（声明 vs 工件）")
    for c in ledger["claim_checks"]:
        mark = "PASS" if c["result"] == "PASS" else "**FAIL**"
        print("  [%s] %-32s %s" % (mark, c["id"], c["desc"]))
        if c["result"] != "PASS":
            print("        expected: %s" % json.dumps(c["expected"], ensure_ascii=False))
            print("        actual  : %s" % json.dumps(c["actual"], ensure_ascii=False))
            if "note" in c:
                print("        note    : %s" % json.dumps(c["note"], ensure_ascii=False))
    print("\n## ARTIFACT_FACT（仅由工件计算，无预期值）")
    for f in ledger["artifact_facts"]:
        print("  %-32s %s" % (f["id"], json.dumps(f["value"], ensure_ascii=False)))
    print("\n## MANIFEST 原始输出尾部")
    for k, v in ledger["raw_manifest_output"].items():
        print("  -- %s --\n%s" % (k, v))
    print("\n## JUDGMENT（脚本不判，须独立裁决）")
    for j in ledger["judgment_items"]:
        print("  %-4s %s\n        %s" % (j["id"], j["desc"], j["why"]))
    print("\n## 汇总")
    print(json.dumps(ledger["summary"], ensure_ascii=False, indent=2))
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
