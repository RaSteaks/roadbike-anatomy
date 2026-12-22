from math import cos, sin, pi, tau
from config import BUILDS
from lib.geom import X, Y, Z, Shape, Vector, curve, thread
from lib.hierarchy import empty, part


def hood(g, p, option, side, cable=False):
    brand = option['brand']
    # Long, dipped palm rest with a rubber skirt continuing down the
    # sides. Keep the clamp and piston inside, accessible from below.
    rear = [(-87,12,14,16),(-81,8,17,19),(-72,6,18,20),(-53,5,18.5,20),
            (-38,4,17.5,19),(-25,5,17,19),(-15,8,17,21)]
    peak, height, width = {
        'dura-ace': (23, 51, 17), 'ultegra': (22, 50, 17.5),
        '105': (21, 53, 19), '105-di2': (22, 52, 18.5),
        'red': (26, 43, 16.5), 'force': (24, 46, 17.5), 'rival': (20, 56, 19),
        'record': (17, 54, 18), 'chorus': (16, 55, 18.5),
    }[option['id']]
    if cable:
        # A cable seat fits under a lower, shorter nose. Keep the bar
        # clamp and pivot fixed when swapping the two lever versions.
        peak, height, width = {
            'Shimano': (16,42,16), 'SRAM': (14,41,16.5), 'Campagnolo': (14,48,17),
        }[brand]
    nose = [(-4,13,width,23),(7,19,width,24),(peak-4,height-23,width,21),
            (peak+3,height-18,width-.8,18),(peak+11,height-19,width-3,14),
            (peak+16,height-20,width-6,9),(peak+18,height-21,6,5)]
    if brand == 'Campagnolo':
        nose[2] = (11,height-24,width,22)
    sections = curve([(x,z,h) for x,z,w,h in rear+nose],4)
    widths = curve([(w,0,0) for x,z,w,h in rear+nose],4)
    rim = [-1.03+i*(pi+2.06)/32 for i in range(33)]
    g.loft([[p+X*x+Y*(w.x-t)*cos(a)+Z*(z+(h-t)*sin(a))
             for t,angles in ((0,rim),(2.1,rim[::-1])) for a in angles]
            for (x,z,h),w in zip(sections,widths)],'rubber')
    # Moulded chevrons are on the inboard flank, below the palm surface.
    for j in range(8):
        path = []
        for k in range(5):
            i = 6+j+k
            x,z,h = sections[i]
            a = -.59+.13*k
            path.append(p+X*x-Y*side*widths[i].x*cos(a)+Z*(z+h*sin(a)))
        g.tube(path,.4,'tread',7)
    clamp = p-X*74+Z*8
    g.ring(clamp,X,15.7,13.9,10,'alloy',36,.4,tau-.35,1.27)
    g.tube([clamp-Z*12,clamp+X*8-Z*15,p-X*42-Z*6],
           [(5,3),(5,3),(7,5)],'dark',16)
    g.bolt(clamp+X*5-Z*17,Z,3,'steel',-1)
    g.tube([p-X*61+Z*6,p-X*24+Z*5,p+Z*4,p+X*13+Z*14,p+X*(peak+11)+Z*(height-21)],
           [(13,10),(14,13),(16,14),(15,12),(10,8)],'ink',28,Y)
    for sign in (-1,1):
        g.tube([p-X*13+Y*sign*12+Z*6,p+Y*sign*13,p+X*14+Y*sign*11+Z*12],
               [(3,7),(4,9),(3,6)],'carbon',16)
    if cable:
        g.rod(p-X*8+Z*6,p-X*15+Z*9,3,'dark',16)
        if option['id']=='chorus':
            # Ergopower releases the brake at a transverse pin on the lever.
            pin = p+X*10+Z*8
            g.rod(pin-Y*19,pin+Y*19,2.2,'steel',24)
            g.ring(pin+Y*side*18.7,Y,3.45,1.85,2.5,'alloy',24)
        if option.get('rim') and brand=='Shimano':
            # The rim Di2 lever is wired. Its connector exits under the hood.
            for y in (3,9):
                g.ring(p-X*59+Z*2+Y*side*y,X,2.8,1.5,7,'dark',20)
    else:
        g.rod(p-X*4+Z*4,p-X*13+Z*8,4,'alloy')
    if option['shift'] == 'electronic' and not cable:
        q = p-X*43+Y*side*11+Z*10
        g.ring(q,Y,9,6,3,'ink',24)
        g.block(q+Y*side*1.5,(12,2,9),'dark',1)


