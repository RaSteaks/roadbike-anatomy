"""Rear-derailleur geometry shared by the bike and the shifting cutaway."""
from math import pi, tau
from config import HANGER_EYE, REAR
from lib.geom import X, Y, Z, Vector, curve, radial, thread
from lib.materials import FINISH
from parts.crankset import pitch_radius, socket_head, sculpted_loft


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
    'rd-print': ('eceef3',.28,.32),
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
        'Shimano': Vector((-43,0,36)),
        'SRAM': Vector((-55,1,-6)),
        'Campagnolo': Vector((-49,2,24)),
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
    # Only R7100 and Super Record WRL carry a second, offset boss here.
    joint = mount
    if option['id']=='record':
        joint = mount-X*30-Z*6
        bridge = [(-39,4),(-29,7),(-8,8),(4,10),(10,4),(10,-4),
                  (4,-9),(-12,-8),(-29,-14),(-39,-11)]
        opening = [(-22,4),(-13,3),(-12,-2),(-17,-6),(-22,-5)]
        g.plate(mount,[_rounded(g,bridge,4),_rounded(g,opening,2.6)],-6,4,'rd-lacquer',.72,4)
    elif option['brand']=='Shimano':
        joint = mount-X*26-Z*10
        _window(g,mount-X*13-Z*2.5,
                [(-19,4),(-14,7),(2,6),(15,11),(21,4),(14,-7),(-1,-7),(-15,-11)],
                [(-5,2),(-4,3),(1,3),(5,4),(6,0),(4,-3),(-2,-3),(-6,-4)],6,'ink')
    for bolt in [mount] if mount==joint else [mount,joint]:
        finish = 'steel' if option['id'] in ('red','rival') else 'rd-lacquer'
        g.ring(bolt-Y*4,Y,10.2,5.1,15.6,finish,72,1.2)
        g.ring(bolt-Y*12,Y,8.35,5.2,1.4,'dark',56,.5)
        if not g.overview:
            g.ring(bolt-Y*12.76,Y,8.67,7.9,.47,finish,96,.12)
            g.tube(thread(bolt+Y*4,Y,4.65,7.52,8,48),.28,'alloy',10)
        socket_head(g,bolt-Y*12.3,-Y,6.9,'steel' if option['brand']!='Campagnolo' else 'rd-facet',star=option['id']=='record')
    return joint


