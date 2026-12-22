"""Rim-brake frames normalized to the catalogue's wheel and drivetrain anchors."""
from math import pi
import bmesh
from config import BB, TOP, HEAD, STEER, SEAT, REAR, FRONT, CROWN, CLAMP, HANGER_EYE, BAR, BARS, QR_INSET
from lib.geom import X, Y, Z, Vector, Shape, arc, curve, fuse, cut_bores
from lib.hierarchy import part
from lib.materials import FINISH, material
from parts import brakes, lettering, rim_calipers, rim_wheels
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
    'dogma-f10': (515,19,33,8.3,[(0,0,34,34),(68,78,32,33),(187,203,24,30),(298,333,23,31),(364,411,25,34)],
                  [(-52,516,17,14),(147,531,16,14),(301,535,18,18),(358,532,23,26)]),
    'ultimate-slx-rim': (516,16.9,30,7,[(0,0,34,30),(75,83,31,29),(201,222,25,26),(370,402,26,32)],
                         [(-46,492,16,11),(165,514,16,12),(326,529,18,13),(368,534,20,17)]),
    'tcr-sl-rim': (466,17.8,32,7.7,[(0,0,35,31),(68,72,32,30),(204,216,24,25),(357,392,24,32)],
                    [(-36,462,15,12),(114,488,15,13),(300,520,17,16),(355,531,20,18)]),
    'specialissima-rim': (524,16.2,29,6.6,[(0,0,32,29),(91,99,28,26),(214,234,23,24),(359,392,23,27)],
                           [(-41,509,16,11),(141,519,16,11),(345,532,19,16)]),
    'sl6': (500,17.4,33,7.5,[(0,0,35,32),(66,68,32,30),(168,182,26,27),(334,373,23,30),(381,419,25,34)],
            [(-43,492,16,12),(129,513,16,12),(281,527,17,14),(362,535,23,21)]),
    'emonda-slr-rim': (522,16.8,29,6.8,[(0,0,34,29),(65,71,30,27),(176,189,24,23),(354,394,25,28)],
                        [(-44,506,16,12),(128,519,15,11),(315,531,17,14),(363,535,21,18)]),
    'c64': (528,18.4,32,8.5,[(0,0,32,31),(64,69,30,31),(130,140,26,28),(319,352,25,28),(376,414,29,32)],
            [(-65,510,17,14),(117,522,17,14),(304,533,17,14),(362,536,21,19)]),
    'teammachine-rim': (494,17.5,32,7.9,[(0,0,34,35),(83,88,31,30),(206,223,25,27),(365,396,24,32)],
                         [(-47,486,17,12),(107,504,16,12),(305,526,18,15),(359,533,20,20)]),
    'foil-rc-rim': (493,18.1,33,8.9,[(0,0,35,35),(79,90,30,37),(211,232,23,34),(367,399,24,40)],
                     [(-25,486,16,13),(148,510,16,14),(297,528,19,18),(358,534,24,24)]),
}
# Text, font, length, height, centre and shear. The rim SL5 has a fixed
# S-Works livery, unlike the switchable disc models.
MARKS = {
    'road-logic': ('RITCHEY','Georgia Bold Italic',263,25,.56,.13),
    'caad12': ('cannondale','Arial Bold Italic',398,34,.525,.14),
    'sl5': ('S-WORKS','Arial Black',379,40,.54,.34),
    'sl6': ('S-WORKS','Arial Black',387,39,.54,.32),
    'dogma-f10': ('PINARELLO','Arial Bold',404,41,.55,.13),
    'ultimate-slx-rim': ('CANYON','Arial Narrow',403,36,.525,-.72),
    'tcr-sl-rim': ('GIANT','Arial Black',312,38,.49,.22),
    'specialissima-rim': ('Bianchi','Arial Black',337,35,.52,.10),
    'emonda-slr-rim': ('TREK','Arial Black',335,37,.54,.19),
    'c64': ('COLNAGO','Arial Bold',363,38,.52,.04),
    'teammachine-rim': ('BMC','Arial Black',261,40,.61,.08),
    'foil-rc-rim': ('SCOTT','Arial Black',368,45,.55,.24),
}


