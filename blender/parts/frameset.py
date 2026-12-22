from math import pi, tau, sin, cos
import bpy
import bmesh
from config import BUILDS, BB, TOP, HEAD, STEER, SEAT, REAR, FRONT, CROWN, CLAMP, HANGER_EYE
from lib.geom import X, Y, Z, Vector, radial, thread, Shape, fuse, curve, cut_bores
from disc_profiles import PROFILES as STUDIES
from lib.hierarchy import part
from lib.materials import FINISH, material


# Side-view stations are measured from the BB and normalized to the common
# dropout spacing. Different routes, not uniform tube scaling, define the frames.
# Seat length, stay height along the seat axis, seat/post depths, nose extension.
PROFILES = {
    'sl8':      (496, 357, 20, 16, 11),
    'dogma':    (509, 360, 26, 21,  8),
    'aeroad':   (515, 363, 38, 26, 11),
    'tcr':      (478, 450, 19, 15,  2),
    'propel':   (490, 365, 32, 23,  9),
    'madone':   (490, 393, 25, 24,  4),
    's5':       (501, 351, 46, 28, 29),
    'v4rs':     (518, 407, 22, 18,  4),
    'reacto':   (502, 360, 38, 28,  6),
    'orca':     (488, 463, 17, 14,  1),
    'litening': (517, 381, 34, 25, 12),
    'factor-one': (504, 332, 34, 27, 16),
    'ostro-vam':  (510, 410, 29, 21, 13),
    'monza':      (499, 390, 32, 20, 10),
    'o2-vam':     (495, 411, 16, 15,  3),
}

# Projected X, Z, half-width, half-depth. The first and final stations are
# inside the bottom bracket and head tube to leave a continuous layup.
DOWN = {
    'sl8': [(0,0,33,27),(46,48,32,25),(154,170,25,24),(257,280,22,25),
            (349,380,23,26),(388,424,27,29),(418,448,28,34)],
    'dogma': [(0,0,34,35),(72,86,32,32),(116,136,27,30),(153,169,25,28),
              (208,232,23,29),(288,332,23,32),(355,412,24,34),(401,453,23,35)],
    'aeroad': [(0,0,35,44),(60,61,34,45),(180,210,25,42),(304,358,24,43),
               (368,428,28,46),(409,466,28,48)],
    'tcr': [(0,0,35,34),(63,66,31,32),(199,217,23,26),(344,378,24,27),(412,446,27,30)],
    'propel': [(0,0,34,38),(65,66,32,37),(192,207,23,36),(340,382,25,37),(414,451,28,40)],
    'madone': [(0,0,33,31),(62,64,30,27),(207,223,22,26),(344,373,22,26),(414,451,28,31)],
    's5': [(0,0,36,52),(68,60,36,56),(168,192,27,46),(315,351,26,42),
           (378,402,29,46),(411,441,30,51)],
    'v4rs': [(0,0,33,30),(52,53,31,30),(209,222,24,28),(340,369,24,29),(419,449,29,34)],
    'reacto': [(0,0,36,44),(70,67,33,40),(201,223,26,35),(341,364,25,34),(422,431,29,40)],
    'orca': [(0,0,33,27),(69,77,29,26),(218,242,22,23),(353,393,22,22),(416,448,26,28)],
    'litening': [(0,0,35,43),(63,66,34,39),(210,225,27,38),(335,359,25,37),(417,445,29,44)],
    'factor-one': [(0,0,36,41),(65,69,30,36),(188,211,24,34),(317,364,22,35),
                   (370,422,21,37),(409,458,22,39)],
    'ostro-vam': [(0,0,35,35),(58,65,30,33),(181,202,23,33),(323,354,22,34),
                  (373,404,25,37),(417,452,28,43)],
    'monza': [(0,0,36,38),(62,65,32,37),(187,207,28,36),(325,360,26,36),
              (366,406,27,39),(416,449,27,44)],
    'o2-vam': [(0,0,33,28),(66,73,27,24),(203,223,21,24),(350,387,22,24),(414,450,24,28)],
}


def sculpt(g, pts, sizes, aero=0, finish='paint'):
    # Interpolate centreline and cross-section together. The ONDA blade and
    # the concave upper tube need a smooth change of tangent at every station.
    radii = curve([(width,depth,0) for width,depth in sizes],5)
    g.tube(curve(pts,5), [(r.x,r.y) for r in radii],finish,32,Y,aero)