def _di2_base(g, axle, upper, model):
    # Separate the recessed charging socket from the much taller B-link.
    # The two bosses sit at different depths, with the fork in front of the motor.
    dura = model=='dura-ace'
    ultegra = model=='ultegra'
    finish = 'rd-slate' if ultegra else 'rd-lacquer'
    eye = axle+HANGER_EYE
    mount = eye-Y*9
    joint = mount-X*26-Z*(12 if dura else 10)
    g.rod(eye+Y*3.8,eye-Y*8,4.7,'alloy',72)
    g.ring(eye-Y*4.6,Y,9,4.75,1.2,'steel',96)
    outline = [(-37,-9),(-35,-1),(-21,7),(-11,7),(-5,12),(4,11),(11,6),
               (10,-7),(4,-11),(-10,-10),(-19,-21),(-31,-22),(-37,-17)]
    slot = [(-30,-5),(-21,3.5),(-13,2.5),(-12,-1),(-16,-5),(-21,-2),(-26,-3)]
    g.plate(mount,[_rounded(g,outline,5),_rounded(g,slot,2.4)],-4,3.6,finish,.85,4)
    g.ring(joint,Y,10.4,4.8,15,finish,96,1.2)
    for i,p in enumerate((mount,joint)):
        p = p-Y*(4+i*11)
        g.ring(p,Y,10.4,4.95,7,finish,96,1.15)
        g.ring(p-Y*3.5,Y,8.05,4.9,1.4,'rd-facet',96,.35)
        g.ring(p-Y*4.1,Y,7.1,4.85,.9,'black',96,.28)
        socket_head(g,p-Y*4,-Y,6.75,'rd-graphite' if ultegra else 'steel')
    if not g.overview:
        g.tube(thread(eye-Y*3.9,Y,4.63,7.45,8,48),.27,'alloy',10)
        g.ring(joint+Y*7.7,Y,8.5,4.1,1.8,'rd-graphite',96,.4)
        g.ring(joint+Y*8.7,Y,6.35,4.2,.84,'alloy',96,.23)
        socket_head(g,joint+Y*8.8,Y,4.7,'rd-plate')
    # A faceted motor with an inset waist. Its raised brow is separate from
    # the rubber cap. The H/L screws sit *beside* the slanted casting.
    crown = {'dura-ace':4,'ultegra':9,'105-di2':9}[model]
    if dura:
        # In the unloaded side view the port sits behind the hinge, while
        # the lower stop block projects below it. Avoid a single full-depth
        # slab spanning the two planes.
        case = [(-37,8),(-35,16),(-25,23),(-6,23),(1,17),(6,0),
                (2,-15),(-10,-14),(-30,-7),(-37,-2)]
    elif ultegra:
        case = [(-38,8),(-35,19),(-25,26),(-10,30),(0,24),(3,13),
                (7,-3),(1,-13),(-12,-11),(-29,-6),(-37,-1)]
    else:
        case = [(-41,8),(-40,17),(-30,21),(-13,28),(0,25),(7,13),
                (6,-1),(1,-9),(-10,-7),(-34,-3)]
    # Recess only the outside wall. The inboard lid shares one seating
    # plane with its three screws across all Di2 housings.
    g.plate(upper,[_rounded(g,case,6)],-3.7 if dura else -4.25,15,'rd-plate',2.6,5)
    cap = [(-39,10),(-32,19+crown),(-8,19+crown),(-5,18),(-6,15),(-29,15),(-34,9)]
    if not dura:
        cap = [(-39,10),(-36,21),(-12,30),(-3,30),(-3,24),
               (-14,22),(-29,16),(-35,8)]
    g.plate(upper,[_rounded(g,cap,3)],-6.2 if dura else -6.8,12.8,'rd-facet' if ultegra else finish,.95,4)
    pocket = [(-38,12),(-31,15),(-26,6),(-15,6),(-9,2),(-6,-10),(-14,-9),(-32,-5)]
    if not dura:
        pocket = [(-37,11),(-31,18),(-20,21),(-13,24),(-9,6),(-7,-10),(-25,-6)]
    _plate(g,upper-Y*(4.6 if dura else 6.1),pocket,3,finish,1.2)
    if dura:
        rim = [(-34,14),(-32,17),(-28,15),(-25,8),(-21,6),(-10,6),
               (-7,8),(-6,16),(0,13),(8,6),(9,-6),(5,-7),(2,-16),
               (-7,-14),(-14,-9),(-30,-4),(-35,1)]
        g.plate(upper,[_rounded(g,rim,3.7)],-10,-2.5,finish,.92,4)
        # Pressed-in bosses on the bottom edge of the control unit.
        for x in (-24,-18):
            q = upper+Vector((x,-3,-10))
            g.ring(q+Z*1.1,Z,3.35,1.9,4,'rd-plate',48,.48)
            socket_head(g,q-Z,-Z,2.53,'rd-facet',star=True)
    if not g.overview:
        # Rear service cover follows the motor waist and stops short of
        # the cable boot. The socket, seal and fasteners face the wheel.
        back = [(-36,8),(-29,16+crown),(-12,16+crown),(-8,8),
                (-10,-5),(-21,-6),(-33,-1)]
        g.plate(upper,[_rounded(g,back,4)],14.65,15.9,'rd-graphite',.42,3)
        for dx,dz in ((-30,9),(-14,10+crown),(-15,-1)):
            q = upper+Vector((dx,15.96,dz))
            g.ring(q,Y,2.87,1.55,.55,'rd-plate',56,.13)
            socket_head(g,q+Y*.16,Y,2.12,'rd-facet',star=True)
        g.block(upper+Vector((-25,16.2,3)),(8,3.1,1),'rd-plate',.44,axis=Y)
        for x in (-27,-23):
            q = upper+Vector((x,16.5,3))
            g.rod(q,q+Y*.32,.57,'gold',32)
    # The visible diagonal forging turns down behind the outside axle.
    sections = [(joint+Z*3,7,6),(joint-Z*5,10,7),(joint+X*4-Z*10,10,7),
                (upper+X*6+Z*10,8,6),(upper+X*8+Z,6.9,5),(upper+X*6-Z*8,4.8,4.5)]
    profile = [(-1,0),(-.84,-.66),(-.46,-1),(.70,-1),(1,-.53),(.94,.78),(.6,1),(-.8,.92)]
    sculpted_loft(g,[[v-Y*8+X*(w*u)+Y*(d*t) for u,t in profile] for v,w,d in sections],
                  (finish,'rd-facet' if dura else finish,finish,finish,finish,finish,finish,finish))
    port = upper+Vector((-35 if dura else -36,-1,9))
    g.block(port,(17,12,5),'rubber',2.3,axis=X)
    g.block(port-X*2.6,(15,10,1.6),'rd-lacquer',.72,axis=X)
    g.block(port-X*3.45,(10.5,5,.8),'black',.38,axis=X)
    for i in range(4):
        v = port+Y*(i*2.1-3.15)-X*3.87
        g.rod(v,v-X*.2,.61,'gold',24)
    g.block(upper+Vector((-21,0,19.2+crown)),(4.3,2.1,1.15),'blue',.55)
    g.ring(upper-X*26-Z*8,Z,4,2.4,2,'black',64,.36)
    g.rod(upper-X*26-Z*8,upper-X*26-Z*9.3,2.32,'rd-graphite',64)
    axis = (-X*.72-Y*.68-Z*.16).normalized()
    for i in range(2):
        q = upper+Vector((2-i*1.4,-11,-1-6.85*i)) if dura else upper+Vector((-1+i,-11,4-7*i))
        g.ring(q,axis,3.4,1.7,9.3,'rd-plate',64,.6)
        g.rod(q,q+axis*9,1.72,'rd-facet',48)
        g.tube(thread(q+axis*4,axis,1.82,4.7,7,9 if g.overview else 36),.24,'alloy',9)
        socket_head(g,q+axis*9,axis,2.44,'rd-graphite')
    q = joint-X*11+Y*4
    g.rod(q-Z*15,q+Z*2,2.3,'alloy',48)
    g.tube(thread(q-Z*9,Z,2.31,12.5,13,10 if g.overview else 42),.26,'rd-graphite',8)
    socket_head(g,q-Z*15,-Z,3.65,'rd-facet')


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
        wing = [(-47,34),(-34,33),(-19,35),(-7,39),(1,34),(4,14),(1,-3),
                (-8,2),(-18,22),(-40,25)]
        g.plate(upper,[_rounded(g,wing,3)],-8.5,7.1,'rd-graphite',1.48,4)
        g.tube([mount-Z*4,upper-X*13+Z*26,upper-X*36+Z*26],
               [(6,7),(6,5),(5,5)],'rd-plate',36,Y)
        _plate(g,upper,[(-14,8),(-10,19),(-5,26),(2,17),(7,6),(4,-8),(-7,-10)],
               19,'rd-graphite',1.7)
        g.plate(upper,[_rounded(g,[(-8,28),(3,28),(5,14),(11,2),(9,-5),
                                   (-4,-4),(-11,4),(-16,21)],3)],-13,-7,'rd-lacquer',1.1,4)
    elif brand == 'SRAM':
        red = option['id']=='red'
        finish = 'steel' if red or not electronic else 'rd-facet'
        if electronic:
            # One-piece AXS forged hanger. The long battery rail is behind
            # the diagonal, not a second tab projecting above the fixing bolt.
            web = [(-31,1),(-23,19),(-15,37),(14,49),(23,50),(31,44),
                   (30,36),(24,31),(-3,26),(-13,8),(4,6),(5,-4),(-7,-7),(-23,-6)]
            g.plate(upper,[_rounded(g,web,4)],-10.5,6,finish,1.45,4)
            ridge = [(-22,7),(-12,34),(12,44),(9,38),(-6,33),(-17,7)]
            g.plate(upper,[_rounded(g,ridge,2)],-11.1,-10.1,'alloy' if red else 'rd-graphite',.32)
            _plate(g,upper+Y*3,[(-38,25),(-27,34),(-13,36),(-21,7),
                                (-14,-2),(-22,-10),(-36,-6)],23,'rd-plate',2)
            motor = upper+Vector((24,19,-10))
            # The motor is a stepped casting behind the two links. Its
            # bottom edge drops below the link instead of filling the window.
            motor_shell = [(-17,5),(-8,10),(15,10),(27,6),(26,-15),
                           (19,-20),(-4,-20),(-8,-6),(-18,-5)]
            g.plate(motor,[_rounded(g,motor_shell,4.1)],-9.4,8.5,'rd-plate',1.24,4)
            g.rod(motor-X*14-Y*6,motor-X*14-Y*18,8.4,'rd-facet',64)
            if not g.overview:
                g.block(motor+Y*8.57,(27,13,1.1),'rd-graphite',.5,axis=Y)
                for x,z in ((-14,6),(14,6),(17,-9),(-12,-9)):
                    q = motor+Vector((x,8.7,z))
                    g.ring(q,Y,2.6,1.6,1,'rd-plate',64,.29)
                    socket_head(g,q+Y*.42,Y,1.94,'rd-facet',star=True)
            if not g.overview:
                # The cover is recessed between the two guide ribs. Both
                # ribs terminate short of the electrical connector.
                pad = [(-5,8),(12,8),(26,4),(25,-13),(17,-18),(-1,-18)]
                g.plate(motor,[_rounded(g,pad,2.5)],-10.25,-9.2,'rd-graphite',.34,3)
                for x,z in ((0,4),(17,4),(20,-12),(2,-14)):
                    v = motor+Vector((x,-10.25,z))
                    g.ring(v,Y,2.37,1.52,.76,'rd-plate',60,.22)
                    socket_head(g,v-Y*.37,-Y,1.9,'rd-facet',star=True)
                for z in (-14,-11,-8):
                    g.block(motor+Vector((9,-10.4,z)),(9,.61,.7),'rd-facet',.25)
            for x,z in ((-12,6),(11,5),(19,-9),(-11,-9)):
                socket_head(g,motor+Vector((x,-8.75,z)),-Y,2,'rd-graphite',star=True)
            for z in (-13,-4):
                v = upper+Vector((-12,-10,z))
                g.rod(v-X*6,v+X*6,1.7,'rd-plate',48)
                g.tube(thread(v-X*4,X,1.75,9,9,8 if g.overview else 32),.24,'alloy',8)
                socket_head(g,v-X*7,-X,2.9,'steel')
            g.block(upper+Vector((-16,-10,-7)),(6,10,23),finish,1.5)
            stop = [(-30,4),(-15,7),(0,6),(5,2),(3,-6),(-9,-7),
                    (-13,-17),(-20,-15),(-19,-6),(-29,-5)]
            g.plate(upper,[_rounded(g,stop,2.3)],-11,4,finish,1.2,3)
            if not g.overview:
                boss = upper+Vector((-4,-11,-1))
                g.ring(boss,Y,5.28,3.72,2.2,finish,80,.52)
                g.rod(boss-Y*.6,boss-Y*1.15,3.7,'rd-plate',64)
        else:
            # Rival's cast yoke runs directly into the exposed barrel.
            shape = [(9,3),(4,10),(-3,11),(-12,6),(-24,-7),(-35,-29),
                     (-44,-42),(-56,-42),(-58,-52),(-42,-52),(-32,-43),
                     (-26,-34),(-14,-32),(-6,-27),(-6,-22),(-15,-22),(-9,-13),(5,-8)]
            g.plate(mount,[_rounded(g,shape,5)],-10.3,7,finish,1.8,4)
            g.tube([mount-X*3-Z*4-Y*9,mount-X*18-Z*14-Y*9,
                    upper-X*23+Z*5-Y*10,upper-X*37-Y*9],
                   [(2,4),(2.4,5.3),(2.6,4),(1.5,2.5)],finish,28,Y)
            _plate(g,upper+Y*3,[(-17,13),(-4,24),(10,20),(13,7),
                                 (6,-7),(-6,-12),(-14,-9)],19,'rd-graphite',1.7)
            g.tube([upper-X*39-Z*4,upper-X*29+Z*2,upper-X*16+Z*19],
                   [(6,5),(7,6),(6,7)],'steel',32,Y)
            g.ring(upper-Y*11,Y,7.8,4,4.6,'steel',80,.67)
            g.ring(upper-Y*13,Y,4.7,2.45,1.3,'rd-graphite',72,.37)
            socket_head(g,upper-Y*14,-Y,3.58,'steel')
    else:
        # The WRL motor, latch and under-slung battery occupy the volume
        # left open on the mechanical Chorus knuckle.
        if electronic:
            cast = [(-35,16),(-30,35),(-19,43),(0,48),(9,43),(7,33),
                    (-1,29),(2,17),(24,3),(26,-5),(14,-10),(-16,-9),(-34,0)]
            g.plate(upper,[_rounded(g,cast,8)],-8.4,13.5,'rd-plate',2.35,5)
            _plate(g,upper-Y*9,[(-29,29),(-16,44),(-1,46),(-7,32),
                                (-22,23),(-31,14)],4,'rd-graphite',1.1)
            _plate(g,upper-Y*9,[(-33,18),(-25,23),(-14,19),(-10,14),
                                (-25,8),(-31,9)],3.5,'rd-lacquer',.95)
            g.block(upper+Vector((-17,-11,1)),(10,8,11),'rd-lacquer',2)
            socket_head(g,upper+Vector((-17,-15,1)),-Y,2.55,'alloy',star=True)
            # The WRL latch follows the sloping battery seat on the back
            # of the upper housing. Keep the battery itself removable.
            g.plate(upper,[_rounded(g,[(-35,10),(-29,13),(-13,-1),(9,-7),
                                  (6,-13),(-15,-10),(-30,-2)],3)],
                    -12,-7,'rd-graphite',.86,3)
            for x,z in ((-30,7),(-8,-6)):
                q = upper+Vector((x,-12,z))
                g.ring(q,Y,4.2,2.65,1.92,'rd-lacquer',60,.42)
                socket_head(g,q-Y,-Y,2.98,'rd-facet',star=True)
        else:
            cast = [(-9,9),(4,9),(10,0),(7,-9),(-15,-10),(-29,-25),
                    (-31,-38),(-38,-38),(-54,-20),(-62,-16),(-49,-5),(-28,1)]
            slot = [(-46,-12),(-33,-6),(-31,-10),(-39,-18)]
            g.plate(mount,[_rounded(g,cast,6),_rounded(g,slot,3)],-9.6,8.4,'rd-facet',1.55,4)
            # Continue the lower lip to the barrel stop; the cable runs
            # free only between the stop and its fixing washer.
            g.tube([upper-X*41+Z*20,upper-X*28+Z*21,upper-X*8+Z*25],
                   [(5.1,6.6),(6,7),(7,6)],'rd-facet',32,Y)
            q = mount-X*20-Z*10
            g.ring(q-Y*10,Y,11.2,5.7,8,'rd-slate',96,1.5)
            g.ring(q-Y*14,Y,8.2,5.6,1.6,'steel',96,.35)
            g.rod(q-Y*11,q-Y*14.8,6.9,'rd-plate',96)
            if not g.overview:
                g.ring(q-Y*15.1,Y,7.9,6.5,.8,'crank-cut',96,.27)
                g.rod(q-Y*15.3,q-Y*14,6.54,'rd-graphite',96)
            _plate(g,upper+Y*3,[(-20,23),(-7,32),(5,25),(9,14),
                                  (5,-6),(-9,0),(-22,15)],17,'rd-lacquer',1.4)
    if not electronic:
        _cable_stop(g,upper,option)
    for offset in link_offsets(option):
        pin = upper+offset
        g.rod(pin-PIN_AXIS*8,pin+PIN_AXIS*5,4.65,'rd-graphite',64)
    if not electronic:
        spring = upper+Vector((3,6,4))
        g.tube(thread(spring-PIN_AXIS*6,PIN_AXIS,5.1,13,6,14 if g.overview else 54),.86,'alloy',12)


