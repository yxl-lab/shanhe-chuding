"""Blender 5.3 compatibility layer for the court procession.

All .ani transform matrices operate on the unposed metre-scale figure.
The 6 per-actor draw matrices come first. 6 auxiliary matrices per actor
follow. Parent-relative pose curves are baked after reconstructing the
two non-deforming thigh guides. No runtime Python handler is required.
"""
import numpy as np
from collections import defaultdict

# Foot, foot, pelvis, upper torso, clasp, head, hem/hem, drape/drape,
# shin/shin, thigh/thigh. +Y is forward in the local figure.
BONES = [
    ('Foot.L',10,(-.088,0,.098),(-.088,.181,.032)),
    ('Foot.R',11,(.088,0,.098),(.088,.181,.032)),
    ('Pelvis',-1,(0,0,1.014),(0,0,1.14)),
    ('Chest',2,(0,0,1.14),(0,.014,1.435)),
    ('Clasp',3,(0,.142,1.211),(0,.323,1.211)),
    ('Head',3,(0,.014,1.435),(0,.012,1.716)),
    ('Hem.L',2,(-.134,0,.973),(-.179,0,.15)),
    ('Hem.R',2,(.134,0,.973),(.179,0,.15)),
    ('Sleeve.L',3,(-.197,0,1.394),(-.267,.026,.585)),
    ('Sleeve.R',3,(.197,0,1.394),(.267,.026,.585)),
    ('Shin.L',12,(-.088,0,.556),(-.088,0,.098)),
    ('Shin.R',13,(.088,0,.556),(.088,0,.098)),
    ('Thigh.L',2,(-.088,0,1.014),(-.088,0,.556)),
    ('Thigh.R',2,(.088,0,1.014),(.088,0,.556)),
]


def weights(part,verts):
    """Same vertex-local weight kernel as in skin4.metal."""
    x,y,z=verts.T
    def ramp(a,b,h):
        t=np.clip((h-a)/(b-a),0.,1.)
        return t*t*(3.-2.*t)
    if part<2:
        k=ramp(.08,.204,z)
        return {part:1.-k,10+part:k}
    if part==2:
        r=ramp(-.17,.17,x);k=1.-ramp(.135,.986,z)
        return {2:1.-k,6:k*(1.-r),7:k*r}
    if part==3:
        k=ramp(1.035,1.38,z)
        return {2:1.-k,3:k}
    if part==4:
        k=ramp(.145,.26,y)*ramp(.73,1.135,z)
        firm=ramp(1.13,1.424,z)*(1.-k)
        hang=1.-k-firm
        return {3:firm,4:k,8:hang*(x<=0),9:hang*(x>0)}
    return {5:np.ones_like(z)}


def mesh_bind(ob,part):
    p=np.empty((len(ob.data.vertices),3),'f')
    ob.data.vertices.foreach_get('co',p.ravel())
    for idx,w in weights(part,p).items():
        ids=np.flatnonzero(w>1.e-7)
        if not len(ids): continue
        vg=ob.vertex_groups.new(name=BONES[idx][0])
        # Exact repeated weights are common in revolved profiles.
        slots=defaultdict(list)
        for i in ids:slots[float(w[i])].append(int(i))
        for a,indices in slots.items():vg.add(indices,a,'REPLACE')


def make_skeleton(rig):
    import bpy
    ctx=bpy.context
    ctx.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    edit=rig.data.edit_bones
    for j,(name,parent,head,tail) in enumerate(BONES):
        b=edit.new(name)
        b.head=head
        b.tail=tail
        b.use_deform=j<12
        b.envelope_distance=.04
    for name,parent,_,_ in BONES:
        if parent>=0:edit[name].parent=edit[BONES[parent][0]]
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.select_set(False)
    rig.data.display_type='OCTAHEDRAL'
    rig.data.show_names=False
    return np.asarray([np.array(rig.data.bones[name].matrix_local) for name,*_ in BONES])


def thigh_matrices(world):
    """Reconstruct the upper leg from the same hip and ankle construction as actors.Walk."""
    result=[]
    for i,x in enumerate((-.088,.088)):
        def point(mapping,z):
            return (world[:,mapping]@np.array((x,0,z,1.)))[:,:3]
        joint=point(2,.937)
        knee=point(10+i,.556)
        def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
        Z=unit(joint-knee)
        X=unit(np.cross((0.,1.,0.),Z))
        Y=np.cross(Z,X)
        M=np.zeros((len(joint),4,4))
        M[:,:3,:3]=np.stack([X,Y,Z],axis=-1)*np.linalg.norm(world[:,2,:3,0],axis=1)[:,None,None]
        M[:,:3,3]=joint-M[:,:3,:3]@np.array((x,0.,1.014))
        M[:,3,3]=1.
        result.append(M)
    return np.stack(result,axis=1)


