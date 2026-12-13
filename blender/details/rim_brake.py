from math import acos, atan2, cos, hypot, pi, radians, sin
from mathutils import Euler, Matrix
from lib.anim import move, track
from lib.geom import O, X, Y, Z, Shape, Vector
from lib.hierarchy import empty, node, part
from parts.brakes import (RIM_ANCHOR, RIM_BARREL, RIM_PIVOT, RIM_RADIUS, rim_arm,
                          rim_barrel, rim_clamp, rim_mount_hardware, rim_return_spring, rim_shoe)


CLIP = 'mech_rim_brake'
OPEN = radians(2)
TRACK_FACE = 14.46
BARREL = Vector((5,29,RIM_BARREL))
CLAMP = Vector((15,29,RIM_ANCHOR))
TIMING = ((0,0), (18,1), (38,1), (60,0))


def build():
    root = empty('RimBrake')
    g = part(root, 'rim-brake-pivots', (-58,0,30), Z*47, direction=(-1,-.65,.34))
    rim_mount_hardware(g, O, X, Z)
    g.finish()

    arms = node(root, 'rim-brake-arms', (29,0,34), Z*36, direction=(1,-.53,.24))
    shoes = node(root, 'rim-brake-shoes', (47,0,-29), O, direction=(.6,-1,.26))
    adjuster = node(root, 'rim-brake-adjuster', (13,61,29), BARREL+Z*5, direction=(1,.75,.25))
    motion = []
    for side, label in ((-1,'Left'), (1,'Right')):
        pivot = Y*side*23+Z*RIM_PIVOT
        anchor = empty('RimArm'+label, arms, pivot)
        g = Shape(anchor)
        rim_arm(g, O, X, Z, side)
        cable_lever(g, side)
        set_open(g, pivot, side)
        move(anchor, 'L3_explode', Y*side*21, 1)
        motion.append((anchor, side))

        anchor = empty('RimShoe'+label, shoes, pivot)
        g = Shape(anchor)
        rim_shoe(g, O, X, Z, side)
        if side == 1:
            # Solve for the first point on the pad that reaches the steel face.
            # The actual chamfered shoe shares its mesh with the assembled bike.
            y = TRACK_FACE-pivot.y
            close = min(atan2(v.z-pivot.z,v.y-pivot.y)+acos(y/hypot(v.y-pivot.y,v.z-pivot.z))
                        for v in g.verts)
        set_open(g, pivot, side)
        move(anchor, 'L3_explode', Y*side*35, 2)
        motion.append((anchor, side))

        anchor = empty('RimCableStop'+label, adjuster, pivot)
        g = Shape(anchor)
        if side == 1:
            rim_barrel(g, BARREL, Z)
            g.tube([BARREL+Z*10, BARREL+Z*24, BARREL+X*5+Z*33], 2.8, 'black', 18)
        else:
            rim_clamp(g, CLAMP, X, Z)
            g.rod(CLAMP,CLAMP+Y*3-Z*15, .78, 'steel', 12)
            g.rod(CLAMP+Y*2.7-Z*13.5,CLAMP+Y*3-Z*15, 1.25, 'alloy', 12)
        set_open(g, pivot, side)
        motion.append((anchor, side))

    for obj, side in motion:
        track(obj, CLIP, {'rotation_euler': [(frame,Euler((-side*(OPEN+close)*gain,0,0)))
                                              for frame,gain in TIMING]})
    exposed_wire(adjuster, close)

    g = part(root, 'rim-brake-spring', (-41,-61,22), Z*45, direction=(-.8,-1,.35))
    rim_return_spring(g, O, X, Z)
    # Approximate the steel bow's change of span from its two contact ends.
    # The midpoint stays on the fixed bridge as the arms pull the ends inwards.
    g.verts[:] = [Vector((v.x,v.y*spring_span(OPEN),v.z)) for v in g.verts]
    g.finish()
    track(g.parent, CLIP, {'scale': [(f,Vector((1,spring_span(OPEN-(OPEN+close)*gain)/spring_span(OPEN),1)))
                                      for f,gain in TIMING]})

    g = part(root, 'rim-brake-track', (0,0,-66), Z*2, direction=(.68,-1,.35))
    axle = -Z*RIM_RADIUS
    span, start = .28, pi/2-.14
    g.lathe(axle, Y, [(-14,299), (-14,309), (-12,311), (12,311), (14,309),
                       (14,299),(10,295),(-10,295)], 'rim', 56, span, start)
    for s in (-1,1):
        g.ring(axle+Y*s*(TRACK_FACE-.29),Y,310,298,.58,'alloy',56,.12,span,start)
        for radius in (300,304,308):
            g.ring(axle+Y*s*(TRACK_FACE-.07),Y,radius+.24,radius,.12,'steel',56,0,span,start)
    g.finish()
    return root


def set_open(g, pivot, side):
    # Bake the visible running clearance into the rest mesh. Both NLA clips
    # then start at zero rotation while their pivots remain in the same place.
    rotation = Matrix.Rotation(side*OPEN, 3, 'X')
    g.verts[:] = [pivot+rotation@(v-pivot) for v in g.verts]
    g.finish()


def cable_lever(g, side):
    # In this side-pull arrangement the short arm carries the housing stop.
    # The other arm crosses to the anchor, so cable tension closes both shoes.
    points = [(6,23,RIM_PIVOT),(5,32,51),(5,33,58),BARREL] if side == 1 else [
        (6,-23,RIM_PIVOT),(13,-11,48),(15,11,49),CLAMP]
    g.tube(points, [(5.5,5.8),(4.7,4.7),(4.2,4.4),(4.1,4.6)], 'ink', 20, X)


def spring_span(theta):
    # The spring ends sit at ±24 mm and an average of 36.5 mm above the pads.
    return cos(theta)+(RIM_PIVOT-36.5)*sin(theta)/24


def exposed_wire(parent, close):
    def end(point, side, theta):
        pivot = Y*side*23+Z*RIM_PIVOT
        return pivot+Matrix.Rotation(side*theta,3,'X')@(point-pivot)

    points = []
    for frame, gain in TIMING:
        theta = OPEN-(OPEN+close)*gain
        start = end(BARREL-Z*2, 1, theta)
        tip = end(CLAMP+X*3, -1, theta)
        points.append((frame,start,tip-start))
    _, origin, first = points[0]
    wire = empty('RimCablePull', parent, origin)
    wire.rotation_mode = 'QUATERNION'
    wire.rotation_quaternion = first.to_track_quat('Z','Y')
    g = Shape(wire)
    g.rod(origin, origin+Z*first.length,.78,'steel',12)
    g.finish()
    center = Vector(parent['origin_mm'])
    track(wire, CLIP, {
        'location': [(f,(start-center)*.001) for f,start,_ in points],
        'rotation_quaternion': [(f,v.to_track_quat('Z','Y')) for f,_,v in points],
        'scale': [(f,Vector((1,1,v.length/first.length))) for f,_,v in points],
    })
