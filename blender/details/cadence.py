"""Reusable, unbranded moving parts for Cadence Lab.

Each empty is at its own rotation centre. The browser places the parts and
builds the toothed rings from the requested counts, including custom ones.
"""
from math import pi, tau
from config import ARM, BUILDS
from details import chain
from lib.geom import O, X, Y, Z, Shape, Vector, radial
from lib.hierarchy import empty
from lib.materials import FINISH
from parts import crankset, rear_derailleur, wheelset

FINISH.update({
    'lab-anodized': ('146ae0', .48, .25),
    'lab-edge': ('82c9fc', .38, .27),
    'lab-alloy': ('97a1ac', .78, .34),
    'lab-nickel': ('84929f', .80, .29),
    'lab-inner': ('424f5f', .70, .36),
    'lab-carbon': ('232c37', .48, .28),
    'lab-chamfer': ('4a5968', .68, .26),
})


def blank(root, name):
    anchor = empty('LAB_'+name, root)
    anchor['labPart'] = name
    return Shape(anchor, 'lab-'+name)


def cranks(root, kit):
    g = blank(root, 'crank')
    g.ring(O, Y, 12, 8, 119, 'alloy', 64)
    for side in (-1, 1):
        crankset.crank(g, Y*side*53, side, -ARM*side, kit)
    # Flush blue washer at the pedal eye, and a machined preload cap.
    g.ring(ARM-Y*71.5, Y, 10.4, 7, .94, 'lab-anodized', 64)
    g.ring(ARM-Y*72, Y, 8.1, 7, .25, 'lab-edge', 64)
    g.lathe(O, Y, [(-41, 11), (-41, 19), (-45, 23), (-53, 24), (-57, 22),
                   (-61, 16), (-62, 12), (-62, 10), (-58, 10)], 'crank-gloss', 96)
    g.ring(-Y*62.5, Y, 11.5, 7.7, 1.45, 'crank-graphite', 64)
    g.ring(-Y*63.24, Y, 10.6, 10.17, .25, 'crank-dark-cut', 64)
    g.bolt(-Y*62.9, Y, 7.8, 'crank-black', -1)
    g.finish()
    cups = blank(root, 'cups')
    for side in (-1, 1):
        cups.ring(Y*side*35, Y, 21, 12.1, 7, 'lab-chamfer', 72, .85)
        cups.ring(Y*side*39, Y, 17.6, 12.1, 1.6, 'rubber', 64)
    cups.ring(O, Y, 18, 16, 66, 'lab-carbon', 64)
    cups.finish()

    # The tooth row stays in real pitch units. Only this unbranded, four-arm
    # support follows the size of the web inside the outer ring.
    g = blank(root, 'spider')
    for i in range(4):
        angle = i*pi/2+.066
        along, across = radial(angle), radial(angle+pi/2)
        sections = [(15, 11, 9), (22, 12, 8.8), (34, 10, 7.4), (48, 9, 6.4),
                    (59, 10, 6.6), (68, 13, 5.8), (76, 17, 4.1), (84, 19, 2.7)]
        rows = []
        for distance, width, height in sections:
            center = along*distance
            rows.append([center+across*(s*width)-Y*h for s, h in
                         ((-1, .5), (-.98, height*.54), (-.8, height*.9), (-.53, height),
                          (.55, height), (.88, height*.74), (1, height*.4), (1, .5))])
        crankset.finished_loft(g, rows, ('crank-black', 'lab-chamfer', 'crank-gloss',
                             'crank-gloss', 'crank-graphite', 'lab-chamfer', 'crank-black', 'crank-black'))
        seat = along*54-Y*6.6
        g.ring(seat, Y, 6.2, 3.55, 1.5, 'crank-dark-cut')
        g.bolt(seat-Y*.9, Y, 4.5, 'crank-cut', -1)
    g.finish()


