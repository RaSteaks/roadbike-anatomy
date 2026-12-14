"""Crank silhouettes, machined ring faces and bolt details in local millimetres."""
from math import atan2, copysign, cos, pi, radians, sin, tau

import bpy

from config import ARM
from lib.geom import Shape, Y, curve, radial, thread
from lib.materials import FINISH

FINISH.update({
    'crank-green': ('299b78', .46, .26),
    'crank-gloss': ('202325', .55, .22),
    'crank-black': ('2d2e30', .53, .31),
    'crank-graphite': ('46464b', .65, .32),
    'crank-facet': ('56575b', .59, .27),
    'crank-cut': ('b4b7b7', .76, .25),
    'crank-dark-cut': ('555a5a', .67, .32),
    'crank-teeth': ('444848', .71, .28),
    'crank-carbon': ('383a3b', .20, .24),
    'crank-raw-carbon': ('36383a', .14, .33),
})

ARM_ANGLE = atan2(ARM.z, ARM.x)
ARM_SECTIONS = {
    # Each station gives distance along the arm, half-width, half-depth,
    # outward dish and lateral offset. The pedal and spindle centers stay fixed.
    'dura-ace': ((-.105, 4, 4.0, 0, 0), (-.075, 14.5, 7, 0, 0), (-.02, 18.4, 9.5, 0, -.8),
                 (.12, 19.2, 9.6, 2.1, -1.4), (.32, 18.5, 8.5, 5.2, -.8), (.61, 15.2, 6.8, 9.1, .9),
                 (.81, 12.8, 6.2, 11.4, .8), (.915, 11.3, 6.1, 12, .2)),
    'ultegra': ((-.104, 4, 4.0, 0, 0), (-.075, 14, 7.2, 0, 0), (-.02, 17.7, 9, 0, -.5),
                (.13, 18.5, 8.9, 1.6, -.7), (.35, 16.9, 8, 5.2, -1.8), (.59, 14.2, 7.0, 9.2, -1.5),
                (.81, 11.9, 6.2, 11.4, -.9), (.915, 10.6, 6.1, 12, -.2)),
    '105': ((-.103, 4, 4.0, 0, 0), (-.075, 13.8, 7, 0, 0), (-.02, 17.1, 8, 0, 0),
            (.12, 17.7, 8.6, 1.8, -.5), (.35, 16.9, 8.1, 5.4, -.5), (.62, 14.1, 7.1, 9.3, 0),
            (.81, 12.6, 6.1, 11.5, .3), (.915, 11.3, 6.1, 12, .2)),
    'red': ((-.122, 4.8, 4.2, 0, 0), (-.098, 13, 7.2, 0, 0), (-.044, 18, 9, 0, -.4),
            (.08, 19, 8, .4, -.4), (.22, 17.6, 7.6, 2.6, -.5), (.57, 15.2, 6.8, 7.8, 0),
            (.85, 12.7, 6.3, 11.8, 0), (.92, 12.2, 6.05, 12, 0)),
    'force': ((-.113, 4.6, 4.1, 0, 0), (-.092, 12.5, 7.1, 0, 0), (-.035, 18.1, 9.1, 0, -.6),
              (.09, 18.8, 8.7, .8, -.8), (.27, 16.0, 7.2, 3.7, -.9), (.62, 13.8, 6.3, 8.8, -.2),
              (.82, 12.0, 6, 11.6, .2), (.92, 11.5, 6, 12, .1)),
    'rival': ((-.116, 4, 4, 0, 0), (-.086, 13, 7, 0, 0), (-.03, 17.2, 8.5, 0, 0),
              (.12, 17.8, 8.8, .9, 0), (.35, 14.6, 7.4, 5.3, .4), (.62, 12.1, 6.2, 9.5, 0),
              (.82, 10.8, 5.8, 11.5, -.4), (.92, 10.1, 5.8, 12, 0)),
    'record': ((-.104, 5.8, 4.4, 0, -.7), (-.073, 14.8, 7.7, 0, -1.2), (-.02, 18.4, 9.4, 0, -1.4),
               (.105, 21, 9, 1.7, -1.6), (.29, 18.4, 7.8, 5.5, -1.3), (.54, 14.2, 6.9, 8.4, -.3),
               (.78, 11.7, 6.3, 11.4, .8), (.91, 11.6, 6.1, 12, .2)),
    'chorus': ((-.096, 5, 4.8, 0, 0), (-.07, 14, 7.4, 0, -.5), (-.02, 17.5, 8.2, 0, -.8),
               (.12, 19.2, 8.3, 1.7, -1.0), (.29, 17.2, 7.45, 4.9, -.9), (.53, 14.7, 6.9, 8.4, 0),
               (.79, 12.5, 6.3, 11.3, .7), (.91, 11.4, 6.0, 12, .2)),
}

