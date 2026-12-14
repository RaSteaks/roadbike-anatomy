from math import pi, tau, sin, cos, tan, radians
from config import STEM, BARS, BAR, STEER
from lib.geom import X, Y, Z, Vector, curve, fuse, Shape, cut_bores
from lib.hierarchy import part


# Use local steering coordinates for both the barrel and the stem root.
FORWARD = Y.cross(STEER)
BRIDGE = STEM+FORWARD*16.5


def clamp(parent, split=False, opposed=False):
    g = Shape(parent)
    if split:
        g.lathe(STEM, STEER, [(-19,14.55),(-19,19.8),(-18.6,20.6),(-17,21.2),
                (15.8,21.2),(18,20.6),(19,19.5),(19,14.55)],'ink',64,tau-.075,pi+.0375)
    # The AB02 rear view shows opposed bolt heads on the split collar.
    reach = 11 if split else 14.6
    for h in (-9,9):
        center = STEM+STEER*h-FORWARD*(19 if split else 20)
        if split:
            for side in (-1,1):
                g.rod(center+Y*side*.65,center+Y*side*reach,4.9,'ink',32)
        g.rod(center-Y*reach,center+Y*reach,2.3,'steel')
        sign = 1 if opposed and h>0 else -1
        g.ring(center+Y*sign*reach,Y,4.3,2.4,.8,'alloy',32)
        g.bolt(center+Y*sign*(reach+.8),Y,3.6,'steel',sign)
    g.finish('MESH_steerer-clamp')

    # One recessed preload cap per cockpit. The bolt extends into the hollow
    # steerer, which ends 3 mm below the clamping face.
    g = Shape(parent)
    g.lathe(STEM,STEER,[(19,3),(19,19.3),(19.6,19.65),(20.5,19.5),
            (21.6,17.7),(22.4,11),(22.5,6),(22,5.5),(20.2,5.5),(20.2,3)],'ink',64)
    if opposed:
        # The teardrop cover extends into the bridge. Leave the fastener round.
        for point in g.verts:
            reach = (point-STEM).dot(FORWARD)
            if reach>8:
                point += FORWARD*((reach-8)*.42)
    g.rod(STEM-STEER*5,STEM+STEER*21,2.75,'steel',24)
    g.ring(STEM+STEER*3,STEER,12,2.85,21,'dark',48,.7)
    g.bolt(STEM+STEER*21.5,STEER,4.85,'alloy')
    g.finish('MESH_bar-cap')


def integrated_root(bar, *, low=False, wide=False, opposed=False):
    clamp(bar.parent, opposed=opposed)
    # Extend past the seating faces for remeshing. The teardrop base matches
    # the top spacer, then flows into the shoulders of the forward bridge.
    # Support the longer AB02/03 cap all the way to its leading edge.
    lip = 5 if opposed else 0
    rows = []
    for h,w,d,nose in [(-23,21,22,4),(-14,21,22,4),(-5,21,22,8),
                       (7,21,21,8),(15,20.8,20.6,2+lip*.8),
                       (19,19.6,19.6,lip),(23,19.6,19.6,lip)]:
        row = []
        for i in range(64):
            angle = tau*i/64
            x = d*cos(angle)+nose*max(0,cos(angle))**2
            row.append(STEM+STEER*h+FORWARD*x+Y*(w*sin(angle)))
        rows.append(row)
    bar.loft(rows,'carbon')
    # Mould both pinch bosses into the shell before opening the rear slot.
    for h in (-9,9):
        center = STEM+STEER*h-FORWARD*20
        bar.rod(center-Y*14.5,center+Y*14.5,5.6,'carbon',32)

    # Sections normal to the forward axis. The ONE bridge drops only after
    # it clears the spacer nose. Other bars taper into the flat centre wing.
    stations = [(6,-2,19,15),(19,-4,18,14),(29,-6,18,11),(41,-20,21,9),
                (56,-39,23,8),(78,-46,26,7)] if low else [
        (6,0,20,18),(16,0,19,17),(26,-1,17.8,15),(40,-5,17,13),
        (60,-12,20,11),(79,-18,27,10),(103,-25,54 if wide else 44,10)]
    centers = curve([STEM+FORWARD*x+STEER*h for x,h,w,d in stations],5)
    radii = curve([(w,d,0) for x,h,w,d in stations],5)
    bar.loft([[center+Y*r.x*cos(tau*i/48)+STEER*r.y*sin(tau*i/48)
               for i in range(48)] for center,r in zip(centers,radii)],'carbon')


