"""Build the independent editable Blender 5.3 file from the common film geometry.

Run inside production/ with
"$BLENDER" -b --factory-startup --python-exit-code 1 --python scripts/blend.py -- assets/city
Use tmp/gray instead for the reduced rehearsal. Source textures are packed during construction. No add-ons are required.
To reopen and verify the geometry and the edited camera, use
"$BLENDER" -b blender/山河初定.blend --python-exit-code 1 --python scripts/blend.py -- assets/city check
"""
import hashlib, json, math, sys, os, time
from pathlib import Path
from collections import Counter
import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT=Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT/'scripts'))
import track
import hydroblend
cut_seconds=sorted(set(track.starts[1:-1])|{15.5,138.0})
cut_frames=np.asarray([round(24*t) for t in cut_seconds],dtype=np.int32)

AUDIO=(('mix_v7','01  旁白与声场'),('DX_v7','02  独立人声'),('ME_v7','03  纯环境与音乐'))
AUDIO_DIR=ROOT/'assets'/'audio'
start=time.monotonic()
prefix=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'assets/city'
gray=Path(prefix).name=='gray'
title='灰模' if gray else '山河初定'
def verify():
    scene=bpy.context.scene
    print('Verification',bpy.data.filepath,flush=True)
    print('Counts',len(bpy.data.objects),'objects',len(bpy.data.meshes),'meshes',
          len(bpy.data.materials),'materials',len(bpy.data.collections),'collections',
          len(bpy.data.actions),'actions',len(bpy.data.shape_keys),'shape sets',flush=True)
    print('Faces',sum(len(m.polygons) for m in bpy.data.meshes),'unique',
          sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'),'including instances')
    refs=bpy.utils.blend_paths()
    print('External files',refs)
    assert not refs
    if not gray:
        images=[im for im in bpy.data.images if im.source=='FILE' and im.users]
        assert images and all(im.packed_file for im in images)
        print('Packed textures',len(images))
        import paving8
        assert paving8.apply()==0, 'A paving course still shares smooth corner normals.'
        water={o['水面缓存']:o for o in bpy.data.objects if o.get('水面缓存')}
        assert set(water)=={'river','pool'}
        for which,shape,*_ in hydroblend.SURFACES.values():
            keys=water[which].data.shape_keys
            assert not keys.use_relative and len(keys.key_blocks)==shape[0]
            assert all(k.interpolation=='KEY_LINEAR' for k in keys.key_blocks)
        print('Packed water',sum(o['流体帧数'] for o in water.values()))
        assert len(bpy.data.sounds)==3 and all(sound.packed_file for sound in bpy.data.sounds)
        for stem,label in AUDIO:
            snd=bpy.data.sounds[label]
            packed=hashlib.sha256(snd.packed_file.data).digest()
            assert packed==hashlib.sha256((AUDIO_DIR/(stem+'.wav')).read_bytes()).digest(),stem
        assert bpy.data.texts['01  分句字幕.srt'].as_string().strip()==(AUDIO_DIR/'zh7.srt').read_text().strip()
        print('Packed audio',len(bpy.data.sounds),'exact SHA-256 match to V7 WAVs and verified subtitle text')
        by_rank=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('侍班 /')]
        assert len(by_rank)==80 and sum(len(o.data.polygons) for o in by_rank)==262640
        print('Standing ranks',len(by_rank),'mesh objects, 196 stationary extras')
        import crown7
        ob=bpy.data.objects['殿庭远树 · 正面镜头细枝']
        source=np.load(crown7.path/'crown7.npz')
        verts=np.empty_like(source['xyz'])
        ob.data.vertices.foreach_get('co',verts.ravel())
        assert np.array_equal(verts,source['xyz']) and len(ob.data.polygons)==len(source['f'])
        for fr,hidden in [(1872,True),(1873,False),(1981,False),(2089,True)]:
            scene.frame_set(fr)
            assert ob.hide_render==ob.hide_viewport==hidden
        print('Crown mesh and visibility PASS',len(verts),'points',len(ob.data.polygons),'triangles')
        import flight7
        flock=bpy.data.objects['午门上空 · 归鸟']
        flight=flock.data.shape_keys
        assert len(flight.key_blocks)==flight7.last-flight7.first and not flight.use_relative
        assert all(k.interpolation=='KEY_LINEAR' for k in flight.key_blocks)
        for index in (flight7.first,541,619,flight7.last-1):
            expect,faces=flight7.sample(index)
            got=np.empty_like(expect)
            flight.key_blocks[index-flight7.first].data.foreach_get('co',got.ravel())
            assert np.array_equal(got,expect) and len(flock.data.polygons)==len(faces)
        print('Bird flock',len(flock.data.polygons),'faces',len(flight.key_blocks),'shapes, four timestamp checks')
        assert len(scene.timeline_markers)==len(track.labels)+2
        for i,tag in enumerate(track.labels):
            marker=scene.timeline_markers[f'{i+1:02d}  {tag}']
            assert marker.frame==1+24*track.starts[i]
        rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
        assert len(rigs)==93 and all(len(o.data.bones)==14 for o in rigs)
        print('Bound characters',len(rigs))
        faces=sum(len(m.attributes['本色'].data) for m in bpy.data.meshes if '本色' in m.attributes)
        print('Per-face colours',faces)
        assert faces>1450000
        assert len(bpy.data.cameras)==2 and bpy.data.texts['01  分句字幕.srt']
        for owner,path,n in [(scene.camera,'location',3),(scene.camera,'rotation_quaternion',4),(scene.camera.data,'lens',1)]:
            for j in range(n):
                fc=owner.animation_data.action.fcurve_ensure_for_datablock(owner,path,index=j)
                assert len(fc.keyframe_points)==3600
                assert all(fc.keyframe_points[int(f)-1].interpolation=='CONSTANT' for f in cut_frames)

    assert scene.frame_start==1 and scene.frame_end==3600 and scene.render.fps==24
    assert (scene.render.resolution_x,scene.render.resolution_y)==(3840,2160)
    cam=np.fromfile(prefix+'.cam','<f4').reshape(-1,7)
    count=len(json.loads(Path(prefix+'.json').read_text())[1])
    dyn=np.memmap(prefix+'.ani','<f4','r',shape=(3600,1117 if not gray else count+1,4,4)).transpose(0,1,3,2)
    pivots={o.get('变换编号'):o for o in bpy.data.objects if o.get('变换编号')}
    assert len(pivots)==count
    named=[o for o in bpy.data.objects if o.get('时期')]
    errors=[]; motion_errors=[]
    samples={1,2,51,105,106,301,372,373,486,611,616,661,697,736,796,856,916,976,
             1036,1096,1213,1315,1416,1417,1490,1581,1711,1786,1831,1876,1921,
             1981,2026,2086,2131,2191,2251,2401,2480,2601,2711,2905,3131,3312,
             3313,3408,3409,3421,3524,3600}
    for frame in sorted(samples.union(cut_frames,cut_frames+1)):
        scene.frame_set(frame)
        modern=bool(track.present((frame-1)/24))
        era='现代' if modern else '洪武'
        active=sum(not o.hide_render for o in named)
        assert active>0 and all((o.get('时期')!=era)==o.hide_render==o.hide_viewport for o in named)
        c=cam[frame-1].astype('d'); ob=scene.camera
        mat=np.array(ob.matrix_world,dtype='d')
        direction=-mat[:3,2]
        forward=c[3:6]-c[:3]
        distance=np.linalg.norm(mat[:3,3]-c[:3])
        angle=math.degrees(math.acos(np.clip(np.dot(forward,direction)/np.linalg.norm(forward)/np.linalg.norm(direction),-1.,1.)))
        field=abs(math.degrees(ob.data.angle)-c[6])
        errors.append((distance,angle,field))
        if (frame-1)%15==0 and 601<=frame<=2552:
            motion_errors.extend(np.abs(np.array(pivot.matrix_world)-dyn[frame-1,mid]).max() for mid,pivot in pivots.items())
        print(f'{frame:04d} {era} {active:4d} objects   {distance:.6f}m   {angle:.6f}deg   FOV {field:.6f}deg')
    maxima=np.max(errors,axis=0)
    print('Max errors for sampled positions, axes, horizontal FOV',maxima)
    print('Max rig sample matrix error',max(motion_errors,default=0))
    assert maxima[0]<.0002 and maxima[1]<.01 and maxima[2]<.001
    assert max(motion_errors,default=0)<.002
    print('PASS',len(errors),'camera/era samples',len(motion_errors),'rig samples',flush=True)