def cable_axis(option):
    # Use the same axis for the barrel and the last run of cable housing.
    if option['id']=='105':
        return (-X*.28+Z).normalized()
    return (-X+Z*(.56 if option['brand']=='Campagnolo' else -.08)).normalized()


def _cable_stop(g, upper, option):
    p = rear_connector(upper,option)
    angle = cable_axis(option)
    support = p-angle*10-Z*3
    g.rod(support,p,5.2,'alloy',64)
    g.ring(p-angle*3,angle,6.15,2,3.6,'rd-facet',64,.68)
    g.tube(thread(p-angle*6,angle,3.17,6,7,7 if g.overview else 28),.27,'steel',8)
    g.ring(p+angle*3,angle,5.55,2.1,12,'rd-plate',80,.85)
    for i in range(16):
        w = radial(i*tau/16,angle)*5.52
        g.rod(p+w-angle*1.4,p+w+angle*7.6,.49,'rd-graphite',12)

    g.rod(p+angle*6.8,p+angle*9,3,'alloy',12)
    g.rod(p+angle*8.7,p+angle*12,1,'steel',8)
    q = upper+Vector((8,-7,-2))
    if option['id']=='chorus':
        q = upper+Vector((10,-10,-7))
        g.plate(upper,[_rounded(g,[(2,11),(17,6),(18,-4),(11,-13),(3,-9),(6,0)],3.4)],
                -11,-5,'rd-facet',1,3)
    # Grooved fixing plate clamps the short end of the cable against the
    # upper knuckle; the housing stops at the opposite end of the barrel.
    g.tube(curve([p-angle*6,p+X*5-Z*8,q,q+X*7-Z*6],8),.84,'steel',18)
    g.ring(q-Y*4,Y,5.5,2.5,2.25,'rd-facet',64,.34)
    socket_head(g,q-Y*5.3,-Y,3.8,'steel')
    g.rod(q+Y*8,q-Y*5,4.9,'dark',64)