def finish_integrated(bar, study=False):
    body = bar.finish('MESH_integrated_bar')
    fuse(body,.78 if study else 1.12,19)
    # Cut after blending so the seating faces stay flat and the slot and
    # through bore survive smoothing. Keep the cutter local to the barrel.
    faces = Shape(bar.parent)
    for sign in (-1,1):
        faces.rod(STEM+STEER*sign*19,STEM+STEER*sign*26,27.5,'carbon',80)
    cut_bores(body,faces)
    bore = Shape(bar.parent)
    profile = [-FORWARD*29-Y*.7]
    for i in range(97):
        angle = -pi+.048+(tau-.096)*i/96
        profile.append((FORWARD*cos(angle)+Y*sin(angle))*14.55)
    profile.append(-FORWARD*29+Y*.7)
    bore.loft([[STEM+STEER*h+point for point in profile] for h in (-25,25)],'carbon')
    cut_bores(body,bore)
    return body


def bar_clamp(stem):
    # Leave a through bore between the saddle and the removable faceplate.
    stem.ring(BARS,Y,21,16,43,'ink',48,1.4,pi-.12,pi*.5+.06)
    stem.ring(BARS,Y,20,16,41,'dark',48,1.1,pi-.18,-pi*.5+.09)
    for side in (-1,1):
        for sign in (-1,1):
            point = BARS+Y*side*15+Z*sign*19
            stem.rod(point-X*10,point+X*11,3.75,'ink',24)
            stem.bolt(point+X*11,X,3.1,'steel')


def build(cat):
    stem = part(cat, 'stem', (0,-90,112), STEM+X*47)
    stem.parent['cockpit'] = 'split'
    clamp(stem.parent, True)
    stem.tube([BRIDGE, BRIDGE+FORWARD*8, STEM+X*46+Z*5, BARS-X*17],
              [(13,14),(14,13),(15,13),(20,13)],'carbon',32)
    bar_clamp(stem)
    stem.finish()
    integrated = part(cat,'integrated-cockpit',(-51,0,222),STEM)
    integrated.parent['cockpit'] = 'integrated'
    integrated_root(integrated,wide=True)
    integrated.tube([BARS-Y*56, BARS, BARS+Y*56], (10,27),'carbon',32,Z)
    bar = part(cat,'handlebar',(72,0,0),BARS)
    wrap = part(cat,'bar-tape',(172,0,-110),BARS-Y*190)
    plug = part(cat,'bar-end',(-100,0,-113),BARS-Y*208-Z*120)
    bar.parent['cockpit'] = 'split'
    bar.rod(BARS-Y*32,BARS+Y*32,15.8,'carbon',36)
    for s in (-1,1):
        p = BARS+Y*s*BAR/2
        bar.tube([BARS+Y*s*25, BARS+Y*s*69, p-Y*s*46, p-Y*s*20, p+X*4],
                 [(16,16),(14,16),(14,15),(14,14),(13,13)],'carbon',24,Z)
        integrated.tube([BARS+Y*s*40, BARS+Y*s*95-X*5, p-Y*s*46-X*4, p-Y*s*20, p+X*5],
                        [(10,26),(9,25),(9,22),(11,18),(13,13)],'carbon',32,Z,.16)
        path = curve([p-Y*s*24,p+X*13,p+X*65,p+X*91-Z*25,p+X*91-Z*61,
                      p+X*70-Z*99,p+X*29-Z*121,p-X*40-Z*122+Y*s*8],9)
        bar.tube(path,11.8,'ink',16)
        integrated.tube(path,11.8,'carbon',16)
        wrap.tube(path,14.1,'rubber',20)
        for j in range(1,len(path)-1,2):
            direction = (path[j+1]-path[j-1]).normalized()
            wrap.rod(path[j]-direction*.57,path[j]+direction*.57,14.4,'carbon',16)
        wrap.rod(p-Y*s*35,p-Y*s*22,15,'ink',24)
        plug.ring(path[-1],X,14.6,3.5,6,'alloy',32,1.5)
        plug.bolt(path[-1]-X*3,X,4,'ink',-1)
    # Keep the entire one-piece bar on a single animated mounting point.
    finish_integrated(integrated)
    for g in (bar,wrap,plug):
        g.finish()
    computer(cat,BARS-Z*9)


