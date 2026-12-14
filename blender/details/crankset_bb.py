from config import ARM, BUILDS
from lib.geom import Y, O, thread, radial, tau
from lib.hierarchy import empty, part
from parts.crankset import arm_mark, finish_crank, crank, chainring, spider, spindle_radius
from parts.groupset import RING_OFFSETS


def build(option=BUILDS['groupset'][0]):
    root = empty('Crankset')
    axle = spindle_radius(option)
    brand = option['brand']
    g = part(root,'crank-arms',(0,-175,10))
    for side in (-1,1):
        crank(g,Y*side*53,side,-ARM*side,option)
    arm_mark(finish_crank(g),-Y*53,option)

    g = part(root,'crank-spider',(0,-87,0),-Y*48)
    spider(g,-Y*46,option)
    finish_crank(g)

    g = part(root,'crank-rings',(0,37,0),-Y*46)
    for i,(offset,teeth) in enumerate(zip(RING_OFFSETS,option['rings'])):
        chainring(g,-Y*offset,teeth,option,i == 0)
    g.finish()

    g = part(root,'crank-axle',(0,246,0))
    if brand == 'Campagnolo':
        # Ultra-Torque has two half axles that couple through a face spline.
        for side in (-1,1):
            g.ring(Y*side*31.6,Y,axle,axle-3,61.5,'alloy',56)
            g.ring(Y*side*4,Y,axle+1,axle-2.7,6,'steel',40)
            for j in range(20):
                q = radial((j+.5*(side>0))*tau/20)*(axle-1.15)
                g.rod(q+Y*side*.2,q+Y*side*2.5,1.04,'steel',8)
            g.ring(Y*side*43,Y,18.4,axle,8,'dark',44)
            g.ring(Y*side*47,Y,18.1,axle+2,.9,'steel',44)
        g.rod(-Y*16,Y*16,4.8,'steel',20)
        g.bolt(Y*15,Y,6,'alloy')
    else:
        g.ring(O,Y,axle,axle-3,116,'alloy',60)
        count = 22 if brand == 'Shimano' else 12
        spline = axle-.65 if option['id'] == 'rival' else axle
        for j in range(count):
            q = radial(j*tau/count)*spline
            g.rod(Y*43+q,Y*58+q,.7,'steel',8)
        g.ring(Y*61,Y,axle+2.5,4,5.5,'ink',36)
        if brand == 'SRAM' and option['id'] != 'rival':
            g.ring(Y*48,Y,axle+4.2,axle,7,'ink',40,1)
            g.bolt(Y*49+radial(.8)*(axle+3),Y,2.1,'steel')
    g.finish()

    g = part(root,'crank-cups',(0,95,0))
    for side in (-1,1):
        q = Y*side*36
        inner = 11 if option['id'] == 'rival' and side == 1 else axle
        cup_inner = 18.5 if brand == 'Campagnolo' else inner
        g.ring(q,Y,22,cup_inner,12,'dark',64,1.1)
        g.ring(q+Y*side*5.5,Y,20,cup_inner,1.7,'steel')
        g.ring(q+Y*side*6.5,Y,19,cup_inner,1,'black')
        g.ring(q-Y*side*9,Y,17.7 if brand != 'Campagnolo' else 20.8,cup_inner,10,'alloy')
        g.tube(thread(q-Y*side*14,Y,18.1 if brand != 'Campagnolo' else 21.2,10*side,8),.52,'steel',7)
        for i in range(16):
            v = radial(i*tau/16)*21.9
            g.rod(q-Y*4+v,q+Y*4+v,1.2,'alloy',7)
    g.finish()
    return root
