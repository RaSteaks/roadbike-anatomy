from math import cos, pi, tau

import bpy

from config import ARM, BUILDS
from lib.anim import move
from lib.geom import O, Y, Shape, cut_bores, radial, thread
from lib.hierarchy import empty, part
from parts.crankset import (arm_mark, finish_crank, crank, chainring, spider, spindle_radius,
                            finished_loft, socket_head, arm_finish, crank_model, carbon_finish, ring_mark)
from parts.groupset import RING_OFFSETS, group_chain


def build(option=BUILDS['groupset'][0]):
    root = empty('Crankset')
    brand = option['brand']
    rival = option['id']=='rival'
    dub = brand=='SRAM' and not rival
    axle = 28.99/2 if dub else spindle_radius(option)
    g = part(root,'crank-arms',(0,-295,10))
    for side in (-1,1):
        crank(g,Y*side*53,side,-ARM*side,option,detail=True)
    carrier = part(root,'crank-spider',(0,-104,0),-Y*48)
    integrated = brand in ('Shimano','Campagnolo')
    spider(carrier,-Y*46,option,detail=True,forging=g if integrated else None)
    finish_crank(carrier)
    arms = g.finish()
    if integrated:
        blend_forging(arms,arm_finish(crank_model(option)))
    # The spindle enters the removable arm from the opposite side on DUB.
    # Bore the casting before fitting the washers, clamp and extractor.
    tool = Shape(g.parent)
    # The drive-side Ultra-Torque fitting is hidden below the carbon face.
    sides = (-1 if dub else 1,)
    for side in (-1,1):
        q = Y*side*65-ARM*side
        tool.rod(q-Y*11,q+Y*11,7.72,'crank-dark-cut',144)
    for side in sides:
        tool.rod(Y*side*35,Y*side*72,11 if rival else axle,'crank-dark-cut',128)
    if brand=='SRAM':
        # The end of the attached arm carries an open spindle bore as well.
        attached = Y if dub else -Y
        tool.rod(attached*36,attached*74,axle-3,'crank-dark-cut',144)
    cut_bores(arms,tool)
    carbon_finish(arms)
    arm_mark(arms,-Y*53,option)
    hardware = Shape(g.parent,'crank-fixing')
    for side in (-1,1):
        out = Y*side
        eye = out*65-ARM*side
        finish = 'crank-green' if brand=='Campagnolo' else 'crank-cut'
        hardware.ring(eye,Y,7.83,6.82,11.64,'crank-dark-cut',144,.22)
        hardware.tube(thread(eye-out*5.4,Y,6.82,side*10.8,9,80),
                      .27,'crank-cut',12)
        hardware.ring(eye+out*5.98,Y,9.18,6.85,1.08,finish,160,.27)
        hardware.ring(eye-out*5.54,Y,8.74,6.86,.85,'crank-facet',144,.21)
    if brand=='Shimano':
        pinch_clamp(hardware)
    elif brand=='SRAM':
        out = -Y if dub else Y
        hardware.ring(-out*61.8,Y,axle+2.2,axle-3,2.1,'crank-dark-cut',144,.55)
        hardware.ring(-out*62.87,Y,axle+1.25,axle-3,.95,'crank-cut' if rival else 'crank-gloss',144,.29)
        radius = 14.5 if dub else 12
        q = out*63
        hardware.ring(q,Y,radius+1.55,9.75,4.3,'crank-black',144,.62)
        hardware.ring(q+out*1.7,Y,radius+.45,9.4,2.8,'crank-graphite',144,.52)
        if dub:
            # The opening is visible through the self-extracting collar.
            hardware.ring(q+out*.75,Y,9.45,5.25,4,'crank-gloss',144,.45)
            hardware.ring(q-out*1.55,Y,8.8,5.25,4.4,'crank-dark-cut',120,.31)
        else:
            socket_head(hardware,q+out*.5,out,9.3,'crank-gloss')
        for i in range(4):
            v = radial(pi/4+i*pi/2)*(radius-.55)
            hardware.rod(q+v+out*3,q+v+out*3.17,.95,'black',32)
    else:
        for side in sides:
            hardware.ring(Y*side*61.25,Y,13.3,9.4,2.8,'crank-dark-cut',144,.48)
    hardware.finish()

    g = part(root,'crank-rings',(0,37,0),-Y*46)
    outer,inner = option['rings']
    _, phases = group_chain(option)
    chainring(g,-Y*RING_OFFSETS[0],outer,option,True,phases[0],detail=True)
    # Bolt-on inner rings separate along the spindle. Both AXS tooth rows
    # share a machined web and must stay together throughout the animation.
    if not dub:
        ring_mark(g.finish(),-Y*RING_OFFSETS[0],option)
        carrier = empty('InnerRing',g.parent,-Y*46)
        move(carrier,'L3_explode',Y*45,2)
        g = Shape(carrier,'crank-inner-ring')
    chainring(g,-Y*RING_OFFSETS[1],inner,option,False,detail=True)
    rings = g.finish()
    if dub:
        ring_mark(rings,-Y*RING_OFFSETS[0],option)

    g = part(root,'crank-axle',(0,315,0))
    if brand=='Campagnolo':
        ultra_torque(g,option['id']=='record')
    else:
        spindle(g,axle,dub,rival)
    g.finish()

    g = part(root,'crank-cups',(0,152,0))
    for side in (-1,1):
        inner = 11 if rival and side==1 else axle
        cup(g,side,inner,brand=='Campagnolo',dub)
    g.finish()
    return root


