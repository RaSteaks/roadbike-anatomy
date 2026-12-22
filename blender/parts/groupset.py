from math import pi, tau, acos, atan2
from config import BB, ARM, REAR, BARS, BAR, TOP, SEAT, STEM, HEAD, BUILDS, QR_INSET
from lib.geom import X, Y, Z, Vector, radial, curve, Shape
from lib.hierarchy import part
from parts.crankset import arm_mark, finish_crank, crank, spider, chainring, spindle_radius, pitch_radius
from parts.rear_derailleur import (rear_layout, knuckle, rear_connector, cable_axis, link_offsets,
                                   link, link_mark, hanger_mark, pulley, cage, rear_battery)
from parts.front_derailleur import front_position, front_mech, front_battery, front_connector, plate_mark, drive_mark
from details.shifter import controls, grips, lever

RING_OFFSETS = (50, 42)
GUIDE = REAR + Vector((13, -46, -64))
# Keep the clamp on the forward shoulder and the paddle clear of the drops.
SHIFTER_PIVOT = BARS+X*145-Z*14


def cassette_layout(option, inset=0):
    start, pitch = {
        'HG': (28.5, 3.55 if len(option['cogs']) == 11 else 3.45),
        'XDR': (27.2, 3.62),
        'N3W': (27.5, 3.48),
    }[option['driver']]
    selected = round((RING_OFFSETS[0]-start)/pitch)
    return [start-inset+j*pitch for j in range(len(option['cogs']))], selected


def cassette(g, p, teeth, driver='HG', phase=0):
    r = pitch_radius(teeth)
    hole = max(12.5 if teeth <= 11 else 16, r-9)
    g.gear(p, teeth, r, hole, 1.65, phase=phase)
    if r > 26:
        spokes, sweep, finish = {
            'HG': (5, .17, 'dark'), 'XDR': (8, -.10, 'steel'), 'N3W': (6, .20, 'alloy'),
        }[driver]
        for i in range(spokes):
            a = i*tau/spokes
            g.tube([p+radial(a)*15, p+radial(a+sweep*.7)*(r-13), p+radial(a+sweep)*(r-8)],
                   [(1.6,3.6),(1.4,2.8),(1.05,3.3)],finish,10)
    g.ring(p, Y, min(17.6,r-4), 12.5, 2.7, 'dark', 40, .21)
    if r > 35:
        for i in range(spokes):
            q = p+radial(tau*i/spokes+sweep)*(r-7.4)
            g.ring(q,Y,2.4,1.1,2.45,'alloy',16,.22)


def chain_path(wheels):
    # Consecutive wheels use a common tangent in the side view. The guide
    # bends the chain the opposite way, so its adjacent tangents cross the
    # line of centres. Interpolate the front/rear chainline along the straights.
    tangents = []
    for (a, n, direction), (b, m, next_direction) in zip(wheels, wheels[1:]+wheels[:1]):
        delta = b-a
        heading = atan2(delta.z,delta.x)
        normal = heading+acos((next_direction*pitch_radius(m)-direction*pitch_radius(n))
                              /Vector((delta.x,0,delta.z)).length)
        tangents.append((normal+(pi if direction > 0 else 0),
                         normal+(pi if next_direction > 0 else 0)))
    # On a toothed wheel pitch is the chord between pins. Measuring arc
    # length instead causes the rollers to drift off the teeth on small pulleys.
    spans = []
    for i,(center,teeth,direction) in enumerate(wheels):
        start = tangents[i-1][1]
        sweep = direction*((direction*(tangents[i][0]-start))%tau)
        radius = pitch_radius(teeth)
        ahead, count, _ = wheels[(i+1)%len(wheels)]
        a = center+radial(start+sweep)*radius
        b = ahead+radial(tangents[i][1])*pitch_radius(count)
        spans.append((start,sweep,abs(sweep)*teeth/tau,a,b,(b-a).length/12.7))

    length = sum(wrap+run for _,_,wrap,_,_,run in spans)
    links = 2*round(length/2)
    step = length/links
    points, phases = [], []
    offset = 0
    for (center,teeth,_),(start,sweep,wrap,a,b,run) in zip(wheels,spans):
        # Keep the first roller on each wrap centered in a tooth valley.
        phase = start+sweep*(len(points)*step-offset)/wrap
        phases.append(phase)
        while len(points)*step < offset+wrap:
            angle = start+sweep*(len(points)*step-offset)/wrap
            points.append(center+radial(angle)*pitch_radius(teeth))
        offset += wrap
        while len(points)<links and len(points)*step < offset+run:
            points.append(a.lerp(b,(len(points)*step-offset)/run))
        offset += run
    points.append(points[0])
    return points, phases


