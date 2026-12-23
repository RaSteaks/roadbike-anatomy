"""Isolated Cadence Lab motion study. Run with Blender -b --factory-startup.

The atlas models remain untouched. A fixed-length teaching cage and two
instanced link shapes demonstrate how a changing chainline can be animated.
"""
import json
import sys
from functools import lru_cache
from math import acos, atan2, degrees, pi, radians, sqrt, tau
from pathlib import Path
from typing import NamedTuple

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import ARM, BB, BUILDS, REAR, ROOT
from lib.anim import track
from lib.geom import O, X, Y, Z, Shape, radial
from lib.hierarchy import empty
from lib.materials import FINISH
from parts import crankset, groupset, rear_derailleur
from parts.crankset import pitch_radius

OUT = ROOT/'qa/cadence-lab'
KIT = next(kit for kit in BUILDS['groupset'] if kit['id'] == 'dura-ace')
PITCH = 12.7
CAGE = 106  # mm, illustrative centre distance, independent of brand
RING, TENSION, GUIDE, COG = range(4)  # order along the chain, starting at the top tangent
FPS, TURN, SHIFT = 60, 160, 40  # 90 rpm at quarter speed
END = 2*TURN+SHIFT
CLIP = 'Cadence_50x17_to_50x19'
FINISH.update({'lab-blue': ('1676eb', .26, .26), 'lab-cyan': ('56e4eb', .30, .22),
               'lab-nickel': ('8795a4', .79, .31), 'lab-steel': ('acb4bf', .78, .34)})


class Span(NamedTuple):
    """Contact arc followed by its outgoing straight. Lengths are in pitches."""
    offset: float
    center: Vector
    radius: float
    start: float
    rate: float  # signed radians per pitch
    wrap: float
    a: Vector
    b: Vector
    run: float


class Frame(NamedTuple):
    crank: float
    cassette: float
    cage: float
    spans: list[Span]
    phases: list[float]
    pins: list[Vector]


def chain_spans(wheels):
    # As in groupset.chain_path, the guide pulley has a reverse wrap. Retain
    # the fractional spans before rounding so we can solve for one chain.
    angles = []
    for (a, n, direction), (b, m, following) in zip(wheels, wheels[1:]+wheels[:1]):
        delta = b-a
        offset = following*pitch_radius(m)-direction*pitch_radius(n)
        normal = atan2(delta.z, delta.x)+acos(offset/sqrt(delta.x**2+delta.z**2))
        angles.append(normal)
    total, spans = 0, []
    for i, (center, teeth, direction) in enumerate(wheels):
        start = angles[i-1]+(pi if direction > 0 else 0)
        sweep = (direction*(angles[i]-angles[i-1])) % tau
        rate = direction*tau/teeth
        a = center+radial(start+direction*sweep)*pitch_radius(teeth)
        nxt, size, sign = wheels[(i+1) % len(wheels)]
        b = nxt+radial(angles[i]+(pi if sign > 0 else 0))*pitch_radius(size)
        wrap = sweep*teeth/tau
        run = (b-a).length/PITCH
        spans.append(Span(total, center, pitch_radius(teeth), start, rate, wrap, a, b, run))
        total += wrap+run
    return total, spans


def rollers(spans, count, advance):
    # On a sprocket each pitch is a chord, not 12.7 mm of arc length.
    points = []
    for i in range(count):
        distance = (advance+i) % count
        for span in reversed(spans):
            if distance < span.offset:
                continue
            local = distance-span.offset
            if local < span.wrap:
                points.append(span.center+radial(span.start+span.rate*local)*span.radius)
            else:
                points.append(span.a.lerp(span.b, (local-span.wrap)/span.run))
            break
    return points


def layout(kit, ring, cog, line, count):
    front = BB-Y*groupset.RING_OFFSETS[kit['rings'].index(ring)]
    rear = REAR-Y*line
    upper, lower = kit['pulleys']
    # Keep the upper pulley outside the cog as the cassette radius changes.
    gap = pitch_radius(cog)+pitch_radius(upper)+14
    guide = rear+Vector((30, 0, -sqrt(gap**2-30**2)))

    def at(angle):
        tension = guide+radial(angle)*CAGE
        return chain_spans([(front, ring, -1), (tension, lower, -1),
                            (guide, upper, 1), (rear, cog, -1)])

    lo, hi = radians(-165), radians(-25)
    if count is None:
        return at(hi)[0], at(lo)[0]
    for _ in range(24):
        angle = (lo+hi)/2
        length, spans = at(angle)
        if length > count:
            lo = angle
        else:
            hi = angle
    assert abs(length-count) < 1e-4, (kit['id'], ring, cog, length, count)
    return angle, spans


