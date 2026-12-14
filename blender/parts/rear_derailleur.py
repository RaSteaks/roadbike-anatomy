"""Rear-derailleur geometry shared by the bike and the shifting cutaway."""
from math import pi, tau
from config import HANGER_EYE, REAR
from lib.geom import X, Y, Z, Vector, curve, radial, thread
from lib.materials import FINISH
from parts.crankset import pitch_radius


# Coordinates are measured from the rear axle. Tension-pulley positions are
# tuned to whole pairs of 12.7 mm links on the selected mid-cassette sprocket.
LAYOUT = {
    'dura-ace': ((33,-67),(-43.29,-131),(-40,-73)),
    'ultegra': ((31,-66),(-21.40,-139),(-35,-80)),
    '105-di2': ((31,-67),(2.55,-151),(-34,-81)),
    '105': ((31,-67),(18.40,-153),(-33,-82)),
    'red': ((34,-64),(-13.23,-139),(-37,-75)),
    'force': ((32,-66),(-13.08,-145),(-36,-77)),
    'rival': ((31,-65),(-6.78,-141),(-28,-78)),
    'record': ((35,-65),(-15.33,-136),(-36,-77)),
    'chorus': ((31,-64),(-5.49,-139),(-33,-76)),
}

# Inclined pivot axes move the carrier both laterally and downwards on the
# larger cogs. Both ends of each rocker sit outside the chain's side plates.
PIN_AXIS = Vector((.91,0,-.415)).normalized()

FINISH.update({
    'rd-lacquer': ('222328',.56,.22),
    'rd-facet': ('42454b',.68,.26),
    'rd-slate': ('434958',.72,.22),
    'rd-chamfer': ('71778a',.75,.23),
    'rd-graphite': ('37373b',.49,.27),
    'rd-plate': ('191b20',.30,.31),
})


def rear_layout(option, chainline):
    (gx,gz),(tx,tz),(ux,uz) = LAYOUT[option['id']]
    upper = REAR+Vector((ux,-91,uz))
    guide = REAR+Vector((gx,-chainline,gz))
    tension = REAR+Vector((tx,-chainline,tz))
    lower = guide+Vector((-12,-21,-5))
    return upper,lower,guide,tension,option['pulleys']


def link_offsets(option):
    return {
        'Shimano': (Vector((0,-6,10)),Vector((-4,5,-7))),
        'SRAM': (Vector((0,-8,11)),Vector((-3,5,-7))),
        'Campagnolo': (Vector((0,-8,10)),Vector((-5,5,-8))),
    }[option['brand']]


def rear_connector(upper, option):
    if option['shift'] == 'electronic' and option['brand'] == 'Shimano':
        return upper+Vector((-36,-3,9))
    return upper+{
        'Shimano': Vector((-22,0,26)),
        'SRAM': Vector((-24,1,11)),
        'Campagnolo': Vector((-27,2,22)),
    }[option['brand']]


def _rim(outline, inset):
    # A constant bevel follows the two adjacent edges. Scaling around the
    # centroid would fold a long concave guide plate into its own opening.
    points = [Vector((x,0,z)) for x,z in outline]
    rim = [p.lerp(q,.2) for i,p in enumerate(points)
           for q in (points[i-1],points[(i+1)%len(points)])]
    direction = Y if sum(p.cross(rim[i-1]).y for i,p in enumerate(rim))>0 else -Y
    normals = [(p-rim[i-1]).cross(direction).normalized() for i,p in enumerate(rim)]
    return [(p,p+(normals[i]+normals[(i+1)%len(rim)]).normalized()*inset)
            for i,p in enumerate(rim)]


def _plate(g, center, outline, width, finish, bevel=.8):
    d = width/2
    b = min(width*.28,bevel)
    rim = _rim(outline,b*.86)
    g.loft([[center+v[j]+Y*y for v in rim]
            for y,j in ((-d,1),(b-d,0),(d-b,0),(d,1))],finish)


def _window(g, center, outer, inner, width, finish):
    d = width/2
    g.loft([[center+a-Y*(d-.42), center+b-Y*d, center+c-Y*d, center+e-Y*(d-.42),
             center+e+Y*(d-.42), center+c+Y*d, center+b+Y*d, center+a+Y*(d-.42)]
            for (a,b),(e,c) in zip(_rim(outer,.35),_rim(inner,-.35))],finish,loop=True)