def chain_plate(g, a, b, flat, outside):
    along = (b-a).normalized()
    up = along.cross(Y).normalized()
    span = (b-a).length
    # The ends wrap the rollers. A flat outer edge distinguishes the AXS
    # plates while keeping the same pin centers and lateral chainline.
    # The middle of each straight land needs no extra vertex. Collinear
    # cap triangles here used to collapse during 16-bit export.
    shoulder = 3.1 if flat else 2.27
    half = [(-3.75,0),(-3.1,1.98),(-1.54,3.22),(.45,3.4),(2.42,2.88),
            (4.35,shoulder),(span-4.35,shoulder),(span-2.42,2.88),
            (span-.45,3.4),(span+1.54,3.22),(span+3.1,1.98),(span+3.75,0)]
    outline = half+[(x,-min(z,2.27) if 2.42<x<span-2.42 else -z)
                    for x,z in reversed(half[1:-1])]
    center = (a+b)*.5
    rim = [a+along*x+up*z for x,z in outline]
    g.loft([[center+(v-center)*scale+Y*y for v in rim]
            for y,scale in ((-.44,.986),(-.28,1),(.28,1),(.44,.986))],
           'alloy' if outside else 'dark')


def group_chain(option, inset=0):
    offsets, selected = cassette_layout(option,inset)
    _, _, guide, tension, pulleys = rear_layout(option, offsets[selected])
    outer = BB-Y*RING_OFFSETS[0]
    sprocket = REAR-Y*offsets[selected]
    wheels = [(outer,option['rings'][0],-1),(tension,pulleys[1],-1),
              (guide,pulleys[0],1),(sprocket,option['cogs'][selected],-1)]
    return chain_path(wheels)


