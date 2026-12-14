from math import cos, pi, sin, tau
from config import BARS, BAR, BB, HEAD, STEM, CROWN, FRONT, REAR, ROTORS, STEER
from lib.geom import X, Y, Z, Vector, radial, curve, Shape
from lib.hierarchy import part
from parts.drivetrain import caliper_body, caliper_inlet, pad
from parts import cable_disc, rotors


FRONT_DISC = (FRONT, ROTORS[1]/2, 37, 2.80)
REAR_DISC = (REAR, ROTORS[0]/2, 54, .235)

# Front fork spacing is 70 mm. The 160 orientation puts the two caliper
# holes (34 mm apart) towards the top of the plate.
FORK_UP = Vector((-.406, 0, .914)).normalized()
FORK_FACE = Y.cross(FORK_UP)
FORK_BOSS = FRONT+Vector((-35, 53, 8))
FORK_HOLES = (FORK_BOSS, FORK_BOSS+FORK_UP*70)
ADAPTER_HOLES = tuple(FORK_BOSS+FORK_UP*d for d in (25, 59))
PLATE = 7
REAR_HOLES = tuple(REAR+Vector((x, 70, 4)) for x in (37, 71))
REAR_MOUNT_DEPTH = 39

RIM_RADIUS = 304
RIM_PIVOT = 43
RIM_BARREL = 63
RIM_ANCHOR = 47
FRONT_RIM = (FRONT, 1.84, 1)
REAR_RIM = (REAR, 1.04, -1)


def braking_band(g,p,r,sector=False):
    # Crop the same slotted track for the caliper detail. The tangential
    # webs never project beyond the two friction faces at ±0.93 mm.
    count = 40 if r==80 else 35
    step = tau/count
    span = step*8 if sector else tau
    start = pi/2-span/2 if sector else 0
    samples = 40 if sector else count*5
    for outer,inner in ((r,r-3.4),(r-11.8,r-16)):
        g.ring(p,Y,outer,inner,1.86,'steel',samples,.22,span,start)
    for i in range(8 if sector else count):
        a = start+step*i
        g.loft([[p+radial(a+step*t)*(r-d)+Y*y for t,y in
                 [(lo,-.93),(hi,-.93),(hi,.93),(lo,.93)]]
                for d,lo,hi in [(12.1,.02,.71),(10.8,.11,.59),(6,.34,.74),
                                (4.5,.4,.81),(3.1,.24,.97)]],'steel')


def disc_basis(spec):
    axle, radius, offset, angle = spec
    w = radial(angle)
    return axle+Y*offset+w*(radius-8), radial(angle-pi/2), w


def disc_point(spec, point):
    p, u, w = disc_basis(spec)
    return p+u*point.x+Y*point.y+w*point.z


def front_caliper_local(g, start):
    origin, u, w = disc_basis(FRONT_DISC)
    g.verts[start:] = [Vector(((p-origin).dot(u), p.y-origin.y, (p-origin).dot(w)))
                       for p in g.verts[start:]]


def bolt_ring(g, point, axis, outer, inner, depth, mat, n=24):
    # These mounting faces are tilted in the wheel plane, so each ring
    # uses the through-bolt axis instead of an axis-aligned section.
    cross = axis.cross(Y)
    bevel = min(depth*.25, (outer-inner)*.25, .55)
    profile = ((inner,-depth/2), (outer-bevel,-depth/2), (outer,-depth/2+bevel),
               (outer,depth/2-bevel), (outer-bevel,depth/2), (inner,depth/2))
    g.loft([[point+(Y*cos(tau*i/n)+cross*sin(tau*i/n))*r+axis*d for r,d in profile]
            for i in range(n)], mat, loop=True)


