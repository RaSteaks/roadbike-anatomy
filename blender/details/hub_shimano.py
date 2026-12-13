"""WH-R9270-C36-TL-R. The two surfaces inside the service unit are schematic."""
from math import tau, sin
from lib.geom import X, O, Shape, radial, thread
from lib.hierarchy import empty, part, node
from lib.anim import track
from details.hub_dt_ratchet import turn, coast_lift, teeth, index_mark, REV

# Drawing resolution only. Shimano lists the freewheel as one service unit.
PROFILE_COUNT = 36


def build():
    root = empty('R9270')
    g = part(root,'shimano-axle',(-143,0,0),O,order=5)
    g.lathe(O,X,[(-71,6),(-71,10),(-68,11),(-58,11),(-53,8.4),(55,8.4),
                 (57,9.8),(66,10),(68,11.5),(71,11.5),(71,6)],'alloy',72)
    for x,sign in [(-48,-1),(12,1)]:
        g.lathe(X*x,X,[(sign*d,r) for d,r in [(-3,8.4),(-2,9.55),(0,9.8),(2,11),
                       (3,13.7),(4,13.7),(4,8.4)]],'steel',72)
        g.ring(X*(x+sign*4.5),X,15,9.6,1,'black',72)
    for x in (-64,-57,65):
        g.ring(X*x,X,12,8.5,5,'ink',12,.55)
    g.ring(X*69,X,11.7,10.7,.85,'steel',56,.1,tau-.38)
    g.finish()
    shell = part(root,'shimano-shell',(0,0,2),-X*16,order=4)
    shell.lathe(O,X,[(-57,15),(-57,17),(-44,17),(-42,20),(-35,21),(-30,18),
        (-24,15),(-15,13.6),(-8,14),(-3,15.3),(4,21),(8,23.5),(18,23.5),
        (23,22),(23,20.6),(15,20.6),(14,15),(8,15),(2,11),(-31,11),(-42,15)],'ink',96)
    for x,n,r in [(-38,8,20),(11,16,23)]:
        for j in range(n):
            a = tau*j/n
            shell.ring(X*x,X,r+4,r-2,8.6,'carbon',10,1.2,tau*.72/n,a-tau*.36/n)
            shell.ring(X*x+radial(a,X)*(r+1.4),X,2,1.17,9,'alloy',16)
    for j in range(24):
        shell.ring(-X*51,X,18.3,16,11,'alloy',4,.2,.137,tau*j/24)
    for x in (-32,-30,1):
        shell.ring(X*x,X,18.9 if x<0 else 19.4,16,.72,'steel',80)
    for x,sign in [(-48,-1),(12,1)]:
        shell.lathe(X*x,X,[(sign*d,r) for d,r in [(-4,11.6),(-2.6,12.5),(-1.8,14),
                      (1,14.8),(1,15.4),(-4,15.4)]],'alloy',72)
    shell.ring(X*22,X,22.7,21.6,1.1,'blue',80)
    shell.finish()
    turn(shell.parent,True)

    balls = node(root,'shimano-balls',(2,0,0),O,order=3)
    # The two retainers have different ball diameters as well as counts.
    for x,shift,count,size in [(-48,-44,15,5/32),(12,39,13,3/16)]:
        row = empty('Retainer_'+str(count),balls,X*x)
        g = Shape(row)
        g.ring(X*x,X,12.35,11.7,2.7,'gold',80)
        for i in range(count):
            g.ball(X*x+radial(i*tau/count,X)*12,25.4*size/2,'steel',20)
        g.finish()
        track(row,'L3_explode',{'location':[(0,row.location.copy()),(18,row.location.copy()),
                                             (60,row.location+X*shift*.001)]})
    slider = node(root,'shimano-slider',(97,0,0),X*18,order=2)
    turn(slider,True)
    # Separate the two annular springs from the slider in the exploded view.
    for i,x in enumerate((14.3,15.9,18.05)):
        seat = empty('Slider_layer_'+str(i),slider,X*x)
        g = Shape(seat)
        if i==0:
            g.tube([X*(x+.42*sin(4*a))+radial(a,X)*18.5 for a in
                    [j*(tau-.15)/160 for j in range(161)]],.62,'steel',10)
        elif i==1:
            wire=thread(X*x,X,17.75,1.28,2,72)
            g.tube([wire[0]-X*2,*wire,wire[-1]-radial(0,X)*1.7],.32,'gold',10)
        else:
            g.ring(X*x,X,19.7,15.5,2.2,'dark',88)
            for j in range(6):
                g.ring(X*(x+.88),X,20.25,17.2,2.1,'blue',10,.2,.32,tau*j/6)
        g.finish()
        if i!=1:
            track(seat,'L3_explode',{'location':[(0,seat.location.copy()),
                  (60,seat.location+X*(i-1)*.025)]})
    drive = node(root,'shimano-drive',(163,0,0),X*24,order=1)
    turn(drive)
    # In coast the blue half follows the wheel, the copper half stays with the driver.
    for fixed in (True,False):
        ring = empty('Shimano_hub_face' if fixed else 'Shimano_driver_face',drive,X*24)
        g = Shape(ring)
        teeth(g,PROFILE_COUNT,fixed)
        d = 22.6 if fixed else 27.4
        g.ring(X*d,X,20.25,12.8,1.55,'blue' if fixed else 'copper',96)
        index_mark(g,d,20.35,'steel')
        g.finish()
        if fixed:
            track(ring,'mech_coast',{'rotation_euler':[(i,(-tau*i/REV,0,0))
                  for i in range(0,REV+1,6)],'location':[(i,-X*coast_lift(i*PROFILE_COUNT/REV)*.001)
                  for i in range(REV+1)]}, True)
            track(ring,'L3_explode',{'location':[(0,O),(60,-X*.020)]})
    g = part(root,'shimano-body',(218,0,0),X*47,order=0)
    g.lathe(O,X,[(20,20.7),(20,21.5),(26,21.5),(28,20.5),(30,16.8),
        (31,15.3),(64,15.3),(64,13.4),(58,13.4),(57,10),(28.2,10),(28.2,20.7)],'dark',96)
    g.ring(X*26,X,21.85,21,1,'black',84)
    for j in range(18):
        g.ring(X*47,X,17.3,15,32,'alloy',6,.48,.115 if j==0 else .17,tau*j/18)
    g.ring(X*61,X,13.6,10.2,3,'black',64)
    g.ring(X*63,X,13.5,10,1,'steel',64)
    g.ring(X*64,X,12.8,10.5,.8,'black',64)
    g.finish()
    turn(g.parent)
    return root
