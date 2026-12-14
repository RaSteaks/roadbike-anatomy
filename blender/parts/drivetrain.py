"""Hydraulic caliper and pad solids, in local millimetres."""
from math import sin, pi, tau
from lib.geom import X, Y, Z, Vector, radial, thread


def caliper_inlet(front):
    # The front elbow turns outboard before the hose rises past the 160 plate.
    # The rear fitting clears the top of the left chainstay before the hose bends.
    return (Vector((17,15,8)), Vector((28,27,14))) if front else (
        Vector((9,16,8)), Vector((17,19,22)))


def caliper_body(g, front=False):
    # The opposed cylinder bores open towards the disc. The two crossbars
    # sit outside its swept diameter and frame the pad loading opening.
    post = 18 if front else 15.5
    first = len(g.verts)
    for s in (-1,1):
        g.ring(Y*s*13,Y,16.4,11.15,13,'ink',48,1.65)
        g.rod(Y*s*19,Y*s*21,14.2,'ink',40)
        g.ring(Y*s*20.5,Y,13.5,11.7,1.8,'dark',48)
        g.ring(Y*s*21,Y,11.8,10.8,1.6,'carbon',48,.35)
        for x in (-post,post):
            p = Y*s*13+X*x
            g.tube([p-Z*(8 if front else 4),p+Z*3,p+Z*13],[(5.5,6),(7.2,7.3),(7,6.3)],'ink',20,Y)
            g.bolt(p+Y*s*7+Z*12,Y,4,'alloy',s)
    for x in (-post-1,post+1):
        g.block(X*x+Z*13,(10,36,7.5),'ink',3)
    if front:
        # Recess the inboard cap and bridge bolt heads, keeping the pad
        # pocket and piston stroke intact. The opposite face carries the hose.
        for v in g.verts[first:]:
            if v.y < -14:
                v.y = -14+(v.y+14)*.48
    g.block(-X*3+Z*11+Y*17,(10,10,9),'ink',2)
    g.rod(-X*3+Y*18+Z*14,-X*3+Y*18+Z*18,2.9,'alloy',12)
    g.rod(-X*3+Y*18+Z*18,-X*3+Y*18+Z*20,2.6,'black',16)
    inlet, end = caliper_inlet(front)
    g.rod(inlet,inlet.lerp(end,.46),5.2,'ink',20)
    g.rod(inlet.lerp(end,.31),inlet.lerp(end,.76),4.5,'alloy',6)
    g.rod(inlet.lerp(end,.73),end,3.6,'black',14)


def pad(g, s):
    # The friction face starts at ±1.85 mm and stays above the spider.
    g.block(Y*s*3,(26,13.3,2.3),'copper',1,Y)
    g.block(Y*s*4.7,(29,16.1,1.6),'alloy',.7,Y)
    g.ring(Y*s*5.4+Z*11,Y,4.65,1.88,2,'alloy',28,.45)
    for x in (-4,4):
        g.block(X*x+Y*s*5.4+Z*12,(2.7,2,11),'alloy',.55)
    g.block(Y*s*6+Z*19,(26,3,10),'dark',1)
    for i in range(-4,5):
        q = X*i*2.8+Y*s*8+Z*15
        g.tube([q,q+Z*4+Y*s*1.4,q+Z*(11-abs(i)*.85)+Y*s*1.6],
               [(.74,2.7),(.69,3.2),(.5,2.4)],'alloy',12,X)