def rear_battery(g, upper, option):
    if option['brand'] == 'SRAM':
        p = upper+Vector((-8,7,17))
        shape = [(-34,13),(-29,16),(-14,19),(-4,17),(1,11),(-6,-12),
                 (-11,-23),(-16,-25),(-40,-20),(-42,-15)]
        g.plate(p,[_rounded(g,shape,4.5)],-12.5,12.5,'rd-plate',2.1,4)
        g.tube([p-X*4+Z*13-Y*10,p-X*16-Z*23-Y*10],(2.3,2.1),'rd-facet',36,Y)
        _plate(g,p-Y*12.4,[(-31,8),(-27,11),(-16,12),(-9,10),(-10,6),
                            (-15,-7),(-19,-17),(-24,-18),(-36,-16),(-37,-12)],
               2.5,'carbon',.65)
        _plate(g,p+Vector((-7,0,11)),[(-13,2),(-3,5),(5,4),(7,-1),
               (1,-4),(-9,-3)],26,'dark',1.5)
        g.block(p-X*8-Y*12+Z*13,(7,1.8,2.2),'red',.4)
    elif option['brand'] == 'Campagnolo':
        p = upper+Vector((5,13,-12))
        pack = [(-28,9),(-22,14),(-7,14),(29,1),(39,-5),(32,-18),
                (17,-16),(-1,-12),(-22,-6)]
        g.plate(p,[_rounded(g,pack,4.5)],-11,10,'rd-plate',1.65,4)
        _plate(g,p-Y*10.8,[(-14,6),(-3,8),(24,4),(35,-2),(33,-8),(17,-13),
               (1,-10),(-12,-6),(-16,1)],2.3,'carbon',.65)
        g.block(p+Vector((20,-12,-6)),(16,2.4,4.9),'dark',.8)
        if not g.overview:
            for i in range(6):
                v = p+Vector((-10+i*3,-12.6,-1-i*.73))
                g.tube([v-X*1.15+Z*3.4,v+X*1.25-Z*3.4],(.6,.6),'rd-graphite',14,Y)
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
        stations = [(-.09,-3,2),(-.03,-3,5.3),(.08,-4,5.4),(.35,-4,4.2),
                    (.75,-5,4.1),(.96,-8,5.6),(1.05,-6,4.8),(1.10,-5,2)]
        finish = 'rd-plate'
    elif dura:
        finish = 'rd-lacquer'
    elif side > 0 and brand=='Shimano':
        stations = [(-.08,0,2),(.04,1,4.6),(.34,4,4.1),(.73,1,4.1),(.99,-2,5),(1.08,-2,2)]
        finish = 'rd-plate'
    elif side > 0:
        stations = [(-.08,0,3),(.01,0,5.9),(.24,1,5.4),(.74,-2,4.8),
                    (.97,0,5.7),(1.09,0,2.3)]
        if model in ('red','force'):
            stations = [(-.20,-1,3),(-.1,-1,5.2),(.1,-4,5.2),(.52,-7,4.2),
                        (.86,-9,5.5),(.99,-7,5.8),(1.06,-4,4)]
    elif brand == 'Shimano':
        # Broad arched outer rocker with a swept lower lip and recessed
        # pivots. The 105 face is taller and steeper towards the upper pin.
        stations = [(.02,-11,2.4),(.08,-9,5),(.2,-4,9),(.34,.7,11.7),
                    (.52,1.2,12.4),(.78,.4,11),(.97,-1,10.3),(1.06,-3,6.8)]
        finish = 'rd-slate'
        if model!='ultegra':
            stations = [(.03,-10,3),(.11,-8,6.3),(.20,-2,10.5),(.37,2,13.8),
                        (.55,2.8,14.8),(.8,1.7,13.6),(.99,-1,11.6),(1.06,-3,8)]
            finish = 'rd-graphite'
    elif option['id']=='rival':
        stations = [(-.12,2,3),(-.04,4,8),(.14,6,10.5),(.40,6,11.6),
                    (.77,4,11.5),(1,2,10),(1.08,-1,6)]
        finish = 'black'
    elif model=='red':
        # The machined silver beam and the black upper rail leave a
        # through-window. Both pieces rotate together around the link pins.
        stations = [(-.1,-5,3),(0,-5,5),(.18,-4,4),(.45,-3,3.6),
                    (.69,-3,3.6),(.89,-5,4),(1,-6,5),(1.09,-7,2)]
        finish = 'steel'
        # Both edges of the aperture terminate in deep hinge ears. The
        # top return is a folded blade, not a cylinder behind the web.
        rail = [(.02,-3,5,0),(.12,8,5,3),(.23,12,3.5,7),(.6,12,3.8,11),
                (.82,10,4.7,10),(.94,5,6,7),(1,-4,6,2)]
        cross = [(-1,-.7),(-.7,-1),(.77,-1),(1,-.7),(1,.73),(.65,1),(-1,1)]
        sculpted_loft(g,[[a.lerp(b,t)+Z*(z+h*u)+Y*(6*v-d) for u,v in cross]
                          for t,z,h,d in rail],('rd-plate',)*len(cross))
    elif model=='force':
        stations = [(-.08,-6,3),(.02,-4,6),(.18,-1,9),(.41,1,11.7),
                    (.72,.3,13.6),(.9,-2,13),(1,-3,10.5),(1.08,-3,6)]
        finish = 'rd-graphite'
    else:
        if model=='record':
            stations = [(-.22,3,4),(-.10,5,8),(.11,5,10),(.34,3,10.8),
                        (.68,-2,12),(.84,-5,10),(1,-9,9),(1.04,-12,4)]
        else:
            stations = [(-.18,5,3),(-.06,5,8),(.14,3,12),(.32,1,13),
                        (.60,-1,12),(.8,0,11),(1,-1,9),(1.08,-3,4)]
        finish = 'carbon' if option['id']=='record' else 'black'
    section = [(-1,-.56),(-.84,-.91),(-.57,-1),(.58,-1),(.86,-.92),
               (1,-.46),(1,.74),(.72,1),(-.74,1),(-1,.6)]
    if side < 0 and brand=='Shimano':
        # The face sinks into a folded diagonal; the narrow return below
        # the opening is a second limb of the same moving rocker.
        if dura:
            stations = [(.24,-8,3),(.27,-5,8.5),(.31,-1,12.6),(.45,.45,13.6),
                        (.7,1.2,12.8),(.9,1.3,11.8),(1,1.5,10.7),(1.05,1,9.2)]
            g.tube([a-X*3+Z*3,a+X*6+Z*9,a+X*19+Z*9],
                   [(4,3),(5,4),(5,3.4)],'rd-plate',32,Y)
        section = [(-1,-.24),(-.93,-.66),(-.74,-.92),(-.53,-1),(.42,-.98),
                   (.65,-.9),(.95,-.64),(1,-.12),(.89,.62),(.63,.92),(-.63,.91)]
        rows = []
        for t,z,w in stations:
            fold = 1.65*t-.81 if dura else .48-t
            # Shift the highlight across the wide face while leaving the
            # edge radii and hinge seats independent of the cranked ridge.
            profile = section[:4]+[(fold*.55-.09,-1.02),(fold*.55,-1.13),(fold*.55+.08,-1.1)]+section[4:]
            # Keep the visible face proud of the servo case, then return
            # into the lower pivot. Preserve the pin axes for the shift rig.
            depth = (12 if dura else 13.5)*(1-(t-.56)**2*2.45)
            rows.append([a.lerp(b,t)+Z*(z+v*w)+Y*(y*6.7-depth) for v,y in profile])
        border = 'rd-chamfer' if model=='ultegra' else 'rd-facet'
        sculpted_loft(g,rows,(finish,border,finish,finish,finish,border,finish,finish,
                               finish,finish,finish,finish,'rd-plate','rd-plate'))
        if dura:
            # The heel of the side panel rolls around the end hinge and
            # descends to the return strut, leaving a tapered inner opening.
            g.ring(b+Z*2-Y*5,Z,5.24,3.1,15.8,'rd-graphite',72,.95)
            g.rod(b+Z*10-Y*5,b-Z*8-Y*5,3.15,'rd-lacquer',56)
            web = [(.06,-24,2.3),(.13,-23,3.5),(.33,-20,3.1),(.72,-14,3.2),
                   (.92,-11,3.9),(1,-10,2.7)]
            sculpted_loft(g,[[a.lerp(b,t)+Z*(z+w*v)+Y*(y*4.8-1.9)
                              for v,y in section] for t,z,w in web],('rd-lacquer',)*len(section))
            for t,z in ((.12,-23),(.94,-11)):
                q = a.lerp(b,t)+Z*z
                g.ring(q,Z,4.3,2.2,4.1,'rd-lacquer',72,.6)
                socket_head(g,q-Z*2,-Z,3.1,'rd-facet')
        else:
            # The return flange descends toward the rear pivot, revealing
            # a swept lower corner below the printed face.
            web = [(0,-13,2.8),(.09,-14,3.8),(.25,-12,3.1),
                   (.67,-9,2.6),(.94,-8,3.55),(1.03,-8,2.6)]
            sculpted_loft(g,[[a.lerp(b,t)+Z*(z+w*v)+Y*(y*4.1-4)
                              for v,y in section] for t,z,w in web],(finish,)*len(section))
            if model=='ultegra':
                _plate(g,a-Y*3,[(0,9),(11,11),(14,8),(13,-5),(3,-10),(-3,-6)],
                       16,'rd-slate',1.3)
    else:
        # AXS and the two Campagnolo castings have a pronounced
        # outboard face. Keep the pin centres and inner link unchanged.
        rows = []
        for t,z,w in stations:
            bow = 0 if side>0 else max(0,1-(t-.55)**2*3.2)
            if model=='rival':
                bow *= 7
            elif model in ('chorus','record'):
                bow *= 10
            else:
                bow *= 11
            rows.append([a.lerp(b,t)+Z*(z+edge*w)+Y*(face*6-bow) for edge,face in section])
        sculpted_loft(g,rows,(finish,)*len(section))
    if brand=='Shimano':
        for q in (a,b):
            g.rod(q-PIN_AXIS*5,q+PIN_AXIS*5,3.85,'rd-plate',64)
            g.rod(q-PIN_AXIS*5.3,q+PIN_AXIS*5.3,2.79,'rd-facet',48)
        return
    if side < 0 and model!='red':
        if model=='force':
            bands = []
            for row in rows[1:-1]:
                bottom,top = row[2],row[3]
                bands.append([bottom.lerp(top,f)+Y*y for f,y in
                              ((.34,-.42),(.6,-.42),(.6,.15),(.34,.15))])
            sculpted_loft(g,bands,('crank-pearl',)*4)
        if model=='rival':
            for height in (-3,5):
                p = a.lerp(b,.72)-Y*12.7+Z*(height+5)
                g.ring(p,Y,3.9,2.4,2.3,'ink',18)
                g.bolt(p-Y*1.3,Y,2.8,'steel',-1)
    for q in (a,b):
        if model in ('force','red') and side<0:
            g.ring(q-Z*2,Z,5.22,2.4,16.4,finish,60,.72)
            socket_head(g,q-Z*10,-Z,3.7,'rd-plate',star=True)
        g.rod(q-PIN_AXIS*7,q+PIN_AXIS*7,3.7,'alloy',64)
        g.ring(q-Y*5.6,Y,5.15,3.35,2.5,'rd-plate',72,.55)
        socket_head(g,q-Y*7,-Y,3.48,'steel' if model=='rival' else 'rd-graphite',star=True)