def build(cat, option=BUILDS['groupset'][0], *, study=False, qr=False):
    inset = QR_INSET if qr else 0
    offsets, selected = cassette_layout(option,inset)
    upper, lower, guide, tension, pulleys = rear_layout(option, offsets[selected])
    # The lower pivot follows the guide pulley, the upper follows the hanger.
    # Keep SUB origins identical so swapping kits doesn't move the L2 carriers.
    upper += Y*inset
    outer, inner = [BB-Y*offset for offset in RING_OFFSETS]
    points, phases = group_chain(option,inset)

    g = part(cat, 'crankset', (0, -362, -38), BB)
    axle = spindle_radius(option)
    g.ring(BB,Y,axle,axle-3,120,'alloy',48)
    for side in (-1,1):
        crank(g, BB+Y*side*53, side, -ARM*side, option)
    # The passive spider leaves with the crankset. Its instrumented
    # counterpart uses the power meter's travel and the same bolt pattern.
    carrier = Shape(g.parent,'passive-spider')
    spider(carrier, BB-Y*46, option)
    finish_crank(carrier)['meter'] = 'passive'
    chainring(g, outer, option['rings'][0], option, True, phases[0])
    chainring(g, inner, option['rings'][1], option, False)
    arm_mark(finish_crank(g),BB-Y*53,option)

    g = part(cat, 'power-meter', (27, -483, 75), BB-Y*60)
    spider(g, BB-Y*46, option)
    radius = 41 if option['driver']=='XDR' else 34
    g.lathe(BB,Y,[(-55,16),(-55,radius-1),(-58,radius),(-61,radius-1),(-62,25),(-62,16)],
            'crank-gloss',64)
    g.ring(BB-Y*61,Y,radius-1,radius-2,.8,'crank-cut',64,.18)
    g.ring(BB-Y*62,Y,19,16,1,'crank-facet',48,.2)
    for i in range(8):
        q = BB+radial((i+.5)*tau/8)*22-Y*62
        g.bolt(q,Y,1.8,'alloy',-1)
    for z in (-2,2):
        q = BB-Y*62+X*28+Z*z
        g.rod(q,q-Y*1.2,1.1,'gold',10)
    g.rod(BB-Y*62-X*28,BB-Y*63-X*28,1.5,'crank-green',12)
    g.name = 'MESH_meter-spider'
    finish_crank(g)['meter'] = 'spider'
    g = Shape(g.parent)
    p = BB+Y*50.6-ARM*.41
    along = ARM-Y*18
    g.tube([p+along*t for t in (-.13,-.10,.08,.115)],
           [(2.4,6),(3.1,10),(3.1,10),(2.4,6)],'crank-black',16,ref=Y)
    g.ring(p-Y*3+along*.04,Y,8.5,7.6,1.2,'crank-dark-cut',28)
    g.rod(p-Y*3-along*.069,p-Y*3.5-along*.069,1,'crank-green',10)
    g.finish('MESH_meter-crank')['meter'] = 'crank'

    g = part(cat, 'cassette', (0, -310, 66), REAR-Y*45)
    for j,(offset,teeth) in enumerate(zip(offsets,option['cogs'])):
        cassette(g, REAR-Y*offset, teeth, option['driver'], phases[3] if j == selected else .18*j)
    if option['driver'] != 'XDR':
        g.ring(REAR-Y*(offsets[-1]+2.15), Y, 17.2, 10, 3, 'dark', 30)
    else:
        g.ring(REAR-Y*(offsets[-1]+1.4), Y, 13.7, 9, 3, 'dark', 30)
    g.finish()

    g = part(cat, 'chain', (0,-116,-210), (-208,-50,257))
    flattop = option['driver'] == 'XDR'
    for i,(p,q) in enumerate(zip(points,points[1:])):
        outside = i%2 == 1
        side = 2.45 if outside else 1.56
        for s in (-1,1):
            chain_plate(g,p+Y*s*side,q+Y*s*side,flattop and outside,outside)
        # Chamfer both ends of the pin and roller for close-up inspection.
        g.ring(p,Y,1.57,.67,6.1,'steel',12,.12)
        g.ring(p,Y,3.62,1.66,2.3,'dark',16,.18)
    g.finish()

    g = part(cat, 'front-derailleur', (123,-160,130), BB+Vector((-30,-48,123)),
             direction=(.36,-1,.22))
    g.overview = not study
    front = front_position(outer,option)
    front_mech(g,front,option)
    guide_plates = g.finish()
    plate_mark(guide_plates,front,option)
    drive_mark(guide_plates,front,option)

    g = part(cat, 'rear-derailleur', (-118,-215,-103), GUIDE, direction=(-.16,-1,.09))
    g.overview = not study
    knuckle(g,REAR+Y*inset,upper,option)
    for side,offset in zip((-1,1),link_offsets(option)):
        link(g,upper+offset,lower+offset,option,side)
    cage(g,guide,tension,lower,option)
    pulley(g,guide,pulleys[0],option,phases[2])
    pulley(g,tension,pulleys[1],option,phases[1])
    rear = g.finish()
    hanger_mark(rear,REAR+Y*inset,option)
    link_mark(rear,upper,lower,option)

    g = part(cat, 'shifter', (224,-45,64), SHIFTER_PIVOT-Y*BAR/2-X*21)
    positions = [(SHIFTER_PIVOT+Y*side*BAR/2,side) for side in (-1,1)]
    grips(g.parent,option,positions,cable_only=qr)
    for p,side in positions:
        lever(g,p,option,side)
        controls(g,p,option,side)
    g.finish()

    g = part(cat, 'di2-axs', (-155,44,135), TOP-SEAT*142)
    g.parent['shift'] = 'electronic'
    g.overview = not study
    battery_pack(g,option,front,upper,inset)
    g.finish()

    g = part(cat, 'shift-cable', (-73,92,136), (258,0,688))
    g.parent['shift'] = 'mechanical'
    shift_cables(g,front,upper,option,inset)
    g.finish()

    if option == BUILDS['groupset'][0] and not qr:
        from parts import brakes
        brakes.build(cat)