def _bracket(g, axle, option):
    # The removable hanger belongs to the frame. Only the shank enters
    # its threaded eye, also when a different groupset replaces the mech.
    eye = axle+HANGER_EYE
    mount = eye-Y*9
    g.rod(eye+Y*3.8,eye-Y*9,4.7,'alloy',36)
    g.ring(eye-Y*4.6,Y,9,4.75,1.2,'steel',48)
    # AXS uses one hanger bolt. The short link on the other models exposes
    # both bolt heads outside the swept upper knuckle, even in side view.
    joint = mount
    if option['brand'] != 'SRAM':
        joint = mount-X*26-Z*5
        _window(g,mount-X*13-Z*2.5,
                [(-19,4),(-14,7),(2,6),(15,11),(21,4),(14,-7),(-1,-7),(-15,-11)],
                [(-5,2),(-4,3),(1,3),(5,4),(6,0),(4,-3),(-2,-3),(-6,-4)],6,'ink')
    for bolt in [mount] if mount==joint else [mount,joint]:
        g.ring(bolt-Y*4,Y,10.7,5.1,15.6,'ink',40,1.6)
        g.ring(bolt-Y*12,Y,8.35,5.2,1.4,'dark',40,.5)
        g.bolt(bolt-Y*12.3,Y,5.6,'alloy',-1)
    return joint


def _di2_base(g, axle, upper, model):
    # The two-bolt Shadow mount sits above the motor. The R8150 uses a
    # blue-grey cast shell and dark hardware, the R7150 a broader black cap.
    finish = 'rd-slate' if model=='ultegra' else 'rd-lacquer'
    # The hanger stays on the frame in L2. Only the bolt shank enters
    # its threaded eye. The short B-link sits on the outboard face.
    eye = axle+HANGER_EYE
    mount = eye-Y*9
    joint = mount-X*26-Z*9
    g.rod(eye+Y*3.8,eye-Y*6,4.7,'alloy',36)
    g.ring(eye-Y*4.6,Y,9,4.75,1.2,'steel',48)
    _window(g,mount,[(-35,-6),(-32,3),(-23,7),(-11,7),(1,10),(10,4),
                     (9,-6),(3,-10),(-11,-11),(-25,-18),(-34,-14)],
            [(-26,1),(-24,3),(-21,4),(-16,4),(-11,3),(-9,0),
             (-10,-3),(-12,-4),(-15,-3),(-20,-1),(-24,0)],7.4,'rd-lacquer')
    for p in (mount,joint):
        g.ring(p,Y,10.2,4.8,8.2,'rd-lacquer',48,1)
        g.ring(p-Y*4.1,Y,7.8,4.8,1.4,'rd-facet',48,.4)
        g.bolt(p-Y*4.1,Y,5.8,'black' if model=='ultegra' else 'alloy',-1)
    # Low, forward-curving neck and the stepped Di2 drive housing.
    _plate(g,joint+Y*5,[(-12,5),(-6,9),(5,7),(11,-6),(16,-13),(10,-23),
                         (-10,-29),(-21,-22),(-15,-13)],14,'rd-lacquer',2)
    path = curve([upper+Vector(v) for v in [(-38,1,8),(-35,1,9),(-29,1,10),
                 (-17,2,10),(-6,2,7),(3,3,3),(10,4,3)]],4)
    sizes = curve([(6,7,0),(11,11,0),(14,15,0),(15,17,0),
                   (14,18,0),(12,15,0),(7,12,0)],4)
    crown = 2.5 if model=='105-di2' else 0
    g.tube(path,[(r.x,r.y+crown) for r in sizes],finish,32,Y)
    cover = upper-Y*12.6
    if model!='dura-ace':
        _plate(g,cover,[(-34,14),(-25,27),(-10,28),(-2,21),(0,11),
                        (-7,1),(-23,-6),(-34,1)],6,finish,1.5)
        _plate(g,cover-Y*3,[(-34,12),(-29,18),(-22,6),(-14,-2),(-25,-5),(-34,1)],
               1.6,'rd-plate',.4)
    else:
        _plate(g,cover,[(-34,12),(-29,21),(-19,24),(-8,22),(-5,12),(-10,5),
                        (-24,4),(-31,6)],3.3,'rd-plate',1.1)
        _plate(g,cover-Y*1.65,[(-30,15),(-26,19),(-10,19),(-10,14),
                                (-15,12),(-26,12)],1.1,'rd-facet',.4)
        g.block(cover-X*12+Z*9-Y*2,(4.5,1.5,1.8),'blue',.55)
    g.ring(upper-X*36-Y*3+Z*9,X,4.6,1.7,6,'rubber',24)
    g.ring(upper-X*38.5-Y*3+Z*9,X,3.9,2.1,2.3,'rd-facet',32)
    # The paired stops face down and aft, below the charge cover.
    axis = (-X*.62-Y*.46-Z*.64).normalized()
    for dx in (-22,-14):
        q = upper+X*dx-Y*7-Z*3
        g.rod(q-axis*4,q+axis*6,4,'black',24)
        g.bolt(q+axis*6,axis,3,'steel')
    q = joint-X*11+Y*4
    g.rod(q-Z*15,q+Z*4,2.3,'alloy',18)
    g.bolt(q-Z*15,Z,3.9,'dark',-1)