if 'check' in sys.argv[sys.argv.index('--')+1:]:
    verify()
    sys.exit(0)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
data=bpy.data
s=bpy.context.scene
s.name=title+' · 应天府'
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=1.
s.render.engine='BLENDER_EEVEE'
s.render.resolution_x=3840
s.render.resolution_y=2160
s.render.resolution_percentage=25 if gray else 100
s.render.image_settings.file_format='PNG'
s.render.filepath='//../renders/blender/'+('gray_' if gray else 'city_')
s.render.fps=24
s.render.fps_base=1
s.render.use_motion_blur=False
s.eevee.taa_render_samples=16 if gray else 32
s.eevee.taa_samples=8
s.eevee.use_raytracing=not gray
s.eevee.use_fast_gi=True
s.eevee.fast_gi_method='AMBIENT_OCCLUSION_ONLY'
s.eevee.fast_gi_distance=2.6
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.27
s.sync_mode='FRAME_DROP'
meta,ids=json.loads(Path(prefix+'.json').read_text())
camdata=np.fromfile(prefix+'.cam','<f4').reshape(-1,7)
nframes=len(camdata)
assert nframes==3600==track.starts[-1]*24
timing=np.fromfile(prefix+'.tim','<f4').reshape(nframes,3)
clock=timing[:,0]
ani=np.memmap(prefix+'.ani','<f4','r',shape=(nframes,1117 if not gray else len(ids)+1,4,4)).transpose(0,1,3,2)
geo=np.memmap(prefix+'.geo','<f4','r').reshape(-1,8)
s.frame_start=1
s.frame_end=nframes
assert len(geo)==sum(a[4] for a in meta)
assert np.isfinite(camdata).all()
counters=Counter()
matcache={}
meshcache={}
collection_cache={}
def report(*arg):
    print(f'{time.monotonic()-start:6.2f}s',*arg,flush=True)
def collection(name,parent=None):
    key=(name,parent.name if parent else '')
    if key not in collection_cache:
        col=data.collections.new(name)
        (parent or s.collection).children.link(col)
        collection_cache[key]=col
    return collection_cache[key]
def obj(name,mesh,col,parent=None):
    ob=data.objects.new(name,mesh)
    col.objects.link(ob)
    if parent is not None:ob.parent=parent
    return ob
camera_col=collection('00  摄影与光线')
periods=[collection('01  山川地貌  ·  两时共用'),collection('02  洪武年间  ·  宫城'),collection('03  今日南京  ·  遗址')]
for i,col in enumerate([camera_col,*periods]):col.color_tag=['COLOR_04','COLOR_05','COLOR_01','COLOR_03'][i]

def curve(ob,path,frames,values,hold=False,cuts=False):
    # Direct channel writes avoid quadratic insertion costs on long shots.
    a=ob.animation_data_create()
    if not a.action:a.action=data.actions.new(name=ob.name+'  ·  轨迹')
    frames=np.asarray(frames,np.float32)
    v=np.asarray(values,np.float32).reshape(len(frames),-1)
    xy=np.empty((len(frames),2),np.float32)
    xy[:,0]=frames
    for idx,vv in enumerate(v.T):
        f=a.action.fcurve_ensure_for_datablock(ob,path,index=idx)
        kp=f.keyframe_points
        kp.add(len(frames))
        xy[:,1]=vv
        kp.foreach_set('co',xy.ravel())
        modes=np.full(len(frames),0 if hold else 1,dtype=np.int32)
        if cuts:modes[np.isin(frames,cut_frames)]=0
        kp.foreach_set('interpolation',modes)
        f.update()
        counters['keys']+=len(frames)

def show_in_era(ob,p):
    if not p:return
    ob['时期']='洪武' if p==1 else '现代'
    for path in ('hide_render','hide_viewport'):
        curve(ob,path,[1,373,3313],[p==1,p==2,p==1],True)

def sample(step):
    return np.unique(np.r_[np.arange(0,nframes,step),[0,nframes-1],cut_frames-1,cut_frames])
def continuous(q):
    q=np.asarray(q,dtype=np.float32)
    if len(q)>1:
        inv=np.sum(q[1:]*q[:-1],axis=1)<0
        q[1:]*=np.where(np.cumsum(inv)%2,-1.,1.)[:,None]
    return q

