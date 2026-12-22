"""Rear road QR and open dropouts, with a section through the hub and drive."""
from math import cos, pi, radians, tau
from mathutils import Euler
from config import BUILDS, QR_INSET
from details.hub_dt_ratchet import FACE, teeth
from lib.anim import move, track
from lib.geom import O, X, Y, Z, Shape, arc, radial
from lib.hierarchy import empty, node, part
from parts.rim_wheels import CAM_OFFSET, CAM_PIN, QR_FACES, dimensions, hub_shell, skewer
from parts.wheelset import freehub


def build(wheel=None):
    if wheel is None:
        wheel=next(item for item in BUILDS['wheelset'] if item['id']=='rs500')
    root = empty('QuickRelease')
    root['wheel']=wheel['id']
    width = QR_FACES[False]
    pin = Y*(width+CAM_PIN)
    axle = part(root,'qr-axle',(0,0,76),O,direction=(1,-.42,.46))
    for s in (-1,1):
        # A continuous U-shaped profile leaves the axle exit open below.
        outline=[(11,-12),(11,13),(7,22),(-7,22),(-11,13),(-11,-12),
                 (-5.3,-12),*[(v.x,v.z) for v in arc(O,5.3,pi,0,24)],(5.3,-12)]
        axle.plate(Y*s*69.8,[outline],-4.7,4.7,'paint',.53)
        axle.ring(Y*s*61.8,Y,9.2,5.05,6.4,'dark',44,.45)
        axle.ring(Y*s*58.2,Y,10.3,5.05,2.2,'steel',48)
    rod = part(root,'qr-rod',(0,-24,-58),O,direction=(1,-.25,.39))
    springs = part(root,'qr-springs',(0,0,-32),O,direction=(1,-.34,.44))
    nut = part(root,'qr-nut',(0,-60,-50),-Y*(width+5),direction=(.78,-1,.42))
    carrier = node(root,'qr-cam',(0,55,-62),pin,direction=(.68,1,.4))
    seat = Shape(carrier,'qr-pressure-seat')
    lever = Shape(empty('SkewerLever',carrier,pin),'qr-handle')
    skewer(rod,springs,nut,lever,O,False,axle=axle,seat=seat)
    for shape in (axle,rod,springs,nut,lever,seat):
        shape.finish()
    move(lever.parent,'L3_explode',Y*21,2)
    # The pin is eccentric to the cam. As the lever opens outwards, the pin
    # and both ends of the rod translate together against the fixed seat.
    samples=[]
    for frame in range(0,61,2):
        angle=-radians(114)*(.5-.5*cos(2*pi*frame/60))
        samples.append((frame,angle,-Y*(CAM_OFFSET*(1-cos(angle))*.001)))
    for obj in (rod.parent,nut.parent,lever.parent):
        keys={'location':[(f,obj.location+d) for f,_,d in samples]}
        if obj==lever.parent:
            keys['rotation_euler']=[(f,Euler((a,0,0))) for f,a,_ in samples]
        track(obj,'mech_qr',keys,linear=True)
    cutaway(root,wheel)
    return root


def cutaway(root,wheel):
    dt=wheel['id']=='pr-oxic'
    a,b,r,t,_=dimensions(wheel,False)
    shell=part(root,'qr-shell',(0,28,10),Y*10,direction=(.91,-.5,.53))
    hub_shell(shell,O,wheel,False,cutaway=True)
    drive_count = 14 if wheel.get('g3') else wheel['spokes'][1]//2
    for y,radius,count in [(a,r,drive_count),(b,t,wheel['spokes'][1]-drive_count)]:
        for i in range(count):
            angle=tau*i/count
            if angle and angle<pi/2:
                continue
            p=Y*y+radial(angle)*radius
            shell.ring(p,Y,2.34,1.1,5.3,'alloy',18,.22)
    shell.finish()
    # Keep the two races and the ball trains on their own stations as the
    # hub is opened. Clearances are enlarged to show the different supports.
    bearings=node(root,'qr-bearings',(0,0,13),Y*4,direction=(1,-.38,.47))
    for s,y in ((-1,-3),(1,b)):
        anchor=empty('QRBearing'+str(s),bearings,Y*y)
        g=Shape(anchor)
        if dt:
            g.ring(Y*y,Y,13.25,11.72,6,'steel',56)
            g.ring(Y*y,Y,8.8,5.12,6,'alloy',56)
            g.ring(Y*(y+2.7),Y,11.7,8.86,.46,'red',48)
        else:
            g.lathe(Y*y,Y,[(s*d,h) for d,h in
                    [(-3.8,8.9),(-3.8,13.3),(2.8,13.3),(2.8,12),(-.8,12),(-2.1,11.1)]],'steel',64)
            g.lathe(Y*y,Y,[(s*d,h) for d,h in
                    [(-3,5.1),(-3,7.4),(-1,7.8),(1.3,8.3),(3.8,10.6),(5.1,10.6),(5.1,5.1)]],'dark',56)
            g.ring(Y*(y+s*5.5),Y,12.1,8.4,.78,'rubber',56)
        count=16 if dt else 13
        for j in range(count):
            g.ball(Y*y+radial(j*tau/count)*10.06,1.42 if dt else 1.8,
                   'edge' if wheel['id']=='bora-wto' else 'machined',14)
        g.finish()
        move(anchor,'L3_explode',Y*s*41,3)
    g=part(root,'qr-driver',(0,-104,10),-Y*39,direction=(.62,-1,.44))
    for kind in (('HG','N3W') if wheel.get('g3') else ('HG',)):
        freehub(g.parent,Y*QR_INSET,kind)
    g.ring(-Y*54,Y,8.9,5.1,6,'alloy',36)
    g.ring(-Y*56,Y,8.91,7.3,1,'rubber',36)
    g.finish('MESH_QR-end-bearing')
    clutch=part(root,'qr-engagement',(0,-62,11),-Y*13,direction=(.58,-1,.43))
    if dt:
        # Reuse the 36-tooth contact profile in the QR shell's narrower seat.
        for fixed in (True,False):
            start=len(clutch.verts)
            teeth(clutch,36,fixed)
            clutch.verts[start:]=[X*v.y*.78-Y*(13+v.x-FACE)+Z*v.z*.78 for v in clutch.verts[start:]]
        for s,y in ((-1,-15.7),(1,-12)):
            clutch.tube([Y*(y+s*4*u)+radial(tau*2.6*u)*(10.3+3.8*u)
                         for u in (i/104 for i in range(105))],.54,'steel',10)
    else:
        # Schematic pawls and retaining spring. The exploded factory drawing
        # treats the Shimano freewheel body as one service assembly.
        clutch.ring(-Y*12,Y,16.2,14.8,8,'alloy',72)
        for i in range(27):
            a=tau*i/27
            clutch.loft([[-Y*y+radial(a+t)*r for t,r in
                          [(0,14.95),(.048,13.42),(.19,14.5),(.21,14.98)]] for y in (8,16)],'steel')
        clutch.ring(-Y*12,Y,10.6,5.08,8,'dark',72)
        for j in range(3):
            a=tau*j/3
            q=-Y*12+radial(a)*10.1
            clutch.rod(q-Y*4,q+Y*4,1.25,'steel',18)
            clutch.tube([q,-Y*12+radial(a+.25)*11,-Y*12+radial(a+.47)*13.85],
                        [(3.5,1.8),(3.3,1.45),(3.16,.78)],'copper',16,Y)
        clutch.ring(-Y*11.9,Y,11.65,11.24,.72,'steel',72,.07,tau-.17,.26)
    clutch.finish()