def knuckle(g, axle, upper, option):
    if option['brand']=='Shimano' and option['shift']=='electronic':
        _di2_base(g,axle,upper,option['id'])
        return
    mount = _bracket(g,axle,option)
    brand = option['brand']
    electronic = option['shift']=='electronic'
    # The rounded pockets narrow towards the hanger. The rear face carries
    # the connector or cable stop, leaving the rocker pivots exposed.
    if brand == 'Shimano':
        # R7100 has a cable stop on the rear shoulder. Leave the space
        # below the stop open instead of fitting the Di2 motor housing.
        _plate(g,mount,[(4,8),(10,0),(6,-17),(12,-28),(4,-39),
                        (-5,-44),(-13,-32),(-14,-17),(-10,-3),(-6,6)],16,'rd-lacquer',2)
        g.tube([mount-Z*4,upper-X*9+Z*28,upper-X*22+Z*23],
               [(7,7),(8,6),(5,5)],'rd-plate',18,Y)
        _plate(g,upper,[(-14,8),(-10,19),(-5,26),(2,17),(7,6),(4,-8),(-7,-10)],
               19,'rd-graphite',1.7)
    elif brand == 'SRAM':
        finish = {'red':'steel','force':'dark','rival':'alloy'}[option['id']]
        _plate(g,mount-Y*3,[(7,4),(9,-2),(5,-8),(-9,-11),(-20,-18),(-28,-37),
                            (-23,-41),(-25,-49),(-42,-46),(-47,-40),(-36,-12),
                            (-25,-6),(-8,2)],19,finish,2.5)
        _plate(g,upper+Y*5,[(-23,21),(-12,28),(0,23),(8,11),(8,-6),(0,-14),
                            (-19,-9),(-24,0)],22,'ink',2)
        if electronic:
            _plate(g,upper+Y*4,[(-45,37),(-34,39),(-16,43),(-15,36),(-25,15),
                                (-28,0),(-42,1),(-50,9)],23,'carbon',2)
            _plate(g,upper-Y*10,[(-25,18),(-9,50),(15,57),(14,48),(0,41),
                                  (-11,17),(-8,11),(1,8),(-1,1),(-19,3)],
                   6,finish,1.4)
            # The motor body sits behind the forged cheek, above the cage.
            motor = upper+Vector((15,27,-4))
            _plate(g,motor,[(-21,11),(9,13),(21,6),(18,-12),
                            (11,-16),(-12,-13),(-21,-5)],15,'ink',1.8)
            g.rod(motor-X*14-Y*6,motor-X*14-Y*18,8.4,'dark',20)
            for x,z in ((-12,6),(11,5),(9,-11),(-11,-9)):
                g.bolt(motor+Vector((x,-7.6,z)),Y,2,'dark',-1)
            g.rod(mount-X*10-Y*10,mount-X*10-Y*23,4.4,finish,16)
            for z in (-8,0):
                v = upper+Vector((-11,-11,z))
                g.rod(v-X*7,v+X*6,1.9,'dark',14)
                g.bolt(v-X*7,X,3,'steel',-1)
            g.block(upper+Vector((-9,-11,0)),(5,9,23),finish,1.5)
        else:
            _plate(g,upper-Y*7,[(-23,5),(-21,19),(-9,31),(-5,40),(7,52),
                                (11,44),(4,35),(-3,19),(4,8),(0,3)],8,'steel',2)
    else:
        _plate(g,mount-Y*3,[(6,10),(12,6),(14,-2),(8,-11),(-3,-14),(-15,-20),
                             (-25,-31),(-21,-40),(-29,-46),(-39,-41),(-44,-29),
                             (-40,-17),(-31,-8),(-15,-1)],19,'carbon',3)
        _plate(g,upper+Y*4,[(-29,23),(-19,38),(-6,44),(5,38),(10,21),
                              (10,6),(1,-9),(-11,-13),(-24,-4),(-31,10)],23,'ink',3)
        _plate(g,upper-Y*8,[(-30,19),(-23,32),(-9,42),(-1,40),(-4,32),(-18,22),
                             (-23,14)],5,'dark',1)
        if electronic:
            _plate(g,upper+Y*5,[(-18,0),(9,4),(26,7),(34,-2),(18,-14),(-4,-18),
                                  (-16,-12)],22,'dark',2)
    if not electronic:
        _cable_stop(g,upper,option)
    for offset in link_offsets(option):
        pin = upper+offset
        g.rod(pin-PIN_AXIS*8,pin+PIN_AXIS*5,4.65,'dark',20)


def cable_axis(option):
    # Use the same axis for the barrel and the last run of cable housing.
    if option['id']=='105':
        return (-X*.28+Z).normalized()
    return (-X+Z*(.45 if option['brand']=='Campagnolo' else .11)).normalized()


