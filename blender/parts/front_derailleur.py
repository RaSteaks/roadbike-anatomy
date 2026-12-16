"""Road front derailleur cages, braze-on hardware and their actuators."""
from math import cos, pi, sin
from config import BB
from lib.geom import X, Y, Z, Vector, Shape, curve, thread
from lib.materials import FINISH
from parts.crankset import pitch_radius, socket_head, sculpted_loft


FINISH.update({
    'fd-blue': ('343846',.62,.28),
    'fd-print': ('eeeeee',.24,.29),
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
        return p+Vector({'Shimano': (14,10,47), 'SRAM': (-9,5,40),
                         'Campagnolo': (-10,3,60)}[brand])
    return p+Vector({'Shimano': (-16,9,42), 'SRAM': (-21,3,52),
                     'Campagnolo': (19,2,51)}[brand])


def front_battery(g, p, option):
    q = front_connector(p,option)
    if option['brand'] == 'SRAM':
        case(g,q,[(-3,-2,-16,10,10),(-3,-2,-14,11,12),(-3,-2,13,11,12),
                  (-2,-2,17,10,11),(-1,-2,18,8,10)],'black')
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
    socket_head(g,mount+X*6.64,X,4.75,'fd-polish')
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
        start = mount+X*6
        guide = [(23,37),(32,38),(35,33),(35,19),(36,4),(37,-9),
                 (36,-16),(38,-19),(40,-45),(32,-45),(29,-19),
                 (30,-13),(29,5),(28,27),(23,29)]
        g.plate(p,[guide],12.4,16.8,'fd-enamel',.98,4)
        g.rod(start+Y*2,start-Y*7,3.85,'fd-forged',48)
        socket_head(g,start-Y*7,-Y,3.32,'steel',star=True)


def links(g,p,option):
    # The outboard link sweeps forward at the cage. The second link sits
    # closer to the frame, on separate pin axes, clear of the upper chain.
    brand = option['brand']
    # The line between pivot centres sets the apparent offset of the
    # motor over the cage. Keep the shoes below the housing seam.
    top,foot = {
        'dura-ace': ((0,-5,42),(8,-8,19)),
        'ultegra': ((0,-5,41),(8,-8,19)),
        '105-di2': ((-2,-2,38),(4,-7.6,19)),
        '105': ((4,-1,37),(7,-7,19)),
        'red': ((5,-6,37),(8,-8.4,20)),
        'force': ((4,-5,36),(8,-8,20)),
        'rival': ((1,-1,30),(6,-7.1,18)),
        'record': ((1,-4,33),(7,-8,18)),
        'chorus': ((0,1,36),(6,-7.5,18)),
    }[option['id']]
    a,b = p+Vector(top),p+Vector(foot)
    linkage(g,a,b,brand,option['shift']=='mechanical')
    linkage(g,a+Vector((2,11,-2)),b+Vector((1,15,-1)),brand,False,inner=True)


def drive(g,p,option):
    pivot = p+Vector((-5,6,34))
    if option['id']=='105':
        pivot = p+Vector((4,1,35))
    elif option['brand']=='SRAM' and option['shift']=='electronic':
        pivot = p+Vector((5,-1,33))
    if option['shift']=='mechanical':
        if option['brand']=='Shimano':
            toggle(g,p,pivot,option)
        else:
            cable_lever(g,p,pivot,option)
    elif option['brand']=='Shimano':
        di2_case(g,p,pivot,option)
    else:
        wireless_case(g,p,pivot,option)


# Blank profiles in the installed chain plane. The last two dimensions at
# each station are the trimmed lower and upper edges of the stamping. The
# return bridge goes around the chain only at the first and last stations.
OUTER = {
    'dura-ace': [(-57,-39,-37),(-50,-36,-30),(-35,-29,-19.5),(-20,-13.8,-4.7),
                 (-5,-3,9.7),(0,-.2,16),(14,2,17),(20,5,16),(24,12,15),(29,13,15)],
    'ultegra': [(-57,-39,-36),(-50,-36,-30),(-34,-28,-18),(-18,-13,-3.6),
                (-6,-4,9.6),(0,-1,16),(14,2,17),(19,4,16),(24,11,15),(30,12,14)],
    '105-di2': [(-57,-32,-29),(-51,-28,-20),(-34,-14,-7),(-16,-5,5),(-4,-2,13),
                (0,-1,17),(14,0,17),(19,5,13),(25,9,14),(30,11,14)],
    '105': [(-69,-32,-30),(-57,-30,-24),(-34,-15,-9),(-14,-6,4),(-5,-2,11),
            (0,0,17),(13,1,16),(21,5,12),(29,9,13),(39,11,14)],
    'red': [(-62,-31,-28),(-52,-26,-20),(-26,-11,-1),(-6,-4,12),(1,-3,17),
            (15,-2,16),(22,3,13),(30,10,13),(34,12,14)],
    'force': [(-64,-31,-28),(-52,-26,-19),(-29,-14,-3),(-11,-6,10),(0,-4,17),
              (14,-3,16),(23,1,13),(30,8,13),(35,11,14)],
    'rival': [(-61,-37,-35),(-53,-34,-27),(-31,-18,-9),(-8,-5,10),(-4,-4,16),
              (13,0,17),(22,4,14),(30,7,12),(36,10,13)],
    'record': [(-63,-32,-28),(-55,-30,-21),(-33,-18,-9),(-12,-12,0),(-4,-10,7),
               (2,-9,16),(12,-7,16),(17,-4,11),(22,4,7)],
    'chorus': [(-64,-24,-20),(-56,-22,-17),(-34,-14,-8),(-12,-7,0),(-3,-5,6),
               (1,-5,16),(11,-4,16),(16,-1,7),(20,2,4)],
}

# The polished backing plate is visible under the outer guide. On AXS
# the lower rail turns up into the leading edge with a single long slot.
INNER = {
    'dura-ace': [(-54,-39,-32),(-39,-40,-28),(-28,-32,-18),(-16,-22,-8),(-2,-14,2),
                 (13,-8,17),(21,-5,17),(27,1,17),(30,10,16)],
    'ultegra': [(-54,-39,-32),(-38,-40,-27),(-29,-32,-18),(-17,-22,-9),(-2,-14,2),
                (14,-8,17),(22,-5,17),(28,1,17),(31,10,16)],
    '105-di2': [(-55,-32,-23),(-45,-35,-18),(-32,-28,-10),(-18,-21,0),(-2,-15,11),
                (13,-14,16),(22,-11,15),(27,-2,15),(30,10,14)],
    '105': [(-61,-32,-26),(-45,-36,-18),(-31,-27,-9),(-12,-19,1),(5,-15,14),
            (19,-14,16),(30,-11,14),(37,-3,13),(40,9,14)],
    'red': [(-60,-31,-27),(-42,-32,-20),(-28,-26,-12),(-12,-22,-1),(6,-18,12),
            (18,-15,15),(29,-3,14),(35,10,14)],
    'force': [(-62,-31,-26),(-45,-34,-21),(-31,-27,-13),(-13,-21,-3),(5,-18,13),
              (20,-16,16),(30,-5,13),(36,10,14)],
    'rival': [(-57,-37,-33),(-36,-34,-17),(-15,-21,-4),(3,-14,11),
              (22,-10,13),(31,-7,11),(37,8,13)],
    'record': [(-60,-32,-26),(-44,-32,-16),(-24,-25,-7),(-3,-18,3),
               (20,-14,10),(29,-7,13),(32,7,14)],
    'chorus': [(-59,-25,-20),(-52,-30,-16),(-39,-30,-11),(-21,-21,-4),(-3,-17,6),
               (13,-15,12),(21,-12,11),(25,-5,12),(26,8,13)],
}

# Rivet axes sit below the return strand, never across the chain slot.
TAIL = {'dura-ace':(-52,-32.4),'ultegra':(-52,-32.4),'105-di2':(-49,-25),
        '105':(-55,-29),'red':(-53,-28),'force':(-46,-28),
        'rival':(-53,-33),'record':(-51,-28),'chorus':(-52,-23)}


def outer_plate(g,p,option):
    model = option['id']
    outer = OUTER[model]
    mat = {'ultegra':'fd-blue','105':'fd-polish','105-di2':'fd-polish',
           'rival':'fd-polish','red':'fd-forged','force':'fd-forged'}.get(model,'fd-enamel')
    plate(g,p,outer,-1,mat,())
    if not g.overview:
        # The rolled front edge follows the formed sheet. It is raised
        # above the guide and folds inward at the nose, clear of the chain.
        if model in ('dura-ace','ultegra'):
            shoulder = [(10,3.5),(16,5),(20,7),(22,12),(26,13.5),(28,13.5)]
            g.tube(curve([p+Vector((x,-8.2,z)) for x,z in shoulder],6),
                   (.55,.65),'fd-satin',24,Y)
            g.plate(p,[[(-55,-39),(-45,-38),(-40,-31),(-45,-27),(-56,-36)]],
                    -8.9,-7.53,mat,.32,3)
        elif model in ('105','105-di2'):
            fold = [(7,1.3),(13,1.4),(18,3),(23,8),(26,9.3)]
            g.tube(curve([p+Vector((x,-8.4,z)) for x,z in fold],5),
                   (.58,.95),'fd-polish',28,Y)
        elif model in ('red','force'):
            g.plate(p,[[(1,16),(16,16),(26,12),(20,8),(12,9),(4,11)]],
                    -8.75,-7.6,'fd-forged',.31,3)
            g.tube([p+Vector((x,-8.4,z)) for x,z in ((2,15.7),(15,15.8),(25,12))],
                   (.73,.88),'fd-enamel',28,Y)
    if model in ('dura-ace','ultegra','105','105-di2'):
        edge = [(x,lo-.46,lo+min(1.24,(hi-lo)*.6)) for x,lo,hi in outer[1:-1]]
        plate(g,p+Y*.32,edge,-1,'fd-satin',(),.68)
    elif model=='red':
        plate(g,p-Y*.49,[(-49,-22,-17),(-25,-9,-1),(-4,1,9),(20,10,11)],-1,'fd-enamel',(),.42)
        plate(g,p-Y*.69,[(-20,0,2),(-11,4,9),(1,11,15),(6,14,16)],-1,'fd-polish',(),.42)
    elif model=='force':
        plate(g,p-Y*.52,[(-52,-25,-19),(-28,-13,-2),(-16,-6,5)],-1,'fd-enamel',(),.39)
        plate(g,p-Y*.73,[(-19,-6,-5),(-17,-2,4),(-16,4,5)],-1,'fd-satin',(),.29)
    elif model=='rival':
        plate(g,p-Y*.56,[(10,2,3),(16,4,14),(21,9,13),(25,10,11)],-1,'fd-satin',(),.34)
    else:
        plate(g,p-Y*.56,[(-10,-4,-3),(-4,-4,1),(12,-2,3),(16,0,1)],-1,'fd-forged',(),.3)
    x,lo,hi = INNER[model][-1]
    nose = p+Vector((x-1,0,12))
    if option['brand']=='Campagnolo':
        mat = 'fd-satin'
        cast(g,[p+Vector((14,-8,3)),p+Vector((24,-8,5)),nose-Y*8],
             [(2.2,3.6),(2.6,3.7),(2.5,2.2)],mat,Y)
    cast(g,[nose-Y*8,nose-Y*5+Z*1.6,nose+Y*5+Z*1.6,nose+Y*8],
         [(2.4,1.7),(3.4,1.2),(3.4,1.2),(2.7,1.8)],mat,X)


def plate_mark(mesh,p,option):
    from parts.lettering import project
    model = option['id']
    label,x,z,slope,width,height = {
        'dura-ace': ('DURA-ACE',-16,-6.25,.92,37,3.12),
        'ultegra': ('ULTEGRA',-15.7,-5.98,.91,34.2,3.11),
        '105-di2': ('105',-6,3.8,.57,19,4.3),
        '105': ('105',-6,3.8,.57,19,4.3),
        'red': ('RED',-8,7.35,.61,12,2.2),
        'force': ('SRAM',-32,-10,.66,18,3.15),
        'rival': ('RIVAL',2,6.5,.16,17,3.65),
        'record': ('CAMPAGNOLO',-26,-10,.49,29,2.34),
        'chorus': ('CHORUS',-23,-6.58,.35,27,2.58),
    }[model]
    center = p+Vector((x,0,z))
    tangent = (X+Z*slope).normalized()*40
    ink = 'fd-forged' if model in ('105','105-di2','rival','red') else 'fd-print'
    project(mesh,[center-tangent,center+tangent],label,'Arial Bold Italic',
            width,height,.5,.21,ink,'fd-mark',drive_only=True,lift=.27)


def inner_plate(g,p,option):
    model = option['id']
    inner = INNER[model]
    windows = {
        'dura-ace': ((-43,-35,.19,.47),(-26,-18,.22,.41),(-15,-1,.22,.62)),
        'ultegra': ((-43,-35,.18,.49),(-27,-19,.2,.48),(-16,-2,.22,.63)),
        '105-di2': ((-42,-36,.25,.49),(-30,-20,.25,.44),(-14,-1,.22,.39)),
        'red': ((-45,-7,.33,.84),),
        'force': ((-44,-7,.34,.81),),
        'rival': ((-46,-15,.48,.79),),
    }.get(model,())
    dark = model in ('red','force')
    plate(g,p,inner,1,'fd-enamel' if dark else 'fd-polish',windows)
    tx,tz = TAIL[model]
    tail = p+Vector((tx,0,tz))
    cast(g,[tail-Y*8,tail-Y*4-Z*1,tail+Y*4-Z*1,tail+Y*9],
         [(2.5,2.8),(2.4,2.2),(2.4,2.2),(2.5,3.4)],'fd-forged',X)
    side = 1 if model in ('dura-ace','ultegra') else -1
    g.ring(tail+Y*8.15*side,Y,3.15,1.7,1.6,'fd-forged',64,.28)
    socket_head(g,tail+Y*9*side,Y*side,2.43,'fd-satin',star=option['brand']=='Campagnolo')
    # Track the interpolated blank, including the depression below the
    # fixing tab, so the folded bead cannot leave the edge along a bend.
    bead = [(x,lo+.45,lo+1.65) for x,lo,hi in curve(inner,3)[2:-2]]
    plate(g,p+Y*.55,bead,1,'fd-forged' if dark else 'fd-satin',(),.36)
    if not g.overview and model in ('dura-ace','ultegra','105','105-di2'):
        # Pressed rim around the inspection apertures, on the chain side.
        profile = curve(inner,7)
        for left,right,low,high in windows:
            path = []
            for i in range(81):
                a = i*pi/40
                x = (left+right)*.5+((right-left)*.5+.65)*cos(a)
                j = next(k for k,row in enumerate(profile) if row.x>=x)
                u,v = profile[j-1],profile[j]
                r = u.lerp(v,(x-u.x)/(v.x-u.x))
                t = (low+high)*.5+(high-low)*.6*sin(a)
                path.append(p+Vector((x,7.65+.7*(abs(x)/60)**2,r.y+(r.z-r.y)*t)))
            g.tube(path,(.48,.42),'fd-satin',12,Y)
    if model=='105':
        plate(g,p-Y*.9,[(-46,-30,-20),(-26,-17,-9),(-14,-13,-3),(4,-11,4),(14,-6,3)],
              1,'black',(),.68)


def plate(g,p,profiles,side,mat,windows,thickness=1.02):
    # March two surfaces along the stamp. At each window the middle band
    # opens up over a radiused corner and its two edges turn into the sheet.
    profile = curve(profiles,3 if g.overview else 7)
    rows = [(row,.27,.66,None) for row in profile if not any(a<=row.x<=b for a,b,_,_ in windows)]
    for a,b,v0,v1 in windows:
        # Place the corner samples explicitly so the punch radius is
        # independent of the spacing of the stations defining the blank.
        radius = min(2.9,(b-a)*.38)
        steps = 4 if g.overview else 10
        for j in range(steps+1):
            angle = pi*.5*j/steps
            d = radius*(1-cos(angle))
            inset = (v1-v0)*.475*(1-sin(angle))
            for x in (a+d,b-d):
                i = next(i for i,row in enumerate(profile) if row.x>=x)
                left,right = profile[i-1],profile[i]
                row = left.lerp(right,(x-left.x)/(right.x-left.x))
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
    sculpted_loft(g,rows,(mat,)*len(SECTION))


def case(g, p, sections, mat):
    # Flat cover faces with a short corner radius; interpolating a full
    # ellipse here hides both the seams and the machined shoulders.
    profile = [(-1,-.69),(-.93,-.91),(-.77,-1),(.72,-1),(.93,-.91),(1,-.67),
               (1,.67),(.93,.91),(.72,1),(-.76,1),(-.95,.89),(-1,.64)]
    rows = [[p+Vector((x+a*u,y+b*v,z)) for u,v in profile] for x,y,z,a,b in sections]
    sculpted_loft(g,rows,(mat,)*len(profile))


def linkage(g, a, b, brand, mechanical, inner=False):
    axis = 6.3 if inner else 8.6
    for q,r in ((a,4 if inner else 5.2),(b,3.6 if inner else 4.1)):
        g.ring(q,X,r,2.1,axis*2,'fd-enamel',72,.7)
        g.rod(q-X*axis,q+X*axis,2.28,'steel',56)
        for side in (-1,1):
            g.ring(q+X*(axis+.32)*side,X,3.1,1.65,1.2,'alloy',72,.25)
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
            # The diagonal cheek joins the hinge to the actuator housing.
            cast(g,[b+Z*4,mid+Vector((6,-5,1)),a+Vector((20,-6,-1))],
                 [(4,3),(5.1,3.5),(3.2,2.7)],'fd-forged',Z)
    elif brand=='Campagnolo':
        cast(g,[a,mid-X*2,b],[(5.2,4),(9.3,4.3),(6.6,3.3)],'fd-enamel',X)
        g.tube(thread(b-X*4,X,4.3,8,4,14),.53,'fd-satin',6)
    else:
        cast(g,[a,a.lerp(mid,.38)-Y*2,mid-Y*3,b],
             [(6,4.4),(6.6,3.4),(6.5,3.7),(6.4,3.4)],'fd-enamel',X)
        for side in (-1,1):
            cast(g,[a+X*side*7,mid+X*side*8-Y*2,b+X*side*7],
                 [(1,3),(1.1,2.8),(.86,3)],'fd-forged',X)
    if inner:
        g.tube(thread(b-X*4.5,X,4.01,9,6,12 if g.overview else 48),.63,'fd-satin',10)


def di2_case(g,p,base,option):
    # R9250/R8150 use a low saddle-shaped cover. The 105
    # actuator has a tall flat front face with an independent vertical cheek.
    model = option['id']
    tall = model=='105-di2'
    q = base+Vector((5,-4,7)) if tall else base+Vector((6,-5,10))
    a,b,h = {'dura-ace': (16.1,10.3,15.5),'ultegra': (16.6,10.6,16),'105-di2': (16.5,12.2,32)}[model]
    mat = 'fd-blue' if model=='ultegra' else 'fd-shell'
    case(g,q,[(-1,0,-8,a*.84,b*.72),(0,0,-5,a*.99,b*.96),(0,0,-2,a,b)],'fd-enamel')
    case(g,q,[(0,0,-2.15,a,b),(0,0,-1.2,a+.45,b+.37),(0,0,-.6,a+.45,b+.37)],'fd-forged')
    case(g,q,[(0,0,-.65,a,b),(-.4,0,1,a,b),(-1,0,h*.66,a*.98,b*.99),
              (-1,0,h-4,a*.92,b*.96),(-1,0,h-1,a*.86,b*.88),(-1,0,h,a*.78,b*.78)],mat)
    if tall:
        cover = [(-3,-6),(-4,26),(1,32),(11,29),(17,20),(17,-9),(12,-13),(7,-7)]
        g.plate(q,[cover],-13.2,7.9,'fd-enamel',1.1,4)
        g.block(q+Vector((9,-12.7,5)),(3.6,1.6,16),'fd-forged',.7)
    else:
        cheek = [(-a,1),(-a+1,9),(-a+4,10),(-4,10),(5,h),(10,h),
                 (13,11),(13,1),(7,0)]
        g.plate(q,[cheek],-11.7,-8.8,mat,.68,4)
        g.block(q+Vector((8,0,10)),(.85,18,9.6),'fd-enamel',.53)
        g.block(q+Vector((8,-10.8,6)),(.55,1.65,14.2),'fd-enamel',.23)
        for side in (-1,1):
            cheek = q+Vector((side*12,-6,-5))
            g.ring(cheek,X,4.4,2.15,3.8,'fd-enamel',64,.55)
            g.rod(cheek-X*2.2,cheek+X*2.2,2.07,'fd-satin',48)
    g.block(q+Vector((a*.79,1,-6)),(8,12,16),'fd-enamel',2.4)
    if not tall:
        # Thin ears straddle the exposed folding link, leaving daylight
        # around the spring instead of closing the front with the motor.
        for side in (-1,1):
            cast(g,[q+Vector((side*13,-4,-2)),q+Vector((side*14,-4,-10)),
                    q+Vector((side*12+1,-5,-20))],
                 [(3.4,4.4),(2.7,4.6),(2,2.6)],'fd-enamel',X)
    port = front_connector(p,option)
    g.ring(port,X,4.35,1.96,6,'black',80,.58)
    g.ring(port-X*3,X,4.6,2.35,1.45,'fd-enamel',72,.32)
    g.rod(port+X,port+X*3,1.85,'gold',48)
    if not g.overview:
        if tall:
            g.plate(q,[[(7,-8),(11,-11),(13,2),(13,18),(9,22),(6,17)]],
                    -14.1,-12.8,'fd-forged',.46,4)
            g.block(q+Vector((10,-14,7)),(2.5,.95,14),'fd-enamel',.45)
        else:
            # Rolled top hinge with visible metal journal and two circlips.
            journal = q+Vector((-1,-10,-2))
            g.rod(journal-X*12,journal+X*12,3.28,'fd-forged',88)
            g.rod(journal-X*8,journal+X*8,3.44,'fd-satin',88)
            for side in (-1,1):
                c = journal+X*10*side
                g.ring(c,X,4.72,2.38,3.8,'fd-enamel',88,.42)
                g.ring(c+X*1.95*side,X,3.87,2.7,.6,'fd-satin',88,.15)
        g.block(q+Vector((-1,b-.2,h*.5)),(a*1.35,h*.84,1.4),mat,.67,axis=Y)
        g.block(q+Vector((6,b+.5,h*.5)),(.51,h*.82,.35),'fd-enamel',.16,axis=Y)
        for dx in (-10,9):
            dowel = q+Vector((dx,b,-1))
            g.ring(dowel,Y,2.56,1.44,2,'fd-enamel',56,.38)
            socket_head(g,dowel+Y*.9,Y,1.92,'fd-forged',star=True)
    for i in (0,1):
        stop = q+Vector((a*.78,-5,2-i*9))
        g.ring(stop,Y,3.45,2.3,4.8,'fd-forged',72,.5)
        socket_head(g,stop-Y*2.5,-Y,2.54,'fd-satin' if i else 'fd-enamel')
    # Torsion spring and its two straight tangs, visible from the frame side.
    spool = p+Vector((-4,13,31))
    g.rod(spool-X*8,spool+X*8,2.9,'fd-forged',64)
    g.tube(thread(spool-X*5,X,3.85,10,6,16 if g.overview else 64),.71,'fd-satin',12)
    for side in (-1,1):
        t = spool+X*5*side+Y*3.85
        g.rod(t,t+Z*side*7,.71,'fd-satin',20)


def toggle(g,p,base,option):
    end = front_connector(p,option)
    q = base+Z*11+Y*2
    # The toggle pivots around an open-sided link on the cable model.
    outline = [(-7,-17),(-9,2),(-8,8),(9,7),(13,-11),(12,-17),(1,-18)]
    hole = [(-3,-11),(-4,2),(4,2),(7,-11)]
    g.plate(base,[outline,hole],-16,-10.8,'fd-enamel',.78,4)
    case(g,q,[(-1,0,-6,12.6,7.2),(-1,0,-2,12.7,7.6),(-4,1,5,10,7.2),
              (-7,1,7,6,6)],'black')
    cast(g,[base-Y*1,q+X*8-Y*3,end],[(5,4.8),(4.4,4.6),(3.8,3.3)],'dark',X)
    g.block(base+Vector((-13,-6,-15)),(11,8,6),'fd-forged',1.5)
    for d in (-1,1):
        stop = base+Vector((-13+d*2.65,-10,-15))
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
    if option['id']=='rival':
        # Yaw uses a short fork with the fixing barrel across the top.
        web = [(-9,10),(5,12),(11,8),(8,0),(4,-4),(4,-12),(-4,-12),
               (-3,-3),(-6,5)]
        g.plate(base,[web],-12,2,'fd-enamel',.95,3)
        g.plate(base,[[(4,-2),(19,8),(21,7),(21,-8),(15,-10),(6,-6)]],
                -4,5,'fd-forged',.78,3)
        g.rod(end-X*4,end+X*6,4.1,'fd-forged',56)
        socket_head(g,end-X*4.2,-X,3.65,'steel')
    else:
        # Chorus has a narrow, slightly recurved arm and an end-facing
        # nut. The spring is exposed in the lower front window.
        arm = [(-7,28),(-1,29),(0,18),(4,9),(11,6),(21,7),(24,3),
               (22,-10),(16,-12),(11,-4),(-1,-4),(-5,1),(-2,9)]
        g.plate(base,[arm],-8,2,'fd-enamel',1.35,4)
        g.rod(end-X*4,end+X*4,3.83,'fd-forged',56)
        socket_head(g,end-X*4.2,-X,3.46,'fd-polish')
        g.tube(curve([base-X*2-Z*4,base+X*2+Z*6,base-X*2+Z*19,end+X*4],7),
               (2.1,3.1),'fd-forged',24,Y)
    g.tube(thread(base-X*5,X,4.15,10,4,18),.52,'steel',6)


def wireless_case(g,p,base,option):
    sram = option['brand']=='SRAM'
    q = base+Z*16 if sram else base+Vector((4,-8,16))
    if sram:
        # Force D2 has a squarer crown. RED's leading edge tapers back
        # to the same removable AXS battery rails.
        crown = [(-1,0,14,17,13),(-3,0,21,14,11),(-5,0,22,12,10)]
        if option['id']=='force':
            crown = [(0,0,16,19,12),(-1,1,20,18,11),(-2,1,21,15,10)]
        case(g,q,[(1,-2,-15,14,9),(3,-2,-12,19,12),(2,-2,-4,21,13),*crown],'fd-shell')
        if option['id']=='red':
            panel = [(-15,12),(-8,21),(2,20),(12,9),(19,-2),(4,0),(-11,4)]
            g.plate(q,[panel],-16.35,-8,'fd-enamel',.84,4)
        else:
            panel = [(-17,4),(-16,10),(14,10),(17,6),(16,4)]
            g.plate(q,[panel],-16.35,-9,'fd-enamel',.56,4)
        seam = 3 if option['id']=='force' else 7
        g.block(q+Vector((seam,-14.55,7)),(.65,4.4,26),'fd-enamel',.28)
        g.block(q+Vector((-11,0,20)),(17,15,3.2),'fd-forged',1.35)
        g.plate(q,[[(-25,-12),(-12,-12),(-12,-19),(-25,-19)],
                   [(-24,-13),(-13,-13),(-13,-17.5),(-24,-17.5)]],
                -9.4,-6.2,'fd-enamel',.29,2)
        for i in (-1,1):
            g.rod(q+Vector((-19,9*i,-11)),q+Vector((-19,9*i,-16)),1.6,'fd-enamel',40)
        button = q+Vector((15,-9,-1))
        g.block(button,(5,6,14),'black',1.4)
        g.block(button-Y*3+Z*2,(2,1.5,4.2),'screen',.5)
        g.block(button-Y*3-Z*4,(3,1.6,3),'fd-forged',.6)
        # Two recessed limit screws in a diagonal seat, proud of the bottom hinge.
        tab = [(-2,-20),(2,-11),(13,-6),(21,-6),(20,-11),(8,-22),(0,-22)]
        g.plate(q,[tab],-14.35,-8,'fd-forged',.86,4)
        for x,z in ((5,-16),(12,-11.5)):
            c = q+Vector((x,-14.5,z))
            g.ring(c,Y,3.2,1.83,1.28,'fd-enamel',64,.31)
            socket_head(g,c-Y*.67,-Y,2.37,'fd-forged')
        g.tube(thread(base-X*5+Y*3+Z*3,X,3.9,10,4,18),.46,'alloy',6)
    else:
        case(g,q,[(-2,0,-20,16,9),(-4,-1,-16,20,12),(-4,-2,1,22,14),
                  (-4,0,18,22,13),(-4,1,21,19,11)],'fd-shell')
        case(g,q,[(-2,-2,-8,19,13),(-3,-2,-5,21,14.4),
                  (-4,-2,5,20.9,14),(-4,-2,7,20,13.6)],'fd-forged')
        for z in (-3,8):
            g.tube([q-X*18+Z*z,q-X*19-Y*5+Z*(z+1),q-X*8-Y*11+Z*(z+2)],
                   (.5,1.3),'ink',10,X)
        g.block(q-X*14-Y*12+Z*12,(5,2,3),'dark',.75)
        g.block(q+Z*21,(37,22,2.4),'fd-forged',1.15)
        g.block(q+Z*22.7+X*6,(17,14,1.4),'fd-enamel',.68)
        g.block(q-X*12-Y*13,(.68,4.2,31),'fd-enamel',.31)
    if not g.overview and sram:
        # Front hinge lugs project below the limit screw seat. Retain
        # distinct rollers so the gap remains legible from the inside.
        for x,z in ((-6,-12),(-1,-24),(11,-25)):
            lug = q+Vector((x,-12,z))
            g.ring(lug,X,3.66,1.72,3.7,'fd-enamel',64,.45)
            g.rod(lug-X*2.1,lug+X*2.1,1.84,'fd-satin',48)
        for x in (-8,0,11):
            a = q+Vector((x,-10,-8))
            b = q+Vector((max(x,-2),-10,-25))
            cast(g,[a,a.lerp(b,.6)-Y*1.6,b],[(1.7,2.4),(1.45,2.1),(1.4,2.3)],'fd-enamel',X)
        g.rod(q+Vector((-4,-12,-25)),q+Vector((14,-12,-25)),1.7,'fd-satin',64)
        g.block(q+Vector((21,-5,-4)),(4,6,13),'fd-enamel',1.6)
        g.block(q+Vector((22.9,-5,0)),(1.4,2.1,4.2),'crank-green',.62)
    if not g.overview and not sram:
        g.plate(q,[[(-11,-17),(-8,-12),(-6,-8),(4,-9),(10,-19),(6,-24),(-4,-24)]],
                -15.6,-9.5,'fd-enamel',1,4)
        g.ring(q+Vector((1,-12,-20)),X,4.6,2.25,16,'fd-enamel',84,.76)
    socket = front_connector(p,option)
    g.block(socket+X*(8 if sram else -6)-Z*1,(6,16,21),'dark',2.5)
    for i in (-1,1):
        contact = socket+Vector((4 if sram else -3,i*3.2,-2))
        g.rod(contact-X*2,contact+X*2,1.25,'gold',48)


def drive_mark(mesh,p,option,*,detail=False):
    from parts.lettering import project
    if detail and option['brand']=='Shimano' and option['shift']=='electronic':
        code = option['rearDerailleur'].replace('RD-','FD-')
        path = [p-X*18+Z*49,p+X*8+Z*49]
        project(mesh,path,code,'Arial Bold',13.45,1.9,.44,.03,'fd-satin',
                'fd-model-mark',non_drive_only=True,lift=.13)
    if option['id'] not in ('red','force','record'):
        return
    label,offset,slope,width = {
        'red': ('SRAM',(2,0,57),-.28,16),
        'force': ('SRAM  FORCE',(5,0,56),0,27),
        'record': ('SUPER RECORD',(-8,0,53),-.12,28),
    }[option['id']]
    center = p+Vector(offset)
    axis = (X+Z*slope)*30
    project(mesh,[center-axis,center+axis],label,'Arial Bold Italic',width,2.48,.5,.15,
            'fd-satin','fd-drive-mark',drive_only=True,lift=.21)
