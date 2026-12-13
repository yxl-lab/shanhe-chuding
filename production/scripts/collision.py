"""Sweep the actual camera eye against architectural triangles and check actor clearance.
The broad phase culls batches and triangles with AABBs. Narrow phase tests segments."""
import numpy as np,json
meta,ids=json.load(open('assets/city.json'))
P=np.memmap('assets/city.geo','f','r').reshape(-1,8)
camera=np.fromfile('assets/city.cam','f').reshape(-1,7)
observed=[]
from track import starts
times=sorted(starts+[15.5,138])
cuts=[(int(a*24),int(b*24),2 if a<15.5 or a>=138 else 1)for a,b in zip(times,times[1:])]
import sys
if '--second' in sys.argv:
 alt=np.fromfile('assets/city.alt','f').reshape(3600,8)
 mask=alt[:,7]>0
 edges=np.flatnonzero(np.diff(np.r_[0,mask.astype(int),0]))
 cuts=[]
 for j,k in edges.reshape(-1,2):
  change=j+int(alt[j:k,7].argmax())
  era=2 if change<372 or change>=3312 else 1
  cuts+=[(j,change,era),(change,k,era)]
 camera=alt[:,:7]
for a,b,era in cuts:
 print('shot frames',a,b-1)
 for j in range(a,b-1,24):
  seg=camera[j:min(j+25,b),:3].astype('d')
  mi=seg.min(axis=0);ma=seg.max(axis=0)
  for name,p,m,i,n,s,low,high in meta:
   if m or (p and p!=era) or any(mi>high) or any(ma<low):continue
   V=P[i:i+n,:3].reshape(-1,3,3)
   mask=np.ones(len(V),dtype=bool)
   for h in range(3):
    y=V[:,:,h]
    mask &= ~( ((y[:,0]<mi[h])&(y[:,1]<mi[h])&(y[:,2]<mi[h]))|((y[:,0]>ma[h])&(y[:,1]>ma[h])&(y[:,2]>ma[h])) )
   vs=V[mask].astype('d')
   if not len(vs):continue
   tri=vs[:,0];e1=vs[:,1]-tri;e2=vs[:,2]-tri
   for k,(s0,s1) in enumerate(zip(seg,seg[1:])):
    ray=s1-s0
    pv=np.cross(ray,e2);det=(pv*e1).sum(axis=1);inv=np.where(np.abs(det)>1e-10,1/np.where(det==0,1,det),0)
    tv=s0-tri;u=inv*(tv*pv).sum(axis=1);qv=np.cross(tv,e1);v=inv*(qv*ray).sum(axis=1)
    t=inv*(qv*e2).sum(axis=1)
    if ((u>=0)&(v>=0)&(u+v<=1)&(t>0)&(t<=1)).any():
     observed.append((j+k,name))
print('camera path crossings',len(observed),observed)
A=np.memmap('assets/city.ani','f','r').reshape(3600,-1,4,4)
people=[i+1 for i,(actor,part) in enumerate(ids) if part=='body']
p=A[:,people,3,:3];m=np.linalg.norm(p[:,:,:2]-camera[:,None,:2],axis=2)
m[camera[:,2:3]-p[:,:,2]>2.1]=100
if '--second' in sys.argv:m[alt[:,7]<=0]=100
m[:372]=100;m[3312:]=100
f,i=np.unravel_index(m.argmin(),m.shape)
print('closest actor centre when eye below hat+margin',m[f,i], 'metres at',f/24,'seconds, actor',i)
print('distance below 1.10m',np.sum(m<1.1))
