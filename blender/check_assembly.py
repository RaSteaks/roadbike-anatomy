"""Check actual mesh contacts on all authored 700C builds in a clean process."""
import sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import BAR, BB, BUILDS, FRONT, REAR
from details import shifter
from lib.geom import Shape, Y, radial, tau
from lib.hierarchy import empty, node
from parts import black_inc, brakes, cockpit, frameset, groupset, saddle, wheelset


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
        # Sample both the centre and perimeter. A centre ray alone misses
        # a bore partly blocked by the fused end of a stay or fork blade.
        openings = [(FRONT,5.9)] if side=='front' else [(REAR,5.9),(BB,20)]
        for center,radius in openings:
            rays = [center]+[center+radial(tau*i/12)*radius for i in range(12)]
            if any(support.ray_cast((p-Y*100)*.001,Y,.2)[0] is not None for p in rays):
                results.append(f'{side} obstructed bore at {center}')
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


def check_wheels():
    for wheel in BUILDS['wheelset']:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        root = empty('Wheels')
        wheelset.build(root,wheel)
        spokes = root
        if 'spokes' in wheel:
            spokes = empty('Replacement')
            black_inc.build(spokes,wheel)
        bpy.context.view_layer.update()
        for side in ('front','rear'):
            valve = tree(bpy.data.objects['MESH_tube-valve-'+side])
            meshes = [o for o in spokes.children_recursive if o.type=='MESH'
                      and o.parent.get('id')=='spokes' and o.name.split('.')[0].endswith('-'+side)]
            assert meshes, (wheel['id'],side)
            for mesh in meshes:
                assert not valve.overlap(tree(mesh)), (wheel['id'],mesh.name,'valve collision')
        print(wheel['id'],'valves PASS',flush=True)


def check_controls():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = empty('Controls')
    controls = {}
    for option in BUILDS['groupset']:
        for make in (shifter.hood, shifter.lever, shifter.controls):
            g = Shape(root)
            for side in (-1,1):
                make(g,groupset.SHIFTER_PIVOT+Y*side*BAR/2,option,side)
            controls[option['id'],make] = tree(g.finish())
    for option in BUILDS['cockpit']:
        bar = empty('Bar')
        if option['id']==option['type']:
            cockpit.build(bar)
        else:
            cockpit.road_bar(bar,option)
        bpy.context.view_layer.update()
        wrap = tree(next(o for o in bar.children_recursive
                         if o.type=='MESH' and o.parent.get('id')=='bar-tape'))
        for (model,make),mesh in controls.items():
            # Only the clamp and hood should touch the wrapped handlebar.
            assert bool(wrap.overlap(mesh)) == (make is shifter.hood), (option['id'],model,make.__name__)
        print(option['id'],'controls PASS',flush=True)


if __name__=='__main__' and bpy.app.background:
    for detail in (False,True):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        saddle.build(empty('Saddle'),detail)
        for obj in bpy.context.scene.objects:
            if obj.type=='MESH':
                assert all(p.area>1e-15 for p in obj.data.polygons), (obj.name,'zero area')
    print('Saddle PASS',flush=True)
    check_wheels()
    check_controls()
    failed = []
    for item in BUILDS['frameset']:
        errors = inspect(item)
        print(item['id'], errors or 'PASS', flush=True)
        failed.extend(errors)
    assert not failed, failed
