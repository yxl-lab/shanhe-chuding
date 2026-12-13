"""Extract one actor from the editable V8 scene using Blender's local library append.
No export-space matrices or external animation package needed.

From the project root:
$BLENDER -b -t 2 --factory-startup --python-exit-code 1 --python scripts/walkstudy.py
$BLENDER -b -t 2 blender/入朝主角_步态.blend --python-exit-code 1 --python scripts/walkstudy.py -- verify
"""
import bpy
from mathutils import Vector
from pathlib import Path
import json,math,os,sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
SOURCE=ROOT/'blender'/'山河初定.blend'
TARGET=ROOT/'blender'/'入朝主角_步态.blend'
JOINTS=ROOT/'qa'/'hero_bones.json'
RIG='骨架 · 入朝主角'
FIRST=625
LAST=1056
X=48.
Y=-36.30
Z=.054
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []


def collect(scene,rig):
    """World-space endpoints after dependency-graph evaluation on every frame."""
    result=[]
    names=[b.name for b in rig.data.bones]
    assert len(names)==14
    for f in range(FIRST,LAST+1):
        scene.frame_set(f)
        graph=bpy.context.evaluated_depsgraph_get()
        posed=rig.evaluated_get(graph)
        mat=posed.matrix_world
        row=[]
        for name in names:
            pb=posed.pose.bones[name]
            row.append([list(mat@pb.head),list(mat@pb.tail)])
        result.append(row)
    a=np.asarray(result)
    assert a.shape==(432,14,2,3) and np.isfinite(a).all()
    waist=a[:,names.index('Pelvis'),0]
    print('Posed world metres',a.shape,'pelvis',waist[0],waist[-1],flush=True)
    assert 13.4<waist[-1,1]-waist[0,1]<13.95
    return dict(names=names,frames=result)


def collection(scene,label,tag):
    group=bpy.data.collections.new(label)
    scene.collection.children.link(group)
    group.color_tag=tag
    return group


def append_actor(scene):
    group=collection(scene,'01  ·  入朝主角    /    公服蒙皮','COLOR_01')
    with bpy.data.libraries.load(str(SOURCE),link=False) as (src,dst):
        dst.objects=[n for n in src.objects if n==RIG or n.startswith('早朝主角  ·  ')]
    assert len(dst.objects)==10
    for ob in dst.objects:group.objects.link(ob)
    # A normal Append writes weak provenance references to the source .blend.
    # Recopy these local data blocks, then remove the weak references along
    # with their originals. Preserve all slot assignments and source names.
    old=[d for d in bpy.data.user_map() if getattr(d,'library_weak_reference',None)]
    fresh=[]
    for d in old:
        assert isinstance(d,(bpy.types.Mesh,bpy.types.Material,bpy.types.Armature))
        clone=d.copy()
        d.user_remap(clone)
        fresh.append((clone,d.name))
    bpy.data.batch_remove(ids=old)
    for clone,name in fresh:clone.name=name
    print('Retired weak provenance paths',len(old),flush=True)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.view_layer.update()
    rig=bpy.data.objects[RIG]
    assert len(rig.children)==8 and rig.parent and rig.parent.type=='EMPTY'
    print('Appended 8 mesh objects and their armature and root from',SOURCE,flush=True)
    return rig


def extract():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    scene.frame_start=FIRST
    scene.frame_end=LAST
    scene.render.fps=24
    scene.render.fps_base=1.
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=1.
    scene.unit_settings.length_unit='METERS'
    scene.name='山河初定  ·  入朝主角'
    rig=append_actor(scene)
    data=collect(scene,rig)
    JOINTS.parent.mkdir(exist_ok=True)
    tmp=JOINTS.with_suffix('.json.partial')
    tmp.write_text(json.dumps(data,separators=(',',':'),allow_nan=False))
    tmp.replace(JOINTS)
    print('Saved',JOINTS,JOINTS.stat().st_size,'bytes',flush=True)
    return scene,rig,data


if 'coords' in args:
    extract()
    sys.exit(0)


