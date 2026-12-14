from math import pi
from lib.geom import X, Y, Z, O, Shape
from lib.hierarchy import empty, part, node
from lib.anim import track
from parts.drivetrain import caliper_body, pad
from parts.brakes import braking_band, front_adapter, front_feet


def build():
    root=empty('Brake')
    g=part(root,'caliper-body',(0,0,56))
    caliper_body(g, front=True)
    front_feet(g, local=True)
    g.parent['cutaway']=True
    g.finish()
    g=part(root,'caliper-adapter',(32,25,-51), (11,16,-17), direction=(.7,1,.35))
    g.parent['cutaway']=True
    front_adapter(g, local=True)
    g.finish()
    g=part(root,'caliper-spring',(53,0,25))
    g.rod(-Y*17+Z*11,Y*21+Z*11,1.65,'steel')
    g.bolt(-Y*17+Z*11,Y,3,'dark',-1)
    for i in [-1,1]:
        g.tube([X*9*i-Y*3-Z*6,X*9*i-Y*2+Z*9,X*9*i+Z*11,X*9*i+Y*2+Z*9,X*9*i+Y*3-Z*6],
               (1.25,.32),'gold',8,X)
    g.finish()
    g=part(root,'caliper-disc',(0,0,-38))
    braking_band(g,-Z*72,80,sector=True)
    for i in range(-3,4):
        g.ring(-Z*72,Y,64,59,1.85,'alloy',8,.35,.09,pi/2+i*.16)
    g.finish()
    for key,spread in [('caliper-pads',24),('caliper-pistons',53)]:
        group=node(root,key,(0,0,1 if spread==24 else 2))
        for s in (-1,1):
            anchor=empty(key+str(s),group)
            g=Shape(anchor)
            if key=='caliper-pads':
                pad(g,s)
            else:
                g.ring(Y*s*10,Y,10.9,8.25,9,'alloy',56,.55)
                g.ring(Y*s*12,Y,11.4,10,1.6,'black')
                g.rod(Y*s*13,Y*s*15,9.5,'dark',36)
            g.finish()
            track(anchor,'L3_explode',{'location':[(0,O),(10,O),(60,Y*s*spread*.001)]})
            # Pad inner faces start at ±1.85 mm. Stop at the disc face ±0.93.
            offset=-Y*s*.00092
            track(anchor,'mech_brake',{'location':[(0,O),(18,offset),(38,offset),(60,O)]})
    return root