# Separate face, bevel and side-wall stations make the section read as a
# broad forged or moulded surface under grazing light.
ARM_PROFILE = ((-1,-.19), (-.98,.32), (-.88,.65), (-.69,.89), (-.61,.96), (-.43,1),
               (.48,.99), (.65,.94), (.91,.56), (.99,.37), (1,-.21), (.85,-.72), (.55,-.93),
               (-.52,-.93), (-.86,-.70))


def pitch_radius(teeth):
    return 12.7/(2*sin(pi/teeth))


def spindle_radius(option):
    return {'Shimano': 12, 'SRAM': 14.5, 'Campagnolo': 12.5}[option['brand']] if option['id'] != 'rival' else 12


def crank_model(option):
    # The cable and Di2 versions share the same FC-R7100 arm and rings.
    return '105' if option['id'] == '105-di2' else option['id']


def arm_finish(model):
    return {'dura-ace': 'crank-gloss', 'ultegra': 'crank-graphite', '105': 'crank-black',
            'red': 'crank-carbon', 'force': 'crank-carbon', 'rival': 'crank-black',
            'record': 'crank-carbon', 'chorus': 'crank-raw-carbon'}[model]


def arm_mark(mesh, center, option):
    # Follow the convex arm face, including the pronounced dish near the
    # spindle. Project onto the arm itself so the mark moves with it in L3.
    from parts.lettering import project
    model = crank_model(option)
    label, width, height, position = {
        'dura-ace': ('DURA-ACE',68,7.1,.51), 'ultegra': ('ULTEGRA',69,6.6,.50),
        '105': ('105',44,9,.46), 'red': ('RED',34,6.4,.38), 'force': ('FORCE',41,6.3,.44),
        'rival': ('RIVAL',46,6.5,.59), 'record': ('SUPER RECORD',68,5.5,.54),
        'chorus': ('CHORUS',54,6,.53),
    }[model]
    project(mesh,[center,center+ARM],label,'Arial Bold Italic',width,height,position,.18,
            'crank-cut','crank-logo',drive_only=True,resolution=4)


def crank(g, p, side, arm, option, *, detail=False):
    model = crank_model(option)
    outward = side*Y
    across = Y.cross(arm).normalized()
    finish = arm_finish(model)
    flank = 'crank-facet' if model in ('ultegra','force') else 'crank-black'
    trim = 'crank-cut' if model == 'rival' else flank
    pedal = p+arm+outward*12
    along = arm.normalized()
    rows = []
    for t,w,h,d,offset in ARM_SECTIONS[model]:
        # The arm flares into the yoke on the drive side only.
        if model in ('red','force'):
            w += max(0,5.2-abs(t-.07)*7)
        if side < 0 and option['brand'] == 'Campagnolo':
            w += max(0, 13-abs(t)*39)
        if side < 0 and option['brand'] == 'Shimano':
            w += max(0, 7-abs(t-.09)*19)
        w *= (1.0 if side < 0 else .9)+max(0,t)*.51
        if side<0 and option['brand']!='SRAM' and t<0:
            d += 1.15
        rows.append([p+arm*t+across*(offset+w*u)+outward*(d+h*v) for u,v in ARM_PROFILE])
    # The flat end of the arm stops before the open pedal bore.
    rows.append([pedal+across*(w*u)+outward*(6.1*v)-along*8.8 for u,v in ARM_PROFILE])
    loft = sculpted_loft if detail else finished_loft
    loft(g, rows, (flank, flank, flank, finish, finish, finish, finish, trim, trim,
                             flank, 'crank-black', 'crank-black', finish, 'crank-black', 'crank-black'))

    # Asymmetric machined stripe on Rival, twin carbon facets on Force.
    if model in ('rival','force'):
        for sign in ((1,) if model=='rival' else (-1,1)):
            stripe = []
            for i,row in enumerate(rows[2:-1]):
                edge = row[7] if sign>0 else row[4]
                center = (row[5]+row[6])*.5
                width = (.06,.15,.55,.71,.75,.1)[i] if model=='rival' else (.04,.4,.36,.24,.12,.02)[i]
                strip = edge.lerp(center,width)
                stripe.append([edge+outward*.32,strip+outward*.43,strip-outward*.12,edge-outward*.12])
            accent = 'crank-cut' if model=='rival' else 'crank-facet'
            if detail:
                # Keep overlapping decorative strips out of the Exact bore
                # boolean: the two shells intersect along the forged edge.
                strips = Shape(g.parent,'crank-trim')
                sculpted_loft(strips,stripe,(accent,)*4)
                strips.finish()
            else:
                g.loft(stripe,accent)
    rows = []
    segments = 128 if detail else 48
    for i in range(segments):
        a = i*tau/segments
        u = along*cos(a)+across*sin(a)
        radius = 1/max(abs(sin(a))/w,-cos(a)/9.15) if cos(a)<0 else w
        rows.append([pedal+u*r+outward*y for r,y in (
            (6.8,-5.9),(6.8,5.6),(7.7,5.6),(8,6.23),(max(8.25,radius-3),5.92),
            (radius-.65,4.8),(radius,1.8),(radius,-3),(radius-.65,-5.9))])
    if detail:
        # Round the pedal eye into the forged end and retain the flat washer seat.
        for row in rows:
            row.insert(5,row[4].lerp(row[5],.64)+outward*.28)
            row.insert(7,row[6].lerp(row[7],.45)+outward*.34)
            row.append(row[-1].lerp(row[0],.15)-outward*.15)
        finished_loft(g,rows,('crank-dark-cut','crank-cut',flank,finish,finish,finish,
                              flank,flank,'crank-black',flank,finish,finish),loop=True)
    else:
        finished_loft(g,rows,('crank-dark-cut','crank-dark-cut',flank,finish,finish,flank,
                              'crank-black',flank,finish),loop=True)
    g.tube(thread(pedal-outward*5.4,Y,6.78,side*10.8,9,64 if detail else 24),
           .24,'crank-dark-cut',10 if detail else 6)
    if option['brand'] != 'Shimano':
        alloy = 'crank-green' if option['brand']=='Campagnolo' else 'crank-cut'
        g.ring(pedal+outward*6.22,Y,9.55,6.8,.7,alloy,128 if detail else 36,.18)
    # The detail scene fits the fasteners after cutting the spindle bores.
    if detail:
        return
    axle = spindle_radius(option)
    if model in ('red','force','rival'):
        cap = 'crank-cut' if model == 'rival' else 'crank-graphite'
        g.ring(p+outward*8.8,Y,axle+1.5,axle-3,2.85,'crank-black',40,.6)
        g.ring(p+outward*10.0,Y,axle-1.0,6.3,2.45,cap,40,.55)
        g.ring(p+outward*10.3,Y,8.2,4.45,2.45,'crank-gloss',36,.55)
        g.rod(p+outward*10.8,p+outward*11.1,4.8,'black',6)
        for i in range(4):
            q = p+radial(pi/4+i*pi/2)*(axle-3.5)
            g.rod(q+outward*11,q+outward*11.35,1.08,'black',10)
    elif side == 1 and option['brand'] == 'Shimano':
        g.ring(p+outward*7.85,Y,axle+.35,axle-2,2.4,'crank-black',36,.45)
        g.bolt(p+outward*9.05,Y,6.3,'crank-graphite')
        for t in (.055,.129):
            q = p+arm*t+across*13.25
            g.ring(q,across,4,2,1.8,'crank-dark-cut',20,.3)
            g.bolt(q+across*.9,across,2.9,'crank-cut')
    elif side == 1:
        g.ring(p+outward*7.1,Y,axle-2.1,5.2,2,'crank-dark-cut',32,.45)