def mounting_bolt(g, bearing, direction, length):
    # Pan-head bolt with a washer, used where the rear caliper bolts to the stay.
    g.rod(bearing-direction*2, bearing+direction*length, 2.55, 'dark', 16)
    bolt_ring(g, bearing-direction*.55, direction, 5.6, 2.65, 1.1, 'alloy')
    bolt_ring(g, bearing-direction*2.5, direction, 4.6, 2.15, 2.8, 'steel', 18)
    g.rod(bearing-direction*2.4, bearing-direction*3.55, 2.23, 'black', 6)


# M5 flat-head screws: a 90° head about 9.2 mm across sinks into the
# adapter plate, so the top face sits flush instead of standing proud.
HEAD_RADIUS, SHANK = 4.6, 2.45
SINK = HEAD_RADIUS-SHANK


def turned(g, point, axis, profile, mat, n=48):
    """Sweep (radius, axial) points around `axis` with bolt_ring's orientation."""
    cross = axis.cross(Y)
    g.loft([[point+(Y*cos(tau*i/n)+cross*sin(tau*i/n))*r+axis*z for r,z in profile]
            for i in range(n)], mat, loop=True)


def countersunk_eye(g, point, axis, outer, inner, depth, side, mat, n=48):
    """A plate eye like bolt_ring with a 90° countersink on one face (side ±1)."""
    bevel = min(depth*.25, (outer-inner)*.25, .55)
    d = depth/2
    mouth = HEAD_RADIUS+.12
    profile = [(inner,-d), (outer-bevel,-d), (outer,-d+bevel),
               (outer,d-bevel), (outer-bevel,d), (inner,d)]
    if side > 0:
        profile[-1:] = [(mouth,d), (inner,d-(mouth-inner))]
    else:
        profile[:1] = [(inner,-d+(mouth-inner)), (mouth,-d)]
    turned(g, point, axis, profile, mat, n)


def flat_head_bolt(g, bearing, direction, length, n=48):
    """Countersunk socket screw whose head face lies in the plate surface at
    `bearing`; `direction` points along the shank into the threads."""
    g.rod(bearing+direction*(SINK-.05), bearing+direction*length, SHANK, 'dark', 24)
    # Socket floor, lip, flat face, edge break, then the 90° cone to the shank.
    turned(g, bearing, direction, [(1.62,1.6), (1.82,-.04), (HEAD_RADIUS-.22,-.04),
                                   (HEAD_RADIUS,.18), (SHANK,SINK)], 'steel', n)
    g.rod(bearing+direction*1.5, bearing+direction*1.72, 1.7, 'black', 6)


def front_adapter(g, local=False):
    first = len(g.verts)
    positions = sorted((*FORK_HOLES, *ADAPTER_HOLES), key=lambda p: p.z)
    # Fork screws enter from the outer face, caliper screws from the fork side.
    for point in positions:
        side = -1 if point in FORK_HOLES else 1
        countersunk_eye(g, point-FORK_FACE*(PLATE/2), FORK_FACE, 8, 2.75, PLATE, side, 'dark')
    for a, b in zip(positions, positions[1:]):
        t = min(.37, 6/(b-a).length)
        g.tube([a.lerp(b,f)-FORK_FACE*(PLATE/2) for f in (t,.5,1-t)],
               [(6.2,3.1),(5.6,3.1),(6.2,3.1)], 'dark', 20, Y)
    # The drive heads face opposite sides of the bracket. Only the two
    # end screws reach the fork's threaded inserts.
    for point in FORK_HOLES:
        flat_head_bolt(g, point-FORK_FACE*PLATE, FORK_FACE, PLATE+8)
    for point in ADAPTER_HOLES:
        flat_head_bolt(g, point, -FORK_FACE, PLATE+7)
    tip = FORK_BOSS+FORK_UP*47-FORK_FACE*(PLATE+.3)+Y*3
    for side in (-1,1):
        g.rod(tip, tip-FORK_UP*3.2+Y*side*1.55, .62, 'steel', 8)
    if local:
        front_caliper_local(g, first)


