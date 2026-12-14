"""Six road disc rotors in one scene; the viewer shows one `rotorType` at a time.

Every part node carries one child per construction that uses it, so the
explode clip and the pick ids stay shared across the comparison.
"""
import bpy
import bmesh
from lib.geom import Y, O, Shape
from lib.hierarchy import empty, node
from lib.anim import track
from parts.rotors import TYPES, draw

R = 80
# Axial travel in mm; +Y is the outboard face that carries rivet heads,
# bolts and the lockring.
PARTS = [
    ('rotor-fixings', (0, 70, 0)),
    ('rotor-rivets', (0, 36, 0)),
    ('rotor-track', (0, 12, 0)),
    ('rotor-core', (0, -14, 0)),
    ('rotor-carrier', (0, -42, 0)),
]
VIEW = (.42, 1, .3)


def build():
    root = empty('Rotor')
    nodes = {}
    for order, (key, delta) in enumerate(PARTS):
        nodes[key] = node(root, key, delta, O, order=order, direction=VIEW)
    for kind in TYPES:
        shapes = {}
        for key, parent in nodes.items():
            anchor = empty(kind+'_'+key, parent)
            anchor['rotorType'] = kind
            shapes[key.split('-', 1)[1]] = Shape(anchor, kind+'-'+key)
        draw(shapes, kind, O, R)
        for layer, g in shapes.items():
            if g.verts:
                g.finish()
            else:
                remove(g.parent)
        if kind == 'freeza':
            # The sandwich opens in three: the outer skin travels with the
            # track, the alloy core stays and the inner skin moves inboard.
            skin = empty('freeza_inner-skin', nodes['rotor-core'])
            skin['rotorType'] = kind
            anchor = next(o for o in nodes['rotor-track'].children if o.get('rotorType') == kind)
            split_skin(anchor, skin)
            track(skin, 'L3_explode', {'location': [(0, skin.location.copy()), (10, skin.location.copy()),
                                                    (60, skin.location-Y*.012)]})
    return root


def remove(obj):
    bpy.data.objects.remove(obj, do_unlink=True)


def split_skin(track_anchor, skin_anchor):
    """Move the inboard steel skin (y < 0) into its own mesh under the core."""
    mesh_obj = track_anchor.children[0]
    bm = bmesh.new()
    bm.from_mesh(mesh_obj.data)
    inner = [f for f in bm.faces if all(v.co.y < -.0002 for v in f.verts)]
    copy = bmesh.new()
    lookup = {}
    for f in inner:
        verts = []
        for v in f.verts:
            if v not in lookup:
                lookup[v] = copy.verts.new(v.co)
            verts.append(lookup[v])
        nf = copy.faces.new(verts)
        nf.material_index = f.material_index
        nf.smooth = f.smooth
    bmesh.ops.delete(bm, geom=inner, context='FACES')
    bm.to_mesh(mesh_obj.data)
    bm.free()
    data = bpy.data.meshes.new('MESH_freeza-inner-skin')
    copy.to_mesh(data)
    copy.free()
    for mat in mesh_obj.data.materials:
        data.materials.append(mat)
    data.use_auto_smooth = True
    data.auto_smooth_angle = .82
    obj = bpy.data.objects.new(data.name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = skin_anchor
    # Both anchors share the scene origin, so the vertices need no offset.
    return obj
