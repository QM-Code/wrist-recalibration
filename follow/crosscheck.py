"""Repeat all arms on the first layout per task, on a second computer."""
from study import layouts,cases,run,get_context,json,Path
base=Path(__file__).resolve().parent
layout={}
for t in layouts():layout.setdefault(t['task'],t)
jobs=cases(list(layout.values()))
assert len(jobs)==58
target=base/'second.jsonl'
if not target.exists():
    with target.open('x') as f,get_context('fork').Pool(4) as pool:
        for r in pool.imap_unordered(run,jobs):print(json.dumps(r),file=f,flush=True)
def read(p):
    rows=[json.loads(l) for l in p.read_text().splitlines()]
    return {(r['seed'],r['mode'],r['policy']):r for r in rows}
if (base/'confirm.jsonl').exists():
    source=read(base/'confirm.jsonl')
    local=read(target)
    assert len(local)==58 and all((t['seed'],m,p) in local for t,m,p,a in jobs)
    for field in ('success','observations','steps'):
        print(field,sum(v.get(field)==source[k].get(field) for k,v in local.items()),len(local))
    for k,v in local.items():
        if v['success']!=source[k]['success']: print('success discrepancy',k)
