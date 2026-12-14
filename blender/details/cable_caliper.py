"""Cable travel, yoke rotation and opposed pad travel on the Spyre example."""
from math import radians, tau
from mathutils import Euler, Matrix
from lib.anim import move, track
from lib.geom import Y, Z, Shape, Vector, radial
from lib.hierarchy import empty, node, part
from parts import cable_disc
from parts.brakes import braking_band, front_adapter, front_feet

CLIP = 'mech_cable_disc'
TIMING = ((0,0),(18,1),(38,1),(60,0))
SWEEP = radians(15)


def build():
    root = empty('CableDisc')
    g = part(root,'cable-body',(0,0,58))
    cable_disc.body(g)
    front_feet(g,local=True)
    g.parent['cutaway'] = True
    g.finish()
    g = part(root,'cable-adapter',(56,8,-39),(11,16,-17))
    # The fork adapter obscures the two pad faces from the motion camera.
    g.parent['cutaway'] = True
    front_adapter(g,local=True)
    g.finish()
    g = part(root,'cable-arm',(-54,0,28))
    cable_disc.yoke(g)
    g.finish()
    rotation = [(f,Euler((0,SWEEP*t,0))) for f,t in TIMING]
    track(g.parent,CLIP,{'rotation_euler':rotation})

    g = part(root,'cable-stop',(54,0,32),cable_disc.STOP)
    cable_disc.stop(g)
    g.rod(cable_disc.FERRULE,cable_disc.FERRULE+cable_disc.AXIS*23,2.45,'rubber',16)
    g.finish()
    # Aim the wire from the stationary barrel to the rotating pinch bolt.
    # The yoke and cable separate entirely in the exploded pose.
    origin = cable_disc.STOP
    wire = empty('DiscCablePull',g.parent,origin)
    wire.rotation_mode = 'QUATERNION'
    spans = [(f,Matrix.Rotation(SWEEP*t,3,'Y')@cable_disc.CLAMP-origin) for f,t in TIMING]
    length = spans[0][1].length
    wire.rotation_quaternion = spans[0][1].to_track_quat('Z','Y')
    g = Shape(wire)
    g.rod(origin,origin+Z*length,.78,'steel',12)
    g.finish()
    track(wire,CLIP,{
        'rotation_quaternion': [(f,v.to_track_quat('Z','Y')) for f,v in spans],
        'scale': [(f,Vector((1,1,v.length/length))) for f,v in spans],
    })

    pads = node(root,'cable-pads',(0,0,1))
    cams = node(root,'cable-cams',(0,0,2))
    for side in (-1,1):
        # The same 1.86 mm disc and 1.85 mm initial pad-face offset as
        # the hydraulic scene make the closing travel comparable.
        travel = [(f,-Y*side*.00092*t) for f,t in TIMING]
        for group,make,spread in [(pads,cable_disc.shoe,21),(cams,cable_disc.pressure_plate,39)]:
            carrier = empty(group['id']+str(side),group)
            g = Shape(carrier)
            make(g,side)
            g.finish()
            move(carrier,'L3_explode',Y*side*spread,2)
            track(carrier,CLIP,{'location':travel})
        race = empty('DiscRamp'+str(side),cams)
        g = Shape(race)
        cable_disc.ramp(g,side,detail=True)
        g.finish()
        move(race,'L3_explode',Y*side*64,2)
        track(race,CLIP,{'rotation_euler':rotation})
        balls = empty('DiscRollers'+str(side),cams)
        g = Shape(balls)
        for i in range(3):
            g.ball(Y*side*9.75+radial(i*tau/3)*7,1.5,'gold',20)
        g.finish()
        move(balls,'L3_explode',Y*side*51,2)
        track(balls,CLIP,{'location':[(f,d*.5) for f,d in travel],
                          'rotation_euler':[(f,Euler((0,SWEEP*t*.5,0))) for f,t in TIMING]})
    g = part(root,'cable-rotor',(0,0,-51))
    braking_band(g,-Z*72,80,sector=True)
    g.finish()
    return root