def _cable_stop(g, upper, option):
    p = rear_connector(upper,option)
    angle = cable_axis(option)
    support = p-angle*10-Z*3
    g.rod(support,p,5.2,'alloy',14)
    g.rod(p-angle*2,p+angle*7,4.55,'ink',10)
    for i in range(5):
        q = p+angle*(.5+i)
        g.rod(q,q+angle*.5,4.73,'dark',12)
    g.rod(p+angle*6.8,p+angle*9,3,'alloy',12)
    g.rod(p+angle*8.7,p+angle*12,1,'steel',8)
    q = upper+Vector((8,-7,-2))
    g.tube(curve([p-angle*6,p+X*5-Z*8,q],4),.85,'steel',8)
    g.rod(q+Y*8,q-Y*5,4.9,'dark',16)
    g.bolt(q-Y*5,Y,4.8,'steel',-1)


def rear_battery(g, upper, option):
    if option['brand'] == 'SRAM':
        p = upper+Vector((-26,3,32))
        shape = [(-27,5),(-24,12),(-13,15),(-1,13),(6,8),(1,-4),
                 (-5,-18),(-11,-24),(-27,-21),(-32,-17)]
        _plate(g,p,shape,25,'ink',2)
        _plate(g,p-Y*12.4,[(-26,3),(-21,11),(-13,12),(-4,10),(1,6),
                            (-4,-7),(-8,-17),(-16,-20),(-27,-17),(-28,-11)],
               2.5,'carbon',.65)
        _plate(g,p+Vector((-1,0,11)),[(-13,2),(-3,5),(5,4),(7,-1),
               (1,-4),(-9,-3)],26,'dark',1.5)
        g.block(p-X*8-Y*12+Z*13,(7,1.8,2.2),'red',.4)
    elif option['brand'] == 'Campagnolo':
        p = upper+Vector((4,-1,-14))
        _plate(g,p,[(-18,9),(-6,11),(12,8),(32,3),(39,-4),(34,-13),
                    (19,-17),(1,-13),(-13,-9),(-21,-3)],22,'ink',1.75)
        _plate(g,p-Y*10.8,[(-14,6),(-3,8),(24,4),(35,-2),(33,-8),(17,-13),
               (1,-10),(-12,-6),(-16,1)],2.3,'carbon',.65)
        g.block(p+Vector((20,-12,-6)),(16,2.4,4.9),'dark',.8)
        for j in range(7):
            q = p+Vector((j*4,11,-2-j*.6))
            g.rod(q-X*3+Z*4,q+X*3-Z*4,.62,'dark',8)
        for i in (-1,1):
            g.rod(p+Vector((20+i*2.25,-13,-6)),p+Vector((20+i*2.25,-14,-6)),1.0,'gold',12)


