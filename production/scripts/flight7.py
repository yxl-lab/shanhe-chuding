"""A small flock banking over the void south of the gate. Metres, 24 fps.
The same time samples are exported as triangles to Metal and key shapes to Blender.
"""
from math import sin,cos,pi,exp
from pathlib import Path
import numpy as np
first,last=480,632
# seconds from leading bird, offset in depth, offset in height, span multiplier
birds=[(-.31,1.,-.68,.89),(0,0,0,1.02),(.27,4,-1.14,1.03),(.43,1.2,.35,.96),(.65,-1.7,.66,.88),(.73,4.3,.5,1.02),(1.18,1.2,-1.,1.),(1.57,-.78,.36,.95),(1.69,1.33,-.35,.86)]
def sample(frame):
 pts=[];faces=[]
 for i,(delay,dy,dz,size) in enumerate(birds):
  t=frame/24.-22.73-delay
  phase=(frame/24.)*(3.33+.24*sin(2.18*i))*2*pi+2.17*i
  stroke=min(1.,max(.055,.77+.65*sin(2.63*t+.82*i)))
  speed=14.43+.23*cos(i)
  x=5.1+speed*t
  y=-35.8+dy+.52*t*t+.89*t
  z=19.5+dz+1.34*sin(1.25*t+.17*i)+.088*t*t-.045*stroke*sin(phase-.32)
  bank=.21+.36*sin(t*1.58+i*.96)
  yaw=.07+.079*t
  pitch=.129*cos(1.25*t+.17*i)
  def v(a,b,h):
   h+=a*pitch
   d=b*cos(bank)-h*sin(bank)
   pts.append((x+size*(a*cos(yaw)-d*sin(yaw)),y+size*(d*cos(yaw)+a*sin(yaw)),z+size*(h*cos(bank)+b*sin(bank))))
   return len(pts)-1
  def join(p,q,n):
   for j in range(n):
    u=(j+1)%n
    faces.extend([(p+j,p+u,q+u),(q+u,q+j,p+j)])
  # Slender thorax, nape, crown and beak
  prev=-1
  for a,b,h in [(-.22,.019,-.002),(-.087,.052,0),(.012,.068,.001),(.113,.054,.012),(.143,.043,.034),(.187,.031,.031),(.235,.002,.019)]:
   st=len(pts)
   for j in range(7):v(a,b*cos(j*2*pi/7),h+.93*b*sin(j*2*pi/7))
   if prev>=0:join(prev,st,7)
   prev=st
  for sign in (-1,1):
   faces.append((v(-.1,0,0),v(-.334,sign*.085,.009),v(-.32,0,.014)))
   prev=-1
   for w,mid,rise,chord in [(.023,.003,.0,.192),(.139,.005,.014,.206),(.232,.024,.024,.178),(.313,.011,.019,.151),(.428,-.04,.01,.105),(.511,-.092,.001,.055),(.545,-.137,0,.005)]:
    angle=.18+stroke*.745*sin(phase-.9*w)+.053*sign
    elbow=w-.225 if w>.225 else 0
    tip=angle-.324+stroke*.36*sin(phase-1.26)
    yy=sign*((w-elbow)*cos(angle)+elbow*cos(tip))
    zz=(w-elbow)*sin(angle)+elbow*sin(tip)+rise
    st=len(pts)
    for a,h in ((.48,.0),(.15,.083),(-.5,-.017),(.1,-.046)):
     v(mid+chord*a,yy,zz+chord*(h+a*.19*stroke*cos(phase)))
    if prev>=0:join(prev,st,4)
    prev=st
 return np.array(pts,'f'),np.array(faces,'i')
def emit():
 dt=np.dtype([('xyz','3f'),('n','3f'),('col','4u1'),('id','f')])
 with open('assets/flight7.bin','wb') as f:
  for id in range(first,last):
   p,faces=sample(id);v=p[faces]
   n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-12)
   a=np.zeros(len(faces)*3,dtype=dt);a['xyz']=v.reshape(-1,3);a['n']=n.repeat(3,axis=0);a['col']=[49,43,42,0]
   a.tofile(f)
 print(len(faces),'triangles',len(p),'points',last-first,'time samples',Path('assets/flight7.bin').stat().st_size)
def build_blender():
 import bpy
 p,faces=sample(first)
 m=bpy.data.meshes.new('九只飞鸟 · 羽翼');m.from_pydata(p.tolist(),[],faces.tolist());m.update()
 o=bpy.data.objects.new('午门上空 · 归鸟',m);bpy.context.scene.collection.objects.link(o)
 ma=bpy.data.materials.new('岩灰色 · 飞羽');ma.diffuse_color=(.034,.024,.022,1.);m.materials.append(ma)
 o['时间']='20–26 秒，独立绝对形态键，每格 1/24 秒，演绎。'
 for id in range(first,last):
  k=o.shape_key_add(name='飞行 %04d'%(id+1),from_mix=False)
  if id==first:m.shape_keys.use_relative=False
  else:k.data.foreach_set('co',sample(id)[0].ravel())
  k.interpolation='KEY_LINEAR'
  m.shape_keys.eval_time=k.frame;m.shape_keys.keyframe_insert('eval_time',frame=id+1)
 for frame,hidden in [(1,True),(first+1,False),(625,True)]:
  o.hide_render=hidden;o.hide_viewport=hidden
  o.keyframe_insert('hide_render',frame=frame);o.keyframe_insert('hide_viewport',frame=frame)
if __name__=='__main__':emit()
