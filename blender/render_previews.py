import bpy
from mathutils import Vector
from config import PUBLIC


def render(name, direction, size=1600):
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.render.resolution_percentage = 100
    scene.render.resolution_x, scene.render.resolution_y = size, int(size*.65)
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform = 'Standard'
    scene.display.render_aa = '16'
    style = scene.display.shading
    style.light = 'STUDIO'
    style.color_type = 'MATERIAL'
    style.show_cavity = True
    style.cavity_type = 'WORLD'
    scene.display.matcap_ssao_distance = .004
    data = bpy.data.cameras.new('Preview')
    data.type = 'ORTHO'
    data.clip_start = .0001
    camera = bpy.data.objects.new('Preview', data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    q = (-Vector(direction)).to_track_quat('-Z', 'Y')
    camera.rotation_euler = q.to_euler()
    bpy.context.view_layer.update()
    verts = [q.inverted() @ (obj.matrix_world @ Vector(v))
             for obj in scene.objects if obj.type=='MESH' and not obj.hide_render
             for v in obj.bound_box]
    lo = Vector(map(min,zip(*verts)))
    hi = Vector(map(max,zip(*verts)))
    data.ortho_scale = max(hi.x-lo.x, (hi.y-lo.y)/.65)*1.08
    camera.location = q @ ((lo+hi)*.5+Vector((0,0,5)))
    scene.render.filepath = str(PUBLIC/'previews'/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(camera, do_unlink=True)
