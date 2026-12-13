from math import tau
from config import BUILDS
from lib.anim import move
from lib.geom import O, X, Y, Z, Shape, radial, thread
from lib.hierarchy import empty, node, part
from parts.crankset import pitch_radius
from parts.groupset import cassette_layout


DIRECTION = (.88,-.50,.24)


def build(option=BUILDS['groupset'][0]):
    root = empty('Cassette')
    driver = option['driver']
    name = option['id']
    cogs = option['cogs']
    offsets, _ = cassette_layout(option)
    midpoint = (offsets[0]+offsets[-1])*.5
    points = [Y*(midpoint-offset) for offset in offsets]
    pairs = flywheel_groups(name)
    sizes = pairs+[1]*(len(cogs)-sum(pairs))
    locations = []
    cursor = 0
    for size in sizes:
        locations.append(list(range(cursor,cursor+size)))
        cursor += size
    socket = spline_layout(driver)
    sprockets = node(root,'cassette-sprockets',(0,-33,0),O,order=1,direction=DIRECTION)
    carriers = node(root,'cassette-carrier',(0,-33,0),points[0],order=1,direction=(-.82,.50,.25))
    spacers = node(root,'cassette-spacers',(0,-33,0),points[-3],order=1,direction=DIRECTION)
    travel = 22
    for i, indices in enumerate(locations):
        first, last = indices[0], indices[-1]
        grouped = len(indices) > 1
        p = points[first]
        displacement = (0,-i*travel,0)
        gears = empty(f'CassetteCluster_{i+1:02}',sprockets,p)
        move(gears,'L3_explode',displacement,0)
        for j in indices:
            teeth = cogs[j]
            g = Shape(gears,f'cassette-cog-{j+1:02}')
            material = 'alloy' if name == 'dura-ace' and j < 5 else 'steel'
            sprocket(g,points[j],teeth,socket,grouped,material)
            mesh = g.finish()
            mesh['sprocketIndex'] = j
            mesh['sprocketTeeth'] = teeth
        if grouped:
            carrier = empty(f'CassetteCarrier_{i+1:02}',carriers,p)
            move(carrier,'L3_explode',displacement,0)
            g = Shape(carrier,f'cassette-carrier-{i+1:02}')
            if driver == 'XDR':
                connected_web(g,points,cogs,name,socket)
            else:
                spider(g,points,cogs,indices,socket,name)
            g.finish()

        if i:
            # A loose spacer occupies the gap between removable groups. A
            # built-in collar travels with the outer sprocket that carries it.
            q = points[first-1].lerp(p,.5)
            built_in = cogs[first] <= 12
            station = i if built_in else i-.5
            frame = empty(f'CassetteSpacer_{i+1:02}',spacers,q)
            move(frame,'L3_explode',(0,-station*travel,0),0)
            g = Shape(frame,f'cassette-spacer-{i+1:02}')
            bore(g,q,18.85 if driver == 'HG' else 18.2,socket,1.8,
                 'steel' if built_in else 'black')
            g.finish()

    back = points[0]+Y*2.0
    tip = points[-1]+Y*(4.65 if name == 'chorus' else .25)
    if driver == 'XDR':
        g = Shape(spacers,'cassette-seating-shoulders')
        g.ring(back,Y,21.2,17.85,2,'steel',48)
        g.ring(points[-1]+Y*.8,Y,17.5,13.8,1.65,'steel',48)
        g.finish()
    if name == 'chorus':
        p = tip-Y*2.2
        insert = empty('CassetteN3WAdapter',spacers,p)
        # Lift the adapter just above the broad inner sprockets when exploded.
        move(insert,'L3_explode',(0,42,67),0)
        g = Shape(insert,'cassette-n3w-adapter')
        g.ring(p,Y,16.1,13.7,4.4,'alloy',64,.35)
        splines(g,p,4.35,socket,'alloy')
        g.finish()['n3wExtensionMm'] = 4.4

    outer = points[-1]-Y*1.3
    lock_travel = -33 if driver == 'XDR' else -64-travel*(len(sizes)-1)
    g = part(root,'cassette-lockring',(0,lock_travel,0),outer,
             order=1,direction=DIRECTION)
    locking(g,outer,back,driver,name)
    g.finish()

    g = part(root,'cassette-freehub',(0,45,0),back,direction=(.82,-.51,.24))
    freehub(g,back,tip,driver,socket)
    g.finish()
    return root