# Relative angles, inner yoke radius and half-width of the bolt seats.
# Shimano uses the same uneven four-bolt pattern across the three groups.
SPIDERS = {
    'dura-ace': ((55,125,235,305), 28, 9),
    'ultegra': ((55,125,235,305), 29, 10),
    '105': ((55,125,235,305), 30, 10.7),
    'rival': ((0,72,144,216,288), 24, 8.2),
    'record': ((49,131,229,311), 34, 10.5),
    'chorus': ((49,131,229,311), 31, 11),
}


def spider(g, p, option, *, detail=False):
    model = crank_model(option)
    outer = pitch_radius(option['rings'][0])
    if model in ('red','force'):
        if detail:
            direct_mount(g,p)
        else:
            direct_spider(g,p,model,outer)
        return
    angles,root,w = SPIDERS[model]
    bore = spindle_radius(option)
    finish = arm_finish(model)
    shimano = option['brand'] == 'Shimano'
    campa = option['brand'] == 'Campagnolo'
    # Blend the central shell out to the four (or five) shoulders. Its edge
    # follows the bolt pattern so the bays stay rounded between supports.
    rows = []
    segments = 256 if detail else 120
    for i in range(segments):
        a = i*tau/segments
        weight = max(max(0,cos(a-radians(angle)))**12 for angle in angles)
        edge = root+weight*10
        rows.append([p+radial(a+ARM_ANGLE)*r+Y*y for r,y in (
            (bore,2.4),(edge-3,2.4),(edge,-.5),(edge,-7.8),(edge-1,-11.5),
            (edge-3,-13.6),(edge-7,-14.7),(bore,-14.9))])
    if detail:
        g.ring(p-Y*14.8,Y,bore+4,bore,1.3,'crank-graphite',144,.42)
    g.loft(rows,finish,loop=True)
    for angle in angles:
        a = ARM_ANGLE+radians(angle)
        along,across = radial(a), radial(a+pi/2)
        # Each row runs across the raised ridge, down the sloping shoulders
        # and back under the arm. The seam at 49 mm belongs to the ring.
        sections = [(root-5,root*.46,12,0), (root,root*.47,13.6,0),
                    (root+5,w+2,14.25,0), (42,w,13.2,0)]
        if shimano:
            sections.extend(((48.5,w,12.6,0),(49,w-.45,12.2,0)))
        elif campa:
            # Super Record sweeps a carbon wing along the machined rim.
            sweep = 0
            if model=='record':
                sweep = 1 if angle in (49,229) else -1
            sections.extend(((52,w,11.5,0),(59,w+2,10.5,sweep*2),
                             (outer-23,w+3,10.3,sweep*6),(outer-16,w+5+abs(sweep)*7,9.7,sweep*11)))
        else:
            sections.extend(((50,w,10,0),(58,w,9.4,0),(63,w,8,0)))
        if detail and shimano:
            # A thinner inboard ear carries the fixing screw behind the ring fairing.
            outline = [(45,-w+1),(55,-w+1)]
            outline.extend((55+(w-1)*cos(t*pi/32),(w-1)*sin(t*pi/32)) for t in range(-15,17))
            outline.append((45,w-1))
            g.plate(p,[outline,circle(3.5,48,55)],-1.85,1.85,finish,.48,
                    frame=(along,across))
        shoulder(g,p,along,across,sections,finish,shimano,detail=detail)
        if detail:
            for radius in BOLT_RADII.get(model,(55,)):
                boss = p+along*radius
                g.ring(boss+Y*3,Y,6.25,3.5,6.4,'crank-graphite',72,.55)
                socket_head(g,boss+Y*6.15,Y,5.2,'crank-dark-cut',star=True)
                if model=='rival' and angle:
                    g.ring(boss-Y*9.3,Y,6.4,3.5,3.5,'crank-black',72,.55)
                    socket_head(g,boss-Y*10.8,-Y,5.2,'crank-cut')
            continue
        boss = p+along*(48 if model=='record' else 55)
        g.ring(boss+Y*3,Y,6.35,3.3,5.7,'crank-black',24,.7)
        g.bolt(boss+Y*6,Y,4.15,'crank-dark-cut')
        if model in ('chorus','rival'):
            g.ring(boss-Y*9.4,Y,6.5,3.1,4,'crank-black',24,.65)
            g.ring(boss-Y*11.2,Y,5.1,3.2,1.15,'crank-dark-cut',24,.28)
            g.rod(boss-Y*10,boss-Y*11.6,3.5,'black',6)


