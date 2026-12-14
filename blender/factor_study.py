"""Run in Blender 3.6's Text Editor on the fresh factor.blend, then save the project."""
import sys
from pathlib import Path
from math import pi
import bpy
from mathutils import Vector, Euler

directory = Path(__file__).resolve().parent
if str(directory) not in sys.path:
    sys.path.insert(0, str(directory))
# Opening another .blend keeps Python modules alive. Refresh only this
# project's generators so an earlier study cannot supply a stale catalogue.
for name, module in list(sys.modules.items()):
    if name.split('.')[0] in ('config','parts','lib','details'):
        source = getattr(module,'__file__',None)
        if source and directory in Path(source).resolve().parents:
            del sys.modules[name]
from config import BUILDS, CATEGORIES, FRONT, REAR, BARS
from lib.hierarchy import empty, node
from lib.anim import explode
from lib.materials import material
from parts import frameset, cockpit, black_inc, wheelset, groupset, saddle, pedals

CENTER = Vector((.093,0,.51))
bars = [b for b in BUILDS['cockpit'] if b['type']!=b['id']]
wheels = [w for w in BUILDS['wheelset'] if 'spokes' in w]


def prepare(scene, name):
    scene.name = name
    bpy.context.window.scene = scene
    scene.frame_start, scene.frame_end = 0, 60
    scene.frame_set(0)
    scene.render.fps = 30
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.length_unit = 'MILLIMETERS'
    scene.view_settings.view_transform = 'Standard'
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.render.resolution_x, scene.render.resolution_y = 2560, 1600
    scene.render.resolution_percentage = 100
    scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = 'WORLD'
    scene.display.matcap_ssao_distance = .004
    scene.render.film_transparent = True
    cam = bpy.data.cameras.new(name)
    cam.type, cam.ortho_scale = 'ORTHO', 1.95
    scene.camera = bpy.data.objects.new(name+' · Side',cam)
    scene.collection.objects.link(scene.camera)
    scene.camera.location = CENTER+Vector((0,-4,0))
    scene.camera.rotation_euler = (pi/2,0,0)


def front_views(scene):
    # Keep both inspection cameras on the same target for all frame sizes.
    target = Vector((.45,0,.756))
    for label,direction in [('Front',(1,0,0)),('Three-quarter',(1,-.64,.25))]:
        data = bpy.data.cameras.new(label)
        data.type, data.ortho_scale = 'ORTHO', 1.03
        cam = bpy.data.objects.new(scene.name+' · '+label,data)
        scene.collection.objects.link(cam)
        cam.location = target+Vector(direction)*3
        cam.rotation_euler = (-Vector(direction)).to_track_quat('-Z','Y').to_euler()


def discard(obj):
    for child in list(obj.children_recursive)[::-1]:
        bpy.data.objects.remove(child,do_unlink=True)
    bpy.data.objects.remove(obj,do_unlink=True)


def road_bike(frame):
    root = empty('Factor '+frame['model'])
    bar = next(b for b in bars if b['id']==frame['cockpit'])
    wheel = next(w for w in wheels if w['id']==frame['wheelset'])
    root['barstem'], root['wheels'] = bar['model'], wheel['model']
    carrier = {key:node(root,key,delta) for key,delta in CATEGORIES.items()}
    frameset.build(carrier['frameset'],frame,study=True)
    # Each scene owns its paint even though the original modeller uses the
    # same material keys in every individual glTF export.
    for key in ('paint','trim'):
        mat = bpy.data.materials.get('RBA.'+key)
        if mat: mat.name = frame['model']+' · '+key
    cockpit.road_bar(carrier['cockpit'],bar,study=True)
    black_inc.build(carrier['wheelset'],wheel,study=True)
    # Keep only the shared tyres, valves, rotor mounts and HG driver. The
    # custom model already includes the correct shells, spokes and axles.
    holder = empty('Tyres and cassette interface')
    wheelset.build(holder,wheel)
    for obj in list(holder.children):
        if obj.get('id') in ('tire','tube-valve','rotor-mount'):
            obj.parent = carrier['wheelset']
        if obj.get('id')=='hub':
            anchor = next(child for child in carrier['wheelset'].children if child['id']=='hub')
            for mesh in list(obj.children):
                if mesh.get('driver')=='HG': mesh.parent = anchor
    discard(holder)
    for module,key in [(groupset,'groupset'),(saddle,'saddle'),(pedals,'pedals')]:
        module.build(carrier[key])
    for obj in list(root.children_recursive)[::-1]:
        if (obj.get('optional') or obj.get('brake')=='rim' or obj.get('actuation')=='cable'
                or obj.get('shift')=='mechanical'
                or obj.get('meter') in ('spider','pedal') or obj.get('internal') or obj.get('nipple')):
            discard(obj)
    explode(root)
    for obj in root.children_recursive:
        if obj.animation_data:
            for track in obj.animation_data.nla_tracks:
                track.mute = track.name!='L1_explode'


