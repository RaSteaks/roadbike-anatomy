from math import pi, tau, cos, sin
from config import FRONT_FLANGE, FRONT, REAR, BSD, BUILDS, R
from lib.geom import X, Y, Z, radial, arc, thread, Shape
from lib.hierarchy import node


def build(cat, option=BUILDS['wheelset'][0]):
    pieces = {}
    for key, shift, focus in [
        ('rim', (0, -98, 0), REAR), ('hub', (0, -404, 0), REAR),
        ('spokes', (0, 192, 0), FRONT), ('tire', (0, 430, 0), REAR),
        ('tube-valve', (0, 0, -165), FRONT-Z*279), ('rotor-mount', (0, 285, 0), REAR+Y*45),
        ('hub-pawl', (0, -404, 0), REAR), ('hub-shimano', (0, -404, 0), REAR),
        ('hub-enve', (0, -404, 0), REAR), ('hub-onyx', (0, -404, 0), REAR)]:
        pieces[key] = node(cat, key, shift, focus, direction=(.46, -1 if key!='rotor-mount' else 1, .24))
    # The active shell must stay on the shared axle even midway through L2.
    for key in ('hub-pawl','hub-shimano','hub-enve','hub-onyx'):
        pieces[key]['order'] = pieces['hub']['order']
    pieces['rotor-mount']['brake'] = 'disc'
    # Wheel halves have independent carriers so L1 can separate the axles.
    for p, side in [(REAR, 'rear'), (FRONT, 'front')]:
        def section(key):
            return Shape(pieces[key], key+'-'+side)
        g = section('rim')
        depth = option[side]
        base = BSD/2-depth
        width = 17.5 if option['id']=='rapide' and side=='front' else 14
        # Scale the inner fairing, keeping the bead and tyre at the same radius.
        wall = [(0,base),(3,base+depth*.016),(6,base+depth*.07),
                (width*.79,base+depth*.27),(width*.96,base+depth*.46),
                (width,base+depth*.62),(14,312),(13.5,314),(11.5,314),
                (11.5,311),(7,311),(5,308)]
        g.lathe(p, Y, wall+[(-y,r) for y,r in wall[:0:-1]], 'rim', 224)
        for s in (-1, 1):
            g.ring(p+Y*s*14, Y, 311, 309, .55, 'alloy', 160, 0)
            for i in range(3):
                # Follow the rim wall so the paint stays on the tapered section.
                for start, arcsize, finish in ((.49,.17,'dark'),(.68,.024,'edge'),(.72,.012,'alloy')):
                    g.lathe(p, Y, [(s*(14+(width-14)*t+d),312-t*(1+depth*.38))
                             for t,d in ((.24,-.15),(.24,.15),(.99,.15),(.99,-.15))], finish, 10, arcsize, start+i*tau/3)
        g.finish()
        # A machined brake track only belongs on the rim-brake illustration.
        g = Shape(pieces['rim'], 'brake-track-'+side)
        for s in (-1,1):
            g.ring(p+Y*s*14.17, Y, 310, 298, .58, 'alloy', 192, .12)
            for r in (299,303,307):
                g.ring(p+Y*s*14.51,Y,r+.24,r,.11,'steel',160,0)
        g.finish()['brake'] = 'rim'
        g = section('tire')
        # Keep the beads inside the rim lips. Both coloured sidewalls and
        # tread follow the same casing instead of crossing a circular torus.
        casing = [(0,R),(3,338.7),(6,337.8),(9,336),(11.6,333.4),(13,330),
                  (14,325),(13.5,320),(11.3,315),(11.3,311),(8.5,311)]
        g.lathe(p,Y,casing+[(-y,r) for y,r in casing[:0:-1]],'rubber',224)
        for s in [-1, 1]:
            g.lathe(p,Y,[(s*y,r) for y,r in [(11.35,314.3),(11.63,315),(13.8,320),
                    (14.26,325),(13.65,328),(12.9,328),(10.9,314.3)]],'tan',224)
            g.ring(p+Y*s*13.8,Y,322,321.4,.55,'ink',224,0)
            for i in range(56):
                a = i*tau/56
                g.tube([p+radial(a+t)*r+Y*s*y for t,r,y in
                        [(0,330,13),(.008,333.4,11.6),(.018,336,9),(.031,337.8,6)]],
                       [.26,.53,.46,.18],'tread',6)
        g.finish()
        # A rear shell belongs to its own explodable catalogue entry. Axle
        # ends and drivers share the same L2 displacement across all presets.
        g = section('hub')
        front = side=='front'
        w = 50 if front else 71
        if front:
            g.lathe(p,Y,[(-40,8),(-40,14),(-36,17),(-32,17),(-24,13),(-10,11.8),
                           (11,12),(20,16),(24,18),(28,18),(30,15),(30,8)],'carbon',60)
            for y in [-34,FRONT_FLANGE]:
                flange(g,p,y,21,12,False)
            g.ring(p-Y*26,Y,15.1,13,.95,'steel')
        else:
            for style,key in [('zipp','hub-pawl'),('c36','hub-shimano'),('ses','hub-enve'),
                              ('rapide','hub'),('arc','hub'),('onyx','hub-onyx')]:
                shell = Shape(pieces[key],'shell-'+style+'-rear')
                waist = {'zipp':15,'ses':16.5,'c36':13,'rapide':12,'arc':14,'onyx':20}[style]
                shell.lathe(p,Y,[(-23,8),(-23,20),(-21,21),(-16,21),(-12,20),(-5,waist+2),
                            (4,waist),(17,waist),(26,18),(31,18.8),(35,18.8),(39,17),
                            (45,16),(47,16),(47,8)],'ink' if style in ('c36','arc','onyx') else 'carbon',56)
                for y,r,count in [(-18,24,16 if style in ('c36','rapide') else 12),
                                  (32,22,8 if style in ('c36','rapide') else 12)]:
                    flange(shell,p,y,r,count,style not in ('zipp','onyx'))
                for y,r in [(6,waist),(9,waist),(-22,20.8)]:
                    shell.ring(p+Y*y,Y,r+.4,r-.5,1,'blue' if style=='c36' else 'alloy',48)
                shell.finish()['hubStyle'] = style
            for kind,count,end in [('HG',9,64), ('XDR',12,64), ('N3W',8,60), ('HG L2',18,64)]:
                body = Shape(pieces['hub'],'driver-'+kind.replace(' ','')+'-rear')
                body.ring(p-Y*((end+23)/2),Y,15.5,9,end-23,'alloy')
                body.ring(p-Y*25,Y,20,14,4,'dark')
                for i in range(count):
                    length = 8 if kind=='XDR' else end-29
                    span = .2 if i==0 and kind=='HG' else tau*.5/count
                    body.ring(p-Y*(28+length/2),Y,17.2,15,length,'steel',5,.3,span,tau*i/count)
                if kind=='XDR':
                    body.tube(thread(p-Y*37,Y,15.8,8,7,26),.5,'steel',6)
                body.finish()['driver'] = kind
        for sign in (-1, 1):
            g.ring(p+Y*sign*(w+12)/2,Y,9,6,w-12,'dark')
            g.ring(p+Y*sign*(w-4),Y,11,6,7,'alloy')
            g.ring(p+Y*sign*(w-7),Y,11.4,9,1.2,'black')
        g.finish()
        g = section('rotor-mount')
        mount = p+Y*(53 if p == REAR else 36)
        g.ring(mount-Y*2,Y,15.3,9,11,'alloy')
        for j in range(24):
            g.ring(mount-Y,Y,16,15,8,'steel',3,.16,.126,tau*j/24)
        # The separate lockring bears on the outboard face of the rotor.
        g.ring(mount+Y*4.5,Y,20,13.5,3,'ink',64,.45)
        for j in range(12):
            g.ring(mount+Y*4.5,Y,13.7,12.1,2.8,'dark',5,.2,.28,tau*j/12)
        g.finish()
        for asymmetric in ([False] if front else [False,True]):
            g = Shape(pieces['spokes'],'spokes-2to1-rear') if asymmetric else section('spokes')
            suffix = ('2to1-' if asymmetric else '')+side
            nipples = Shape(pieces['spokes'],'nipples-'+suffix)
            bonded = Shape(pieces['spokes'],'bonded-'+suffix)
            for i in range(24):
                # Centre the valve between rim holes without moving the
                # indexed flange seats, including the 16:8 rear pattern.
                a = (i+.5)*tau/24
                drive = i%3!=0 if asymmetric else i%2==1
                # Two crossed groups share the sixteen drive-side seats.
                # The eight opposite spokes run radially on the C36 example.
                if asymmetric:
                    index = 2*(i//3) + i%3-1 if drive else i//3
                    b = tau*(index+(-3 if i%3==1 else 3))/16 if drive else tau*index/8
                else:
                    index = i//2
                    b = tau*(index+(-2 if index%2==0 else 2))/12
                y = (-34 if drive else FRONT_FLANGE) if front else (-18 if drive else 32)
                r = 21 if front else (24 if drive else 22)
                start = p+Y*y+radial(b)*r
                end = p+radial(a)*base
                blade = (.76,1.35 if depth<50 else 1.78)
                g.tube([start,start.lerp(end,.065),end.lerp(start,.08),end],
                       [1.05,blade,blade,1.0],'dark',10,Y)
                g.rod(start-Y*2,start+Y*2,1.45,'steel',8)
                nipples.rod(end.lerp(start,.045),end,2.15,'steel',6)
                bonded.tube([end.lerp(start,.065),end],[(.77,1.45),(1.9,4)],'carbon',6)
            # Internal nipples are concealed by the fairing in the whole wheel.
            for mesh, kind in [(g.finish(),None),(nipples.finish(),'external'),(bonded.finish(),'bonded')]:
                if kind:
                    mesh['nipple'] = kind
                if not front:
                    mesh['lacing'] = '2to1' if asymmetric else 'equal'
        g = section('tube-valve')
        foot = p-Z*base
        g.ring(foot+Z*17,Z,2.85,1.65,36,'ink',24)
        g.ring(foot+Z*.7,Z,5.7,2.8,2.8,'rubber',32)
        g.ring(foot+Z*4,Z,5.1,2.8,3.8,'alloy',12,.5)
        g.tube(thread(foot+Z*6,Z,2.83,23,18,16),.29,'dark',5)
        g.ring(foot+Z*36,Z,3.1,1.4,5,'steel',8)
        g.rod(foot+Z*34,foot+Z*46,1.15,'steel')
        g.ring(foot+Z*42,Z,2.45,1,4,'gold',16)
        g.rod(foot+Z*45,foot+Z*46.5,1.6,'alloy')
        g.finish()


def flange(g,p,y,r,count,straight):
    # Keep the lacing pitch and the flange seats on the same angular datum.
    center = p+Y*y
    if not straight:
        g.ring(center,Y,r+3.6,r-4.5,3.4,'dark',56,.6)
        g.ring(center,Y,r+3.7,r+3,2.2,'alloy',56)
    for i in range(count):
        a = tau*i/count
        if straight:
            g.ring(center,Y,r+2.8,r-4.7,6,'dark',5,.8,3.8/count,a-1.9/count)
        g.ring(center+radial(a)*r,Y,2,1.2,6.2 if straight else 3.6,'alloy',10,0)