def camera():
    lens=data.cameras.new('镜头  ·  36 mm 横向画幅')
    lens.sensor_fit='HORIZONTAL'
    lens.sensor_width=36.
    lens.clip_start=.075
    lens.clip_end=18000.
    lens.passepartout_alpha=1
    ob=obj('摄影机  ·  从柱础到中轴',lens,camera_col)
    s.camera=ob
    # All master-track samples, with the outgoing frame held between shots.
    frames=np.arange(1,nframes+1,dtype=np.int32)
    ps=camdata.astype(np.float64)
    dirs=ps[:,3:6]-ps[:,:3]
    ob.rotation_mode='QUATERNION'
    quats=continuous([Vector(p).to_track_quat('-Z','Y')[:] for p in dirs])
    curve(ob,'location',frames,ps[:,:3],cuts=True)
    curve(ob,'rotation_quaternion',frames,quats,cuts=True)
    curve(lens,'lens',frames,18./np.tan(np.radians(ps[:,6])/2.),cuts=True)
    # Follow the specified target in metres; retain deep focus for architectural coverage.
    t=(frames-1)/24.
    lens.dof.use_dof=not gray
    lens.dof.aperture_blades=9
    focus=np.linalg.norm(dirs,axis=1)
    near=(t<15.5)|(t>=142)
    # One move, measured in the local datum of the two eras.
    stone=near
    eye_target=np.asarray([-35.89,326.59,.494])
    focus[stone]=np.sum((eye_target-ps[stone,:3])*dirs[stone],axis=1)/focus[stone]
    walking=(t>=26)&(t<44)
    hero=np.column_stack((np.full(walking.sum(),48.),-36.3+.918*np.maximum(0,t[walking]-29),np.full(walking.sum(),1.295)))
    focus[walking]=np.linalg.norm(ps[walking,:3]-hero,axis=1)
    back=(t>=72)&(t<78)
    u=(t[back]-72)/6.
    focus[back]=7.94-4.98*u*u*(3-2*u)
    close=((t>=58)&(t<64))|((t>=92)&(t<96))|((t>=100)&(t<109))
    curve(lens,'dof.focus_distance',frames,np.maximum(.18,focus),cuts=True)
    curve(lens,'dof.aperture_fstop',frames,np.where(back,2.45,np.where(close,4.5,np.where(near,5.0,np.where(walking,5.6,11.0)))),cuts=True)
    for i,tag in enumerate(track.labels):
        s.timeline_markers.new(f'{i+1:02d}  {tag}',frame=1+round(24*track.starts[i]))
    for sec,name in [(15.5,'柱础  ·  木柱'),(138,'中轴  ·  古今叠合')]:
        s.timeline_markers.new(name,frame=1+round(24*sec))

def node(tree,typ,label,x,y):
    n=tree.nodes.new(typ)
    n.label=label
    n.location=x,y
    return n

def lighting():
    sun=data.lights.new('朝阳  ·  分场光位','SUN')
    sun.angle=math.radians(2.3)
    ob=obj('晨光  ·  朝向与角度',sun,camera_col)
    # Keep the same solar direction as lens.mm on every frame. The master
    # lighting clock is piecewise, so camera cuts can re-enter the same range.
    ticks=np.r_[0,np.flatnonzero(np.diff(np.searchsorted(
        [15,33,40,47,69,86,112],clock,side='right')))+1]
    unit_by_zone=np.array([[.52,.91,.36],[.78,-.63,.443],[-.65,.75,.238],[.89,.314,.291],
                           [.927,-.355,.294],[.86,-.51,.17],[.868,.403,.24],[.52,.91,.36]])
    ticks=np.unique(np.r_[ticks,624])
    positions=unit_by_zone[np.searchsorted([15,33,40,47,69,86,112],clock[ticks],side='right')]
    positions[ticks==624]=[-.89,.36,.347]
    ticks=ticks+1
    curve(ob,'location',ticks,positions*100,hold=True)
    ob.rotation_mode='QUATERNION'
    curve(ob,'rotation_quaternion',ticks,continuous([Vector(-v).to_track_quat('-Z','Y')[:] for v in positions]),hold=True)
    curve(sun,'energy',[1,373,1105,1993,2593,3221,3313,3600],[1.65,1.93,2.42,3.14,3.30,3.56,2.8,2.45])
    curve(sun,'color',[1,373,1105,1993,2593,3221,3313,3600],
          [(1,.79,.56),(1,.61,.36),(1,.66,.40),(1,.72,.46),(1,.79,.57),(1,.82,.61),(1,.87,.72),(1,.87,.72)])
    # A soft bounce travels with the near camera only. Keep distant roofs sunlit.
    bounce=data.lights.new('近景  ·  柔光反射','AREA')
    bounce.shape='DISK';bounce.size=3.2
    bounce.color=(.83,.9,1.)
    bounce.use_shadow=False
    lamp=obj('随摄影机  ·  林下与门洞补光',bounce,camera_col,s.camera)
    lamp.location=(-1.38,1.08,.25)
    lamp.rotation_euler=Vector((1.38,-1.08,-4.)).to_track_quat('-Z','Y').to_euler()
    curve(bounce,'energy',[1,372,373,480,481,624,625,949,1056,1057,3408,3409,3600],
          [12,12,28,30,0,0,75,77,46,0,0,11,14],cuts=True)
    def softbox(label,at,aim,span,power,start,stop,colour):
        panel=data.lights.new(label,'AREA')
        panel.shape='RECTANGLE'
        panel.size=span[0];panel.size_y=span[1]
        panel.color=colour
        obj4=obj(label,panel,camera_col)
        obj4.location=at
        obj4.rotation_euler=(Vector(aim)-Vector(at)).to_track_quat('-Z','Y').to_euler()
        curve(panel,'energy',[1,1+round(start*24),1+round(stop*24)],[0.,power,0.],hold=True)
        obj4['重拍提示']='在指定机位生效，灯光能量按镜头区间启闭。'
    softbox('桥上  ·  莲瓣侧光',(31.90,37.77,2.94),(30.95,38.70,1.49),(1.45,.86),45.,58,64,(1.,.844,.655))
    softbox('石阶  ·  望柱补光',(17.32,309.66,3.39),(16.33,308.2,3.),(1.25,1.04),42.,92,96,(.94,.924,.91))
    softbox('柱头  ·  阶前反射',(30.55,322.7,13.12),(28.,325.9,15.71),(2.7,1.78),302.,100,104,(1.,.795,.57))
    softbox('铺作  ·  左侧天光',(23.66,323.60,15.02),(28.,325.7,15.79),(1.1,3.1),205.,100,104,(.74,.873,1.))
    softbox('琉璃  ·  釉光',(28.73,322.5,17.801),(28.05,323.773,17.13),(1.6,.31),35.,104,109,(1.,.896,.772))
    world=data.worlds.new('晨空  ·  山岚')
    s.world=world
    world.use_nodes=True
    t=world.node_tree; t.nodes.clear(); link=t.links.new
    tex=node(t,'ShaderNodeTexCoord','视线',-800,60)
    sep=node(t,'ShaderNodeSeparateXYZ','高度',-570,60)
    m=node(t,'ShaderNodeMath','天顶方向',-360,60)
    m.operation='MULTIPLY'
    m.inputs[1].default_value=-1.
    r=node(t,'ShaderNodeValToRGB','霞光至天青',-150,50)
    cr=r.color_ramp
    cr.elements[0].color=(.92,.85,.75,1)
    cr.elements[1].color=(.235,.365,.54,1)
    cr.elements.new(.29).color=(.535,.675,.795,1)
    bg=node(t,'ShaderNodeBackground','散射光',160,50)
    bg.inputs['Strength'].default_value=.83
    out=node(t,'ShaderNodeOutputWorld','世界',390,50)
    link(tex.outputs['Normal'],sep.inputs[0]);link(sep.outputs['Z'],m.inputs[0])
    link(m.outputs[0],r.inputs[0]);link(r.outputs[0],bg.inputs[0]);link(bg.outputs[0],out.inputs[0])
    world.mist_settings.use_mist=True
    world.mist_settings.start=25.
    world.mist_settings.depth=2550.
    world.mist_settings.falloff='LINEAR'
    bpy.context.view_layer.use_pass_mist=True
    c=data.node_groups.new('薄雾  ·  距离衰减','CompositorNodeTree')
    s.compositing_node_group=c
    c.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    rl=node(c,'CompositorNodeRLayers','渲染层',-700,60);rl.scene=s
    amount=node(c,'ShaderNodeMath','雾量',-385,-160)
    amount.operation='MULTIPLY';amount.inputs[1].default_value=.51
    mix=node(c,'ShaderNodeMix','雾色',-106,70)
    mix.data_type='RGBA'
    mix.inputs[7].default_value=(.75,.75,.71,1.)
    out=node(c,'NodeGroupOutput','画面',150,70)
    c.links.new(rl.outputs['Mist'],amount.inputs[0])
    c.links.new(amount.outputs[0],mix.inputs[0])
    c.links.new(rl.outputs['Image'],mix.inputs[6])
    c.links.new(mix.outputs[2],out.inputs[0])