def lever(g, p, option, side):
    brand = option['brand']
    tip = {'Shimano': -26,'SRAM': -20,'Campagnolo': -30}[brand]
    length = {'Shimano': 107,'SRAM': 104,'Campagnolo': 102}[brand]
    finish = 'alloy' if option['id'] in ('105','105-di2','rival') else 'carbon'
    g.ring(p,Y,10,3.8,24,finish,36,1)
    # The blade first clears the hinge forwards, then sweeps towards
    # the lower grip. A rolled toe replaces the flat end of a round rod.
    path = curve([p+X*x+Y*side*y+Z*z for x,y,z in [
        (5,0,2),(9,0,-12),(6,2,-25),(-6,5,-50),(tip+5,7,-82),
        (tip,9,-length+10),(tip+1,9,-length+3),(tip+3,9,-length)]],5)
    sizes = curve([(12,9,0),(11,9,0),(10,8,0),(9,7,0),(7,5.5,0),
                   (7.5,5,0),(5.6,4,0),(1,.9,0)],5)
    g.tube(path,[(v.x,v.y) for v in sizes],finish,28,Y)
    g.rod(p-Y*17,p+Y*17,3.8,'dark',24)
    for s in (-1,1):
        g.ring(p+Y*s*16.6,Y,4.3,3.4,1.3,'ink',28)
    g.bolt(p-X*10-Z*5,X,3.2,'steel',-1)


def controls(g, p, option, side):
    brand = option['brand']
    electronic = option['shift'] == 'electronic'
    pivot = p-X*7-Y*side*6-Z*8
    if not electronic:
        # The shift cable drum turns independently from the hydraulic pushrod.
        drum = p-X*23-Y*side*5+Z*3
        g.ring(drum,Y,10.7,4.5,7,'alloy',28)
        g.gear(drum+Y*side*4,15,9.7,4,2,'steel')
        g.rod(drum-Y*5,drum+Y*5,4.5,'ink',18)
        g.tube([drum,pivot+Z*4,pivot],(4.5,5),'dark',14)
        stop = p-X*41+Z*9
        g.rod(drum-X*9+Z*3,stop,1.25,'steel',10)
        g.ring(stop+X*1.5,X,2.6,1.3,4,'dark',18)
    if option['id'] == 'chorus':
        q = p-X*34-Y*side*16+Z*5
        g.rod(q+Y*side*7,q-Y*side*5,3.5,'alloy')
        g.block(q-Y*side*5,(16,10,10),'ink',3)
    elif option['id'] == 'red':
        q = p-X*28-Y*side*16+Z*16
        g.block(q,(12,5,8),'dark',2)
        g.block(q-Y*side*3,(8,2,5),'tread',.7)
    g.rod(pivot-Y*5,pivot+Y*5,3.7,'alloy')
    if option['id']=='record':
        # Wireless 12s has two independently shaped keys behind the blade.
        for depth in (33,53):
            q = p-X*(depth*.46)-Z*depth-Y*side*5
            g.tube([pivot,q+X*7+Z*6,q],[(2.8,3.6),(3.5,4.3),(3,3)],'black',14,Y)
            g.ring(q,Y,8,3.7,7,'carbon',28,.8)
            g.tube([q-X*6+Z*4,q-X*8-Z*2,q-X*6-Z*6],(4,2.1),'tread',12,Y)
        return
    pad = p-X*24-Y*side*5-Z*60
    g.tube([pivot,pivot-X*3-Z*19,pad],[(3.2,5),(4,6),(5,8)],'ink',16,Y)
    g.tube([pad+X*x-Z*d for x,d in [(11,-23),(3,-14),(-4,0),(-7,14),(-7,22)]],
           [(3,4),(6,8),(6,9),(5,6),(3,2)],'ink',20,Y)
    for i in range(6):
        q = pad-X*(10+i*.93)+Z*(8-i*3)
        g.rod(q-Y*3,q+Y*3,.55,'tread',8)
    if brand == 'Shimano' and electronic:
        q = pad+X*9+Y*side*6+Z*21
        g.tube([pivot+Y*side*5,q+Z*6,q-X*4-Z*9],
               [(3,3),(5,6),(4,5)],'dark',16,Y)


