"""Factory-startup batch entrypoint; never clear the artist's interactive file."""
import sys
from functools import partial
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import BUILDS, CATEGORIES, PUBLIC
from lib.hierarchy import empty, node
from details import (cadence, hub_dt_ratchet, hub_pawl, hub_shimano, hub_enve, hub_onyx, headset, rim_section, crankset_bb,
                     front_derailleur, rear_derailleur, chain, caliper, shifter, saddle_layers,
                     pedal_cleat, pedal_speedplay, cleats, cassette, cable_caliper, rim_brake, rotor, valves,
                     quick_release, brake_cable)
from parts import frameset, wheelset, groupset, cockpit, saddle, pedals, rim_bike
from render_previews import render
from lib.anim import explode, pose
from parts.rotors import TYPES as ROTORS


def bike():
    root = empty('Bike')
    for module, (key, delta) in zip((frameset, wheelset, groupset, cockpit, saddle, pedals), CATEGORIES.items()):
        module.build(node(root, key, delta))
    return root


def export(name):
    path = PUBLIC/'models'/(name+'.glb')
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', export_extras=True,
        export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS',
        export_nla_strips=True, export_force_sampling=True, export_def_bones=False,
        export_current_frame=True, export_frame_range=True, export_skins=False)
    print('Exported', path.name, path.stat().st_size, 'bytes')


def replacement(module, option, *, qr=False):
    # Keep the same local part origins as the bike. Only these mesh children
    # will be swapped in the browser, leaving the animated carriers intact.
    root = empty('Option')
    if module is cockpit:
        cockpit.road_bar(root,option)
    elif module is groupset and qr:
        groupset.build(root,option,qr=True)
    elif module is wheelset and option.get('track'):
        from parts import rim_wheels
        rim_wheels.build(root,option)
    elif module is wheelset and 'spokes' in option:
        from parts import black_inc
        black_inc.build(root,option)
    else:
        module.build(root, option)
    if module is frameset:
        keep = {'frame','fork','seatpost'}
        if option['brand']=='Factor':
            keep.add('headset')
        if option.get('axle')=='qr':
            from parts import rim_frames
            rim_frames.brake_parts(root,option)
            keep.update(('headset','thru-axle','hanger','rim-brake','brake-cable'))
        for obj in list(root.children):
            if obj['id'] not in keep:
                for child in obj.children_recursive:
                    bpy.data.objects.remove(child, do_unlink=True)
                bpy.data.objects.remove(obj, do_unlink=True)
    for obj in list(bpy.context.scene.objects):
        if obj.name.startswith('CAM_'):
            bpy.data.objects.remove(obj, do_unlink=True)
    return root


def rotor_option(kind):
    # Only the rotor node; same origin as the bike so its meshes swap in place.
    from parts import brakes
    root = empty('Option')
    brakes.rotor_part(root, kind)
    for obj in list(bpy.context.scene.objects):
        if obj.name.startswith('CAM_'):
            bpy.data.objects.remove(obj, do_unlink=True)
    return root


def show_variant(scene, kind, key='rotorType'):
    for obj in scene.objects:
        if obj.get(key):
            for child in [obj, *obj.children_recursive]:
                child.hide_render = obj[key] != kind


def thumbnail(scene, option, category):
    # Render the catalogue from each component in its assembled pose.
    if category=='cockpit':
        category = option['type']
    keys, direction = {
        'frameset': (('frame','seatpost','fork'), (.12,-1,.08)),
        'groupset': (('crankset',), (.18,-1,.14)),
        'integrated': (('integrated-cockpit','bar-tape'), (1,-.39,.48)),
        'split': (('stem','handlebar','bar-tape'), (1,-.39,.48)),
        'wheelset': (('rim','spokes','hub','hub-shimano','hub-pawl','hub-enve','tire'), (.45,-1,.12)),
    }[category]
    # The two 62 mm models have different front spoke counts.
    hidden_side = '-rear' if option.get('shell')=='HU-20' else '-front'
    for obj in scene.objects:
        if obj.type != 'MESH':
            continue
        parent = obj.parent
        while parent and not parent.get('id'):
            parent = parent.parent
        style = option['id'] if category=='wheelset' else 'zipp'
        nipple = 'internal' if option.get('internalNipples') else 'external'
        obj.hide_render = (obj.get('hubStyle',style)!=style or
                           obj.get('driver','') not in ('','HG L2' if style=='c36' else 'HG') or
                           obj.get('lacing','') not in ('','2to1' if style in ('c36','rapide') else 'equal') or
                           not parent or parent.get('id') not in keys or
                           (obj.get('brake')=='rim' and not (option.get('track') or option.get('rimMount'))) or
                           obj.get('nipple',nipple)!=nipple or obj.name.endswith(hidden_side)
                           or obj.get('wordmark')=='sworks')
    render('options/'+option['id'], direction, 240)