def slot(tool, axle, radius):
    # The slot must remain open below the axle after voxel fusion. Its two
    # parallel walls are cut with the same tool as the semicircular seat.
    profile = [X*radius-Z*23,*arc(Vector(),radius,0,pi,32),-X*radius-Z*23]
    tool.loft([[axle+Y*y+p for p in profile] for y in (-95,95)],'paint')


def face_dropouts(shell,axle):
    # Voxel fusion rounds the castings past the clamping plane. Machine
    # two flat annular seats after cutting the open slot, clear of the teeth.
    width=rim_wheels.QR_FACES[axle==FRONT]
    tool=Shape(shell.parent)
    for s in (-1,1):
        tool.rod(axle+Y*s*(width-.14),axle+Y*s*(width+12),10,'paint',40)
    cut_bores(shell,tool)


# A high seat cluster needs a different caliper angle from the low stays of
# the disc comparison frame. Move the pads, centre bolt and cable end together.
FRONT_SPEC = (FRONT,1.885,1)
REAR_ANGLES = {'road-logic':1.19, 'caad12':1.17, 'sl5':1.135, 'dogma-f10':1.145,
               'ultimate-slx-rim':1.16, 'tcr-sl-rim':1.103, 'specialissima-rim':1.171,
               'sl6':1.042, 'c64':1.173, 'emonda-slr-rim':1.16, 'teammachine-rim':1.019,
               'foil-rc-rim':-.298}
# Stay attachment and seat mast are independent of the top tube.
DROPPED = {'sl6':401, 'teammachine-rim':389, 'foil-rc-rim':357}
MAST = {'tcr-sl-rim':655,'emonda-slr-rim':592}
AERO = {'dogma-f10':25,'sl6':20,'teammachine-rim':21,'foil-rc-rim':33}


def rear_spec(option):
    return (REAR,REAR_ANGLES[option['id']],1 if option['rimMount']=='under' else -1)


def direct_mount(parent,spec,anchors,label):
    # Each removable arm seats on a distinct threaded boss. Align the boss
    # bores with the pivot cylinders, not with the angle of the stay or blade.
    p,face,out = brakes.rim_basis(spec)
    g=Shape(parent)
    for s,anchor in zip((-1,1),anchors):
        pivot = p+Y*(s*rim_calipers.SPACING/2)+out*rim_calipers.PIVOT
        base = pivot-face*17
        g.tube([anchor,base],[(7,8),(7.2,7.3)],'paint',28,Y)
        brakes.bolt_ring(g,pivot-face*13,face,7.1,2.65,10,'paint',36)
        brakes.bolt_ring(g,pivot-face*9,face,6.55,2.57,7,'alloy',36)
        brakes.bolt_ring(g,pivot-face*6,face,5.55,2.51,1.4,'steel',36)
    mesh=g.finish('MESH_'+label+'-rim-mount')
    mesh['brake']='rim'
    mesh['posts']=2


def bridge(spec):
    p,face,out = brakes.rim_basis(spec)
    return p+out*48-face*(14 if spec == FRONT_SPEC else 13),face,out


def top_ports(key):
    height=PROFILES[key][0]
    rear=BB+SEAT*height
    front=HEAD-STEER*30
    if key=='road-logic':
        return front.lerp(rear,.14)+Z*18,front.lerp(rear,.81)+Z*18
    if key=='foil-rc-rim':
        return BB+Vector((362,22,398)),BB+Vector((-11,23,-22))
    # Project the ports onto the curved top tube rather than assuming a
    # horizontal run. The external sleeves stay with the frame on explosion.
    roof=PROFILES[key][-1]
    path=curve([rear,*[BB+X*x+Z*z for x,z,w,d in roof],front],10)
    a=min(path,key=lambda v:abs(v.x-front.x+59))
    b=min(path,key=lambda v:abs(v.x-rear.x-62))
    if key=='emonda-slr-rim':
        return a+Y*20,b+Z*13
    return a+Y*19,b+Y*16


