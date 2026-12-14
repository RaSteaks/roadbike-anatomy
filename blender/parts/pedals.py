from math import pi, tau, sin, cos
from config import BB, ARM
from lib.geom import X, Y, Z, Vector, radial, thread, curve, Shape, arc, O
from lib.hierarchy import node, empty
from lib.materials import FINISH


def build(cat, detail=False):
    pieces = {}
    for key, shift in [('pedal-body',(0,0,-8)),('pedal-spindle',(0,109,-30)),
                       ('pedal-retention',(-40,0,60)),('cleat',(31,0,135)),
                       ('shoe',(32,0,250)),('power-pedal',(0,150,-31))]:
        pieces[key] = node(cat,key,shift,O if detail else BB+ARM-Y*125)
    pieces['shoe']['optional']=True
    pieces['power-pedal']['meter']='pedal'
    for s in ([-1] if detail else [-1,1]):
        p = O if detail else BB-ARM*s+Y*s*125
        g = Shape(pieces['pedal-body'])
        g.ring(p,Y,10,8,62,'carbon',40,.65)
        for k in (-1,1):
            path = curve([p+Vector((x,k*y,z)) for x,y,z in
                          [(-38,17,2),(-25,24,2),(0,29,1),(17,27,4),(38,13,6)]])
            sizes = curve([(6,8,0),(7,8,0),(7,9,0),(6,6,0),(5,5,0)])
            g.tube(path,[(r.x,r.y) for r in sizes],'ink',20,Y)
            g.block(p+Y*20*k+Z*9.8,(30,16,2),'steel',.85)
            for x in (-11,11):
                g.rod(p+X*x+Y*k*20+Z*10.6,p+X*x+Y*k*20+Z*11,1.55,'dark',16)
        g.block(p+X*40+Z*6,(14,32,10),'carbon',4)
        g.block(p-X*29+Z*3,(13,45,10),'dark',4)
        g.finish()
        g = Shape(pieces['pedal-spindle'])
        g.rod(p-Y*s*66,p+Y*s*28,5.1,'steel',32)
        g.ring(p-Y*s*59.5,Y,6.25,5,13,'alloy',28)
        g.ring(p-Y*s*53,Y,8.6,5,2,'dark',32)
        g.ring(p+Y*s*31,Y,10,5,2.8,'ink',32,.65)
        g.ring(p-Y*s*38,Y,9,4,11,'alloy',12)
        # Opposite pedal threads have opposite handedness.
        g.tube(thread(p-Y*s*66,Y,6.28,s*12,10,20),.47,'steel',7)
        for d in (-23,20):
            g.ring(p+Y*d,Y,9.7,8,7,'alloy',24)
            for i in range(12):
                g.ball(p+Y*d+radial(i*tau/12)*6.7,1.36,'steel',8)
        g.finish()
        g=Shape(pieces['power-pedal'],'meter-pedal-right' if s<0 else 'meter-pedal-left')
        g.ring(p-Y*s*46,Y,13.7,7,8,'ink',32)
        g.ring(p-Y*s*48,Y,14,13,1,'red',32)
        g.ring(p-Y*s*41,Y,12,6,3,'alloy',24)
        for a in (-.2,.2):
            q=p-Y*s*46+radial(a)*13.5
            g.rod(q,q+radial(a)*.65,1.25,'gold',14)
        g.rod(p-Y*s*46+Z*13,p-Y*s*46+Z*14,1.25,'yellow',10)
        g.finish()
        hook=pieces['pedal-retention']
        g=Shape(hook)
        g.block(p+X*41+Z*14,(10,30,11),'ink',3)
        g.block(p+X*34+Z*19,(14,29,5),'carbon',2)
        g.rod(p-X*36-Y*24,p-X*36+Y*24,3,'steel')
        g.tube(thread(p-X*36-Y*12,Y,5,24,10),1,'alloy',7)
        g.finish()
        pivot=empty('HINGE_clip',hook,p-X*36) if detail else hook
        g=Shape(pivot)
        g.tube([p-X*36,p-X*40+Z*9,p-X*38+Z*16,p-X*32+Z*20],
               [(19,5),(18,6),(17,5),(16,3)],'ink',28,Y)
        g.block(p-X*31+Z*20,(14,32,4.8),'carbon',2)
        g.ring(p-X*44+Z*10,X,6.1,3.7,4,'dark',28)
        g.bolt(p-X*46+Z*10,X,4,'steel',-1)
        g.block(p-X*45+Z*10+Y*10,(1.8,3,9),'alloy',.5)
        g.block(p-X*46+Z*11+Y*10,(1,3,2),'red',.35)
        g.finish()
        base=empty('HINGE_cleat',pieces['cleat'],p+X*32+Z*13) if detail else pieces['cleat']
        g=Shape(base)
        # Three elongated windows with sliding washers. Fastener heads
        # face the pedal, leaving the flat back against the shoe sole.
        for k in (-1,1):
            g.tube([p+Vector((x,k*y,15)) for x,y in
                    [(30,8),(12,12),(0,22),(-21,29),(-29,19)]],
                   (4,3),'dark',16,Z)
            g.block(p-X*18+Y*k*30+Z*13,(17,7,7),'yellow',1.6)
        g.block(p-X*26+Z*14,(10,39,5),'carbon',2)
        g.block(p+X*32+Z*14,(9,21,5),'yellow',1.6)
        g.block(p-X*5+Z*15,(33,15,6),'ink',2)
        g.block(p+X*3+Z*15,(7,38,6),'ink',2)
        for x,y in [(19,0),(-12,-16),(-12,16)]:
            q=p+Vector((x,y,15))
            for k in (-1,1):
                g.block(q+Y*k*8,(24,4,6),'ink',1.35)
                g.block(q+X*k*10,(4,14,6),'ink',1.35)
            g.block(q,(14,11,2),'alloy',.9)
            g.bolt(q-Z*1.9,Z,4.25,'steel',-1)
        g.finish()
        # A single right shoe keeps the camera on the cleat instead of the
        # midpoint between the two pedals. The overview omits rider equipment.
        if s == -1:
            shoe(Shape(pieces['shoe']),p)