def shoulder(g,p,along,across,sections,finish,ridge, *, detail=False):
    rows = []
    for r,w,h,offset in sections:
        # Raised facets meet in a narrow spine on the hollow forgings.
        top = max(1.4,8.3-.088*r) if ridge else w*.64
        base = 2 if r<59 else -1.75
        c = p+along*r+across*offset
        rows.append([c+across*x+Y*y for x,y in (
            (-w,base-1),(-w,-h*.51),(-w*.90,-h*.66),(-top-.65,-h+.32),
            (-top,-h),(top,-h),(top+.65,-h+.32),(w*.90,-h*.66),
            (w,-h*.51),(w,base-1),(w-1.6,base),(-w+1.6,base))])
    side = 'crank-graphite' if ridge else finish
    edge = 'crank-facet' if ridge else side
    loft = sculpted_loft if detail else finished_loft
    loft(g,rows,('crank-black',finish,finish,edge,side,edge,finish,
                          finish,'crank-black','crank-black',finish,'crank-black'))


def direct_spider(g,p,model,outer):
    red = model=='red'
    face = 'crank-cut' if red else 'crank-gloss'
    g.lathe(p,Y,[(3,14.5),(3,39),(1,43),(-6.4,45),(-9.6,44),(-10,42),(-10,14.5)],'crank-black',96)
    g.ring(p-Y*9.1,Y,45,42.8,2.6,face,88,.55)
    for i in range(8):
        mount = p+radial((i+.5)*tau/8)*24
        g.bolt(mount+Y*3.1,Y,2.65,'crank-cut')
    # The four elongated AXS windows are tangent to the meter, not radial
    # spokes. Keep the black webs visible through the milled outer faces.
    for i in range(4):
        a = ARM_ANGLE+radians(24+i*90)
        along,across = radial(a),radial(a+pi/2)
        rows = []
        for j in range(48):
            q = j*tau/48
            x = copysign(abs(cos(q))**.45,cos(q))
            z = copysign(abs(sin(q))**.47,sin(q))
            t = (1+x)/2
            # Terminate each rail on the circular tooth land.
            height = 48+z*11.3
            end = ((outer-6.8)**2-height**2)**.5
            frame = along*(-8+t*(end+8))+across*(height-5*(1-t)**5)
            height = 48+z*(5.3 if red else 4.8)
            end = ((outer-11.3)**2-height**2)**.5
            window = along*(7+t*(end-7))+across*height
            rows.append([p+Y*d+window.lerp(frame,f) for d,f in (
                (-8.65,0),(-9.5,.12),(-9.5,.84),(-8.65,1),(-2.1,1),(-1.5,.86),(-1.5,.10),(-2.3,0))])
        finished_loft(g,rows,('crank-dark-cut',face,face,'crank-black','crank-graphite',
                              'crank-black','crank-black','crank-black'),loop=True)
        for x in (4,37):
            q = p+along*x+across*42
            g.rod(q-Y*3,q+Y*4,3.8,'crank-black',12)