def build(cat, option, *, study=False):
    key=option['id']
    steel=key=='road-logic'
    direct=option['rimMount']!='center'
    under=option['rimMount']=='under'
    carbon=key not in ('road-logic','caad12')
    height,seat_r,bb_r,stay_r,down,roof=PROFILES[key]
    junction=BB+SEAT*height
    cap=BB+SEAT*MAST.get(key,height+(21 if steel else 15))
    upper=HEAD-STEER*30
    lower=CROWN+STEER*(44 if steel else 52)
    post_r=12.7 if key=='caad12' else 13.6
    g=part(cat,'frame',(0,0,10),(45,0,552))
    g.rod(BB-Y*34,BB+Y*34,bb_r,'paint',56)
    depth=AERO.get(key,seat_r)
    if key in AERO:
        # Leave the lower trailing edge clear of the rear casing. The upper
        # seat section transitions into the matching truncated aero post.
        sculpt(g,[BB,BB+SEAT*115+X*4,BB+SEAT*246+X*6,BB+SEAT*356+X*3,cap],
               [(23,27),(18,min(depth,26)),(16,depth*.89),(seat_r,depth),(seat_r,depth)],.23)
    else:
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
    spec=rear_spec(option)
    rear,face,out=bridge(spec)
    anchors=[]
    if key=='c64':
        # The C64's bonded lugs overlap the tube ends at the BB, seat and head.
        g.rod(BB,BB+SEAT*58,21.5,'paint',40)
        g.rod(cap-SEAT*70,cap,20.8,'paint',40)
        g.tube([junction,junction+X*32+Z*3,junction+X*55+Z*5],
               [(19,19),(19,17),(18,16)],'paint',36,Y)
        g.tube([upper-X*63,upper-X*34,upper],[(19,18),(22,22),(25,26)],'paint',36,Y)
    for side in (-1,1):
        lateral=Y*side
        dropout=REAR+lateral*(76-QR_INSET)
        g.rod(dropout-lateral*4.5,dropout+lateral*4.5,12,'paint',36)
        # Keep the drive stay clear of the inner ring and the smallest cog.
        sculpt(g,[dropout+X*4,dropout+X*36-Z*8,BB-X*195+lateral*49+Z*29,
                  BB-X*93+lateral*30+Z*8,BB-X*54+lateral*27+Z*4,BB+lateral*21],
               [(4,9),(5,10),(7,10 if steel else 13),(7,11 if steel else 16),
                (7,12 if steel else 19),(10,13 if steel else 22)])
        end=BB+SEAT*DROPPED.get(key,height)+lateral*10-X*(13 if steel else 6)-Z*(2 if steel else 7)
        if under:
            # The Foil has no rear brake bridge. Its short stays meet below
            # the top tube and the brake faces the ground at the chainstays.
            anchors.append(BB-X*74+lateral*27+Z*4)
            sculpt(g,[dropout+Z*5,dropout+X*28+Z*33,dropout.lerp(end,.52)+X*5,
                      end-X*45-Z*43+lateral*15,end],
                   [(4.3,8),(5,9),(7,10),(8,10),(11,14)],.16)
            continue
        shoulder=rear-face*19+lateral*26
        if direct:
            shoulder-=out*15
            anchors.append(shoulder)
        mid=dropout.lerp(shoulder,.54)
        if key=='dogma-f10':
            mid+=lateral*4-X*(10 if side==1 else 5)
        if key in DROPPED:
            mid+=X*7
        if key=='caad12':
            mid+=lateral*3-X*4
        sculpt(g,[dropout+Z*5,dropout+X*18+Z*36,mid,shoulder,
                  shoulder.lerp(end,.39)+lateral*2,end],
               [(4.4,8),(5,8),(stay_r,stay_r),(stay_r,stay_r+1),
                (stay_r,stay_r+1),(stay_r+1,stay_r+2)])
        if steel:
            g.rod(end-lateral*5,end+lateral*3,8.5,'paint',24)
    if not direct:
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
    post_depth=depth-3.5 if key in AERO else post_r
    if key not in MAST:
        tool.tube([cap+SEAT*12,cap-SEAT*75],(post_r+.16,post_depth+.18),'paint',48,Y,
                  .23 if key in AERO else 0)
    if not direct:
        tool.rod(rear-face*20,rear+face*20,3.32,'paint',32)
    cut_bores(shell,tool)
    face_dropouts(shell,REAR)
    if direct:
        direct_mount(shell.parent,spec,anchors,'frame')
    else:
        g=Shape(shell.parent)
        brakes.bolt_ring(g,rear+face*6.1,face,6.85,3.2,7,'paint',36)
        brakes.bolt_ring(g,rear-face*9,face,6.3,3.2,2,'alloy',32)
        g.finish('MESH_frame-rim-mount')['brake']='rim'
    g=Shape(shell.parent)
    if key in MAST:
        g.ring(cap-SEAT*3,SEAT,seat_r+.8,seat_r-1,5,'carbon',48)
    elif carbon:
        g.block(cap-X*14-SEAT*6,(12,14,11),'ink',2)
        g.bolt(cap-X*14,SEAT,3.4,'alloy')
    else:
        g.ring(cap-SEAT*5,SEAT,seat_r+2.4,post_r+.2,11,'paint' if steel else 'ink',48,.6)
        bolt=cap-SEAT*5-X*17
        g.rod(bolt-Y*10,bolt+Y*10,5.6,'paint' if steel else 'ink',32)
        g.bolt(bolt-Y*10,Y,4.2,'alloy',-1)
    for p in top_ports(key):
        axis=Z if steel or (key=='emonda-slr-rim' and p.x<0) else Y
        base=p-axis*8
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
    paint_panels(shell,key,False)
    word,font,length,size,center,slant=MARKS[key]
    FINISH['script-'+key]=(option['letter'],.45,.28)
    path=[BB,lower] if steel else curve([BB+X*x+Z*z for x,z,w,d in down]+[lower],10)
    lettering.project(shell,path,word,font,length,size,center,slant,'script-'+key,'frame-name')['lettering']=True
    lettering.project(shell,[CROWN+STEER*114,CROWN+STEER*38],
                      word[0].upper(),font,28,18,.5,.12,
                      'script-'+key,'head-name',front=True)['lettering']=True
    if key in ('dogma-f10','c64','emonda-slr-rim','ultimate-slx-rim','teammachine-rim','sl6'):
        badge={'dogma-f10':'F10','c64':'C64','emonda-slr-rim':'ÉMONDA',
               'ultimate-slx-rim':'ULTIMATE CF SLX','teammachine-rim':'SLR01','sl6':'TARMAC'}[key]
        line=curve([junction,*[BB+X*x+Z*z for x,z,w,d in roof], upper],8)
        lettering.project(shell,line,badge,'Arial Bold Italic',95 if len(badge)>5 else 56,8,
                          .8,.09,'script-'+key,'rim-model')['lettering']=True
    fork(cat,key,study,direct)
    g=part(cat,'headset',(25,0,150),HEAD)
    g.ring(CROWN-STEER*1.5,STEER,23,14.65,3,'black',56)
    g.lathe(HEAD,STEER,[(0,14.6),(0,23),(4,22.6),(12,19.3),(14,18),(14,14.6)],'ink',56)
    for h in (17,23):
        g.ring(HEAD+STEER*h,STEER,18.3,14.6,6,'carbon',48,.45)
    g.finish()
    g=part(cat,'seatpost',(-87,0,198),TOP+SEAT*74)
    if key in MAST:
        g.ring(cap-SEAT*12,SEAT,seat_r+2.7,seat_r+.15,35,'carbon',48,.6)
        g.ring(cap-SEAT*25,SEAT,seat_r+3.4,seat_r+.1,8,'ink',48)
        g.bolt(cap-SEAT*23-X*18-Y*8,Y,3.7,'steel',-1)
        g.rod(cap+SEAT*3,BB+SEAT*676,seat_r+1,'carbon',44)
    else:
        g.tube([cap-SEAT*58,BB+SEAT*676],(post_r,post_depth),
               'trim' if key=='c64' else 'carbon',48,Y,.23 if key in AERO else 0)
    sculpt(g,[BB+SEAT*660,BB+SEAT*682,CLAMP+X*3-Z*15,CLAMP-Z*6],
           [(post_r,post_r),(post_r,post_r),(15,17),(16,17)],.06,'carbon')
    g.finish()
    skewers(cat,steel)