def attach(name,data,col):
    ob=bpy.data.objects.new(name,data)
    col.objects.link(ob)
    return ob


def material(name,rgb):
    m=bpy.data.materials.new(name)
    if bpy.app.version<(5,0):m.use_nodes=True
    m.diffuse_color=(*rgb,1.)
    node=m.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=m.diffuse_color
    node.inputs['Roughness'].default_value=.78
    return m


def make_grid(scene):
    # The top surfaces of the ticks sit under the nominal sole by 0.2 mm.
    group=collection(scene,'02  ·  地面量尺    /    10 厘米与 1 米','COLOR_05')
    mats=[material('靛青地面',(.037,.052,.068)),
          material('分米',(.115,.153,.172)),
          material('半米',(.144,.223,.253)),
          material('整米',(.269,.418,.487)),
          material('尺线',(.841,.498,.113)),
          material('米数',(.599,.723,.675))]
    p=[];f=[];slots=[]
    def rect(x,y,w,h,k,z):
        n=len(p)
        p.extend([(x+i*w/2,y+j*h/2,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])
        f.append((n,n+1,n+2,n+3))
        slots.append(k)
    rect(0,7,48,65,0,-.0011)
    for i in range(-120,121):
        k=3 if i%10==0 else 2 if i%5==0 else 1
        width=(.0025,.0025,.0042,.0082)[k]
        rect(i/10,7,width,34,k,-.00085)
    for i in range(-100,241):
        k=3 if i%10==0 else 2 if i%5==0 else 1
        width=(.0025,.0025,.0042,.0082)[k]
        rect(0,i/10,24,width,k,-.00061)
    rect(0,7,.008,35,4,-.00042)
    rect(.843,7,.007,35,4,-.00042)
    for i in range(-30,191):
        length=.155 if i%10==0 else .103 if i%5==0 else .052
        rect(.844+length/2,i/10,length,.014 if i%10==0 else .007,4,-.00025)
    mesh=bpy.data.meshes.new('承重平面  ·  分米格')
    mesh.from_pydata(p,[],f)
    for m in mats:mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',np.array(slots,dtype=np.int32))
    mesh.update()
    floor=attach('地面  ·  纵向每格 10 厘米',mesh,group)
    floor.location=(X,Y,Z)
    floor.hide_select=True
    for i in range(-2,18):
        text=bpy.data.curves.new(f'{i:+d} m',type='FONT')
        text.body=f'{i:02d} m'
        text.align_x='CENTER'
        text.align_y='CENTER'
        text.size=.145
        text.materials.append(mats[5])
        number=attach(f'里程    {i:+d} m',text,group)
        number.rotation_euler[2]=math.pi/2
        number.location=(X+1.112,Y+i,Z-.00012)
        number.hide_select=True


def follow(ob,ys):
    action=ob.animation_data_create()
    action.action=bpy.data.actions.new(name=ob.name+'  ·  跟随')
    fc=action.action.fcurve_ensure_for_datablock(ob,'location',index=1)
    fc.keyframe_points.add(len(ys))
    frames=np.arange(FIRST,LAST+1)
    fc.keyframe_points.foreach_set('co',np.column_stack((frames,ys)).astype('f').ravel())
    fc.keyframe_points.foreach_set('interpolation',np.ones(len(ys),dtype=np.int32))
    fc.update()


def make_cameras(scene,data):
    group=collection(scene,'03  ·  步态观察    /    两台跟拍机','COLOR_04')
    pelvis=data['names'].index('Pelvis')
    pos=np.asarray(data['frames'])[:,pelvis,0,1]
    t=np.arange(-9,10,dtype='d')
    kernel=np.exp(-.5*(t/4.1)**2)
    track=np.convolve(np.pad(pos,9,mode='edge'),kernel/kernel.sum(),mode='valid')
    def camera(name,x,y,z,h,field):
        lens=bpy.data.cameras.new(name)
        lens.type='ORTHO'
        lens.ortho_scale=field
        lens.display_size=.22
        lens.clip_start=.10
        lens.clip_end=100.
        lens.passepartout_alpha=1.
        ob=attach(name,lens,group)
        ob.location=(X+x,Y+y,Z+z)
        ob.rotation_mode='QUATERNION'
        ob.rotation_quaternion=Vector((-x,-y,h-z)).to_track_quat('-Z','Y')
        follow(ob,track+y)
        return ob
    scene.camera=camera('A  ·  侧后全身',5.70,-3.45,2.04,.904,4.26)
    camera('B  ·  足底侧视',5.70,-.31,1.081,.327,1.91)


def make_light(scene):
    group=collection(scene,'04  ·  试衣间    /    顶光与侧光','COLOR_03')
    def strip(label,x,z,rgb,power,size):
        lamp=bpy.data.lights.new(label,'AREA')
        lamp.shape='RECTANGLE'
        lamp.size=21.
        lamp.size_y=size
        lamp.energy=power
        lamp.color=rgb
        obj=attach(label,lamp,group)
        obj.location=(X+x,Y+7.,Z+z)
        obj.rotation_euler=Vector((-x,0.,1.04-z)).to_track_quat('-Z','Y').to_euler()
        obj.hide_select=True
    strip('青灰柔光',3.4,4.0,(.86,.93,1.),1180.,4.)
    strip('暖边光',-2.6,2.8,(1.,.73,.47),1640.,1.36)
    scene.world=bpy.data.worlds.new('试衣间')
    if bpy.app.version<(5,0):scene.world.use_nodes=True
    sky=scene.world.node_tree.nodes.get('Background')
    sky.inputs['Color'].default_value=(.36,.42,.48,1.)
    sky.inputs['Strength'].default_value=.49
    scene.render.engine='CYCLES'
    scene.cycles.samples=20
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1920
    scene.render.resolution_y=1080
    scene.render.resolution_percentage=100
    scene.render.filepath='//步态观察/'
    scene.render.image_settings.file_format='PNG'


def presentation(scene,rig):
    # A pose-mode rig in front of the fully skinned court costume.
    rig.show_in_front=True
    rig.data.display_type='STICK'
    rig.data.show_names=False
    for b in rig.data.bones:
        col=b.color
        col.palette='CUSTOM'
        col.custom.normal=(.10,.78,.96) if b.name.endswith('.L') else ((1.,.56,.13) if b.name.endswith('.R') else (.83,.95,.83))
        col.custom.select=(1.,.91,.67)
        col.custom.active=(1.,.94,.54)
    for area in [a for screen in bpy.data.screens for a in screen.areas if a.type=='VIEW_3D']:
        sp=area.spaces.active
        sp.clip_start=.035
        sp.clip_end=400.
        sp.region_3d.view_perspective='CAMERA'
        sp.region_3d.view_camera_zoom=7.
        sp.region_3d.view_location=(X,Y+6.,Z+.9)
        sp.region_3d.view_distance=3.
        sp.region_3d.view_rotation=scene.camera.rotation_quaternion
        sp.overlay.show_overlays=True
        sp.overlay.show_bones=True
        sp.overlay.show_relationship_lines=False
        sp.overlay.show_extras=False
        sp.overlay.show_floor=False
        sp.overlay.show_cursor=False
        sp.overlay.show_axis_x=False
        sp.overlay.show_axis_y=False
        sp.shading.type='SOLID'
        sp.shading.light='STUDIO'
        sp.shading.color_type='MATERIAL'
        sp.shading.show_cavity=True
        sp.shading.cavity_type='WORLD'
    for name,fr in [('整理衣冠',644),('起步',686),('左靴初触地',697),('随步',830),('近门',1017)]:
        scene.timeline_markers.new(name,frame=fr)
    scene['时间线']='第 625 至 1056 帧。24 帧每秒，保留正片世界坐标及原始动作。'
    scene['查看']='空格播放。使用三维视图右上角的叠加层开关显示或隐藏骨架。'
    scene['量尺']='蓝色细格 0.1 m，粗格 1 m。金色里程按行进路线的起点计。'
    scene['摄影机']='A 为侧后全身，B 为靴底近景。对象模式在大纲选中目标摄影机，Ctrl + 小键盘 0 设为活动摄影机。'
    scene['取材']='从第六版主工程追加的八件模型、骨架及其根对象。保留原材质与动作。量尺和试衣间光照专供观察。'
    text=bpy.data.texts.new('00  入朝主角  ·  检查方法')
    text.use_fake_user=True
    text.write('山河初定   /   入朝主角\n\n'+'\n'.join(scene[k] for k in ('时间线','查看','量尺','摄影机','取材'))+
               '\n\n左侧骨骼为青色，右侧为橙色。主体骨骼及持笏骨为浅色。\n地面标高 0.054 m。着地滚转请结合靴底观察。\n姿态动画已烘焙，可在姿态模式修改。无外部控制器或解算依赖。')
    scene.frame_set(840)
    ctx=bpy.context
    ctx.view_layer.objects.active=rig
    rig.select_set(True)
    rig.data.bones.active=rig.data.bones['Pelvis']
    bpy.ops.object.mode_set(mode='POSE')


def verify():
    scene=bpy.context.scene
    rig=bpy.data.objects[RIG]
    assert len(bpy.data.armatures)==1 and len(rig.children)==8
    assert not bpy.data.libraries and not bpy.utils.blend_paths()
    assert (scene.frame_start,scene.frame_end,scene.render.fps)==(625,1056,24)
    assert (scene.unit_settings.system,scene.unit_settings.scale_length)==('METRIC',1.)
    assert len(bpy.data.cameras)==2 and len(bpy.data.lights)==2
    assert rig.animation_data and rig.animation_data.action
    assert rig.show_in_front and rig.data.display_type=='STICK'
    assert all(ob.type=='MESH' and ob.vertex_groups and
               any(m.type=='ARMATURE' and m.object==rig for m in ob.modifiers)
               for ob in rig.children)
    refs=json.loads(JOINTS.read_text())
    data=collect(scene,rig)
    assert refs['names']==data['names']
    error=np.max(np.abs(np.array(refs['frames'])-np.array(data['frames'])))
    print('Max endpoint error after reopen',error,'m')
    assert error<.00002
    maxdist=0.
    for f in [625,658,697,703,766,840,902,1002,1056]:
        scene.frame_set(f)
        graph=bpy.context.evaluated_depsgraph_get()
        for ob in rig.children:
            ev=ob.evaluated_get(graph)
            p=np.empty((len(ev.data.vertices),3),'f')
            ev.data.vertices.foreach_get('co',p.ravel())
            M=np.asarray(ev.matrix_world)
            q=p@M[:3,:3].T+M[:3,3]
            assert np.isfinite(q).all()
            cam=scene.camera
            # Frame coverage in the default camera.
            view=np.asarray(cam.matrix_world.inverted())
            proj=q@view[:3,:3].T+view[:3,3]
            half=np.array((1.,9./16))*cam.data.ortho_scale*.5
            maxdist=max(maxdist,np.abs(proj[:,:2]/half).max())
    assert maxdist<1.
    print('Default full-body coverage fraction',maxdist,'from nine evaluated frames')
    print('Original material count',len({m.name for ob in rig.children for m in ob.data.materials}))
    print('Original faces',sum(len(o.data.polygons) for o in rig.children))
    print('Bone count',len(rig.data.bones),'deforming',sum(b.use_deform for b in rig.data.bones))
    print('Active mode',rig.mode,'external references',bpy.utils.blend_paths())
    print('PASS',flush=True)


if 'verify' in args:
    verify()
else:
    s,hero,world=extract()
    make_grid(s)
    make_cameras(s,world)
    make_light(s)
    presentation(s,hero)
    # Blender drops the unused append library container on save. Reopen to verify.
    assert SOURCE!=TARGET
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True)
    print('Saved',TARGET,TARGET.stat().st_size,flush=True)