def link(g, a, b, option, side):
    brand = option['brand']
    model = option['id']
    dura = model=='dura-ace'
    # The top edge is raised over the pin line. A flatter lower rocker
    # makes the opening between the two moving parts visible from the side.
    finish = 'dark'
    if dura and side > 0:
        stations = [(-.09,0,2),(-.03,0,5.3),(.08,1,5.4),(.35,3,4.2),
                    (.75,3.2,4.1),(.96,.5,5.6),(1.05,0,4.8),(1.10,0,2)]
        finish = 'rd-plate'
    elif dura:
        stations = [(-.07,0,4),(-.01,1,8),(.08,3,10),(.22,5,11),
                    (.58,5.6,11),(.88,4.5,10),(.98,2,9),(1.04,0,5)]
        finish = 'rd-lacquer'
    elif side > 0 and brand=='Shimano':
        stations = [(-.08,0,2),(.04,0,4.7),(.34,2,3.6),(.73,1,3.9),(.99,0,5),(1.08,0,2)]
        finish = 'rd-plate'
    elif side > 0:
        stations = [(-.08,0,3),(.01,0,6.4),(.24,1,5.9),(.74,-1,5.6),
                    (.97,0,6.5),(1.09,0,2.3)]
    elif brand == 'Shimano':
        # Broad arched outer rocker with a swept lower lip and recessed
        # pivots. The 105 face is taller and steeper towards the upper pin.
        stations = [(-.09,-2,3),(-.03,-1,7),(.08,1,9),(.21,3,11),
                    (.50,4,11),(.78,3,10),(.96,1,9),(1.05,-2,4)]
        finish = 'rd-slate'
        if model!='ultegra':
            stations = [(-.07,-2,4),(.02,1,8),(.10,3,10),(.28,6,12),
                        (.53,7,12),(.81,5,11),(.98,2,10),(1.06,-1,5)]
            finish = 'rd-graphite'
    elif option['id']=='rival':
        stations = [(-.1,2,4),(0,3,8),(.21,7,10),(.52,7,11),
                    (.8,6,12),(1,3,10),(1.1,0,5)]
        finish = 'black'
    elif model=='red':
        # The machined silver beam and the black upper rail leave a
        # through-window. Both pieces rotate together around the link pins.
        stations = [(-.1,0,3),(0,0,5),(.18,2,4),(.45,3,3.6),
                    (.69,3,3.6),(.89,1,4),(1,0,5),(1.09,0,2)]
        finish = 'steel'
        g.tube([a.lerp(b,t)+Z*h+Y*2 for t,h in
                ((.03,3),(.18,16),(.37,18),(.69,16),(.86,12),(.98,2))],
               [(5,4),(5,3.4),(4,2.6),(4,3),(5,4),(6,5)],'rd-plate',14,Y)
    elif model=='force':
        stations = [(-.08,0,3),(0,2,7),(.17,6,9),(.41,7,10),
                    (.70,7,11),(.9,4,12),(1,1,9),(1.07,0,4)]
        finish = 'rd-graphite'
    else:
        stations = [(-.12,0,3),(-.04,2,6),(.13,7,12),(.34,8,12),
                    (.68,3,11),(.84,2,12),(1,-1,9),(1.1,0,3)]
        finish = 'carbon' if option['id']=='record' else 'black'
    section = [(-1,-.56),(-.84,-.91),(-.57,-1),(.58,-1),(.86,-.92),
               (1,-.46),(1,.74),(.72,1),(-.74,1),(-1,.6)]
    g.loft([[a.lerp(b,t)+Z*(z+edge*w)+Y*(face*6) for edge,face in section]
            for t,z,w in stations],finish)
    if brand=='Shimano':
        # The outward cheek has a rolled shoulder and no exposed row of
        # hex screws. Its two end caps follow the inclined linkage pins.
        if side < 0:
            lip = ((.18,-5.85),(.35,-6.25),(.79,-6.18),(.92,-5.25))
            if not dura:
                lip = ((-.94,-4.8),(-.87,-6.1),(-.72,-6.85),(-.44,-6.12),(-.32,-5.8))
            g.loft([[a.lerp(b,t)+Z*(z+w*h)+Y*y for h,y in lip] for t,z,w in stations[1:-1]],
                   'rd-chamfer' if model=='ultegra' else 'rd-facet')
        for q in (a,b):
            g.rod(q-PIN_AXIS*6,q+PIN_AXIS*6,4.25,'rd-plate',28)
            g.rod(q-PIN_AXIS*6.3,q+PIN_AXIS*6.3,3.05,'rd-facet',24)
        return
    if side < 0 and model!='red':
        # Stepped highlight on the outside cheek follows the rising ridge.
        surface = [a.lerp(b,t)+Z*z-Y*6 for t,z,_ in stations[2:-1]]
        g.loft([[p+Z*(h*edge+1.7)+Y*(face*.65) for edge,face in section]
                for p,h in zip(surface,(.45,2.8,3,1.6,.45))],
               'rd-chamfer' if model=='force' else 'rd-facet')
        if option['shift']=='mechanical' and brand!='Campagnolo':
            for height in (-3,5):
                p = a.lerp(b,.72)-Y*6+Z*(height+5)
                g.ring(p,Y,3.9,2.4,2.3,'ink',18)
                g.bolt(p-Y*1.3,Y,2.8,'steel',-1)
    for q in (a,b):
        g.rod(q-PIN_AXIS*7,q+PIN_AXIS*7,3.7,'alloy',20)
        g.ring(q-Y*5.6,Y,5.75,3.35,2.5,'ink',28,.7)
        g.bolt(q-Y*7,Y,3.6,'steel' if model=='rival' else 'black',-1)


def link_mark(mesh, upper, lower, option):
    # Lettering on RED sits on the fixed hanger, outside the moving beam.
    model = option['id']
    if model=='red':
        return
    label, width, rise = {
        'dura-ace': ('DURA-ACE',30,3.3), 'ultegra': ('ULTEGRA',30,2.8),
        '105-di2': ('105',23,6), '105': ('105',22,6), 'rival': ('RIVAL',18,8),
        'force': ('FORCE',22,5), 'record': ('SUPER RECORD',34,6), 'chorus': ('CHORUS',26,6),
    }[model]
    from parts.lettering import project
    # Project onto the link's own mesh in L3 so the printed face follows
    # the rocker throughout the shift, including its exploded pose.
    offset = link_offsets(option)[0]+Z*rise
    height = 5.4 if model in ('105','105-di2') else 3.2
    project(mesh,[upper+offset,lower+offset],label,'Arial Bold Italic',
            width,height,.45,.24,'steel','rd-mark',drive_only=True)


