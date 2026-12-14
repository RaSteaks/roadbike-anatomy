"""Road front derailleur cages, braze-on hardware and their actuators."""
from math import cos, pi, sin
from config import BB
from lib.geom import X, Y, Z, Vector, Shape, curve, thread
from lib.materials import FINISH
from parts.crankset import pitch_radius


FINISH.update({
    'fd-enamel': ('1b1b1e', .38, .22),
    'fd-forged': ('343437', .64, .32),
    'fd-shell': ('29292c', .16, .43),
    'fd-satin': ('87868a', .80, .30),
    'fd-polish': ('c3c3c6', .80, .22),
})

MOUNT = Vector((20,20,33))
TAB = BB+Vector((-28,-50,102))+MOUNT
SECTION = ((1,0),(.96,.57),(.72,.88),(.40,1),(-.37,1),(-.78,.88),
           (-.98,.56),(-1,0),(-.96,-.60),(-.60,-.94),(.42,-1),(.85,-.79))


def front_position(outer, option):
    return outer+Vector((-28,0,pitch_radius(option['rings'][0])+5))


def frame_tab(parent, shell):
    g = Shape(parent)
    # The slot stays on a shared datum. Its two feet are made to reach the
    # actual seat tube surface of each frame profile.
    origin = Vector(parent['origin_mm'])
    for height in (-11,11):
        foot = TAB+Z*height
        for dx in (21,29,36):
            point = foot-X*dx-Y*27
            hit, location, normal, _ = shell.ray_cast((point-origin)*.001,Y)
            if hit:
                surface = origin+location*1000
                heel = surface-normal*2
                cast(g,[foot+Y*4.6,foot+Y*8-X*2,foot+Y*10-X*10,heel],
                     [(3.5,2),(4.8,2.1),(5.2,2.4),(5.4,3.5)],'fd-forged',Z)
                g.rod(surface-normal,surface+normal*3.5,4.6,'fd-forged',20)
                g.bolt(surface+normal*3.5,normal,3.1,'fd-satin')
                break
    slot = ((-2.7,2.75),(-2.7,5.8),(-2,6.45),(2,6.45),(2.7,5.8),(2.7,2.75))
    rows = []
    # A slotted, radiused washer can seat anywhere between the slot ends.
    for s in (1,-1):
        for i in range(25):
            a = (i/24)*pi if s==1 else pi+(i/24)*pi
            rows.append([TAB+X*d+Y*(r*cos(a))+Z*(s*11.5+r*sin(a)) for d,r in slot])
    g.loft(rows,'fd-forged',loop=True)
    g.finish('MESH_front-derailleur-braze-on')


def front_connector(p, option):
    brand = option['brand']
    if option['shift'] == 'mechanical':
        return p+Vector({'Shimano': (13,11,47), 'SRAM': (-17,12,51),
                         'Campagnolo': (-12,13,62)}[brand])
    return p+Vector({'Shimano': (-21,11,39), 'SRAM': (-29,6,53),
                     'Campagnolo': (19,2,51)}[brand])


def front_battery(g, p, option):
    q = front_connector(p,option)
    if option['brand'] == 'SRAM':
        case(g,q,[(-3,0,-15,10,11),(-3,0,-12,13,13),(-3,0,13,13,13),
                  (-2,0,17,11,12),(-1,0,18,8,10)],'black')
        for side in (-1,1):
            g.tube([q+Y*side*10-Z*13+X*5,q+Y*side*10+Z*15+X*5],(1.2,2),'dark',12,Y)
        g.block(q-X*2+Z*19,(16,16,3),'ink',1.4)
        g.block(q-X*8-Y*11+Z*13,(8,4,4),'dark',.8)
    else:
        case(g,q,[(4,0,-15,9,9),(5,0,-12,10,11),(7,0,10,10,11),
                  (5,0,15,11,11),(1,0,17,7,9)],'black')
        g.tube([q-Z*12+Y*8,q+X*3+Y*10+Z*7,q+Y*10+Z*16],(1.2,1.7),'dark',12)
        g.block(q+X*3+Z*18,(20,14,3),'ink',1.2)


def front_mech(g, p, option):
    mounting(g,p,option)
    links(g,p,option)
    drive(g,p,option)
    outer_plate(g,p,option)
    inner_plate(g,p,option)