def blend_forging(arms,finish):
    # Resolve the shoulders and the arm as one continuous skin before
    # machining. Mixing hardware into this volume would close the fine
    # thread roots and soften the edge of the pedal seat.
    from lib.materials import material
    bpy.context.view_layer.objects.active = arms
    arms.select_set(True)
    arms.data.remesh_voxel_size = .00043
    bpy.ops.object.voxel_remesh()
    smooth = arms.modifiers.new('Forged fillets','SMOOTH')
    smooth.factor = .85
    smooth.iterations = 28
    bpy.ops.object.modifier_apply(modifier=smooth.name)
    arms.data.materials.clear()
    arms.data.materials.append(material(finish))
    arms.data.polygons.foreach_set('use_smooth',[True]*len(arms.data.polygons))
    arms.select_set(False)


def pinch_clamp(g):
    along = -ARM.normalized()
    across = Y.cross(along)
    p = Y*53+along*17.4
    # Opposed heads straddle the safety plate across the width of the arm.
    for side in (-1,1):
        out = across*side
        q = p+Y*side*4.6
        g.rod(q-out*14,q+out*14,2.94,'steel',48)
        g.ring(q+out*14.7,out,5.55,2.97,5.8,'crank-black',72,.64)
        g.ring(q+out*17.8,out,5.15,3,.94,'crank-cut',72,.22)
        socket_head(g,q+out*19.4,out,4.85,'crank-graphite')
    g.loft([[p+along*t+across*x+Y*y for x,y in
             ((-16,-1.1),(-17,-.6),(-17,.6),(-16,1.1),(16,1.1),(17,.6),(17,-.6),(16,-1.1))]
            for t in (-3,3)],'black')


def spindle(g,axle,dub,rival):
    out = -Y if dub else Y
    inner = axle-3
    seat = 11 if rival else axle
    # The GXP shoulder stops against the *inboard* face of the left bearing.
    profile = [(-59,inner),(-59,axle+.6),(-58.35,axle+1.25),(-46,axle+1.25),
               (-45,axle),(-32,axle)]
    if rival:
        profile.extend(((31.8,12),(32,11.8),(32,11)))
    profile.extend(((42,seat),(43,seat-.15),(44,seat-.85),(57,seat-.85),
                    (57.5,seat-1.35),(57.5,inner+.4),(57.1,inner)))
    g.lathe(O,out,profile,'crank-gloss' if dub else 'steel',160)
    count = 12 if dub or rival else 22
    # Machine flat-topped splines, tapering to the minor diameter at both ends.
    for j in range(count):
        rows = []
        for d,h in ((43,.18),(43.8,.77),(44.5,1),(56.2,1),(57,.64),(57.3,.23)):
            rows.append([out*d+radial((j+t)*tau/count)*(seat-.95+height*h) for t,height in (
                (-.34,0),(-.28,.48),(-.21,.88),(-.17,.95),(.17,.95),
                (.21,.88),(.28,.48),(.34,0))])
        g.loft(rows,'crank-dark-cut' if dub else 'crank-cut')
    g.tube(thread(out*46,out,inner,10,8,72),.28,'crank-dark-cut',8)
    if dub:
        g.ring(Y*46.8,Y,18.65,axle,6.7,'crank-black',160,.6,tau-.085,.043)
        g.ring(Y*44.1,Y,19.1,axle,.95,'crank-graphite',160,.24,tau-.085,.043)
        q = Y*46.8+radial(0)*18
        axis = radial(pi/2)
        g.rod(q-axis*5,q+axis*5,2.7,'crank-black',48)
        socket_head(g,q+axis*5,axis,2.28,'steel')
    elif not rival:
        cap = empty('PreloadCap',g.parent)
        move(cap,'L3_explode',Y*15,4)
        cover = Shape(cap,'crank-preload')
        cover.ring(Y*57,Y,8.95,6,10,'black',128,.45)
        cover.tube(thread(Y*52,Y,8.96,9,7,64),.3,'crank-graphite',8)
        rows = []
        for i in range(160):
            a = i*tau/160
            bore = 7.95+.88*max(-1,min(1,2.4*cos(8*a)))
            rows.append([Y*d+radial(a)*r for d,r in (
                (61,6),(61,13.2),(61.4,13.6),(63.8,13.6),(64.45,13.1),
                (64.45,bore+.4),(64.05,bore),(61.8,bore),(61.8,6))])
        cover.loft(rows,'crank-black',loop=True)
        cover.rod(Y*60,Y*61.6,6.55,'black',96)
        cover.finish()


