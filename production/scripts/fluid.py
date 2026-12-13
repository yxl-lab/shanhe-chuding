"""Blender native Mantaflow FLIP shot tank, with abutments cut from the bridge ellipses."""
import bpy,sys,math,os,time,json,random
from pathlib import Path
from math import sin,cos,pi
root=Path(__file__).resolve().parent.parent
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0]; res=int(args[1]); end=int(args[2]); output=root/args[3]
output.mkdir(exist_ok=True,parents=True);os.chdir(root)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;s.frame_start=1;s.frame_end=end;s.render.fps=24;s.unit_settings.system='METRIC'
s.render.threads_mode='FIXED';s.render.threads=4
def select(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def obj(name,v,faces):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],faces);mesh.update()
 o=bpy.data.objects.new(name,mesh);s.collection.objects.link(o);return o
def block(name,p,d):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=name;o.dimensions=d
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return o
def modifier(o,kind):
 select(o);m=o.modifiers.new('Mantaflow · '+kind,'FLUID');m.fluid_type=kind;bpy.context.view_layer.update()
 if kind!='DOMAIN':o.display_type='WIRE';o.hide_render=True
 return m
def flow(o,v):
 m=modifier(o,'FLOW');q=m.flow_settings;q.flow_type='LIQUID';q.flow_behavior='GEOMETRY'
 q.use_initial_velocity=(mode=="river");q.velocity_coord=v;q.surface_distance=0.;return q
def solid(o):
 q=modifier(o,'EFFECTOR').effector_settings;q.effector_type='COLLISION';q.surface_distance=.0
def basin(name,x,y,w,h,bottom,fn,nx,ny):
 V=[];F=[]
 for j in range(ny+1):
  for i in range(nx+1):
   u=x+w*(i/nx-.5);v=y+h*(j/ny-.5)
   V.append((u,v,fn(u,v)))
   if i*j:
    k=len(V)-1;F.append((k-nx-2,k-nx-1,k,k-1))
 l=len(V)
 V.extend([(a,b,bottom)for a,b,c in V])
 F.extend([tuple(k+l for k in reversed(f))for f in F])
 perimeter=list(range(nx))+[j*(nx+1)+nx for j in range(ny)]+[ny*(nx+1)+i for i in range(nx,0,-1)]+[j*(nx+1) for j in range(ny,0,-1)]
 for i,b in enumerate(perimeter):
  a=perimeter[i-1];F.append((a,a+l,b+l,b))
 return obj(name,V,F)
def river():
 # A local section runs past the easternmost arch. Leave the outer strip for damping at extraction.
 centre=(33,39,-1.75);dims=(24.,18.,3.5)
 def level(x,y):
  return -1.78+.085*sin(x*1.95-y*.32)+.036*cos(3.31*y+x*1.28)+.036*sin(1.1*y+x*.63)+.031*cos(3.7*x-y*3.3)
 flow(basin('01 初始水体 · 微风长波',33,39,23.87,16.38,-3.37,level,144,108),(.185,.013,0))
 for k in [-1,1]:
  # masonry follows the intrados at the wetted edges of the east span
  X=28.;n=36
  def intr(i):
   a=i/n*.95;return (39+k*8.50*cos(a),-2.06+2.12*sin(a))
  pp=[(39+k*9.18,-3.7),(39+k*8.5,-3.7)]+[intr(i)for i in range(n+1)]+[(intr(n)[0],.9),(39+k*9.18,.9)]
  if k<0:pp=pp[::-1]
  m=len(pp)
  o=obj('02 东桥 · 水下券脚 '+str(k),[(x,y,z)for x in [25,31]for y,z in pp],[tuple(range(m)),tuple(reversed(range(m,2*m)))]+[(i,i+m,(i+1)%m+m,(i+1)%m)for i in range(m)])
  solid(o)
  solid(block('03 内河岸石 '+str(k),(33.,39+k*8.86,-1.56),(24.8,.72,4.4)))
 # Two submerged footings disturb the passing current.
 for idx,(x,y,z,r) in enumerate(((29.2,46.66,-2.48,.77),(31.73,31.18,-2.53,.83),(25.01,46.99,-2.54,.87))):
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,location=(x,y,z),radius=r)
  o=bpy.context.object;o.name='04 基脚 · 滚石 %d'%idx;solid(o)
 # Submerged oscillating vanes outside the frame keep the flow moving.
 for j in [0,1]:
  x=22.21 if j==0 else 43.83;y=43.1 if j==0 else 36.87
  b=block('05 边界涌浪 '+str(j),(x,y,-2.18),(.48,4.25,1.63))
  solid(b)
  for frame in range(1,end+4,3):
   now=(frame-1)/24
   b.location.x=x+.106*sin(now*4.35+j)+.066*sin(now*6.91)
   b.keyframe_insert(data_path='location',frame=frame)
 return centre,dims
