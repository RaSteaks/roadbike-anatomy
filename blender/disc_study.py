"""Build high-density disc frames in batches, then assemble the cached scenes."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

directory = Path(__file__).resolve().parent
sys.path.insert(0, str(directory))
from config import BUILDS, ROOT
from disc_profiles import PROFILES
from lib.hierarchy import empty
from parts import frameset

work = ROOT/'qa/disc-study'
cache = work/'cache'
cache.mkdir(parents=True, exist_ok=True)
views = [
    ('Drive', (0,-1,0)), ('Front 45', (1,-1,.32)), ('Front', (1,0,0)),
    ('Rear 45', (-1,1,.34)), ('Brake side', (0,1,0)), ('Top', (0,0,1)),
]


def build(title, spec):
    family, *values = spec.split()
    option = next(row for row in BUILDS['frameset']
                  if row.get('study')==title or row['id']==family and not values)
    scene = bpy.context.scene
    scene.name = title
    scene.unit_settings.length_unit = 'MILLIMETERS'
    root = empty(title)
    root['profile'] = spec
    root['basis'] = 'Estimated variant' if values else 'Project study'
    frameset.build(root,option,study=True)
    for obj in list(scene.objects):
        if obj.name.startswith('CAM_'):
            bpy.data.objects.remove(obj,do_unlink=True)
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.show_cavity = True
    scene.render.resolution_x,scene.render.resolution_y = 1800,1280
    scene.frame_end = 6
    for frame,(label,direction) in enumerate(views,1):
        data = bpy.data.cameras.new(label)
        data.type,data.ortho_scale = 'ORTHO',1.19
        cam = bpy.data.objects.new(label,data)
        scene.collection.objects.link(cam)
        cam.location = Vector((.095,0,.60))+Vector(direction)*3
        cam.rotation_euler = (-Vector(direction)).to_track_quat('-Z','Y').to_euler()
        if label=='Top':
            cam.rotation_euler = (0,0,0)
        scene.timeline_markers.new(label,frame=frame).camera = cam
        if frame==1:
            scene.camera = cam
    scene.frame_set(1)
    faces = sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH')
    print(title,faces,flush=True)
    assert faces>200000
    bpy.data.libraries.write(str(cache/(title+'.blend')),{scene},compress=True)


args = sys.argv[sys.argv.index('--')+1:]
if args[0]=='batch':
    for title,spec in list(PROFILES.items())[int(args[1])::int(args[2])]:
        if (cache/(title+'.blend')).exists():
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        build(title,spec)