def hanger_mark(mesh, axle, option):
    if option['id']=='red':
        from parts.lettering import project
        p = axle+HANGER_EYE
        project(mesh,[p-X*34-Z*5,p-X*7+Z*4],'RED','Arial Bold Italic',
                14.5,3.65,.58,.12,'rd-plate','rd-hanger-mark',drive_only=True,lift=.15)


def link_mark(mesh, upper, lower, option):
    # Lettering on RED sits on the fixed hanger, outside the moving beam.
    model = option['id']
    if model=='red':
        return
    label, width, rise = {
        'dura-ace': ('DURA-ACE',31,-1.7), 'ultegra': ('ULTEGRA',26,0),
        '105-di2': ('105',23,1), '105': ('105',22,1), 'rival': ('RIVAL',18,8),
        'force': ('SRAM  FORCE',30,-.5), 'record': ('SUPER RECORD',31,1.5), 'chorus': ('CHORUS',27,1.3),
    }[model]
    from parts.lettering import project
    # Project onto the link's own mesh in L3 so the printed face follows
    # the rocker throughout the shift, including its exploded pose.
    offset = link_offsets(option)[0]+Z*rise
    height = 5.4 if model in ('105','105-di2') else 3.2
    if model=='force':
        height = 2.35
    project(mesh,[upper+offset,lower+offset],label,'Arial Bold Italic',
            width,height,.58 if option['brand']=='Shimano' else .47,.24,
            'rd-plate' if model=='force' else 'rd-print','rd-mark',drive_only=True,lift=.37)
    if model in ('ultegra','105-di2','105'):
        base = offset+Z*4.34
        project(mesh,[upper+base,lower+base],'SHIMANO','Arial Bold Italic',
                10.8,1.5,.49,.14,'rd-print','rd-brand-mark',drive_only=True,lift=.22)