def pool():
 centre=(0.,0.,.0);dims=(1.44,1.44,.31)
 flow(block('01 雨歇 · 积水',(0,0,-.070),(1.407,1.407,.140)),(0,0,0))
 for i,(x,y,z,r) in enumerate([(-.237,-.294,.091,.032),(.13,.125,.119,.025),(-.36,.22,.068,.021)]):
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r,location=(x,y,z))
  o=bpy.context.object;o.name='02 檐下落滴 %d'%i;flow(o,(0,0,-.28))
 return centre,dims
centre,dims=river() if mode=='river' else pool()
if mode=='river':
 for ob in list(s.objects):
  if ob.type=='MESH':
   select(ob);bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS')
   ob.location.x-=33;ob.location.y-=39;ob.location.z+=1.75
   if ob.animation_data:
    for fc in ob.animation_data.action.layers[0].strips[0].channelbag(ob.animation_data.action_slot).fcurves:
     for pt in fc.keyframe_points:pt.co.y+=(-33,-39,1.75)[fc.array_index]
     fc.update()
 centre=(0.,0.,0.)
o=block('00 内五龙桥 · FLIP' if mode=='river' else '00 石础积水 · FLIP',centre,dims)
d=modifier(o,'DOMAIN').domain_settings;d.domain_type='LIQUID';bpy.context.view_layer.update()
d.cache_type='ALL';d.cache_frame_start=1;d.cache_frame_end=end;d.cache_resumable=False
d.resolution_max=res;d.cache_data_format='OPENVDB';d.cache_mesh_format='BOBJECT';d.simulation_method='FLIP';d.flip_ratio=.86 if mode=='river' else .38
d.particle_randomness=.055;d.use_mesh=True;d.mesh_scale=2 if mode=="river" else 1;d.mesh_generator='IMPROVED'
d.mesh_smoothen_pos=2;d.mesh_smoothen_neg=2;d.mesh_particle_radius=1.72
d.time_scale=.714 if mode=='river' else .23
d.timesteps_min=1 if mode=="river" else 2;d.timesteps_max=5;d.cfl_condition=2.
d.cache_directory=str(output/'cache');d.use_collision_border_top=False
d.use_collision_border_left=True;d.use_collision_border_right=True
s.frame_set(1);select(o)
mat=bpy.data.materials.new('水 · IOR 1.333');mat.use_nodes=True
p=mat.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.085,.187,.16,1);p.inputs['Roughness'].default_value=.071;p.inputs['IOR'].default_value=1.333;p.inputs['Transmission Weight'].default_value=.72
o.data.materials.append(mat)
bpy.ops.object.shade_smooth()
meta=dict(mode=mode,res=res,centre=centre,dims=dims,frames=end,rate=24,scale=d.time_scale,method=d.simulation_method,mesh_scale=d.mesh_scale)
(output/'domain.json').write_text(json.dumps(meta,indent=2))
s['流体']='原生 FLIP 液体域，原位网格位于 cache/mesh，1 帧为起始状态。'
path=output/(mode+'.blend');bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
d.cache_directory='//cache';bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
start=time.time();print('BAKE START',meta,d.cache_directory,flush=True)
print('BAKE RESULT',bpy.ops.fluid.bake_all(),round(time.time()-start,2),flush=True)
print('Flags',d.has_cache_baked_mesh,d.has_cache_baked_data,flush=True)
s.frame_set(min(6,end));ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
print('test mesh',len(ev.data.vertices),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