# Label, roughness, metallic, spatial frequency in cycles per metre, relief depth.
SURFACE={
 21:('筒瓦 · 正面实体弧',.34,.025,36,.00032),
 22:('筒瓦 · 侧面实体弧',.34,.025,36,.00032),
 23:('板瓦 · 正坡',.42,.02,27,.00053),24:('板瓦 · 侧坡',.42,.02,27,.00053),
 0:('本色',.68,0,95,.00032),1:('木作',.45,0,9,.0016),2:('石作',.73,0,14,.003),
 3:('金饰',.33,.73,41,.0004),4:('城砖',.8,0,6,.005),5:('丹墀 · 哑光墁砖',.86,0,8,.002),
 6:('甬道 · 素石',.83,0,8,.0015),7:('琉璃',.34,.04,6,.0014),8:('内河碧水',.077,0,6.3,.0024),
 9:('山林',.88,0,.15,.035),10:('柱础',.81,0,16,.0045),11:('粉墙',.84,0,4,.003),
 12:('市廓',.79,0,2.2,.004),13:('枝叶',.65,0,20,.001),14:('草木',.7,0,28,.001),
 15:('琉璃侧坡',.34,.04,6,.0014),16:('远林',.84,0,.9,.018),
 17:('公服 · 暗花丝织',.645,0,288,.000043),
 18:('当面与滴水 · 黄釉',.265,.018,167,.000102),
 19:('望柱 · 浅色石材',.721,0,212,.00039),
 20:('草尖 · 朝露',.073,0,720,.000015)}
# Poly Haven CC0 images. The JPEG means are linear-light reference values.
# Image luminance modulates the authored palette without replacing its hue.
# Widths here are in metres. No tangent normal is applied on geometry lacking UVs.
PHOTO={
    21:('worn_rock_natural_01',1.61,.288,.13),22:('worn_rock_natural_01',1.61,.288,.13),
    23:('worn_rock_natural_01',1.61,.288,.16),24:('worn_rock_natural_01',1.61,.288,.16),
    1:('rough_wood',1.4,.129,.48),
    2:('rock_surface',2.1,.126,.55),
    4:('castle_brick_01',2.65,.199,.35),
    5:('worn_rock_natural_01',2.43,.081,.46),
    6:('rock_surface',1.57,.077,.38),
    7:('worn_rock_natural_01',2.21,.288,.29),
    9:('grass_path_2',6.9,.224,.43),
   10:('rock_pitted_mossy',.93,.373,.89),
   11:('concrete_moss',2.8,.083,.30),
   15:('worn_rock_natural_01',2.21,.288,.29)}
_photo_cache={}
def image_source(stem,channel):
    key=(stem,channel)
    if key not in _photo_cache:
        file=ROOT/'assets'/'textures'/f'{stem}_{channel}.jpg'
        im=data.images.load(str(file),check_existing=True)
        if channel!='Diffuse':im.colorspace_settings.name='Non-Color'
        im.pack()
        assert im.packed_file
        _photo_cache[key]=im
    return _photo_cache[key]

