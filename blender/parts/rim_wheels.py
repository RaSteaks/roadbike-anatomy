"""Rim-brake wheels. All distances are measured from the bead seat or axle in mm."""
from math import cos, pi, tau
from config import BSD, FRONT, QR_INSET, REAR
from lib.geom import Shape, X, Y, Z, arc, curve, radial, thread
from lib.hierarchy import node
from lib.materials import FINISH
from parts.lettering import project

FINISH.update({
    'oxic': ('403e42', .6, .44),
    'ac3': ('33353a', .27, .47), 'rim-lacquer': ('1d2128', .46, .26),
    'rim-print': ('a3a5a7', .45, .36), 'qr-lever': ('191c22', .71, .25),
})
QR_FACES = {True:60.45,False:74.75}
CAM_OFFSET = 1.35
CAM_PIN = 10.1+CAM_OFFSET


def build(cat, option):
    from parts.wheelset import freehub
    rim = node(cat,'rim',(0,-98,0),REAR)
    spokes = node(cat,'spokes',(0,192,0),FRONT)
    hub = node(cat,'hub',(0,-404,0),REAR)
    for kind in (('HG','N3W') if option.get('g3') else ('HG',)):
        freehub(hub,REAR+Y*QR_INSET,kind)
    for side, p, count in zip(('front','rear'),(FRONT,REAR),option['spokes']):
        depth = option[side]
        wall = option['outer']/2
        g = Shape(rim,'rim-'+side)
        # A parallel 12 mm braking land is integral to the profile. The separate
        # track mesh replaces the base bike's track on the same L1 carrier.
        base = BSD/2-depth
        lip = option['width']/2
        carbon = option['track']=='carbon'
        profile = [(0,base),(3,base+.45),(wall*.68,base+(depth-13)*.20),
                   (wall*.92,base+(depth-13)*.6),(wall-.18,298),(wall-.18,310),
                   (wall,311),(wall-.4,313.8),(lip-.5,313.8),(lip-.5,312.4),
                   (lip,311.9),(lip,311),(lip*.65,311),(lip*.47,308)]
        g.lathe(p,Y,profile+[(-y,r) for y,r in profile[:0:-1]],'rim-lacquer',320)
        if option['id']=='zonda':
            # Leave a full-depth landing under the valve, too. Milling
            # through that seat leaves the valve nut floating off the rim.
            frequency = count if side=='front' else 7
            for i,v in enumerate(g.verts):
                a = (i//(2*len(profile)-1))*tau/320
                height = (v-p).dot(radial(a))-base
                gain = max(0,1-height/(depth-13))
                relief = min(1,max(0,(abs(a-1.5*pi)-.025)/.065))
                v += radial(a)*(3*gain*relief*(.5+.5*cos(frequency*(a+pi/2)))**2)
        skin = g.finish()
        brake_track(rim,p,wall,side,option['track'])
        word = {'zonda':'ZONDA','bora-wto':'BORA  WTO  45','rs500':'SHIMANO','pr-oxic':'DT SWISS'}[option['id']]
        for i in range(3):
            a = pi/2 + tau*i/3
            path = arc(p,base+(depth-13)*.59,a+.66,a-.66,100)
            label = project(skin,path,word,'Arial Black',199 if carbon else 112,
                            17 if carbon else min(7,(depth-13)*.53),.5,.15,
                            'alloy' if carbon else 'rim-print',f'rim-script-{i}-{side}',lift=.24)
            label['slot'] = 'rim-'+side
            label['lettering'] = True
        lace(hub,spokes,p,base,side,count,option)


def brake_track(parent,p,wall,side,kind):
    g = Shape(parent,'brake-track-'+side)
    for sign in (-1,1):
        out = Y*sign
        surface = p+out*wall
        g.ring(surface-out*.12,Y,310,298,.24,
               {'alloy':'machined','oxic':'oxic','carbon':'ac3'}[kind],256,.055)
        if kind=='carbon':
            # Fine oblique grooves cross the carbon land; a sparse sampling
            # keeps the pattern legible once the whole wheel is on screen.
            for j in range(168):
                a = j*tau/168
                g.lathe(surface,Y,[(-.03,300),(.035,300),(.035,308),(-.03,308)],'rim-lacquer',1,.0017,a)
                for v in g.verts[-8:]:
                    if (v-surface).length>305:
                        v += radial(a+pi/2)*3.6
        else:
            for r in (299.4,301.3,304.7,308.4):
                g.ring(surface,Y,r+.13,r,.065,'alloy' if kind=='alloy' else 'black',224,0)
    mesh=g.finish()
    mesh['brake']='rim'
    mesh['track']=kind


def dimensions(option,front):
    g3 = not front and option.get('g3')
    dt = option['id']=='pr-oxic'
    # With no rotor, the front hub is symmetric. The drive flange moves
    # inboard to leave room for a separate cassette body on the rear wheel.
    if front:
        a,b = (-35,35) if dt else (-36,36)
        r,t = (17,17) if option.get('g3') else (19,19)
    else:
        a,b = (-13,35) if g3 else (-13,32)
        r,t = (29,19) if g3 else (23,22)
    waist = {'rs500':10.8,'pr-oxic':11.8,'zonda':11,'bora-wto':12.6}[option['id']]
    return a,b,r,t,waist


def hub_shell(g,p,option,front,cutaway=False):
    a,b,r,t,waist=dimensions(option,front)
    # Remove the viewing quadrant only in the bearing cutaway. The
    # assembled wheel retains the full barrel and both complete flanges.
    span=tau*.72 if cutaway else tau
    inner=[(b+6,13.5),(b-5,13.5),(b-10,8.7),(a+11,8.7),(a+5,16.5),(a-5,16.5)] if cutaway else [(b+6,7),(a-5,7)]
    g.lathe(p,Y,[(a-5,r-5),(a-3,r-2),(a+2,r-2),(a+4,r-5),
                 (a+10,waist+1),((a+b)*.5,waist),(b-11,waist+.7),(b-5,t-6),
                 (b-2,t-2),(b+2,t-2),(b+6,t-5)]+inner,'rim-lacquer',72,span,pi/2 if cutaway else 0)
    for y,radius in ((a,r),(b,t)):
        g.ring(p+Y*y,Y,radius+2.8,radius-4.6,4.6,'ink',72,.6,span,pi/2 if cutaway else 0)
        g.ring(p+Y*(y+2.1),Y,radius-1.7,radius-2.3,.75,'alloy',72,.1,span,pi/2 if cutaway else 0)


def lace(hub,spokes,p,base,side,count,option):
    front = side=='front'
    g3 = not front and option.get('g3')
    dt = option['id']=='pr-oxic'
    half = 50 if front else 65
    g = Shape(hub,'hub-'+side)
    a,b,r,t,_=dimensions(option,front)
    hub_shell(g,p,option,front)
    for sign in (-1,1):
        q = p+Y*sign*half
        g.ring(q-Y*sign*4,Y,9.2,5.05,8,'alloy',48,.55)
        g.ring(q-Y*sign*2,Y,9.4,8.2,1,'black',36)
        g.ring(q-Y*sign*9,Y,10,5.05,3.2,'ink',12)
        g.ring(p+Y*sign*(half-9)/2,Y,8.2,5.05,half-8,'dark',48)
    rays = Shape(spokes,'spokes-'+side)
    nuts = Shape(spokes,'nipples-'+side)
    for i in range(count):
        # Clock all patterns relative to the valve at six o'clock. A G3 triplet
        # uses crossed drive spokes flanking one radial non-drive spoke.
        if g3:
            step = tau/7
            j = i%3-1
            seat = (i//3+.5)*step-pi/2
            theta = seat + j*.087
            elbow = seat - j*step*.78
            drive = j!=0
        else:
            drive = i%2==0
            theta = (i+.5)*tau/count-pi/2
            elbow = theta
            if not front:
                elbow += (-1 if (i//2)%2 else 1)*tau*4/count
        y,radius = (a,r) if drive else (b,t)
        start = p+Y*y+radial(elbow)*radius
        # DT's paired T-heads and Campagnolo's through seats use the same
        # angular reference as the corresponding flattened spoke blade.
        g.ring(start,Y,2.35,1.1,5.3,'alloy',14,.21)
        q = p+radial(theta)*base
        direction = (q-start).normalized()
        if dt:
            g.tube([start-direction*1.2,start+direction*5],(2.4,3.4),'ink',12,Y)
        rays.rod(start-Y*2.8,start+Y*2.8,1.3,'steel',12)
        blade = (.63,1.55) if option['id']!='rs500' else (.8,1.14)
        rays.tube([start,start+direction*9,start+direction*21,q-direction*16,q],
                  [1.4,1.12,blade,blade,1.03],'black',12,Y)
        nuts.rod(q-direction*10.5,q+direction*1.3,2.04,'dark' if dt else 'alloy',6)
        nuts.ring(q-direction*1.2,direction,2.5,1,2.5,'steel',16,.25)
    g.finish()
    rays.finish()['spokeCount']=count
    nuts.finish()['nipple']='external'


def skewer(rod, springs, nut, lever, p, front, *, axle=None, seat=None):
    """Use the same cam, serrated faces and tapered springs at L2 and L3."""
    half = 50 if front else 65
    radius = 4.5 if front else 5
    width = QR_FACES[front]
    (axle or rod).ring(p,Y,radius,2.55,2*half+9.6,'steel',40,.16)
    rod.rod(p-Y*(width+10),p+Y*(width+CAM_PIN),2.39,'alloy',24)
    rod.tube(thread(p-Y*(width+9.5),Y,2.41,13,13,16),.17,'steel',5)
    for sign in (-1,1):
        out = Y*sign
        end = p+out*width
        host = nut if sign<0 else (seat or lever)
        host.ring(end+out*.72,Y,8.4,5.35,1.5,'steel',44,.12)
        for i in range(24):
            angle = i*tau/24
            host.ring(end,Y,8.15,5.55,.23,'dark',2,0,.09,angle)
        # The narrow ends face the hub. In the assembled state the final
        # turn sits inside a counterbore behind the clamping face.
        growth = 1.35 if front else 1.7
        springs.tube([end+out*(u*3.6-3.5)+radial(tau*3.5*u)*(2.95+growth*u)
                      for u in (i/72 for i in range(73))],.31,'steel',8)
    end = p-Y*width
    nut.lathe(end,Y,[(-10.8,2.55),(-10.8,5.1),(-9.8,6.5),(-7.8,7.8),
                     (-2.2,8),(-1.4,7.6),(-1.4,5.3),(-4.5,5.3),(-4.5,2.55)],'qr-lever',48)
    for i in range(24):
        a = tau*i/24
        nut.rod(end+radial(a)*7.85-Y*7.6,end+radial(a)*7.85-Y*2.4,.38,'dark',7)
    end = p+Y*width
    (seat or lever).ring(end+Y*3,Y,8.9,4.8,3.2,'qr-lever',48,.6)
    pin = end+Y*CAM_PIN
    cam = pin-Y*CAM_OFFSET
    lever.rod(cam-X*8,cam+X*8,5.5,'qr-lever',32)
    lever.rod(pin-X*8.4,pin+X*8.4,3.1,'steel',24)
    lever.bolt(pin+X*8.5,X,3.6,'alloy')
    path = curve([cam,cam-X*4+Z*10,cam-X*13+Y*2+Z*25,cam-X*22+Y*2+Z*39,
                  cam-X*25+Z*48,cam-X*25-Y*1.2+Z*50],4)
    widths = curve([(5.2,6,0),(3.5,4.1,0),(2.2,4.5,0),(1.9,6.4,0),(1.8,4.5,0),(.6,1.3,0)],4)
    lever.tube(path,[(s.x,s.y) for s in widths],'qr-lever',24,Y)
    lever.tube([q+Y*2 for q in path[9:-3]],(.35,.9),'alloy',10,Y)