def flywheel_groups(name):
    # Each number is the size of a permanently joined group, large end first.
    # Super Record also has a joined 12/11/10 cluster at the small end.
    return {
        'dura-ace': [4,2], 'ultegra': [5,2], '105-di2': [5], '105': [5],
        'red': [12], 'force': [12], 'rival': [3],
        'record': [5,1,1,1,1,3], 'chorus': [3,3],
    }[name]


def spline_layout(driver):
    root, tip, count, narrow, regular = {
        'HG': (15.5,17.25,9,.20,.42),
        'XDR': (16.65,17.65,12,.23,.29),
        'N3W': (15.45,17.7,8,.26,.46),
    }[driver]
    return root, tip, [(j*tau/count,narrow if j==0 else regular) for j in range(count)]


def bore(g, p, outer, socket, width, mat):
    # The inner wall follows the driver spline with a small drawing clearance.
    root, tip, angles = socket
    d = width/2
    rows = []
    for angle, span in angles:
        for a,r in ((angle-.018,root), (angle,tip), (angle+span*.5,tip),
                    (angle+span,tip), (angle+span+.018,root)):
            ray = radial(a)
            rows.append([p+ray*(r+.13)-Y*d,p+ray*outer-Y*d,
                         p+ray*outer+Y*d,p+ray*(r+.13)+Y*d])
    g.loft(rows,mat,loop=True)


def splines(g, p, width, socket, mat):
    root, tip, angles = socket
    for angle, span in angles:
        g.ring(p,Y,tip,root-.22,width,mat,5,.27,span,angle)


def sprocket(g, p, teeth, socket, grouped, mat):
    r = pitch_radius(teeth)
    phase = .013*teeth
    core = r-8
    if not grouped:
        core = max(core,socket[1]+.5)
    # The small XDR and N3W cogs sit beyond the broad spline section.
    core = max(13,core)
    g.gear(p,teeth,r,core,1.65,mat,phase=phase)
    if not grouped:
        bore(g,p,core+.12,socket,1.65,mat)
    for i in range(3 if teeth < 17 else 5):
        a = phase+tau*i/(3 if teeth < 17 else 5)
        g.tube([p-Y*.72+radial(a)*(r-3.6),p-Y*1.05+radial(a+.075)*(r-6.3),
                p-Y*.73+radial(a+.14)*(r-7.5)],[(.35,1.7),(.42,1.25),(.31,.72)],
               'alloy',8)


def spider(g, points, cogs, indices, socket, name):
    # Each supported cog has its own rivet seats, joined to the same keyed core.
    first, last = indices[0], indices[-1]
    if name == 'record' and cogs[last] == 10:
        # The small triplet overhangs the freehub on a narrow connecting sleeve.
        p = points[last]
        d = (points[first]-p).length
        g.lathe(p,Y,[(-.8,12.6),(-.8,13.8),(2,14.2),(d-1,17.7),
                     (d+.6,18.15),(d+.6,15.35),(2,13.4),(.4,12.6)],'dark',48)
        return
    p = points[first].lerp(points[last],.5)
    width = (points[first]-points[last]).length+1.75
    mat = 'carbon' if name == 'dura-ace' else 'alloy'
    bore(g,p,21,socket,width,mat)
    arms = 6 if name in ('record','chorus') else 5
    for j in indices:
        q = points[j]
        r = pitch_radius(cogs[j])-6
        rim = max(r,23)
        for i in range(arms):
            a = tau*i/arms+.04*(first+1)
            end = q+radial(a+.19)*rim
            g.tube([p+radial(a)*20,q+radial(a+.12)*(rim*.78),end],
                   [(2.6,5),(2.2,4.3),(1.5,3.2)],mat,14)
            g.rod(end-Y*1.75,end+Y*1.9,2.05,'steel',12)