def computer(cat,anchor):
    g = part(cat,'computer-mount',(207,0,92),BARS+X*120)
    # The recessed underside insert carries the arm below the wing.
    g.block(anchor-Z*2,(26,16,6),'dark',2)
    for x in (-8,8):
        g.bolt(anchor+X*x-Z*5,Z,2.65,'alloy',-1)
    g.tube(curve([anchor,BARS+X*30-Z*25,BARS+X*66-Z*25,BARS+X*114-Z*16]),
           (10,5),'ink',24,Y)
    p = BARS+X*116
    g.ring(p-Z*14,Z,20,11,6,'dark',48)
    for s in (-1,1):
        g.ring(p-Z*11,Z,16,12,4,'ink',16,.45,1.04,s*pi/2-.52)
        g.bolt(p+Y*s*16-Z*17,Z,2.35,'steel',-1)
    elemnt_bolt(g,p)
    body = g.finish()
    # Wahoo's rounded lowercase logotype on the sloping nose.
    from parts.lettering import project
    project(body,[p+X*31.5+Y*15,p+X*31.5-Y*15],'wahoo','Arial Rounded Bold',24,5.2,.5,0,
            'edge','computer-logo',top=True,lift=.12,resolution=4)


# Wahoo ELEMNT BOLT V2: 77.5 x 47.2 x 21.3 mm (Wahoo product information).
BOLT_L, BOLT_W, BOLT_H = 77.5, 47.2, 21.3
BOLT_BASE = -9.5


def bolt_top(x):
    """Upper surface height along the body: flat face, then the aero nose."""
    nose = BOLT_L/2-14.5
    if x <= nose:
        return BOLT_BASE+BOLT_H
    t = (x-nose)/14.5
    return BOLT_BASE+BOLT_H-11.5*t**1.6


def bolt_section(x, n=4):
    # Rounded rectangle across the body; the plan corners and the nose
    # narrow the section towards each end.
    half = BOLT_L/2
    w = BOLT_W/2
    for end, radius in ((-half, 7.5), (half, 11)):
        d = radius-abs(x-end)
        if d > 0:
            w -= radius-(radius**2-d*d)**.5
    top, bottom = bolt_top(x), BOLT_BASE
    r = min(3.2, (top-bottom)/2-.01, w-.01)
    rows = []
    for cy, cz, a0 in ((w-r,top-r,0),(-w+r,top-r,pi/2),(-w+r,bottom+r,pi),(w-r,bottom+r,3*pi/2)):
        for i in range(n+1):
            a = a0+pi/2*i/n
            rows.append((cy+r*cos(a), cz+r*sin(a)))
    return rows


