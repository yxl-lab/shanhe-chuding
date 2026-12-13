"""Create a new, neutral offset-control file from 入朝主角_步态.blend.
No runtime handlers. Run with Blender -b -t 2 and -- verify for the second pass.
"""
from pathlib import Path
import json,os,sys,math
import bpy
import numpy as np
from mathutils import Matrix,Vector

BASE=Path(__file__).resolve().parents[1]
os.chdir(BASE)
sys.path.insert(0,str(BASE/'scripts'))
from rig4 import BONES
SOURCE=BASE/'blender'/'入朝主角_步态.blend'
DEST=BASE/'blender'/'入朝主角_表演调整.blend'
S=bpy.context.scene
R=bpy.data.objects['骨架 · 入朝主角']
F=np.arange(625,1057)
# bone, legible control name, shape, size, parent control, translations enabled
SET=[
 ('Chest','01  胸肩','CIRCLE',.219,None,False),
 ('Head','02  头颈','SPHERE',.135,'Chest',False),
 ('Clasp','03  双手与笏','CUBE',.071,'Chest',True),
 ('Sleeve.L','04  左袖','SPHERE',.084,'Chest',False),
 ('Sleeve.R','05  右袖','SPHERE',.084,'Chest',False),
 ('Hem.L','06  左摆','CUBE',.054,None,False),
 ('Hem.R','07  右摆','CUBE',.054,None,False),
 ('Foot.L','08  左足','CUBE',.076,None,True),
 ('Foot.R','09  右足','CUBE',.076,None,True)]
def ctrl(label):return 'Δ  '+label
def evaluated():return R.evaluated_get(bpy.context.evaluated_depsgraph_get())
def worlds(names):
    rig=evaluated()
    return np.asarray(rig.matrix_world)@np.array([np.asarray(rig.pose.bones[n].matrix) for n in names])
def bundle(label,tag):
    col=bpy.data.collections.new(label)
    S.collection.children.link(col)
    col.color_tag=tag
    return col
def empty(col,label,shape,size):
    ob=bpy.data.objects.new(label,None)
    col.objects.link(ob)
    ob.empty_display_type=shape
    ob.empty_display_size=size
    ob.show_in_front=True
    return ob
def bake(ob,mats):
    a=ob.animation_data_create()
    a.action=bpy.data.actions.new(ob.name+'  ·  基准')
    ob.rotation_mode='QUATERNION'
    q=np.asarray([Matrix(m.tolist()).to_quaternion()[:] for m in mats])
    q[1:]*=np.where(np.cumsum(np.sum(q[1:]*q[:-1],axis=1)<0)%2,-1.,1.)[:,None]
    for prop,array in [('location',mats[:,:3,3]),('rotation_quaternion',q)]:
        for index,v in enumerate(array.T):
            fc=a.action.fcurve_ensure_for_datablock(ob,prop,index=index)
            pts=fc.keyframe_points
            pts.add(len(F))
            pts.foreach_set('co',np.column_stack((F,v)).astype('f').ravel())
            pts.foreach_set('interpolation',np.ones(len(F),dtype=np.int32))
            fc.update()
