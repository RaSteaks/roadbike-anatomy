"""Check actual mesh contacts on all authored 700C builds in a clean process."""
import sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import BUILDS, FRONT
from lib.hierarchy import empty, node
from parts import brakes, frameset, wheelset


def tree(obj):
    return BVHTree.FromPolygons([obj.matrix_world @ vertex.co for vertex in obj.data.vertices],
                               [tuple(face.vertices) for face in obj.data.polygons])


def inspect(option):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = empty('Assembly')
    frameset.build(node(root,'frameset',(0,0,0)),option)
    brakes.build(node(root,'groupset',(0,0,0)))
    wheelset.build(node(root,'wheelset',(0,0,0)))
    bpy.context.view_layer.update()
    results = []
    for side, body, part in [('front','fork_blades','fork'),('rear','frame_monocoque','frame')]:
        def obj(name):
            return bpy.data.objects['MESH_'+name]
        support = tree(obj(body))
        tire = tree(obj('tire-'+side))
        disc = tree(obj('caliper-'+side))
        rim_obj = obj('rim-brake-'+side)
        rim = tree(rim_obj)
        for mode in ('disc','rim'):
            mount = tree(obj(part+'-'+mode+'-mount'))
            if not mount.overlap(support):
                results.append(f'{side} {mode} disconnected mount')
            if mount.overlap(tire):
                results.append(f'{side} {mode} mount intersects tyre')
        for piece, mesh in [('disc',disc),('rim',rim),('frame',support)]:
            if mesh.overlap(tire):
                results.append(f'{side} {piece} intersects tyre')
        if disc.overlap(support):
            results.append(f'{side} caliper intersects frame')
        # Only the threaded spindle through the fork crown should cross the
        # frame surface. Its head lies on the wheel centre plane.
        for index,_ in rim.overlap(support):
            point = (rim_obj.matrix_world @ rim_obj.data.polygons[index].center)*1000-FRONT
            if side != 'front' or abs(point.y)>6 or point.z<322:
                results.append(f'{side} rim brake arm intersects frame')
                break
    return results


if __name__=='__main__' and bpy.app.background:
    failed = []
    for item in BUILDS['frameset']:
        errors = inspect(item)
        print(item['id'], errors or 'PASS', flush=True)
        failed.extend(errors)
    assert not failed, failed