def elemnt_bolt(g,p):
    half = BOLT_L/2
    xs = [-half+.02, -half+.6, -half+1.8, -half+3.8, -half+6.5]
    xs += list(range(-30,24,4))
    xs += [half-14.5+i*1.7 for i in range(9)]+[half-.6, half-.02]
    g.loft([[p+X*x+Y*y+Z*z for y,z in bolt_section(x)] for x in xs],'black')
    top = BOLT_BASE+BOLT_H
    # Portrait 2.2-inch colour screen in a glossy bezel.
    g.block(p+X*.5+Z*(top-.05),(48,39,.5),'ink',.4)
    g.block(p+X*.5+Z*(top+.12),(44.7,33.5,.4),'screen',.3)
    for x,w in ((-8,33),(8,33),(16,16)):
        g.block(p+X*x+Y*(16.75-w/2)+Z*(top+.33),(.5,w,.1),'ink',.05)
    # Seven QuickLook LEDs in a row above the screen.
    for i,mat in enumerate(['blue','blue','yellow','yellow','yellow','red','red']):
        g.rod(p+X*27.4+Y*(12-i*4)+Z*(top-.2),p+X*27.4+Y*(12-i*4)+Z*(top+.18),.95,mat,12)
    # Three convex buttons along the rider's edge.
    for y in (-15,0,15):
        g.block(p+X*-30.6+Y*y+Z*(top+.35),(10.5,13.2,1.5),'rubber',.7)
    # Power on the left, page rocker on the right.
    for x,side in ((14,1),(6,-1),(17,-1)):
        g.block(p+X*x+Y*side*(BOLT_W/2+.2)+Z*3,(8,4.2,1.4),'rubber',.6,Y)
    # USB-C port in the rear face and the quarter-turn cleat underneath.
    g.block(p-X*(half+.05)+Z*1,(9,3.3,.6),'dark',1.4,X)
    g.ring(p+Z*(BOLT_BASE-.75),Z,13.6,3,1.5,'dark',32,.4)
    for i in range(4):
        g.ring(p+Z*(BOLT_BASE-1.9),Z,13.6,9,.9,'dark',4,.15,.42,i*pi/2-.21)