def chainring(g, p, teeth, option, outer, phase=0, *, detail=False):
    r = pitch_radius(teeth)
    model = crank_model(option)
    direct = model in ('red','force')
    shimano = option['brand']=='Shimano'
    # Keep the tooth pitch and roller phase shared by the chain and cassette.
    if detail:
        profiled_teeth(g,p,r,teeth,phase,outer,direct)
    else:
        rows = []
        for i in range(teeth):
            for t,h in ((.05,-3.45),(.19,-3.1),(.28,-2.2),(.39,1.64),(.47,2.6),
                        (.58,2.45),(.68,1.4),(.77,-1.85),(.88,-3.1)):
                u = radial(phase+tau*(i+t)/teeth)
                tip = r+h
                rows.append([p+u*s+Y*d for s,d in ((r-7,-.92),(tip-.46,-.92),(tip,-.43),
                                                    (tip,.43),(tip-.46,.92),(r-7,.92))])
        g.loft(rows,'crank-cut' if direct and outer else 'crank-teeth',loop=True)
    if not outer:
        if direct:
            slotted_inner_ring(g,p,r,teeth,detail=detail)
        elif detail:
            inner_mounts(g,p,r,model)
        else:
            g.lathe(p,Y,[(-.85,r-5),(-1.55,r-6.5),(-1.55,r-12.8),(-1,r-13.6),
                         (1.4,r-13.6),(1.55,r-6.5),(.85,r-5)],'crank-teeth',teeth*3)
            g.ring(p-Y*1.5,Y,r-9.2,r-10.2,.6,'crank-black',teeth*3,.13)
        return

    mat = arm_finish(model) if shimano else 'crank-black'
    band = {'dura-ace':26, 'ultegra':28, '105':26, 'rival':29, 'record':21, 'chorus':24,
            'red':25, 'force':25}[model]
    lip = 'crank-cut' if model=='red' else 'crank-dark-cut'
    rows = []
    segments = teeth*(10 if detail else 4)
    for i in range(segments):
        a = i*tau/segments
        root = r-band
        if shimano:
            root -= 1.6*cos(a-ARM_ANGLE)**2
        profile = ((r-5,-.78),(r-6.6,-1.25),(r-8.8,-2.55),(r-10,-2.7),
                   (r-11,-2.5),(r-11.8,-2.3),(root+4,-4.2),(root+1.8,-4.1),
                   (root,-2.9),(root,.55),(root+2,1.58),(r-10,1.78),(r-6,.83))
        rows.append([p+radial(a)*s+Y*y for s,y in profile])
    finished_loft(g,rows,(lip,lip,lip,mat,'crank-black',mat,mat,'crank-graphite','crank-black',
                          mat,mat,'crank-dark-cut','crank-teeth'),loop=True)
    if detail and direct:
        direct_web(g,p,r,model,option['rings'][1])
    if detail and model in BOLT_RADII:
        for angle in SPIDERS[model][0]:
            a = ARM_ANGLE+radians(angle)
            radius = BOLT_RADII[model][1]
            # Unlike a shared Shimano fixing, the outer ring has its own
            # set of through bores on tabs beneath the carbon extensions.
            tab = [(r-band+5,15),(r-band,10),(radius,7.5)]
            tab.extend((radius-7.5*sin(pi*i/32),7.5*cos(pi*i/32)) for i in range(1,33))
            tab.extend(((r-band,-10),(r-band+5,-15)))
            g.plate(p,[tab,circle(4,48,radius)],-1.9,1.9,mat,.5,
                    frame=(radial(a),radial(a+pi/2)))
    if shimano or model=='rival':
        angles,_,w = SPIDERS[model]
        for angle in angles:
            a = ARM_ANGLE+radians(angle)
            if shimano:
                sections = ((49.15,w,12.3,0),(50,w+.4,12.55,0),(58,w+1.1,12,0),
                            (r-34,w+4,11.3,0),(r-28,w+8,10.3,0),
                            (r-23,w+14,9.2,0),(r-15,w+6,6.9,0),(r-13,5,5.7,0))
            else:
                sections = ((50,w-2,8,0),(55,w,8.2,0),(66,w+2,8.3,0),
                            (r-24,w+12,8.1,0),(r-14,w+20,7,0))
            shoulder(g,p+Y*4,radial(a),radial(a+pi/2),sections,mat,shimano,detail=detail)
    if model=='rival':
        for angle in SPIDERS[model][0]:
            a = ARM_ANGLE+radians(angle)
            rows = []
            steps = 64 if detail else 18
            for i in range(steps+1):
                t = i/steps
                radius = 2.5+5.6*sin(pi*t)**.5
                u = radial(a+(t-.5)*.61)
                rows.append([p+u*(r-18+x)+Y*d for x,d in (
                    (-radius,-4.39),(-radius+.36,-4.54),(-radius+.74,-4.35),
                    (radius-.74,-4.35),(radius-.36,-4.54),(radius,-4.39),
                    (radius,-2),(-radius,-2))])
            finished_loft(g,rows,('crank-graphite',mat,'crank-gloss',mat,'crank-graphite',mat,mat,mat))
    if direct:
        # The main ring has a recessed track between the tooth land and
        # the silvery milled bridges (black anodising on Force).
        g.ring(p-Y*4,Y,r-11.6,r-20.2,1.45,'crank-graphite',segments if detail else teeth*3,.55)
    if detail:
        shift_gates(g,p,r,teeth,phase)
        return
    # Low, widely spaced shift features on the back of the large ring.
    for a in (ARM_ANGLE+.31,ARM_ANGLE+2.18,ARM_ANGLE+3.42,ARM_ANGLE+5.21):
        q = p+radial(a)*(r-9.8)
        g.rod(q-Y*2.9,q+Y*3.7,1.4,'crank-cut',12)
        track = [(r-16,a-.16,1.0),(r-15,a-.14,1.6),(r-11,a-.028,2.1),(r-10,a,1.6)]
        g.loft([[p+radial(t)*s+Y*y+radial(t+pi/2)*width
                 for y,width in ((d-.4,-1.5),(d-.4,1.5),(d+.4,1),(d+.4,-1))]
                for s,t,d in track],'crank-dark-cut')


