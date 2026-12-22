"""The same shoe slots and linkages as the QR bike, with real pivot centres."""
from math import pi, radians
from mathutils import Euler, Matrix
from lib.anim import move, track
from lib.geom import O, X, Y, Z, Shape, Vector
from lib.hierarchy import empty, node, part
from parts import rim_calipers
from parts.brakes import RIM_RADIUS
from parts.rim_calipers import BARREL, CLAMP

CLIP = 'mech_rim_brake'
TRACK_FACE = 14
TIMING = ((0,0), (18,1), (38,1), (60,0))


def build(kit='dura-ace',direct=False):
    root = empty('RimBrake')
    root['design'] = kit
    root['mount'] = 'direct' if direct else 'center'
    g = part(root, 'rim-brake-mount', (-85,0,20), Z*40-X*19, direction=(-1,-.65,.34))
    # A section of the support makes the distinction clear even after the
    # mounting bolts have been pulled out of the central bore or paired bosses.
    if direct:
        for s in (-1,1):
            p = rim_calipers.pivot(kit,True,s)
            g.ring(p-X*16,X,8,2.54,20,'paint',44,.72)
            g.ring(p-X*7,X,6.8,2.51,2.3,'alloy',36)
            g.tube([p-X*24-Z*18,p-X*21,p-X*21+Z*17],[(5,7),(7,9),(6,8)],'paint',24,Y)
    else:
        center=Z*48-X*14
        g.ring(center,X,8.9,3.22,18.6,'paint',48,.67)
        g.ring(center+X*8.6,X,7.8,3.18,2,'alloy',32)
        for s in (-1,1):
            g.tube([center+Y*s*5,center+Y*s*16-Z*4,center+Y*s*26-Z*15],
                   [(6.5,7),(6,6.5),(6.2,7)],'paint',26,X)
    g.finish()
    g = part(root, 'rim-brake-pivots', (-40,0,42), Z*42, direction=(-1,-.65,.34))
    rim_calipers.hardware(g,kit,direct)
    g.finish()

    arms = node(root, 'rim-brake-arms', (31,0,43), Z*36, direction=(1,-.53,.24))
    shoes = node(root, 'rim-brake-shoes', (61,0,-23), O, direction=(.6,-1,.26))
    inserts = node(root, 'rim-brake-inserts', (89,0,-54), O, direction=(.6,-1,.26))
    adjuster = node(root, 'rim-brake-adjuster', (8,-66,31), BARREL, direction=(1,-.75,.25))
    angles={}
    for side, label in ((-1,'Left'), (1,'Right')):
        pivot=rim_calipers.pivot(kit,direct,side)
        # Solve the approach separately. With an offset central pivot a
        # symmetric rotation would push one block through the braking land.
        anchor=empty('RimInsert'+label,inserts,pivot)
        g=Shape(anchor)
        rim_calipers.insert(g,kit,side)
        lo,hi=0,radians(6)
        for _ in range(20):
            mid=(lo+hi)/2
            rotation=Matrix.Rotation(-side*mid,3,'X')
            gap=min(side*(pivot+rotation@(p-pivot)).y for p in g.verts)-TRACK_FACE
            if gap>0:
                lo=mid
            else:
                hi=mid
        angles[side]=-side*lo
        g.finish()
        move(anchor,'L3_explode',Y*side*19,3)
        motion=[anchor]
        for parent,name,make,distance in (
            (arms,'RimArm',rim_calipers.arm,21),
            (shoes,'RimShoe',rim_calipers.holder,38),
            (adjuster,'RimCableStop',rim_calipers.adjuster,0),
        ):
            anchor=empty(name+label,parent,pivot)
            g=Shape(anchor)
            if parent==arms:
                make(g,kit,direct,side)
            else:
                make(g,kit,side)
            if parent==adjuster:
                if side<0:
                    g.tube([BARREL+Z*10,BARREL+Z*24,BARREL+X*5+Z*33],2.48,'black',18)
                else:
                    tail=CLAMP+Vector((3,-3,-16))
                    g.rod(CLAMP+X*2.2,tail,.78,'steel',12)
                    g.rod(CLAMP.lerp(tail,.8),tail,1.27,'alloy',12)
            mesh=g.finish()
            if parent==arms and side>0:
                rim_calipers.arm_mark(mesh,kit,direct)
            if distance:
                move(anchor,'L3_explode',Y*side*distance,1)
            motion.append(anchor)
        for obj in motion:
            track(obj,CLIP,{'rotation_euler':[(frame,Euler((angles[side]*gain,0,0)))
                                               for frame,gain in TIMING]})
    exposed_wire(adjuster,kit,direct,angles)
    g = part(root, 'rim-brake-spring', (-27,55,28), Z*39, direction=(-.8,-1,.35))
    rim_calipers.spring(g,kit)
    g.finish()
    # The bow flexes between its seats. Only its span changes in this cutaway.
    track(g.parent,CLIP,{'scale':[(f,Vector((1,1-.023*gain,1))) for f,gain in TIMING]})
    g = part(root, 'rim-brake-track', (0,0,-76), Z*2, direction=(.68,-1,.35))
    axle = -Z*RIM_RADIUS
    span, start = .32, pi/2-.16
    g.lathe(axle, Y, [(-13.67,299),(-13.67,309),(-12,311),(12,311),(13.67,309),
                       (13.67,299),(10,291),(0,285),(-10,291)], 'rim',64,span,start)
    for s in (-1,1):
        g.ring(axle+Y*s*(TRACK_FACE-.21),Y,310,298,.42,'machined',64,.11,span,start)
        for radius in (299,303,309):
            g.ring(axle+Y*s*(TRACK_FACE-.035),Y,radius+.16,radius,.07,'steel',64,0,span,start)
    g.finish()
    return root


def exposed_wire(parent,kit,direct,angles):
    # Bake both moving cable endpoints, including the different lever radii.
    def end(point,side,gain):
        pivot=rim_calipers.pivot(kit,direct,side)
        return pivot+Matrix.Rotation(angles[side]*gain,3,'X')@(point-pivot)
    points=[]
    for frame,gain in TIMING:
        start=end(BARREL-Z*4,-1,gain)
        tip=end(CLAMP+X*2.2,1,gain)
        points.append((frame,start,tip-start))
    _,origin,first=points[0]
    wire=empty('RimCablePull',parent,origin)
    wire.rotation_mode='QUATERNION'
    wire.rotation_quaternion=first.to_track_quat('Z','Y')
    g=Shape(wire)
    g.rod(origin,origin+Z*first.length,.78,'steel',12)
    g.finish()
    center=Vector(parent['origin_mm'])
    track(wire, CLIP, {
        'location': [(f,(start-center)*.001) for f,start,_ in points],
        'rotation_quaternion': [(f,v.to_track_quat('Z','Y')) for f,_,v in points],
        'scale': [(f,Vector((1,1,v.length/first.length))) for f,_,v in points],
    })
