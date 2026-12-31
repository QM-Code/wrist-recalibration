from pathlib import Path
from follow import study
from benchmark.scene import Scene
import time,sys
import numpy as np
import mujoco as mj
from PIL import Image

def setup(seed):
    global s,cam,renderer,clips,folder
    folder=Path('publish')/str(seed)
    s=Scene(next(row for row in study.layouts() if row['seed']==seed))
    cam=mj.MjvCamera()
    mj.mjv_defaultCamera(cam)
    cam.lookat[:]=[0,0.006,0.025]
    cam.distance=.632
    cam.azimuth=90
    cam.elevation=-76
    s.m.vis.quality.shadowsize=1024
    s.m.vis.quality.offsamples=2
    s.m.vis.headlight.ambient[:]=.42
    s.m.vis.headlight.diffuse[:]=.5
    renderer=mj.Renderer(s.m,height=448,width=672)
    clips=[np.load(folder/(p+'.npz'))['q'] for p in ('held','aligned')]

def frame(side,i):
    s.d.qpos[:]=clips[side][min(len(clips[side])-1,i)]
    mj.mj_forward(s.m,s.d)
    renderer.update_scene(s.d,camera=cam)
    renderer.scene.lights[1].diffuse[:]=.4
    return Image.fromarray(renderer.render())
if __name__=='__main__':
    setup(int(sys.argv[1]))
    for k in (0,1):
        for i in (0,460,1440,9999):
            t=time.time()
            frame(k,i).save(folder/f'preview{k}-{i}.jpg',quality=95)
            print(round(time.time()-t,2))
        print(np.load(folder/(('held','aligned')[k]+'.npz'))['events'][:7])
    renderer.close()
