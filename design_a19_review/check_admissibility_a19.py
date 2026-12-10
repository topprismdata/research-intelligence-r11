"""盲评席判决的**可采信性闸门**（机器强制）。

为什么需要这个闸门
------------------
本轮实测踩到的坑：**盲评席所用模型的 `images` 列为 `no`**（看不到 PNG），但它仍然
产出了一份格式完全合规、读起来很有说服力的判决 —— 因为判决的措辞可以完全来自**简报**
本身（简报已经描述了产品、视图、五个维度）。若只看格式与分数，**无法发现它根本没看图**。

⇒ 「盲评」必须被**机器判定**，不能靠相信。

判据（客观、无主观词表）
------------------------
把判决里的 token 分成三类：
  * `seen`     —— 出现在**页面实际可见文本**里、且**不在简报**里 ⇒ 它只可能来自**看了图**
  * `from_brief` —— 出现在**简报**里 ⇒ 无论看没看图都能写出来
  * 其余       —— 泛化设计词汇（palette/spacing/…），不作证据
**可采信 ⇔ |seen| ≥ 阈值**。

标定
----
阈值用**上一轮（A18）真实席位的判决**标定：它们必须**通过**；
同时用本轮被判废的席位判决作**反例**：它必须**被拒**。
（脚本末尾的 `--calibrate` 会跑这两组。）
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
BRIEF = HERE / 'advisor_brief_local_a19.txt'
PAGE_TARGETS = [HERE / 'A19.html', HERE / 'A7_baseline.html']

# 阈值：一份真看了图的判决至少要命中这么多个「只见于页面、不见于简报」的 token
MIN_SEEN = 4

_CJK = re.compile(r'[一-鿿]{2,}')
_LAT = re.compile(r'[A-Za-z][A-Za-z0-9_./·-]{3,}')
# 数值证据（数量/日期/编号）也是席位被要求提供的证据类型；纯数字此前全部落空，
# 会把「以数值证据为主」的合法判决误判为不可采信。取 2 位及以上、首尾非字母数字，
# 以免把 'K001' 拆成 '001'、也不让 '1'、'2' 这类单字符噪声抬高 seen。
_NUM = re.compile(r'(?<![A-Za-z0-9_])\d[\d,]*\d(?![A-Za-z0-9_])')


def tokens(text):
    out = set()
    out.update(_NUM.findall(text))
    for t in _CJK.findall(text):
        out.add(t)
    for t in _LAT.findall(text):
        if len(t) >= 4:
            out.add(t.lower())
    return out


def page_tokens():
    """K 与 M 两个目标在实际视口下**真实可见**的文本 token。"""
    from playwright.sync_api import sync_playwright
    CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    chunks = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        for tgt in PAGE_TARGETS:
            for w, h in ((1440, 900), (1024, 768), (390, 844)):
                ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1)
                ctx.route('http**', lambda r: r.abort())
                pg = ctx.new_page()
                pg.goto(tgt.as_uri())
                pg.wait_for_timeout(400)
                for route in ('overview', 'opportunities', 'record', 'pipeline'):
                    try:
                        pg.evaluate("(r)=>{go(r);render()}", route)
                    except Exception:
                        pass
                    pg.wait_for_timeout(180)
                    chunks.append(pg.evaluate("()=>document.body.innerText"))
                ctx.close()
        b.close()
    return tokens("\n".join(chunks))


def judge(verdict_text, page_tok, brief_tok):
    vt = tokens(verdict_text)
    seen = (vt & page_tok) - brief_tok
    from_brief = vt & brief_tok
    return {
        'verdict_tokens': len(vt),
        'seen_from_page': sorted(seen),
        'n_seen': len(seen),
        'n_from_brief': len(from_brief),
        'admissible': len(seen) >= MIN_SEEN,
    }


def main():
    page_tok = page_tokens()
    brief_tok = tokens(BRIEF.read_text(encoding='utf-8'))
    files = sorted(HERE.glob('adv_a19_*.txt'))
    if not files:
        print('  尚无 adv_a19_*.txt')
        return 0
    bad = 0
    for f in files:
        r = judge(f.read_text(encoding='utf-8'), page_tok, brief_tok)
        print(f"  {f.name}: seen={r['n_seen']} (阈值 {MIN_SEEN}) 来自简报={r['n_from_brief']}  "
              f"=> {'可采信' if r['admissible'] else '*** 不可采信（未见页��特有证据）***'}")
        if not r['admissible']:
            bad += 1
        if r['seen_from_page']:
            print(f"      命中样本: {r['seen_from_page'][:14]}")
    return 1 if bad else 0


def calibrate():
    """用 A18 轮的真实席位判决（正例）与本轮被判废的席位（反例）标定阈值。"""
    page_tok = page_tokens()
    brief_tok = tokens(BRIEF.read_text(encoding='utf-8'))
    print('  正例（A18 轮真实席位判决，应通过）：')
    ok = 0
    for f in sorted((REPO / 'design_a18_review').glob('adv_a18_*.txt')):
        r = judge(f.read_text(encoding='utf-8'), page_tok, brief_tok)
        print(f"    {f.name}: seen={r['n_seen']} => {'通过' if r['admissible'] else '未通过'}")
        ok += 1 if r['admissible'] else 0
    print('  反例（lm-studio images=no 的席位判决，应被拒）：')
    rej = 0
    for f in sorted((HERE / '_inadmissible_samples').glob('*.txt')):
        r = judge(f.read_text(encoding='utf-8'), page_tok, brief_tok)
        print(f"    {f.name}: seen={r['n_seen']} => {'被拒' if not r['admissible'] else '*** 竟通过 ***'}")
        rej += 1 if not r['admissible'] else 0
    print(f'\n  正例通过 {ok}/{len(list((REPO / "design_a18_review").glob("adv_a18_*.txt")))}  '
          f'反例被拒 {rej}/{len(list((HERE / "_inadmissible_samples").glob("*.txt")))}')
    assert ok == len(list((REPO / 'design_a18_review').glob('adv_a18_*.txt'))), '正例未全通过 ⇒ 阈值过高'
    assert rej == len(list((HERE / '_inadmissible_samples').glob('*.txt'))), '反例未全被拒 ⇒ 阈值无效'
    print('  标定通过：真判决通过、看不了图的判决被拒')
    return 0


if __name__ == '__main__':
    if '--calibrate' in sys.argv:
        sys.exit(calibrate())
    sys.exit(main())