def photograph(t,kind,coord,paint,rough,pr,bump):
    stem,metres,level,amount=PHOTO[kind]
    link=t.links.new
    scale=node(t,'ShaderNodeVectorMath','实拍材质  ·  每米重复',-1100,-970)
    scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(1/metres,1/metres,(.42 if kind==1 else 1)/metres)
    link(coord,scale.inputs[0])
    def source(channel,title,y):
        n=node(t,'ShaderNodeTexImage',title,-870,y)
        n.image=image_source(stem,channel)
        n.projection='BOX';n.projection_blend=.19
        n.interpolation='Linear';n.extension='REPEAT'
        link(scale.outputs[0],n.inputs['Vector'])
        return n.outputs['Color']
    tex=source('Diffuse','实拍表面  ·  漫反射',-840)
    texrough=source('Rough','实拍表面  ·  粗糙度',-1200)
    grey=node(t,'ShaderNodeRGBToBW','保留明暗',-530,-838)
    link(tex,grey.inputs[0])
    gain=node(t,'ShaderNodeMath','校正反射率',-300,-838)
    gain.operation='DIVIDE';gain.inputs[1].default_value=level
    link(grey.outputs[0],gain.inputs[0])
    mod=node(t,'ShaderNodeMixRGB','材质  ×  原底色',440,240)
    mod.blend_type='MULTIPLY';mod.inputs[0].default_value=amount
    link(paint,mod.inputs[1]);link(gain.outputs[0],mod.inputs[2])
    roughmap=node(t,'ShaderNodeMixRGB','实拍粗糙度比例',115,-1070)
    roughmap.inputs[0].default_value=.12 if kind in (5,6) else .38 if kind not in (7,15) else .16
    roughmap.inputs[1].default_value=(rough,rough,rough,1.)
    link(texrough,roughmap.inputs[2]);link(roughmap.outputs[0],pr.inputs['Roughness'])
    micro=node(t,'ShaderNodeBump','微表面起伏',420,-450)
    micro.inputs['Strength'].default_value=.19 if kind!=10 else .36
    micro.inputs['Distance'].default_value=.0018 if kind!=10 else .004
    link(gain.outputs[0],micro.inputs['Height']);link(bump.outputs[0],micro.inputs['Normal'])
    link(micro.outputs[0],pr.inputs['Normal'])
    return mod.outputs[0]

