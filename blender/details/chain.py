"""Road chains by maker: Shimano HYPERGLIDE+, SRAM Flattop and an 11-speed
PC-1130, plus the generic roller chain kept for Campagnolo kits.

Every part node holds one child per `chainType`; the viewer shows one at a
time so the explode clip and pick ids are shared. Plates are drawn as flat
outlines in the XZ plane (pitch along X, +Z the outer edge of the loop,
+Y outboard) and extruded with Shape.plate.
"""
from math import cos, pi, sin, tau
from lib.geom import X, Y, O, Shape
from lib.hierarchy import empty, node

P = 12.7
# Detail-scene order; the web selector follows src/state/chains.ts.
TYPES = ('m9100', 'm8100', 'red', 'force', 'pc1130', 'generic')
SPECS = {
    # outer plate centre, hollow pin, flat top, HG+ inner extension, cut-outs
    'm9100': dict(side=2.56, hollow=True, flat=False, hg=True, cut=False, boss=True),
    'm8100': dict(side=2.56, hollow=False, flat=False, hg=True, cut=False, boss=True),
    'red': dict(side=2.42, hollow=True, flat=True, hg=False, cut=True, boss=False),
    'force': dict(side=2.42, hollow=False, flat=True, hg=False, cut=False, boss=False),
    'pc1130': dict(side=2.68, hollow=False, flat=False, hg=False, cut=False, boss=False),
    'generic': dict(side=2.56, hollow=False, flat=False, hg=False, cut=False, boss=False),
}
INNER = 1.62
PARTS = [('chain-inner', (0, -5, 0)), ('chain-outer', (0, -14, 0)), ('chain-pin', (0, 17, 0)),
         ('chain-roller', (0, 6, 0)), ('chain-link', (0, -22, 0))]


def circle(c, r, n=24):
    return [(c[0]+r*cos(tau*i/n), c[1]+r*sin(tau*i/n)) for i in range(n)]


def smooth(points, k=2):
    for _ in range(k):
        out = []
        for (x0, y0), (x1, y1) in zip(points, points[1:]+points[:1]):
            out += [(.75*x0+.25*x1, .75*y0+.25*y1), (.25*x0+.75*x1, .25*y0+.75*y1)]
        points = out
    return points


def outline(x0, r, top, bottom, n=14):
    """Two end lobes of radius r joined by a waist.

    `top` and `bottom` give the half-height at mid-pitch above and below the
    pin line: equal to r for a straight (Flattop or extended) edge, smaller
    for the usual figure-of-eight waist.
    """
    x1 = x0+P
    rows = []
    # Right lobe, from its lower tangent round the end to the upper one.
    for i in range(n+1):
        a = -pi/2+pi*i/n
        rows.append((x1+r*cos(a), r*sin(a)))
    for t in (.28, .5, .72):
        sag = sin(pi*t)
        rows.append((x1-P*t, r-(r-top)*sag))
    for i in range(n+1):
        a = pi/2+pi*i/n
        rows.append((x0+r*cos(a), r*sin(a)))
    for t in (.28, .5, .72):
        sag = sin(pi*t)
        rows.append((x0+P*t, -r+(r-bottom)*sag))
    return smooth(rows, 2)


def plate_loops(x0, kind, inner, quick=False, flip=1):
    s = SPECS[kind]
    r = 4.25 if inner else 4.18
    top = r if s['flat'] else 2.72
    bottom = (r-.15) if (inner and s['hg']) else 2.72
    loops = [outline(x0, r, top, bottom)]
    if quick:
        # One end carries a pressed pin, the other a keyhole that locks the
        # mating plate's pin. The two halves face opposite ways.
        pin_end, slot_end = (x0, x0+P) if flip > 0 else (x0+P, x0)
        loops.append(circle((pin_end, 0), 1.5, 18))
        along = -1 if slot_end > pin_end else 1
        slot = []
        for i in range(10):
            a = pi/2+pi*i/9
            slot.append((slot_end+.95*cos(a)*along, .95*sin(a)))
        for i in range(10):
            a = -pi/2+pi*i/9
            slot.append((slot_end+along*2.1+1.6*cos(a)*along, 1.6*sin(a)))
        loops.append(smooth(slot, 1))
    else:
        hole = 2.42 if inner else 1.78
        loops += [circle((x0, 0), hole), circle((x0+P, 0), hole)]
    if s['cut'] and not quick:
        # RED: weight-saving window in the upper half between the pins.
        lo, hi = (.9, 2.5) if inner else (.85, 2.95)
        loops.append(smooth([(x0+P/2-2.5, lo), (x0+P/2+2.5, lo), (x0+P/2+2.15, hi),
                             (x0+P/2-2.15, hi)], 1))
    return loops


def place(g, loops, y, mat, t=.86, bevel=.16):
    g.plate(O, loops, y-t/2, y+t/2, mat, bevel, 1)


def pin(g, p, kind, half):
    if SPECS[kind]['hollow']:
        g.ring(p, Y, 1.76, .9, half*2, 'steel', 28, .15)
        return
    # Solid pin with riveted heads spread slightly over the outer plate.
    h = half
    g.lathe(p, Y, [(-h, .05), (-h, 1.15), (-h+.08, 1.72), (-h+.33, 1.92), (-h+.36, 1.76),
                   (h-.36, 1.76), (h-.33, 1.92), (h-.08, 1.72), (h, 1.15), (h, .05)], 'steel', 28)


def build_type(nodes, kind):
    s = SPECS[kind]
    side = s['side']
    shapes = {}
    for key, parent in nodes.items():
        anchor = empty(kind+'_'+key, parent)
        anchor['chainType'] = kind
        shapes[key] = Shape(anchor, kind+'-'+key)
    g = shapes['chain-inner']
    for j in (-2, 0):
        for sign in (-1, 1):
            place(g, plate_loops(j*P, kind, True), sign*INNER, 'alloy')
        for i in (0, 1):
            g.ring(X*(j+i)*P, Y, 2.43, 1.78, 2.8, 'dark', 32)
    g = shapes['chain-outer']
    for sign in (-1, 1):
        place(g, plate_loops(-P, kind, False), sign*side, 'steel')
        if s['boss']:
            # Shimano presses a raised ring round each pin on the outer face.
            for x in (-P, 0):
                g.ring(X*x+Y*sign*(side+.47), Y, 2.55, 1.78, .16, 'steel', 32, .05)
    g = shapes['chain-pin']
    for j in (-2, -1, 0):
        pin(g, X*P*j, kind, side+.43)
    g = shapes['chain-roller']
    for j in range(-2, 2):
        g.lathe(X*P*j, Y, [(-1.15, 2.45), (-1.15, 3.52), (-.94, 3.78),
                           (.94, 3.78), (1.15, 3.52), (1.15, 2.45)], 'gold', 40)
    g = shapes['chain-link']
    for sign, flip in ((-1, 1), (1, -1)):
        place(g, plate_loops(P, kind, False, True, flip), sign*side, 'gold')
        q = X*(P if flip > 0 else 2*P)
        g.rod(q-Y*sign*(side+.4), q+Y*sign*(side+.4), 1.7, 'steel')
        g.ring(q-Y*sign*(side+.55), Y, 2.15, .01, .5, 'steel', 24)
    for key, g in shapes.items():
        if g.verts:
            g.finish()


def build():
    root = empty('RollerChain')
    nodes = {}
    for key, delta in PARTS:
        centre = X*19 if key == 'chain-link' else O
        nodes[key] = node(root, key, delta, centre)
    for kind in TYPES:
        build_type(nodes, kind)
    return root