def mounting(g,p,option):
    # Keep the height slot on the frame. Only the bolt and its curved
    # backing seat follow a different chainring diameter when swapping groups.
    mount = p+MOUNT
    seat = mount-X*7
    cast(g,[seat-Z*10,seat-Z*7,seat+Z*6,seat+Z*10],
         [(3,4.5),(4.3,6),(4.3,6),(3.1,4.8)],'fd-forged',X)
    g.rod(mount-X*8,mount+X*6,2.45,'fd-satin',20)
    g.lathe(mount,X,[(2.7,2.6),(2.7,6.6),(3.3,7.1),(5.2,6.6),(6.3,5),(6.3,2.6)],
            'fd-satin',28)
    g.bolt(mount+X*7.4,X,4.8,'fd-polish')
    cast(g,[seat-Y*2,seat-X*5-Y*7,p+Vector((-4,13,34)),p+Vector((-6,5,36))],
         [(4,6),(5.3,7.1),(7.2,6.8),(6,5.2)],'fd-enamel',Z)
    if option['brand']=='SRAM' and option['shift']=='electronic':
        q = seat-Z*8-X*1.5
        cast(g,[q-Y*5,q,q+Y*3-X*2],[(3,4),(4,4.3),(4.2,3.5)],'fd-forged',Z)
    else:
        q = seat+Z*6-Y*5
        g.rod(q+Y*6,q-Y*5,1.5,'fd-satin',12)
        g.bolt(q-Y*5,Y,2.5,'fd-polish',-1)
    if option['id']=='rival':
        # The chain spotter shares the mounting bolt and stays inside the
        # small ring even when the cable arm rotates.
        start = mount+X*7
        cast(g,[start,start+Vector((9,-2,-13)),p+Vector((32,14,-9)),p+Vector((36,14,-28))],
             [(3.7,2.4),(3.7,2.3),(3.45,2),(2.65,1.45)],'black',X)
        g.bolt(start-X*2,X,3.4,'steel',-1)


def links(g,p,option):
    # The outboard link sweeps forward at the cage. The second link sits
    # closer to the frame, on separate pin axes, clear of the upper chain.
    brand = option['brand']
    a = p+Vector((-5,3,36))
    b = p+Vector((5,-7,17))
    linkage(g,a,b,brand,option['shift']=='mechanical')
    linkage(g,a+Vector((2,11,-2)),b+Vector((1,15,-1)),brand,False,inner=True)


def drive(g,p,option):
    pivot = p+Vector((-5,6,34))
    if option['shift']=='mechanical':
        if option['brand']=='Shimano':
            toggle(g,p,pivot,option)
        else:
            cable_lever(g,p,pivot,option)
    elif option['brand']=='Shimano':
        di2_case(g,p,pivot,option)
    else:
        wireless_case(g,p,pivot,option)


def outer_plate(g,p,option):
    # The upper lip forms the heel of the lower pivot. Narrow the tail and
    # raise the lower edge to reveal the deeper stamped plate behind it.
    brand = option['brand']
    mechanical = option['shift']=='mechanical'
    windows = ()
    if brand=='Campagnolo':
        outer = [(-60,-27,-24),(-53,-24,-19),(-30,-13,-6),(-14,-6,2),(-6,-3,8),
                 (0,-2,16),(13,-1,16),(19,1,12),(27,4,10),(37,8,12),(43,11,14)]
        mat = 'fd-enamel'
    elif brand=='SRAM':
        outer = [(-60,-28,-24),(-51,-23,-16),(-26,-10,1),(-8,-4,13),
                 (0,-2,17),(15,-1,16),(18,-1,13),(31,5,12),(43,11,14)]
        mat = 'fd-polish' if mechanical else 'fd-forged'
    else:
        outer = [(-60,-28,-24),(-53,-23,-17),(-32,-11,-4),(-16,-4,4),
                 (-6,-1,10),(-1,0,16),(13,1,16),(19,1,13),(27,3,12),
                 (31,7,12),(38,9,12),(43,11,14)]
        # The 105 pair shares a bright stamped outer plate. Its taller
        # actuator on the Di2 version is separate from this chain guide.
        if option['id'] in ('105','105-di2'):
            mat = 'fd-polish'
        else:
            windows = ((20,29,.23,.63),)
            mat = 'fd-enamel'
    plate(g,p,outer,-1,mat,windows)
    if brand=='SRAM' and not mechanical:
        # Faceted ridge and contrasting crest of the AXS cage.
        plate(g,p-Y*.52,[(-34,-11,-10),(-27,-9,-5),(-4,0,10),(21,10,11)],-1,'black',(),.32)
        plate(g,p-Y*.85,[(-18,4,5),(-11,5,10),(2,12,16),(8,14,16)],-1,'fd-satin',(),.28)
    elif brand=='Campagnolo':
        plate(g,p-Y*.58,[(-12,0,1),(-3,1,6),(11,2,9),(20,5,7)],-1,'fd-forged',(),.3)
    elif brand=='Shimano' and mat=='fd-polish':
        plate(g,p-Y*.65,[(-48,-18,-17),(-31,-9,-6),(-9,0,5),(8,5,9),(29,8,10)],
              -1,'fd-satin',(),.28)
    # Rolled-over nose meets the inside plate above the chain.
    nose = p+Vector((41,0,12))
    cast(g,[nose-Y*8,nose-Y*5+Z*1.6,nose+Y*5+Z*1.6,nose+Y*8],
         [(2.4,1.7),(3.4,1.2),(3.4,1.2),(2.7,1.8)],mat,X)