def check_gears():
    results = {}
    for kit in BUILDS['groupset']:
        lines, _ = groupset.cassette_layout(kit)
        gears = [(front, rear, line) for front in kit['rings']
                 for rear, line in zip(kit['cogs'], lines)]
        # Choose one even number of pitches in the intersection of the
        # reachable cage ranges. Never add or remove links on a shift.
        limits = [layout(kit, *gear, None) for gear in gears]
        low = max(a for a, _ in limits)
        high = min(b for _, b in limits)
        count = 2*round((low+high)/4)
        assert low <= count <= high, (kit['id'], low, high)
        rows = []
        for gear in gears:
            angle, spans = layout(kit, *gear, count)
            error = 0
            for step in range(8):
                points = rollers(spans, count, step/8)
                error = max(error, max(abs((b-a).length-PITCH)
                            for a, b in zip(points, points[1:]+points[:1])))
            assert error < .05, (kit['id'], gear, error)
            rows.append(dict(front=gear[0], rear=gear[1], angle=degrees(angle),
                             maxPitchErrorMm=error))
        results[kit['id']] = dict(links=count, gears=rows)
    (OUT/'geometry.json').write_text(json.dumps(results, indent=2)+'\n')
    print('Checked', sum(len(r['gears']) for r in results.values()), 'gear combinations')
    return results[KIT['id']]['links']


def animation(count):
    lines, _ = groupset.cassette_layout(KIT)
    a, b = [lines[KIT['cogs'].index(teeth)] for teeth in (17, 19)]

    @lru_cache(maxsize=None)
    def pose(step):
        t = step/SHIFT
        mix = t*t*(3-2*t)
        return layout(KIT, 50, 17+2*mix, a+(b-a)*mix, count)

    _, initial = pose(0)
    start = initial[RING].start
    previous, rear = 0, 0
    frames = []
    for frame in range(END+1):
        angle, spans = pose(max(0, min(frame-TURN, SHIFT)))
        crank = frame*tau/TURN
        # The changing upper tangent must not make rollers slide across
        # the chainring. Measure travel from the same tooth valley.
        advance = (crank+spans[RING].start-start)*50/tau
        rate = -spans[COG].rate*50/TURN
        if frame:
            rear += (previous+rate)/2
        previous = rate
        phases = [s.start+(advance-s.offset)*s.rate for s in spans]
        frames.append(Frame(crank, rear, angle, spans, phases, rollers(spans, count, advance)))
    return frames


def sprocket(parent, center, teeth, phase):
    # A roller needs a deeper tooth valley than the atlas overview mesh.
    # Reuse the detailed roller profile without front shifting gates.
    gear = Shape(parent, f'cog-{teeth}')
    radius = pitch_radius(teeth)
    crankset.profiled_teeth(gear, center, radius, teeth, phase, False, False)
    finish = 'lab-steel' if teeth < 18 else 'lab-nickel'
    gear.keys[gear.keys.index('crank-teeth')] = finish
    gear.ring(center, Y, min(17, radius-6.9), 14.55, 2.4, 'dark')
    if radius > 24:
        gear.ring(center, Y, radius-6.8, radius-8.5, 1.84, finish, teeth*5)
        for i in range(6):
            angle = i*tau/6+phase
            gear.tube([center+radial(angle)*16, center+radial(angle+.13)*(radius-7.7)],
                      [(1.15, 2.5), (.87, 3.4)], finish, 10, Y)
    return gear.finish()


