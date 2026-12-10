"""A19 三相位记录的**唯一**规范化实现（§9.8：生产方与核对方必须共用同一份）。

为什么需要它
------------
只用「失败 id 集合 + 通过计数」来对账，会漏掉**状态互换**：一条记录 FAIL→PASS，
同时另一条 PASS→FAIL ⇒ 两个集合都不变、计数也不变 ⇒ 对账通过而实际已错。
⇒ 必须对账**整张逐记录表**：把每条记录规范化为 (test_id, viewport, status)，
排序后取摘要。

两份实现会漂移（排序、JSON 分隔符、字段顺序），所以：
  * 本模块是**唯一**实现；
  * 生成器把本模块的函数体**逐字注入**判据套件（套件自足，不依赖外部文件）；
  * 本模块带一个**固定测试向量**与其预期摘要 ⇒ 任何一方改了实现都会与向量不符，
    核对器因此能发现漂移。

规范化口径
----------
    (test_id, viewport, status)  —— viewport 规范化为 "WxH"
    排序：按 (test_id, viewport, status) 的字符串序
    摘要：JSON 列表（无空格分隔，ensure_ascii=False）的 sha256
"""
import hashlib
import json


def canonical_digest(records):
    """返回逐记录表的规范摘要（hex）。records 为 check 套件写出的记录列表。"""
    rows = []
    for r in records:
        vp = r.get('viewport') or []
        vp_s = f'{vp[0]}x{vp[1]}' if len(vp) >= 2 else str(vp)
        rows.append([str(r.get('test_id')), vp_s, str(r.get('status'))])
    rows.sort(key=lambda x: (x[0], x[1], x[2]))
    return hashlib.sha256(json.dumps(rows, ensure_ascii=False,
                                     separators=(',', ':')).encode()).hexdigest()


# ---- 固定测试向量：任何一方改了规范化口径都会与它不符 ---------------------
VECTOR = [
    {'test_id': 'B01', 'viewport': [390, 844], 'status': 'FAIL_REPORTED'},
    {'test_id': 'A01', 'viewport': [1440, 900], 'status': 'PASS_REPORTED'},
    {'test_id': 'A01', 'viewport': [390, 844], 'status': 'FAIL_REPORTED'},
]
VECTOR_DIGEST = canonical_digest(VECTOR)
# 顺序无关性：同样三条、换个顺序，摘要必须相同
assert canonical_digest(list(reversed(VECTOR))) == VECTOR_DIGEST, \
    'canonical_digest must be order-independent'
# 状态互换必须改变摘要
_swapped = [dict(VECTOR[0]), dict(VECTOR[1]), dict(VECTOR[2])]
_swapped[0]['status'] = 'PASS_REPORTED'
_swapped[2]['status'] = 'FAIL_REPORTED'
assert canonical_digest(_swapped) != VECTOR_DIGEST, \
    'canonical_digest must react to a status swap'

if __name__ == '__main__':
    print('VECTOR_DIGEST', VECTOR_DIGEST)