def _shadow_carrier(g, guide, lower, model):
    # The plate pivot is offset from the upper pulley. The hollow spring
    # seat is outboard of the chain and travels with both link ends.
    pivot = guide-X*5-Z*3
    g.ring(pivot-Y*14.8,Y,18.8,12.6,14.6,'rd-lacquer',64,1.7)
    g.ring(pivot-Y*14,Y,7.8,4.2,13,'dark',48,.75)
    g.tube(thread(pivot-Y*20,Y,10.1,11,5,9 if g.overview else 36),.94,'alloy',8)
    g.ring(pivot-Y*8,Y,13.1,7.75,1.45,'rubber',56,.3)
    g.ring(pivot-Y*22,Y,15,5.5,2.8,'rd-plate',96,.65)
    g.bolt(pivot-Y*23,Y,5.9,'dark',-1)
    if model!='dura-ace':
        # Separate the front shoulder from the outermost spring cover.
        g.ring(guide-Y*9.6,Y,26.5,21.2,4.8,'rd-plate',112,.98,pi*.94,-.84)
        g.ring(guide-Y*11,Y,23,15.2,3.9,'rd-graphite',96,.88,pi*.86,-.89)
        finish = 'rd-slate' if model=='ultegra' else 'rd-graphite'
        # Barrel-like cross sections roll into the crown and end in a
        # narrow cheek. The return is lower on the mechanical body.
        cheek = [(0,10,8,9),(7,7,9,11),(16,4,8,12),(23,-1,7,11),(26,-6,4,7)]
        sections = [(-.94,-.55),(-.75,-.88),(-.5,-1),(.15,-1.1),(.91,-.36),
                    (1,.12),(.76,.78),(-.42,.94),(-1,.36)]
        sculpted_loft(g,[[lower+X*x+Z*(z+h*edge)+Y*(w*face-3) for edge,face in sections]
                          for x,z,w,h in cheek],(finish,)*len(sections))
        _plate(g,lower-Y*7,[(-6,4),(5,6),(20,3),(25,0),(20,-6),(6,-10),(-4,-7)],
               3,'rd-plate',1)
        return
    # Outboard crescent wraps the round spring seat. The smooth domed
    # nose remains visible through the opening below the folded ridge.
    g.lathe(pivot,Y,[(-14,20),(-16,21),(-15,24),(-12,25.3),(-9,25.5),
                     (-8,25),(-7.8,23),(-9,21)],'rd-plate',160,pi*1.11,-.78)
    p = lower-Y*4
    g.lathe(guide,Y,[(-7.2,17),(-7.2,24.7),(-7.6,25.7),(-8.6,26.4),(-10.9,26.6),
                     (-11.6,26.3),(-12.1,25.3),(-12.1,20),(-11.2,17)],
            'rd-lacquer',144,pi*.94,-.85)
    g.lathe(p+X*8-Z*3,Y,[(-8.5,.6),(-8.3,4),(-7.8,8),(-6.5,11),(-4.6,14),
                          (-1,15),(3,15.2),(8,13),(9,8),(9,.6)],'rd-lacquer',144)
    g.rod(p+X*8-Z*3-Y*8.48,p+X*8-Z*3-Y*7.9,.68,'rd-lacquer',48)
    sections = [(-6,17,4,5),(-.5,16,6,7),(7,14,7,8),(15,11,6.5,8),
                (21,6,5,7),(24,0,4.8,6),(23,-7,4.3,5),(17,-13,3.1,4),(9,-15,2,2)]
    section = [(-1,.12),(-.84,-.5),(-.65,-.93),(-.49,-1.04),(.64,-.57),
               (1,0),(.96,.57),(.4,.91),(-.47,.92)]
    rows = []
    for i,(x,z,w,d) in enumerate(sections):
        tangent = Vector(sections[min(i+1,len(sections)-1)][:2])-Vector(sections[max(0,i-1)][:2])
        normal = (-X*tangent.y+Z*tangent.x).normalized()
        rows.append([p+X*x+Z*z+normal*(w*v)+Y*(y*d) for v,y in section])
    sculpted_loft(g,rows,('rd-plate','rd-lacquer','rd-facet','rd-graphite','rd-lacquer',
                           'rd-lacquer','rd-lacquer','rd-lacquer','rd-plate'))
    g.ring(lower+Z*22,Z,3.1,1.6,3,'rd-lacquer',64,.35)
    socket_head(g,lower+Z*23,Z,2.15,'rd-plate')


def _rounded(g,points, radius):
    # Trim by distance rather than by a fixed fraction of the edge. Long,
    # straight cage stays should not bow into the adjacent triangular window.
    poly = [Vector(p) for p in points]
    result = []
    for i,p in enumerate(poly):
        a,b = poly[i-1]-p,poly[(i+1)%len(poly)]-p
        reach = min(radius,a.length*.46,b.length*.46)
        u,v = a.normalized()*reach,b.normalized()*reach
        steps = 2 if g.overview else 7
        for j in range(steps+1):
            t = j/steps
            result.append(tuple(p+u*(1-t)**2+v*t*t))
    return result


