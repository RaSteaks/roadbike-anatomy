"""Rim-brake frames normalized to the catalogue's wheel and drivetrain anchors."""
from math import pi
from config import BB, TOP, HEAD, STEER, SEAT, REAR, FRONT, CROWN, CLAMP, HANGER_EYE, BAR, BARS
from lib.geom import X, Y, Z, Vector, Shape, arc, curve, fuse, cut_bores
from lib.hierarchy import part
from lib.materials import FINISH
from parts import brakes, lettering
from parts.frameset import sculpt
from parts.front_derailleur import frame_tab

# Side and oblique views set the tube runs. Half-width and half-depth are
# independent: the CAAD's upper tube flattens, the SL5 flares into the head.
# Stations are relative to the bottom bracket, in mm.
PROFILES = {
    'road-logic': (544, 14.4, 24, 7, [], []),
    'caad12': (535, 15.6, 28, 6.1, [(0,0,30,28),(96,100,25,24),(289,321,22,24),(366,405,24,29)],
               [(-45,518,17,12),(149,523,18,12),(322,530,20,17)]),
    'sl5': (512, 17, 31, 8, [(0,0,34,33),(62,54,30,30),(188,204,24,26),(335,376,24,32)],
            [(-42,504,17,13),(130,523,16,12),(275,533,18,14),(351,531,22,21)]),
}
# Text, font, length, height, centre and shear. The rim SL5 has a fixed
# S-Works livery, unlike the switchable disc models.
MARKS = {
    'road-logic': ('RITCHEY','Georgia Bold Italic',263,25,.56,.13),
    'caad12': ('cannondale','Arial Bold Italic',398,34,.525,.14),
    'sl5': ('S-WORKS','Arial Black',379,40,.54,.34),
}


def slot(tool, axle, radius):
    # The slot must remain open below the axle after voxel fusion. Its two
    # parallel walls are cut with the same tool as the semicircular seat.
    profile = [X*radius-Z*23,*arc(Vector(),radius,0,pi,32),-X*radius-Z*23]
    tool.loft([[axle+Y*y+p for p in profile] for y in (-95,95)],'paint')


# A high seat cluster needs a different caliper angle from the low stays of
# the disc comparison frame. Move the pads, centre bolt and cable end together.
FRONT_SPEC = (FRONT,1.885,1)
REAR_ANGLES = {'road-logic': 1.19, 'caad12': 1.17, 'sl5': 1.135}


def bridge(spec):
    p,face,out = brakes.rim_basis(spec)
    return p+out*48-face*(14 if spec == FRONT_SPEC else 13),face,out


def top_ports(key):
    height=PROFILES[key][0]
    rear=BB+SEAT*height
    front=HEAD-STEER*30
    if key=='road-logic':
        return front.lerp(rear,.14)+Z*18,front.lerp(rear,.81)+Z*18
    # The rear housing is visible only outside the top tube on these two
    # frames. The metal stop remains with the frame during disassembly.
    return front-X*56+Y*18, rear+X*57+Y*15+Z*(8 if key=='sl5' else 3)