def front_feet(g, local=False):
    first = len(g.verts)
    for point, reach in zip(ADAPTER_HOLES, (11, 18)):
        face = point-FORK_FACE*PLATE
        bolt_ring(g, face-FORK_FACE*2.4, FORK_FACE, 6.5, 2.45, 4.8, 'ink')
        g.tube([face-FORK_FACE*4, face-FORK_FACE*reach-Y*3],
               [(5.6,5.6),(7,7)], 'ink', 20)
    if local:
        front_caliper_local(g, first)


def rim_basis(spec):
    axle, angle, side = spec
    radial_axis = radial(angle)
    face = radial(angle-pi/2)*side
    return axle+radial_axis*RIM_RADIUS, face, radial_axis


def rim_point(spec, x, y, z):
    p, face, w = rim_basis(spec)
    return p+face*x+Y*y+w*z


def fork_mount(parent, upper, *, high_arch=False):
    g = Shape(parent)
    for point, anchor in zip(FORK_HOLES, (FRONT+Vector((-7,55,13)), upper)):
        g.tube([point+FORK_FACE*5, point.lerp(anchor,.52)+FORK_FACE*3, anchor],
               [(9,9),(10,10),(9,13)], 'paint', 24, Y)
        bolt_ring(g, point+FORK_FACE*.61, FORK_FACE, 7.35, 2.55, 1.25, 'alloy')
    g.finish('MESH_fork-disc-mount')['brake'] = 'disc'

    g = Shape(parent)
    p, face, w = rim_basis(FRONT_RIM)
    center = p+w*48-face*14
    # The blade roots are behind the brake plane. Split the extension
    # around the tyre and rejoin it beyond the tyre's outer radius.
    # Follow the raised ONE arch only for the optional rim-brake illustration.
    shoulder = CROWN+X*15 if high_arch else CROWN-STEER*34
    for s in (-1,1):
        g.tube([shoulder+Y*s*22, center-face*12+Y*s*22+w*3, center+Y*s*7],
               [(9,12),(9,10),(7,7)], 'paint', 22, Y)
    bolt_ring(g, center, face, 7.6, 3.2, 22, 'ink', 32)
    bolt_ring(g, center+face*11.5, face, 7.25, 3.15, 1.5, 'alloy')
    g.finish('MESH_fork-rim-mount')['brake'] = 'rim'


def frame_mount(parent, supports):
    g = Shape(parent)
    g.tube([REAR+Vector((27,71,-17)), REAR+Vector((43,70,-20)),
            REAR+Vector((67,70,-20)), REAR+Vector((86,68,-24))],
           [(6,12),(10,23),(10,23),(6,12)], 'trim', 24, Y)
    for point in REAR_HOLES:
        bolt_ring(g, point-Z*1.45, Z, 7.3, 2.75, 2.9, 'alloy')
        below = point-Z*REAR_MOUNT_DEPTH
        bolt_ring(g, below+Z*1.65, Z, 7.1, 2.75, 3.3, 'dark')
        mounting_bolt(g, below, Z, REAR_MOUNT_DEPTH+8)
    g.finish('MESH_frame-disc-mount')['brake'] = 'disc'

    g = Shape(parent)
    p, face, w = rim_basis(REAR_RIM)
    center = p+w*48-face*13
    for s, anchor in zip((-1,1), supports):
        g.tube([anchor, center-face*6+Y*s*23+w*2, center+Y*s*6],
               [(7,8),(7,8),(7,7)], 'paint', 22, Y)
    bolt_ring(g, center, face, 7.6, 3.2, 20, 'ink', 32)
    bolt_ring(g, center+face*10.5, face, 7.25, 3.15, 1.5, 'alloy')
    g.finish('MESH_frame-rim-mount')['brake'] = 'rim'


