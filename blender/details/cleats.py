"""Standalone comparisons in mounting orientation, centred at the cleat."""
from lib.geom import O, X, Y, Z, Shape
from lib.hierarchy import empty, node
from details.pedal_speedplay import housing, rounded, spring


def build(kind):
    root = empty('Cleat-'+kind)
    part = node(root,'cleat',(0,0,12))
    if kind == 'speedplay':
        # Reuse the engagement geometry, centring its -4 to +8.5 mm envelope.
        carrier = empty('Walkable',part)
        carrier.location.z = -.00225
        housing(Shape(carrier,'walkable-cover'))
        spring(Shape(carrier,'walkable-spring'))
    elif kind == 'spd':
        mountain(Shape(part,kind))
    else:
        road(Shape(part,kind),kind == 'keo')
    return root


def road(g,keo):
    # Same nominal 3-hole shoe pattern as the pedal detail. The rear hook,
    # toe and walking pads differ independently of the fastener positions.
    half = ([(-32,0),(-31,16),(-27,26),(-22,30),(-10,30),(0,27),
             (14,17),(27,14),(32,10),(33,0)] if keo else
            [(-34,0),(-33,17),(-27,23),(-26,32),(-23,35),(-12,35),
             (-5,31),(5,23),(13,15),(30,13),(35,9),(35,0)])
    edge = half+[(x,-y) for x,y in reversed(half[1:-1])]
    mounts = [(18,0),(-13,16),(-13,-16)]
    windows = [rounded(x,y,19,13,2) for x,y in mounts]
    if not keo:
        windows.append(rounded(-9,0,18,10,3))
    plastic = 'foam' if keo else 'ink'
    pad = 'rubber' if keo else 'yellow'
    g.plate(O,[edge,*windows],-4,1.5,plastic,.7,frame=(X,Y))
    for x,y in mounts:
        p = X*x+Y*y
        g.block(p+Z*.95,(11,11.4,1.5),'alloy',.65)
        g.bolt(p-Z*.85,Z,4.15,'steel',-1)
        g.rod(p+Z*1.6,p+Z*4,2.5,'steel',24)
        for i in range(-3,4):
            g.block(p+X*i*2.3+Y*7.5-Z*1.55,(.52,1.7 if i==0 else 1,.36),'dark',.14)
    heel = -27 if keo else -29
    g.block(X*heel-Z*2,(7,36,4),plastic,1.25)
    g.block(X*(heel+3)-Z*3.85,(3.5,31,2),'carbon',.8)
    g.block(X*30-Z*1.75,(7,21,3.6),plastic,1.2)
    g.block(X*30-Z*3.6,(6,19,2.7),pad,.95)
    for j in range(-3,4):
        g.block(X*30+Y*j*2.5-Z*4.96,(4.5,1.25,.6),pad,.26)
    for sign in (-1,1):
        y = sign*(25.5 if keo else 30)
        g.block(-X*16+Y*y-Z*2.7,(18,7,4.5),pad,1.35)
        for i in range(-3,4):
            g.block(X*(-16+i*2.3)+Y*y-Z*5,(1.2,5,.68),pad,.3)
        # Raised anti-slip strips on the shoe face.
        for i in range(7):
            g.block(X*(-19+i*3)+Y*sign*24.5+Z*4,(1.4,2.3,.65),'tread',.28)
        g.block(X*15+Y*sign*10+Z*4,(13,2,.65),'tread',.28)
    if keo:
        g.block(-X*6-Z*1.8,(14,13,1.4),'rubber',.68)
        g.block(-X*6+Z*4,(12,10,1),'dark',.45)
        g.ring(-X*6-Z*2.55,Z,3.6,2.5,.6,'alloy',32)
    g.finish()


def mountain(g):
    # Short forged nose, hooked heel, transverse two-screw clamp and teeth.
    half = [(-17,0),(-17,6),(-14,8),(-11,6),(-8,7),(-6,12),
            (6,12),(9,7),(13,6),(15,8),(17,6),(17,0)]
    edge = half+[(x,-y) for x,y in reversed(half[1:-1])]
    g.plate(O,[edge,rounded(0,0,10,21,2)],-2.6,1.1,'dark',.52,frame=(X,Y))
    g.block(-Z*1.4,(11,22,2),'alloy',.85)
    for sign in (-1,1):
        p = Y*sign*7
        g.bolt(p-Z*2.6,Z,3.7,'steel',-1)
        g.rod(p-Z,p+Z*2.55,2.45,'steel',24)
        g.block(X*sign*13-Z*1.35,(8,12,3.6),'dark',1.05)
        g.block(X*sign*15-Z*3,(4,13,1.85),'alloy',.65)
        for i in range(-2,3):
            g.block(X*sign*10+Y*i*2.2+Z*2.9,(4,1.2,1.6),'alloy',.55)
    g.finish()