def build():
    assert Path(bpy.data.filepath).resolve()==SOURCE and SOURCE!=DEST
    bpy.context.preferences.filepaths.save_version=0
    if bpy.context.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    controls=bundle('00  ·  表演调整    /    只给 Δ 物体打帧','COLOR_03')
    base=bundle('05  ·  随动基准    /    无需修改','COLOR_08')
    names=[a[0] for a in SET]
    initial=[]
    for f in F:
        S.frame_set(int(f))
        initial.append(worlds(names))
    w=dict(zip(names,np.asarray(initial).transpose(1,0,2,3)))
    handles={}
    for bone,label,shape,size,parent,trans in SET:
        helper=empty(base,'随动 · '+bone,'PLAIN_AXES',.002)
        helper.hide_select=True
        helper.hide_render=True
        local=w[bone]
        if parent:
            helper.parent=handles[parent]
            local=np.linalg.inv(w[parent])@local
        bake(helper,local)
        ob=empty(controls,ctrl(label),shape,size)
        ob.parent=helper
        ob.rotation_mode='XYZ'
        ob.lock_scale=(True,)*3
        ob.lock_location=(not trans,)*3
        ob['目标骨骼']=bone
        ob['操作']='轻微移动或旋转。Alt G 和 Alt R 归零。' if trans else '旋转。Alt R 归零。'
        ob['关键帧']='在物体变换上打帧。未打帧的修改会作用于整段。'
        handles[bone]=ob
        owner=R.pose.bones[bone]
        assert not owner.constraints
        c=owner.constraints.new('COPY_TRANSFORMS')
        c.name='表演调整  ·  '+bone
        c.target=ob
        c.target_space='LOCAL'
        c.owner_space='LOCAL'
        c.mix_mode='AFTER_FULL'
        # Disable the neutral constraint exactly to avoid the tiny accumulated
        # round-trip error from world to bone space on an untouched frame.
        # SINGLE_PROP references and a Blender-native simple expression work
        # with Python auto-execution disabled.
        driver=c.driver_add('influence').driver
        driver.type='SCRIPTED'
        terms=[]
        for path,abbrev in [('rotation_euler','r'),('location','d')]:
            if path=='location' and not trans:continue
            for j in range(3):
                v=driver.variables.new()
                v.type='SINGLE_PROP'
                v.name=abbrev+'xyz'[j]
                v.targets[0].id=ob
                v.targets[0].data_path=path+'['+str(j)+']'
                terms.append(v.name+'*'+v.name)
        driver.expression='1.0 if ('+'+'.join(terms)+')>0.0 else 0.0'
        assert driver.is_simple_expression
    R.hide_select=True
    R.parent.hide_select=True
    R.parent.empty_display_size=.001
    for ob in R.children:ob.hide_select=True
    for a in [a for screen in bpy.data.screens for a in screen.areas if a.type=='VIEW_3D']:
        sp=a.spaces.active
        sp.overlay.show_overlays=True
        sp.overlay.show_extras=True
        sp.overlay.show_bones=False
        sp.overlay.show_relationship_lines=False
        sp.overlay.show_object_origins=False
        sp.show_object_viewport_light=False
        sp.region_3d.view_perspective='CAMERA'
    S['查看']='物体模式选 Δ 控制器。叠加层控制线框显示。仅在 Δ 控制器上打帧。'
    S['表演层']='局部后乘。原数据不改。旋转头、胸肩、衣袖和衣摆，手笏和鞋还允许小幅位移。没有自动锁脚。'
    for old in list(bpy.data.texts):
        if old.name.startswith('00  入朝主角'):old.name='01  原始步态说明'
    text=bpy.data.texts.new('00  先读  ·  表演调整')
    text.use_fake_user=True
    text.write("""入朝主角   /   在原动画上追加表演
物体模式选中名称以 Δ 开头的空物体。可在大纲搜索 Δ。
第 824 帧为头颈的零旋转打帧。第 840 帧轻微旋转后打帧。
第 856 帧 Alt R 复位并打帧。播放即可检查修改前后的连接。
手笏与双脚允许平移，其余只建议旋转。未打帧的修改会影响整个片段。
足部平移不会自动调整膝关节。需要锁脚时请逐帧对照地面。
只修改 Δ，保留随动基准和骨架的原始动作。以另存方式保留自己的表演版本。
""")
    S.frame_set(840)
    bpy.context.view_layer.objects.active=handles['Head']
    handles['Head'].select_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True)
    print('Created',DEST,DEST.stat().st_size,'bytes')