# Compact material slots for the canopy and distant housing. The original colour of
# every face remains editable through a named linear-colour mesh attribute.
PALETTES={12:0xC5BEB0,13:0x64603C,14:0x617540,16:0x435134}
def material(packed):
    packed=int(packed)
    if packed in matcache:return matcache[packed]
    R,G,B,kind=packed.to_bytes(4,'little')
    rgba=tuple((x/255/12.92 if x<=10 else ((x/255+.055)/1.055)**2.4) for x in (R,G,B))+(1.,)
    # Maintain the tri-colour separation in the courtyard at long distances.
    if not gray and kind in (1,4,7,15,21,22,23,24):
        tint=(1.19,.96,.86) if kind==4 else ((1.175,.97,.893) if kind==1 and R>1.45*G else (
            (1.12,1.025,.90) if kind!=1 else (1.,1.,1.)))
        rgba=tuple(min(1.,x*t) for x,t in zip(rgba,tint))+(1.,)
    label,rough,met,scale,height=SURFACE.get(kind,SURFACE[0])
    if kind==8 and (R,G,B)==(112,129,129):
        label,rough,met,scale,height='石洼雨水',.047,0,21,.000055
    name='预演  ·  素胎' if gray else f'{label}  ·  {R:02X}{G:02X}{B:02X}'
    m=data.materials.new(name)
    matcache[packed]=m
    m.diffuse_color=rgba
    m.use_nodes=True
    t=m.node_tree
    pr=t.nodes.get('Principled BSDF')
    pr.location=(800,260)
    t.nodes.get('Material Output').location=(1150,260)
    pr.inputs['Base Color'].default_value=rgba
    pr.inputs['Roughness'].default_value=rough
    pr.inputs['Metallic'].default_value=met
    if kind in (5,6):
        pr.inputs['Specular IOR Level'].default_value=.21
        pr.inputs['Coat Weight'].default_value=0.
        pr.inputs['IOR'].default_value=1.45
    if gray:return m
    if kind in (7,15,21,22,23,24):
        pr.inputs['Coat Weight'].default_value=.23
        pr.inputs['Coat Roughness'].default_value=.24
    if kind==1:
        pr.inputs['Coat Weight'].default_value=.105
        pr.inputs['Coat Roughness'].default_value=.39
    if kind==18:
        pr.inputs['Coat Weight'].default_value=.39
        pr.inputs['Coat Roughness'].default_value=.151
        pr.inputs['Coat IOR'].default_value=1.49
    if kind==20:
        pr.inputs['IOR'].default_value=1.333
        pr.inputs['Transmission Weight'].default_value=.8
    if kind==8:
        shallow=label=='石洼雨水'
        pr.inputs['IOR'].default_value=1.333
        pr.inputs['Transmission Weight'].default_value=.88 if shallow else .61
        m.use_raytrace_refraction=True
        m.refraction_depth=.0024 if shallow else .68
        m.thickness_mode='SLAB'
        # Keep transmission nearly neutral across a millimetre film on stone.
        rgba=(.85,.91,.92,1.) if shallow else (.064,.165,.14,1.)
        import water6
        water6.shade(m,pr,shallow)
        return m
    if kind==17:
        pr.inputs['Sheen Weight'].default_value=.123
        pr.inputs['Sheen Roughness'].default_value=.38
        pr.inputs['Sheen Tint'].default_value=tuple(.14+.86*x for x in rgba[:3])+(1.,)
        pr.inputs['Anisotropic'].default_value=.128
    link=t.links.new
    coords=node(t,'ShaderNodeTexCoord','局部米制坐标',-1460,300)
    vec=coords.outputs['Object']
    if kind in (1,8,17):
        mapping=node(t,'ShaderNodeVectorMath','纹理方向',-1200,300)
        mapping.operation='MULTIPLY'
        mapping.inputs[1].default_value=(1,1,.155) if kind==1 else ((.32,1.,1) if kind==8 else (1.,1.,.28))
        link(vec,mapping.inputs[0]);vec=mapping.outputs[0]
    noise=node(t,'ShaderNodeTexNoise','微表面',-780,240)
    noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=4.5
    noise.inputs['Roughness'].default_value=.63
    link(vec,noise.inputs[0])
    ramp=node(t,'ShaderNodeValToRGB','本色明暗',-510,255)
    amp=.19 if kind in (5,6) else .35 if kind in (2,4,9,10) else (.046 if kind==8 else .087 if kind==17 else .19)
    for e,f,p in zip(ramp.color_ramp.elements,(1-amp,1+amp),(.23,.77)):
        e.position=p;e.color=tuple(x*f for x in rgba[:3])+(1.,)
    link(noise.outputs[0],ramp.inputs[0])
    paint=ramp.outputs[0]
    if kind in PALETTES:
        attr=node(t,'ShaderNodeAttribute','原始面色',-520,628)
        attr.attribute_name='本色'
        for el,v in zip(ramp.color_ramp.elements,(1-amp,1+amp)):
            el.color=(v,v,v,1.)
        tint=node(t,'ShaderNodeMixRGB','四时明暗',-119,371)
        tint.blend_type='MULTIPLY'
        tint.inputs[0].default_value=1.
        link(paint,tint.inputs[1]);link(attr.outputs['Color'],tint.inputs[2])
        paint=tint.outputs[0]
    relief=noise.outputs[0]
    if kind in (7,15):
        # Longitudinal tile rolls and transverse lap lines, all in metres.
        axes=node(t,'ShaderNodeSeparateXYZ','坡向',-1440,-292)
        link(vec,axes.inputs[0])
        def op(source,typ,operand,label,x,y):
            g=node(t,'ShaderNodeMath',label,x,y)
            g.operation=typ
            link(source,g.inputs[0])
            if operand is not None:g.inputs[1].default_value=operand
            return g.outputs[0]
        wave=op(axes.outputs[0 if kind==7 else 1],'MULTIPLY',2*math.pi/.32,'瓦垄中心距',-1200,-203)
        roll=op(wave,'COSINE',None,'筒瓦起伏',-990,-203)
        roll=op(roll,'MAXIMUM',-.34,'板瓦铺底',-780,-203)
        run=op(axes.outputs[1 if kind==7 else 0],'MULTIPLY',1/.33,'瓦当间距',-1200,-437)
        run=op(run,'FRACT',None,'横向叠压',-990,-437)
        cuts=op(run,'LESS_THAN',.029,'横缝',-780,-437)
        atten=op(cuts,'MULTIPLY',.28,'横缝深度',-570,-437)
        form=node(t,'ShaderNodeMath','琉璃起伏',-347,-217)
        form.operation='SUBTRACT'
        link(roll,form.inputs[0]);link(atten,form.inputs[1])
        relief=form.outputs[0]
        height=.048
        sh=node(t,'ShaderNodeValToRGB','筒瓦光泽',-95,-337)
        sh.color_ramp.elements[0].position=.08
        sh.color_ramp.elements[0].color=(.67,.64,.61,1)
        link(relief,sh.inputs[0])
        a=node(t,'ShaderNodeMixRGB','覆色',0,264)
        a.blend_type='MULTIPLY';a.inputs[0].default_value=.72
        link(paint,a.inputs[1]);link(sh.outputs[0],a.inputs[2]);paint=a.outputs[0]
    if kind in (4,5,12):
        if kind in (4,12):
            xyz=node(t,'ShaderNodeSeparateXYZ','垂面坐标',-1190,-150)
            link(vec,xyz.inputs[0])
            horizontal=node(t,'ShaderNodeMath','平面投影',-955,-178)
            horizontal.operation='ADD'
            link(xyz.outputs['X'],horizontal.inputs[0]);link(xyz.outputs['Y'],horizontal.inputs[1])
            xy=node(t,'ShaderNodeCombineXYZ','墙面',-745,-218)
            link(horizontal.outputs[0],xy.inputs['X']);link(xyz.outputs['Z'],xy.inputs['Y'])
            vec=xy.outputs[0]
        brick=node(t,'ShaderNodeTexBrick','灰缝',-410,-172)
        link(vec,brick.inputs['Vector'])
        brick.inputs['Scale'].default_value=1.
        brick.inputs['Brick Width'].default_value={4:.41,5:.55,6:1.105,12:3.28}[kind]
        brick.inputs['Row Height'].default_value={4:.108,5:.287,6:.64,12:3.11}[kind]
        brick.inputs['Mortar Size'].default_value=.0045
        brick.inputs['Mortar Smooth'].default_value=.35
        brick.inputs['Color1'].default_value=(.81,.81,.81,1.)
        brick.inputs['Color2'].default_value=(1.,1.,1.,1.)
        brick.inputs['Mortar'].default_value=(.49,.48,.46,1.)
        if kind==12:
            brick.label='现代  ·  窗格'
            brick.offset=0.
            brick.inputs['Color1'].default_value=(.21,.27,.33,1.)
            brick.inputs['Color2'].default_value=(.42,.47,.56,1.)
            brick.inputs['Mortar'].default_value=(1.,1.,1.,1.)
            brick.inputs['Mortar Size'].default_value=.69
            brick.inputs['Mortar Smooth'].default_value=.06
        a=node(t,'ShaderNodeMixRGB','缝与面',0,264)
        a.blend_type='MULTIPLY';a.inputs[0].default_value=1.
        link(paint,a.inputs[1]);link(brick.outputs[0],a.inputs[2])
        paint=a.outputs[0]
        z=node(t,'ShaderNodeMath','砌缝浅凹',-100,-180)
        z.operation='ADD' if kind==12 else 'SUBTRACT'
        link(relief,z.inputs[0]);link(brick.outputs[1],z.inputs[1]);relief=z.outputs[0]
    bump=node(t,'ShaderNodeBump','起伏',180,-30)
    bump.inputs['Strength'].default_value=.34
    bump.inputs['Distance'].default_value=height
    link(relief,bump.inputs['Height']);link(bump.outputs[0],pr.inputs['Normal'])
    if kind in PHOTO:
        paint=photograph(t,kind,coords.outputs['Object'],paint,rough,pr,bump)
    link(paint,pr.inputs['Base Color'])
    return m

