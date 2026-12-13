from math import cos, sin, pi, tau
from config import BUILDS
from lib.geom import X, Y, Z, Vector, curve, thread
from lib.hierarchy import empty, part


def hood(g, p, option, side):
    brand = option['brand']
    rear = [(-65,0,16,16),(-58,2,17,17),(-38,3,17,18),(-19,4,17,19)]
    nose = {
        'Shimano': [(-4,8,18,24),(8,18,18,21),(14,31,12,10),(16,35,7,5)],
        'SRAM': [(-4,8,17,19),(10,15,16,18),(17,22,13,12),(21,25,6,6)],
        'Campagnolo': [(-6,12,19,25),(7,24,18,20),(11,37,14,10),(15,42,7,5)],
    }[brand]
    if option['id'] == 'rival':
        nose = [(-6,10,19,26),(5,22,19,22),(13,37,17,15),(16,45,9,8)]
    if option['id'] == 'ultegra':
        nose = [(-4,8,18,23),(8,18,17,21),(14,30,12,11),(17,34,8,5)]
    if option['id'] in ('105','105-di2'):
        nose = [(-4,8,19,25),(8,18,19,22),(14,32,13,12),(16,36,8,6)]
    # Rubber wraps over the mechanical core. The lower opening clears the
    # lever pivots and lets the assembled interior be seen from underneath.
    x, z, _, _ = nose[-1]
    nose.append((x+2,z-.6,2.25,2.25))
    rim = [(-.48+i*(pi+.96)/22) for i in range(23)]
    g.loft([[p+X*x+Y*(w-thickness)*cos(a)+Z*(z+(h-thickness)*sin(a))
             for thickness, angles in ((0,rim),(2.1,rim[::-1])) for a in angles]
            for x,z,w,h in rear+nose], 'rubber')
    for j in range(8):
        q = p+X*(-61+j*5)+Z*(18+j*.45)
        g.tube([q-Y*13-Z*6,q-Y*7-Z,q,q+Y*7-Z,q+Y*13-Z*6],.8,'tread',8)

    clamp = p-X*57+Z*2
    g.ring(clamp,X,16.9,14.1,12,'alloy',36,.4,tau-.35,1.27)
    g.tube([clamp+Y*3+Z*14,clamp+Y*3+Z*20,p-X*36+Y*3+Z*16],
           [(5,4),(5,4),(7,5)],'dark',14)
    g.bolt(clamp+Y*3+Z*23,Z,3.4,'steel')
    g.tube([p-X*52+Z*10,p-X*24+Z*9,p+Z*6],[(12,6),(13,10),(14,10)],'ink',20)
    for s in (-1,1):
        g.rod(p-X*11+Y*s*8+Z*11,p+Y*s*12,5.5,'dark')
    if option['shift'] == 'electronic':
        q = p-X*43+Y*side*11+Z*10
        g.ring(q,Y,9,6,3,'ink',24)
        g.block(q+Y*side*1.5,(12,2,9),'dark',1)


def lever(g, p, option, side):
    brand = option['brand']
    tip = {'Shimano': (12,-112),'SRAM': (9,-106),'Campagnolo': (4,-105)}[brand]
    width = {'Shimano': (9,7),'SRAM': (10,6),'Campagnolo': (8.8,6.3)}[brand]
    finish = 'alloy' if option['id'] in ('105','105-di2','rival') else 'carbon'
    g.ring(p,Y,12,4.4,25,finish,32,1)
    g.tube(curve([p+X*3-Z*5,p+X*13-Z*28,p+X*18+Y*side*2-Z*61,
                  p+X*17+Y*side*3-Z*92,p+X*tip[0]+Y*side*4+Z*tip[1]]),width,finish,24)
    g.rod(p-Y*16,p+Y*16,4.4,'steel',20)
    for s in (-1,1):
        g.bolt(p+Y*s*16,Y,5.1,'alloy',s)
    g.rod(p-X*4+Z*4,p-X*13+Z*8,4,'alloy')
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
        g.rod(drum-X*9+Z*3,p-X*58+Z*6,1.25,'steel',10)
    if brand == 'Campagnolo':
        q = p-X*34-Y*side*16+Z*5
        g.rod(q+Y*side*7,q-Y*side*5,3.5,'alloy')
        g.block(q-Y*side*5,(16,10,10),'ink',3)
        if electronic:
            g.block(q+X*14-Y*side*3,(9,8,9),'carbon',2)
    elif brand == 'SRAM' and electronic:
        q = p-X*28-Y*side*16+Z*16
        g.block(q,(12,5,8),'dark',2)
        g.block(q-Y*side*3,(8,2,5),'tread',.7)
    g.rod(pivot-Y*5,pivot+Y*5,3.7,'alloy')
    pad = pivot+X*5-Z*(47 if brand == 'SRAM' else 51)
    g.tube([pivot,pivot+X*2-Z*20,pad],[(3.2,5),(4,6),(5,8)],'ink',14)
    g.block(pad,(16,10,30 if brand == 'SRAM' else 25),'ink',3.4)
    for i in range(4):
        q = pad-X*7+Z*(i*4-6)
        g.rod(q-Y*4,q+Y*4,.85,'tread',8)
    if brand == 'Shimano' and electronic:
        q = pad+X*7+Y*side*4+Z*20
        g.rod(pivot+Y*side*5,q,3.5,'dark',12)
        g.block(q,(13,10,19),'carbon',3)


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
    g.rod(cylinder-X*11+Z*5,reservoir-X*11-Z*5,4.8,'alloy',16)
    g.rod(cylinder+X*9+Z*5,reservoir+X*9-Z*5,4.5,'dark',16)
    g.block(reservoir-Z*5,(34,19,4),'carbon',1.5)
    g.block(reservoir+Y*6.5,(33,3,11),'ink',1.4)
    for side in (-1,1):
        g.block(reservoir+X*side*15,(4,14,10),'carbon',1)
    g.block(reservoir-Z*1.4,(27,12,3),'blue',1)
    g.block(reservoir+Z*3,(30,14,1.6),'rubber',.6)
    g.block(reservoir+Z*5,(35,16,2.6),'alloy',.8)
    for side in (-1,1):
        g.bolt(reservoir+X*side*12+Y*3+Z*6.5,Z,2.8,'steel')


def build(option=BUILDS['groupset'][0]):
    root = empty('Control')
    g = part(root,'shifter-hood',(0,0,76),-X*24)
    hood(g,Vector(),option,-1)
    g.finish()
    g = part(root,'shifter-lever',(57,-24,-29),X*13-Z*49)
    lever(g,Vector(),option,-1)
    g.finish()
    g = part(root,'shifter-switch',(0,-64,-21),-Z*48)
    controls(g,Vector(),option,-1)
    g.finish()
    g = part(root,'shifter-master',(-48,22,-14),-X*39)
    g.parent['brake'] = 'disc'
    hydraulics(g,option)
    g.finish()
    g = part(root,'shifter-cable',(-48,22,-14),-X*39)
    g.parent['brake'] = 'rim'
    nipple = -X*12+Z*7
    stop = -X*56+Z*14
    g.rod(nipple-Y*5,nipple+Y*5,4.2,'steel',20)
    g.ring(nipple,Y,6.2,4.3,11,'ink',26,.35,pi*1.5,.4)
    g.tube(curve([nipple,nipple-X*6+Z*5,stop,stop-X*15]),.95,'steel',12)
    g.ring(stop,X,4.9,1.2,11,'alloy',24)
    g.rod(stop-X*4,stop-X*22,2.8,'rubber',16)
    g.finish()
    return root