def paint_panels(shell,key,fork):
    if key not in ('c64','tcr-sl-rim','foil-rc-rim','teammachine-rim','ultimate-slx-rim'):
        return
    # Cut the paint boundary before assigning material indices. Colouring
    # decimated triangles by centroid alone shows saw teeth in a brake closeup.
    shell.data.materials.append(material('trim'))
    origin=Vector(shell.parent['origin_mm'])-BB
    planes={
        'c64': [] if fork else [(Z,63),(Z,381),(X,-88),(X,335)],
        'tcr-sl-rim': [(Z,301)] if fork else [(X,281),(Z,450),(X,-178),(Z,87)],
        'foil-rc-rim': [(Z,150),(Z,355)] if fork else [(X,-64),(Z,165)],
        'ultimate-slx-rim': [] if fork else [(Z-X*.073,503),(Z-X*.073,513)],
        'teammachine-rim': [(Z,365)] if fork else [(Z-X*.118,480)],
    }
    bm=bmesh.new()
    bm.from_mesh(shell.data)
    for normal,distance in planes[key]:
        point=normal*(distance/normal.length_squared)
        bmesh.ops.bisect_plane(bm,geom=[*bm.verts,*bm.edges,*bm.faces],
                               plane_co=(point-origin)*.001,plane_no=normal.normalized(),dist=.000001)
    for face in bm.faces:
        x,y,z=origin+face.calc_center_median()*1000
        if key=='c64':
            trim=fork or z<63 or (z>381 and (x< -88 or x>335))
        elif key=='tcr-sl-rim':
            trim=z>301 if fork else (x>281 and z<450) or (x< -178 and z<87)
        elif key=='foil-rc-rim':
            trim=150<z<355 if fork else x< -64 and z>165
        elif key=='ultimate-slx-rim':
            trim=not fork and z>503+x*.073 and z<513+x*.073
        else:
            trim=z>365 if fork else z>480+x*.118
        face.material_index=int(trim)
    bm.to_mesh(shell.data)
    bm.free()
    shell.data.update()


