"""Ratchet EXP and classic two-spring sections. All contact geometry and timings share one tooth profile."""
from math import tau
from lib.geom import X, O, Shape, radial, thread
from lib.hierarchy import empty, part, node
from lib.anim import track

TEETH = (18,36,54)
FACE = 24
# The shallow coast ramp and steep drive flank share small machining chamfers.
TOOTH = ((0,0),(.045,.075),(.76,1.49),(5/6,1.64),(.89,1.51),(.97,.19))
INDEX = tau/3
SPRING_SEAT = 38.6
SPRING_LENGTH = 7.4
# Every tooth count samples the crest (5/6 of a pitch) on an exact frame.
REV = 648


def turn(obj, coast=False):
    # Supply intermediate keys, since a full revolution has the same end quaternion.
    for name, duration in [('mech_drive', 120), ('mech_coast',REV)]:
        if name=='mech_coast' and not coast:
            continue
        track(obj, name, {'rotation_euler':[(i,(-tau*i/duration,0,0))
              for i in range(0,duration+1,6)]}, True)


def bearing(g, x, r, inner=8, width=6, balls=18):
    p=X*x
    g.ring(p,X,r,r-1.05,width,'steel',56)
    g.ring(p,X,inner+1.25,inner,width,'alloy',56)
    mid=(r+inner)*.5
    g.ring(p-X*(width*.38),X,r-1.1,inner+1.1,.46,'blue',48)
    g.ring(p,X,mid+.36,mid-.36,width*.75,'gold',56)
    for i in range(balls):
        g.ball(p+radial(i*tau/balls,X)*mid,(r-inner-2.4)*.48,'steel',12)


def teeth(g,n,fixed,outer=20):
    rows=[]
    # The two solids bound opposite sides of one mating face. Their profiles
    # meet at rest, with only a small separation for coincident render surfaces.
    for j in range(n):
        for phase,lift in TOOTH:
            ray=radial((j+phase)*tau/n,X)
            tip=FACE+lift+(0 if fixed else .045)
            base=FACE-1.0 if fixed else FACE+2.68
            relief=.13
            direction=-1 if fixed else 1
            rows.append([X*x+ray*r for x,r in [(base,12.8),(base,outer),
                (tip+direction*relief,outer),(tip,outer-relief),
                (tip,12.8+relief),(tip+direction*relief,12.8)]])
    g.loft(rows,'alloy' if fixed else 'steel',loop=True)


def tooth_height(phase):
    phase %= 1
    for (a,x),(b,y) in zip(TOOTH, (*TOOTH[1:],(1,0))):
        if phase <= b:
            return x+(y-x)*(phase-a)/(b-a)


def coast_lift(phase):
    # The greatest overlap of two piecewise linear profiles occurs at a
    # corner of either profile. This keeps lift tied to the modelled faces.
    corners=[t for t,_ in TOOTH]
    return max(tooth_height(t+phase)-tooth_height(t)
               for t in (*corners,*(t-phase for t in corners)))


def index_mark(g,x,r,finish):
    g.ring(X*x,X,r+.22,r-.4,1.0,finish,5,.07,.052,INDEX-.026)


def hub_shell(g):
    g.lathe(O,X,[(-53,15),(-53,20),(-51,21),(-45,21),(-41,25),(-38,25),
        (-34,21),(-18,18.5),(-7,18.8),(3,22),(8,27),(13,27),
        (17,25),(18,24),(18,20.6),(7,20.6),(1,15)],'carbon',96)
    for d,r in [(-40,25),(10,27)]:
        # Leave circularly spaced lacing slots through the outer flange.
        for i in range(12):
            a=tau*i/12
            g.ring(X*d,X,r+5,r-1,3.6,'dark',12,.45,tau/12-.118,a+.059)
        g.ring(X*d,X,r+6.1,r+4.8,3.6,'alloy',84)
        g.ring(X*d,X,r+1,r-1,4,'ink',84)
    for i in range(24):
        g.ring(-X*49,X,22.4,20.6,8,'alloy',4,.2,.131,tau*i/24)
    for d,r in [(-27,20),(-25,19.8),(15,26)]:
        g.ring(X*d,X,r+.5,r-1,.75,'steel',80)
    g.tube(thread(X*8,X,20.8,9,7,52),.47,'alloy',7)


