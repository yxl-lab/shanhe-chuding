"""Editable water materials for the integrated Blender master.
Use the original FLIP geometry as the large-scale surface. Residual detail lives
in layered height signals that share stable world coordinates across mesh islands.
"""
def shade(mat,pr,puddle):
    tree=mat.node_tree
    connect=tree.links.new
    def node(kind,text,x,y):
        a=tree.nodes.new('ShaderNode'+kind)
        a.label=text
        a.location=(x,y)
        return a
    # Keep original IOR, refraction and thickness settings on the existing BSDF.
    mat['FLIP']='石洼' if puddle else '内河及宫濠'
    mat['微波说明']='底层起伏来自 FLIP 形态键。世界空间细纹与粗糙度可在此单独调节。'
    pr.location=(1100,340)
    pr.inputs['Base Color'].default_value=(.80,.864,.821,1) if puddle else (.069,.119,.115,1.)
    pr.inputs['Roughness'].default_value=.043 if puddle else .075
    mat.diffuse_color=pr.inputs['Base Color'].default_value
    xyz=node('NewGeometry','连续世界坐标  ·  米',-1400,130)
    layers=[]
    bands=('柔波','细纹') if puddle else ('柔波','细纹','交叉风波')
    mat['波段数']=len(bands)
    for j,tag in enumerate(bands):
        h=235-474*j
        direction=node('VectorMath',tag+'  ·  方向',-1170,h)
        direction.operation='MULTIPLY'
        direction.inputs[1].default_value=(.96,.88,.04) if puddle else ((.92,.52,.01),(1.,.44,.02),(.22,1.04,.02))[j]
        connect(xyz.outputs['Position'],direction.inputs[0])
        lateral=node('VectorMath',tag+'  ·  位移',-962,h)
        lateral.operation='ADD'
        connect(direction.outputs[0],lateral.inputs[0])
        delta=lateral.inputs[1]
        if not puddle:
            # Ensure constant advection through the active interval. The coordinate
            # shift is animated, avoiding scripted drivers and Add-on dependencies.
            rate=((.21,-.052,0.),(.127,.064,0.),(-.034,.108,0.))[j]
            for frame in (1,3600):
                delta.default_value=tuple(v*(1225-frame)/24 for v in rate)
                delta.keyframe_insert('default_value', frame=frame)
        noise=node('TexNoise',tag+'  ·  起伏',-725,h)
        noise.noise_dimensions='3D'
        noise.inputs['Scale'].default_value=(10.,34.)[j] if puddle else (3.8,15.1,23.6)[j]
        noise.inputs['Detail'].default_value=2.1 if not j else 1.5
        noise.inputs['Roughness'].default_value=.46 if not j else .39
        noise.inputs['Distortion'].default_value=.13 if not j else .18
        connect(lateral.outputs[0],noise.inputs['Vector'])
        layers.append(noise.outputs['Fac'])
    if not puddle:
        anim=tree.animation_data
        for layer in anim.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fcu in bag.fcurves:
                        for k in fcu.keyframe_points:k.interpolation='LINEAR'
    ramp=node('ValToRGB','波谷与受光面的水色',-330,523)
    ramp.color_ramp.elements[0].color=(.628,.711,.686,1.) if puddle else (.032,.073,.081,1.)
    ramp.color_ramp.elements[1].color=(.911,.937,.885,1.) if puddle else (.152,.186,.146,1.)
    ramp.color_ramp.elements[0].position=.24
    ramp.color_ramp.elements[1].position=.76
    connect(layers[0],ramp.inputs['Fac']);connect(ramp.outputs['Color'],pr.inputs['Base Color'])
    gloss=node('MapRange','反射宽度',-225,157)
    gloss.clamp=True
    for key,v in [('From Min',.21),('From Max',.77),('To Min',.032 if puddle else .049),('To Max',.062 if puddle else .112)]:gloss.inputs[key].default_value=v
    connect(layers[0],gloss.inputs['Value']);connect(gloss.outputs['Result'],pr.inputs['Roughness'])
    prev=None
    for i,tag in enumerate(bands):
        bump=node('Bump',tag+'  ·  微法线',-112+358*i,-560-112*i)
        bump.inputs['Strength'].default_value=(.063,.041)[i] if puddle else (.292,.211,.137)[i]
        bump.inputs['Distance'].default_value=(.000034,.000016)[i] if puddle else (.0067,.0022,.00129)[i]
        connect(layers[i],bump.inputs['Height'])
        if prev is not None:connect(prev,bump.inputs['Normal'])
        prev=bump.outputs['Normal']
    connect(prev,pr.inputs['Normal'])
