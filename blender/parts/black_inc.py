"""Black Inc road wheel inserts. Match the existing per-wheel L1 carriers."""
from math import pi, tau, sin, cos
from config import FRONT_FLANGE, BSD, REAR, FRONT
from lib.geom import X, Y, Z, Shape, radial, arc, curve
from lib.hierarchy import node
from parts.lettering import project


def build(cat, option, *, study=False):
    rim = node(cat,'rim',(0,-98,0),REAR)
    spokes = node(cat,'spokes',(0,192,0),FRONT)
    hub = node(cat,'hub',(0,-404,0),REAR)
    for side, p, count in zip(('front','rear'),(FRONT,REAR),option['spokes']):
        depth = option[side]
        base = BSD/2-depth
        wall = option['outer']/2
        g = Shape(rim,'rim-'+side)
        # Rounded inner nose, broad shoulders and a straight bead wall.
        profile = [(0,base),(3,base+.4),(wall*.53,base+depth*.09),
                   (wall*.81,base+depth*.24),(wall*.96,base+depth*.45),
                   (wall,base+depth*.68),(wall,310),(wall-.6,314),
                   (option['width']/2,314),(option['width']/2,311)]
        g.lathe(p,Y,profile+[(-w,r) for w,r in profile[:0:-1]],'rim',384 if study else 224)
        for s in (-1,1):
            g.ring(p+Y*s*(wall-.15),Y,310,309.3,.6,'dark',192,0)
        skin = g.finish()
        # Project individual letters onto the curved sidewall to avoid floating
        # type when the user rotates the wheel. No image textures are needed.
        small = option['id'] in ('black-45','black-2833')
        path = arc(p,311-depth*.41,pi+1.05,pi-1.05,128)
        mark = project(skin,path,'B L A C K   I N C','Arial',178 if small else 422,
                       10 if small else depth*.49,.5,0,'alloy' if small else 'steel','print-'+side)
        mark['slot'] = 'rim-'+side
        shell(hub,p,side,option['shell'],count)
        if count==5:
            five(spokes,p,base,side)
        else:
            crossed(spokes,p,base,side,count,option['shell'])


def seats(front, model):
    radius = {'HU-07':22,'HU-08':28,'HU-20':26,'HU-03B':21,'FIVE':20}[model]
    return [(-34,radius),(FRONT_FLANGE,radius+1)] if front else [(-18,radius+1),(32,radius)]


def shell(parent,p,side,model,count):
    front = side=='front'
    g = Shape(parent,'hub-'+side)
    w = 50 if front else 71
    for sign in (-1,1):
        g.ring(p+Y*sign*(w+12)/2,Y,9,6,w-12,'dark')
        g.ring(p+Y*sign*(w-4),Y,11,6,7,'alloy')
        g.ring(p+Y*sign*(w-7),Y,11.4,9,1.2,'black')
    (a,r),(b,t) = seats(front,model)
    g.lathe(p,Y,[(a-5,8),(a-5,16),(a-3,r-2),(a+2,r-2),(a+5,17),
                 (a+11,13),(a+18,12),(b-15,12),(b-6,15),(b-3,t-2),(b+3,t-2),
                 (b+6,15),(b+6,8)],'ink',80)
    for y in (a-4,a+6,b-5,b+4):
        g.ring(p+Y*y,Y,17.5,14,1.1,'alloy',64)
    if count!=5:
        for y,r in seats(front,model):
            c = p+Y*y
            g.ring(c,Y,r+.6,r-6,4,'carbon',72)
            for i in range(count//2):
                a = tau*i/(count//2)
                g.ring(c,Y,r+2.8,r-6,6,'ink',9,.6,6.2/count,a-3.1/count)
                g.ring(c+radial(a)*r,Y,2.3,1.15,6.5,'alloy',14,.2)
    g.finish()


def crossed(parent,p,base,side,count,model):
    front = side=='front'
    rays = Shape(parent,'spokes-'+side)
    nuts = Shape(parent,'nipples-'+side)
    bonded = Shape(parent,'bonded-'+side)
    steel = model=='HU-03B'
    # Index the two flanges independently. Each pair goes two seats forward
    # and back and lands at alternating holes in the rim.
    for i in range(count):
        index = i//2
        y,r = seats(front,model)[i%2]
        angle = tau*(index+(2 if index%2 else -2))/(count//2)
        start = p+Y*y+radial(angle)*r
        # The valve sits at six o'clock on every interchangeable rim.
        end = p+radial(tau*(i+.5)/count)*base
        line = (end-start).normalized()
        blade = (.65,1.2) if steel else (.84,2.6)
        rays.tube([start,start+line*11,start+line*24,end-line*12,end],
                  [(1.6,1.6),(1.4,1.4),blade,blade,(1.2,1.2)],'dark' if steel else 'carbon',14,Y)
        rays.rod(start-line*2,start+line*6,1.9,'ink',16)
        nuts.rod(end-line*11,end,2.15,'steel',6)
        bonded.tube([end-line*15,end],[(.86,1.8),(1.9,4)],'carbon',10,Y)
    rays.finish()['spokeCount'] = count
    nuts.finish()['nipple'] = 'external'
    bonded.finish()['nipple'] = 'bonded'


def five(parent,p,base,side):
    g = Shape(parent,'spokes-'+side)
    # Broad fillets continue the blade roots into the moulded centre.
    # Leave a stepped opening for the separate hub on each face.
    g.lathe(p,Y,[(-18,14),(-18,20),(-16,25),(-12,31),(-8,36),(-4,38),
                 (0,39),(4,38),(8,36),(12,31),(16,25),(18,20),(18,14)],'carbon',112)
    for sign in (-1,1):
        g.ring(p+Y*sign*18,Y,20.6,15.2,1.4,'ink',72,.4)
    for i in range(5):
        # A tapered airfoil widens at both ends into the common boss and rim.
        # Keep the valve midway between blades at the bottom of the wheel.
        axis = radial(pi/2+i*tau/5)
        rows = []
        for v in curve([(20,15,21),(33,12,19),(55,9.5,14),(123,7,12),
                        (base-51,6,11),(base-21,6,13),(base-7,7,21),(base+5,8,34)],6):
            row = []
            for j in range(36):
                a = j*tau/36
                row.append(p+axis*v.x+Y*(v.y*cos(a)*(1+.19*sin(a)))+
                           axis.cross(Y)*(v.z*max(-.8,sin(a))))
            rows.append(row)
        g.loft(rows,'carbon')
    g.finish()['spokeCount'] = 5
