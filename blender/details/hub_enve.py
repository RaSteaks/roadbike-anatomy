"""Standard INNERDRIVE sizes, with the inboard wave spring example in US20240181807A1."""
from math import tau, sin
from lib.geom import X, O, Shape, radial
from lib.hierarchy import empty, node
from lib.anim import track
from details.hub_dt_ratchet import teeth, coast_lift, index_mark, FACE, turn

REV = 1200  # Whole frames per pitch for 40, 60, 80 and 100 teeth.


def build():
    root = empty('Innerdrive')
    rings = node(root,'enve-rings',(1,0,0),X*FACE,order=1)
    seats = node(root,'enve-seats',(-1,0,0),X*FACE,order=0)
    wave = node(root,'enve-spring',(-42,0,0),X*12,order=1)
    for sign in (-1,1):
        left = sign<0
        seat = empty('EnveSupport_'+str(sign),seats,X*FACE)
        g = Shape(seat)
        x = 10 if left else 39
        g.ring(X*x,X,22.6,8,4,'carbon',92,.8)
        g.ring(X*x,X,23,22,1.35,'blue' if left else 'copper',88)
        g.ring(X*(x-sign*6),X,11.6,8,10,'alloy',64)
        for i in range(18):
            g.ring(X*(x-sign*6),X,12.65,11,9,'steel',5,.35,.16,tau*i/18)
        g.finish()
        track(seat,'L3_explode',{'location':[(0,O),(60,X*sign*.078)]})
        carrier = empty('EnveRing_'+str(sign),rings,X*FACE)
        track(carrier,'L3_explode',{'location':[(0,O),(60,X*sign*.019)]})
        for obj in (seat,carrier):
            turn(obj,False)
            if left:
                track(obj,'mech_coast',{'rotation_euler':[(i,(-tau*i/REV,0,0))
                      for i in range(0,REV+1,3)]},True)
        for n in (40,60,80,100):
            item = empty(('Enve_in_' if left else 'Enve_out_')+str(n),carrier,X*FACE)
            item['teeth'] = n
            g = Shape(item)
            teeth(g,n,left,outer=21)
            d = 22 if left else 28
            g.ring(X*d,X,21,12.68,2.7,'alloy' if left else 'steel',96)
            g.ring(X*d,X,21.2,20.8,.9,'blue' if left else 'copper',88)
            index_mark(g,d,21.25,'steel')
            g.ring(X*(d+sign*4),X,14.3,12.68,7,'dark',84)
            for i in range(18):
                g.ring(X*(d+sign*3.1),X,13,11.75,8,'alloy',5,.2,.14,tau*(i+.5)/18)
            if not left:
                g.ring(X*33,X,19.4,14.25,8,'dark',84)
            g.finish()
            if not left:
                continue
            spring = empty('Enve_wave_'+str(n),wave,X*12)
            spring['teeth'] = n
            g = Shape(spring)
            # Keep the strip radial at each wave crest. Parallel transport
            # around a multi-turn helix otherwise twists the spring on edge.
            rows = []
            for j in range(361):
                angle = tau*j/90
                x = 12.55+7.55*j/360+.53*sin(5*angle)
                rows.append([X*(x+t)+radial(angle,X)*r for r,t in
                             [(15.8,-.28),(19.5,-.28),(19.5,.28),(15.8,.28)]])
            g.loft(rows,'steel')
            g.finish()
            offsets = [(j,coast_lift(j*n/REV)) for j in range(REV+1)]
            track(item,'mech_coast',{'location':[(j,-X*h*.001) for j,h in offsets]},True)
            track(spring,'mech_coast',{'scale':[(j,(1-h/8.65,1,1)) for j,h in offsets]},True)
    turn(wave)
    track(wave,'mech_coast',{'rotation_euler':[(i,(-tau*i/REV,0,0)) for i in range(0,REV+1,3)]},True)
    return root
