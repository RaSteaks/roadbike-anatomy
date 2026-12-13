"""Rear-derailleur geometry shared by the bike and the shifting cutaway."""
from math import pi, tau
from config import REAR
from lib.geom import X, Y, Z, Vector, curve, radial
from parts.crankset import pitch_radius


# Coordinates are measured from the rear axle. Tension-pulley positions are
# tuned to whole pairs of 12.7 mm links on the selected mid-cassette sprocket.
LAYOUT = {
    'dura-ace': ((33,-67),(-43.29,-131),(-34,-79),(11,11)),
    'ultegra': ((31,-66),(-21.40,-139),(-35,-80),(11,11)),
    '105-di2': ((31,-67),(2.55,-151),(-34,-81),(11,11)),
    '105': ((31,-67),(18.40,-153),(-33,-82),(11,11)),
    'red': ((34,-64),(-13.23,-139),(-37,-75),(12,14)),
    'force': ((32,-66),(-20.65,-145),(-36,-77),(12,14)),
    'rival': ((31,-65),(-6.78,-141),(-28,-78),(11,11)),
    'record': ((35,-65),(-15.33,-136),(-36,-77),(12,12)),
    'chorus': ((31,-64),(-5.49,-139),(-33,-76),(12,12)),
}

# Inclined pivot axes move the carrier both laterally and downwards on the
# larger cogs. Both ends of each rocker sit outside the chain's side plates.
PIN_AXIS = Vector((.91,0,-.415)).normalized()


def rear_layout(option, chainline):
    (gx,gz),(tx,tz),(ux,uz),teeth = LAYOUT[option['id']]
    upper = REAR+Vector((ux,-91,uz))
    guide = REAR+Vector((gx,-chainline,gz))
    tension = REAR+Vector((tx,-chainline,tz))
    lower = guide+Vector((-12,-21,-5))
    return upper,lower,guide,tension,teeth


def link_offsets(option):
    return {
        'Shimano': (Vector((0,-6,10)),Vector((-4,5,-7))),
        'SRAM': (Vector((0,-8,11)),Vector((-3,5,-7))),
        'Campagnolo': (Vector((0,-8,10)),Vector((-5,5,-8))),
    }[option['brand']]


def rear_connector(upper, option):
    if option['shift'] == 'electronic' and option['brand'] == 'Shimano':
        return upper+Vector((-32,-5,22))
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
    p = axle-Y*77.2
    g.ring(p,Y,11.3,6.35,3.0,'alloy',36,1)
    _plate(g,p,[(-9,4),(5,-4),(2,-15),(-6,-27),(-15,-30),
                (-24,-24),(-23,-15),(-14,-7)],4.3,'dark',1.1)
    mount = p-X*13-Z*22
    # AXS uses one hanger bolt. The short link on the other models exposes
    # both bolt heads outside the swept upper knuckle, even in side view.
    joint = mount
    if option['brand'] != 'SRAM':
        joint = mount-X*26-Z*5
        _window(g,mount-X*13-Z*2.5,
                [(-19,4),(-14,7),(2,6),(15,11),(21,4),(14,-7),(-1,-7),(-15,-11)],
                [(-5,2),(-4,3),(1,3),(5,4),(6,0),(4,-3),(-2,-3),(-6,-4)],6,'ink')
    for bolt in [mount] if mount==joint else [mount,joint]:
        g.ring(bolt-Y*6,Y,10.7,5.1,16,'ink',40,1.6)
        g.ring(bolt-Y*14,Y,8.35,5.2,1.4,'dark',40,.5)
        g.bolt(bolt-Y*14.3,Y,5.6,'alloy',-1)
    return joint


def knuckle(g, axle, upper, option):
    mount = _bracket(g,axle,option)
    brand = option['brand']
    electronic = option['shift']=='electronic'
    # The rounded pockets narrow towards the hanger. The rear face carries
    # the connector or cable stop, leaving the rocker pivots exposed.
    if brand == 'Shimano':
        _plate(g,mount-Y*3,[(4,7),(10,0),(8,-12),(13,-21),(11,-32),(-4,-41),
                           (-18,-37),(-18,-25),(-12,-15),(-10,-2),(-6,6)],17,'ink',2.6)
        body = [(-29,13),(-24,23),(-13,29),(1,27),(9,17),(7,4),(1,-7),(-7,-11),
                (-21,-9),(-30,-1)]
        _plate(g,upper+Y*3,body,28,'ink',3)
        _plate(g,upper-Y*10,[(-26,13),(-21,21),(-10,24),(-2,19),(1,11),(-5,1),
                             (-13,-5),(-24,0)],4,'black' if electronic else 'dark',1)
        _plate(g,upper-Y*12,[(-24,18),(-17,23),(-10,23),(-7,19),(-19,19),(-24,16)],
               2,'alloy' if option['id']=='dura-ace' else 'carbon',.4)
        if electronic:
            p = rear_connector(upper,option)
            g.block(p+X*5,(10,10,13),'black',2,X)
            g.block(p+X*5-Y*5,(4.8,2,1.8),'blue',.5)
        for i in (-1,1):
            v = upper+Vector((-9,-13,6+i*3.4))
            g.ring(v,Y,3,1.8,4,'ink',16)
            g.bolt(v-Y*2,Y,2.25,'steel',-1)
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