def connected_web(g, points, cogs, name, socket):
    machined = name == 'red'
    back = points[0]+Y*1.25
    bore(g,back,21.8,socket,3.4,'dark')
    g.ring(points[-1]+Y*.3,Y,15.1,12.8,2.4,'dark',48)
    for j,(a,b) in enumerate(zip(points,points[1:])):
        r = pitch_radius(cogs[j])-6.1
        s = pitch_radius(cogs[j+1])-6.1
        count = 7 if machined else 11
        for i in range(count):
            phase = tau*i/count+.086*j
            left = a+radial(phase)*r
            right = b+radial(phase+.04)*s
            if machined:
                g.tube([left,left.lerp(right,.5)+radial(phase+tau/4)*1.5,right],
                       [(1.25,4.2),(1.1,3.6),(1.25,4)],'steel',10)
            else:
                g.rod(left+Y*.65,right-Y*.65,1.1,'alloy',10)
    span = pitch_radius(cogs[0])-6.5
    for i in range(6):
        a = tau*i/6
        g.tube([back+radial(a)*20,points[0]+radial(a+.14)*span],(1.65,5.1),'alloy',14)


def locking(g, outer, back, driver, name):
    if driver == 'XDR':
        depth = (back-outer).length
        g.lathe(outer,Y,[(0,11.55),(0,14.3),(1.5,14.4),(6,14.15),(depth-13,15),
                        (depth-5.3,17),(depth-4,18.4),(depth-2.3,18.1),
                        (depth-2.3,16.8),(depth-6,16.4),(depth-12,14),
                        (5.5,12.25)],'dark',64)
        g.tube(thread(back-Y*8,Y,16.9,4.3,4,32),.39,'alloy',7)
        tool_outer, tool_inner = 13.65, 11.55
    else:
        neck = 11.0 if name == 'chorus' else 6.4
        flange = 16.2 if name == 'record' else 19.5
        g.lathe(outer,Y,[(-.95,11.6),(-.95,flange-.8),(.25,flange),(1.65,flange),
                        (2.15,14.8),(neck,14.8),(neck,12.3),(.4,11.6)],
                'dark',64)
        g.tube(thread(outer+Y*2.4,Y,14.75,neck-2.5,8 if name == 'chorus' else 4,32),.38,'steel',7)
        g.ring(outer+Y*1.9,Y,flange-.5,14.8,.6,'alloy',56,.1)
        tool_outer, tool_inner = 12.9, 10.5
        g.ring(outer-Y*.96,Y,flange-1.8,flange-2.4,.3,'alloy',72,.08)
    for j in range(12):
        g.ring(outer+Y*1.1,Y,tool_outer,tool_inner,4,'alloy',5,.12,.17,j*tau/12)


def freehub(g, back, tip, driver, socket):
    root, _, _ = socket
    base = back+Y*3
    g.lathe(base,Y,[(4.2,9),(4.2,21.7),(3.5,23),(1,23),(0,21.8),
                    (-1.8,20.1),(-2.8,root+.1),(-3.4,root-.25),
                    (-3.4,13.6),(0,9)],'dark',72)
    g.ring(base+Y*2.8,Y,22.4,21.4,.9,'red',64,.13)
    if driver == 'XDR':
        g.ring(back-Y*2.2,Y,root,13.7,5.5,'alloy',64)
        splines(g,back-Y*1.3,5.5,socket,'steel')
        g.lathe(back,Y,[(-2.7,16.55),(-9.7,16.55),(-12,15.25),(-17,13.5),
                        ((tip-back).y,12.05),((tip-back).y,10.4),(-6,10.4),(-2.7,13.7)],
                'alloy',64)
        g.tube(thread(back-Y*9.45,Y,16.75,5.2,5,32),.41,'steel',7)
        return
    width = (back-tip).length
    p = back.lerp(tip,.5)
    g.ring(p,Y,root,14.9,width,'alloy',72)
    splines(g,p,width-.3,socket,'steel')
    g.tube(thread(tip+Y*.5,Y,14.85,6.2,6,32),.44,'dark',7)
    g.ring(back+Y*.15,Y,19.3,14.75,1.5,'steel',60,.25)
