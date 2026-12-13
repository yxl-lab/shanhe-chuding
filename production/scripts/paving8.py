"""EEVEE stone flags. Keep the large top flat, preserve individual recessed bevels."""
import bpy, numpy as np
from pathlib import Path
def correct(me):
    slots=[i for i,m in enumerate(me.materials) if m and (m.name.startswith(('甬道 · 素石','丹墀 · 哑光墁砖')) or '逐块桥面石' in me.name)]
    if not slots or not len(me.polygons) or '曲面' in me.name:return 0
    s=np.empty(len(me.polygons),dtype=np.bool_)
    flags=np.empty(len(me.polygons),dtype=np.int32)
    me.polygons.foreach_get('material_index',flags)
    me.polygons.foreach_get('use_smooth',s)
    mask=s & np.isin(flags,slots)
    if not mask.any():return 0
    s[mask]=False
    me.polygons.foreach_set('use_smooth',s)
    me.update()
    print('Planar course',me.name,mask.sum(),flush=True)
    return int(mask.sum())
def apply():
    changed=sum(correct(me) for me in bpy.data.meshes)
    print('Paving total modified:',changed,flush=True)
    return changed
if __name__=='__main__':
    count=apply()
    if count:
        assert not bpy.utils.blend_paths()
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'tmp'/'paving.blend'),compress=True)
        s=bpy.context.scene
        s.render.resolution_percentage=25
        s.eevee.taa_render_samples=8
        s.render.image_settings.file_format='PNG'
        s.frame_set(1105)
        s.render.filepath=str(Path.cwd()/'qa'/'paving-after.png')
        bpy.ops.render.render(write_still=True)
        print('Paving test complete')