def wheel(root):
    # Keep the atlas tyre section, valve and actual spoke crossings for
    # the whole-wheel view. Close views use an unobtrusive wire outline.
    g = blank(root, 'wheel')
    wall = [(0, 269), (4, 270), (8, 272), (11.5, 277), (13.7, 285),
            (14.2, 299), (14, 312), (13.5, 314), (11.5, 314), (11.5, 311), (6, 308)]
    g.lathe(O, Y, wall+[(-w,r) for w,r in wall[:0:-1]], 'rim', 192)
    for side in (-1, 1):
        g.ring(Y*side*14.1, Y, 310, 308.6, .48, 'lab-chamfer', 192, 0)
        g.ring(Y*side*14.2, Y, 308, 288, .55, 'lab-anodized', 18, .15, .089, -pi/2-.0445)
        g.ring(Y*side*14.4, Y, 308, 288, .35, 'lab-edge', 6, .1, .012, -pi/2+.058)
    for i in range(24):
        angle = (i+.5)*tau/24
        tip = radial(angle)*270
        foot = radial((i//2+(2 if i%4 < 2 else -2))*tau/12)*21+Y*(-19 if i%2 else 29)
        g.tube([foot, foot.lerp(tip, .06), foot.lerp(tip, .94), tip],
               [1.1, (1.28, .66), (1.28, .66), 1.15], 'lab-chamfer', 8, Y)
        g.rod(tip, tip-radial(angle)*7, 1.72, 'lab-alloy', 8)
    g.finish()
    wheelset.tire(Shape(g.parent, 'lab-tyre'), O)
    wheelset.valve(Shape(g.parent, 'lab-valve'), O, 269)


def front_guide(root):
    # The housing stays on the frame. The two cheeks of the lever pivot
    # about X, with the guide pin 16 mm below the fixed axle.
    g = blank(root, 'front-mount')
    g.block(Vector((0, 6, 1)), (13, 21, 14), 'lab-carbon', 3)
    g.block(Vector((7, 15, 1)), (16, 9, 12), 'crank-graphite', 2)
    g.bolt(Vector((15, 15, 1)), X, 4, 'lab-alloy')
    g.rod(-X*10, X*10, 2.5, 'lab-alloy')
    g.finish()

    g = blank(root, 'front-lever')
    for side in (-1, 1):
        p = X*side*8
        g.block(p-Z*8, (3, 7, 10), 'lab-chamfer', 1)
        g.ring(p, X, 4.5, 2.5, 3.4, 'lab-chamfer')
        # Allow the lower pin to slide as the lever swings through its arc.
        g.ring(p-Z*16, X, 4.5, 3, 3.4, 'lab-chamfer')
        g.bolt(p+X*side*2, X, 2.8, 'lab-alloy', side)
    g.finish()

    # Both moving parts use the fixed axle as their origin. Sweep the tail
    # down behind the large ring to reach the chain on the small ring.
    g = blank(root, 'front-guide')
    datum = -Z*30
    rim = [(-57, -26), (-54, -20), (-32, -6), (-17, 6), (-8, 11),
           (10, 11), (24, 9), (27, 6), (21, 4), (6, 2), (-8, -2),
           (-24, -9), (-41, -18), (-54, -28)]
    slot = [(-21, 0), (-9, 7), (11, 7), (14, 5), (-7, 1), (-20, -3)]
    for side in (-1, 1):
        g.plate(datum, [rim, slot], 5.4*side-.65, 5.4*side+.65, 'lab-chamfer', .29)
    g.block(datum+Z*12, (13, 12, 7), 'lab-carbon', 1.2)
    g.rod(-Z*16-X*10, -Z*16+X*10, 2.4, 'lab-alloy')
    g.finish()


def cassette_mount(root):
    g = blank(root, 'hub')
    g.lathe(O, Y, [(-24, 6.2), (-24, 16), (-22, 21), (-20, 22), (-17, 22),
                   (-14, 17), (-11, 14), (15, 13), (24, 17), (27, 23),
                   (31, 23), (33, 16), (36, 13), (36, 6.2)], 'lab-carbon', 96)
    g.ring(Y*36, Y, 12, 6.15, 4, 'lab-alloy', 64, .65)
    g.ring(-Y*47, Y, 11.6, 6.15, 49, 'dark', 48)
    for side in (-1, 1):
        y = -19 if side < 0 else 29
        for j in range(12):
            p = Y*y+radial(tau*j/12)*21
            g.ring(p, Y, 2.12, .93, 5.5, 'lab-chamfer', 12)
    g.finish()

    g = blank(root, 'lockring')
    g.lathe(O, Y, [(-2, 6.3), (-2, 10.8), (-1.6, 12.8), (-1, 13.2),
                   (1.1, 13.2), (1.55, 12.7), (1.55, 6.3)], 'lab-carbon', 96)
    g.ring(-Y*2.01, Y, 11.6, 11.05, .32, 'lab-nickel', 80)
    # A single radial witness stays readable even when adjacent cogs blur.
    g.ring(-Y*2.3, Y, 12.6, 7.1, .74, 'lab-anodized', 16, .14, .55, pi/2-.275)
    for i in range(12):
        g.ring(-Y*1.55, Y, 7.1, 5.65, 1.36, 'lab-alloy', 4, .12, .23, tau*i/12)
    g.finish()


def derailleur(root):
    # Fixed axle support, two moving stays and the pivot at the guide.
    # The stays run along local X between the two knuckles (70 mm at rest).
    g = blank(root, 'hanger')
    g.ring(-Y*75, Y, 9.5, 5.8, 11, 'lab-chamfer', 48)
    g.tube([Vector((x, y, z)) for x, y, z in
            ((0, -76, 0), (-6, -76, -14), (-14, -76, -27), (-16, -77, -35))],
           [(3.4, 9), (3.6, 7.3), (3.6, 6), (4, 8)], 'lab-chamfer', 16, Y)
    g.bolt(-Y*81, Y, 6.6, 'crank-black', -1)
    g.tube([Vector((-16, -84, -35)), Vector((-32, -89, -41)), Vector((-43, -91, -56)),
            Vector((-42, -91, -66)), Vector((-39, -91, -76))],
           [(6, 10), (8, 11), (10, 15), (10, 14), (9, 9)], 'lab-carbon', 28, Y)
    g.ring(Vector((-16, -84, -35)), Y, 10, 4.5, 12, 'lab-chamfer', 56, .88)
    g.bolt(Vector((-16, -91, -35)), Y, 6.7, 'lab-alloy', -1)
    for z in (-59, -73):
        p = Vector((-41, -99, z))
        g.ring(p, Y, 6.3, 3.1, 6, 'crank-graphite')
        g.bolt(p-Y*3, Y, 3.6, 'lab-alloy', -1)
    g.finish()
    g = blank(root, 'stay')
    g.plate(O, [[(-3, -4), (10, -5), (49, -4), (68, -5), (74, -2),
                 (73, 4), (62, 6), (25, 5), (12, 6), (-3, 4)],
                [(10, -1.7), (50, -1.25), (60, 0), (54, 1.8), (16, 2.1)]],
            -3.3, 3.3, 'rd-lacquer', .55)
    for p in (O, X*70):
        g.bolt(p-Y*3.4, Y, 3.4, 'lab-chamfer', -1)
    g.finish()
    g = blank(root, 'carrier')
    g.ring(-Y*13, Y, 10.8, 3.2, 12.8, 'lab-carbon', 72, 1)
    g.ring(-Y*19.1, Y, 9.2, 5, 1.8, 'lab-chamfer')
    g.tube([Vector((-10, -22, z)) for z in (-13, -7, 8, 12)],
           [(5, 6), (6, 8), (6, 9), (4, 5)], 'lab-carbon', 24, Y)
    g.bolt(-Y*20.75, Y, 5.2, 'lab-alloy', -1)
    for z in (-7, 7):
        g.bolt(Vector((-10, -28, z)), Y, 3.8, 'steel', -1)
    g.finish()

    # Paired, pierced cage plates leave the working side of both pulleys
    # exposed. Bearings are separate so longer cages never stretch them.
    g = blank(root, 'cage')
    outline = [(-8, 7), (0, 10), (8, 6), (14, -21), (12, -40), (8, -78),
               (9, -107), (6, -114), (-3, -116), (-10, -108), (-12, -62), (-10, -28)]
    slots = [[(-4, -11), (3, -12), (9, -24), (6, -46), (-6, -49)],
             [(-7, -55), (6, -52), (3, -93), (-4, -94)]]
    for side in (-1, 1):
        g.plate(O, [outline, *slots], side*5.8-1, side*5.8+1, 'lab-carbon', .6)
    g.finish()
    g = blank(root, 'bearing')
    g.rod(-Y*7.3, Y*7.3, 3, 'steel', 24)
    for side in (-1, 1):
        g.ring(Y*side*6.9, Y, 7.8, 3, 1.85, 'lab-chamfer')
        g.ring(Y*side*7.88, Y, 6.8, 5.9, .32, 'lab-anodized')
        g.bolt(Y*side*8.25, Y, 4.4, 'machined', side)
    g.finish()

    for teeth in sorted({n for kit in BUILDS['groupset'] for n in kit['pulleys']}):
        kit = next(k for k in BUILDS['groupset'] if teeth in k['pulleys'])
        g = blank(root, 'pulley-'+str(teeth))
        rear_derailleur.pulley(g, O, teeth, kit)
        g.ring(-Y*1.55, Y, 15.2, 12.8, .5, 'lab-edge', 16, .1, .69)
        g.finish()


def links(root):
    # One pitch runs from the local origin to +X. Use the L3 plate outline
    # with fewer intermediate samples: these two meshes repeat 50+ times.
    for name, side, finish in [('inner', 1.62, 'lab-inner'), ('outer', 2.56, 'lab-nickel'),
                               ('flat', 2.45, 'lab-nickel')]:
        g = blank(root, 'link-'+name)
        shape = chain.outline(0, 4.15, 4.15 if name == 'flat' else 2.56, 2.56, 8)[::3]
        loops = [shape, chain.circle((0, 0), 1.67, 12), chain.circle((chain.P, 0), 1.67, 12)]
        for sign in (-1, 1):
            chain.place(g, loops, sign*side, finish, .8, .13)
        g.ring(O, Y, 3.62, 1.74, 2.31, 'lab-chamfer', 16, .19)
        g.ring(O, Y, 1.7, .71, 6.17, 'steel', 14, .15)
        g.finish()


def build():
    root = empty('CadenceLab')
    cranks(root, next(kit for kit in BUILDS['groupset'] if kit['id'] == 'dura-ace'))
    cassette_mount(root)
    wheel(root)
    front_guide(root)
    derailleur(root)
    links(root)
    return root