def ultra_torque(g,record):
    # Keep both halves under the selectable axle. Additional local travel
    # opens the face coupling only in L3, with the joining bolt between them.
    metal = 'alloy' if record else 'steel'
    for side in (-1,1):
        label = 'drive' if side<0 else 'left'
        half = empty('HalfAxle-'+label,g.parent)
        move(half,'L3_explode',Y*side*33,3)
        shaft = Shape(half,'crank-half-'+label)
        out = Y*side
        rows = []
        for i in range(240):
            a = i*tau/240
            # Matching radial wedges: the two opposed faces share the same
            # world-space height field, with clearance at the lands.
            tooth = .12-side*1.15*max(-1,min(1,1.12*cos(20*a)))
            rows.append([out*d+radial(a)*r for d,r in (
                (tooth+.18,8.1),(tooth,8.35),(tooth,12.24),(tooth+.24,12.5),
                (6,12.5),(7,12.2),(30,12.2),(31,12.5),(54,12.5),(55,13),
                (58,13),(58,9.8),(57.5,9.3),(9,9.3),(9,5.25),(4,5.25),(4,8.1))])
        finished_loft(shaft,rows,('crank-cut','steel','crank-cut')+(metal,)*14,loop=True)
        shaft.ring(out*38,Y,18.4,12.5,7.8,'dark',144,.55)
        for sign in (-1,1):
            q = out*(38+sign*3.95)
            shaft.ring(q,Y,18.35,16.9,.75,'steel',144,.22)
            shaft.ring(q,Y,16.9,14,.5,'black',144,.15)
            shaft.ring(q,Y,14,12.5,.8,'crank-cut',144,.23)
        shaft.finish()
    out = Y if record else -Y
    g.rod(-out*15,out*10,4.72,metal,80)
    g.tube(thread(-out*14.6,out,4.75,11,9,72),.35,'crank-cut',8)
    g.ring(out*10,Y,8.1,4.8,2,'crank-graphite',96,.35)
    socket_head(g,out*12.4,out,7.9,metal)


def cup(g,side,inner,campa,dub):
    out = Y*side
    q = out*36
    bore = 18.55 if campa else inner
    radius = 20.8 if campa else 17.1
    rows = []
    # Cut sixteen tool notches into the cup outline, keeping a continuous
    # lip at the shell face. A smaller bearing seal sits proud on each side.
    for i in range(384):
        a = i*tau/384
        r = 22.1-1.46*max(0,min(1,(cos(16*a)-.19)*1.55))
        rows.append([q+out*d+radial(a)*s for d,s in (
            (-4,bore),(-4,21.55),(-3.7,22.1),(-2.6,22.1),(-2.3,r),
            (4.35,r),(4.86,r-.18),(5.3,r-.67),(5.3,bore))])
    finished_loft(g,rows,('dark','crank-cut','dark','dark','dark',
                          'crank-graphite','crank-dark-cut','dark','dark'),loop=True)
    if not campa:
        g.ring(q+out*5.5,Y,20.2,bore,1.05,'crank-cut',160,.32)
        g.ring(q+out*6.15,Y,19.6,bore,.94,'black',160,.32)
        g.ring(q+out*6.49,Y,inner+1.45,bore,.97,'blue' if dub else 'crank-graphite',160,.26)
    g.ring(q-out*9,Y,radius,bore,10.5,'alloy',160,.4)
    g.tube(thread(q-out*13.86,Y,radius+.05,side*9.55,8,128),.46,'steel',9)