def slotted_inner_ring(g,p,r,teeth, *, detail=False):
    segments = teeth*(7 if detail else 3)
    g.lathe(p,Y,[(-.85,r-5),(-1.8,r-7),(-1.4,r-10),(1.8,r-10),(1.85,r-7),(.85,r-5)],'crank-black',segments)
    g.ring(p+Y*.35,Y,r-23,r-27,3.2,'crank-black',segments,.55)
    for i in range(16):
        a = i*tau/16+ARM_ANGLE
        rows = []
        for s,w,b in ((r-24,6.3,0),(r-21,3.1,.06),(r-12,2.7,.16),(r-9,5.6,.22)):
            u,v = radial(a+b),radial(a+b+pi/2)
            rows.append([p+u*s+v*(w*x)+Y*y for x,y in ((-1,-.9),(-.72,-1.48),(.72,-1.48),
                                                        (1,-.9),(1,1.4),(.65,1.93),(-.65,1.93),(-1,1.4))])
        if detail:
            sculpted_loft(g,rows,('crank-black',)*8)
        else:
            g.loft(rows,'crank-black')


# Inner and outer fixing radii for the compact sets in builds.json.
# Campagnolo technical manual 12s/13s Rev. 07, §1: 112/145 is the older
# Record pattern, not Super Record Wireless or the 48/32 Chorus.
BOLT_RADII = {'record': (44,60.5), 'chorus': (48,61.5)}


def sculpted_loft(g,rows,finishes):
    # Interpolate along the forging, but only fillet each corner across
    # the section. A full spline around the perimeter bows the flat facets.
    paths = [curve(column,6) for column in zip(*rows)]
    rounded = []
    for row in zip(*paths):
        section = []
        for i,b in enumerate(row):
            a = b.lerp(row[i-1],.17)
            c = b.lerp(row[(i+1)%len(row)],.17)
            for t in (0,.33,.67,1):
                section.append(a.lerp(b,t).lerp(b.lerp(c,t),t))
        rounded.append(section)
    strips = [strip for i,mat in enumerate(finishes) for strip in (finishes[i-1],mat,mat,mat)]
    finished_loft(g,rounded,strips)


def socket_head(g,p,axis,r,finish,*,star=False):
    # A recessed six-lobe or hex drive with a chamfered mouth and dark floor.
    rows = []
    for i in range(72):
        a = tau*i/72
        ray = radial(a,axis)*r
        socket = .44+.068*cos(6*a) if star else .43/cos((i%12-6)*pi/36)
        rows.append([p+ray*w+axis*(r*h) for w,h in (
            (socket,-.2),(.91,-.2),(.99,-.14),(1,-.08),(1,.14),(.98,.21),
            (.91,.27),(.84,.29),(socket+.06,.29),(socket,.23))])
    finished_loft(g,rows,(finish,)*7+('crank-facet','crank-cut','crank-dark-cut'),loop=True)
    g.rod(p-axis*r*.22,p-axis*r*.09,r*.54,'black',48)


