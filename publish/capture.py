"""Record a matched trial from the frozen experiment, checking its archived diagnostics."""
import json,sys
from pathlib import Path
import numpy as np
from follow import study
from benchmark.scene import Scene
from align import center

def capture(seed,folder):
    cases=study.cases([next(row for row in study.layouts() if row['seed']==seed)])
    expected={r['policy']:r for r in map(json.loads,Path('follow/confirm.jsonl').read_text().splitlines()) if r['seed']==seed and r['mode']=='slip'}
    folder.mkdir(exist_ok=True,parents=True)
    base_step,base_see=Scene.step,Scene.see
    for arm in ('held','aligned'):
        positions=[]; cameras=[]; views=[]
        def step(s,ctrl):
            base_step(s,ctrl)
            if s.steps%5==1: positions.append(s.d.qpos.copy())
        def see(s,camera=0):
            im=base_see(s,camera)
            cameras.append([s.steps,camera,*center(im)])
            views.append(im.copy())
            return im
        Scene.step,Scene.see=step,see
        try:res=study.run(next(j for j in cases if j[1:3]==('slip',arm)))
        finally:Scene.step,Scene.see=base_step,base_see
        target=expected[arm]
        assert res.keys()==target.keys()
        for k,v in res.items():
            if isinstance(v,float):assert abs(v-target[k])<1e-6,(k,v,target[k])
            else:assert v==target[k],(k,v,target[k])
        print(seed,arm,res,flush=True)
        np.savez_compressed(folder/(arm+'.npz'),q=positions,events=cameras,images=views)
if __name__=='__main__':
    capture(int(sys.argv[1]),Path(sys.argv[2]))