def head_and_top(g, name, top, nose, profile):
    # The protruding nose is forward of the steerer, while the bearing seats
    # stay concentric. The bottom seam follows the sloping fork crown.
    forward = Y.cross(STEER)
    back = 47 if name in ('s5','aeroad','litening','ostro-vam','monza') else 34
    rows = []
    for h, start, end, width in [(0,-36,36,29),(12,-39,37+nose*.32,29),
            (48,-back,33+nose*.81,24),(88,-back,32+nose,23),
            (121,-42,35+nose,24),(137,-34,32+nose*.4,24),(143,-30,29,24)]:
        center = CROWN+STEER*h
        if name == 'factor-one':
            # Leave the front of the head tube to the moving external steerer.
            start, end = -67+h*.22, 22
            width = {0:22,12:20,48:12,88:10,121:12,137:17,143:19}[h]
        elif name in ('ostro-vam','monza','o2-vam'):
            width = {0:29,12:27,48:20,88:19,121:22,137:24,143:23}[h]
            if name=='o2-vam':
                width = {0:26,12:25,48:22,88:21,121:21,137:22,143:21}[h]
            end = {0:35,12:35,48:32,88:30,121:30,137:29,143:27}[h]+nose*sin(pi*h/143)*.52
        rows.append([center + forward*((start+end)/2+(end-start)*cos(i*tau/40)/2)
                     +Y*width*sin(i*tau/40) for i in range(40)])
    g.loft(rows,'paint')
    start = top-SEAT*14
    # Measured stations on the arch and under the stem (height, tube depth).
    roof = {
        'sl8': [(28,483,15),(210,514,16),(317,526,18),(359,529,22)],
        'dogma': [(24,496,14),(174,517,16),(271,522,18),(340,524,22)],
        'aeroad': [(40,501,12),(225,520,14),(319,533,18),(358,534,26)],
        'tcr': [(0,470,11),(195,506,11),(310,525,12),(366,531,21)],
        'propel': [(0,481,13),(184,510,13),(310,529,14),(363,534,22)],
        'madone': [(-56,469,13),(90,495,15),(276,522,19),(352,531,27)],
        's5': [(0,486,11),(174,505,13),(297,523,14),(346,520,30)],
        'v4rs': [(38,502,14),(210,523,16),(320,531,17),(366,529,24)],
        'reacto': [(18,487,11),(203,516,12),(310,528,14),(355,532,21)],
        'orca': [(0,477,11),(171,501,11),(318,524,11),(365,529,17)],
        'litening': [(-5,497,11),(151,512,12),(301,527,13),(352,530,20)],
        'factor-one': [(6,487,11),(166,507,13),(285,524,17),(351,535,22)],
        'ostro-vam': [(24,488,9),(170,505,10),(300,520,12),(350,528,17)],
        'monza': [(8,483,10),(171,503,12),(298,520,14),(348,528,21)],
        'o2-vam': [(22,477,5),(179,498,8),(302,516,13),(364,527,18)],
    }[name]
    if profile:
        # Anchor the slope to the new seat cluster while keeping the headset fixed.
        dz = (top.z-BB.z)-SEAT.z*PROFILES[name][0]
        roof = [(x,z+dz*(390-x)/535,d*profile['roof']) for x,z,d in roof]
    shoulder = {'factor-one':12,'ostro-vam':10,'monza':11,'o2-vam':7}.get(name,15)
    # Finish inside the steering barrel. The ONE has a narrower waist
    # behind its external fork, so the last section must recede sooner.
    end = (10,18) if name=='factor-one' else (15,22)
    sculpt(g,[start-X*10, start+X*33+Z*3, *[BB+X*x+Z*z for x,z,d in roof], HEAD-STEER*31],
             [(19,shoulder+2),(17,shoulder),(15,roof[0][2]),(15,roof[1][2]),(16,roof[2][2]),
              (17,roof[3][2]),end],.09)


