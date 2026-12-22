"""A shortened road Bowden cable, peeled in stages from the handlebar end."""
from math import pi, tau
from lib.geom import O, X, Y, Z, Shape, radial, thread
from lib.hierarchy import empty, part


def build():
    root = empty('BrakeCable')
    g=part(root,'brake-inner',(-24,-9,12),-X*56,direction=(.55,-1,.44))
    # The cable stays continuous through the hollow ferrules and adjuster.
    g.rod(-X*75,X*85,.39,'steel',16)
    for j in range(8):
        g.tube([-X*75+X*(160*i/320)+radial(tau*(j/8+i/20),X)*.58
                for i in range(321)],.244,'steel' if j%2 else 'alloy',7)
    g.lathe(-X*75,X,[(-5,.1),(-5,2),(-4,3.15),(-1,3.15),(2,2.7),
                      (4,1.45),(6,1),(6,.2)],'machined',36)
    g.ring(X*82,X,1.4,.82,7.7,'alloy',28,.3)
    g.rod(X*85,X*86,1.19,'steel',18)
    for x in (80,83):
        g.ring(X*x,X,1.46,1.1,.51,'dark',24,.1)
    g.finish()
    g=part(root,'brake-housing',(-5,0,-10),-X*22,direction=(.38,-1,.41))
    # Expose successive layers at staggered cut ends. Leave part of the
    # jacket in section so the helix remains visible in the assembled view.
    g.ring(-X*24,X,1.39,.97,68,'foam',44,.09)
    g.tube(thread(-X*51,X,1.75,61,67,24),.39,'alloy',9)
    g.ring(-X*19,X,2.54,2.12,42,'black',48,.13,tau-2.05,pi+.65)
    g.ring(X*6,X,2.54,2.12,8,'black',48,.13)
    g.ring(X*57,X,2.54,.97,19,'black',48,.17)
    g.finish()
    g=part(root,'brake-ferrules',(6,-18,-4),X*22,direction=(.55,-1,.38))
    for x,s in ((10,1),(47.5,-1),(66.5,1)):
        p=X*x
        g.lathe(p,X*s,[(-5,2.57),(-5,2.91),(-4.6,3.19),(.6,3.19),(1.8,2.63),
                       (1.8,1.05),(0,1.05),(0,2.57)],'steel',40)
        for d in (-3.5,-2.1):
            g.ring(p+X*s*d,X,3.22,3.03,.42,'dark',28,.1)
    g.ring(X*68.5,X,4.1,1.07,1.5,'dark',36)
    g.ring(X*66.4,X,4.1,3.26,3.2,'ink',40)
    g.tube([X*68-Z*3,X*68-Z*6,X*64-Z*9],(2.8,3.2),'paint',20,Y)
    g.finish()
    g=part(root,'brake-inline',(18,6,9),X*29,direction=(.55,-1,.42))
    g.ring(X*18,X,3.45,1.08,12.2,'alloy',36)
    g.tube(thread(X*13,X,3.45,9,9,24),.26,'steel',7)
    g.ring(X*16,X,5.5,3.55,4.2,'dark',40,.32)
    for i in range(16):
        q=X*16+radial(tau*i/16,X)*5.55
        g.rod(q-X*1.8,q+X*1.8,.31,'alloy',8)
    g.lathe(X*33,X,[(-12,1.08),(-12,4.3),(-10,5.21),(6,5.21),(10,4.7),
                    (13,4.7),(13,1.09)],'ink',48)
    g.ring(X*43,X,4.82,4.3,1.6,'steel',40,.15)
    pin=X*27+Z*5.6
    g.rod(pin-Y*4,pin+Y*4,2.3,'dark',28)
    g.bolt(pin-Y*4,Y,1.92,'steel',-1)
    g.tube([pin,pin+X*4+Z*2,pin+X*12+Z*2,pin+X*15+Z*3],
           [(2.7,1.9),(2.5,1.28),(2.5,1.12),(2.4,.9)],'brake-edge',20,Y)
    g.finish()
    return root
