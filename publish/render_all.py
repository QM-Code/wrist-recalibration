from multiprocessing import get_context
from pathlib import Path
import render
seed=3790672741548000954

def render_one(job):
    k,i=job
    render.frame(k,i).save(render.folder/'film'/f'{k}-{i}.png')
if __name__=='__main__':
    (Path('publish')/str(seed)/'film').mkdir(exist_ok=True)
    with get_context('spawn').Pool(4,initializer=render.setup,initargs=(seed,)) as pool:
        for i,r in enumerate(pool.imap_unordered(render_one,[(k,i)for k,maximum in enumerate([3650,1880]) for i in range(0,maximum+1,10)])):
            if i%100==0:print(i,flush=True)