def rim_mount_hardware(g, p, face, w):
    g.rod(p+w*48-face*25, p+w*48+face*9, 3.05, 'steel', 20)
    bolt_ring(g, p+w*48-face*2, face, 8.6, 3.05, 2.4, 'alloy')
    bolt_ring(g, p+w*48-face*25, face, 5.4, 2.3, 3.6, 'dark')
    g.tube([p+Y*y+w*z-face for y,z in ((-26,42),(-13,48),(0,48),(13,48),(26,42))],
           [(6,5),(5,5),(5,6),(5,5),(6,5)], 'dark', 20, face)
    for s in (-1,1):
        pivot = p+Y*s*23+w*RIM_PIVOT
        g.rod(pivot-face*4,pivot+face*11,6.3,'alloy',24)
        bolt_ring(g, pivot+face*11.1, face, 5.5, 2.4, 2.4, 'steel')
        g.rod(pivot+face*11,pivot+face*12,2.35,'black',6)


def rim_arm(g, p, face, w, s):
    # The bow keeps the arm outside the tyre's widest section before
    # returning to the shoe slot beside the braking track.
    g.tube([p+face*x+Y*s*y+w*z for x,y,z in ((1,24,0),(4,30,10),(7,34,23),(8,31,35),(6,23,43))],
           [(6.4,4.7),(5.2,5.4),(5.6,5.8),(6.2,5.5),(6,6)], 'ink', 22, face)


def rim_shoe(g, p, face, w, s):
    g.rod(p+Y*s*18,p+Y*s*29,2.65,'steel',16)
    g.bolt(p+Y*s*29,Y,4.3,'steel',s)
    first = len(g.verts)
    g.block(Y*s*21.4,(48,10.6,3.1),'dark',1.5,Y)
    for x in (-16.8,-5.6,5.6,16.8):
        g.block(X*x+Y*s*17.45,(10.6,8.7,5.3),'rubber',.6,Y)
    g.verts[first:] = [p+face*v.x+Y*v.y+w*v.z for v in g.verts[first:]]


def rim_barrel(g, barrel, w):
    g.rod(barrel-w*2,barrel+w*11,3.8,'alloy',16)
    g.rod(barrel+w*4,barrel+w*8,4.5,'dark',12)
    g.ring(barrel+w*9,w,4.2,2.6,1.2,'steel',24,.16)
    for j in range(12):
        side = radial(tau*j/12,w)*4.45
        g.rod(barrel+side+w*4,barrel+side+w*8,.42,'alloy',6)


def rim_clamp(g, pin, face, w):
    g.tube([pin-face*3, pin+Y*3-w*4, pin+Y*2-w*11],(3,3.3),'dark',16,face)
    bolt_ring(g, pin+face*3.6, face, 4.5, 1.8, 2.4, 'steel')
    g.rod(pin+face*3,pin+face*4.5,1.8,'black',6)


def rim_return_spring(g, p, face, w):
    g.tube(curve([p+face*x+Y*y+w*z for x,y,z in ((-2,-24,36),(-3,-18,45),
                 (-3,0,49),(-3,18,46),(-2,24,37))]),.95,'steel',10)


def rim_caliper(parent, spec, side):
    g = Shape(parent)
    p, face, w = rim_basis(spec)
    rim_mount_hardware(g, p, face, w)
    for s in (-1,1):
        rim_arm(g, p, face, w, s)
        rim_shoe(g, p, face, w, s)

    # Overlapping upper levers leave the adjuster and the cable anchor on
    # the same side. The two outer pivot pins carry the return spring.
    for x, points in ((4, ((-23,RIM_PIVOT),(-9,61),(13,65),(29,RIM_BARREL))),
                      (10, ((23,RIM_PIVOT),(15,43),(19,47),(29,RIM_ANCHOR)))):
        g.tube([p+face*x+Y*y+w*z for y,z in points], [(5,6),(5,5),(4.6,4.3),(4.7,4.8)], 'ink', 18, face)
    rim_barrel(g, rim_point(spec,4,29,RIM_BARREL), w)
    rim_clamp(g, rim_point(spec,10,29,RIM_ANCHOR), face, w)
    rim_return_spring(g, p, face, w)
    mesh = g.finish(f'MESH_rim-brake-{side}')

    # glTF exports the extras verbatim, so encode them in glTF mesh-local
    # metres for the wheel-size and track-width adjustment in the viewer.
    origin = Vector(parent['origin_mm'])
    q = (p-origin)*.001
    pivot = (p+w*RIM_PIVOT-origin)*.001
    mesh['rim_pivot'] = [pivot.x,pivot.z,-pivot.y]
    mesh['rim_radial'] = [w.x,w.z,-w.y]
    mesh['rim_pad'] = [q.x,q.z,-q.y]


