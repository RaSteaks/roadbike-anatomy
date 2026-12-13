from math import pi, tau
from lib.geom import X, Y, Z, O, radial
from lib.hierarchy import empty, part


def plate(g,p,mat,quick=False):
    for i in range(2):
        q=p+X*12.7*i
        g.ring(q,Y,4.18,1.88,.86,mat,36,.14)
        if quick and (i==1)==(p.y<0):
            # The two keyhole ends face in opposite directions.
            along = X if i==0 else -X
            g.ring(q+along*2,Y,2.85,2.15,.96,'alloy',28)
            for sign in (-1,1):
                start = q+Z*sign*2.1
                g.rod(start,start+along*2,.42,'alloy',10)
    g.tube([p+X*d for d in [2.4,4.5,6.35,8.2,10.3]],
           [(.41,3.4),(.43,2.9),(.43,2.68),(.43,2.9),(.41,3.4)],mat,12)


def build():
    root=empty('RollerChain')
    g=part(root,'chain-inner',(0,-5,0))
    for j in (-2,0):
        for s in (-1,1):
            plate(g,X*j*12.7+Y*s*1.62,'alloy')
        for i in (0,1):
            g.ring(X*(j+i)*12.7,Y,2.43,1.78,2.8,'dark',32)
    g.finish()
    g=part(root,'chain-outer',(0,-14,0))
    for s in (-1,1):
        plate(g,-X*12.7+Y*s*2.56,'steel')
    g.finish()
    g=part(root,'chain-pin',(0,17,0))
    for j in (-2,-1,0):
        g.ring(X*12.7*j,Y,1.76,.73,6.13,'steel',28,.15)
    g.finish()
    g=part(root,'chain-roller',(0,6,0))
    for j in range(-2,2):
        g.lathe(X*12.7*j,Y,[(-1.15,2.45),(-1.15,3.52),(-.94,3.78),
                          (.94,3.78),(1.15,3.52),(1.15,2.45)],'gold',40)
    g.finish()
    g=part(root,'chain-link',(0,-22,0),X*19)
    for s in (-1,1):
        plate(g,X*12.7+Y*s*2.56,'gold',True)
        q=X*(12.7 if s==-1 else 25.4)
        g.rod(q-Y*3.05,q+Y*3.05,1.7,'steel')
        g.ring(q+Y*s*2.9,Y,2.15,.9,.7,'dark',24)
    g.finish()
    return root
