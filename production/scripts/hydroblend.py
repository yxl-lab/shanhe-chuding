"""Embed all resampled Mantaflow surfaces in the shot file as editable absolute keys.

The BOBJ samples in capture.py lie at cell centres. The source sheets in
watermesh.py are in world metres. Blender frame 1 equals movie frame index 0.
No handlers, external caches or Python execution are needed for playback.
"""
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
# storage order is [time, y, x]. Starts use zero-based movie frames.
SURFACES = {
    '内河 FLIP': ('river', (204, 288, 384), (33., 39.), (24., 18.), (1212,)),
    '石洼 FLIP': ('pool', (104, 224, 224), (-36., 327.), (1.44, 1.44), (1, 3420)),
}


def sample_grid(which, xy, dims, span, centre):
    """Build one bilinear stencil. River taps wrap in the damped boundary."""
    h,w=dims
    uv=(xy-np.asarray(centre,'f'))/np.asarray(span,'f')+.5
    pos=uv*np.array([w,h],'f')-.5
    base=np.floor(pos).astype(np.int32)
    a,b=(pos-base).astype('f').T
    x,y=base.T
    if which=='river':
        x0,x1=x%w,(x+1)%w
        y0,y1=y%h,(y+1)%h
    else:
        x0,x1=x.clip(0,w-1),(x+1).clip(0,w-1)
        y0,y1=y.clip(0,h-1),(y+1).clip(0,h-1)
    def interp(frame):
        z=frame.astype(np.float32)
        lo=z[y0,x0]*(1-a)+z[y0,x1]*a
        hi=z[y1,x0]*(1-a)+z[y1,x1]*a
        return lo*(1-b)+hi*b
    return interp


def embed(ob, label, curve):
    if label not in SURFACES:
        return 0
    which,shape,centre,span,starts=SURFACES[label]
    src=ROOT/'assets'/'flow'/(which+'.f16')
    assert src.stat().st_size==np.prod(shape)*2, f'Incomplete FLIP cache: {src}'
    frames=np.memmap(src,dtype='<f2',mode='r',shape=shape)
    mesh=ob.data
    co=np.empty((len(mesh.vertices),3),np.float32)
    mesh.vertices.foreach_get('co',co.ravel())
    xy=co[:,:2]+np.asarray(ob.location[:2],np.float32)
    datum=co[:,2].copy()
    sample=sample_grid(which,xy,shape[1:],span,centre)
    # Keep the authored mesh planar. The first absolute key is actual sample
    # 0001, and every subsequent shape is specified independently of the basis.
    times=[]
    for i,grid in enumerate(frames):
        key=ob.shape_key_add(name='FLIP · %04d'%(i+1),from_mix=False)
        if not i:
            keys=mesh.shape_keys
            keys.use_relative=False
            keys.name=label+'  ·  逐帧水面'
        key.interpolation='KEY_LINEAR'
        co[:,2]=datum+sample(grid)
        if not np.isfinite(co[:,2]).all():
            raise ValueError(f'Nonfinite displacement {which} {i+1}')
        key.data.foreach_set('co',co.ravel())
        times.append(key.frame)
    assert len(keys.key_blocks)==shape[0] and np.all(np.diff(times)>0)
    # Match the movie's zero-based lookup, including the return leg after
    # second 59. Reuse the same 204 sculptable river keys on either leg.
    frame_id=np.arange(3600)
    if which=='river':
        last=shape[0]-1
        index=last-np.abs((frame_id-starts[0])%(2*last)-last)
    else:
        index=np.clip(frame_id-np.where(frame_id<3408,starts[0],starts[1]),0,shape[0]-1)
    # Absolute key times in Blender drift slightly from multiples of ten.
    # Use each key's own float32 time, dropping only the interiors of holds.
    changes=np.diff(index)!=0
    picks=np.flatnonzero(np.r_[True,changes]|np.r_[changes,True])
    curve(keys,'eval_time',picks+1,np.asarray(times)[index[picks]])
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),bool))
    mesh.update()
    ob['水面缓存']=which
    ob['流体帧数']=shape[0]
    ob['起始帧']=', '.join(str(n+1) for n in starts)
    ob['采样说明']='原生 FLIP 网格的上表面，中心采样，双线性插值。绝对形态键以米为单位。'
    ob['水面标高 m']=float(ob.location.z)
    print('Embedded FLIP',which,shape[0],'samples on',len(mesh.vertices),'vertices, starts',ob['起始帧'],flush=True)
    return shape[0]