def circle(radius,n,x=0,z=0):
    return [(x+radius*cos(tau*i/n),z+radius*sin(tau*i/n)) for i in range(n)]


def direct_mount(g,p):
    # The eight fasteners surround the DUB spindle on the back of the
    # crank flange. The entire windowed web leaves with the two rings.
    holes = [circle(30,192),circle(14.55,128)]
    for i in range(8):
        a = ARM_ANGLE+(i+.5)*tau/8
        q = radial(a)*23
        holes.append(circle(2.65,36,q.x,q.z))
        g.rod(p+q-Y*10,p+q+Y*4,2.45,'crank-dark-cut',36)
        g.ring(p+q+Y*3.35,Y,4.4,2.45,1,'crank-graphite',48,.28)
        socket_head(g,p+q+Y*4.35,Y,3.62,'crank-cut',star=True)
    g.plate(p,holes,-11,-6.2,'crank-black',.72)
    g.ring(p-Y*11,Y,22,14.55,2,'crank-graphite',144,.55)


def direct_web(g,p,r,model,teeth):
    red = model=='red'
    face = 'crank-cut' if red else 'crank-gloss'
    mount = [circle(15,128)]
    for i in range(8):
        a = ARM_ANGLE+(i+.5)*tau/8
        q = radial(a)*23
        mount.append(circle(2.7,36,q.x,q.z))
    loops = [circle(r-21,288),*mount]
    # Swept windows milled through one annulus. A second contour picks
    # out the cutting bevel against the darker wall on each opening.
    for i in range(4):
        a = ARM_ANGLE+radians(24+i*90)
        loop, rows = [], []
        for j in range(96):
            t = j*tau/96
            x = copysign(abs(cos(t))**.56,cos(t))
            z = copysign(abs(sin(t))**.56,sin(t))
            contour = []
            for b in (0,.65,1.6):
                radius = 48+z*((12 if red else 10)+b)+4*x
                u = radial(a+x*(.57+b/48)+.21*z)
                contour.append(u*radius)
            q,mid,edge = contour
            loop.append((q.x,q.z))
            rows.append([p+s+Y*d for s,d in ((q,-1.1),(mid,-2.36),(edge,-2.36),
                                             (edge,-1.75),(mid,-1.5))])
        loops.append(loop)
        finished_loft(g,rows,('crank-dark-cut',face,face,face,face),loop=True)
    g.plate(p,loops,-2.2,2.2,face,.65)
    # The rear boss carries the same through-holes as the front face.
    g.plate(p,[circle(31,192),*mount],2,7.25,'crank-black',.48)
    g.ring(p-Y*2.2,Y,32,29.7,.9,'crank-graphite',192,.32)
    # Tie the small ring's slotted web into the same blank.
    inner = pitch_radius(teeth)
    g.ring(p+Y*4,Y,inner-23.2,inner-26.8,7.5,'crank-black',192,.58)


def inner_mounts(g,p,r,model):
    angles = [ARM_ANGLE+radians(a) for a in SPIDERS[model][0]]
    radius = BOLT_RADII[model][0] if model in BOLT_RADII else 55
    edge = []
    for i in range(320):
        a = tau*i/320
        weight = max(max(0,cos(a-b))**30 for b in angles)
        bore = r-12-(r-12-radius+7.8)*weight
        edge.append((bore*cos(a),bore*sin(a)))
    loops = [circle(r-5.5,320),edge]
    for a in angles:
        q = radial(a)*radius
        loops.append(circle(3.95,48,q.x,q.z))
        g.ring(p+q+Y*1.52,Y,6.15,4,.65,'crank-dark-cut',64,.2)
    g.plate(p,loops,-1.5,1.5,'crank-teeth',.48)
    g.ring(p-Y*1.5,Y,r-9.2,r-10.2,.6,'crank-black',256,.13)


def gate_teeth(teeth,phase):
    # Snap the four pickup stations to the chain pitch, including on the
    # odd 45T ring. Relief is cut into the teeth immediately before a pin.
    return [round((ARM_ANGLE+a-phase)*teeth/tau)%teeth for a in (.31,2.18,3.42,5.21)]


