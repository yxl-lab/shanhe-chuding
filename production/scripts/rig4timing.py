"""Check the hero's first 26 stance starts against the V7 score and
estimate sliding from actual serialized .ani matrices in flat-foot support.
For an isolated analytical trial before export, pass --timing-only.
"""
import sys,json,math
from pathlib import Path
import numpy as np
from actors import Walk

def crossing(walk,phase):
    lo=walk.a;hi=walk.b
    for _ in range(42):
        middle=(lo+hi)/2
        if walk.timing(middle)[0]<phase:lo=middle
        else:hi=middle
    return (lo+hi)*.5

def run(prefix,skip=False):
    paths=json.loads(Path(prefix+'.walk.json').read_text())
    walk=Walk(0,paths[0])
    print('Hero contact onsets at 24fps. Source cue positions conformed +11 s for the 150 s cut.')
    offsets=[]
    for i in range(26):
        target=29+i/1.7+.008*math.sin(i*.78)
        hit=11+crossing(walk,.5*(i+1))
        offsets.append(24*(hit-target))
        print(f'{i+1:02d}  {"L" if i%2==0 else "R"}  shoe {hit:.4f} s   score {target:.4f} s   delta {offsets[-1]:+.3f} frames')
    print(f'Contact error, max {max(map(abs,offsets)):.3f} frame, median absolute {np.median(np.abs(offsets)):.3f} frame')
    assert max(map(abs,offsets))<.5
    if skip:return
    A=np.memmap(prefix+'.ani','<f4','r').reshape(3600,-1,4,4).transpose(0,1,3,2)
    assert A.shape==(3600,1117,4,4)
    maxdist=0.
    samples=0
    persons=0
    for i,path in enumerate(paths):
        w=Walk(i,path)
        if w.mode=='still':continue
        persons+=1
        a,b=(350,864) if i==0 else (1230,2000) if w.mode=='queue' else (340,1416)
        ticks=range(max(a,math.ceil(w.a*24)),min(b,math.ceil(w.b*24)))
        shift=24*({"queue":23,"late":17}.get(w.mode,11))
        phases=np.array([w.timing(f/24.)[0] for f in ticks])
        for side in range(2):
            u=(phases+(.5 if not side else 0.))%1.
            active=(u>.10)&(u<.42)
            pair=active[:-1]&active[1:]
            x=.088 if side else -.088
            foot=A[ticks.start+shift:ticks.stop+shift,i*6+1+side,:3,:]
            contact=foot@np.array([x,0.,0.,1.])
            drift=np.linalg.norm(np.diff(contact,axis=0),axis=1)[pair]
            samples+=len(drift)
            maxdist=max(maxdist,max(drift,default=0.))
    print(f'Flat sole each frame from .ani, {persons} walking actors, {samples} frame pairs, maximum drift {1000*maxdist:.5f} mm')
    assert maxdist<.00015
if __name__=='__main__':
    run(sys.argv[1],'--timing-only' in sys.argv)
