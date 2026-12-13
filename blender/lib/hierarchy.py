import json
import bpy
from mathutils import Vector
from config import ROOT, CATEGORIES
from lib.geom import Shape, O

catalog = {}
for group in CATEGORIES:
    data = json.loads((ROOT/'content'/f'{group}.json').read_text())
    for row in [data] + data['children']:
        catalog[row['id']] = row
        for child in row.get('children', []):
            catalog[child['id']] = child


def empty(name, parent=None, center=O):
    obj = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    obj.empty_display_size = .004
    obj['origin_mm'] = list(center)
    obj.location = (Vector(center)-Vector(parent['origin_mm'] if parent else O))*.001
    return obj


def mark(key, point, direction=(.28, -1, .21)):
    p = Vector(point) * .001
    pos = p+Vector(direction).normalized()
    m = empty('CAM_'+key, center=pos*1000)
    m['target'] = [p.x, p.z, -p.y]
    m['fov'] = 32.
    return m


def node(parent, key, delta, center=O, order=None, direction=(.24, -1, .23)):
    row = catalog[key]
    obj = empty(row['mesh'][0], parent, center)
    v = Vector(delta)*.001
    obj['id'] = key
    obj['level'] = row['level']
    obj['category'] = parent.get('category', key)
    obj['detail'] = row.get('detail', '')
    obj['order'] = order if order is not None else len(parent.children)-1
    obj['explode_dist'] = v.length
    obj['explode_dir'] = [v.normalized().x, v.normalized().z, -v.normalized().y]
    obj['travel_mm'] = list(delta)
    mark(key, center, direction)
    return obj


def part(parent, key, delta, center=O, **options):
    return Shape(node(parent, key, delta, center, **options))