def _shadow_carrier(g, guide, lower, model):
    # The plate pivot is offset from the upper pulley. The hollow spring
    # seat is outboard of the chain and travels with both link ends.
    pivot = guide-X*5-Z*3
    g.ring(pivot-Y*14.8,Y,18.8,12.6,14.6,'rd-lacquer',64,1.7)
    g.ring(pivot-Y*14,Y,7.8,4.2,13,'dark',48,.75)
    g.tube(thread(pivot-Y*20,Y,10.1,11,5,36),.94,'alloy',8)
    g.ring(pivot-Y*8,Y,13.1,7.75,1.45,'rubber',56,.3)
    g.ring(pivot-Y*22,Y,15,5.5,2.8,'rd-plate',56,.65)
    g.bolt(pivot-Y*23,Y,5.9,'dark',-1)
    if model!='dura-ace':
        # A slim angled cheek leaves the top of the guide pulley visible.
        finish = 'rd-slate' if model=='ultegra' else 'rd-graphite'
        _plate(g,lower-Y*3,[(-9,15),(-2,19),(11,16),(23,10),(27,1),
                             (23,-8),(12,-13),(2,-14),(-6,-9)],9,finish,1.9)
        _plate(g,lower-Y*7,[(-6,4),(5,6),(20,3),(25,0),(20,-6),(6,-10),(-4,-7)],
               3,'rd-plate',1)
        return
    # The upper lip wraps over the spring seat towards the guide wheel.
    g.lathe(pivot,Y,[(-20,16),(-21,20),(-19,23.8),(-15,26),(-12,26),
                      (-9,23),(-8,19),(-9,16)],'rd-lacquer',54,pi*.86,-.31)
    p = lower-Y*3
    _plate(g,p,[(-9,14),(1,23),(12,25),(23,19),(32,6),(31,-6),
                (25,-16),(15,-19),(6,-15),(-2,-9),(-10,-8)],8,'rd-lacquer',1.9)
    g.loft([[p+Vector((x,y,z+dz)) for y,dz in
             [(-3,0),(-4.5,.5),(-5.2,2),(-4.1,h),(-3.1,h)]]
            for x,z,h in [(-3,6,4),(3,5,13),(10,4,13),(21,2,9),(28,-1,3)]],'rd-facet')
    g.rod(p+X*7+Z*23,p+X*7+Z*25.6,2.75,'black',20)