def build(cat, option, *, study=False):
    key=option['id']
    steel=key=='road-logic'
    carbon=key=='sl5'
    height,seat_r,bb_r,stay_r,down,roof=PROFILES[key]
    junction=BB+SEAT*height
    cap=junction+SEAT*(21 if steel else 15)
    upper=HEAD-STEER*30
    lower=CROWN+STEER*(44 if steel else 52)
    post_r=12.7 if key=='caad12' else 13.6
    g=part(cat,'frame',(0,0,10),(45,0,552))
    g.rod(BB-Y*34,BB+Y*34,bb_r,'paint',56)
    g.rod(BB,cap,seat_r,'paint',40)
    head=[(0,24),(7,24),(13,20),(129,20),(137,23),(143,23)] if steel else [
        (0,29),(22,28),(80,23),(129,24),(143,24)]
    g.tube([CROWN+STEER*h for h,r in head],[r for h,r in head],'paint',48,Y)
    if steel:
        g.rod(junction,upper,14.3,'paint',40)
        g.rod(BB,lower,17,'paint',40)
        g.rod(cap-SEAT*51,cap,16.3,'paint',40)
    else:
        sculpt(g,[junction,*[BB+X*x+Z*z for x,z,w,d in roof],upper],
               [(17,16),*[(w,d) for x,z,w,d in roof],(19,19)])
        sculpt(g,[BB+X*x+Z*z for x,z,w,d in down]+[lower],
               [(w,d) for x,z,w,d in down]+[(15,18)])
    rear,face,out=bridge((REAR,REAR_ANGLES[key],-1))
    for side in (-1,1):
        lateral=Y*side
        dropout=REAR+lateral*76
        g.rod(dropout-lateral*4.5,dropout+lateral*4.5,12,'paint',36)
        # Keep the drive stay clear of the inner ring and the smallest cog.
        sculpt(g,[dropout+X*4,dropout+X*36-Z*8,BB-X*195+lateral*49+Z*29,
                  BB-X*93+lateral*30+Z*8,BB-X*54+lateral*27+Z*4,BB+lateral*21],
               [(4,9),(5,10),(7,10 if steel else 13),(7,11 if steel else 16),
                (7,12 if steel else 19),(10,13 if steel else 22)])
        # A high seat cluster and two slender legs meet a true transverse
        # brake bridge. The wheel passes between them, below the centre bolt.
        end=junction+lateral*10-X*(13 if steel else 6)-Z*(2 if steel else 7)
        shoulder=rear-face*19+lateral*26
        mid=dropout.lerp(shoulder,.54)
        if key=='caad12':
            mid+=lateral*3-X*4
        sculpt(g,[dropout+Z*5,dropout+X*18+Z*36,mid,shoulder,
                  shoulder.lerp(end,.39)+lateral*2,end],
               [(4.4,8),(5,8),(stay_r,stay_r),(stay_r,stay_r+1),
                (stay_r,stay_r+1),(stay_r+1,stay_r+2)])
        if steel:
            g.rod(end-lateral*5,end+lateral*3,8.5,'paint',24)
    for s in (-1,1):
        g.tube([rear+Y*s*4,rear-face*11+Y*s*16,rear-face*19+Y*s*26],
               [5.4,5.5,6] if steel else [6,6.4,7], 'paint',28,out)
    g.rod(rear-face*9,rear+face*4,7.25,'paint',36)
    shell=g.finish('MESH_frame_monocoque')
    fuse(shell,1.1 if study else 1.57,6 if steel else 11)
    tool=Shape(shell.parent)
    slot(tool,REAR,5.25)
    tool.rod(BB-Y*46,BB+Y*46,20.5,'paint',64)
    # Trim the lower lip of the down tube at the bearing seat. The fork
    # crown must remain free to turn under the head tube.
    tool.tube([CROWN+STEER*h for h in (-46,-.2,0,155)],[30,30,15.3,15.3],'paint',64,Y)
    tool.rod(cap+SEAT*12,cap-SEAT*75,post_r+.16,'paint',48)
    tool.rod(rear-face*20,rear+face*20,3.32,'paint',32)
    cut_bores(shell,tool)
    g=Shape(shell.parent)
    brakes.bolt_ring(g,rear+face*6.1,face,6.85,3.2,7,'paint',36)
    brakes.bolt_ring(g,rear-face*9,face,6.3,3.2,2,'alloy',32)
    g.finish('MESH_frame-rim-mount')['brake']='rim'
    g=Shape(shell.parent)
    if carbon:
        g.block(cap-X*14-SEAT*6,(12,14,11),'ink',2)
        g.bolt(cap-X*14,SEAT,3.4,'alloy')
    else:
        g.ring(cap-SEAT*5,SEAT,seat_r+2.4,post_r+.2,11,'paint' if steel else 'ink',48,.6)
        bolt=cap-SEAT*5-X*17
        g.rod(bolt-Y*10,bolt+Y*10,5.6,'paint' if steel else 'ink',32)
        g.bolt(bolt-Y*10,Y,4.2,'alloy',-1)
    for p in top_ports(key):
        base=p-(Z if steel else Y)*6
        g.rod(base,p,4,'paint',20)
        g.ring(p,X,4,2.65,10,'paint',24)
        g.ring(p+X*5,X,3.8,2.6,1.4,'alloy',24)
    # Locate both pairs of cage bosses on the actual tube surfaces.
    origin=Vector(shell.parent['origin_mm'])
    for axis in (SEAT,(lower-BB).normalized()):
        normal=Y.cross(axis)*(1 if axis==SEAT else -1)
        for t in (184,248):
            hit,point,n,_=shell.ray_cast((BB+axis*t+normal*58-origin)*.001,-normal)
            if hit:
                pos=origin+point*1000
                g.rod(pos-n*1.5,pos+n*2.3,4,'paint',24)
                g.bolt(pos+n*2.5,n,3.3,'steel')
    if steel:
        g.ring(BB+SEAT*139,SEAT,16.1,14.3,14,'dark',44,.55)
    g.finish()
    frame_tab(shell.parent,shell)
    word,font,length,size,center,slant=MARKS[key]
    FINISH['script-'+key]=(option['letter'],.45,.28)
    path=[BB,lower] if steel else curve([BB+X*x+Z*z for x,z,w,d in down]+[lower],10)
    lettering.project(shell,path,word,font,length,size,center,slant,'script-'+key,'frame-name')['lettering']=True
    lettering.project(shell,[CROWN+STEER*114,CROWN+STEER*38],
                      {'road-logic':'R','caad12':'C','sl5':'S'}[key],font,28,18,.5,.12,
                      'script-'+key,'head-name',front=True)['lettering']=True
    fork(cat,key,study)
    g=part(cat,'headset',(25,0,150),HEAD)
    g.ring(CROWN-STEER*1.5,STEER,23,14.65,3,'black',56)
    g.lathe(HEAD,STEER,[(0,14.6),(0,23),(4,22.6),(12,19.3),(14,18),(14,14.6)],'ink',56)
    for h in (17,23):
        g.ring(HEAD+STEER*h,STEER,18.3,14.6,6,'carbon',48,.45)
    g.finish()
    g=part(cat,'seatpost',(-87,0,198),TOP+SEAT*74)
    g.rod(cap-SEAT*58,BB+SEAT*676,post_r,'carbon',48)
    sculpt(g,[BB+SEAT*660,BB+SEAT*682,CLAMP+X*3-Z*15,CLAMP-Z*6],
           [(post_r,post_r),(post_r,post_r),(15,17),(16,17)],.06,'carbon')
    g.finish()
    skewers(cat,steel)