def road_bar(cat, option, *, study=False):
    """Keep the hood attachment fixed so every shifter family still meets the bend."""
    key = option['id']
    split = option['type']=='split'
    one = key=='one-bar'
    if split:
        stem = part(cat,'stem',(0,-90,112),STEM+X*47)
        clamp(stem.parent, True)
        stem.tube([BRIDGE, BRIDGE+FORWARD*7, STEM+X*44+Z*5, BARS-X*17],
                  [(13,14),(14,13),(15,13),(19,13)],'carbon',36)
        bar_clamp(stem)
        bar = part(cat,'handlebar',(72,0,0),BARS)
        bar.rod(BARS-Y*34,BARS+Y*34,15.9,'carbon',48)
    else:
        bar = part(cat,'integrated-cockpit',(-51,0,222),STEM)
        integrated_root(bar, low=one, opposed=key in ('ab02','ab03'))
    wrap = part(cat,'bar-tape',(172,0,-110),BARS-Y*190)
    plug = part(cat,'bar-end',(-100,0,-113),BARS-Y*208-Z*120)
    chord, thickness = {'one-bar':(27,6),'hb04':(16,11),'ab02':(20,8),
                        'ab03':(20,8),'black-integrated':(17,12),'black-road':(15,13)}[key]
    reach, drop = option.get('reach',80), option.get('drop',125)
    flare = 6 if split or key=='black-integrated' else 15
    for s in (-1,1):
        axis = Y*s
        p = BARS+axis*BAR/2
        stations = [(0,-24,-27),(49,-21,-14),(108,-7,1),(161,-2,2),(186,4,1),(200,21,0)] if one else [
            (30 if split else 0,0,0),(60,-1,0),(121,-4,0),(162,-6,0),(186,-1,0),(200,17,0)]
        if key in ('ab02','ab03'):
            # The 40 mm wing sweeps back 3° before the wrist relief.
            stations = [(y,-tan(radians(3))*y,0) for y in (0,60,121,162)]
            stations.extend([(185,-3,0),(200,17,0)])
        path = curve([BARS+y*axis+X*x+Z*z for y,x,z in stations],7)
        radii = curve([(15.9,15.9,0) if split else (thickness+2,chord+4,0),
                       (thickness,chord,0),(thickness,chord,0),(thickness+.8,chord-1,0),
                       (11.6,14,0),(11.8,11.8,0)],7)
        bar.tube(path,[(r.x,r.y) for r in radii],'carbon',36,Z,.10 if not split else 0)
        # Position the shoulder relative to the common lever mount. Reach is
        # measured from the top section, and flare grows only below the hoods.
        nose = reach+10
        bend = curve([p-axis*23-X*3,p-axis*6+X*6,p+X*24,p+X*61-Z*2,
                      p+X*(nose-3)-Z*19,p+X*nose-Z*44,
                      p+X*(nose-9)-Z*76+axis*(flare*.32),
                      p+X*51-Z*(drop-13)+axis*(flare*.74),
                      p+X*16-Z*(drop-1)+axis*flare,p-X*44-Z*drop+axis*flare],10)
        bar.tube(bend[12:],11.8,'carbon',28)
        wrap.tube(bend,13.75,'rubber',28)
        # Helical tape overlap, with a rounded finishing band at the shoulder.
        length = 0
        seam = []
        for i,point in enumerate(bend):
            if i: length += (point-bend[i-1]).length
            along = (bend[min(i+1,len(bend)-1)]-bend[max(0,i-1)]).normalized()
            up = along.cross(axis).normalized()
            side = up.cross(along)
            for j in range(5):
                if i==len(bend)-1: break
                distance = (bend[i+1]-point).length*j/5
                a = tau*(length+distance)/18
                seam.append(point+along*distance+(up*sin(a)+side*cos(a))*13.69)
        wrap.tube(seam,.36,'carbon',6)
        start = (bend[1]-bend[0]).normalized()
        wrap.ring(bend[0],start,14.65,12,9,'ink',32,.7)
        wrap.ring(bend[0]+start*3,start,14.8,14,.9,'dark',32,.2)
        plug.ring(bend[-1],X,14.2,3,6,'black',40,1)
        plug.ring(bend[-1]-X*3,X,11,9.9,1,'alloy',36)
        plug.ring(bend[-1]-X*3,X,9.95,3,1.6,'ink',36,.4)
        plug.bolt(bend[-1]-X*3,X,3,'steel',-1)
    if split:
        bar.finish()
        stem.finish()
    else:
        body = finish_integrated(bar,study)
        if one:
            from parts.lettering import project
            for s in (-1,1):
                line = [BARS+Y*s*y+Z*z for y,z in [(27,-21),(50,-14),(85,-4),(104,0)]]
                project(body,line if s>0 else line[::-1],'FACTOR','DIN Alternate Bold',52,6,.51,.12,
                        'steel','wing-'+str(s),front=True)
    if key=='ab03':
        extensions(bar.parent)
    wrap.finish()
    plug.finish()
    computer(cat,BARS-X*14-Z*30 if one else BARS-Z*6)


def extensions(parent):
    g = Shape(parent)
    for s in (-1,1):
        base = BARS+Y*s*76
        g.block(base+Z*13,(57,34,11),'dark',4)
        g.block(base+Z*26,(44,28,23),'ink',4)
        for sign in (-1,1):
            g.bolt(base+X*sign*19+Z*19,Z,3.6)
        # Curved pad and separate backing plate with raised outer lip.
        for h,mat in [(0,'carbon'),(6,'foam')]:
            rows = []
            for i in range(25):
                a = (i/24-.42)*1.66
                q = base-X*19+Z*(96+h)+Y*s*7
                n = Y*s*sin(a)-Z*cos(a)
                end = 49-9*abs(i/12-1)**4
                rows.append([q+n*r+X*x for r,x in [(62,-end),(62,end),(55,end),(55,-end)]])
            g.loft(rows,mat)
        arm = curve([base-X*16+Z*21,base+X*66+Z*21,base+X*152-Y*s*10+Z*26,
                     base+X*222-Y*s*36+Z*41,base+X*288-Y*s*42+Z*78],12)
        radii = curve([(18,8,0),(17,8,0),(14,10,0),(11.5,11.5,0),(11.5,11.5,0)],12)
        g.tube(arm,[(r.x,r.y) for r in radii],'carbon',32,Y)
        g.ring(arm[-1],(arm[-1]-arm[-2]).normalized(),12,8,5,'black',36)
    g.finish('MESH_AB03-extensions')