def cage(g, guide, tension, lower, option):
    arm = tension-guide
    forward = arm.cross(Y).normalized()
    family = option['brand']
    # Stem stations follow the pulley axis. The heel is drawn in side view
    # so its lower opening follows the return strand, even on a short cage.
    if option['id']=='dura-ace':
        # Describe the two edges in pulley coordinates so the lower
        # cutout and spindle stay centred on the chain's tension wheel.
        stem = [(-5,-.12),(10,-.12),(19,.01),(20,.14),(15,.29),(5,.48),
                (-5,.73),(-4,.90),(4,1.02),(-8,1.06),(-17,.87),(-14,.68),
                (-6,.48),(2,.28),(4,.17),(-8,.06)]
        heel = [(-41,2),(-30,12),(-14,17),(6,19),(12,12),(9,3),
                (5,-20),(0,-25),(-11,-23),(-38,-8)]
        opening = [(-32,0),(-24,6),(-14,10),(1,13),(5,10),(1,7),
                   (-4,-13),(-7,-16),(-13,-14),(-30,-5)]
    elif family == 'Shimano':
        # The two triangular windows are defined in cage coordinates.
        # This keeps the return strand visible at all three cage inclinations.
        stem = [(-5,-.13),(13,-.12),(21,.03),(21,.17),(14,.33),(4,.55),
                (1,.79),(6,1.02),(-7,1.05),(-13,.82),(-10,.58),
                (-3,.35),(1,.21),(-3,.12),(-12,.02)]
        heel = [(-34,-11),(-28,-19),(-12,-22),(6,-15),(16,0),(17,19),
                (9,22),(-10,17),(-30,10)]
        opening = [(-25,-8),(-22,-12),(-12,-15),(0,-10),(9,0),(10,12),
                   (6,14),(-8,11),(-23,6)]
        if option['id']=='105':
            # Mechanical R7100 has a cut-through upper stay as well.
            stem = [(-6,-.1),(14,-.09),(22,.05),(22,.2),(16,.35),(5,.56),
                    (0,.8),(6,1.03),(-6,1.06),(-11,.84),(-7,.57),
                    (1,.34),(5,.19),(0,.11),(-9,.04)]
    elif family == 'SRAM':
        stem = [(0,-.16),(14,-.15),(23,.03),(23,.21),(15,.39),(8,.57),
                (6,.83),(3,1.04),(-11,1),(-13,.8),(-7,.51),(4,.26),(3,.09),(-6,.04)]
        heel = [(-42,12),(-36,16),(-12,10),(11,9),(17,-4),(0,-31),(-20,-24),(-41,6)]
        opening = [(-31,5),(-29,7),(-12,4),(5,3),(8,-3),(-2,-22),(-16,-18),(-30,2)]
        if option['id']=='force':
            heel = [(-35,6),(-26,10),(-12,8),(8,10),(15,-2),(0,-24),(-14,-22),(-34,-1)]
            opening = [(-25,2),(-21,5),(-11,3),(3,4),(7,-2),(-2,-16),(-12,-15),(-23,-3)]
        if option['id']=='rival':
            stem = [(0,-.1),(16,-.06),(11,.26),(16,.55),(11,.8),(7,1.04),
                    (-9,1.04),(-11,.89),(1,.57),(-3,.29),(-12,.11)]
            heel = [(-29,12),(-17,8),(4,7),(10,-4),(1,-22),(-16,-23),(-24,-11),(-29,6)]
            opening = [(-20,2),(-14,2),(-4,1),(3,-4),(-3,-16),(-13,-16),(-18,-10),(-20,0)]
    else:
        stem = [(20,.08),(28,.02),(31,.21),(27,.42),(15,.58),(3,.79),(5,.97),
                (-7,1.06),(-16,.91),(-12,.75),(0,.56),(11,.39),(18,.23)]
        heel = [(-31,8),(-19,11),(-5,8),(13,-1),(8,-11),(-7,-26),(-22,-19),(-32,-6)]
        opening = [(-24,3),(-17,4),(-6,2),(4,-3),(0,-10),(-8,-18),(-18,-13),(-24,-5)]
    for side in (-1,1):
        p = guide+Y*side*5.65
        finish = 'carbon' if option['id'] in ('dura-ace','red','force','record') and side<0 else 'ink'
        if side == -1:
            if option['id']=='dura-ace':
                finish = 'rd-plate'
            outline = [forward*u+arm*t for u,t in stem]
            if option['id']=='105':
                slot = [(8,.08),(12,.07),(16,.12),(16,.19),(13,.26),(10,.31),
                        (7,.33),(6,.32),(6,.30),(7,.27),(8,.23),(9,.19),(9,.15),(8,.12),(7,.10)]
                cut = [forward*u+arm*t for u,t in slot]
                _window(g,p,[(v.x,v.z) for v in outline],[(v.x,v.z) for v in cut],2.85,finish)
            elif family=='Campagnolo':
                # The mechanical cage has a second tapered cutout, while
                # the WRL cage has a wide carbon web under the battery.
                low = .72 if option['id']=='chorus' else .59
                slot = [(23,.17),(25,.16),(26,.23),(23,.38),(11,.55),(1,low),
                        (-3,low+.04),(-5,low+.04),(-6,low+.02),(-4,low-.03),
                        (5,.52),(16,.38),(22,.23)]
                cut = [forward*u+arm*t for u,t in slot]
                _window(g,p,[(v.x,v.z) for v in outline],[(v.x,v.z) for v in cut],2.85,finish)
            else:
                _plate(g,p,[(v.x,v.z) for v in outline],2.85,finish,.55)
            if family=='Shimano' and option['id']!='dura-ace':
                down = arm.normalized()
                heel,opening = [[(v.x,v.z) for v in (forward*u+down*t for u,t in profile)]
                                for profile in (heel,opening)]
                g.tube([tension-Y*5.65-forward*30,tension-Y*5.65,tension-Y*5.65+forward*13+down*9],
                       [(1.3,3),(1.45,6.4),(1.35,3.6)],finish,14,Y)
            _window(g,tension-Y*5.65,heel,opening,2.85,finish)
            if family=='SRAM' and option['shift']=='electronic':
                rib = [p+forward*u+arm*t-Y*1.4 for u,t in
                       ((12,.07),(17,.20),(11,.38),(3,.55),(-1,.70),(-5,.82))]
                g.tube(rib,(.4,.85),'alloy' if option['id']=='red' else 'dark',8)
            if family=='Campagnolo':
                g.ring(p,Y,29.4,22.2,3.2,finish,32,.6,span=pi*1.06,angle=-1.14)
                for a in (-1.02,-.4,.22,.84,1.46,2.03):
                    g.tube([p+radial(a-.12)*7,p+radial(a)*23],
                           [(1.55,2.5),(1.5,2.0)],finish,8)
        else:
            thin = [(-10,-.09),(10,-.09),(12,.16),(13,.31),(17,.46),
                    (11,.64),(8,.82),(9,1.09),(-10,1.09),(-14,.82),
                    (-9,.64),(-1,.46),(-2,.31),(-7,.16)]
            slot = [(1,.19),(5,.19),(6,.23),(7,.31),(10,.46),
                    (5,.64),(1,.74),(-1,.79),(-5,.79),(-7,.74),
                    (-3,.64),(4,.46),(2,.31),(0,.23)]
            outer = [forward*u+arm*t for u,t in thin]
            inner = [forward*u+arm*t for u,t in slot]
            _window(g,p,[(v.x,v.z) for v in outer],[(v.x,v.z) for v in inner],2.5,'dark')
        for q,r in ((guide,10.1),(tension,8.2)):
            g.ring(q+Y*side*6.3,Y,r,3.4,2.7,'ink',36,1)
            spacer = 'dark'
            if option['id']=='record' and side>0:
                spacer = 'red'
            g.ring(q+Y*side*7.65,Y,r-2.2,4.2,.75,spacer,36,.25)
            g.bolt(q+Y*side*8,Y,4.15,'steel' if option['id']=='rival' else 'alloy',side)
    # The Shadow outer plate sweeps away from the inner one at mid-span.
    # Bridge their overlapping edges before the return strand crosses.
    if family=='Shimano':
        q = guide.lerp(tension,.32)
        g.tube([q+forward*1.6-Y*5.7,q+forward*.45+Y*5.7],
               (3.2,1.55),'rd-plate',16,arm.normalized())
    else:
        q = guide.lerp(tension,.46)+forward*13
        g.block(q,(5.2,12,4.2),'dark',1.15)
    for q in (guide,tension):
        g.rod(q-Y*6.5,q+Y*6.5,3.1,'steel',20)
        for side in (-1,1):
            g.ring(q+Y*side*3.6,Y,5.45,3.1,2.3,'ink',24)
    # The moving knuckle belongs on the outboard side. The inner plate is
    # kept thin so that the guide clears the next sprocket during a shift.
    hub = guide-Y*15
    if family=='Shimano':
        _shadow_carrier(g,guide,lower,option['id'])
    elif family=='Campagnolo':
        _window(g,hub-X*10,[(-21,6),(-14,17),(3,16),(17,3),(15,-10),
                             (6,-15),(-8,-14),(-19,-5)],
                [(-10,4),(-6,8),(0,6),(7,0),(6,-4),(1,-6),(-6,-4),(-11,0)],16,'carbon')
        _plate(g,hub-Y*7,[(-23,12),(-8,18),(4,9),(8,-6),(-6,-12),(-19,-6)],8,'dark',1)
    else:
        _plate(g,hub,[(-29,-9),(-26,10),(-17,22),(3,23),(20,12),(23,-2),
                      (18,-16),(7,-22),(-12,-19),(-21,-16)],18,'ink',2.6)
        _plate(g,hub-Y*9,[(-18,12),(-11,19),(5,18),(18,9),(19,-3),(11,-15),
                            (6,-16),(-6,-10),(-12,-1)],4.3,'carbon',1)
        if family=='SRAM' and option['shift']=='electronic':
            g.ring(hub-Y*11,Y,15.5,11,2.3,'dark',44,1,span=pi*1.65,angle=.11)
            g.bolt(hub-Y*13,Y,4.2,'dark',-1)
            g.block(hub+Vector((15,-11,6)),(3.7,2,1.6),'crank-green',.5)
            g.tube([hub+Vector((x,-10,z)) for x,z in ((-7,18),(7,18),(18,11),(21,1),(20,-9))],
                   (2.2,3.4),'rd-plate',16,Y)
    for offset in link_offsets(option):
        p = lower+offset
        g.rod(p-PIN_AXIS*5,p+PIN_AXIS*9,4.6,'dark',18)