def fork(cat,key,study):
    g=part(cat,'fork',(246,0,-55),(510,0,591))
    g.ring(CROWN+STEER*94,STEER,14.3,12.1,220,'carbon',56)
    g.finish('MESH_fork_steerer')
    g=Shape(g.parent)
    p,face,_=bridge(FRONT_SPEC)
    # Start both blade roots inside a round crown. Taper each hidden
    # end before fusion so no transverse cap reaches the outside skin.
    g.tube([CROWN-STEER*h for h in (1,8,19,29,35)],
           [(22.8,23),(25,24),(27,25),(26,23),(18,17)],'paint',48,Y)
    g.rod(p-face*10,p+face*5,7.6,'paint',36)
    run={
        'road-logic': [(440,674,19,14,23),(453,643,33,9,20),(493,540,41,8,17),(539,428,49,7,13)],
        'caad12': [(441,674,19,15,26),(456,638,33,10,21),(504,523,44,8,17),(558,403,52,7,12)],
        'sl5': [(442,675,19,16,30),(454,642,34,11,26),(502,519,43,9,21),(549,405,51,7,15)],
    }[key]
    for side in (-1,1):
        end=FRONT+Y*side*55
        root=CROWN-STEER*10+Y*side*7
        sculpt(g,[root,*[Vector((x,side*y,z)) for x,z,y,w,d in run],end+Z*3],
               [(7,12),*[(w,d) for x,z,y,w,d in run],(6,10)],.08)
        g.rod(end-Y*5,end+Y*5,11,'paint',36)
    shell=g.finish('MESH_fork_blades')
    fuse(shell,1.02 if study else 1.46,15)
    tool=Shape(shell.parent)
    slot(tool,FRONT,4.85)
    # Machine a recess behind the fork crown for the caliper fixing nut.
    tool.tube([p+face*d for d in (-45,-8,-7.8,24)],[5.7,5.7,3.35,3.35],'paint',40,Y)
    cut_bores(shell,tool)
    seat=Shape(shell.parent)
    seat.rod(CROWN-STEER*3,CROWN+STEER*24,40,'paint',64)
    cut_bores(shell,seat)
    mount=Shape(shell.parent)
    brakes.bolt_ring(mount,p+face*7,face,7.1,3.18,7.5,'alloy',32)
    mount.finish('MESH_fork-rim-mount')['brake']='rim'
    label={'road-logic':'RITCHEY','caad12':'XII','sl5':'TARMAC'}[key]
    path=[Vector((x,0,z)) for x,z,y,w,d in reversed(run[1:])]
    lettering.project(shell,path,label,'Arial Bold Italic',43 if key=='caad12' else 130,
                      12,.48,.12,'script-'+key,'fork-name')['lettering']=True


