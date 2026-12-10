"""Run the FROZEN A16 criterion suite against each E variant.

The suite file is copied verbatim (only the `files` dict's GREEN entry is
repointed), so no criterion is flipped, relaxed or removed. Every variant is
run through the same three viewports (1440 / 1024 / 390) as the A16 round.

RED phase stays RED_A15 so the non-vacuity evidence of the new criteria is
preserved; only GREEN is repointed, one variant at a time.
"""
from pathlib import Path
import re, subprocess, json, shutil, sys

SUITE=Path('/Users/guohongbin/Downloads/Research_Intelligence_R11/design_a16_review/check_a16.py')
ROOT=Path('/tmp/roi-a9-x')
WORK=Path('/tmp/roi-e-x')
src=SUITE.read_text(encoding='utf-8')

OLD="files={'A7_CONTROL':ROOT/'A7_baseline.html','RED_A15':ROOT/'A15.html','GREEN_A16':ROOT/'A16.html'}"
assert src.count(OLD)==1, 'suite files dict not found exactly once'

VARIANTS=['E_V1_col_end_rule','E_V2_main_card','E_V3_same_tint']
summary={}
for v in VARIANTS:
    new=f"files={{'A7_CONTROL':ROOT/'A7_baseline.html','RED_A15':ROOT/'A15.html','GREEN_{v}':ROOT/'{v}.html'}}"
    patched=src.replace(OLD,new,1)
    assert patched!=src
    # byte-scope: only that one line differs from the frozen suite
    a=src.splitlines(); b=patched.splitlines()
    diff=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
    assert len(diff)==1 and 'files=' in a[diff[0]], f'{v}: patched {len(diff)} lines, expected 1'
    p=WORK/f'check_{v}.py'; p.write_text(patched,encoding='utf-8')
    print(f'=== {v} ===', flush=True)
    r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True,cwd=str(WORK),timeout=3000)
    tail=r.stdout.strip().splitlines()[-8:]
    print('\n'.join(tail), flush=True)
    res=json.loads((ROOT/f'A16_GREEN_{v}'/'results.json').read_text(encoding='utf-8'))
    fails=sorted({x['test_id'] for x in res['results'] if str(x['status']).startswith('FAIL')})
    total=len(res['results']); npass=sum(1 for x in res['results'] if not str(x['status']).startswith('FAIL'))
    summary[v]={'total':total,'pass':npass,'fail_ids':fails,
                'sha256':res['source_sha256']}
    print(f'  -> {v}: {npass}/{total} PASS, fails={fails}\n', flush=True)

json.dump(summary, open(WORK/'variant_suite.json','w'), indent=1)
print('=== summary ===')
for v,d in summary.items(): print(v, d['pass'],'/',d['total'],'fails=',d['fail_ids'])
