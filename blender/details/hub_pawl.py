"""Zipp's 36-point 176D and two staggered groups on the 66-point ZR1."""
from math import tau, cos, sin, atan2, hypot
from lib.geom import X, O, Shape, radial
from lib.hierarchy import empty, node
from lib.anim import track
from details.hub_dt_ratchet import turn

REV = 792  # 22 frames per 176D pitch, 24 per ZR1 pitch.
PIVOT = .66
RADIUS = 17.9


def tip(phase):
    # Account for the tangential travel of the tip as it pivots. The same
    # locus generates the drive ring and the animation of the pawl.
    t = phase % 1
    tilt = -.134*min(t/(5/6),(1-t)*6)
    px,py = RADIUS*cos(PIVOT),RADIUS*sin(PIVOT)
    x = px+(24-px)*cos(tilt)+py*sin(tilt)
    y = py+(24-px)*sin(tilt)-py*cos(tilt)
    return atan2(y,x),hypot(x,y),tilt


def build():
    root=empty('PawlHub')
    ring=node(root,'pawl-ring',(-55,0,0),O)
    seat=node(root,'pawl-carrier',(55,0,0),X*17)
    dogs=node(root,'pawl-dogs',(0,0,2),O)
    for obj in (ring,seat,dogs):
        turn(obj)
    track(ring,'mech_coast',{'rotation_euler':[(j,(-tau*j/REV,0,0))
          for j in range(0,REV+1,2)]},True)
    for system,count,n in [('176d',36,3),('zr1',33,6)]:
        def group(parent):
            obj=empty(system+'_'+parent.name,parent,parent['origin_mm'])
            obj['hubSystem']=system
            return obj
        g=Shape(group(ring))
        g.ring(O,X,29,25,15,'carbon',88,1)
        g.ring(-X*7,X,28.5,25,2,'alloy',88)
        g.ring(-X*8,X,28,25,.45,'blue',8,.1,.23,0)
        rows=[]
        for i in range(count):
            for t in (0,.16,.38,.62,5/6,.91,.97):
                offset,r,_=tip(t)
                ray=radial((i+t)*tau/count+offset,X)
                rows.append([X*d+ray*radius for d,radius in
                    [(-7,25.6),(-7,r+.27),(-6.78,r+.05),(6.78,r+.05),(7,r+.27),(7,25.6)]])
        g.loft(rows,'steel',loop=True)
        g.finish()
        g=Shape(group(seat))
        g.ring(O,X,15.4,8,12,'dark',72)
        g.ring(X*8,X,20,8,3,'ink',72)
        g.ring(X*26,X,15.5,8,33,'alloy',72)
        g.ring(X*41,X,15,8,4,'black')
        g.ring(X*42.6,X,14.9,12.7,1.2,'steel',64,.18)
        g.ring(X*42.9,X,12.7,9.8,1,'rubber',64,.18)
        for i in range(9):
            g.ring(X*26,X,17.4,15,31,'dark',6,.4,.22 if i==0 else .4,tau*i/9)
        moving=group(dogs)
        for i in range(n):
            a=tau*i/n
            p=radial(a+PIVOT,X)*RADIUS
            g.ring(p,X,3.12,1.25,10,'alloy',28)
            g.ring(O,X,19.7,14,11,'dark',12,.55,.23,a+PIVOT+.14)
            arm=empty(system+'_pawl_'+str(i),moving,p)
            lever=Shape(arm)
            u,v=radial(a,X),radial(a+tau/4,X)
            profile=[(24,0),(23.35,1.36),(20.1,6.9),(15.2,12.1),(12.5,10.3),
                     (14.1,8.6),(19.2,5.1),(21.9,.08)]
            lever.loft([[X*x+u*(r+(16-r)*k)+v*(s+(9-s)*k) for r,s in profile]
                        for x,k in [(-5.2,.045),(-4.92,0),(4.92,0),(5.2,.045)]],
                       'blue' if n==6 and i%2 else 'copper')
            lever.ring(p,X,2.36,1.14,10.55,'steel',24)
            lever.rod(p-X*5.65,p+X*5.65,1.12,'dark')
            lever.tube([u*15.3+v*5.1,u*16.15+v*3.8,u*18.6+v*3.9,u*19.55+v*4.8],
                       (2.6,.31),'steel',10,X)
            lever.finish()
            # Six equal angular stations on 33 teeth offset every other tip by half a pitch.
            phase=.5 if n==6 and i%2 else 0
            arm.rotation_euler.x=tip(phase)[2]
            track(arm,'mech_coast',{'rotation_euler':[(j,(tip(phase+j*count/REV)[2],0,0))
                    for j in range(REV+1)]},True)
        g.finish()
    return root
