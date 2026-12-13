from math import tau
from lib.geom import Z, O, radial, thread
from lib.hierarchy import empty, part


def build():
    root=empty('Headset')
    g=part(root,'headset-bearings',(0,0,-10),-Z*12,direction=(.5,-1,.54))
    for z,r in [(0,21),(-32,26)]:
        p=Z*z
        g.lathe(p,Z,[(-3,r-1),(-2,r),(3,r),(3,r-1),(2,r-1.8),(-2,r-1.8)],'alloy',64)
        g.lathe(p,Z,[(-3,r-5),(-2,r-4.8),(3,r-4.8),(3,r-6),(0,r-7),(-3,r-7)],'steel',64)
        g.ring(p-Z*2.4,Z,r-1,r-5,1,'blue')
        for i in range(28):
            g.ball(p+radial(tau*i/28,Z)*(r-3.3),1.48,'steel',12)
        g.ring(p,Z,r-3.1,r-3.55,2.4,'gold',64)
    g.finish()
    g=part(root,'headset-ring',(0,0,-33),-Z*13)
    g.ring(Z*5,Z,19,14.4,4,'gold',70,.8,tau-.14)
    g.ring(-Z*37,Z,25,19.2,4,'alloy',72,1.2)
    g.ring(-Z*39,Z,27,20,1,'black')
    g.finish()
    g=part(root,'headset-spacers',(0,0,20),Z*19)
    g.lathe(O,Z,[(8,14.4),(8,24),(10,24),(14,19),(14,14.4)],'carbon',72)
    for z in (17,23,29):
        g.ring(Z*z,Z,19,14.5,5.4,'ink',56,.55)
    g.finish()
    g=part(root,'headset-plug',(0,0,61),Z*14)
    for i in range(3):
        g.ring(Z*15,Z,13.2,10,27,'alloy',30,.5,tau/3-.12,i*tau/3)
    for z in (7,23):
        g.ring(Z*z,Z,13.5,12.8,1.6,'black')
    g.ring(Z*20,Z,10,3,21,'dark',48)
    g.ring(Z*30,Z,14,3,2,'steel')
    g.finish()
    g=part(root,'headset-cap',(0,0,95),Z*34)
    g.lathe(O,Z,[(32,3),(32,19),(34,19),(36,15),(37,6),(36,3)],'carbon',72)
    g.rod(Z*10,Z*38,2.8,'steel')
    g.tube(thread(Z*10,Z,2.8,15,12,20),.35,'alloy',5)
    g.bolt(Z*38,Z,5)
    g.finish()
    return root
