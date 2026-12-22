"""Check actual mesh contacts on all authored 700C builds in a clean process."""
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import BAR, BB, BSD, BUILDS, FRONT, HANGER_EYE, HEAD, REAR, STEER, STEM
from details import rear_derailleur, shifter
from lib.geom import Shape, Y, Z, radial, tau
from lib.hierarchy import empty, node
from parts import black_inc, brakes, cockpit, frameset, groupset, rim_frames, rim_wheels, rotors, saddle, wheelset


def tree(obj):
    return BVHTree.FromPolygons([obj.matrix_world @ vertex.co for vertex in obj.data.vertices],
                               [tuple(face.vertices) for face in obj.data.polygons])


def transmission_meshes(qr=False):
    # Bake world-space BVHs once. A frame swap retains the drivetrain's
    # original anchors, so the same surfaces can be tested on every frame.
    meshes = {}
    for option in BUILDS['groupset']:
        if qr and not option.get('rim'):
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        groupset.build(empty('Transmission'),option,qr=qr)
        bpy.context.view_layer.update()
        for key in ('crankset','passive-spider','meter-spider','cassette','rear-derailleur','chain'):
            meshes[option['id'],key] = tree(bpy.data.objects['MESH_'+key])
    return meshes


def inspect(option, transmissions):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = empty('Assembly')
    frameset.build(node(root,'frameset',(0,0,0)),option)
    qr = option.get('axle')=='qr'
    group = node(root,'groupset',(0,0,0))
    if qr:
        rim_frames.brake_parts(group,option)
        for side,p in [('front',FRONT),('rear',REAR)]:
            wheelset.tire(Shape(root,'tire-'+side),p)
    else:
        brakes.build(group)
        wheelset.build(node(root,'wheelset',(0,0,0)))
    bpy.context.view_layer.update()
    results = []
    for side, body, part in [('front','fork_blades','fork'),('rear','frame_monocoque','frame')]:
        def obj(name):
            return bpy.data.objects['MESH_'+name]
        support = tree(obj(body))
        # Sample both the centre and perimeter. A centre ray alone misses
        # a bore partly blocked by the fused end of a stay or fork blade.
        openings = [(FRONT,4.5 if qr else 5.9)] if side=='front' else [(REAR,5 if qr else 5.9),(BB,20)]
        if qr:
            # A circular hole alone would trap the QR axle. Sample its entire
            # vertical exit path through both dropouts, including the lips.
            axle,r = openings[0]
            for d in (3,7,12,16):
                openings.append((axle-Z*d,r))
            if support.overlap(tree(obj('thru-axle'))):
                results.append(f'{side} QR skewer interference')
            if side=='front' and support.overlap(tree(obj('frame_monocoque'))):
                results.append('fork crown intersects head tube')
        for center,radius in openings:
            rays = [center]+[center+radial(tau*i/12)*radius for i in range(12)]
            if any(support.ray_cast((p-Y*100)*.001,Y,.2)[0] is not None for p in rays):
                results.append(f'{side} obstructed bore at {center}')
        if side=='rear':
            if support.overlap(tree(obj('tire-front'))):
                results.append('down tube intersects front tyre')
            if support.overlap(tree(obj('fork_steerer'))):
                results.append('steerer intersects head tube')
            if support.ray_cast((HEAD+STEER*10)*.001,-STEER,.2)[0] is not None:
                results.append('blocked steering passage')
            for (model,key),mesh in transmissions.items():
                if support.overlap(mesh):
                    results.append(f'{model} {key} intersects frame')
        tire = tree(obj('tire-'+side))
        disc = None if qr else tree(obj('caliper-'+side))
        rim_obj = obj('rim-brake-'+side)
        rim = tree(rim_obj)
        for mode in (('rim',) if qr else ('disc','rim')):
            mount = tree(obj(part+'-'+mode+'-mount'))
            if not mount.overlap(support):
                results.append(f'{side} {mode} disconnected mount')
            if mount.overlap(tire):
                results.append(f'{side} {mode} mount intersects tyre')
        for piece, mesh in [('disc',disc),('rim',rim),('frame',support)]:
            if mesh is not None and mesh.overlap(tire):
                results.append(f'{side} {piece} intersects tyre')
        if qr:
            cable = tree(obj('brake-cable'))
            if cable.overlap(tire):
                results.append(f'{side} obstructed cable')
            for body in group.children_recursive:
                if not body.get('rimKit') or not body.name.endswith('-'+side):
                    continue
                caliper=tree(body)
                if not mount.overlap(caliper) or not cable.overlap(caliper):
                    results.append(body.name+' misses mount or cable')
                if caliper.overlap(support) or caliper.overlap(tire):
                    results.append(body.name+' hits QR frame or tyre')
                for (kit,key),mesh in transmissions.items():
                    if (kit==body['rimKit'] or body['rimKit']=='under') and mesh.overlap(caliper):
                        results.append(f'{body.name} hits {kit} {key}')
            continue
        mechanical = tree(obj('cable-caliper-'+side))
        if mechanical.overlap(tire) or mechanical.overlap(support):
            results.append(f'{side} mechanical caliper interference')
        if not mechanical.overlap(tree(obj('disc-cable'))):
            results.append(f'{side} missing disc cable contact')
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
        spokes = root
        if wheel.get('track'):
            rim_wheels.build(root,wheel)
            for side,p in [('front',FRONT),('rear',REAR)]:
                wheelset.valve(Shape(root,'tube-valve-'+side),p,BSD/2-wheel[side])
        else:
            wheelset.build(root,wheel)
        if wheel.get('shell'):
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
            if wheel.get('track'):
                rim = tree(bpy.data.objects['MESH_rim-'+side])
                assert valve.overlap(rim), (wheel['id'],side,'valve misses rim')
        if wheel.get('track'):
            print(wheel['id'],'QR spokes and valves PASS',flush=True)
            continue
        brakes.build(empty('Brake'))
        bpy.context.view_layer.update()
        calipers = [tree(bpy.data.objects['MESH_'+key+'-front'])
                    for key in ('caliper','cable-caliper')]
        # Sweep one spoke pitch of the repeating pattern, including the
        # alternating crossing direction. The five-spoke wheel repeats at 72°.
        spoke = next(o for o in spokes.children_recursive if o.name.split('.')[0]=='MESH_spokes-front')
        vertices = [spoke.matrix_world@v.co-FRONT*.001 for v in spoke.data.vertices]
        faces = [tuple(p.vertices) for p in spoke.data.polygons]
        count = wheel.get('spokes',[24])[0]
        for degree in range(0,72 if count==5 else 1440//count,2):
            rotate = Matrix.Rotation(tau*degree/360,3,'Y')
            swept = BVHTree.FromPolygons([rotate@v+FRONT*.001 for v in vertices],faces)
            assert not any(swept.overlap(c) for c in calipers), (wheel['id'],degree,'front caliper collision')
        print(wheel['id'],'valves and front spokes PASS',flush=True)


def check_derailleur(option):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = empty(option['id'])
    frameset.build(node(root,'frameset',(0,0,0)))
    groupset.build(node(root,'groupset',(0,0,0)),option)
    bpy.context.view_layer.update()
    hanger = tree(bpy.data.objects['MESH_hanger'])
    mech = tree(bpy.data.objects['MESH_rear-derailleur'])
    front = tree(bpy.data.objects['MESH_front-derailleur'])
    for part in ('chain','crankset'):
        assert not front.overlap(tree(bpy.data.objects['MESH_'+part])), (option['id'],'front cage',part)
    # Probe from inside the frame. The bolt end must lie within the
    # eye's thickness, with clearance all around it, even at the neck.
    for i in range(12):
        start = (REAR+HANGER_EYE+Y*6+radial(i*tau/12)*4.4)*.001
        assert hanger.ray_cast(start,-Y,.010)[0] is None, 'blocked hanger eye'
        assert mech.ray_cast(start,-Y,.010)[0] is not None, 'missing or offset hanger bolt'
    for part in ('thru-axle','frame_monocoque','chain','cassette'):
        assert not mech.overlap(tree(bpy.data.objects['MESH_'+part])), option['id']+' intersects '+part

    bpy.ops.wm.read_factory_settings(use_empty=True)
    rear_derailleur.build(option)
    scene = bpy.context.scene
    for obj in scene.objects:
        if obj.animation_data:
            for track in obj.animation_data.nla_tracks:
                track.mute = track.name!='mech_shift'
    scene.frame_set(0)
    sprockets = tree(scene.objects['MESH_rd-sprockets'])
    for frame in (0,24,30,53,60):
        scene.frame_set(frame)
        for part in ('rd-cage','rd-pulleys'):
            mesh = tree(scene.objects['Shift_'+part].children[0])
            assert not sprockets.overlap(mesh), (part,frame,'sprocket collision')
    print(option['id'],'hanger and shift clearance PASS',flush=True)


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
        g = Shape(root)
        for side in (-1,1):
            shifter.hood(g,groupset.SHIFTER_PIVOT+Y*side*BAR/2,option,side,cable=True)
        controls[option['id']+'-cable',shifter.hood] = tree(g.finish())
    for option in BUILDS['cockpit']:
        bar = empty('Bar')
        if option['id']==option['type']:
            cockpit.build(bar)
        else:
            cockpit.road_bar(bar,option)
        bpy.context.view_layer.update()
        wrap = tree(next(o for o in bar.children_recursive
                         if o.type=='MESH' and o.parent.get('id')=='bar-tape'))
        mount = next(o for o in bar.children if o.get('id')==('stem' if option['type']=='split' else 'integrated-cockpit'))
        bodies = [tree(o) for o in mount.children if o.type=='MESH' and not o.name.startswith('MESH_bar-cap')]
        computer = tree(next(o for o in bar.children_recursive if o.name.startswith('MESH_computer-mount')))
        assert any(body.overlap(computer) for body in bodies), (option['id'],'detached computer mount')
        if option['type']=='integrated':
            # The collar and bridge must form one shell. Overlapping separate
            # solids leave a second wall between the bore and the stem.
            shell = tree(next(o for o in mount.children if o.name.startswith('MESH_integrated_bar')))
            forward = Y.cross(STEER)
            for h in (-6,0):
                origin = STEM+STEER*h
                wall = shell.ray_cast(origin*.001,forward,.016)[3]
                assert wall is not None and .0144<wall<.0147, (option['id'],'missing integral collar')
                assert shell.ray_cast((origin+forward*15)*.001,forward,.014)[0] is None, (
                    option['id'],'internal stem seam')
        # Probe the bore and both sides of the seating face independently.
        for i in range(12):
            ray = radial((i+.5)*tau/12,STEER)
            start = STEM-STEER*20
            assert not any(body.ray_cast((start+ray*14.35)*.001,STEER,.04)[0]
                           is not None for body in bodies), (option['id'],'blocked clamp')
            assert any(body.ray_cast((start+ray*18)*.001,STEER,.0011)[0]
                       is not None for body in bodies), (option['id'],'unseated clamp')
        for (model,make),mesh in controls.items():
            # Only the clamp and hood should touch the wrapped handlebar.
            assert bool(wrap.overlap(mesh)) == (make is shifter.hood), (option['id'],model,make.__name__)
        print(option['id'],'controls PASS',flush=True)


def check_rotors():
    # Each rotor option swaps into the same node. Both discs must run
    # between the pads and clear the hub, spokes, fork and frame.
    for kind in rotors.TYPES:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        root = empty('Assembly')
        frameset.build(node(root,'frameset',(0,0,0)))
        brakes.build(node(root,'groupset',(0,0,0)))
        wheelset.build(node(root,'wheelset',(0,0,0)))
        for obj in [o for o in bpy.data.objects if o.name.startswith('MESH_rotor')]:
            bpy.data.objects.remove(obj, do_unlink=True)
        option = empty('Option')
        brakes.rotor_part(option, kind)
        bpy.context.view_layer.update()
        disc = next(o for o in option.children_recursive if o.type=='MESH')
        swept = tree(disc)
        hits = [o.name for o in bpy.context.scene.objects if o.type=='MESH' and o!=disc
                and not o.name.startswith('MESH_rim-brake') and swept.overlap(tree(o))]
        assert not hits, (kind,hits)
        print(kind,'rotor PASS',flush=True)


if __name__=='__main__' and bpy.app.background:
    for detail in (False,True):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        saddle.build(empty('Saddle'),detail)
        for obj in bpy.context.scene.objects:
            if obj.type=='MESH':
                assert all(p.area>1e-15 for p in obj.data.polygons), (obj.name,'zero area')
                # Closing the mirrored halves must not leave any centre
                # walls, wire edges or open seams around the cutout.
                bm = bmesh.new()
                bm.from_mesh(obj.data)
                assert all(edge.is_manifold for edge in bm.edges), (obj.name,'open or shared edge')
                bm.free()
    print('Saddle PASS',flush=True)
    for option in BUILDS['groupset']:
        check_derailleur(option)
    check_wheels()
    check_controls()
    check_rotors()
    transmissions = transmission_meshes()
    qr_transmissions = transmission_meshes(True)
    failed = []
    for item in BUILDS['frameset']:
        kits = qr_transmissions if item.get('rimMount') else transmissions
        if item.get('rimMount')=='under':
            kits = {key:value for key,value in kits.items() if key[0] in ('dura-ace','ultegra')}
        errors = inspect(item, kits)
        print(item['id'], errors or 'PASS', flush=True)
        failed.extend(errors)
    assert not failed, failed