def stays(g, name, junction, profile):
    supports = []
    for s in (-1,1):
        dropout = REAR+Y*s*75
        # The non-drive chainstay carries the flat-mount pad. The drive
        # side dips behind the crank and wraps around the tyre.
        depth = 14 if name in ('sl8','orca','madone','o2-vam') else 20
        if s==1:
            root = [dropout, dropout+Vector((31,-3,-18)), dropout+Vector((73,-6,-24))]
            sculpt(g,root+[BB+Vector((-191,50,27)), BB+Vector((-89,39,10)), BB+Y*22],
                   [(9,13),(8,11),(8,12),(8,depth),(11,depth+5),(15,27)])
        else:
            # Hold the dropout outside the lockring before narrowing the
            # chainstay between the 32 mm tyre and the inner chainring.
            dropout -= Y*1.5
            sculpt(g,[dropout,dropout+Vector((29,0,-7)),dropout+Vector((72,7,-15)),
                      BB+Vector((-191,-48,27)),BB+Vector((-119,-34,14)),
                      BB+Vector((-82,-29,9)),BB+Vector((-50,-27,6)),BB-Y*21],
                   [(4.8,14),(5.3,12),(7,13),(8,depth),(7,depth+2),
                    (7,depth+4),(7,depth+6),(13,26)])
        end = junction+Y*s*10
        if name=='dogma':
            # Thick upper shoulder, slight asymmetric bend at the tyre and
            # a second, much narrower sweep near the rear axle.
            path = [dropout, BB+Vector((-356,s*68,120)), BB+Vector((-268,s*51,206+s*4)),
                    BB+Vector((-203,s*39,254)),BB+Vector((-154,s*29,301+s*3)),
                    end-X*24-Z*13+Y*s*9,end]
            sizes = [(8,14),(6,9),(6,10),(7,12),(7,13),(9,15),(13,18)]
        else:
            thickness = {'factor-one':14,'ostro-vam':8,'monza':10,'o2-vam':6.5,
                         'sl8':7,'tcr':7.4,'propel':10,'orca':6.8,'s5':16,'reacto':11,
                         'aeroad':12,'litening':11,'v4rs':9,'madone':8}[name]
            path = [dropout,dropout.lerp(end,.19),dropout.lerp(end,.55)+Y*s*4,
                    dropout.lerp(end,.78)+Y*s*9,dropout.lerp(end,.9)+Y*s*8,end]
            sizes = [(7.5,12),(5.7,thickness),(5.8,thickness),(6.3,thickness+.4),
                     (7,thickness+1),(10,thickness+4)]
        if profile:
            for i in range(1,len(path)-1):
                path[i].y += s*profile['flare']*sin(pi*i/(len(path)-1))
                sizes[i] = (sizes[i][0],sizes[i][1]*profile['stay'])
        if name=='factor-one':
            path[-3] += Y*s*11
            path[-2] += Y*s*12
        # Low junctions flatten the stay across the common caliper envelope.
        # Use the steep S5 exit at the axle before blending into the upper stay.
        low = profile and profile['seat'][1] < 350
        if s==1 and (low or name in ('aeroad','s5','reacto','litening','propel','factor-one','monza')):
            # Narrow the inner shoulder above the non-drive dropout to leave
            # room for the rear caliper's trailing cylinder.
            if low or name in ('s5','factor-one'):
                path[1] = dropout+Vector((50,-10,67))
            path.insert(1,dropout+Vector((23,-6,34)))
            sizes.insert(1,(6,8))
        if s==-1:
            sizes[0] = (4.8,12)
            path.insert(1,dropout+Vector((18,1,29)))
            sizes.insert(1,(5,sizes[1][1]))
        sculpt(g,path,sizes,.08)
        # A frame-specific brake bridge must actually end on both stays.
        support = min(curve(path), key=lambda p:abs((p-REAR).length-355))
        supports.append(support)
    return supports