def drive(root, frames):
    crank = empty('Crank', root, BB)
    arms = Shape(crank, 'crank-arms')
    arms.ring(BB, Y, 12, 8, 120, 'alloy')
    for side in (-1, 1):
        crankset.crank(arms, BB+Y*side*53, side, -ARM*side, KIT)
    crankset.spider(arms, BB-Y*46, KIT)
    # Mark a single pedal eye and a point on the lockring for counting turns.
    arms.ring(BB+ARM-Y*74, Y, 9.7, 7.2, 2.4, 'lab-blue', 48)
    arms.finish()
    for i, teeth in enumerate(KIT['rings']):
        ring = Shape(crank, f'ring-{teeth}')
        crankset.chainring(ring, BB-Y*groupset.RING_OFFSETS[i], teeth, KIT,
                           i == 0, frames[0].phases[RING] if not i else 0)
        obj = ring.finish()
        obj['ringIndex'], obj['ringTeeth'] = i, teeth
    cassette = empty('Cassette', root, REAR)
    lines, _ = groupset.cassette_layout(KIT)
    # Phase the two engaged cogs at the start and end of the shift. All
    # sprockets are rigidly attached to one rotating freehub throughout.
    phases = {17: frames[0].phases[COG], 19: frames[-1].phases[COG]+frames[-1].cassette}
    for i, (line, teeth) in enumerate(zip(lines, KIT['cogs'])):
        obj = sprocket(cassette, REAR-Y*line, teeth, phases.get(teeth, .18*i))
        obj['sprocketIndex'], obj['sprocketTeeth'] = i, teeth
    hub = Shape(cassette, 'freehub')
    hub.ring(REAR-Y*42, Y, 14.5, 7, 54, 'dark')
    hub.ring(REAR-Y*69, Y, 16.7, 7, 3.3, 'black', 96)
    hub.ring(REAR-Y*70.7, Y, 15.7, 14.8, .4, 'steel', 96)
    hub.ring(REAR-Y*71, Y, 14.5, 8.1, .8, 'lab-blue', 18, span=.64, angle=1.25)
    hub.finish()
    track(crank, CLIP, {'rotation_euler': [(i, (0, f.crank, 0)) for i, f in enumerate(frames)]}, linear=True)
    track(cassette, CLIP, {'rotation_euler': [(i, (0, f.cassette, 0)) for i, f in enumerate(frames)]}, linear=True)


def pulleys(root, frames):
    # An open cage leaves both wheels visible. It swings about the guide
    # axle, independently of the rotations around the two bearing centres.
    carrier = empty('Cage', root)
    plate = Shape(carrier, 'windowed-cage')
    outline = [(-8, 7), (0, 11), (9, 7), (15, -24), (10, -62), (8, -CAGE-4),
               (0, -CAGE-10), (-9, -CAGE-5), (-13, -60), (-10, -22)]
    slots = [[(-4, -13), (3, -13), (9, -26), (5, -48), (-6, -48)],
             [(-7, -54), (5, -54), (3, -91), (-3, -92)]]
    for side in (-1, 1):
        plate.plate(O, [outline, *slots], side*5.7-1, side*5.7+1, 'ink', .52)
    for point in (O, -Z*CAGE):
        plate.rod(point-Y*7.4, point+Y*7.4, 3, 'steel', 32)
        plate.ring(point-Y*6.7, Y, 7.1, 3, 1.8, 'lab-blue')
        plate.bolt(point-Y*8.1, Y, 4.8, 'machined', -1)
    plate.finish()
    positions = [(i, f.spans[GUIDE].center*.001) for i, f in enumerate(frames)]
    angles = [(i, (0, -pi/2-f.cage, 0)) for i, f in enumerate(frames)]
    track(carrier, CLIP, {'location': positions, 'rotation_euler': angles}, linear=True)
    for slot, name, teeth in zip((GUIDE, TENSION), ('Guide', 'Tension'), KIT['pulleys']):
        wheel = empty(name, root)
        wheel['pulleyTeeth'] = teeth
        gear = Shape(wheel, name)
        gear.overview = True
        rear_derailleur.pulley(gear, O, teeth, KIT)
        gear.ring(O-Y*1.56, Y, 15.2, 12.7, .38, 'lab-cyan', 16, span=.68)
        gear.finish()
        # Blender +Y rotation is clockwise when viewed from the drive side.
        track(wheel, CLIP, {
            'location': [(j, f.spans[slot].center*.001) for j, f in enumerate(frames)],
            'rotation_euler': [(j, (0, -f.phases[slot], 0)) for j, f in enumerate(frames)],
        }, linear=True)


