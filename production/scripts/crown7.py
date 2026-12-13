"""Extra leaves at the two shoulders of Fengtian Hall, visible in the head-on shot."""
from pathlib import Path
import json,numpy as np
path=Path(__file__).resolve().parents[1]/'assets'
def generate():
 data=np.memmap(path/'city.geo',mode='r',dtype='f').reshape(-1,8)
 cloud=[]
 for name,era,m,first,count,_,low,high in json.loads((path/'city.json').read_text())[0]:
  if era!=1 or m or high[1]<360 or low[1]>635 or high[2]<9:continue
  v=data[first:first+count].reshape(-1,3,8)
  xyz=v[:,:,:3]
  a=v[:,0,6:7].view('B')[:,3]
  x,y,z=xyz.mean(1).T
  screen=abs(x)/np.maximum(1.,y-229)
  sel=(a==16)&(z>9)&(y>360)&(y<635)&(screen>.294)&(screen<.636)
  if sel.any():cloud.append(v[sel])
 t=np.concatenate(cloud)
 A,B,C=t[:,:,:3].transpose(1,0,2)
 areas=np.linalg.norm(np.cross(B-A,C-A),axis=1)*.5
 print('base panels',len(t),float(areas.sum()))
 random=np.random.default_rng(197202)
 # Bias geometry toward the upper silhouette while keeping the same count.
 high=t[:,:,2].mean(1)
 areas*=np.clip((high-9.)/6.,.18,1.)**2.7
 n=13850
 ix=random.choice(len(areas),n,p=areas/areas.sum())
 uv=random.dirichlet([.85,.85,.85],size=n)
 centre=(uv[:,:,None]*t[ix,:,:3]).sum(1)
 colours=t[ix,0,6:7].copy().view('B')[:,:3]
 nrm=(t[ix,:,3:6]*uv[:,:,None]).sum(1)
 nrm[:,2]=np.abs(nrm[:,2])+.1
 nrm/=np.maximum(1e-7,np.linalg.norm(nrm,axis=1,keepdims=True))
 centre+=nrm*random.uniform(.055,.593,(n,1))
 # Two secondary structures diverge from each leaf cluster. Sparse silhouettes, dense shoulders.
 mids=np.repeat(centre,3,axis=0)
 count=len(mids)
 off=random.normal(0,.214,(count,3));off[::3]*=.13
 mids+=off
 nrm=np.repeat(nrm,3,axis=0)
 scale=random.uniform(.152,.358,(count,1))
 scale[::3]*=1.46
 nx=random.uniform(0.,np.pi*2,(count,1))
 rings=np.empty((count,6,3))
 for j in range(4):
  ang=nx+1.57*j+random.normal(.0,.15,(count,1))
  rings[:,j]=np.concatenate([np.cos(ang),np.sin(ang),random.uniform(-.27,.24,(count,1))],1)
 rings[:,4]=np.stack((random.normal(0,.25,count),random.normal(0,.25,count),random.uniform(.77,1.18,count)),1)
 rings[:,5]=-rings[:,4]*.77
 V=mids[:,None,:]+rings*scale[:,None,:]
 N=rings+.51*nrm[:,None,:]+.23
 N/=np.maximum(1e-6,np.linalg.norm(N,axis=2,keepdims=True))
 faces=np.array([(j,(j+1)%4,4) for j in range(4)]+[((j+1)%4,j,5) for j in range(4)])
 F=(faces[None,:,:]+np.arange(count)[:,None,None]*6).reshape(-1,3)
 shade=np.clip(np.repeat(colours,3,axis=0)*random.uniform(.92,1.211,(count,1))+[7,8,5],21,199).astype('B')
 out=np.zeros((count,6,8),'f');out[:,:,:3]=V;out[:,:,3:6]=N;out[:,:,6:7].view('B')[:,:,:3]=shade[:,None,:]
 out[:,:,6:7].view('B')[:,:,3]=16
 np.savez_compressed(path/'crown7.npz',xyz=V.astype('f').reshape(-1,3),f=F.astype('i'),c=shade)
 out.reshape(-1,8)[F].tofile(path/'crown7.bin')
 print(len(F),'triangles',len(V)*6,'vertices',flush=True)
def build_blender():
 import bpy
 d=np.load(path/'crown7.npz')
 m=bpy.data.meshes.new('殿庭两侧 · 林冠细枝');m.from_pydata(d['xyz'].tolist(),[],d['f'].tolist());m.update()
 o=bpy.data.objects.new('殿庭远树 · 正面镜头细枝',m)
 bpy.context.scene.collection.objects.link(o)
 colors=np.repeat(d['c'].astype('f')/255.,8,axis=0)
 att=m.attributes.new(name='叶色',type='FLOAT_COLOR',domain='FACE')
 att.data.foreach_set('color',np.c_[colors**2.2,np.ones(len(colors),'f')].ravel())
 ma=bpy.data.materials.new('叶片 · 青黄');ma.use_nodes=True
 v=ma.node_tree.nodes.new('ShaderNodeAttribute');v.attribute_name='叶色'
 b=next(n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 ma.node_tree.links.new(v.outputs['Color'],b.inputs['Base Color']);m.materials.append(ma)
 m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),'?'))
 for frame,hidden in [(1,True),(1873,False),(2089,True)]:
  o.hide_viewport=o.hide_render=hidden
  o.keyframe_insert('hide_render',frame=frame);o.keyframe_insert('hide_viewport',frame=frame)
 print('Crown mesh',len(m.polygons),'triangles')
if __name__=='__main__':generate()