def freehub(g,variant):
    end=62 if variant=='N3W' else 65
    g.lathe(O,X,[(27,21.3),(27,23.7),(28,24.6),(38,24.6),(40,21),
                  (42,17),(end,16),(end,14),(41,14),(39,21.3)],'dark',80)
    g.ring(X*29,X,25,24,2,'red',72)
    g.ring(X*39,X,23.8,17,2,'steel',64)
    n={'HG':9,'XDR':12,'N3W':8}[variant]
    for j in range(n):
        angle=tau*j/n
        w=.25 if j==0 and variant=='HG' else tau/n*.56
        length = 7 if variant=='XDR' else end-42
        g.ring(X*(41+length/2),X,18.4,16,length,'alloy',5,.5,w,angle)
    if variant=='XDR':
        g.tube(thread(X*48,X,17,8,8,36),.55,'steel',6)
        g.ring(X*62,X,16.5,14,5,'ink')
    if variant=='N3W':
        g.ring(X*63,X,15,13,4,'steel')
    for j in range(18):
        g.ring(X*33,X,22,20.4,12,'alloy',4,.2,.15,tau*j/18)


def build():
    root=empty('RearHub')
    g=part(root,'hub-axle',(-148,0,0),O,order=7)
    g.lathe(O,X,[(-67,6),(-67,8),(-43,8),(-42,9.5),(-37,9.5),(-36,8.6),
                 (11,8.6),(12,8),(67,8),(67,6)],'alloy',64)
    for d in (-61,-59,56,58):
        g.ring(X*d,X,8.12,7,.7,'black')
    g.finish()
    for sign,key in [(-1,'hub-endcap-l'),(1,'hub-endcap-r')]:
        g=part(root,key,(sign*(185 if sign<0 else 320),0,0),X*62*sign,order=0)
        g.lathe(O,X,[(sign*d,r) for d,r in [(55,8),(55,10),(63,10),(64,12),(67,12),(68,10),
                       (71,10),(71,6),(67,6),(67,8)]],'dark',56)
        g.ring(X*60*sign,X,10.5,9,2,'black')
        g.ring(X*70*sign,X,10.1,9.6,1,'steel')
        g.finish()
    g=part(root,'hub-shell',(0,0,2),X*-16,order=8)
    hub_shell(g)
    g.finish()
    # The classic hub-side ring slides on a splined seat. EXP replaces
    # that seat and its inboard spring with one threaded ratchet.
    guide=empty('Classic_guide',g.parent,X*10)
    guide['hubSystem']='classic'
    support=Shape(guide)
    support.ring(X*10.6,X,20.5,13.1,1.9,'alloy',80)
    for j in range(18):
        support.ring(X*16,X,21.15,20.12,10,'dark',5,.13,.15,tau*j/18)
    support.finish()
    turn(g.parent,True)
    br=node(root,'hub-bearings',(3,0,0),O,order=6)
    # Different bearing stations separate independently while sharing one pick id.
    for j,(x,dist,r) in enumerate([(-48,-30,15),(15,34,13.1),(45,124,14),(60,235,14)]):
        carrier=empty('Bearing_'+str(j),br,X*x)
        g=Shape(carrier)
        bearing(g,x,r)
        g.finish()
        track(carrier,'L3_explode',{'location':[(0,carrier.location.copy()),(25,carrier.location.copy()),
               (60,carrier.location+X*(dist/1000))]})
    hub_ring=node(root,'hub-ratchet-fixed',(70,0,0),X*19,order=5)
    turn(hub_ring,True)
    exp=empty('Threaded_ring',hub_ring,X*19)
    exp['hubSystem']='exp'
    ring=Shape(exp)
    ring.lathe(O,X,[(9,13.2),(9,20),(18,20),(19,21),(23,21),(23.3,12.8),(20,12.8),(20,13.2)],'alloy',88)
    ring.tube(thread(X*9,X,20.05,9,7,64),.49,'steel',8)
    ring.ring(X*21,X,21.3,20,1,'blue')
    index_mark(ring,22.7,21.2,'blue')
    ring.finish()
    face=node(root,'hub-ratchet-teeth',(70,0,0),X*24,order=5)
    turn(face,True)
    floating=node(root,'hub-ratchet-floating',(107,0,0),X*29,order=4)
    spring=node(root,'hub-spring',(159,0,0),X*39,order=3)
    turn(floating)
    turn(spring)
    for n in TEETH:
        period=REV//n
        heights=[coast_lift(frame/period) for frame in range(period)]
        for classic in (True,False):
            if n==18 and not classic:
                continue
            suffix=('Classic_' if classic else '')+str(n)
            events=[(frame,heights[frame%period]*(.5 if classic else 1)) for frame in range(REV+1)]
            def variant(prefix,parent,x):
                obj=empty(prefix+suffix,parent,X*x)
                obj['hubSystem']='classic' if classic else 'exp'
                obj['teeth']=n
                return obj
            front=variant('Fixed_',face,24)
            back=variant('Float_',floating,29)
            coil=variant('Coil_',spring,SPRING_SEAT)
            g=Shape(front)
            teeth(g,n,True)
            index_mark(g,23.55,20,'blue')
            g.finish()['hubToothFace']=True
            g=Shape(back)
            teeth(g,n,False)
            g.finish()['hubToothFace']=True
            g=Shape(back,'Floating_ring_'+suffix)
            g.ring(X*28.7,X,20.5,12.8,4.2,'steel',88)
            for j in range(18):
                g.ring(X*28.8,X,21.3,19.5,4,'dark',4,.13,.137,tau*(j+.5)/18)
            g.ring(X*31,X,16.1,13,1,'alloy',72)
            g.ring(X*29.8,X,21.45,21.12,.52,'copper',88)
            index_mark(g,27.3,21.34,'copper')
            g.finish()
            g=Shape(coil)
            if classic:
                # The total clearance is unchanged. Equal spring compliance
                # splits it between the two opposing sliding rings.
                inner=variant('Inner_',hub_ring,19)
                ring=Shape(inner)
                ring.ring(X*21,X,20,12.8,4.1,'alloy',88)
                ring.ring(X*20.5,X,20.8,19.8,.8,'blue',88)
                for j in range(18):
                    ring.ring(X*21,X,20.7,19.6,3.8,'dark',4,.13,.137,tau*(j+.5)/18)
                ring.finish()
                for moving in (inner,front):
                    track(moving,'mech_coast',{'location':[(f,-X*h*.001) for f,h in events]},True)
                left=variant('Return_',spring,11.6)
                wire=Shape(left)
                for shape,start,direction in [(wire,11.6,1),(g,SPRING_SEAT,-1)]:
                    shape.tube([X*(start+direction*SPRING_LENGTH*j/224)+
                        radial(tau*j/56,X)*(18.8-3.4*j/224) for j in range(225)],.55,'steel',10)
                wire.finish()
                track(left,'L3_explode',{'location':[(0,left.location.copy()),(60,left.location-X*.12)]})
                track(left,'mech_coast',{'scale':[(f,(1-h/SPRING_LENGTH,1,1)) for f,h in events],
                    'rotation_euler':[(i,(-tau*i/REV,0,0)) for i in range(0,REV+1,6)]},True)
            else:
                g.tube(thread(X*SPRING_SEAT,X,17.6,-SPRING_LENGTH,4,56),.58,'steel',10)
            g.finish()
            track(back,'mech_coast',{'location':[(f,X*h*.001) for f,h in events]},True)
            track(coil,'mech_coast',{'scale':[(f,(1-h/SPRING_LENGTH,1,1)) for f,h in events]},True)
    body=node(root,'hub-freehub',(200,0,0),X*46,order=2)
    for kind in ('HG','XDR','N3W'):
        item=empty('Driver_'+kind,body,X*46)
        item['freehub']=kind
        g=Shape(item)
        freehub(g,kind)
        g.finish()
    turn(body)
    return root