def _cage_plates(g, guide, tension, option):
    model = option['id']
    arm = tension-guide
    across = arm.cross(Y).normalized()
    # The upper stay follows the pulley centres. Side-view stations at
    # the heel keep the toe aligned with the chain return on the bike.
    def stay(points):
        return [((arm*t+across*w).x,(arm*t+across*w).z) for t,w in points]

    def toe(points):
        return [(arm.x+x,arm.z+z) for x,z in points]

    if option['brand']=='Shimano':
        # Two punched openings share the transverse rib at the tension axle.
        # R7100 has a third piercing at the opposite end of the stay.
        reach = {'dura-ace':39,'ultegra':37,'105-di2':34,'105':34}[model]
        outside = stay([(-.10,-8),(-.13,6),(-.05,19),(.09,24),(.24,23),
                        (.39,17),(.58,9),(.73,6)])
        if model=='dura-ace':
            outside = stay([(-.1,-8),(-.12,8),(-.03,20),(.12,24),(.24,22),
                            (.42,17.1),(.63,8.5),(.74,5)])
        if model=='105-di2':
            outside += toe([(9,9),(7,1),(-1,-19),(-7,-23),(-15,-21),
                            (-reach,-5),(-reach+2,7),(-reach+8,11)])
        else:
            outside += toe([(9,8),(7,-1),(4,-18),(1,-22),(-6,-22),
                            (-reach,-10),(-reach-1,-3),(-reach+2,6),(-reach+9,12)])
        outside += stay([(.76,-11),(.47,-8),(.24,1),(.15,1),(.04,-12)])
        if model=='dura-ace':
            outside[-5:] = stay([(.77,-13),(.53,-11),(.27,4),(.13,3),(.04,-12)])
        elif model=='105-di2':
            outside[-5:] = stay([(.75,-9),(.43,-2),(.25,4),(.13,4),(.03,-10)])
        else:
            outside[-5:] = stay([(.74,-11),(.51,-7),(.25,4),(.13,3),(.03,-11)])
        bottom = toe([(-reach+6,-3),(-8,-4),(-3,-8),(-3,-17),(-8,-16),(-reach+6,-7)])
        top = toe([(-reach+8,2),(-12,3),(-5,6),(5,17),(-6,14),(-reach+14,7)])
        if model=='dura-ace':
            top = toe([(-32,2),(-12,4),(-6,8),(5,19),(-4,16),(-23,9)])
            bottom = toe([(-31,-3),(-10,-4),(-5,-8),(-3,-17),(-8,-16),(-31,-7)])
        if model=='105-di2':
            bottom = toe([(-27,0),(-14,-1),(-7,-6),(-8,-16),(-12,-15),(-25,-5)])
        holes = [top,bottom]
        if model=='105':
            holes.append(stay([(.04,9),(.10,17),(.21,14),(.38,7),(.27,6),(.13,9)]))
            holes.append(stay([(.21,4),(.29,4),(.40,1),(.48,-3),(.36,-2)]))
        finish = 'rd-plate' if model=='dura-ace' else 'rd-lacquer'
    elif model in ('force','red'):
        red = model=='red'
        reach = 44 if red else 39
        if red:
            outside = stay([(-.15,-5),(-.14,12),(-.03,20),(.18,25),(.31,25),
                            (.6,22),(.8,17)])
            outside += toe([(10,-11),(-4,-30),(-10,-31),(-reach,-6),
                            (-reach,7),(-12,5),(-4,8)])
            outside += stay([(.67,3),(.42,6),(.28,6),(.15,-10)])
        else:
            # The D2 stay has a dog-leg below the spring seat. The toe
            # wraps farther round the pulley and terminates in a short flat.
            outside = stay([(-.12,-5),(-.14,13),(.05,24),(.29,27),
                            (.46,25),(.66,18),(.88,14)])
            outside += toe([(11,-5),(-3,-24),(-15,-21),(-reach,-7),
                            (-reach,2),(-10,6),(-3,8)])
            outside += stay([(.66,1),(.43,7),(.27,5),(.12,-9)])
        holes = [toe([(-reach+8,-1),(-12,-2),(-5,-8),(2,-8),
                      (-6,-23 if red else -18),(-reach+6,-5)])]
        finish = 'rd-graphite' if red else 'rd-plate'
        # Brushed bevel running up the leading edge of the carbon web.
        accent = toe([(-reach,5),(-12,4),(-4,6),(3,12)])+stay([(.45,10),(.25,18),(.41,17),(.72,10)])
        g.plate(guide,[_rounded(g,accent,2)],-7.35,-6.9,'rd-chamfer' if red else 'steel',.14)
    elif model=='rival':
        outside = stay([(-.12,-12),(-.13,12),(.07,23),(.28,23),(.56,19),(.77,14)])
        outside += toe([(13,-7),(2,-22),(-8,-24),(-17,-21),(-30,-5),(-31,9),(-25,10),(-21,5),(-3,6)])
        outside += stay([(.57,0),(.30,1),(.14,-6)])
        # The 11-speed WiFLi version uses the long slotted stay.
        holes = [toe([(-23,-2),(-12,-4),(-5,-8),(0,-10),(-6,-17),(-16,-15),(-22,-10)]),
                 stay([(.22,4),(.25,14),(.40,13),(.66,9),(.80,6),(.81,3),(.57,4),(.32,4)])]
        finish = 'rd-plate'
    else:
        wireless = model=='record'
        outside = stay([(-.12,-9),(-.17,8),(-.08,23),(.10,31),(.26,33),(.45,27),
                        (.61,17),(.82,9)])
        if wireless:
            outside = stay([(-.12,-9),(-.17,8),(-.04,23),(.16,31),(.34,33),
                            (.48,30),(.65,20),(.86,13)])
        outside += toe([(11,-6),(0,-24),(-17,-23),(-29,-12),(-32,6),(-28,12),(-12,11)])
        outside += stay([(.74,-11),(.58,-4),(.42,8),(.23,13),(.11,10),(.05,-10)])
        holes = [toe([(-25,4),(-12,4),(-6,-6),(1,-9),(-4,-17),(-16,-17),(-24,-10)]),
                 stay([(.14,20),(.19,27),(.30,27),(.46,21),(.55,14),(.43,15),(.26,20)])]
        if wireless:
            # The WRL lower guide covers more of the tension pulley and
            # has a stepped carbon cap around its recessed fixing.
            g.plate(tension,[_rounded(g,[(-24,4),(-17,14),(-8,20),(5,17),(13,4),
                                         (11,-7),(2,-16),(-14,-8)],5)],
                    -8.1,-5.9,'rd-graphite',.78,4)
            g.ring(tension-Y*6,Y,24.9,19.1,3.8,'rd-graphite',112,.87,pi*.89,1.72)
            g.ring(tension-Y*8.05,Y,10.75,5,2.3,'rd-lacquer',88,.68)
            g.ring(tension-Y*9.21,Y,7.6,4.96,.65,'rd-graphite',88,.21)
        else:
            holes.append(stay([(.60,8),(.71,5),(.87,-3),(.84,-6),(.74,-5),(.63,2)]))
        if not wireless:
            # The Chorus tension pulley is enclosed by an almost
            # circular rib, with an open triangular slot toward the stay.
            g.ring(tension-Y*5.68,Y,24.6,19.7,3.22,'rd-graphite',112,.81,pi*.9,1.92)
        finish = 'rd-graphite' if wireless else 'rd-slate'

    if not g.overview:
        # The pressed lip seats the tension axle washer above the carbon plate.
        g.ring(tension-Y*7.47,Y,6.55,5.76,.51,'rd-facet',96,.18)
    g.plate(guide,[_rounded(g,outside,6)]+[_rounded(g,h,3.7) for h in holes],
            -7.1,-4.25,finish,.51,3)
    # The pressed backing stay is narrower and tucked behind the outside
    # one. Its own window is visible through the gap between the pulleys.
    bow = {'record':13,'chorus':18,'rival':12,'105':10,'105-di2':10}.get(model,5)
    inner = stay([(-.09,-6),(-.10,7),(.10,11),(.33,bow+9),(.55,bow+5),
                  (.83,6),(1.05,7),(1.09,-4),(.96,-10),(.72,-9),(.45,bow-11),
                  (.23,bow-8),(.11,-9)])
    cut = stay([(.15,3),(.29,bow+4),(.51,bow+1),(.79,0),(.82,-4),
                (.73,-5),(.46,bow-6),(.30,bow-4)])
    g.plate(guide,[_rounded(g,inner,6),_rounded(g,cut,3.5)],4.35,6.95,'rd-facet',.46,3)
    for side in (-1,1):
        out = Y*side
        for q,r in ((guide,9.5),(tension,7.15)):
            g.ring(q+out*5.8,Y,r,3.25,3.3,finish,96,.68)
            g.ring(q+out*7.48,Y,r-1.42,3.25,.76,'rd-facet',96,.22)
            g.ring(q+out*7.86,Y,4.85,3.25,.52,'alloy',72,.16)
            socket_head(g,q+out*8,out,4.03,'rd-graphite' if side<0 else 'steel',star=model=='red')
    # Small turned-over chain keeper, outside the pitch circle of the wheel.
    if option['brand']!='Campagnolo' and model!='rival':
        x = -reach+2
        _plate(g,tension,[(x,-6),(x+1,-5),(x+1,3),(x,4),(x-1,3),(x-1,-5)],12,'rd-plate',.3)


