"""Sample sole contacts and intersections of boot vertices and the lower robe.
Assumes the robe is radial per height, unlike a general physics solver. Results
are diagnostic samples, not a claim of zero collision across the movie."""
import numpy as np,sys,json
from pathlib import Path
import actors,rig4
from geo import Geometry
class Capture(Geometry):
    def __init__(self):super().__init__(); self.boots={}
    def mesh(self,name,v,f,col,kind=0,smooth=False,part='body'):
        if name=='袍身 · 下摆':self.s=np.asarray(v)
        if name=='皂靴':self.boots[part]=np.asarray(v)

def deformed(P,part,pose):
    out=np.zeros_like(P)
    for j,w in rig4.weights(part,P).items():
        out+=w[:,None]*(P@pose[j,:3,:3].T+pose[j,:3,3])
    return out

def inside(shell,points):
    # Distance of boot from a piecewise interpolated radial profile. Pointwise
    # interpolation of the measured shell is not an exact mesh intersection.
    ring,seg,_=shell.shape
    r=np.linalg.norm(shell[:,:,:2],axis=2)
    phi=np.unwrap(np.arctan2(shell[:,:,1],shell[:,:,0]),axis=1)
    ang=np.arctan2(points[:,1],points[:,0])
    z=[];rad=[]
    for layer in range(ring):
        si=phi[layer].argsort()
        aa=phi[layer,si];a0=aa[0]
        a=np.r_[aa,a0+np.pi*2];ip=np.r_[si,si[0]]
        b=(ang-a0)%(np.pi*2)+a0
        rad.append(np.interp(b,a,r[layer,ip]))
        z.append(np.interp(b,a,shell[layer,ip,2]))
    rad=np.asarray(rad);z=np.asarray(z)
    rows=np.clip(np.sum(z<points[:,2],axis=0)-1,0,len(z)-2)
    sel=np.arange(len(rows))
    u=(points[:,2]-z[rows,sel])/(z[rows+1,sel]-z[rows,sel])
    depth=np.linalg.norm(points[:,:2],axis=1)-(1.-u)*rad[rows,sel]-u*rad[rows+1,sel]
    return np.where((u>=0)&(u<=1),depth,-1.)

def inspect(prefix):
    paths=json.loads(Path(prefix+'.walk.json').read_text())
    total=0;peak_support=0;all_drifts=[];maximum=0.
    for i,v in ((0,0),(6,0),(7,0),(8,0),(16,1),(25,2),(27,2),(30,1),(35,1),(36,1),(37,1),(78,1)):
        g=Capture();g.group('x',1,i)
        actors.build(g,v,int(i>0))
        walk=actors.Walk(i,paths[i])
        shift={"queue":23,"late":17}.get(walk.mode,11)
        times=np.linspace(walk.a,min(walk.a+3.2,walk.b),50)
        times=np.r_[times,np.linspace(.5*(walk.a+walk.b),.5*(walk.a+walk.b)+1.7,40),np.linspace(walk.b-2,walk.b,30)]
        worst=-1.;worst_t=0.;nb=0;clearance=3.
        start=t0=0.
        for sec in times:
            q,w=walk.timing(sec)
            d=walk.distance(q)
            z,m=walk.foundation(d)
            centre=np.array([walk.x-np.sin(walk.r)*d,walk.y+np.cos(walk.r)*d,z])
            pose=walk.pose(sec)
            posed=pose.copy();posed[:,:3,3]-=centre
            skirt=deformed(g.s,2,posed).reshape(-1,136 if not i else 38,3)
            clearance=min(clearance,skirt[:,:,2].min())
            for side,j in enumerate(('left','right')):
                P=deformed(g.boots[j],side,posed)
                # Only the lowest 12 rings of the high resolution skirt overlap
                # the boots. Sloped surfaces may require additional layers.
                depth=inside(skirt[:13],P)
                nb+=np.sum(depth>.001)
                if depth.max()>worst:worst=depth.max();worst_t=sec;detail=P[np.argmax(depth)]
        # Fixed points on the flat support sole in the non-rolling interval.
        drifts=[]
        for side in range(2):
            span=None
            for sec in np.arange(walk.a,walk.b,1/24.):
                q,w=walk.timing(sec)
                u,*_=walk.step(q,1 if side else -1)
                if .10<u<.42:
                    q=(walk.pose(sec)[side]@np.array([.088 if side else -.088,0.,0.,1.]))[:3]
                    if span is not None:drifts.append(np.linalg.norm(q-span))
                    span=q
                else:span=None
        all_drifts.extend(drifts)
        print(f'actor {i:02d} skirt low {1000*clearance:.1f} mm, exterior boot samples >1mm {nb} worst {1000*worst:.1f} mm at film {worst_t+shift:.3f} s, vertex {np.round(detail,3)}',flush=True)
        maximum=max(maximum,worst)
        total+=nb
    print(f'Support sole samples {len(all_drifts)}, max world-space support drift {max(all_drifts)*1000:.8f} mm')
    print(f'Exterior samples >1mm {total}, maximum {maximum*1000:.1f} mm')
if __name__=='__main__':inspect(sys.argv[1])