def build(name, make):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 30
    revolutions = {'detail/hub-dt-ratchet': hub_dt_ratchet.REV, 'detail/hub-shimano': hub_dt_ratchet.REV,
                   'detail/hub-pawl': hub_pawl.REV, 'detail/hub-enve': hub_enve.REV,
                   'detail/hub-onyx': hub_dt_ratchet.REV}
    scene.frame_start, scene.frame_end = 0, revolutions.get(name,120)
    scene.frame_set(0)
    if name.startswith('rim/'):
        if '--skip-previews' in sys.argv:
            return
        (PUBLIC/'previews/rim').mkdir(parents=True, exist_ok=True)
        make()
        render(name, (.32,-1,.17),1280)
        scene.frame_set(60)
        render(name+'-exploded', (.43,-1,.38),1280)
        return
    root = make()
    # QR drivetrains inherit L2 actions from bike.glb. Cadence Lab also
    # supplies its own transforms at runtime, without an explosion clip.
    option = name == 'variants/cadence' or name.startswith(('options/', 'thumbs/', 'variants/qr-'))
    if not option:
        explode(root, name != 'bike')
    scene.frame_set(0)
    # Blender 3.6 can leave an evaluated parent offset on an unanimated mesh
    # after exporting NLA tracks. Cache all authored transforms for the stills.
    rest = [(obj, obj.matrix_basis.copy()) for obj in scene.objects]
    if not name.startswith('thumbs/'):
        export(name)
    variant_view = next((view for view in ('rim-brake','quick-release')
                         if name.startswith('variants/'+view+'-')), None)
    if '--skip-previews' in sys.argv or name.startswith('options/rotor-') or (name.startswith('variants/') and not variant_view):
        return
    for obj, matrix in rest:
        obj.matrix_basis = matrix
    if option:
        thumbnail(scene, make.args[1], make.args[0].__name__.split('.')[-1])
        return
    for obj in scene.objects:
        if (obj.get('meter') not in (None,'passive','crank') or obj.get('internal') or obj.get('tube')
                or obj.get('bed') not in (None,'hookless','beaded') or obj.get('nipple','external')!='external'
                or obj.get('hubStyle','zipp')!='zipp' or obj.get('lacing')=='2to1' or (obj.get('optional') and name=='bike') or obj.get('cockpit')=='split' or obj.get('shift')=='mechanical'
                or obj.get('brake')=='rim' or obj.get('track') or obj.get('actuation')=='cable'
                or obj.get('teeth') not in (None,60 if name=='detail/hub-enve' else 36)
                or obj.get('hubSystem') in ('classic','zr1') or obj.get('rotorType') not in (None,'freeza')
                or obj.get('chainType') not in (None,'m9100')
                or obj.get('freehub','HG')!='HG' or obj.get('driver','HG')!='HG'
                or obj.get('wordmark')=='sworks'):
            for child in [obj, *obj.children_recursive]:
                child.hide_render = True
    if name=='bike':
        # glTF export evaluates all NLA strips. Isolate L1, then restore the
        # authored origins for the assembled stills and the component catalogue.
        pose('L1_explode',60)
        render('exploded', (.43,-1,.38))
        for obj, matrix in rest:
            obj.matrix_basis = matrix
        render('bike', (.38,-1,.20))
        for key in ('frameset','groupset','wheelset'):
            thumbnail(scene, BUILDS[key][0], key)
        for item in BUILDS['cockpit']:
            if item['id']==item['type']:
                thumbnail(scene, item, 'cockpit')
    else:
        pose('L3_explode',60)
        views = {'detail/hub-pawl': (-.94,-1,.24), 'detail/hub-onyx': (-.93,-1,.22),
                 'detail/front-derailleur': (.52,-1,.20), 'detail/cassette': (.88,-.50,.24), 'detail/rim-brake': (1,-.58,.34),
                 'detail/caliper': (1,-.6,.42), 'detail/cable-caliper': (.78,1,.48),
                 'detail/crankset-bb': (1,-.68,.29),
                 'detail/chain': (.76,-.65,.72), 'detail/rim-section': (1,-.41,.35),
                 'detail/saddle-layers': (.67,-1,.44), 'detail/rear-derailleur': (.88,-1,.28),
                 'detail/valves': (.22,-1,.38), 'detail/rotor': rotor.VIEW,
                 'detail/quick-release': (1,-.36,.5), 'detail/brake-cable': (.23,-1,.39)}
        direction = views.get('detail/'+variant_view if variant_view else name, (.46,-1,.32))
        render(name.split('/')[-1], direction)
        # The WebGL fallback uses a still for each mechanism even when two
        # alternatives share a GLB. Do not unhide unused driver meshes.
        alternative = {'detail/hub-pawl':'zr1', 'detail/hub-dt-ratchet':'classic'}.get(name)
        if alternative:
            for obj in scene.objects:
                if not obj.get('hubSystem'):
                    continue
                hidden = obj['hubSystem']!=alternative or obj.get('teeth',18)!=18
                for child in [obj,*obj.children_recursive]:
                    child.hide_render = hidden
            render('hub-'+alternative, direction)
        if name=='detail/chain':
            for kind in chain.TYPES[1:]:
                show_variant(scene, kind, 'chainType')
                render('chain-'+kind, direction)
        if name=='detail/rotor':
            # A still per construction for the fallback page, then small
            # assembled thumbnails for the rotor selector.
            for kind in [k for k in ROTORS if k!='freeza']:
                show_variant(scene, kind)
                render('rotor-'+kind, direction)
            for obj, matrix in rest:
                obj.matrix_basis = matrix
            for obj in scene.objects:
                obj.animation_data_clear()
            bpy.context.view_layer.update()
            for kind in ROTORS:
                show_variant(scene, kind)
                render('options/rotor-'+kind, (.12,1,.06), 240)