def cage(g, guide, tension, lower, option):
    arm = tension-guide
    forward = arm.cross(Y).normalized()
    family = option['brand']
    _cage_plates(g,guide,tension,option)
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
        if option['shift']=='electronic':
            # The Orbit housing extends forward over the spring, ending
            # in a separate shallow flange rather than a large centre cap.
            g.ring(guide-Y*10,Y,26.6,20.1,5.8,'rd-plate',128,1.1,pi*.91,-1.45)
            g.ring(hub-Y*11,Y,15.5,11,2.3,'dark',80,1,span=pi*1.65,angle=.11)
            g.bolt(hub-Y*13,Y,4.2,'dark',-1)
            g.block(hub+Vector((15,-11,6)),(3.7,2,1.6),'crank-green',.5)
            g.tube([hub+Vector((x,-10,z)) for x,z in ((-7,18),(7,18),(18,11),(21,1),(20,-9))],
                   (2.2,3.4),'rd-plate',16,Y)
    if option['id']=='rival':
        g.ring(guide-Y*11,Y,25.6,18.5,6,'rd-lacquer',112,1.6,pi*1.04,-1.05)
    if family!='Shimano':
        # The clutch end bell is concentric with the guide pulley and
        # sits behind both link pins, inside the cage's outer bearing seat.
        g.ring(hub+Y*3,Y,20.5,14.4,8.4,'rd-plate',112,1.24)
        if option['id'] in ('red','force'):
            # A separate clutch shield follows the forward edge. The
            # small green window is on the folded side, not on the axle.
            flange = [(5,17),(15,16),(23,7),(22,-12),(12,-22),(-2,-23),
                      (-12,-20),(-5,-16),(10,-16),(16,-7),(15,6)]
            g.plate(hub,[_rounded(g,flange,3.75)],-13,-7,'rd-plate',1.25,4)
            g.block(hub+Vector((19,-13,2)),(2.3,1.2,5.1),'crank-green',.54)
        g.ring(hub+Y*3,Y,14.7,6.4,7.8,'rd-facet',112,1.35)
        if family=='Campagnolo':
            # The spring cap sits beside the exposed spoked upper cover.
            cast = [(-32,9),(-25,15),(-12,11),(3,-4),(4,-14),(-5,-18),(-24,-8)]
            vent = [(-21,8),(-16,7),(-6,-4),(-12,-6),(-23,1)]
            g.plate(hub,[_rounded(g,cast,4),_rounded(g,vent,2.5)],-13.5,-6,
                    'rd-facet' if option['id']=='chorus' else 'rd-graphite',.9,4)
            g.ring(guide-Y*5.3,Y,27.8,23.5,2.4,'rd-graphite',120,.62,pi*.93,-.53)
            for a in (-.46,.42,1.31,2.30):
                g.tube([guide-Y*5.6+radial(a-.26)*8,guide-Y*5.6+radial(a)*25],
                       [(1.38,2.3),(1.17,2.1)],'rd-graphite',24,Y)
    for offset in link_offsets(option):
        p = lower+offset
        g.rod(p-PIN_AXIS*5,p+PIN_AXIS*7,4.2,'rd-plate',64)


def pulley(g, p, n, option, phase=0):
    r = pitch_radius(n)
    polished = option['id']=='red' and n==14
    # Resolve the tip and root separately, with a modest chamfer for the
    # molded tooth cheeks and a narrower tooth belt than the support shell.
    d = 1.05 if option['id'] in ('red','force') else .98
    rows = []
    for i in range(n):
        for f,h in ((0,-3.68),(.06,-3.65),(.14,-3.39),(.21,-2.91),(.27,-2.13),
                    (.32,-1.26),(.37,.61),(.405,1.83),(.43,2.36),(.46,2.56),
                    (.50,2.58),(.54,2.56),(.57,2.36),(.595,1.83),(.63,.61),
                    (.68,-1.26),(.73,-2.13),(.79,-2.91),(.86,-3.39),(.94,-3.65))[::2 if g.overview else 1]:
            ray = radial(phase+(i+f)*tau/n)
            rows.append([p+ray*s+Y*y for s,y in ((r-6.5,-d),(r+h-.62,-d),
                         (r+h,-d*.55),(r+h,d*.55),(r+h-.62,d),(r-6.5,d))])
    g.loft(rows,'rubber' if option['id']=='rival' else 'ink',loop=True)
    count = 5 if polished or option['brand']=='Shimano' else 8 if option['brand']=='Campagnolo' else 6
    body = 'alloy' if polished else 'rd-plate'
    g.ring(p,Y,r-5.25,r-7.4,2.35,body,n*14,.43)
    if option['brand']=='Shimano' or option['id']=='rival':
        # The moulded pulleys have a deeper web and narrow kidney-shaped gaps,
        # unlike the exposed silver tension spider of RED.
        g.ring(p,Y,r-5.5,r-10.2,2.68,'rd-plate',112,.52)
        g.ring(p,Y,10.8,6.1,3.86,'rd-lacquer',112,.66)
    for i in range(count):
        a = i*tau/count+.14
        if polished:
            # RED's metal pulley spider has swept, milled blades.
            _plate(g,p,[(ray.x,ray.z) for ray in
                       (radial(a-.34)*6,radial(a-.17)*(r-6),radial(a+.36)*(r-5.8),
                        radial(a+.06)*(r-10),radial(a+.22)*8)],2.35,'steel',.4)
        elif option['brand']=='Shimano' or option['id']=='rival':
            path = [p+radial(a+t)*d for t,d in ((0,7),(.16,11),(.23,14.6),(.19,16))]
            g.tube(path,[(1.7,4.2),(1.4,2.85),(1.42,2.9),(1.1,4.1)],body,28,Y)
        else:
            v = p+radial(a)*6.6
            w = p+radial(a+.17)*(r-7.3)
            q = p+radial(a+.22)*(r-5.9)
            g.tube([v,w,q],[(1.5,2.65),(1.35,2),(1.36,2.7)],body,10)
    g.ring(p,Y,8.35,3.15,4.4,body,96,1)
    g.ring(p,Y,6.25,3.1,4.8,'alloy',96,.7)
    for side in (-1,1):
        g.ring(p+Y*side*2.31,Y,4.8,3.1,.85,'dark',80,.15)
        g.ring(p+Y*side*2.23,Y,7.3,6.1,.46,'rubber',96,.1)
