"""Append standalone editable studies to the current bike.blend in Blender 3.6."""
from pathlib import Path
import json
import bpy
from mathutils import Vector

target = Path(bpy.data.filepath)
assert target.name == 'bike.blend'
work = target.parents[1]/'qa/disc-study'
refs = json.loads((work/'refs.json').read_text())
for index, (title,ref) in enumerate(refs.items(),1):
    label = f'{index:02} {title}'
    source = work/'cache'/(title+'.blend')
    if label in bpy.data.scenes or not source.exists():
        continue
    with bpy.data.libraries.load(str(source)) as (data,out):
        out.scenes = [title]
    scene = out.scenes[0]
    scene.name = label
    scene['Reference'] = ref['page']
    scene['Model'] = 'Approximate study | shared assembly coordinates'
    # Web exports include interchangeable mounts. These studies are disc only.
    for obj in list(scene.objects):
        if obj.get('brake')=='rim':
            bpy.data.objects.remove(obj,do_unlink=True)
    assert sum(obj.get('brake')=='disc' for obj in scene.objects)==2
    scene['Faces'] = sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH')
    scene.world = bpy.data.worlds.get('World')
    scene.frame_set(1)
    scene.camera = next(m.camera for m in scene.timeline_markers if m.frame==1)
    scene.render.resolution_percentage = 100

first = bpy.data.scenes['01 Specialized Tarmac SL9']
bpy.context.window.scene = first
for area in bpy.context.screen.areas:
    if area.type!='VIEW_3D':
        continue
    v = area.spaces.active
    v.overlay.show_overlays = False
    v.shading.color_type = 'MATERIAL'
    v.shading.show_cavity = True
    v.shading.cavity_type = 'BOTH'
    v.region_3d.view_location = Vector((.095,0,.60))
    v.region_3d.view_distance = 1.02
    v.region_3d.view_rotation = Vector((-.32,1,-.15)).to_track_quat('-Z','Y')
    v.region_3d.view_perspective = 'ORTHO'
    area.tag_redraw()
print(len(bpy.data.scenes),first.name,first['Faces'])
bpy.context.view_layer.update()
import runpy
runpy.run_path(str(target.parent/'disc_sl9.py'))['fit_sl9'](first)

# Keep reference links available even when the project moves off this machine.
if all(f'{i:02} {name}' in bpy.data.scenes for i,name in enumerate(refs,1)):
    note = bpy.data.texts.get('00 ROAD | 车架索引') or bpy.data.texts.new('00 ROAD | 车架索引')
    note.clear()
    note.use_fake_user = True
    note.write('2026-12-14   碟刹公路车架研究 | 右上角切换场景，进入相机视图后用第 1–6 帧切换角度。\n'
               '传动侧 / 斜前 / 正前 / 斜后 / 碟刹侧 / 俯视\n'
               '含历史车型。SL9 按 56 码主要坐标调整，其余共用装配基准。轮廓近似，非制造数据。\n'
               '图片按网页标注提取，可能包含其他配置或局部。Lotus 为电助力车架示意。\n')
    for i,(name,ref) in enumerate(refs.items(),1):
        scene = bpy.data.scenes[f'{i:02} {name}']
        scene['Reference'] = ref['page']
        scene['Gallery'] = '//../qa/disc-study/index.html#m%02d' % i
        note.write(f"\n{scene.name}  |  {scene['Faces']:,} faces\n{ref['page']}\n")
        for j,(url,_) in enumerate(ref['images'],1):
            note.write(f'  {j:02}  {url}\n')
    print('Index ready',len(note.lines))