def frame_range(a):
    active=np.flatnonzero(np.max(np.abs(np.diff(a,axis=0)),axis=(1,2))>1.e-7)
    if not len(active):return np.array([0])
    return np.arange(active[0],active[-1]+2)


def bake(rig,world,frames,rest,curve):
    from mathutils import Matrix
    world=np.concatenate((world,thigh_matrices(world)),axis=1)
    for i,(name,parent,*_) in enumerate(BONES):
        bone=rig.pose.bones[name]
        bone.rotation_mode='QUATERNION'
        # Basis = rest^-1 (worldParent^-1 world) rest
        relative=(np.linalg.inv(world[:,parent])@world[:,i]) if parent>=0 else world[:,i]
        local=np.linalg.inv(rest[i])@relative@rest[i]
        for prop,v in [('location',local[:,:3,3]),('scale',np.linalg.norm(local[:,:3,:3],axis=1))]:
            if np.max(np.abs(v-v[0]))<2.e-6:
                setattr(bone,prop,tuple(v[0]))
            else:
                curve(rig,bone.path_from_id(prop),frames+1,v)
        rot=np.array([Matrix(m.tolist()).to_quaternion()[:] for m in local])
        if len(rot)>1:
            flip=np.sum(rot[1:]*rot[:-1],axis=1)<0
            rot[1:]*=np.where(np.cumsum(flip)%2,-1.,1.)[:,None]
        if np.max(np.abs(rot-rot[0]))<2.e-6:
            bone.rotation_quaternion=tuple(rot[0])
        else:
            curve(rig,bone.path_from_id('rotation_quaternion'),frames+1,rot)


def install(ids,ani,parts,roots,curve):
    import bpy
    assert len(ids)==558 and ani.shape==(3600,1117,4,4)
    meshes=defaultdict(list)
    for ob in bpy.data.objects:
        if ob.type=='MESH' and ob.parent and ob.parent.get('变换编号'):
            meshes[ob.parent['变换编号']].append(ob)
    assert set(meshes)==set(parts)
    # Preserve the export-space attachment empties. They are independent of
    # the deformed geometry and remain useful for comparing with a recapture.
    for obj in parts.values():
        obj.empty_display_size=.003
        obj.hide_select=True
        obj['用途']='原始世界变换参考。人物网格由同行的 Armature 变形。'
    skeleton=None
    bound={}
    for i,root in sorted(roots.items()):
        name='入朝主角' if not i else f'群演 {i:03d}'
        group=root.users_collection[0]
        if skeleton is None or i==1:
            skeleton=bpy.data.armatures.new('公服 · '+('主角骨架' if i==0 else '群演骨架'))
        if i<=1:
            rig=bpy.data.objects.new('骨架 · '+name,skeleton)
        else:
            rig=template.copy()
            rig.animation_data_clear()
            rig.name='骨架 · '+name
        group.objects.link(rig)
        rig.parent=root
        rig['人物序号']=i
        rig['局部轴向']='米制，+Y 为正前。选中骨架，在姿态模式调整。'
        rig['原始动画']='脚印约束、两段腿解析解、躯干与垂袖的程序化表演。无动作捕捉。'
        if i<=1:
            rest=make_skeleton(rig)
            template=rig
        columns=np.r_[6*i+1:6*i+7,559+6*i:565+6*i]
        frames=frame_range(ani[:,6*i+3])
        local=ani[frames[:,None],columns].astype('d')
        local[:,:,:3,3]-=np.asarray(root.location)
        bake(rig,local,frames,rest,curve)
        for j,mid in enumerate(columns[:6]):
            for ob in meshes[mid]:
                ob.parent=rig
                key=ob.data.as_pointer()
                if key not in bound:
                    mesh_bind(ob,j)
                    bound[key]=j
                else:assert bound[key]==j
                assert ob.vertex_groups
                mod=ob.modifiers.new('行步 · 公服蒙皮','ARMATURE')
                mod.object=rig
                mod.use_bone_envelopes=False
                mod.use_vertex_groups=True
                mod.use_deform_preserve_volume=False
        if i%20==0: print('Court skeleton',i+1,'baked',len(frames),'frames',flush=True)
    print('Skinning complete',len(roots),'characters',sum(map(len,meshes.values())),'objects',
          len(bound),'distinct meshes',len(BONES),'bones per actor',flush=True)