def compare(items, wheels_view):
    for i,item in enumerate(items):
        x = CENTER.x+(i%3-1)*.615
        z = CENTER.z+.286-(i//3)*.572
        root = empty(item['model'])
        if wheels_view:
            black_inc.build(root,item,study=True)
            # Show both wheel halves. In particular, the HYPER 62 and SIXTY
            # TWO differ at the front even though both rear wheels have 20 spokes.
            for name,axle,offset in [('Front',FRONT,-.148),('Rear',REAR,.148)]:
                wheel = empty(name+' · '+item['model'],root)
                wheel.location.x = offset
                wheel.rotation_euler.z = -.66
                wheel.scale *= .55
                for mesh in list(root.children_recursive):
                    if mesh.type!='MESH' or not mesh.name.split('.')[0].endswith('-'+name.lower()):
                        continue
                    mesh.location = (Vector(mesh.parent['origin_mm'])-axle)*.001
                    mesh.parent = wheel
            for obj in list(root.children):
                if obj.get('id'): discard(obj)
            pivot = Vector()
        else:
            cockpit.road_bar(root,item,study=True)
            root.rotation_euler = Euler((.12,.51,-1.15))
            pivot = BARS
        for obj in list(root.children_recursive)[::-1]:
            if obj.get('nipple') or obj.get('id') in ('bar-tape','computer-mount'):
                discard(obj)
        root.location = Vector((x,0,z))-root.rotation_euler.to_matrix()@pivot*.001*root.scale.x
        text = bpy.data.curves.new(item['model'],'FONT')
        text.body = item['model']
        if wheels_view:
            text.body += '    %d / %d' % tuple(item['spokes'])
        text.align_x = 'CENTER'
        text.size = .038
        text.materials.append(material('alloy'))
        label = bpy.data.objects.new('Label · '+item['model'],text)
        label.location = (x,0,z-.221 if wheels_view else z-.217)
        label.rotation_euler.x = pi/2
        bpy.context.scene.collection.objects.link(label)


def main():
    first = bpy.context.scene
    if len(bpy.data.scenes)!=1 or set(first.objects.keys())-{'Cube','Light','Camera'}:
        raise ValueError('Start from a fresh General project')
    # Preserve the starter collection without including it in the study.
    for obj in first.objects:
        obj.hide_render = obj.hide_viewport = True
    for i,frame in enumerate(f for f in BUILDS['frameset'] if f['brand']=='Factor'):
        prepare(first if i==0 else bpy.data.scenes.new('Road'),f'0{i+1} · Factor '+frame['model'])
        front_views(bpy.context.scene)
        road_bike(frame)
        print(frame['model'],len(bpy.context.scene.objects),flush=True)
    prepare(bpy.data.scenes.new('Road'),'05 · Black Inc · Wheels')
    compare(wheels,True)
    prepare(bpy.data.scenes.new('Road'),'06 · Factor & Black Inc · Cockpits')
    compare(bars,False)
    for obj in list(bpy.data.objects):
        if obj.name.startswith('CAM_'): discard(obj)
    bpy.context.window.scene = first
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type!='VIEW_3D': continue
                space.overlay.show_overlays = False
                space.shading.color_type = 'MATERIAL'
                space.shading.show_cavity = True
                space.shading.cavity_type = 'WORLD'
                rv = space.region_3d
                rv.view_location = CENTER
                rv.view_distance = 1.63
                rv.view_rotation = Euler((pi/2,0,0)).to_quaternion()
                rv.view_perspective = 'ORTHO'
    print('Factor Road ready',flush=True)


if __name__=='__main__':
    main()