def chain(root, frames, count):
    holder = empty('Chain', root)
    holder['linkCount'] = count
    holder['pitchMm'] = PITCH
    links = []
    for i in range(count):
        name = f'Link_{i:03}'
        if i < 2:
            mesh = Shape(holder, 'outer-link' if i else 'inner-link')
            for side in (-1, 1):
                p = Y*side*(2.45 if i else 1.56)
                groupset.chain_plate(mesh, p, p+X*PITCH, False, bool(i))
            mesh.ring(O, Y, 1.57, .67, 6.1, 'steel', 12, .13)
            mesh.ring(O, Y, 3.62, 1.66, 2.3, 'dark', 16, .18)
            obj = mesh.finish()
            obj.name = name
        else:
            obj = bpy.data.objects.new(name, links[i % 2].data)
            bpy.context.scene.collection.objects.link(obj)
            obj.parent = holder
        links.append(obj)
        obj.rotation_mode = 'QUATERNION'
        rotations, positions = [], []
        for j, frame in enumerate(frames):
            a, b = frame.pins[i], frame.pins[(i+1) % count]
            along = (b-a).normalized()
            up = along.cross(Y).normalized()
            # Preserve the pin axis on the return strand. The shortest
            # rotation from +X alone would flip plates around the rear cog.
            q = Matrix((along, up.cross(along), up)).transposed().to_quaternion()
            if rotations and q.dot(rotations[-1][1]) < 0:
                q.negate()
            rotations.append((j, q))
            positions.append((j, a*.001))
        track(obj, CLIP, {'location': positions, 'rotation_quaternion': rotations}, linear=True)


def studio(scene):
    aim = Vector((-.14, -.043, .271))
    data = bpy.data.cameras.new('Transmission')
    data.type, data.ortho_scale = 'ORTHO', .738
    camera = bpy.data.objects.new('Drive side', data)
    scene.collection.objects.link(camera)
    camera.location = aim+Vector((-.28, -1, .18))
    camera.rotation_euler = (aim-camera.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = camera
    for name, pos, watts, size in [('Top', (.18, -.5, .9), 16, .63),
                                   ('Left', (-.74, -.36, .38), 2.8, .39),
                                   ('Edge', (.32, .2, .72), 12, .5)]:
        area = bpy.data.lights.new(name, 'AREA')
        area.energy, area.size = watts, size
        lamp = bpy.data.objects.new(name, area)
        scene.collection.objects.link(lamp)
        lamp.location = pos
        lamp.rotation_euler = (aim-lamp.location).to_track_quat('-Z', 'Y').to_euler()
    scene.world = bpy.data.worlds.new('Soft studio')
    scene.world.color = (.48, .54, .65)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 12
    scene.cycles.max_bounces = 4
    scene.render.resolution_x, scene.render.resolution_y = 1600, 920
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform = 'Standard'
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.overlay.show_overlays = False
            view.shading.color_type = 'MATERIAL'
            view.region_3d.view_perspective = 'CAMERA'
            view.region_3d.view_camera_zoom = 13


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    count = check_gears()
    frames = animation(count)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = 'Cadence Lab · 50 × 17 → 19'
    scene.frame_start, scene.frame_end, scene.render.fps = 0, END, FPS
    scene.timeline_markers.new('50 × 17 · 90 rpm · 0.25×', frame=0)
    scene.timeline_markers.new('17T → 19T', frame=TURN)
    scene.timeline_markers.new('50 × 19 · 90 rpm · 0.25×', frame=TURN+SHIFT)
    root = empty('CadenceLab')
    drive(root, frames)
    pulleys(root, frames)
    chain(root, frames, count)
    studio(scene)
    scene.frame_set(0)
    scene.render.filepath = '//cadence-'
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'cadence.blend'), compress=True)
    for frame, name in ((0, '50x17'), (TURN+SHIFT, '50x19')):
        scene.frame_set(frame)
        scene.render.filepath = str(OUT/(name+'.png'))
        bpy.ops.render.render(write_still=True)
    # Blender 3.6's glTF exporter mutes NLA strips when done sampling.
    # Save the playable authoring scene and render both poses before export.
    scene.frame_set(0)
    bpy.ops.export_scene.gltf(filepath=str(OUT/'cadence.glb'), export_format='GLB',
        export_extras=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS',
        export_nla_strips=True, export_force_sampling=True, export_frame_range=True, export_skins=False)


if __name__ == '__main__':
    build()
