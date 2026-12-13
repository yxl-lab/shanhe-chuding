import os,sys,json,struct,math,random
import numpy as np
from math import sin,cos,pi
from collections import defaultdict
I=np.eye(4)
def tr(x=0,y=0,z=0,r=0,s=1):
 c=cos(r)*s;b=sin(r)*s
 return np.array([[c,-b,0,x],[b,c,0,y],[0,0,s,z],[0,0,0,1.]])
def unit(a):
 return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-16)
def rgb(c):
 return tuple(bytes.fromhex(c.lstrip('#'))) if isinstance(c,str) else tuple(c)
class Geometry:
 def __init__(self):
  self.batches=[];self.anim=[];self.index={};self.groups=[];self.group('World')
 def group(self,name,period=0,actor=-1):
  self.name=name;self.period=period;self.a=actor;self.buckets=defaultdict(lambda: [[],[],[],0]);self.groups.append((name,period,actor,self.buckets))
 def mesh(self,name,vertices,faces,color,kind=0,smooth=False,part='body'):
  V,F,C,i=self.buckets[part,smooth]
  V.extend(vertices)
  F.extend((t[0]+i,t[j]+i,t[j+1]+i) for t in faces for j in range(1,len(t)-1))
  C.extend([(*rgb(color),kind)]*(len(F)-len(C)))
  self.buckets[part,smooth][3]+=len(vertices)
 def box(self,name,center,size,color,kind=0,part='body'):
  x,y,z=center;a,b,c=(v*.5 for v in size)
  self.mesh(name,[(x+u*a,y+v*b,z+w*c)for w in(-1,1)for u,v in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],color,kind,False,part)
 def tube(self,a,b,r,col,k=0,n=10,r2=None):
  if r2 is None:r2=r
  x,y,z=(b[i]-a[i] for i in range(3));h=math.hypot(x,y);l=math.hypot(h,z)
  if l<.00001:return
  u,v=(y/h,-x/h) if h else (1,0)
  dx,dy,dz=-z*v/l,z*u/l,(x*v-y*u)/l
  def p(o,t,w):
   c=cos(2*pi*t/n)*w;s=sin(2*pi*t/n)*w
   return (o[0]+c*u+dx*s,o[1]+c*v+dy*s,o[2]+dz*s)
  verts=[p(o,j,w) for o,w in ((a,r),(b,r2)) for j in range(n)]
  self.mesh('',verts,[(j,(j+1)%n,(j+1)%n+n,j+n)for j in range(n)],col,k,True)
  self.mesh('',verts,[tuple(reversed(range(n))),tuple(range(n,2*n))],col,k)
 def save(self,path,actors,gray=False):
  meta=[];vcount=0;ids={};colors={}
  with open(path+'.geo','wb') as f:
   for name,p,a,buckets in self.groups:
    for (part,smooth),(v,t,col,_) in buckets.items():
     if not t:continue
     if (a,part) not in ids and a>=0:ids[a,part]=len(ids)+1
     m=ids.get((a,part),0)
     v=np.array(v,'f');t=np.array(t,'i');col=np.array(col,'B')
     cross=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
     if not m and not gray:
      valid=np.any(cross!=0,axis=1)
      if not valid.all():
       print('Degenerate triangles removed:',name,len(t)-int(valid.sum()))
       t=t[valid];col=col[valid];cross=cross[valid]
       if not len(t):continue
     norm=unit(cross)
     if smooth:
      vn=np.zeros_like(v)
      for j in range(3):np.add.at(vn,t[:,j],norm)
      norm=unit(vn)[t]
     else:norm=np.repeat(norm[:,None],3,axis=1)
     data=np.empty((len(t),3,8),'f');data[:,:,:3]=v[t];data[:,:,3:6]=norm
     data[:,:,6:7].view('B')[:]=col[:,None,:];data[:,:,7]=m
     if gray:data[:,:,6:7].view('B')[:]=[193,188,179,0]
     data.tofile(f)
     meta.append([name,p,m,vcount,len(t)*3,smooth,v.min(0).tolist(),v.max(0).tolist()])
     vcount+=len(t)*3
     del v,t,data,norm
     for l in buckets[part,smooth][:3]:l.clear()
  json.dump([meta,list(ids.keys())],open(path+'.json','w'),ensure_ascii=False)
  with open(path+'.batch','wb') as f:
   for name,p,m,start,n,sm,low,high in meta:
    f.write(struct.pack('4I6f',p,start,n,m,*low,*high))
  print(path,len(meta),'batches',vcount//3,'triangles',len(ids),'transforms',flush=True)
  return ids