def battery_pack(g, option, front, upper, inset):
    brand = option['brand']
    if brand == 'Shimano':
        # Clear the open seat cluster on the Madone-inspired profile.
        p = BB+SEAT*223
        plug = p-SEAT*9
        g.rod(p,p+SEAT*133,8,'black',24)
        g.rod(p+SEAT*133,p+SEAT*144,7,'alloy',24)
        g.rod(plug+SEAT*3,p,6.8,'dark',28)
        g.ring(p+SEAT,SEAT,8.25,7.5,1.5,'dark',32)
        # Two derailleur leads and the spare socket share the three-port end cap.
        for point in (plug-Y*2.7,plug+Y*2.7,plug+Y.cross(SEAT)*4.5):
            g.ring(point+SEAT,SEAT,2.45,1.28,5,'black',24)
        leads = Shape(g.parent,'internal-di2')
        # One lead per derailleur. The front lead runs down the front of the
        # seat tube and leaves beside the front derailleur; the rear lead keeps
        # to the back wall and continues through the shell and chainstay, so
        # the two read as separate wires from the side.
        for side,end in ((-1,front_connector(front,option)),(1,rear_connector(upper,option))):
            p = plug+Y*side*2.7
            if side == -1:
                port = BB+SEAT*150+X*7
                route = [p,BB+SEAT*190+X*6,BB+SEAT*168+X*7,port]
                tail = [port,port+X*5-Y*4,end+Y*13,end]
            else:
                port = REAR+Vector((25,-72+inset,-7))
                route = [p,BB+SEAT*150-X*6,BB+SEAT*130-X*5,BB+Vector((-36,-28,3)),BB+Vector((-191,-50,27)),port]
                tail = [port,REAR+Vector((-2,-72+inset,-17)),end-X*8+Z*20,end-X*12+Z*7,end-X*5,end]
            leads.tube(curve(route,4),1.15,'dark',8)
            g.tube(curve(tail,4),1.15,'dark',9)
            g.rod(end,end+X*(6 if side == -1 else -4),2.4,'ink',10)
        # The cable-brake Di2 levers in these two series use a wired connection.
        if option.get('rim'):
            wire = Shape(g.parent,'internal-di2-levers')
            for side in (-1,1):
                wire.tube(curve([SHIFTER_PIVOT+Y*side*BAR/2,BARS+Y*side*180,
                           BARS+Y*side*28,STEM+Y*side*5,HEAD+Y*side*5,TOP-SEAT*65,plug]),
                          1.1,'dark',7)
            cable = wire.finish()
            cable['actuation'] = 'cable'
            cable['internal'] = True
        leads.finish()['internal'] = True
        return
    # SRAM batteries dock on raised rectangular rails. Campagnolo's rear
    # battery follows the motor case and has a visible magnetic charge port.
    rear_battery(g,upper,option)
    front_battery(g,front,option)


def shift_cables(g, front, upper, option, inset):
    axis = cable_axis(option)
    rear = rear_connector(upper,option)+axis*8.6
    front_end = front_connector(front,{**option,'shift':'mechanical'})-Y*2.1
    inside = Shape(g.parent,'internal-shift')
    rear_port = REAR+Vector((32,-72+inset,-10))
    front_port = BB+SEAT*92
    for side in (-1,1):
        along = Y*side
        end = [BB+Vector((-191,-50,27)),rear_port] if side<0 else [front_port]
        route = [SHIFTER_PIVOT+along*BAR/2,BARS+along*185,BARS+along*48,BARS+along*11,
                 STEM+along*7,HEAD+along*7,BB+Vector((409,side*7,458)),
                 BB+Vector((196,side*7,218)),BB+along*18,*end]
        inside.tube(curve(route,4),1.8,'dark',9)
    inside.finish()['internal'] = True
    g.tube(curve([front_port,front_end-X*7-Z*8,front_end],4),.85,'steel',8)
    g.tube(curve([rear_port,REAR+Vector((-5,-74+inset,-14)),rear-X*9+Z*20,
                  rear+axis*13+Z*5,rear+axis*8,rear],5),2.05,'dark',12)
    g.rod(rear+axis*4,rear-axis*.5,2.72,'alloy',12)
