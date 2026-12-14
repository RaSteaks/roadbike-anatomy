"""Three Presta interfaces, viewed from the tyre towards the hub (+Z)."""
from math import cos, sin, pi, tau
from lib.geom import O, X, Y, Z, Shape, radial, thread
from lib.hierarchy import empty, part
from lib.anim import move


def knurl(g, p, radius, bore, height, count, mat):
    # Alternate ridge and valley radii between chamfered shoulders.
    rows = []
    for i in range(count*2):
        ray = radial(pi*i/count, Z)
        edge = radius if i%2 else radius-.19
        h = height/2
        rows.append([p+ray*r+Z*z for r,z in (
            (bore,-h), (radius-.32,-h), (edge,.28-h),
            (edge,h-.28), (radius-.32,h), (bore,h))])
    g.loft(rows, mat, loop=True)


def presta(g, p, mat):
    g.ring(p+Z*17,Z,2.77,1.75,36,mat,64,.12)
    g.tube(thread(p+Z*3,Z,2.76,31.2,39,32),.21,mat,6)
    g.ring(p+Z*35.35,Z,2.65,1.45,.7,'steel')
    g.ring(p+Z*37,Z,2.56,1.35,2.6,'alloy',6,.14)
    g.ring(p+Z*39,Z,2.1,1.15,1.4,'steel')
    g.rod(p+Z*35,p+Z*46,.86,'steel',32)
    g.tube(thread(p+Z*40,Z,.87,5,10,20),.11,'steel',6)
    knurl(g,p+Z*43,2.25,1,3.2,28,'gold')
    g.ring(p+Z*45.7,Z,1.18,.82,.6,'steel',32,.14)


def tube_wall(g, p, radius, thickness, hole, mat):
    # Wrap a perforated rectangle around the tube. Each ray runs from
    # the valve bore to a cut edge or the seam opposite the valve.
    rows = []
    for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1)):
        for i in range(24):
            t = 1-i/12
            u,v = (sx*t,sy) if sx==sy else (sx,sy*t)
            x,y = pi*radius*u,14*v
            scale = hole/(x*x+y*y)**.5
            path = [scale+(1-scale)*j/48 for j in range(49)]
            rows.append([p+Y*(y*k)+radial(pi/2-x*k/radius,Y)*r
                         for r,steps in ((radius,path),(radius-thickness,reversed(path)))
                         for k in steps])
    g.loft(rows,mat,loop=True)


def build():
    root = empty('Valves')
    p = -X*36
    g = part(root,'inner-tube-valve',-X*12,p+Z*11)
    presta(g,p,'steel')
    tube_wall(g,p-Z*11,11,.95,2.9,'foam')
    g.lathe(p,Z,[(-1,2.76),(-.1,8),(.45,7.7),(1,5),(2.6,3.5),(2.6,2.76)],'rubber')
    g.ring(p+Z*2.8,Z,3.45,2.77,.55,'alloy')
    g.finish()

    g = part(root,'tubeless-valve',Z*4,Z*15)
    presta(g,O,'blue')
    g.ring(-Z*1.5,Z,5,1.75,1,'blue')
    g.lathe(O,Z,[(-1,2.77),(-1,5.1),(-.6,5.55),(.6,5.55),(3,4.2),(3,2.77)],'rubber')
    g.finish()
    # Separate the rim and nut along the shaft to reveal the seal under
    # the tape. Both meshes remain selectable as the same valve.
    rim = Shape(empty('ValveRim',g.parent),'valve-rim')
    hole = [(3.4*cos(i*tau/64),3.4*sin(i*tau/64)) for i in range(64)]
    for z,h,w,mat in ((3,.55,10,'gold'),(3.55,2,11,'carbon'),(13,2,11,'carbon')):
        rim.plate(O,[[(-w,-14),(w,-14),(w,14),(-w,14)],hole],-z-h,-z,mat,.12,frame=(X,Y))
    for s in (-1,1):
        rim.block(X*s*10.25+Z*9.25,(1.5,28,7.6),'carbon',.2)
    rim.finish()
    move(rim.parent,'L3_explode',Z*5,1)
    nut = Shape(empty('ValveNut',g.parent),'valve-lockring')
    nut.ring(Z*15.6,Z,5.35,3.05,1.2,'rubber',48,.4)
    knurl(nut,Z*18.4,5.1,3,4.4,48,'blue')
    nut.finish()
    move(nut.parent,'L3_explode',Z*10,2)

    p = X*36
    g = part(root,'tubular-valve',X*12,p+Z*10)
    presta(g,p,'steel')
    center = p-Z*12
    tube_wall(g,center,10.6,.9,2.9,'foam')
    g.ring(p-Z*1.3,Z,4.4,1.75,1.1,'rubber')
    tube_wall(g,center,12,1.35,3.1,'tan')
    g.ring(center,Y,13.7,12,28,'rubber',64,.35,pi,pi)
    for s in (-1,1):
        for i in range(3):
            g.ring(center,Y,12.22,11.98,28,'copper',64,.06,.026, .12+i*.05 if s>0 else pi-.15-i*.05)
    # Leave a window in the base tape to expose the crossed stitches.
    for y in (-13,-11,-9,-7,5,7):
        for s in (-1,1):
            g.rod(p+Y*y-X*s*1.6,p+Y*(y+1.8)+X*s*1.6,.26,'edge',10)
    g.ring(center+Y*11.5,Y,12.65,12,5,'edge',48,.15,1.5,pi/2-.75)
    g.ring(p+Z*.35,Z,4.5,2.8,.8,'rubber')
    g.finish()
    return root