def inner_plate(g,p,option):
    inner = [(-60,-29,-24),(-54,-31,-19),(-44,-27,-13),(-31,-22,-5),(-16,-17,2),
             (-2,-15,10),(4,-15,16),(12,-14,16),(24,-11,13),(35,-7,14),(42,0,15),(44,10,14)]
    brand = option['brand']
    if brand=='Shimano':
        windows = ((-49,-42,.18,.56),(-37,-26,.21,.50),(-21,-4,.20,.61),(10,23,.25,.54))
    elif brand=='SRAM':
        windows = ((-38,-12,.31,.80),(-6,9,.31,.78))
    else:
        windows = ((-14,-3,.55,.84),)
    dark = brand=='SRAM' and option['shift']=='electronic'
    plate(g,p,inner,1,'fd-enamel' if dark else 'fd-polish',windows)
    tail = p+Vector((-56,0,-26))
    cast(g,[tail-Y*8,tail-Y*4-Z*1,tail+Y*4-Z*1,tail+Y*9],
         [(2.5,2.8),(2.4,2.2),(2.4,2.2),(2.5,3.4)],'fd-forged',X)
    g.bolt(tail-Y*8.3,Y,2.6,'fd-satin',-1)
    if option['shift']=='mechanical':
        plate(g,p-Y*.9,[(-31,-14,-8),(-26,-13,-5),(-15,-10,-2),(-4,-8,2),(5,-7,3)],
              1,'black',(),.68)


def plate(g,p,profiles,side,mat,windows,thickness=1.02):
    # March two surfaces along the stamp. At each window the middle band
    # opens up over a radiused corner and its two edges turn into the sheet.
    profile = curve(profiles,3)
    rows = [(row,.27,.66,None) for row in profile if not any(a<=row.x<=b for a,b,_,_ in windows)]
    for a,b,v0,v1 in windows:
        # Place the corner samples explicitly so the punch radius is
        # independent of the spacing of the stations defining the blank.
        for d,rise in ((0,1.15),(.15,.58),(.58,.15),(1.15,0)):
            for x in (a+d,b-d):
                i = next(i for i,row in enumerate(profile) if row.x>=x)
                left,right = profile[i-1],profile[i]
                row = left.lerp(right,(x-left.x)/(right.x-left.x))
                inset = min(rise/(row.z-row.y),(v1-v0)*.43)
                rows.append((row,v0+inset,v1-inset,a))
    points,cells = [],[]
    last_open = None
    for (x,lo,hi),start,end,opening in sorted(rows,key=lambda item:item[0].x):
        span = (7.25 if side<0 else 7.75)+.7*(abs(x)/60)**2
        section = []
        for v in (0,.08,start-.06,start,end,end+.06,.92,1):
            flange = -.48*(max(0,1-8*v)+max(0,8*v-7))
            crown = .47*sin(pi*v)+.25*sin(pi*v)**9
            if opening is not None and v in (start,end):
                crown += .46
            section.append(p+Vector((x,side*(span+crown+flange),lo+(hi-lo)*v)))
        i = len(points)
        if i:
            for j in range(7):
                if j==3 and opening is not None and opening==last_open:
                    continue
                cells.append((i+j-8,i+j,i+j+1,i+j-7))
        points.extend(section)
        last_open = opening

    if mat not in g.keys:
        g.keys.append(mat)
    before = len(g.faces)
    n = len(points)
    base = len(g.verts)
    for face in (-1,1):
        g.verts.extend(q+Y*face*thickness/2 for q in points)
    boundary = set()
    for cell in cells:
        corners = tuple(base+j for j in cell)
        g.faces.extend((corners,tuple(v+n for v in reversed(corners))))
        for a,b in zip(corners,corners[1:]+corners[:1]):
            if (b,a) in boundary:
                boundary.remove((b,a))
            else:
                boundary.add((a,b))
    g.faces.extend((a,b,b+n,a+n) for a,b in sorted(boundary))
    g.indices.extend([g.keys.index(mat)]*(len(g.faces)-before))


