"""Matched wrist camera stress test. All interventions occur on the evaluator side."""
import json, math, random, sys, time, itertools
from multiprocessing import get_context
from pathlib import Path
import numpy as np
from benchmark import scene,generate
from benchmark.scene import Scene, mj
import main, align

def held():
    policy=main.policy()
    shifts={}
    reply=None
    while True:
        try: req=policy.send(reply)
        except StopIteration: return
        reply=yield req
        if type(req)==int and req:
            if req not in shifts: shifts[req]=align.center(reply)
            y,x=shifts[req]
            reply=reply[np.clip(np.arange(240)-y,0,239)[:,None],np.clip(np.arange(320)-x,0,319)]

def layouts(seed=1231313247,n=100):
    return generate.generate(seed,n,0)['train']

def cases(rows):
    jobs=[]
    for row in rows:
        rng=random.Random(row['seed']^0x44837BA012345)
        angles=[rng.random()*math.tau for _ in range(2)]
        letters=row['task'].startswith('jepa')
        for mode in ['nominal','5mm','tilt','2mm','8mm']+(['slip'] if letters else []):
            for policy in ['original','aligned']+(['held'] if letters and mode in ['5mm','slip'] else []):
                jobs.append((row,mode,policy,angles))
    random.Random(137).shuffle(jobs)
    return jobs

def run(job):
    row,mode,policy,angles=job
    seen=[0,0,0]
    offsets=[None,None]
    class Changed(Scene):
        def move(self,i):
            cam=self.m.cam('wrist'+str(i))
            a=angles[i]
            u,v=math.cos(a),math.sin(a)
            if mode=='tilt':
                b=math.radians(1.25)/2
                dq=np.array([math.cos(b),u*math.sin(b),v*math.sin(b),0.])
                mj.mju_mulQuat(cam.quat,cam.quat.copy(),dq)
            else:
                mm=5 if mode=='slip' else int(mode[0])
                cam.pos[:2]+=[mm*.001*u,mm*.001*v]
            cid=cam.id
            old=self.d.cam_xpos[cid].copy()
            R=self.d.cam_xmat[cid].copy().reshape(3,3)
            mj.mj_camlight(self.m,self.d)
            delta=np.linalg.norm(self.d.cam_xpos[cid]-old)*1000
            R2=self.d.cam_xmat[cid].reshape(3,3)
            turn=math.degrees(math.acos(np.clip((np.trace(R.T@R2)-1)/2,-1,1)))
            assert abs(turn-(1.25 if mode=='tilt' else 0))<.001 and abs(delta-(0 if mode=='tilt' else mm))<.001,(delta,turn)
            offsets[i]=[round(float(delta),5),round(turn,5)]
        def __init__(self,*args):
            super().__init__(*args)
            if mode not in ['nominal','slip']:
                for i in range(2):self.move(i)
        def see(self,camera=0):
            seen[camera]+=1
            frame=super().see(camera)
            if mode=='slip' and camera and seen[camera]==1:self.move(camera-1)
            return frame
    scene.Scene=Changed if mode!='nominal' else Scene
    try:
        try:
            result=scene.run(row,dict(original=main.policy,aligned=align.policy,held=held)[policy])
        except (ArithmeticError,ValueError,IndexError) as error:
            result=dict(success=False,error=repr(error))
    finally:scene.Scene=Scene
    return dict(seed=row['seed'],task=row['task'],mode=mode,policy=policy,angles=angles,
                measured=offsets,observations=seen if mode!='nominal' else result.get('frames'),**result)

if __name__=='__main__':
    target,workers=sys.argv[1:3]
    jobs=cases(layouts())
    if target=='probe':jobs=[j for j in cases(layouts(28582,1)) if j[2]=='aligned' and j[1] in ('tilt','slip','5mm')]
    start=time.monotonic()
    with open(target+'.jsonl','x') as f,get_context('fork').Pool(int(workers)) as pool:
        for i,res in enumerate(pool.imap_unordered(run,jobs),1):
            print(json.dumps(res),file=f,flush=True)
            if i%100==0 or i==len(jobs):print(i,round(time.monotonic()-start,1),flush=True)
