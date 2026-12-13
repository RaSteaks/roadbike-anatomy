"""One-way clutch section, showing the released and wedged sprag attitudes."""
from math import tau
from lib.geom import X, O, Shape, radial
from lib.hierarchy import empty, node, part
from lib.anim import track
from details.hub_dt_ratchet import REV


def build():
    root = empty('SpragClutch')
    outer = part(root,'onyx-outer',(-48,0,0),O)
    outer.lathe(O,X,[(-8,20),(-8,25),(-7,26),(7,26),(8,25),(8,20)],'dark',100)
    for x in (-7,7):
        outer.ring(X*x,X,25.8,20.2,2.4,'alloy',100)
        outer.ring(X*x*1.15,X,24.3,23.5,.4,'blue',100)
    for j in range(16):
        outer.ring(O,X,27,25.5,12,'carbon',6,.45,.17,j*tau/16)
    outer.ring(-X*8.3,X,25.5,20.45,.56,'blue',10,.12,.21,0)
    outer.finish()
    track(outer.parent,'mech_coast',{'rotation_euler':[(i,(-tau*i/REV,0,0))
          for i in range(0,REV+1,6)]},True)
    inner = part(root,'onyx-inner',(48,0,0),O)
    inner.ring(O,X,13,8,18,'steel',96,.55)
    for i in range(16):
        inner.ring(O,X,8.2,7,17,'dark',5,.2,.15,tau*i/16)
    inner.ring(-X*9,X,11.8,10,.65,'copper',72)
    inner.finish()
    cage = node(root,'onyx-sprags',(0,0,1),O)
    # One load cycle: rock the sprags before the wheel starts, then
    # release them only after both races have completed the revolution.
    for obj in (outer.parent,inner.parent,cage):
        track(obj,'mech_drive',{'rotation_euler':[(0,(0,0,0)),
              *[(5+j,(-tau*j/110,0,0)) for j in range(0,111,5)],(120,(-tau,0,0))]},True)
    g = Shape(cage)
    for x in (-5.7,5.7):
        g.ring(X*x,X,17.3,15.7,.88,'alloy',88)
    # Tie the two cage cheeks together in the gaps between moving sprags.
    for i in range(18):
        seat = radial((i+.5)*tau/18,X)*16.5
        g.rod(seat-X*5.8,seat+X*5.8,.58,'alloy',12)
    g.finish()
    for i in range(18):
        a = tau*i/18
        u,v = radial(a,X), radial(a+tau/4,X)
        center = u*16.5
        sprag = empty('Sprag_'+str(i),cage,center)
        g = Shape(sprag)
        profile = [(-3.42,-.74),(-3.48,.28),(-3.12,1.3),(-2.3,1.54),(-.3,.87),
                   (1.62,1.84),(2.8,1.56),(3.39,.58),(3.45,-.46),(3.22,-1.16),
                   (2.33,-1.53),(.5,-.72),(-1.95,-1.79),(-2.96,-1.55)]
        g.loft([[center+X*x+(u*r+v*t)*k for r,t in profile]
               for x,k in [(-5.23,.91),(-4.94,1),(4.94,1),(5.23,.91)]],'gold')
        g.rod(center-X*5.4,center+X*5.4,.73,'copper',14)
        g.finish()
        # A short take-up before lock. After that the complete cage and both races turn together.
        track(sprag,'mech_drive',{'rotation_euler':[(0,(0,0,0)),(5,(.22,0,0)),
              (115,(.22,0,0)),(120,(0,0,0))]},True)
    return root
