import bpy
from mathutils import Vector
from lib.hierarchy import empty


def track(obj, name, keys, linear=False):
    """One strip per object per named clip. Isolate tracks when sampling previews."""
    anim = obj.animation_data_create()
    action = bpy.data.actions.new(name+'_'+obj.name)
    anim.action = action
    rest = {prop: getattr(obj, prop).copy() for prop in keys}
    for prop, steps in keys.items():
        for frame, value in steps:
            setattr(obj, prop, value)
            obj.keyframe_insert(data_path=prop, frame=frame)
    for fcurve in action.fcurves:
        for point in fcurve.keyframe_points:
            point.interpolation = 'LINEAR' if linear else 'BEZIER'
            point.handle_left_type = point.handle_right_type = 'AUTO_CLAMPED'
    anim.action = None
    nla = anim.nla_tracks.new()
    nla.name = name
    nla.strips.new(name, 0, action)
    for prop, value in rest.items():
        setattr(obj, prop, value)


def move(obj, name, delta, order):
    start = obj.location.copy()
    d = Vector(delta)*.001
    delay = min(order*4, 40)
    keys = [(0,start)]
    if delay:
        keys.append((delay,start))
    if name == 'L1_explode':
        keys.append(((delay+60)//2, start+d*.5+Vector((0,0,d.length*.18))))
    keys.append((60,start+d))
    track(obj, name, {'location': keys})


def explode(root, detail=False):
    if detail:
        for child in root.children:
            if child.get('id'):
                move(child, 'L3_explode', child['travel_mm'], child['order'])
        return
    for cat in root.children:
        move(cat, 'L1_explode', cat['travel_mm'], cat['order'])
        for sub in cat.children:
            move(sub, 'L2_'+cat['id'], sub['travel_mm'], sub['order'])
            if cat['id'] != 'wheelset':
                continue
            # Each wheel shares logical SUB ids but needs opposite L1 travel.
            for mesh in list(sub.children):
                sign = 1 if mesh.name.split('.')[0].endswith('-front') else -1
                carrier = empty('CAT_wheelset_'+mesh.name[5:],sub,sub['origin_mm'])
                mesh.parent = carrier
                carrier['travel_mm'] = [sign*345,0,0]
                move(carrier, 'L1_explode', carrier['travel_mm'], cat['order'])


def pose(name, frame):
    # Exporter restores evaluated transforms on a depsgraph refresh. Freeze at
    # frame zero and sample only the requested action for the still render.
    bpy.context.scene.frame_set(0)
    for obj in bpy.context.scene.objects:
        anim = obj.animation_data
        if not anim:
            continue
        obj.location = (Vector(obj['origin_mm']) - Vector(obj.parent['origin_mm']))*.001
        obj.rotation_euler = (0, 0, 0)
        obj.scale = (1, 1, 1)
        for nla in anim.nla_tracks:
            if nla.name != name:
                continue
            for curve in nla.strips[0].action.fcurves:
                getattr(obj, curve.data_path)[curve.array_index] = curve.evaluate(frame)
        obj.animation_data_clear()
    bpy.context.view_layer.update()