def internal_route(g, side, route):
    # The different frames share control and exit points. Keep this buried
    # run separate from the visible service loop at each brake.
    lateral = Y*side
    g.tube(curve([BARS+lateral*BAR/2+X*91,BARS+lateral*BAR/2+X*32,BARS+lateral*184,
                  BARS+lateral*84,BARS+lateral*14,STEM+lateral*10,HEAD+lateral*9,*route],4),
           2.45,'black',10)


def disc_lines(g, cable):
    inside = Shape(g.parent,'internal-disc-cable' if cable else 'internal-hose')
    for spec, s, route, tail in (
        (FRONT_DISC,-1,[CROWN+Z*32,CROWN-STEER*15+Y*23,(476,45,589),
                        (511,48,510),FRONT+Vector((-54,51,109))],
         [FRONT+Vector((-61,65,99)),FRONT+Vector((-69,72,82))]),
        (REAR_DISC,1,[BB+Vector((411,9,448)),BB+Vector((193,9,216)),BB+Y*19,
                     BB+Vector((-191,50,27)),REAR+Vector((132,60,-31))],
         [REAR+Vector((123,69,-9)),REAR+Vector((109,78,9))]),
    ):
        internal_route(inside,s,route)
        if cable:
            # The cable approaches the stop along the yoke's tangent.
            # On the rear wheel that tangent points down the chainstay.
            end = disc_point(spec,cable_disc.FERRULE)
            lead = disc_point(spec,cable_disc.FERRULE+cable_disc.AXIS*9)
            bend = FRONT+Vector((-80,49,95)) if spec==FRONT_DISC else REAR+Vector((118,61,-19))
            g.tube(curve([route[-1],bend,lead,end]),2.5,'rubber',10)
            g.rod(end,lead.lerp(end,.4),3.1,'alloy',14)
            g.rod(disc_point(spec,cable_disc.STOP),disc_point(spec,cable_disc.CLAMP),.78,'steel',10)
            continue
        inlet, connector = caliper_inlet(spec == FRONT_DISC)
        end = disc_point(spec, connector)
        strain_relief = disc_point(spec, connector+(connector-inlet).normalized()*8)
        g.tube(curve([route[-1],*tail,strain_relief,end]),2.45,'black',12)
        axis = (strain_relief-end).normalized()
        g.ring(end+axis*3,axis,3.54,2.42,6,'rubber',24,.45)
        g.ring(end+axis*6,axis,3.16,2.42,1.1,'dark',24,.15)
    inside.finish()['internal'] = True


def rim_cables(g):
    inside = Shape(g.parent,'internal-brake')
    for spec, s, route, tail in (
        (FRONT_RIM,-1,[HEAD-X*3-Z*32],[(441,14,782),(480,29,751)]),
        (REAR_RIM,1,[(306,4,793),(69,4,762),(-86,4,742)],[(-123,26,733),(-138,30,694)]),
    ):
        internal_route(inside,s,route)
        cable_end(g,spec,[route[-1],*tail])
    inside.finish()['internal'] = True