def factor_fork(g, name):
    # Half-arch stations seen from the front and side, in mm. Sweep one
    # continuous section over the tyre, keeping the inner and outer radii
    # smooth where the crown rolls into the two blades. Each row is
    # half-span, fore-aft location, height above BB, half-chord, shell radius.
    profiles = {
        'factor-one': [
            (0,453,433,32,13),(17,453,431,32,13),(35,454,424,33,11),
            (50,456,412,34,8.5),(57,460,396,35,7),(59,466,376,36,6.5),
            (59,482,330,35,6.3),(58,513,244,32,6.1),(56,551,150,25,6.6),(55,578,94,18,7.5)],
        'ostro-vam': [
            (0,437,414,34,14),(14,437,411,34,14),(24,439,404,35,12),
            (30,443,391,35,9),(34,452,369,33,7.8),(37,478,314,30,7.1),
            (40,514,236,27,6.9),(47,553,148,24,7.2),(54,580,92,20,8)],
        'monza': [
            (0,437,414,34,14),(14,437,411,34,14),(24,439,404,33,12),
            (30,444,391,32,9),(33,456,363,31,7.7),(35,480,310,29,7.2),
            (38,514,235,26,7),(46,553,149,22,7.2),(54,579,93,17,8)],
        'o2-vam': [
            (0,436,414,31,14),(12,437,412,30,13),(21,439,406,29,11),
            (27,444,394,27,8),(30,456,368,24,6.8),(33,478,314,20,6.5),
            (38,511,238,17,6.4),(46,554,146,14,6.9),(54,579,90,12,7.8)],
    }
    half = profiles[name]+[(55,FRONT.x,70,12,8)]
    stations = [(-y,x,z,d,r) for y,x,z,d,r in half[:0:-1]]+half
    path = curve([BB+Vector((x,y,z)) for y,x,z,d,r in stations],7)
    sizes = curve([(d,r,0) for y,x,z,d,r in stations],7)
    rows = []
    for i, (p, size) in enumerate(zip(path,sizes)):
        tangent = path[min(i+1,len(path)-1)]-path[max(i-1,0)]
        normal = X.cross(tangent).normalized()
        # Do not rotate the chord across the arch. The leading edge follows
        # the sloping headset seam, while the flat inner face clears the tyre.
        chord = (X+Z*.31).normalized()
        rows.append([p+chord*(size.x*cos(a))+normal*(size.y*sin(a)*(1+.17*cos(a)))
                     for a in (j*tau/48 for j in range(48))])
    g.loft(rows,'paint')
    if name=='factor-one':
        # Bayonet fork: narrow waist, flared shoulders and a short top bridge
        # under the swept cockpit. The stem and the headset share the same axis.
        sculpt(g,[CROWN+STEER*h+Y.cross(STEER)*x for h,x in
                  [(-5,17),(6,25),(16,35),(33,41),(78,43),(124,43),(146,41),(157,34)]],
               [(39,27),(32,30),(20,26),(11,23),(10,23),(11,23),(17,25),(21,30)],.07)
    else:
        g.tube([CROWN-STEER*h for h in (1.8,6,14,21)],
               [(27,34),(29,35),(31,33),(29,31)],'paint',48,Y)
    for s in (-1,1):
        g.rod(FRONT+Y*47*s, FRONT+Y*62*s, 12.8, 'paint', 40)
    return min(path[len(path)//2:],key=lambda p:abs(p.z-FRONT.z-80))


def blades(g, name, profile):
    # A blade section is (above BB, forward of BB, half-depth along the
    # local chord). Both dropouts end at the fixed thru-axle.
    paths = {
        'sl8': [(390,449,27),(320,476,24),(241,510,21),(157,548,17),(95,576,14)],
        'dogma': [(388,447,32),(337,460,32),(287,479,30),(246,508,25),(201,538,20),(135,564,16),(91,580,15)],
        'aeroad': [(385,448,32),(320,475,29),(238,510,26),(156,547,23),(94,576,18)],
        'tcr': [(388,446,24),(310,479,19),(235,512,17),(143,556,14),(91,580,12)],
        'propel': [(388,448,32),(310,481,27),(235,513,22),(143,555,20),(91,580,16)],
        's5': [(387,458,38),(318,485,35),(230,520,32),(145,558,27),(90,581,20)],
        'madone': [(387,448,28),(319,474,25),(235,509,20),(143,553,16),(90,580,13)],
        'v4rs': [(387,445,25),(319,470,23),(240,503,21),(146,548,18),(91,579,14)],
        'reacto': [(390,449,32),(310,480,27),(232,514,24),(149,553,21),(90,580,16)],
        'orca': [(390,449,22),(315,479,19),(240,509,17),(145,553,14),(90,579,12)],
        'litening': [(387,448,35),(309,482,32),(231,516,28),(147,552,23),(90,580,17)],
    }[name]
    g.tube([CROWN-STEER*2, CROWN-STEER*15, CROWN-STEER*32],
           [(29,35),(33,36),(39,32)], 'paint', 40)
    for s in (-1,1):
        pts = [CROWN-STEER*14+Y*s*17]
        sizes = [(17,33)]
        for z,x,d in paths:
            y = 54-(z-70)*.038
            if z>380: y=32
            if profile:
                sweep = sin(pi*(z-70)/345)
                x += profile['rake']*sweep
                y += profile['flare']*sweep
                d *= profile['blade']
            pts.append(BB+Vector((x,y*s,z)))
            sizes.append((8+(z-70)*.014,d))
        sculpt(g, [*pts,FRONT+Y*55*s], [*sizes,(8,11.5)], .11)
        g.rod(FRONT+Y*47*s, FRONT+Y*62*s, 12.8, 'paint', 32)
    return min(curve(pts), key=lambda p:abs(p.z-FRONT.z-80))


def machine_bores(body, axle, *, external=False):
    # The voxel union fills the axle and BB openings. Cut them afterwards,
    # using the same datums as the removable axles, before projecting decals.
    tool = Shape(body.parent)
    tool.rod(axle-Y*96,axle+Y*96,6.2,'paint',48)
    if axle == REAR:
        tool.rod(BB-Y*52,BB+Y*52,20.5,'paint',64)
        # Cut the steering passage after fusion, including the two bearing
        # seats. The ONE has a narrow inner pivot behind its external blade.
        bore = [(-38,15.5),(2,15.5),(34,8.9),(117,8.9),(143,12.4),(154,13.7)] if external else [
            (-38,26.5),(8,26.5),(9,22.5),(46,15.8),(133,15.8),(135,18.7),(155,18.7)]
        tool.tube([CROWN+STEER*h for h,r in bore],[r for h,r in bore],'paint',64,Y)
    cut_bores(body, tool)


def finish(obj, name, fork):
    if name=='ostro-vam':
        from parts.lettering import icon_blue
        icon_blue(obj, fork)
        return
    if name in ('factor-one','monza','o2-vam'):
        return
    if name in ('sl8','aeroad','s5','orca','tcr','propel'):
        return
    if name == 'dogma':
        from parts.lettering import bronze
        bronze(obj, fork)
        return
    point = FRONT+Z*104 if fork else BB+X*48
    normal = (Z-X*.55).normalized() if fork else (X+Z*.63).normalized()
    # Slice the fused surface at the paint lines. Assigning whole triangles
    # would give stair-stepped edges, and separate decals flicker at distance.
    obj.data.materials.append(material('trim'))
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    origin = (point-Vector(obj.parent['origin_mm']))*.001
    for offset in (0, .008, .013):
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces],
            plane_co=origin+normal*offset, plane_no=normal, dist=.000001)
    for face in bm.faces:
        d = (face.calc_center_median()-origin).dot(normal)
        face.material_index = int(d < 0 or .008 < d < .013)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def bottom_bracket(cat):
    g = part(cat, 'bottom-bracket', (0, 176, -73), BB)
    g.ring(BB,Y,16.6,15,57,'ink',48)
    for s in (-1, 1):
        g.ring(BB+Y*s*32,Y,20,15,9,'dark',48,.5)
        g.ring(BB+Y*s*40, Y, 24, 12, 9, 'alloy', 64, 1)
        g.ring(BB+Y*s*44.6,Y,21.8,19.4,1.2,'dark',64)
        g.ring(BB+Y*s*45, Y, 19, 12, 2.5, 'black')
        for i in range(16):
            g.rod(BB+Y*s*37+radial(i*tau/16)*24, BB+Y*s*43+radial(i*tau/16)*24, 1.4, 'dark', 6)
    g.finish()