def hydraulics(g, option):
    brand = option['brand']
    cylinder = -X*33+Z*(3 if brand == 'SRAM' else 1.5)
    # A section through the outboard wall shows the piston, spring and seals.
    g.ring(cylinder,X,9.4,6.6,40,'alloy',36,.5,tau-1.45,pi+.72)
    g.ring(cylinder-X*20,X,10.2,5.8,5,'dark',32)
    g.ring(cylinder+X*19,X,9.4,4.3,4,'dark',32)
    g.rod(cylinder-X*12,cylinder+X*13,4.4,'steel',24)
    for x in (-8,6):
        g.ring(cylinder+X*x,X,6.15,3.7,2.7,'black',28)
    g.tube(thread(cylinder+X*7,X,5.4,11,5,14),.64,'alloy',8)
    tip = -X*12+Z*8
    g.rod(cylinder+X*14,tip,3.8,'alloy',14)
    g.ball(tip,4.1,'steel',12)
    g.rod(cylinder-X*21,cylinder-X*28,3.9,'gold',10)
    g.rod(cylinder-X*27,cylinder-X*34,2.6,'rubber',12)

    reservoir = cylinder+Z*10
    if option['id'] == 'rival':
        reservoir += X*10+Z*4
    g.rod(cylinder-X*11+Z*5,reservoir-X*11-Z*3,4.8,'alloy',16)
    g.rod(cylinder+X*9+Z*5,reservoir+X*9-Z*3,4.5,'dark',16)
    g.block(reservoir-Z*5,(34,19,4),'carbon',1.5)
    g.block(reservoir+Y*6.5,(33,3,11),'ink',1.4)
    for side in (-1,1):
        g.block(reservoir+X*side*15,(4,14,10),'carbon',1)
    g.block(reservoir-Z*1.4,(27,12,3),'blue',1)
    g.block(reservoir+Z*3,(30,14,1.6),'rubber',.6)
    g.block(reservoir+Z*5,(35,16,2.6),'alloy',.8)
    for side in (-1,1):
        g.bolt(reservoir+X*side*12+Y*3+Z*6.5,Z,2.8,'steel')


def grips(parent, option, positions, *, cable_only=False):
    for kind in (('cable',) if cable_only else ('hydraulic','cable')):
        g = Shape(parent,'hood-'+kind)
        for p,side in positions:
            hood(g,p,option,side,kind=='cable')
        g.finish()['actuation'] = kind


def build(option=BUILDS['groupset'][0]):
    root = empty('Control')
    g = part(root,'shifter-hood',(0,0,76),-X*24)
    grips(g.parent,option,[(Vector(),-1)])
    g = part(root,'shifter-lever',(57,-24,-29),-X*7-Z*49)
    lever(g,Vector(),option,-1)
    g.finish()
    g = part(root,'shifter-switch',(0,-64,-21),-Z*48)
    controls(g,Vector(),option,-1)
    g.finish()
    g = part(root,'shifter-master',(-48,22,-14),-X*39)
    g.parent['actuation'] = 'hydraulic'
    hydraulics(g,option)
    g.finish()
    g = part(root,'shifter-cable',(-48,22,-14),-X*39)
    g.parent['actuation'] = 'cable'
    nipple = -X*12+Z*7
    stop = -X*56+Z*14
    g.rod(nipple-Y*5,nipple+Y*5,4.2,'steel',20)
    g.ring(nipple,Y,6.2,4.3,11,'ink',26,.35,pi*1.5,.4)
    g.tube(curve([nipple,nipple-X*6+Z*5,stop,stop-X*15]),.95,'steel',12)
    g.ring(stop,X,4.9,1.2,11,'alloy',24)
    g.rod(stop-X*4,stop-X*22,2.8,'rubber',16)
    g.finish()
    return root