def geometry(name,begin,count,smooth,actor):
    raw=geo[begin:begin+count]
    if actor:
        key=(hashlib.blake2b(raw[:,:7].copy().view('u1'),digest_size=16).digest(),smooth)
        if key in meshcache:
            counters['instances']+=1
            return meshcache[key],(0.,0.,0.)
    xyz=raw[:,:3].copy()
    xyz[xyz==0]=0.
    # Weld coincident corners. Separate incompatible normal islands on smooth work.
    bits=xyz if not smooth else np.ascontiguousarray(np.column_stack((xyz,raw[:,3:6])))
    width=bits.shape[1]*4
    _,idx,ic=np.unique(bits.view(f'V{width}').reshape(-1),return_index=True,return_inverse=True)
    del bits
    p=xyz[idx].copy()
    center=(p.max(axis=0)+p.min(axis=0))*.5 if not actor else np.zeros(3,dtype='f')
    p-=center
    faces=ic.astype(np.int32).reshape(-1,3)
    fcols=raw[::3,6].view('<u4')
    valid=(faces[:,0]!=faces[:,1])&(faces[:,1]!=faces[:,2])&(faces[:,2]!=faces[:,0])
    if any(tag in name for tag in ('东柱头铺作与卷草饰面','东阶望柱与云龙纹','琉璃当面与滴水')):
        tri=xyz.reshape(-1,3,3)
        area=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        zero=~np.any(area,axis=1)
        counters['carving_zero']+=int(zero.sum())
        valid &= ~zero
    if not np.all(valid):
        counters['collapsed']+=int(np.sum(~valid))
        faces=faces[valid]
        fcols=fcols[valid]
    m=data.meshes.new(name)
    if len(faces):
        m.vertices.add(len(p));m.vertices.foreach_set('co',p.ravel())
        m.loops.add(faces.size);m.loops.foreach_set('vertex_index',faces.ravel())
        m.polygons.add(len(faces))
        m.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype=np.int32))
        slot=fcols.copy()
        kinds=fcols>>24
        for label,prev,new in (('琉璃当面与滴水',3,18),('东阶望柱与云龙纹',2,19),('石础旁的垂露',3,20)):
            if label in name:
                sel=kinds==prev
                slot[sel]=(slot[sel]&0x00ffffff)|(new<<24)
        if np.any(np.isin(kinds,list(PALETTES))):
            attr=m.attributes.new('本色','FLOAT_COLOR','FACE')
            linear=np.arange(256,dtype='f')/255.
            linear=np.where(linear<=.04045,linear/12.92,((linear+.055)/1.055)**2.4)
            rgb=linear[np.ascontiguousarray(fcols).view('u1').reshape(-1,4)]
            rgb[:,3]=1.
            attr.data.foreach_set('color',rgb.ravel())
            for k,rep in PALETTES.items():
                slot[kinds==k]=(k<<24)|int.from_bytes(rep.to_bytes(3,'big'),'little')
        colors,fc=np.unique(slot,return_inverse=True)
        for col in colors:m.materials.append(material(col))
        m.polygons.foreach_set('material_index',fc.astype(np.int32))
        if smooth:m.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
        m.update(calc_edges=True)
        num=len(m.polygons)
        m.validate(verbose=False,clean_customdata=False)
        counters['repeated']+=num-len(m.polygons)
        counters['vertices']+=len(p)
        counters['triangles']+=len(m.polygons)
    if actor:meshcache[key]=m
    return m,center

part_names={'body':'衣身','left':'左靴','right':'右靴','arms':'广袖','head':'冠首','skirt':'衣摆'}
roots={}
parts={}
def motion(mid,col,label):
    if mid in parts:return parts[mid]
    idx,part=ids[mid-1]
    active=ani[:,mid]
    if idx not in roots:
        overall=obj(f'{label}  ·  {idx:03d}',None,col)
        overall.empty_display_type='PLAIN_AXES'
        overall.empty_display_size=.25
        overall.location=active[0,:3,3].tolist()
        roots[idx]=overall
    overall=roots[idx]
    ob=obj(f'{idx:03d}  ·  '+part_names.get(part,part),None,col,overall)
    ob.empty_display_type='PLAIN_AXES'
    ob.empty_display_size=.065
    ob.rotation_mode='QUATERNION'
    ob['变换编号']=mid
    parts[mid]=ob
    # Avoid unnecessary keys where a character holds a pose.
    frames=sample(3 if idx==0 else 5)
    changing=np.flatnonzero(np.max(np.abs(np.diff(active,axis=0)),axis=(1,2))>1.e-6)
    if len(changing):
        frames=np.unique(np.r_[frames,changing[0],changing[-1]+1])
    observed=active[frames]
    changes=np.max(np.abs(np.diff(observed,axis=0)),axis=(1,2))>1.e-6
    keep=np.r_[changes,False]|np.r_[False,changes]
    keep[0]=True
    frames=frames[keep]
    a,b,c=zip(*(Matrix(m.tolist()).decompose() for m in active[frames]))
    aa=np.array(a)-np.array(overall.location)[None,:]
    for prop,vals in [('location',aa),('rotation_quaternion',continuous(b)),('scale',np.array(c))]:
        if np.max(np.abs(vals-vals[0]))<1.e-5:
            setattr(ob,prop,vals[0].tolist())
        else:
            curve(ob,prop,frames+1,vals)
    return ob

def wind(ob,begin,count):
    # sin(phase + omega t) expanded into two independent animated shape keys.
    raw=geo[begin:begin+count]
    leaf=np.isin(raw[:,6].view('<u4')>>24,[13,14])
    if not np.any(leaf):return
    m=ob.data
    p=np.empty((len(m.vertices),3),'f')
    m.vertices.foreach_get('co',p.ravel())
    x,y,z=(p+np.array(ob.location,dtype='f')).T
    # Match only vertices belonging to the animated foliage material.
    if leaf.all():mask=1.
    else:
        mat=np.zeros(len(m.polygons),dtype=np.int32)
        m.polygons.foreach_get('material_index',mat)
        sel=np.asarray([a.name.startswith(('枝叶','草木')) for a in m.materials])
        loops=np.empty(len(m.loops),dtype=np.int32)
        m.loops.foreach_get('vertex_index',loops)
        mask=np.zeros(len(p),'f');mask[loops.reshape(-1,3)[sel[mat]]]=1.
    ob.shape_key_add(name='静风',from_mix=False)
    times=sample(5)
    for axis,phase,amp,freq,label in [(0,z*1.67+y*.6,.041*np.minimum(z,1.),1.87,'东向'),(1,x*2.,.016,2.4,'北向')]:
        for i,fn in enumerate((np.sin,np.cos)):
            key=ob.shape_key_add(name=label+('甲' if i==0 else '乙'),from_mix=False)
            key.slider_min=-1.
            adjusted=p.copy()
            adjusted[:,axis]+=fn(phase)*amp*mask
            key.data.foreach_set('co',adjusted.ravel())
            curve(m.shape_keys,key.path_from_id('value'),times+1,(np.cos if i==0 else np.sin)(freq*clock[times]),cuts=True)
            counters['gust_keys']+=1