def _cable_stop(g, upper, option):
    p = rear_connector(upper,option)
    angle = (-X+Z*(.25 if option['brand']=='Campagnolo' else .11)).normalized()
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
    # The top edge is raised over the pin line. A flatter lower rocker
    # makes the opening between the two moving parts visible from the side.
    finish = 'dark'
    if side > 0:
        stations = [(-.08,0,3),(.01,0,6.4),(.24,1,5.9),(.74,-1,5.6),
                    (.97,0,6.5),(1.09,0,2.3)]
    elif brand == 'Shimano':
        stations = [(-.1,0,3),(-.02,0,7),(.12,4,10),(.35,8,12),
                    (.78,7,12),(1,3,9),(1.1,1,3)]
        finish = 'black' if option['id']=='dura-ace' else 'dark'
    elif option['id']=='rival':
        stations = [(-.1,2,4),(0,3,8),(.21,7,10),(.52,7,11),
                    (.8,6,12),(1,3,10),(1.1,0,5)]
        finish = 'black'
    elif brand == 'SRAM':
        stations = [(-.1,0,3),(0,0,6),(.18,4,6.5),(.45,6,7.2),
                    (.69,6,7),(.89,2,6),(1,0,6.6),(1.09,0,2)]
        finish = 'steel' if option['id']=='red' else 'carbon'
    else:
        stations = [(-.12,0,3),(-.04,2,6),(.13,7,12),(.34,8,12),
                    (.68,3,11),(.84,2,12),(1,-1,9),(1.1,0,3)]
        finish = 'carbon' if option['id']=='record' else 'black'
    section = [(-1,-.56),(-.84,-.91),(-.57,-1),(.58,-1),(.86,-.92),
               (1,-.46),(1,.74),(.72,1),(-.74,1),(-1,.6)]
    g.loft([[a.lerp(b,t)+Z*(z+edge*w)+Y*(face*6) for edge,face in section]
            for t,z,w in stations],finish)
    if side < 0:
        # Stepped highlight on the outside cheek follows the rising ridge.
        surface = [a.lerp(b,t)+Z*z-Y*6 for t,z,_ in stations[2:-1]]
        g.loft([[p+Z*(h*edge+1.7)+Y*(face*.65) for edge,face in section]
                for p,h in zip(surface,(.45,2.8,3,1.6,.45))],
               'alloy' if brand=='Shimano' else 'dark')
        if option['shift']=='mechanical' and brand!='Campagnolo':
            for height in (-3,5):
                p = a.lerp(b,.72)-Y*6+Z*(height+5)
                g.ring(p,Y,3.9,2.4,2.3,'ink',18)
                g.bolt(p-Y*1.3,Y,2.8,'steel',-1)
    for q in (a,b):
        g.rod(q-PIN_AXIS*7,q+PIN_AXIS*7,3.7,'alloy',20)
        g.ring(q-Y*5.6,Y,5.75,3.35,2.5,'ink',28,.7)
        g.bolt(q-Y*7,Y,3.6,'alloy' if brand=='Shimano' else 'dark',-1)


def cage(g, guide, tension, lower, option):
    arm = tension-guide
    forward = arm.cross(Y).normalized()
    family = option['brand']
    # Stem stations follow the pulley axis. The heel is drawn in side view
    # so its lower opening follows the return strand, even on a short cage.
    if family == 'Shimano':
        stem = [(0,-.13),(13,-.13),(23,.04),(25,.17),(22,.32),(11,.54),
                (-4,.84),(4,1.03),(-9,1.04),(-18,.83),(-4,.53),
                (6,.31),(7,.19),(-6,.03)]
        heel = [(-40,8),(-29,15),(-6,19),(14,20),(12,9),(5,-23),
                (-3,-26),(-11,-23),(-39,0)]
        opening = [(-28,5),(-23,9),(-9,11),(4,13),(3,7),(-3,-14),
                   (-7,-17),(-10,-15),(-28,1)]
    elif family == 'SRAM':
        stem = [(0,-.16),(14,-.15),(23,.03),(23,.21),(15,.39),(8,.57),
                (6,.83),(3,1.04),(-11,1),(-13,.8),(-7,.51),(4,.26),(3,.09),(-6,.04)]
        heel = [(-42,12),(-36,16),(-12,10),(11,9),(17,-4),(0,-31),(-20,-24),(-41,6)]
        opening = [(-31,5),(-29,7),(-12,4),(5,3),(8,-3),(-2,-22),(-16,-18),(-30,2)]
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
            outline = [forward*u+arm*t for u,t in stem]
            _plate(g,p,[(v.x,v.z) for v in outline],2.85,finish,.55)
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
    # The bridge ends in both plates and sits clear of the crossed strand.
    q = guide.lerp(tension,.46)+forward*13
    g.block(q,(5.2,12,4.2),'dark',1.15)
    for q in (guide,tension):
        g.rod(q-Y*6.5,q+Y*6.5,3.1,'steel',20)
        for side in (-1,1):
            g.ring(q+Y*side*3.6,Y,5.45,3.1,2.3,'ink',24)
    # The moving knuckle belongs on the outboard side. The inner plate is
    # kept thin so that the guide clears the next sprocket during a shift.
    hub = guide-Y*15
    if family=='Campagnolo':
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
            g.block(hub+Vector((15,-11,6)),(3.7,2,1.6),'blue',.5)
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