def fork(cat,key,study,direct):
    g=part(cat,'fork',(246,0,-55),(510,0,591))
    g.ring(CROWN+STEER*94,STEER,14.3,12.1,220,'carbon',56)
    g.finish('MESH_fork_steerer')
    g=Shape(g.parent)
    p,face,_=bridge(FRONT_SPEC)
    # Start both blade roots inside a round crown. Taper each hidden
    # end before fusion so no transverse cap reaches the outside skin.
    g.tube([CROWN-STEER*h for h in (1,8,19,29,35)],
           [(22.8,23),(25,24),(27,25),(26,23),(18,17)],'paint',48,Y)
    if not direct:
        g.rod(p-face*10,p+face*5,7.6,'paint',36)
    run={
        'road-logic': [(440,674,19,14,23),(453,643,33,9,20),(493,540,41,8,17),(539,428,49,7,13)],
        'caad12': [(441,674,19,15,26),(456,638,33,10,21),(504,523,44,8,17),(558,403,52,7,12)],
        'sl5': [(442,675,19,16,30),(454,642,34,11,26),(502,519,43,9,21),(549,405,51,7,15)],
        'dogma-f10': [(442,675,20,17,30),(452,640,33,11,28),(486,575,40,9,24),(505,505,45,8,20),(553,401,51,7,16)],
        'ultimate-slx-rim': [(441,674,20,15,27),(455,638,32,10,23),(501,520,43,8,18),(551,405,51,7,13)],
        'tcr-sl-rim': [(442,674,21,16,29),(455,642,33,10,24),(493,531,42,9,18),(548,409,51,7,12)],
        'specialissima-rim': [(440,673,19,15,24),(454,642,32,10,21),(498,528,42,8,17),(553,402,51,7,13)],
        'sl6': [(440,672,22,16,28),(452,643,31,12,23),(500,529,42,9,20),(555,404,52,7,15)],
        'emonda-slr-rim': [(441,673,19,15,25),(454,640,32,10,21),(496,537,43,8,17),(548,414,51,7,13)],
        'c64': [(440,673,20,15,27),(454,641,31,11,22),(504,520,45,8,19),(554,400,51,7,15)],
        'teammachine-rim': [(440,673,20,15,26),(455,642,32,11,22),(507,514,44,9,18),(553,405,52,7,14)],
        'foil-rc-rim': [(441,674,20,16,30),(454,640,33,11,26),(501,522,44,9,23),(557,400,51,8,16)],
    }[key]
    anchors=[]
    for side in (-1,1):
        end=FRONT+Y*side*55
        root=CROWN-STEER*10+Y*side*7
        sculpt(g,[root,*[Vector((x,side*y,z)) for x,z,y,w,d in run],end+Z*3],
               [(7,12),*[(w,d) for x,z,y,w,d in run],(6,10)],.08)
        g.rod(end-Y*5,end+Y*5,11,'paint',36)
        anchors.append(Vector((452,side*30,650)))
        if key=='dogma-f10':
            sculpt(g,[end+Z*9,end-X*10+Z*7,end-X*23+Z*3],
                   [(5,7),(4.5,8),(2.2,2)],.15)
    shell=g.finish('MESH_fork_blades')
    fuse(shell,1.02 if study else 1.46,15)
    tool=Shape(shell.parent)
    slot(tool,FRONT,4.85)
    # Machine a recess behind the fork crown for the caliper fixing nut.
    if not direct:
        tool.tube([p+face*d for d in (-45,-8,-7.8,24)],[5.7,5.7,3.35,3.35],'paint',40,Y)
    else:
        # Relief for the fixing studs on the back of each moulded shoulder.
        start,_,out=brakes.rim_basis(FRONT_SPEC)
        for s in (-1,1):
            axis=start+out*rim_calipers.PIVOT+Y*s*(rim_calipers.SPACING/2)
            tool.rod(axis-face*19,axis+face*3,2.83,'paint',32)
    cut_bores(shell,tool)
    face_dropouts(shell,FRONT)
    seat=Shape(shell.parent)
    seat.rod(CROWN-STEER*3,CROWN+STEER*24,40,'paint',64)
    cut_bores(shell,seat)
    if direct:
        direct_mount(shell.parent,FRONT_SPEC,anchors,'fork')
    else:
        mount=Shape(shell.parent)
        brakes.bolt_ring(mount,p+face*7,face,7.1,3.18,7.5,'alloy',32)
        mount.finish('MESH_fork-rim-mount')['brake']='rim'
    paint_panels(shell,key,True)
    label={'road-logic':'RITCHEY','caad12':'XII','sl5':'TARMAC','sl6':'TARMAC',
           'dogma-f10':'ONDA','c64':'C64','tcr-sl-rim':'GIANT','emonda-slr-rim':'ÉMONDA',
           'teammachine-rim':'BMC','foil-rc-rim':'FOIL','ultimate-slx-rim':'CANYON',
           'specialissima-rim':'Bianchi'}[key]
    path=[Vector((x,0,z)) for x,z,y,w,d in reversed(run[1:])]
    lettering.project(shell,path,label,'Arial Bold Italic',64 if len(label)<=4 else 130,
                      12,.48,.12,'script-'+key,'fork-name')['lettering']=True