def build(cat, option=BUILDS['frameset'][0], *, study=False):
    # The web viewer reuses wheel, BB and headset anchors across models.
    # Share the study sections, but reserve size-specific fitting for bike.blend.
    # Only the geometry inherits the family. Keep the model id for its decals.
    name = option['id']
    profile = None
    if title := option.get('study'):
        family, *values = STUDIES[title].split()
        height, join, seat, post, nose, depth = map(int,values[:-1])
        name = family
        option = dict(option,
                      hatch=title.startswith(('Trek Domane SLR','Argon 18 Krypton','BMC Roadmachine','Cannondale Synapse')),
                      split=title in ('Colnago Y1Rs','Lotus Type 136'))
        # Keep the joints buried in the BB and head tube. Increase chord
        # gradually through the free span for the deeper aero profiles.
        down = DOWN[family]
        scale = depth/down[len(down)//2][3]
        # The S5 envelope already reaches the clearance limit of the front tyre.
        chord = min(scale,1) if family=='s5' else scale
        line = [(x,z,w,d*chord) for x,z,w,d in down]
        line[0],line[-1] = down[0],down[-1]
        profile = dict(seat=(height,join,seat,post,nose), down=line,
                       flare=8 if option['brand']=='Lotus' else (depth-26)*.16,
                       blade=1.32 if title=='Specialized Tarmac SL9' else scale**.5, roof=(seat/PROFILES[family][2])**.4,
                       stay=scale**.4, rake=(nose-5)*.35)
    from parts import brakes
    factor = option['brand']=='Factor'
    FINISH['paint'] = (option['paint'], .38, .29)
    FINISH['trim'] = (option['trim'], .46, .31)
    if option.get('axle')=='qr':
        from parts import rim_frames
        return rim_frames.build(cat,option,study=study)
    height, join, seat, post, nose = profile['seat'] if profile else PROFILES[name]
    top = BB+SEAT*height
    junction = BB+SEAT*join
    if name=='factor-one':
        junction -= X*11
    g = part(cat, 'frame', (0, 0, 10), (45, 0, 552))
    head_and_top(g, name, top, nose, profile)
    line = profile['down'] if profile else DOWN[name]
    # Taper both ends of the transition inside the steering barrel. A flat
    # tube cap that reaches the skin leaves a visible shelf under the headset.
    shoulder = [(min(w,23) if z>360 else w,d) for x,z,w,d in line[:-1]]
    tip = (10,18) if name=='factor-one' else (16,22)
    sculpt(g,[BB+X*x+Z*z for x,z,w,d in line[:-1]]+[CROWN+STEER*42],
           shoulder+[tip],.09)

    # The S5 wraps the wheel. The climbing frames leave a straight, thin tube.
    cut = max(0, seat-21)
    tube = [BB-Z*4, BB+SEAT*51+X*(cut*.6), BB+SEAT*124+X*(5+cut),
            BB+SEAT*200+X*(2+cut*.77), BB+SEAT*295, junction]
    sizes = [(32,30),(22,22+cut*.76),(17,18+cut),(15,seat),(15,seat),(17,seat)]
    if name=='factor-one':
        tube[1:5] = [BB+X*x+Z*z for x,z in [(-9,54),(-21,122),(-41,197),(-74,266)]]
        sizes[1:5] = [(24,41),(19,39),(17,36),(15,34)]
    if name == 's5':
        tube[1] = BB+Vector((-4,0,54))
        tube[2] = BB+Vector((-10,0,123))
        tube[3] = BB+Vector((-22,0,191))
        tube[4] += X*6
        sizes[1] = (25,53)
        sizes[2] = (20,48)
    if name in ('aeroad','reacto','s5'):
        # Continue the rear-wheel cutout through the shoulder of the seat tube.
        for i in (1,2,3):
            tube[i] += X*5
    if option.get('split'):
        # Two seat-mast supports leave an open channel over the rear wheel.
        for side in (-1,1):
            sculpt(g,[junction+Y*side*10, junction+X*18+Z*46+Y*side*24,
                      top+X*46-Z*12+Y*side*18,top+X*78-Z*6+Y*side*8],
                   [(12,22),(9,17),(9,15),(12,16)])
        g.tube([top-SEAT*40,top],(17,post+5),'paint',40)
    elif name == 'madone':
        # Each seatstay continues diagonally into the upper tube. Between
        # them an open tunnel passes below the short cantilevered seat mast.
        for side in (-1,1):
            sculpt(g,[junction-SEAT*12+Y*side*13, junction+X*28+Z*31+Y*side*20,
                      top+X*86-Z*15+Y*side*11, top+X*101-Z*8+Y*side*6],
                   [(10,20),(7,14),(8,13),(10,15)])
            g.tube([top-SEAT*33+Y*10*side, top+X*31-Z*33+Y*17*side,
                    junction+X*32+Z*40+Y*side*19], [(8,10),(7,9),(8,12)],'paint',24)
        g.tube([top-SEAT*33, top], (18,post+6), 'paint', 32)
    else:
        tube.append(top)
        sizes.append((18,post+5))
        # An ISP stays with the monocoque during L2. Only its topper slides off.
        if option.get('isp'):
            tube.extend([BB+SEAT*550, BB+SEAT*665])
            sizes.extend([(14,post),(13,post)])
        if name=='o2-vam':
            # The O2's external post slips over a short extension of the frame.
            tube.extend([BB+SEAT*538, BB+SEAT*626])
            sizes.extend([(12,15),(11,13)])
    sculpt(g, tube, sizes,.12)
    g.ring(BB, Y, 31, 22, 72, 'paint', 64, 2)
    supports = stays(g, name, junction, profile)
    shell = g.finish('MESH_frame_monocoque')
    resolution = 1.12 if study else 1.92
    if factor:
        resolution = 1.05 if study else 1.55
    fuse(shell, resolution, smooth_steps=20)
    machine_bores(shell, REAR, external=name=='factor-one')
    finish(shell, name, False)
    from parts.lettering import wordmark
    wordmark(shell, option, line)
    if factor and name!='factor-one':
        from parts.lettering import head_mark
        head_mark(shell,option)
    g = Shape(g.parent)
    for s in [-1, 1]:
        g.ring(REAR+Y*s*75, Y, 17, 6, 9, 'ink', 48, 1)
        g.ring(REAR+Y*s*79.5,Y,11.3,6,1,'alloy',48,.24)
    # Locate the bottle bosses on the finished surface. A fixed offset leaves
    # them floating on slender profiles and buries them in deep aero tubes.
    offset = Vector(g.parent['origin_mm'])
    if name=='monza' or option.get('hatch'):
        # Trace the removable storage hatch against the actual down-tube skin.
        axis = Vector((.67,0,.742))
        outward = Y.cross(axis) * -1
        seam = []
        for i in range(97):
            a = tau*i/96
            p = BB+axis*(214+97*cos(a))+Y*(18*sin(a))+outward*72
            hit, loc, normal, _ = shell.ray_cast((p-offset)*.001,-outward)
            if hit:
                seam.append(offset+loc*1000+normal*.22)
        g.tube(seam,.86,'ink',10)
    for axis in (SEAT, Vector((.718, 0, .696))):
        outward = Vector((axis.z, 0, -axis.x))
        if axis != SEAT:
            outward.negate()
        for distance in (184, 248):
            point = BB+axis*distance+outward*78
            hit, surface, normal, _ = shell.ray_cast((point-offset)*.001, -outward)
            if hit:
                q = offset+surface*1000
                g.rod(q-normal*2, q+normal*2, 4.6, 'dark', 20)
                g.rod(q+normal*2, q+normal*2.8, 3.6, 'alloy', 16)
                g.rod(q+normal*2.8, q+normal*2.95, 1.9, 'ink', 6)
    g.finish()
    from parts.front_derailleur import frame_tab
    frame_tab(g.parent, shell)
    brakes.frame_mount(g.parent, supports)

    g = part(cat, 'fork', (246, 0, -55), (510, 0, 591))
    # A continuous return wall leaves the top of the steerer open in L2.
    if name=='factor-one':
        steerer = [(-7,14),(35,8),(118,8),(169,13.5),(173,14.3),(204,14.3)]
    else:
        steerer = [(-19,25),(0,23),(45,15),(204,14.3)]
    g.lathe(CROWN,STEER,steerer+[(h,r-2.2) for h,r in reversed(steerer)],'carbon',48)
    g.finish('MESH_fork_steerer')
    g = Shape(g.parent)
    anchor = factor_fork(g,name) if factor else blades(g,name,profile)
    fork = g.finish('MESH_fork_blades')
    fuse(fork, 1.0 if study else 1.62, smooth_steps=16 if factor else 10)
    machine_bores(fork, FRONT)
    finish(fork, name, True)
    if factor:
        from parts.lettering import fork_mark
        fork_mark(fork,option)
        if name=='factor-one':
            from parts.lettering import head_mark
            head_mark(fork,option)
    g = Shape(g.parent)
    for s in (-1, 1):
        p = FRONT+Y*55*s
        g.ring(p, Y, 12, 6, 14.6, 'ink', 48, 1)
        g.ring(p+Y*s*7.3,Y,9.8,6,.85,'alloy',48,.18)
    g.finish()
    brakes.fork_mount(g.parent, anchor, high_arch=name=='factor-one')

    g = part(cat, 'headset', (25, 0, 150), HEAD)
    external = name=='factor-one'
    g.ring(CROWN-STEER*1.5,STEER,24 if external else 28,15 if external else 23.6,3,'black',64)
    # Split aerodynamic spacers with a round bore and a forward cable fairing.
    # Both the SL8 and Black Inc stacks land on the same stem mounting plane.
    # Sample a single taper on both sides of each joint, leaving only
    # the small edge bevel visible between removable spacers.
    forward = Y.cross(STEER)
    levels = (0,3,13,21,26) if factor else (0,6,11,21,26)
    for low,high in zip(levels,levels[1:]):
        for side in (0,pi):
            rows = []
            for i in range(33):
                angle = side+.005+(pi-.01)*i/32
                c,s = cos(angle),sin(angle)
                ray = forward*c+Y*s
                row = [HEAD+STEER*low+ray*14.7]
                for h,bevel in ((low,.22),(low+.24,0),((low+high)/2,0),(high-.24,0),(high,.22)):
                    t = (1-h/26)**2
                    width = 21 + (1 if factor else 3)*t
                    depth = 22 + (3 if factor else 2.5)*t
                    outer = forward*(depth*c+max(0,c)**2*(4-1.5*t))+Y*(width*s)
                    row.append(HEAD+STEER*h+outer-ray*bevel)
                rows.append(row+[HEAD+STEER*high+ray*14.7])
            g.loft(rows,'carbon' if factor else 'ink')
    if name!='factor-one':
        g.ring(HEAD-STEER*4,STEER,18.6,14.8,7.9,'alloy',64,.5)
        g.ring(CROWN+STEER*4.5,STEER,26.3,23.4,6.8,'alloy',64,.5)
    g.finish()
    bottom_bracket(cat)
    g = part(cat, 'seatpost', (-87, 0, 198), TOP+SEAT*74)
    if option.get('isp'):
        foot = BB+SEAT*632
        sculpt(g,[foot,foot+SEAT*32,CLAMP+X*5-Z*20,CLAMP-Z*6],
               [(16,27),(16,27),(17,23),(16,17)],.11,'carbon')
        g.tube([foot,foot+SEAT*3],(16.5,27.5),'ink',32)
        q = foot+SEAT*17-X*24
        g.rod(q-Y*12,q+Y*12,6,'ink')
        g.bolt(q-Y*12,Y,4,'steel',-1)
    elif name=='o2-vam':
        foot = BB+SEAT*590
        sculpt(g,[foot,foot.lerp(CLAMP,.40),foot.lerp(CLAMP,.78),CLAMP-Z*6],
               [(14,18),(14,18),(14,20),(16,17)],.10,'carbon')
        g.tube([foot,foot+SEAT*8],(15,19),'ink',40)
        for h in (9,23):
            g.bolt(foot+SEAT*h-X*17,X,3.5,'alloy',-1)
    elif factor:
        width = 7.5 if name=='ostro-vam' else 11
        sculpt(g,[top-SEAT*30,top,top.lerp(CLAMP,.5),top.lerp(CLAMP,.86),CLAMP-Z*6],
               [(width,post)]*3+[(12,post),(16,17)],.12,'trim' if name=='ostro-vam' else 'carbon')
        g.tube([top,top+SEAT*2],(14,post+2),'ink',40)
        for sign in ([-1,1] if name=='monza' else [-1]):
            g.bolt(top+X*sign*(post+2)+Z,Z,3.4,'steel')
    else:
        sculpt(g, [top-SEAT*24, top, BB+SEAT*608, CLAMP+X*17-Z*39, CLAMP+X*4-Z*17, CLAMP-Z*6],
               [(12,post),(12,post),(12,post),(13,post),(14,post+1),(16,17)],.16,'carbon')
        g.tube([top,top+SEAT*2], (16,post+3), 'ink',32)
        g.bolt(top+X*(post+1)+Z*2,Z,3.6,'dark')
    g.finish()
    g = part(cat, 'thru-axle', (0, -242, -75), REAR, direction=(-.45, -1, .22))
    for p, w in [(REAR, 79), (FRONT, 61)]:
        g.ring(p,Y,5.9,3.8,w*2,'alloy',36)
        g.ring(p-Y*(w+1),Y,9.5,5.6,1.4,'alloy',32)
        g.bolt(p-Y*(w+2), Y, 9, 'dark', -1)
        g.tube(thread(p+Y*(w-11), Y, 5.85, 10, 7, 16), .45, 'steel', 5)
    g.finish()
    p = REAR-Y*80
    g = part(cat, 'hanger', (-134, -79, 0), p)
    g.ring(p, Y, 15, 6, 5, 'dark')
    g.ring(p-Y*2.4,Y,12,8.8,1.4,'ink',40)
    eye = REAR+HANGER_EYE
    # Stop the neck in the annulus, before it closes the threaded bore.
    g.tube([p-Z*9,p-X*3-Z*23,eye+X*5+Z*6],[(4,9),(4,8),(4,6)],'dark',24,Y)
    g.ring(eye,Y,10,5,8,'alloy')
    g.tube(thread(eye-Y*3.5,Y,5.1,7,7),.27,'dark',6)
    g.finish()
