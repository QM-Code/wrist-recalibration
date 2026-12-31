"""Recount the matched outcomes with standard Python. No simulator required."""
from pathlib import Path
import json,sys
filename=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('confirm.jsonl')
data={}
tasks=('jepa','jepa_perturbation','airpods_insertion','cube_turn','marker_insertion')
modes=('nominal','2mm','5mm','8mm','tilt','slip')
for l in filename.read_text().splitlines():
    r=json.loads(l)
    key=(r['task'],r['seed'],r['mode'],r['policy'])
    if key in data or type(r['success'])!=bool:raise ValueError(key)
    data[key]=r['success']
assert len(data)==5800
seeds={t:sorted({s for a,s,m,p in data if t==a}) for t in tasks}
assert all(len(group)==100 for group in seeds.values())
for mode,base in [(m,'original') for m in modes]+[('5mm','held'),('slip','held')]:
    pairs=[(data[t,s,mode,base],data[t,s,mode,'aligned']) for t in tasks
           if (mode!='slip' and base=='original') or t.startswith('jepa') for s in seeds[t]]
    print(f'{mode:7} {base:8} {sum(x for x,y in pairs):3} -> {sum(y for x,y in pairs):3} of {len(pairs)}    gained {sum(y>x for x,y in pairs):3}    lost {sum(y<x for x,y in pairs):3}')
