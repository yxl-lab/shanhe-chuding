"""Native EEVEE grade, keeping the sky visible without using its full energy for bounce."""
import bpy
def apply(s):
    if s.get('天空版本')==2:return
    t=s.world.node_tree
    def find(tree,label):return next(n for n in tree.nodes if n.label==label)
    bg=find(t,'散射光'); bg.location=(390,65)
    find(t,'世界').location=(615,65)
    light=t.nodes.new('ShaderNodeLightPath')
    light.location=(-470,-265); light.label='相机视线'
    mod=t.nodes.new('ShaderNodeMath'); mod.operation='MULTIPLY_ADD'
    mod.label='天幕与庭院环境光';mod.location=(128,-160)
    mod.inputs[1].default_value=.69
    mod.inputs[2].default_value=.37
    t.links.new(light.outputs['Is Camera Ray'],mod.inputs[0])
    t.links.new(mod.outputs[0],bg.inputs['Strength'])
    r=find(t,'霞光至天青').color_ramp
    for e,c in zip(r.elements,[(.941,.756,.664,1),(.404,.517,.653,1),(.148,.225,.353,1)]):e.color=c
    c=s.compositing_node_group
    find(c,'雾量').inputs[1].default_value=.355
    find(c,'雾色').inputs[7].default_value=(.428,.471,.508,1.)
    s.world.mist_settings.start=40
    s.world.mist_settings.depth=3080
    s.view_settings.exposure=-.21
    s.view_settings.look='AgX - Medium High Contrast'
    for mat in bpy.data.materials:
        if mat.get('FLIP')=='内河及宫濠':
            tree=mat.node_tree
            bsdf=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
            bsdf.inputs['Transmission Weight'].default_value=.26
            ramp=bsdf.inputs['Base Color'].links[0].from_node.color_ramp
            ramp.elements[0].color=(.045,.131,.129,1.)
            ramp.elements[1].color=(.157,.237,.149,1.)
    s['天空版本']=2
    s['原生重拍']='世界节点的天幕与庭院环境光分离。合成节点可调整雾色和雾量。'
    for lamp in bpy.data.lights:
        if lamp.type=='SUN':lamp.angle=.029