def cast(g, path, widths, mat, ref):
    # Angular section roll-off distinguishes the die-cast webs from the
    # circular pins and from the thin-walled formed cage below them.
    rows = []
    for i,(p,(a,b)) in enumerate(zip(path,widths)):
        tangent = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        cross = tangent.cross(ref).normalized()
        perpendicular = cross.cross(tangent).normalized()
        rows.append([p+perpendicular*(a*u)+cross*(b*v) for u,v in SECTION])
    g.loft(rows,mat)


def case(g, p, sections, mat):
    g.loft([[p+Vector((x+a*u,y+b*v,z)) for u,v in SECTION] for x,y,z,a,b in sections],mat)


def linkage(g, a, b, brand, mechanical, inner=False):
    axis = 6.3 if inner else 8.6
    for q,r in ((a,4 if inner else 5.2),(b,3.6 if inner else 4.1)):
        g.ring(q,X,r,2.1,axis*2,'fd-enamel',24,.7)
        g.rod(q-X*axis,q+X*axis,2.28,'steel',18)
        for side in (-1,1):
            g.ring(q+X*(axis+.32)*side,X,3.1,1.65,1.2,'alloy',22,.25)
            g.rod(q+X*axis*side,q+X*(axis+.91)*side,1.45,'ink',8)
    mid = a.lerp(b,.49)
    if mechanical and brand=='Shimano':
        for side in (-1,1):
            cast(g,[a+X*side*5,mid+X*side*7-Y*2,b+X*side*5],
                 [(2.2,4.2),(2.7,4.5),(1.9,3.5)],'fd-enamel',X)
    elif inner:
        cast(g,[a,mid+Y*1.8,b],[(4.2,3.2),(4.8,3.8),(4,3)],'fd-forged',X)
    elif brand=='SRAM':
        cast(g,[a,mid-X*3,b],[(5.8,4.5),(5,4.3),(7.8,3.1)],'fd-enamel',X)
        if not mechanical:
            # Offset limit screws sit on a diagonal cheek above the hinge.
            cast(g,[b+Z*4,mid+Vector((6,-5,1)),a+Vector((20,-6,-1))],
                 [(4,3),(5.1,3.5),(3.2,2.7)],'fd-forged',Z)
            for center in (mid+Vector((5,-8,0)),mid+Vector((11,-6,5))):
                g.ring(center,Y,2.85,1.9,2.5,'fd-enamel',18)
                g.bolt(center-Y,Y,1.95,'fd-satin',-1)
    elif brand=='Campagnolo':
        cast(g,[a,mid-X*2,b],[(5.2,4),(9.3,4.3),(6.6,3.3)],'fd-enamel',X)
        g.tube(thread(b-X*4,X,4.3,8,4,14),.53,'fd-satin',6)
    else:
        cast(g,[a,a.lerp(mid,.38)-Y*2,mid-Y*3,b],
             [(6,4.4),(6.6,3.4),(6.5,3.7),(6.4,3.4)],'fd-enamel',X)


def di2_case(g,p,base,option):
    q = base+Z*8
    variant = option['id']
    size = {'dura-ace': (16.3,10.2,18),'ultegra': (17,11.2,20),'105-di2': (16,11.7,27)}[variant]
    a,b,h = size
    slope = 4 if variant=='ultegra' else 1
    case(g,q,[(-1,0,-6,a*.85,b*.72),(0,0,-2,a,b),(-1,-.5,h*.38,a*.99,b*.96),
              (-slope,1,h*.88,a*.91,b*.83),(-slope,2,h*.96,a*.81,b*.74),
              (1-slope,2,h,a*.71,b*.65)],'fd-forged' if variant=='ultegra' else 'fd-shell')
    case(g,q,[(-1,0,-6.5,a*.84,b*.74),(0,0,-3,a*1.01,b*1.01),(0,0,-1.8,a,b)],'fd-enamel')
    # Sloped shoulder with a raised seam and a return lip on the cover.
    cast(g,[q+Vector((a*.58,-b,-2)),q+Vector((a*.48,-b*.85,h*.59)),
            q+Vector((a*.40,-b*.54,h*.94)),q+Vector((a*.37,b*.62,h*.94))],
         [(1.4,1.1),(1.35,1.2),(1.2,1.1),(1,1)],'fd-enamel',X)
    g.block(q+Vector((a*.78,3,-6)),(9,11,16),'fd-enamel',2.4)
    port = front_connector(p,option)
    cast(g,[q+X*(-10)+Y*4,port-X*2,port+X*2],[(3,4),(3.5,4.6),(3,4)],'dark',Z)
    g.ring(port,X,3.3,1.55,3.4,'black',20)
    g.ring(port+X*2,X,3.45,1.6,1.1,'fd-enamel',24,.25)
    stop = q+Vector((a*.78,-3,-10))
    g.ring(stop,Y,3.6,2.3,3.8,'fd-forged',24)
    g.bolt(stop-Y*1.8,Y,2.55,'fd-satin',-1)