def skewers(cat,steel):
    # Retain the shared hub end planes and hanger eye, so changing a frame
    # never displaces the cassette, chainline or the exploded wheel carriers.
    g=part(cat,'thru-axle',(0,-242,-75),REAR,direction=(-.45,-1,.22))
    for center,width,r in ((FRONT,62,4.5),(REAR,84,5)):
        g.rod(center-Y*(width+5),center+Y*(width+5),2.48,'steel',28)
        g.ring(center,Y,r,2.55,width*2,'alloy',36,.35)
        nut=center-Y*width
        g.ring(nut-Y*3,Y,8.4,2.5,7,'dark',32,.7)
        g.rod(nut-Y*6,nut-Y*8,6.4,'ink',12)
        lever=center+Y*(width+5)
        g.rod(lever-X*7,lever+X*7,6.8,'ink',32)
        g.bolt(lever+X*7,X,4.6,'alloy')
        sculpt(g,[lever,lever-X*8+Z*15,lever-X*17+Z*36,lever-X*23+Z*46],
               [(4,5),(3.5,4.5),(3,6),(2,4)],.06,'ink')
    g.finish()
    g=part(cat,'hanger',(-134,-79,0),REAR-Y*80,direction=(-.45,-1,.22))
    eye=REAR+HANGER_EYE
    mat='paint' if steel else 'dark'
    g.tube([REAR-X*9-Y*78,REAR-X*13-Y*79-Z*13,eye+Z*7],[(3,4),(3,4),(3.7,6)],mat,22,Y)
    g.ring(eye,Y,9.5,5,8,mat,40,.55)
    g.finish()


def brake_parts(cat,option):
    key=option['id']
    rear_spec=(REAR,REAR_ANGLES[key],-1)
    # Use the existing rim brake carrier so L2 travel stays identical.
    pivot=brakes.rim_point(brakes.FRONT_RIM,0,0,23)
    caliper=part(cat,'rim-brake',(190,100,0),pivot)
    caliper.parent['brake']='rim'
    brakes.rim_caliper(caliper.parent,FRONT_SPEC,'front')
    brakes.rim_caliper(caliper.parent,rear_spec,'rear')
    g=part(cat,'brake-cable',(0,95,75),(406,16,829))
    g.parent['brake']='rim'
    front,rear=top_ports(key)
    for side in (-1,1):
        pos=BARS+Y*side*BAR/2
        path=[pos+X*91-Z*18,pos+X*49,pos-X*2,BARS+Y*side*119]
        if side<0:
            brakes.cable_end(g,FRONT_SPEC,[*path,BARS-X*8-Y*82-Z*26,Vector((486,-32,781))])
        else:
            g.tube(curve([*path,BARS-X*29+Y*69-Z*34,front+X*48+Y*27,front]),2.55,'black',12)
    if key=='road-logic':
        g.rod(front,rear,.83,'steel',12)
    else:
        inside=Shape(g.parent)
        inside.tube(curve([front,front-X*50-Y*17,rear+X*58-Y*14,rear]),2.5,'black',12)
        inside.finish('MESH_internal-brake')['internal']=True
    brakes.cable_end(g,rear_spec,[rear,rear-X*54+Y*30-Z*8,Vector((-203,36,763))])
    g.finish()