def verify():
    assert Path(bpy.data.filepath).resolve()==DEST
    assert not bpy.data.libraries and not bpy.utils.blend_paths()
    assert len(R.data.bones)==14 and R['人物序号']==0
    assert S.frame_start==625 and S.frame_end==1056 and S.render.fps==24
    ref=json.loads((BASE/'qa'/'hero_bones.json').read_text())
    names=ref['names']
    assert [b.name for b in R.data.bones]==names
    controls={a[0]:bpy.data.objects[ctrl(a[1])] for a in SET}
    assert all(not ob.animation_data for ob in controls.values())
    assert all(len(R.pose.bones[n].constraints)==1 for n in controls)
    order=[p[0] for p in BONES[:12]]
    inv=np.linalg.inv(np.asarray([np.asarray(R.data.bones[n].matrix_local) for n in order]))
    source=np.memmap(BASE/'assets'/'city.ani','f','r',shape=(3600,1117,4,4)).transpose(0,1,3,2)
    cols=np.r_[1:7,559:565]
    maxpoint=maxmat=drift=0.
    for j,f in enumerate(F):
        S.frame_set(int(f))
        actor=evaluated()
        pts=np.array([[actor.matrix_world@actor.pose.bones[n].head,
                       actor.matrix_world@actor.pose.bones[n].tail] for n in names])
        maxpoint=max(maxpoint,np.max(np.abs(pts-np.asarray(ref['frames'][j]))))
        # Same matrix layout as recapture.py without writing a separate city.
        posed=worlds(order)
        maxmat=max(maxmat,np.max(np.abs(posed@inv-source[f-1,cols])))
        for bone,ob in controls.items():
            target=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            M=np.asarray(target.matrix_world)
            pb=np.asarray(actor.matrix_world@actor.pose.bones[bone].matrix)
            drift=max(drift,np.max(np.abs(M-pb)))
    assert all(d.driver.is_simple_expression and d.driver.is_valid for d in R.animation_data.drivers)
    assert len(R.animation_data.drivers)==9
    print('Blender native simple expressions',len(R.animation_data.drivers),'valid')
    print('Neutral | 432 frames | 14 bones | endpoint max (metres)',maxpoint,flush=True)
    print('Neutral | recapture 12 matrix max',maxmat,'control alignment max',drift,flush=True)
    assert maxpoint<.000005 and maxmat<.00015 and drift<.0001
    S.frame_set(840)
    original=worlds(names)
    for bone,ob in controls.items():
        ob.rotation_euler.x=.076
        bpy.context.view_layer.update()
        delta=worlds(names)-original
        response=np.max(np.abs(delta[names.index(bone)]))
        M=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world
        err=np.max(np.abs(np.asarray(M)-worlds([bone])[0]))
        print('Rotate',bone,round(float(response),6),'handle alignment',round(float(err),7))
        assert response>.018 and err<.0001
        ob.rotation_euler.x=0.
        if not ob.lock_location[0]:
            ob.location.z=.012
            bpy.context.view_layer.update()
            moved=worlds(names)-original
            length=np.linalg.norm(moved[names.index(bone),:3,3])
            assert abs(length-.012)<.00005
            print('Translate',bone,round(length,7),'m')
            ob.location.z=0.
        bpy.context.view_layer.update()
        assert np.max(np.abs(worlds(names)-original))<.00002
    # A three-key, in-memory test. Verify that a chest edit reaches the head,
    # remains independent of the feet and leaves the original action intact.
    chest=controls['Chest']
    act=R.animation_data.action
    for f,z in [(824,0.),(840,.11),(856,0.)]:
        chest.rotation_euler.z=z
        chest.keyframe_insert(data_path='rotation_euler',index=2,frame=f)
    for f in [824,840,856]:
        S.frame_set(f)
        active=worlds(names)
        for name in ('Head','Foot.L','Foot.R'):
            point=active[names.index(name),:3,3]
            err=np.linalg.norm(point-np.array(ref['frames'][f-625][names.index(name)][0]))
            assert err<.00005 or (f==840 and name=='Head')
        if f==840:assert np.max(np.abs(active[names.index('Head')]-original[names.index('Head')]))>.035
    assert R.animation_data.action==act
    print('PASS | temporary corrections discarded | no external paths',flush=True)

if '--' in sys.argv and 'verify' in sys.argv[sys.argv.index('--')+1:]:verify()
else:build()