def scene_geometry():
    for no,(name,era,mid,begin,count,smooth,lo,hi) in enumerate(meta):
        if no%100==0:report('batch',no,'/',len(meta))
        parent=periods[era]
        a,_,b=name.partition(' · ')
        name=b or a
        col=collection('06  ·  入朝与值守' if mid else a+'  ·  '+name,parent)
        pivot=motion(mid,col,name) if mid else None
        part_name=part_names.get(ids[mid-1][1],ids[mid-1][1]) if mid else ''
        label=(name+'  ·  '+part_name if part_name else name)+('  /  曲面' if smooth else '  /  构件')
        me,org=geometry(label,begin,count,smooth,mid)
        if not len(me.polygons): continue
        ob=obj(label,me,col,pivot)
        ob.location=org
        if not mid and not gray:
            if name in hydroblend.SURFACES:
                counters['FLIP_shapes']+=hydroblend.embed(ob,name,curve)
            else:
                wind(ob,begin,count)
        show_in_era(ob,era)
        counters['displayed']+=len(me.polygons)
    report('geometry complete',dict(counters))

def joins():
    if gray:return
    file=Path(prefix+'.alt')
    if file.exists():
        ps=np.fromfile(file,'f').reshape(-1,8).astype(float)
        frames=np.arange(1,len(ps)+1)
        lens=data.cameras.new('接镜  ·  第二视点')
        lens.sensor_fit='HORIZONTAL';lens.sensor_width=36.;lens.clip_start=.065;lens.clip_end=18000.
        op=obj('摄影机  ·  接镜备用画面',lens,camera_col)
        op.rotation_mode='QUATERNION'
        dirs=ps[:,3:6]-ps[:,:3]
        q=continuous([Vector(p).to_track_quat('-Z','Y')[:] for p in dirs])
        curve(op,'location',frames,ps[:,:3],cuts=True)
        curve(op,'rotation_quaternion',frames,q,cuts=True)
        curve(lens,'lens',frames,18./np.tan(np.radians(ps[:,6])/2.),cuts=True)
        op['副画面权重']=0.
        curve(op,'["副画面权重"]',frames,ps[:,7],cuts=True)
    for file,label in AUDIO:
        path=AUDIO_DIR/(file+'.wav')
        audio=data.sounds.load(str(path))
        audio.name=label
        audio.use_fake_user=True
        audio.pack()
    data.texts.new('01  分句字幕.srt').write((AUDIO_DIR/'zh7.srt').read_text())

def finish():
    s['片名']='山河初定   /   The Dawn of a Dynasty'
    s['版本']='V8 · 石础入明'
    s['坐标']='单位 m  ·  +Y 向宫城北  ·  午门中线原点'
    s['年代']='1395 前后  ·  建筑推演详见 research/'
    s['路径']='共用三维摄影数据。成片的实时着色、声音和片尾字幕在外部完成。'
    text=data.texts.new('00  阅读我')
    text.write("""山 河 初 定    /    THE DAWN OF A DYNASTY

V8  ·  石础入明    /    24 fps  ·  1 至 3600 帧
第 1 至 480 帧共用一条环进轨迹。第 373 帧按明代台基标高对位。第 3313 帧回到现代。
片中叠化、旁白字幕、片名与声音由成片合成步骤处理。此处使用可编辑的可见性关键帧。
时间标记对应各个镜头。按数字键盘 0 切换摄影机视图。主摄影机动画和焦距可分别修改。
集合按地形、明代与今日分层，单位米。修改对象材质可调整相同用料的颜色、粗糙度与起伏。
在大纲搜索“骨架 · 入朝主角”，进入姿态模式调整。每人 14 骨，分部空物体仅作原始数据对照。
枝叶以形态键近似风场。93 名绑定角色中，部分群演共享网格。新增两翼 196 名静候人员以“侍班”逐排组织，无骨架。单独改变某一人物造型前，可先把数据块改为单用户。
在大纲视图搜索 FLIP 可选中水面。对象数据属性下的形态键保存了水面逐帧高度，评估时间控制播放。
内河第 1213 至 1416 帧正放，之后回放，204 个采样往返循环。石洼在第 2 至 105 帧、第 3421 至 3524 帧各播放一次。
这两片水面取自 Blender 原生流体的上表面，做了去噪、限幅与水位校正。石洼还缩小了垂直尺度。远处水面沿用水材质。
重新解算见 production/README.md。主工程播放无需外部缓存。
工程内置程序材质、Poly Haven 实拍贴图、灯光和雾效，采用 EEVEE。最终实时渲染和合成与此处的重拍会有光色差异。
副摄影机记录接镜视点，自定义属性“副画面权重”记录后期叠化用量。V7 混音、人声、音乐环境声数据块与字幕文本随工程打包。工程内未铺音序或烧录字幕。
主摄影机逐帧烘焙，切换镜头采用保持插值。焦点、光圈和近景补光可编辑。
资料来源、尺度取舍及重建说明见工程目录下的 research 和 README.md。
""")
    for area in [area for screen in data.screens for area in screen.areas if area.type=='VIEW_3D']:
        sp=area.spaces.active
        sp.clip_start=.075
        sp.clip_end=18000
        sp.region_3d.view_perspective='CAMERA'
        sp.region_3d.view_camera_zoom=7
        sp.overlay.show_overlays=False
        sp.shading.type='SOLID'
        sp.shading.color_type='MATERIAL'
        sp.shading.light='STUDIO'
        sp.shading.show_cavity=True
        sp.shading.cavity_type='WORLD'
    s.frame_set(24*82+13)
    bpy.context.view_layer.objects.active=s.camera
    s.camera.select_set(True)
    if not gray:
        import paving8
        paving8.apply()
    dest=ROOT/'blender'/(title+'.blend')
    dest.parent.mkdir(exist_ok=True)
    report('saving',dest,len(data.objects),'objects,',len(data.materials),'materials')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    report('saved',dest.stat().st_size,'bytes')
camera()
lighting()
scene_geometry()
if not gray:
    import rig4
    rig4.install(ids,ani,parts,roots,curve)
joins()
if not gray:
    import sky6
    sky6.apply(s)
    import flight7
    flight7.build_blender()
    import crown7
    crown7.build_blender()
finish()
