"""Review every recorded pair and reproduce the statistical summary offline."""
import json,csv,math,sys
from pathlib import Path
from collections import Counter
import numpy as np
from study import layouts,cases
base=Path(__file__).resolve().parent
rows=[json.loads(l) for l in (base/'confirm.jsonl').read_text().splitlines()]
trials=layouts()
assert len(trials)==len(set(t['seed'] for t in trials))==500
expected=cases(trials)
assert len(expected)==5800==len(rows)
index={(r['seed'],r['mode'],r['policy']):r for r in rows}
assert len(index)==len(rows)
for trial,mode,policy,angles in expected:
    r=index[trial['seed'],mode,policy]
    assert r['task']==trial['task'] and r['angles']==angles and type(r['success'])==bool
    if 'frames' in r: assert r['observations']==r['frames']
    if mode=='nominal':assert r['measured']==[None,None]
    elif mode=='slip':
        assert r['measured']==[([5,0] if x else None) for x in r['observations'][1:]]
    else:
        assert r['measured']==([[0,1.25]]*2 if mode=='tilt' else [[int(mode[0]),0]]*2)
print('Complete records',len(index),'errors included',Counter(r.get('error') for r in rows if 'error' in r))
def paired(mode,before='original',after='aligned',letters=False):
    chosen=[t for t in trials if not letters or t['task'].startswith('jepa')]
    tasks=sorted(set(t['task'] for t in chosen))
    def outcomes(t):
        return [int(index[t['seed'],mode,p]['success']) for p in (before,after)]
    def counts(pairs):
        return dict(n=len(pairs),baseline=sum(x for x,y in pairs),aligned=sum(y for x,y in pairs),
                    gained=sum(x<y for x,y in pairs),lost=sum(x>y for x,y in pairs))
    groups=[[outcomes(t) for t in chosen if t['task']==task] for task in tasks]
    result=counts([outcomes(t) for t in chosen])
    result['by_task']={k:counts(v) for k,v in zip(tasks,groups)}
    delta=np.diff(np.asarray(groups),axis=2).squeeze(2)
    rng=np.random.default_rng(1108)
    diffs=np.zeros(20000)
    for v in delta:diffs+=v[rng.integers(len(v),size=(len(diffs),len(v)))].sum(axis=1)
    result['change_pp']=(result['gained']-result['lost'])*100/len(chosen)
    result['ci95_pp']=[round(float(a),2) for a in np.percentile(100*diffs/len(chosen),[2.5,97.5])]
    d=result['gained']+result['lost']
    result['mcnemar_p']=min(1,2*sum(math.comb(d,i) for i in range(min(result['gained'],result['lost'])+1))/2**d)
    return result
report={k:paired(k,letters=k=='slip') for k in ('nominal','2mm','5mm','8mm','tilt','slip')}
for mode in ['5mm','slip']:report[mode+'_held']=paired(mode,'held',letters=True)
for k,v in report.items():
    print(k,*[v[n] for n in ('baseline','aligned','n','gained','lost','change_pp','ci95_pp','mcnemar_p')])
for p in ('original','held','aligned'):
    obs=[r for r in rows if r['mode']=='slip' and r['policy']==p]
    print('saw slip',p,sum(max(r['observations'][1:])>1 for r in obs),len(obs))
(base/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
with open(base/'pairs.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['task','layout','seed','condition','original','aligned','held'])
    for i,t in enumerate(trials):
        for mode in ['nominal','2mm','5mm','8mm','tilt','slip']:
            if (t['seed'],mode,'original') not in index:continue
            w.writerow([t['task'],i,str(t['seed']),mode,*[index.get((t['seed'],mode,p),{}).get('success','') for p in ('original','aligned','held')]])