def toggle(g,p,base,option):
    end = front_connector(p,option)
    q = base+Z*13+Y*2
    case(g,q,[(-1,0,-5,13,6.6),(0,0,-2,15,7.6),(-2,1,5,14,7.2),
              (-3,1,9,9,6)],'black')
    cast(g,[base-Y*1,q+X*8-Y*3,end],[(5,4.8),(4.4,4.6),(3.8,3.3)],'dark',X)
    g.block(base+Vector((-4,-3,-7)),(15,9,8.5),'fd-forged',1.5)
    for d in (-1,1):
        stop = base+Vector((-4+d*3.4,-7,-7))
        g.rod(stop+Y*3,stop-Y*1.4,1.55,'steel',14)
        g.bolt(stop-Y*1.4,Y,2.4,'alloy',-1)
    eccentric(g,end,Y)
    g.tube(thread(base-X*4.3+Z*2,X,3.65,8.5,4,18),.46,'steel',6)


def eccentric(g,p,axis):
    # The cable seat is offset from the center of the stamped fixing cam.
    g.ring(p+Z*1.05,axis,4.7,2.25,2.9,'dark',24,.55)
    g.ring(p-axis*1.35,axis,3.75,2.15,1.3,'alloy',24)
    g.bolt(p-axis*2.2,axis,2.9,'steel',-1)


def cable_lever(g,p,base,option):
    end = front_connector(p,option)
    cast(g,[base-Y*1,base+Z*12-X*4,base+Z*21-X*8,end],
         [(5.8,5.9),(4.4,4.5),(3.55,3.9),(3.6,3.9)],'ink',Y)
    g.tube(thread(base-X*5,X,4.15,10,4,18),.52,'steel',6)
    eccentric(g,end,Y)


def wireless_case(g,p,base,option):
    sram = option['brand']=='SRAM'
    q = base+Z*(16 if sram else 17)
    if sram:
        # Force D2 has a squarer crown. RED's leading edge tapers back
        # to the same removable AXS battery rails.
        crown = [(-2,0,17,17,12),(-3,1,21,16,11),(-4,1,22,14,10)]
        if option['id']=='force':
            crown = [(0,0,16,19,12),(-1,1,20,18,11),(-2,1,21,15,10)]
        case(g,q,[(0,-1,-16,13,8),(2,-1,-12,18,11),(0,-1,-4,20,13),*crown],'fd-shell')
        cast(g,[q+Vector((-8,-10,20)),q+Vector((-11,-13,4)),q+Vector((-6,-12,-5))],
             [(8,2),(10,2),(7,1.3)],'fd-enamel' if option['id']=='red' else 'fd-forged',X)
        button = q+Vector((15,-9,-1))
        g.block(button,(5,6,14),'black',1.4)
        g.block(button-Y*3+Z*2,(2,1.5,4.2),'screen',.5)
        g.block(button-Y*3-Z*4,(3,1.6,3),'fd-forged',.6)
        g.tube(thread(base-X*5+Y*3+Z*3,X,3.9,10,4,18),.46,'alloy',6)
    else:
        case(g,q,[(-1,0,-20,15,9),(-2,-1,-16,18,12),(-3,-2,1,21,14),
                  (-5,0,17,19,13),(-5,1,21,16,10)],'fd-shell')
        case(g,q,[(-2,-2,-8,19,13),(-3,-2,-5,21,14.4),
                  (-4,-2,5,20.9,14),(-4,-2,7,20,13.6)],'fd-forged')
        for z in (-3,8):
            g.tube([q-X*18+Z*z,q-X*19-Y*5+Z*(z+1),q-X*8-Y*11+Z*(z+2)],
                   (.5,1.3),'ink',10,X)
        g.block(q-X*14-Y*12+Z*12,(5,2,3),'dark',.75)
    socket = front_connector(p,option)
    g.block(socket+X*(8 if sram else -6)-Z*1,(6,16,21),'dark',2.5)