def profiled_teeth(g,p,r,teeth,phase,outer,direct):
    gates = gate_teeth(teeth,phase) if outer else []
    relief = {(gate-1)%teeth for gate in gates}
    # Roller pocket, steep working flank and a rounded, asymmetric crest.
    # The two chamfers narrow towards the root to preserve the roller seat.
    profile = ((0,-3.82),(.07,-3.73),(.135,-3.45),(.19,-3.04),(.235,-2.5),
               (.27,-1.88),(.302,-1.04),(.336,.12),(.375,1.34),(.41,2.03),
               (.448,2.44),(.49,2.62),(.536,2.64),(.575,2.57),(.612,2.29),
               (.647,1.8),(.68,.98),(.717,-.44),(.749,-1.69),(.78,-2.37),
               (.82,-2.97),(.87,-3.42),(.93,-3.72))
    rows = []
    for i in range(teeth):
        cut = 1.25 if i in relief else .46*int(i in gates)
        for t,h in profile:
            u = radial(phase+tau*(i+t)/teeth)
            crown = max(0,(h+2)/4.65)
            tip = r+h-crown*cut
            back = .38+crown*(1.32 if i in gates else .5)
            rows.append([p+u*s+Y*d for s,d in (
                (r-7,-.87),(r-4.85,-.92),(tip-.62,-.92),(tip-.36,-.83),
                (tip-.09,-.57),(tip,-.34),(tip,.29),(tip-.11,.5),
                (tip-back*.76,.85),(tip-back,.92),(r-4.86,.92),(r-7,.87))])
    face = 'crank-cut' if direct and outer else 'crank-teeth'
    finished_loft(g,rows,(face,face,'crank-dark-cut','crank-cut','crank-cut','crank-teeth',
                          'crank-cut','crank-dark-cut',face,face,face,face),loop=True)


def shift_gates(g,p,r,teeth,phase):
    for gate in gate_teeth(teeth,phase):
        a = phase+tau*(gate+.5)/teeth
        q = p+radial(a)*(r-9.8)
        g.lathe(q,Y,[(-3.2,.5),(-3.2,1.45),(-2.94,1.92),(-2.46,2.05),
                     (1.85,2.05),(2,1.68),(3.72,1.68),(4,1.44),(4,.5)],'crank-cut',64)
        g.rod(q-Y*3.05,q+Y*3.78,.56,'crank-dark-cut',32)
        for bias in (0,.105):
            rows = []
            for j in range(25):
                t = j/24
                angle = a-.23*(1-t)-bias
                u = radial(angle)
                radius = r-19+9*t*t-4*bias
                height = 1.94+1.98*sin(pi*t*.78)
                w = .7+1.13*sin(pi*t)
                rows.append([p+u*(radius+s)+Y*d for s,d in (
                    (-w,1.25),(-w,height-.42),(-w+.35,height),(w-.35,height),
                    (w,height-.42),(w,1.25))])
            finished_loft(g,rows,('crank-black','crank-dark-cut','crank-cut',
                                  'crank-dark-cut','crank-black','crank-black'))
    # Chain catcher on the outboard face, hidden behind the drive arm.
    q = p+radial(ARM_ANGLE)*(r-8)
    g.ring(q-Y*3,Y,3,1.5,1.6,'crank-dark-cut',64,.36)
    g.rod(q-Y*3,q-Y*9,1.85,'crank-cut',48)


def finished_loft(g, rows, finishes, loop=False):
    """Material strips follow the actual chamfer on a batched loft."""
    start = len(g.faces)
    g.loft(rows,finishes[0],loop=loop)
    for finish in finishes:
        if finish not in g.keys:
            g.keys.append(finish)
    order = [g.keys.index(finish) for finish in finishes]
    for i in range(len(rows) if loop else len(rows)-1):
        first = start+i*len(order)
        g.indices[first:first+len(order)] = order


def finish_crank(g):
    obj = g.finish()
    carbon = [mat for mat in obj.data.materials if mat.name in ('RBA.crank-carbon','RBA.crank-raw-carbon')]
    if not carbon:
        return obj
    # A small repeatable map reproduces low-contrast unidirectional resins.
    # Use a stable surface scale so the same finish carries across L3 parts.
    uv = obj.data.uv_layers.new(name='Carbon')
    for loop in obj.data.loops:
        co = obj.data.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (co.x/.081,co.z/.081)
    image = bpy.data.images.get('RBA Crank Carbon')
    if image is None:
        size = 128
        image = bpy.data.images.new('RBA Crank Carbon',size,size,alpha=False)
        pixels = []
        for j in range(size):
            z = tau*j/size
            for i in range(size):
                x = tau*i/size
                tone = .184+.027*sin(3*x+7*z+.9*sin(3*z-2*x))*sin(x-5*z)
                tone += .016*sin(17*x+9*z)*sin(9*x-3*z)+.004*sin(41*x-33*z)
                pixels.extend((tone,tone,tone*1.013,1))
        image.pixels.foreach_set(pixels)
        image.pack()
    for mat in carbon:
        nodes = mat.node_tree.nodes
        if nodes.get('Carbon') is None:
            texture = nodes.new('ShaderNodeTexImage')
            texture.name = 'Carbon'
            texture.image = image
        # Built-in node names are localized in an interactive Blender session.
        shader = next(node for node in nodes if node.type == 'BSDF_PRINCIPLED')
        mat.node_tree.links.new(nodes['Carbon'].outputs['Color'], shader.inputs['Base Color'])
    return obj