def cable_end(g,spec,path):
    # Both cable routes terminate on the existing caliper barrel and pinch bolt.
    end = rim_point(spec,4,29,RIM_BARREL+11)
    above = rim_point(spec,4,29,RIM_BARREL+28)
    g.tube(curve([*path,above,end]),2.55,'black',12)
    g.rod(end.lerp(above,.3),end,3.15,'dark',16)
    g.ring(end.lerp(above,.27), (above-end).normalized(),3.5,2.5,1.2,'alloy',20)
    wire = rim_point(spec,4,29,RIM_BARREL-2)
    anchor = rim_point(spec,10,29,RIM_ANCHOR)
    tail = rim_point(spec,13,33,RIM_ANCHOR-13)
    g.tube([wire,anchor,tail],.78,'steel',10)
    g.rod(anchor.lerp(tail,.83),tail,1.35,'alloy',12)


def rotor_part(cat, kind='freeza'):
    # The default Shimano kit carries the FREEZA example. Other rotors are
    # option files with this same node; six-bolt ones bring a Center Lock
    # adapter because every hub in the catalogue has Center Lock splines.
    g = part(cat, 'rotor', (0,297,27), FRONT+Y*37, direction=(-.35,1,.22))
    g.parent['brake'] = 'disc'
    for axle,radius,offset,_ in (FRONT_DISC, REAR_DISC):
        rotors.draw(g, kind, axle+Y*offset, radius, adapter=True)
    g.finish()
    return g


def disc_brake(cat, cable):
    key = 'cable-caliper' if cable else 'caliper'
    actuation = 'cable' if cable else 'hydraulic'
    g = part(cat,key,(-80,140,148),disc_basis(FRONT_DISC)[0],direction=(-.56,1,.41))
    g.parent['brake'] = 'disc'
    g.parent['actuation'] = actuation
    for spec, side in ((FRONT_DISC,'front'), (REAR_DISC,'rear')):
        body = Shape(g.parent,key+'-'+side)
        if cable:
            cable_disc.body(body)
            cable_disc.stop(body)
            cable_disc.yoke(body)
            for s in (-1,1):
                cable_disc.shoe(body,s)
                cable_disc.pressure_plate(body,s)
                cable_disc.ramp(body,s)
        else:
            caliper_body(body, front=side=='front')
            for s in (-1,1):
                pad(body,s)
            body.rod(-Y*(17 if side=='front' else 20)+Z*11,Y*20+Z*11,1.65,'steel')
        p, u, w = disc_basis(spec)
        body.verts[:] = [p+u*v.x+Y*v.y+w*v.z for v in body.verts]
        if side == 'front':
            front_feet(body)
        else:
            for point,knee,tip in zip(REAR_HOLES, ((48,64,15),(71,68,14)), ((55,66,26),(70,67,12))):
                bolt_ring(body, point+Z*2.5, Z, 6.6, 2.55, 5, 'ink')
                body.tube([point+Z*4,REAR+Vector(knee),REAR+Vector(tip)],
                          [(5.7,5.7),(6.3,6.3),(6.8,6.8)],'ink',20)
        body.finish()
    adapter = Shape(g.parent,key+'-front-adapter')
    front_adapter(adapter)
    adapter.finish()

    g = part(cat,'disc-cable' if cable else 'hose',(0,95,75),(378,0,801))
    g.parent['brake'] = 'disc'
    g.parent['actuation'] = actuation
    disc_lines(g,cable)
    g.finish()


def build(cat):
    rotor_part(cat)
    disc_brake(cat,cable=False)
    disc_brake(cat,cable=True)

    g = part(cat, 'rim-brake', (190,100,0), rim_point(FRONT_RIM,0,0,23), direction=(.62,1,.35))
    g.parent['brake'] = 'rim'
    rim_caliper(g.parent, FRONT_RIM, 'front')
    rim_caliper(g.parent, REAR_RIM, 'rear')

    g = part(cat, 'brake-cable', (0,95,75), (406,16,829))
    g.parent['brake'] = 'rim'
    rim_cables(g)
    g.finish()
