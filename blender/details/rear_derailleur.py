from math import acos, hypot
from mathutils import Quaternion
from config import BUILDS, REAR
from lib.geom import Y, Vector, Shape
from lib.hierarchy import empty, node, part
from lib.anim import track
from parts.rear_derailleur import (PIN_AXIS, rear_layout, knuckle, cage, pulley,
                                   link, link_mark, hanger_mark, link_offsets, rear_battery)
from parts.groupset import cassette, cassette_layout


def build(option=BUILDS['groupset'][0], *, unloaded=True):
    root = empty('RearDerailleur')
    offsets, selected = cassette_layout(option)
    upper, lower, guide, tension, pulleys = rear_layout(option, offsets[selected])
    upper, lower, guide, tension = (p-REAR+Y*offsets[selected] for p in (upper,lower,guide,tension))
    if unloaded:
        # The isolated GLB and the study show the relaxed spring. Keep pulley spacing,
        # shift axes and sprocket alignment fixed when posing the cage.
        dx,dz = {
            'dura-ace':(-53,-78),'ultegra':(-62,-70),
            '105-di2':(-71,-61),'105':(-60,-67),
            'red':(-39,-69),'force':(-27,-75),'rival':(-26,-78),
            'record':(-52,-60),'chorus':(-58,-61),
        }[option['id']]
        tension = guide+Vector((dx,0,dz)).normalized()*(tension-guide).length
    axle = Y*offsets[selected]
    g = part(root,'rd-base',(-77,-65,30),upper)
    knuckle(g,axle,upper,option)
    if option['shift']=='electronic' and option['brand']!='Shimano':
        rear_battery(g,upper,option)
    hanger_mark(g.finish(),axle,option)

    g = part(root,'rd-sprockets',(0,129,0))
    # Three neighboring sprockets expose the guide's lateral and vertical travel.
    for i in range(selected-2,selected+1):
        cassette(g,Y*(offsets[selected]-offsets[i]),option['cogs'][i],option['driver'])
    g.finish()

    # A pair of rigid links swings about inclined pins. The wheel carrier
    # follows the end path, lowering as it moves inward to a larger sprocket.
    vector = lower-upper
    radius = hypot(vector.y,vector.dot(PIN_AXIS.cross(Y)))
    start = acos(vector.y/radius)
    pitch = offsets[1]-offsets[0]
    stops = [(0,0),(18,0),(30,1),(46,1),(60,2),(82,2),(96,1),(106,1),(120,0)]
    # Sample the same circular arc for both the rocker angle and translation.
    # Interpolating only the stop positions would shorten the arms mid-shift.
    steps = []
    for (a,i),(b,j) in zip(stops,stops[1:]):
        for frame in range(a,b):
            t = (frame-a)/(b-a)
            shift = i+(j-i)*t*t*(3-2*t)
            angle = acos((vector.y+shift*pitch)/radius)-start
            steps.append((frame,Quaternion(PIN_AXIS,angle)))
    steps.append((120,steps[0][1]))
    holder = node(root,'rd-link',(0,-58,12),upper)
    for side,offset in zip((-1,1),link_offsets(option)):
        a = upper+offset
        pivot = empty('ShiftArms' if side<0 else 'ShiftArmsInner',holder,a)
        g = Shape(pivot)
        link(g,a,a+vector,option,side)
        mesh = g.finish()
        if side<0:
            link_mark(mesh,upper,lower,option)
        pivot.rotation_mode = 'QUATERNION'
        track(pivot,'mech_shift',{'rotation_quaternion':steps})
    keys = [(frame,(rotation @ vector-vector)*.001) for frame,rotation in steps]
    for key,delta in [('rd-cage',(0,-118,-30)),('rd-pulleys',(0,56,-31))]:
        housing = node(root,key,delta,guide)
        carrier = empty('Shift_'+key,housing,guide)
        g = Shape(carrier)
        if key == 'rd-cage':
            cage(g,guide,tension,lower,option)
        else:
            pulley(g,guide,pulleys[0],option)
            pulley(g,tension,pulleys[1],option)
        g.finish()
        track(carrier,'mech_shift',{'location':keys})
    return root
