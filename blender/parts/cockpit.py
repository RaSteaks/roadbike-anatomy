from math import pi, tau, sin, cos, tan, radians
from config import STEM, BARS, BAR
from lib.geom import X, Y, Z, Vector, curve, fuse, Shape
from lib.hierarchy import part


def build(cat):
    stem = part(cat, 'stem', (0,-90,112), STEM+X*47)
    stem.parent['cockpit'] = 'split'
    stem.tube([STEM-Z*19, STEM+Z*19], (23,21), 'ink', 36)
    stem.tube([STEM, STEM+X*32, BARS], [(19,18), (15,13), (21,20)], 'carbon', 24)
    stem.ring(BARS, Y, 21, 15, 46, 'ink', 40, 2)
    for s in (-1,1):
        for t in (-1,1):
            p = BARS+Y*s*16+Z*t*15
            stem.rod(p-X*3,p+X*16,5,'dark')
            stem.bolt(p+X*17,X,3.7)
        stem.bolt(STEM-X*17-Y*16+Z*9*s,Y,4,'steel',-1)
    stem.ring(STEM+Z*20,Z,17,5,3,'dark')
    stem.bolt(STEM+Z*21,Z,5,'steel')
    stem.finish()
    integrated = part(cat,'integrated-cockpit',(-51,0,222),STEM)
    integrated.parent['cockpit'] = 'integrated'
    integrated.tube([STEM-Z*19, STEM+Z*16], (23,22), 'carbon', 36)
    integrated.tube([STEM-X*5, STEM+X*42, BARS-X*30, BARS],
                    [(20,16),(18,11),(26,10),(54,10)], 'carbon',32)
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
    fuse(integrated.finish('MESH_integrated_bar'), 1.8)
    integrated = Shape(integrated.parent)
    integrated.ring(STEM+Z*16,Z,16,5,3,'ink')
    integrated.bolt(STEM+Z*17,Z,5,'alloy')
    integrated.finish()
    for g in (bar,wrap,plug):
        g.finish()
    computer(cat,BARS-Z*16)


def computer(cat,anchor):
    g = part(cat,'computer-mount',(207,0,92),BARS+X*120)
    g.tube(curve([anchor,BARS+X*30-Z*25,BARS+X*66-Z*25,BARS+X*114-Z*16]),
           (10,5),'ink',24,Y)
    p = BARS+X*116
    g.ring(p-Z*14,Z,20,11,6,'dark',48)
    for s in (-1,1):
        g.ring(p-Z*11,Z,16,12,4,'ink',16,.45,1.04,s*pi/2-.52)
        g.bolt(p+Y*s*16-Z*17,Z,2.35,'steel',-1)
        for x in (-20,2):
            g.block(p+X*x+Y*s*27.5,(12,3,5),'rubber',1.2)
    g.block(p,(91,55,19),'black',8)
    g.block(p+Z*9,(83,49,2),'ink',.8)
    g.block(p+Z*9.9,(76,44,1.5),'screen',.6)
    for i in range(3):
        g.block(p+X*(22-i*22)+Z*11,(1,44,1),'ink',.3)
    for i in range(8):
        g.block(p+X*(i*4-18)+Y*8+Z*11,(2,7+4*sin(i),1),'ink',.25)
    g.finish()


def road_bar(cat, option, *, study=False):
    """Keep the hood attachment fixed so every shifter family still meets the bend."""
    key = option['id']
    split = option['type']=='split'
    one = key=='one-bar'
    if split:
        stem = part(cat,'stem',(0,-90,112),STEM+X*47)
        stem.tube([STEM-Z*20, STEM+Z*20],(22,20),'ink',48)
        stem.tube([STEM, STEM+X*38, BARS-X*15, BARS],
                  [(19,17),(15,13),(18,16),(20,18)],'carbon',36)
        stem.ring(BARS,Y,21,15.9,43,'ink',48,1.4,pi+.25,pi*.46)
        stem.ring(BARS,Y,20,15.9,41,'dark',48,1.1,pi-.36,-pi*.44)
        for s in (-1,1):
            for t in (-1,1):
                point = BARS+Y*s*15+Z*t*16
                stem.rod(point-X*14,point+X*11,4.4,'ink',24)
                stem.bolt(point-X*14,X,3.5,'steel',-1)
        bar = part(cat,'handlebar',(72,0,0),BARS)
        bar.rod(BARS-Y*34,BARS+Y*34,15.9,'carbon',48)
    else:
        bar = part(cat,'integrated-cockpit',(-51,0,222),STEM)
        stem = bar
        if one:
            # The centre of the ONE forms a low bridge into two forward swept wings.
            bar.tube([STEM-X*14-Z*17,STEM+X*25-Z*18,BARS-X*50-Z*26,BARS-X*18-Z*27],
                     [(18,10),(22,10),(23,9),(26,7)],'carbon',48)
        else:
            h = 22 if key=='hb04' else 19.5
            bar.tube([STEM-Z*h,STEM+Z*h],(22,21),'carbon',48)
            bar.tube([STEM-X*2,STEM+X*36,BARS-X*32,BARS],
                     [(20,17),(16,14),(21,12),(44,10)],'carbon',48)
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
        body = bar.finish('MESH_integrated_bar')
        fuse(body,.78 if study else 1.28,8)
        if one:
            from parts.lettering import project
            for s in (-1,1):
                line = [BARS+Y*s*y+Z*z for y,z in [(27,-21),(50,-14),(85,-4),(104,0)]]
                project(body,line if s>0 else line[::-1],'FACTOR','Arial Bold',52,6,.51,.12,
                        'steel','wing-'+str(s),front=True)
    cap = Shape(stem.parent)
    if one:
        cap.tube([STEM-X*16-Z*10,STEM+X*9-Z*8,STEM+X*44-Z*11],
                 [(11,2),(18,2),(9,1.8)],'ink',36)
    else:
        cap.ring(STEM+Z*20,Z,16,4,3,'black',44)
        cap.bolt(STEM+Z*21,Z,4,'alloy')
        for sign in (-1,1):
            cap.bolt(STEM-X*17-Y*13+Z*sign*10,Y,3.6,'steel',-1)
    cap.finish('MESH_bar-cap')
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