def shoe(g,p):
    FINISH['microfiber'] = ('939ca7',.04,.56)
    FINISH['overlay'] = ('536579',.09,.48)
    # Shoe last, heel to toe. Each station controls half width, sole camber,
    # upper height and the opening angle of the padded collar independently.
    last = curve([(-190,4,42),(-184,22,40),(-165,32,38),(-135,34,38),(-107,32,37),
                  (-86,32,35),(-62,36,31),(-35,43,27),(0,49,26),(33,47,27),
                  (59,38,31),(77,23,38),(83,5,43)],3)
    shape = curve([(65,0,0),(73,.53,0),(70,.98,0),(61,1.13,0),(66,.96,0),
                   (76,.07,0),(64,0,0),(52,0,0),(43,0,0),(37,0,0),
                   (30,0,0),(17,0,0),(5,0,0)],3)

    def surface(i,a,lift=0):
        x,w,z = last[i]
        h = shape[i].x
        return p+X*x+Y*((w+lift)*sin(a)*(.93-.15*cos(a)))+Z*(z+h*(.28+.72*cos(a))+lift*cos(a))

    sides,lining,sole = [],[],[]
    for i,(x,w,z) in enumerate(last):
        gap = max(0,shape[i].y)
        # The lower edge sits on a thin carbon plate with raised heel and toe.
        side = [surface(i,gap+(1.97-gap)*j/10) for j in range(11)]
        mirror = lambda v: v+Y*2*(p.y-v.y)
        sides.append(side+[mirror(v) for v in reversed(side)])
        if i<=16:
            edge = side[0]
            base = p+X*x+Z*(z+4)
            lining.append([edge,edge-Y*3-Z*4,base+Y*w*.47,base-Y*w*.47,
                           mirror(edge)-Z*4+Y*3,mirror(edge)])
        sole.append([p+X*x+Y*w*k+Z*(z+d) for k,d in
                     ((-1,1),(-1,-2),(-.92,-5),(-.67,-7),(0,-8),(.67,-7),(.92,-5),(1,-2),(1,1))])
    # Outside the collar the mirrored upper meets at a single crest.
    # Collapse the coincident crest edges before triangulating the toe.
    g.loft(sides,'microfiber',closed=False)
    g.loft(lining,'leather',closed=False)
    g.tube([row[0] for row in lining]+[row[-1] for row in reversed(lining[:-1])],2.4,'rubber',9)
    g.loft(sole,'carbon')
    # The underside has three threaded shoe inserts and a forefoot vent.
    for x,y in [(19,0),(-12,-16),(-12,16)]:
        g.ring(p+Vector((x,y,20)),Z,5.5,2.35,4,'alloy',24)
    for y in (-8,-4,0,4,8):
        g.block(p+X*55+Y*y+Z*22,(14,2.4,2),'black',.75)
    g.block(p-X*158+Z*29,(39,40,7),'rubber',3)
    for sign in (-1,1):
        # Reinforced heel cup, quarter seams and toe ventilation.
        g.loft([[surface(i,sign*a,1.1) for a in (1.18+i*.047,1.59+i*.021,1.94)]
                for i in range(13)],'overlay',closed=False,caps=False)
        g.tube([surface(i,sign*(1.18+i*.047),1.4) for i in range(13)],.88,'ink',6)
        g.tube([surface(i,sign*1.9,.9) for i in range(1,len(last)-1)],.95,'overlay',6)
        g.tube([surface(i,sign*(.49+.064*(i-16)),.8) for i in range(16,29)],.65,'overlay',6)
        for i in (21,23,25,27,29,31):
            for k in range(4):
                a = sign*(.28+.19*k+(i%4)*.04)
                g.rod(surface(i,a,.05),surface(i,a,.85),1.14,'foam',7)

    # Cross-lacing follows the instep, with both ratchet dials on the outside.
    for i in (17,22):
        q = surface(i,-.91)
        axis = Vector((.27,-.85,.54)).normalized()
        g.rod(q-axis*4,q+axis*5,12,'rubber',28)
        g.rod(q+axis*4,q+axis*9,10,'ink',24)
        g.rod(q+axis*9,q+axis*9.7,7.8,'alloy',24)
        g.rod(q+axis*9.7,q+axis*10,6.4,'carbon',22)
        u = axis.cross(X).normalized()
        for j in range(16):
            d = (u*sin(j*tau/16)+axis.cross(u)*cos(j*tau/16))*10
            g.rod(q+d+axis*4,q+d+axis*8,.62,'foam',5)
        for sign in (-1,1):
            end = i+sign*2
            lace = curve([surface(i+sign*j,-.82+.71*j,2) for j in range(3)],5)
            g.tube(lace,.96,'ink',7)
            g.rod(surface(end,.6,-1),surface(end,.6,3),2.7,'carbon',10)
    g.finish(collapse_edges=True)