def pulley(g, p, n, option, phase=0):
    r = pitch_radius(n)
    polished = option['id']=='red' and n==14
    # Resolve the tip and root separately, with a modest chamfer for the
    # molded tooth cheeks and a narrower tooth belt than the support shell.
    d = 1.05 if option['id'] in ('red','force') else .98
    rows = []
    for i in range(n):
        for f,h in ((0,-3.68),(.15,-3.42),(.27,-2.13),(.42,1.85),
                    (.50,2.58),(.58,1.85),(.73,-2.13),(.85,-3.42)):
            ray = radial(phase+(i+f)*tau/n)
            rows.append([p+ray*s+Y*y for s,y in ((r-6.5,-d),(r+h-.62,-d),
                         (r+h,-d*.55),(r+h,d*.55),(r+h-.62,d),(r-6.5,d))])
    g.loft(rows,'rubber' if option['id']=='rival' else 'ink',loop=True)
    count = 5 if polished or option['brand']=='Shimano' else 8 if option['brand']=='Campagnolo' else 6
    body = 'alloy' if polished else 'carbon'
    for i in range(count):
        a = i*tau/count+.14
        if polished:
            # RED's metal pulley spider has swept, milled blades.
            _plate(g,p,[(ray.x,ray.z) for ray in
                       (radial(a-.34)*6,radial(a-.17)*(r-6),radial(a+.36)*(r-5.8),
                        radial(a+.06)*(r-10),radial(a+.22)*8)],2.35,'steel',.4)
        else:
            v = p+radial(a)*6.6
            w = p+radial(a+.17)*(r-7.3)
            q = p+radial(a+.22)*(r-5.9)
            g.tube([v,w,q],[(1.5,2.65),(1.35,2),(1.36,2.7)],body,10)
    g.ring(p,Y,8.35,3.15,4.4,body,36,1)
    g.ring(p,Y,6.25,3.1,4.8,'alloy',36,.7)
    for side in (-1,1):
        g.ring(p+Y*side*2.31,Y,4.8,3.1,.85,'dark',28,.15)
        g.ring(p+Y*side*2.23,Y,7.3,6.1,.46,'rubber',36,.1)
