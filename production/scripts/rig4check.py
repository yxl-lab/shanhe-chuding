"""Open the completed .blend in background mode and compare real evaluated mesh
vertices and bone matrices with the .ani data and the Metal weight formula.
Usage: Blender -b blender/山河初定.blend --python-exit-code 1 --python scripts/rig4check.py -- assets/city
"""
import bpy,sys,os
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
os.chdir(root)
from rig4 import BONES,weights
prefix=sys.argv[sys.argv.index('--')+1]
ani=np.memmap(prefix+'.ani','<f4','r').reshape(3600,-1,4,4).transpose(0,1,3,2)
scene=bpy.context.scene
actors={ob['人物序号']:ob for ob in bpy.data.objects if ob.type=='ARMATURE' and '人物序号' in ob}
assert len(actors)==93 and len({obj.data.as_pointer() for obj in actors.values()})==2
bound=[ob for ob in bpy.data.objects if ob.type=='MESH' and ob.parent and ob.parent.type=='ARMATURE']
assert all(any(mod.type=='ARMATURE' and mod.object==ob.parent for mod in ob.modifiers) for ob in bound)
assert all(len(ob.pose.bones)==14 and ob.animation_data.action for ob in actors.values())
print('Armatures',len(actors),'bones each',len(BONES),'rigged mesh objects',len(bound))
print('Left/right shin = analytic solve. Thigh = auxiliary parent. Deformation = linear blend.')
rest=np.array([np.array(actors[0].data.bones[name].matrix_local) for name,*_ in BONES[:12]])
rest_inv=np.linalg.inv(rest)
maxmat=maxvertex=0.
checks=points=0
for f in (481,625,646,685,697,703,712,760,901,960,1023,1205,1307,1471,1603,1681,1729,1783,1826,1871,1882,1924,1977,2089,2136,2213,2296,2366,2474,2552,2881):
    scene.frame_set(f)
    deps=bpy.context.evaluated_depsgraph_get()
    local_error=0.;mesh_error=0.
    for i,source in actors.items():
        actor=source.evaluated_get(deps)
        bones=np.array([np.array(actor.pose.bones[name].matrix) for name,*_ in BONES[:12]])
        matrices=np.array(actor.matrix_world)@bones@rest_inv
        goal=ani[f-1,np.r_[6*i+1:6*i+7,559+6*i:565+6*i]]
        local_error=max(local_error,np.max(np.abs(matrices-goal)))
        checks+=12
    selected=(0,6,31,36,45,50,56,64,78,82,92)
    for ob in bound:
        idx=ob.parent['人物序号']
        if idx not in selected:continue
        tag=ob.name.split('  /')[0].split('  ·  ')[-1]
        part=['左靴','右靴','衣摆','衣身','广袖','冠首'].index(tag)
        proc=ob.evaluated_get(deps)
        xyz=np.empty((len(ob.data.vertices),3),'f')
        data=np.empty_like(xyz)
        ob.data.vertices.foreach_get('co',xyz.ravel())
        proc.data.vertices.foreach_get('co',data.ravel())
        transform=np.array(proc.matrix_world)
        result=data@transform[:3,:3].T+transform[:3,3]
        M=ani[f-1,np.r_[6*idx+1:6*idx+7,559+6*idx:565+6*idx]].astype('d')
        ref=np.zeros_like(result)
        for bone,w in weights(part,xyz).items():
            ref+=w[:,None]*(xyz@M[bone,:3,:3].T+M[bone,:3,3])
        mesh_error=max(mesh_error,np.max(np.linalg.norm(ref-result,axis=1)))
        points+=len(ref)
    print(f'frame {f:4d} basis {local_error:.7f}  vertex {mesh_error*1000:.4f} mm',flush=True)
    maxmat=max(maxmat,local_error)
    maxvertex=max(maxvertex,mesh_error)
print('Max errors',maxmat,maxvertex,'of',checks,'bone tests and',points,'vertex tests')
assert maxmat<.0002 and maxvertex<.0002
print('PASS',flush=True)