if __name__ == '__main__' and bpy.app.background:
    jobs = {'bike': bike}
    jobs['variants/cadence'] = cadence.build
    jobs['variants/speedplay-pedal-cleat'] = pedal_speedplay.build
    for kind in ('spd-sl', 'keo', 'speedplay', 'spd'):
        jobs['variants/cleat-'+kind] = partial(cleats.build, kind)
    for module in (hub_dt_ratchet, hub_pawl, hub_shimano, hub_enve, hub_onyx, headset, rim_section, crankset_bb,
                   front_derailleur, rear_derailleur, chain, caliper, shifter, saddle_layers,
                   pedal_cleat, cassette, cable_caliper, rim_brake, rotor, valves, quick_release, brake_cable):
        jobs['detail/'+module.__name__.split('.')[-1].replace('_','-')] = module.build
    for item in BUILDS['cockpit']:
        if item['id']!=item['type']:
            jobs['options/'+item['id']] = partial(replacement, cockpit, item)
    for item in BUILDS['rotor'][1:]:
        jobs['options/'+item['id']] = partial(rotor_option, item['type'])
    for item in BUILDS['frameset']:
        if item.get('rimMount'):
            jobs['rim/'+item['id']] = partial(rim_bike.build,item)
    for item in BUILDS['wheelset']:
        if item.get('track') and item['id']!='rs500':
            jobs['variants/quick-release-'+item['id']] = partial(quick_release.build,item)
    for item in BUILDS['groupset']:
        if item.get('rim'):
            jobs['variants/qr-'+item['id']] = partial(replacement,groupset,item,qr=True)
            for mount in ('center','direct'):
                if item['id']=='dura-ace' and mount=='center':
                    continue  # Shared with the standalone directory comparison.
                jobs['variants/rim-brake-'+mount+'-'+item['id']] = partial(rim_brake.build,item['id'],mount=='direct')
    jobs['variants/rim-brake-under'] = partial(rim_brake.build,'under',True)
    for key, module in [('frameset', frameset), ('groupset', groupset), ('wheelset', wheelset)]:
        for item in BUILDS[key][1:]:
            prefix = 'thumbs/' if key=='wheelset' and 'spokes' not in item else 'options/'
            jobs[prefix+item['id']] = partial(replacement, module, item)
            if key=='groupset':
                for detail in (shifter, front_derailleur, rear_derailleur, crankset_bb, cassette):
                    slug = detail.__name__.split('.')[-1].replace('_','-')
                    jobs['variants/'+item['id']+'-'+slug] = partial(detail.build, item)
    (PUBLIC/'previews/options').mkdir(parents=True, exist_ok=True)
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    targets = [arg for arg in args if not arg.startswith('--')]
    for job in targets or jobs:
        build(job, jobs[job])
