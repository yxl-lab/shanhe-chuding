"""Read back the active Blender camera to a separate Metal take. Original film remains intact.
The renderer assumes perspective, a level horizon, X sensor fit and a fixed edit.
The geometry and actor library remain as built by palace.py. Use EEVEE for full Blender edits.
"""
import bpy,sys,math,os
from mathutils import Vector
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent.parent
scene=bpy.context.scene
destination=root/'tmp'/'retake'
destination.mkdir(parents=True,exist_ok=True)
assert scene.frame_start==1 and scene.frame_end==3600
frames=[];handles=[]
original=np.fromfile(root/'assets'/'city.cam',dtype='<f4').reshape(-1,7)
alt=np.fromfile(root/'assets'/'city.alt',dtype='<f4').reshape(-1,8)
secondary=bpy.data.objects.get('摄影机  ·  接镜备用画面')
def read(ob,ref):
    m=ob.matrix_world;eye=m.translation;axis=m.to_quaternion()@Vector((0,0,-1))
    data=ob.data
    if data.type!='PERSP' or data.sensor_fit=='VERTICAL' or abs(data.shift_x)+abs(data.shift_y)>1e-5:raise ValueError('Use a centred horizontal perspective lens')
    if abs((m.to_quaternion()@Vector((1,0,0))).z)>1e-3:raise ValueError('Roll is unsupported in this renderer, please render the camera with EEVEE.')
    dist=float(np.linalg.norm(ref[3:6]-ref[:3]))
    return (*eye,*(eye+axis*dist),math.degrees(2*math.atan(.5*data.sensor_width/data.lens)))
# Re-evaluate the original linked datablocks in a camera-only scene when
# possible. Parent, constraint and driver dependencies require the entire graph.
source=scene
cameras=[x for x in (scene.camera,secondary) if x is not None]
def independent(ob):
    return (not ob.parent and not ob.constraints and
            all(not (q.animation_data and q.animation_data.drivers) for q in (ob,ob.data)))
if bpy.context.window and all(independent(ob) for ob in cameras):
    scene=bpy.data.scenes.new('只读检查  ·  摄影机')
    scene.render.fps=source.render.fps
    scene.frame_end=source.frame_end
    for ob in cameras:scene.collection.objects.link(ob)
    scene.camera=source.camera
    bpy.context.window.scene=scene
    print('Using linked camera objects with their original animation data')
for frame in range(1,3601):
    scene.frame_set(frame)
    graph=bpy.context.evaluated_depsgraph_get()
    p=read(scene.camera.evaluated_get(graph),original[frame-1])
    frames.append(p)
    if secondary:
        aux=secondary.evaluated_get(graph)
        q=read(aux,alt[frame-1])
        handles.append((*q,aux['副画面权重']))
    else:handles.append((*p,0))
    if frame%480==0:print('frame',frame,flush=True)
if scene!=source:
    bpy.context.window.scene=source
    bpy.data.scenes.remove(scene)
for values,extension in [(frames,'cam'),(handles,'alt')]:
    out=np.asarray(values,dtype='<f')
    assert np.all(np.isfinite(out))
    out.tofile(destination/('city.'+extension))
for suffix in ['geo','batch','ani','json','ao','tim']:
    dst=destination/('city.'+suffix)
    if not dst.exists():dst.symlink_to('../../assets/city.'+suffix)
print('Exported camera to',destination)