def skewers(cat,steel):
    g=part(cat,'thru-axle',(0,-242,-75),REAR,direction=(-.45,-1,.22))
    for center in (FRONT,REAR):
        rim_wheels.skewer(g,g,g,g,center,center==FRONT)
    g.finish()
    g=part(cat,'hanger',(-134,-79,0),REAR-Y*80,direction=(-.45,-1,.22))
    eye=REAR+HANGER_EYE+Y*QR_INSET
    mat='paint' if steel else 'dark'
    g.tube([REAR-X*9-Y*72,REAR-X*13-Y*73-Z*13,eye+Z*7],[(3,4),(3,4),(3.7,6)],mat,22,Y)
    g.ring(eye,Y,9.5,5,8,mat,40,.55)
    g.finish()


def brake_parts(cat,option,kit=None):
    key=option['id']
    spec=rear_spec(option)
    under=option['rimMount']=='under'
    direct=option['rimMount']!='center'
    # Frame-local caliper planes are shared by all compatible lever families.
    pivot=brakes.rim_point(brakes.FRONT_RIM,0,0,23)
    caliper=part(cat,'rim-brake',(190,100,0),pivot)
    caliper.parent['brake']='rim'
    kits=['dura-ace','ultegra'] if under else ['dura-ace','ultegra','rival','chorus']
    for model in ([kit] if kit else kits):
        front=rim_calipers.build(caliper.parent,FRONT_SPEC,'front',model,direct,study=bool(kit))
        if not under:
            rim_calipers.build(caliper.parent,spec,'rear',model,direct,template=front)
    if under:
        rim_calipers.build(caliper.parent,spec,'rear','under',True,study=bool(kit))
    g=part(cat,'brake-cable',(0,95,75),(406,16,829))
    g.parent['brake']='rim'
    front,rear=top_ports(key)
    for side in (-1,1):
        pos=BARS+Y*side*BAR/2
        path=[pos+X*91-Z*4,pos+X*49,pos-X*2,BARS+Y*side*119]
        if side<0:
            brakes.cable_end(g,FRONT_SPEC,[*path,BARS+X*16-Y*82-Z*26,Vector((504,-41,781))])
        else:
            g.tube(curve([*path,BARS-X*29+Y*69-Z*34,front+X*48+Y*27,front]),2.5,'black',14)
    if key=='road-logic':
        g.rod(front,rear,.8,'steel',12)
    else:
        inside=Shape(g.parent)
        route=([BB+Vector((300,5,330)),BB+Vector((86,3,86)),BB+Y*18] if under else
               [front-X*50-Y*17,rear+X*58-Y*14])
        inside.tube(curve([front,*route,rear]),2.48,'black',14)
        inside.finish('MESH_internal-brake')['internal']=True
    if under:
        # The chainstay brake has no on-arm barrel. Its inline release is
        # accessible in the housing loop ahead of the down-tube entry.
        axis=(X*48+Y*27).normalized()
        barrel=front+axis*24
        g.ring(barrel,axis,5.1,2.5,21,'dark',28,.55)
        g.ring(barrel+axis*7,axis,6,4.9,5,'alloy',20)
        g.rod(barrel+Z*5,barrel+axis*13+Z*8,2.2,'black',14)
        brakes.cable_end(g,spec,[rear,rear-X*14-Y*11-Z*13,BB+Vector((-9,-30,-47))])
    else:
        end=brakes.rim_point(spec,1,34,98)
        brakes.cable_end(g,spec,[rear,rear-X*44+Y*22+Z*8,end+X*31+Z*23])
    g.finish()
