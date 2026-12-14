"""Speedplay Zero study. +X toe, +Y crank, Z=0 at the spindle, dimensions in mm."""
from math import pi, tau, cos, sin

from lib.anim import track
from lib.geom import Shape, Vector, O, X, Y, Z, arc, radial, thread
from lib.hierarchy import empty, node

# Direct four-hole mounting, 8.5 mm stack. The 40 mm puck, screw centres
# and spring section are visual estimates, not manufacturing dimensions.
SCREWS = [(x,y) for x in (-20,20) for y in (-17,17)]


def build():
    root = empty('Speedplay')
    body = node(root,'pedal-body',(0,0,-8))
    spindle = node(root,'pedal-spindle',(0,95,-20))
    retention = node(root,'pedal-retention',(-25,0,40))
    cleat = node(root,'cleat',(15,0,85))
    shoe = node(root,'shoe',(15,0,150))
    shoe['optional'] = True
    pedal(body,spindle)

    # Keep the explosion on the part nodes and the press on their children.
    # Both sides of the split ring flex over the lip, then seat in the waist.
    for part, make in [(cleat,housing),(retention,spring),(shoe,sole)]:
        carrier = empty('HINGE_'+part['id'],part)
        make(Shape(carrier))
        keys = {'location':[(f,Z*h) for f,h in
                [(0,.027),(26,.008),(43,0),(77,0),(94,.008),(120,.027)]]}
        if part == retention:
            keys['scale'] = [(f,(x,1,1)) for f,x in
                             [(0,1),(25,1),(32,1.12),(39,1.12),(43,1),
                              (77,1),(81,1.12),(88,1.12),(95,1),(120,1)]]
        track(carrier,'mech_clip',keys)
    return root


def pedal(body,spindle):
    g = Shape(body)
    g.ring(Y*1.5,Y,6.85,5.8,37,'ink',64,.55)
    # Two lobes leave a through bore along the spindle. The stainless
    # contact rails and ramps are identical on both faces.
    for sign in (-1,1):
        a = pi if sign < 0 else 0
        g.ring(O,Z,18.1,5.9,10,'carbon',64,.8,2.46,a-1.23)
        for side in (-1,1):
            g.ring(Z*side*4.4,Z,20,13.6,4.6,'ink',64,.85,2.36,a-1.18)
            g.ring(Z*side*6.35,Z,19.65,14.4,1.25,'steel',64,.45,2.38,a-1.19)
            g.ring(Z*side*6.3,Z,14.15,12.9,1.05,'alloy',48,.25,2.13,a-1.065)
            for angle in (-.77,.77):
                p = radial(a+angle,Z)*16.7+Z*side*6.65
                g.ring(p,Z,2.1,1.67,.74,'dark',28)
                g.bolt(p,Z,1.63,'alloy',side)
    g.ring(-Y*17,Y,6,2.8,1.1,'alloy',48)
    g.bolt(-Y*17.3,Y,3,'black',-1)
    g.finish()

    g = Shape(spindle)
    g.rod(-Y*16,Y*24,3.45,'steel',48)
    g.lathe(O,Y,[(19,3),(19,5),(24,5.8),(30,5.5),(46,6.3),(50,7.6),
                 (51,8.1),(53,8.1),(53,3)],'steel',64)
    g.ring(Y*22,Y,6.45,5,3,'rubber')
    g.ring(Y*26,Y,5.84,5,1,'dark')
    g.ring(Y*59.5,Y,6.45,4.55,13,'alloy')
    g.ring(Y*59.5,Y,5.4,4.6,13,'dark',6)
    g.tube(thread(Y*53.4,Y,6.66,12.7,10),.46,'steel',10)
    g.ring(Y*6,Y,5.7,5.3,9,'gold')
    for i in range(18):
        p = Y*6+radial(tau*i/18)*4.38
        g.rod(p-Y*4,p+Y*4,.88,'steel',12)
    for y in (-14,15):
        p = Y*y
        g.ring(p,Y,5.78,5.35,5,'alloy')
        g.ring(p,Y,3.85,3.45,5,'steel')
        for i in range(16):
            g.ball(p+radial(tau*i/16)*4.6,.75,'steel',10)
        g.ring(p-Y*2,Y,5.35,3.85,.7,'rubber')
    g.finish()


def rounded(x,y,w,h,r):
    return [(x+sx*(w/2-r)+r*cos(a),y+sy*(h/2-r)+r*sin(a))
            for i,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])
            for a in [(i+j/8)*pi/2 for j in range(9)]]


def housing(g):
    holes = [rounded(x,y,6,9,2.8) for x,y in SCREWS]
    g.plate(O,[rounded(0,0,53,49,10),*holes],-8.5,-7.1,'alloy',.35,frame=(X,Y))
    # Wear pad inside the cleat recess, between the pedal's contact rails.
    g.ring(Z*7.02,Z,11.6,8.8,.28,'dark',64)
    g.ring(Z*7.02,Z,7.6,6.9,.28,'steel',64)
    # The open throat clears the axle on the crank side during entry.
    throat = [(v.x,v.y) for v in arc(O,20.8,2.03,tau+1.11,80,Z)]
    for w,h,r,lo,hi,mat in [(55,51,11,3.4,7.1,'ink'),(56,52,12,-1,3.4,'dark'),
                            (59,55,13,-3,-1,'rubber')]:
        edge = rounded(0,0,w,h,r)
        outline = edge[:9]+[(9,h/2)]+list(reversed(throat))+[(-9,h/2)]+edge[9:]
        g.plate(O,[outline,*holes],-hi,-lo,mat,.4,frame=(X,Y))
    for x,y in SCREWS:
        p = X*x+Y*y
        g.rod(p-Z,p+Z*7.7,2,'alloy')
        g.ring(p-Z*2,Z,4.15,2,2.2,'black',36)
        g.bolt(p-Z*2.55,Z,3.35,'steel',-1)
    for sign in (-1,1):
        for i in range(-4,5):
            g.block(X*sign*25.3+Y*i*2.7-Z*3.3,(5.4,1.75,1.4),'tread',.48)
        for i in range(5):
            g.block(X*sign*(11+i*2.8)+Y*23-Z*3.25,(1.7,5,1.25),'tread',.45)
        g.bolt(X*sign*7-Y*24-Z*2.9,Z,1.65,'alloy',-1)
    g.finish()


def spring(g):
    path = arc(O,19.35,2.14,tau+1,76,Z)
    for end,sign in [(0,-1),(-1,1)]:
        p = path[end]
        g.ring(p+Y*2,Z,2.6,1.15,2.35,'steel',32)
        g.tube([p,p+X*sign*3,p+X*sign*4-Y*3],1.1,'alloy')
    g.tube(path,1.16,'steel',16)
    g.ring(O,Z,22.1,20.9,1.55,'gold',80,.25,4.1,2.66)
    g.finish()


def sole(g):
    edge = [(-54,-28),(-49,-34),(-29,-40),(0,-44),(25,-43),(45,-38),
            (54,-31),(54,30),(44,37),(23,41),(0,42),(-26,38),(-47,33),(-54,27)]
    g.plate(O,[edge,*[rounded(x,y,5,5,2.35) for x,y in SCREWS]],
            -14,-8.5,'carbon',.85,frame=(X,Y))
    for x,y in SCREWS:
        g.ring(X*x+Y*y+Z*13,Z,4,2,2.4,'steel')
    for sign in (-1,1):
        for y in range(-16,17,8):
            g.block(X*sign*40+Y*y+Z*8.4,(12,3,1),'rubber',.45)
    g.finish()
