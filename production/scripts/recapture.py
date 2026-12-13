"""Write a separate set of baked performance matrices from an edited .blend.
All variants leave the master and the source animation untouched. No file is saved by Blender.
From production/, on a copy of the approved .blend, retake e.g. actor 0 frames 625..1056:
 "$BLENDER" -b -t 2 blender/入朝主角_步态.blend --python-exit-code 1 -P scripts/recapture.py -- 0 625 1056
"""
from pathlib import Path
import os,sys,math,json
import bpy
import numpy as np
from mathutils import Matrix
home=Path(__file__).resolve().parents[1]
os.chdir(home)
sys.path.insert(0,str(home/'scripts'))
from rig4 import BONES
args=sys.argv[sys.argv.index('--')+1:]
who,first,last=map(int,args[:3])
assert 0<=who<93 and 1<=first<=last<=3600
stage=home/'tmp'/'pose'
stage.mkdir(parents=True,exist_ok=True)
source=home/'assets'
for key in ('cam','alt','geo','json','batch','ao','tim'):
    out=stage/('city.'+key)
    original=source/out.name
    if not out.is_symlink() and out.exists():raise RuntimeError(str(out)+' is in use')
    if out.is_symlink():out.unlink()
    out.symlink_to(os.path.relpath(original,stage))
s=bpy.context.scene
assert s.frame_start<=first<=last<=s.frame_end
selected=[o for o in s.objects if o.type=='ARMATURE' and o.get('人物序号',-1)==who]
if who==0 and not selected:selected=[o for o in s.objects if o.type=='ARMATURE' and o.name=='骨架 · 入朝主角']
assert len(selected)==1
rig=selected[0]
ids=[p[0] for p in BONES[:12]]
rest=np.linalg.inv(np.array([np.array(rig.data.bones[n].matrix_local)for n in ids]))
fn=stage/'city.ani'
dest=stage/'recapture.ani.tmp'
if dest.exists():raise FileExistsError(dest)
# Copy-on-write if available. Never access an in-place alias of the source.
import shutil
shutil.copyfile(source/'city.ani',dest)
arr=np.memmap(dest,'f','r+',shape=(3600,1117,4,4)).transpose(0,1,3,2)
cols=np.r_[6*who+1:6*who+7,559+6*who:565+6*who]
change=[]
for f in range(first,last+1):
    s.frame_set(f)
    if '--head-test' in args:
        # Test a temporary Pose Mode edit in memory without modifying any .blend file.
        head=rig.pose.bones['Head']
        head.matrix_basis=head.matrix_basis@Matrix.Rotation(math.radians(-27),4,'Y')
        bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    actor=rig.evaluated_get(dg)
    world=np.array(actor.matrix_world)@np.array([np.array(actor.pose.bones[n].matrix) for n in ids])@rest
    assert np.isfinite(world).all()
    change.append(float(np.max(np.abs(arr[f-1,cols]-world))))
    arr[f-1,cols]=world
arr.flush()
del arr
if '--baseline' in args:assert max(change)<.00015,max(change)
dest.replace(fn)
print('PASS',rig.name,first,last,'max matrix difference',max(change),'wrote',fn,flush=True)
