"""Road disc rotors grouped by construction.

Drawing millimetres. Each rotor lies in the XZ plane around `p`, with +Y
pointing outboard from the hub. Braking faces stay at ±0.925 mm so every
design fits the same caliper and pad stop. Outlines follow published product
photographs; they are teaching shapes, not cutting templates.
"""
from math import atan2, cos, pi, sin, tau
from lib.geom import X, Y, Z, Vector

HALF = .925          # 1.85 mm new braking surface
TRACK = 16.5         # pad sweep plus a small margin, 140 and 160 mm
SPLINE = 16.25       # Center Lock bore; the hub splines reach 16 mm
BOLT = 22.           # six-bolt pattern, 44 mm circle

# Detail-scene order; the web selector follows content/builds.json.
TYPES = ('centerline', 'wave', 'paceline', 'campagnolo', 'freeza', 'floating')
MOUNT = {'centerline': '6-bolt', 'wave': '6-bolt', 'paceline': 'cl', 'campagnolo': 'cl',
         'freeza': 'cl', 'floating': 'cl'}


# The bike carries two rotors inside a fixed triangle budget. Detail scenes
# keep smoother fillets and rounded edges; `draw(..., fine=False)` thins them.
FINE = [True]


def pol(r, a):
    return (r*cos(a), r*sin(a))


def ang(p):
    return atan2(p[1], p[0])


def circle(r, n=96, a0=0.):
    n = n if FINE[0] else max(12, n//2)
    return [pol(r, a0+tau*i/n) for i in range(n)]


def chaikin(points, k=2):
    for _ in range(k if FINE[0] else k-1):
        out = []
        for (x0, y0), (x1, y1) in zip(points, points[1:]+points[:1]):
            out += [(.75*x0+.25*x1, .75*y0+.25*y1), (.25*x0+.75*x1, .25*y0+.75*y1)]
        points = out
    return points


def stadium(c, direction, length, width, n=None):
    n = n or (4 if FINE[0] else 2)
    ux, uy = cos(direction), sin(direction)
    h, r = max(length-width, 0)/2, width/2
    points = []
    for end, a0 in ((h, -pi/2), (-h, pi/2)):
        for i in range(n+1):
            a = a0+pi*i/n
            s, t = end+r*cos(a), r*sin(a)
            points.append((c[0]+ux*s-uy*t, c[1]+uy*s+ux*t))
    return points


def cell(edge, a0, a1, d0, d1, n=8):
    # A slot that follows the outer edge, d0..d1 mm inside it.
    span = [a0+(a1-a0)*i/n for i in range(n+1)]
    return chaikin([pol(edge(a)-d0, a) for a in span] +
                   [pol(edge(a)-d1, a) for a in reversed(span)], 2)


def spiral_slots(edge, count, depth, length, width, lean, phase=0.):
    # Straight slots tilted from the radial direction by `lean`.
    slots = []
    for i in range(count):
        a = phase+tau*i/count
        slots.append(stadium(pol(edge(a)-depth, a), a+pi/2-lean, length, width))
    return slots


class Arm:
    """Arm centred on a spiral from radius r0 to r1, turning by `sweep`."""

    def __init__(self, a, r0, r1, sweep, w0, w1, n=10, ease=False):
        self.a, self.r0, self.r1, self.sweep, self.w0, self.w1 = a, r0, r1, sweep, w0, w1
        self.n = n if FINE[0] else 4
        # `ease` leaves the root radial, so a curved arm meets its base square.
        self.ease = ease

    def point(self, t):
        turn = t*t if self.ease else t
        return Vector(pol(self.r0+(self.r1-self.r0)*t, self.a+self.sweep*turn)+(0,))

    def frame(self, t):
        d = self.point(min(t+.01, 1))-self.point(max(t-.01, 0))
        d.normalize()
        return self.point(t), d, Vector((-d.y, d.x, 0))

    def edge(self, side):
        # side +1 is the left of the direction of travel.
        rows = []
        for i in range(self.n+1):
            t = i/self.n
            p, _, n = self.frame(t)
            rows.append(tuple(p+n*side*(self.w0+(self.w1-self.w0)*t))[:2])
        return rows

    def first(self):
        # The side met first when travelling around the rotor anticlockwise.
        return -1 if self.r1 > self.r0 else 1

    def cap(self, kind, size):
        p, t, n = self.frame(1)
        s = self.first()
        m = 12 if FINE[0] else 6
        if kind == 'boss':
            start = atan2(s*n.y, s*n.x)
            return [tuple(p+Vector(pol(size, start-s*pi*i/m)+(0,)))[:2] for i in range(m+1)]
        # A concave half-hole for a floating bobbin at the arm end.
        w = self.w1
        rows = [tuple(p+n*s*w)[:2]]
        rows += [tuple(p+n*s*size*cos(pi*i/m)-t*size*sin(pi*i/m))[:2] for i in range(m+1)]
        return rows+[tuple(p-n*s*w)[:2]]


def star(arms, base, cap='boss', size=0.):
    """Outline of arms joined by a base arc; a hole when the arms point inward."""
    loop = []
    for i, arm in enumerate(arms):
        s = arm.first()
        loop += arm.edge(s)+arm.cap(cap, size)+list(reversed(arm.edge(-s)))
        nxt = arms[(i+1) % len(arms)]
        a0, a1 = ang(loop[-1]), ang(nxt.edge(nxt.first())[0])
        while a1 < a0:
            a1 += tau
        steps = max(2, int((a1-a0)*base((a0+a1)/2)/2.5))
        loop += [pol(base(a0+(a1-a0)*j/steps), a0+(a1-a0)*j/steps) for j in range(1, steps)]
    return chaikin(loop, 2)


def windows(arms, inner, outer):
    """Openings between neighbouring outward arms, inside the braking track."""
    holes = []
    for arm, nxt in zip(arms, arms[1:]+arms[:1]):
        left, right = arm.edge(1), list(reversed(nxt.edge(-1)))
        a0, a1 = ang(left[-1]), ang(right[0])
        while a1 < a0:
            a1 += tau
        b0, b1 = ang(right[-1]), ang(left[0])
        while b0 < b1:
            b0 -= tau
        n = max(3, int((a1-a0)*outer(a0)/3))
        m = max(2, int((b1-b0)*inner(b0)/3))
        loop = (left[1:]+[pol(outer(a0+(a1-a0)*j/n), a0+(a1-a0)*j/n) for j in range(1, n)] +
                right[:-1]+[pol(inner(b0+(b1-b0)*j/m), b0+(b1-b0)*j/m) for j in range(1, m)])
        holes.append(chaikin(loop, 2))
    return holes


def spline_bore(teeth=24, phase=0.):
    # Internal Center Lock splines sit between the hub's 24 external teeth.
    # On the bike the hub hides them; a plain bore is enough there.
    if not FINE[0]:
        return circle(SPLINE, 48)
    rows = []
    for i in range(teeth):
        for t, r in ((0, SPLINE), (.42, SPLINE), (.5, SPLINE-.9), (.92, SPLINE-.9)):
            rows.append(pol(r, phase+tau*(i+t)/teeth))
    return rows


def flat_wave(R, lobes, amp):
    return lambda a: R-amp+amp*cos(lobes*a)


def rivet(g, c, r, y0, y1, head, mat='steel'):
    # Domed heads on both faces with a short shank between them.
    if not FINE[0]:
        g.lathe(c, Y, [(y0-.6, 0), (y0-.6, head*.8), (y0, head), (y1, head), (y1+.6, head*.8),
                       (y1+.6, 0)], mat, 8)
        return
    g.lathe(c, Y, [(y0-.75, 0), (y0-.75, head*.55), (y0-.35, head*.95), (y0, head),
                   (y0, r), (y1, r), (y1, head), (y1+.35, head*.95), (y1+.75, head*.55),
                   (y1+.75, 0)], mat, 20)


def place(c, xy):
    return Vector(c)+X*xy[0]+Z*xy[1]


def six_bolt_centre(R):
    """Bolt ring holes and the six-lobed bore shared by one-piece rotors."""
    holes = [circle(2.65, 16, 0) for _ in range(6)]
    holes = [[(x+BOLT*cos(tau*i/6), y+BOLT*sin(tau*i/6)) for x, y in h] for i, h in enumerate(holes)]
    bore = []
    for j in range(72):
        a = tau*j/72
        bore.append(pol(18.6+1.2*cos(6*(a-pi/6)), a))
    return holes+[bore]


def bolts(g, c, mount=True):
    # T25 pan heads on the outboard face; threads run into a hub or adapter.
    for i in range(6):
        p = place(c, pol(BOLT, tau*i/6))
        g.lathe(p, Y, [(-6.5, 0), (-6.5, 2.45), (HALF, 2.45), (HALF, 4.25), (HALF+1.6, 4.25),
                       (HALF+2.6, 3.4), (HALF+2.75, 0)], 'steel', 20)
        g.rod(p+Y*(HALF+2.2), p+Y*(HALF+2.85), 1.25, 'black', 6)
    if not mount:
        return


def lockring(g, c):
    # Outboard ring with tool notches; Shimano and Campagnolo use the same
    # Center Lock thread with internal or external tool profiles.
    g.ring(c+Y*(HALF+2.6), Y, 21.2, 15.6, 2.8, 'ink', 72, .45)
    for j in range(12):
        g.ring(c+Y*(HALF+2.6), Y, 21.4, 20.2, 2.4, 'dark', 3, .2, .14, tau*j/12)


def cl_adapter(g, c):
    """Six-bolt to Center Lock adapter (e.g. SM-RTAD05) for the bike hub."""
    g.ring(c-Y*4.6, Y, 28.6, SPLINE, 2.4, 'alloy', 72, .5)
    # The collar passes the rotor bore; the hub lockring bears on its face.
    g.ring(c-Y*2.5, Y, SPLINE+.95, SPLINE, 8.8, 'alloy', 48, .2)
    for i in range(6):
        g.ring(place(c, pol(BOLT, tau*i/6))-Y*2.5, Y, 4.4, 2.5, 3, 'alloy', 18, .35)


def carrier_hub(g, c, outer, mat='ink', y0=-5., y1=1.3):
    # The splined collar sits on the hub; the lockring clamps its outer face.
    g.lathe(c, Y, [(y0, SPLINE), (y0, outer-1.5), (y0+.6, outer), (y1-.6, outer),
                   (y1, outer-1.2), (y1, SPLINE)], mat, 72 if FINE[0] else 24)


def design(kind, R):
    """Return the named layers: track, carrier, core, rivets and fixings.

    Each layer is a list of (plate loops, y0, y1, material, bevel) or a
    callable that draws solids into a Shape at the rotor centre.
    """
    layers = {}
    inner_r = R-TRACK
    if kind == 'centerline':
        # One-piece stainless steel, SRAM CenterLine Rounded style.
        edge = lambda a: R
        arms = [Arm(tau*i/6+.1, 26.5, inner_r-.6, .62, 3.6, 3.0) for i in range(6)]
        holes = windows(arms, lambda a: 26.5, lambda a: inner_r)
        holes += spiral_slots(edge, 24, 7.6, 11.5, 2.3, .36)
        layers['track'] = [([circle(R, 220)]+holes+six_bolt_centre(R), -HALF, HALF, 'steel', .42)]
        layers['fixings'] = lambda g, c: bolts(g, c)
    elif kind == 'wave':
        # Galfer Wave road disc: one piece, petal outline, two rows of cells.
        lobes = 16 if R > 75 else 14
        edge = flat_wave(R, lobes, 1.7)
        arms = [Arm(tau*i/6+.05, 26.5, inner_r-3.6, .38, 3.9, 3.2) for i in range(6)]
        holes = windows(arms, lambda a: 26.5, lambda a: edge(a)-TRACK)
        pitch = tau/lobes
        for i in range(lobes):
            a = pitch*i
            holes.append(cell(edge, a-pitch*.32, a+pitch*.32, 2.9, 5.7))
            holes.append(cell(edge, a+pitch*.18, a+pitch*.82, 8.4, 11.6))
        outline = [pol(edge(tau*i/(lobes*14)), tau*i/(lobes*14)) for i in range(lobes*14)]
        layers['track'] = [([outline]+holes+six_bolt_centre(R), -.9, .9, 'steel', .12)]
        layers['fixings'] = lambda g, c: bolts(g, c)
    elif kind == 'paceline':
        # SRAM Paceline X: steel track riveted to a seven-arm alloy carrier.
        n, rr = 7, inner_r-6.2
        lugs = [Arm(tau*i/n, inner_r+.4, rr, 0, 5.2, 4.4) for i in range(n)]
        hole = star(lugs, lambda a: inner_r, 'boss', 5.3)
        slots = spiral_slots(lambda a: R, 30, 4.6, 7.2, 1.9, .55)
        slots += spiral_slots(lambda a: R, 30, 10.6, 7.2, 1.9, .55, tau/60)
        rivets = [circle(2.15, 14) for _ in range(n)]
        rivets = [[(x+p[0], y+p[1]) for x, y in h] for h, p in zip(rivets, [pol(rr, tau*i/n) for i in range(n)])]
        layers['track'] = [([circle(R, 220), hole]+slots+rivets, -HALF, HALF, 'steel', .42)]
        arms = [Arm(tau*i/n, 25.5, rr, .16, 6.2, 4.4) for i in range(n)]
        pockets = []
        for arm in arms:
            mid = [arm.point(t) for t in (.22, .66)]
            pockets.append(stadium(((mid[0].x+mid[1].x)/2, (mid[0].y+mid[1].y)/2),
                                   atan2(mid[1].y-mid[0].y, mid[1].x-mid[0].x),
                                   (mid[1]-mid[0]).length+3.2, 4.4))
        layers['carrier'] = [([star(arms, lambda a: 26, 'boss', 5.4), spline_bore()]+pockets+rivets,
                              -HALF-2.4, -HALF, 'ink', .45),
                             lambda g, c: carrier_hub(g, c, 24.6)]
        layers['rivets'] = lambda g, c: [rivet(g, place(c, pol(rr, tau*i/n)), 2.1, -HALF-2.4, HALF, 3.3)
                                         for i in range(n)]
        layers['fixings'] = lambda g, c: lockring(g, c)
    elif kind == 'campagnolo':
        # Campagnolo 03 (DB-160C3): six rounded steel spokes to a small carrier.
        n, rr = 6, .535*R
        lugs = [Arm(tau*i/n-.42, inner_r+1, rr, .42, 7.2, 4.9, ease=True) for i in range(n)]
        hole = star(lugs, lambda a: inner_r+1, 'boss', 5.6)
        slots = spiral_slots(lambda a: R, 40 if R > 75 else 34, 6.9, 10, 2.4, .62)
        rivets = [[(x+p[0], y+p[1]) for x, y in circle(2.15, 14)] for p in [pol(rr, tau*i/n) for i in range(n)]]
        layers['track'] = [([circle(R, 220), hole]+slots+rivets, -HALF, HALF, 'steel', .5)]
        arms = [Arm(tau*i/n-.3, 25.5, rr, .3, 3.6, 3.0) for i in range(n)]
        ring = []
        for i in range(n):
            a = tau*(i+.5)/n+.12
            ring.append(chaikin([pol(19.6, a-.33), pol(19.6, a+.33), pol(24.2, a+.1), pol(24.2, a-.16)], 2))
        layers['carrier'] = [([star(arms, lambda a: 26, 'boss', 5.2), spline_bore()]+ring+rivets,
                              -HALF-2.6, -HALF, 'ink', .4),
                             lambda g, c: carrier_hub(g, c, 21.8)]
        layers['rivets'] = lambda g, c: [rivet(g, place(c, pol(rr, tau*i/n)), 2.1, -HALF-2.6, HALF, 3.2)
                                         for i in range(n)]
        layers['fixings'] = lambda g, c: lockring(g, c)
    elif kind == 'freeza':
        # Shimano ICE TECHNOLOGIES FREEZA: steel–alloy–steel track, the alloy
        # core extended into five black radiator fins between the arms.
        n, wide = 5, R-.72*R
        r1 = R-wide
        rr = r1-2.6
        lugs = [Arm(tau*i/n+pi/2, r1+.2, rr, 0, 3.8, 3.6) for i in range(n)]
        hole = star(lugs, lambda a: r1, 'boss', 4.1)
        pitch = tau/24
        cuts = []
        for i in range(24):
            # Trapezoid vents: wide outer row, small staggered inner row.
            a = pitch*i
            cuts.append(chaikin([pol(R-3.4, a-.05), pol(R-3.4, a+.06), pol(R-9.6, a+.035), pol(R-9.6, a-.04)], 1))
            # The small inner row is below what the overview can resolve.
            if FINE[0] and (R > 75 or i % 2):
                b = a+pitch/2
                cuts.append(chaikin([pol(r1+7.4, b-.045), pol(r1+7.4, b+.05), pol(r1+3, b+.065), pol(r1+3, b-.06)], 1))
        rivets = [[(x+p[0], y+p[1]) for x, y in circle(2.05, 14)] for p in [pol(rr, tau*i/n+pi/2) for i in range(n)]]
        loops = [circle(R, 220), hole]+cuts+rivets
        fine = FINE[0]
        if fine:
            layers['track'] = [(loops, .34, HALF, 'steel', .2), (loops, -HALF, -.34, 'steel', .2)]
        else:
            layers['track'] = [(loops, -HALF, HALF, 'steel', .2)]
        fins = []
        for i in range(n):
            # Each fin fills most of the bay, its inner edge slanting from
            # the leading arm towards the trailing one.
            a, b = tau*i/n+pi/2, tau*(i+1)/n+pi/2
            lo, hi = .43*R, .6*R
            side = 7.4
            row = [pol(r, a+side/r) for r in (r1+.2, (r1+lo)/2, lo)]
            row += [pol(lo+(hi-lo)*t, a+side/lo+(b-a-2*side/hi-side/lo)*t) for t in (.35, .7, 1)]
            row += [pol(r, b-side/r) for r in ((hi+r1)/2, r1+.2)]
            row += [pol(r1+.2, b-side/r1-(b-a-2*side/r1)*j/8) for j in range(1, 8)]
            fins.append(chaikin(row, 2))
        core = [(loops, -.34, .34, 'alloy', 0.)] if fine else []
        layers['core'] = core+[([fin], -1.25, 1.25, 'black', .6) for fin in fins]
        arms = [Arm(tau*i/n+pi/2, 27, rr, 0, 4.4, 3.4) for i in range(n)]
        tri = []
        for i in range(n):
            a = tau*i/n+pi/2+pi/n
            tri.append(chaikin([pol(19.4, a-.24), pol(19.4, a+.24), pol(25.6, a)], 2))
        layers['carrier'] = [([star(arms, lambda a: 27.5, 'boss', 4.7), spline_bore()]+tri+rivets,
                              -1.25-2.3, -1.25, 'ink', .45),
                             lambda g, c: carrier_hub(g, c, 23.2)]
        layers['rivets'] = lambda g, c: [rivet(g, place(c, pol(rr, tau*i/n+pi/2)), 2., -1.25-2.3, HALF, 3.)
                                         for i in range(n)]
        layers['fixings'] = lambda g, c: lockring(g, c)
    elif kind == 'floating':
        # Galfer floating road disc (DB112FLWCL): wave track and five
        # bobbins that let the hot ring expand on its alloy carrier.
        n = 5
        lobes = 16 if R > 75 else 14
        edge = flat_wave(R, lobes, 1.7)
        rr, rb = .6*R, 3.6
        lugs = [Arm(tau*i/n+pi/2, inner_r+1, rr+.25, .0, 5.6, 5.4) for i in range(n)]
        hole = star(lugs, lambda a: edge(a)-TRACK, 'notch', rb)
        pitch = tau/lobes
        cells = []
        for i in range(lobes):
            a = pitch*i
            cells.append(cell(edge, a-pitch*.32, a+pitch*.32, 2.9, 5.7))
            cells.append(cell(edge, a+pitch*.18, a+pitch*.82, 8.4, 11.6))
        outline = [pol(edge(tau*i/(lobes*14)), tau*i/(lobes*14)) for i in range(lobes*14)]
        layers['track'] = [([outline, hole]+cells, -.9, .9, 'steel', .12)]
        arms = [Arm(tau*i/n+pi/2, 25, rr-.25, 0, 7.6, 5.4) for i in range(n)]
        pockets = []
        for arm in arms:
            mid = [arm.point(t) for t in (.18, .62)]
            pockets.append(stadium(((mid[0].x+mid[1].x)/2, (mid[0].y+mid[1].y)/2),
                                   atan2(mid[1].y-mid[0].y, mid[1].x-mid[0].x),
                                   (mid[1]-mid[0]).length+3, 5.2))
        bays = [chaikin([pol(19.4, a-.2), pol(19.4, a+.2), pol(24, a)], 2)
                for a in (tau*(i+.5)/n+pi/2 for i in range(n))]
        layers['carrier'] = [([star(arms, lambda a: 25.5, 'notch', rb), spline_bore()]+pockets+bays,
                              -1.35, .9, 'ink', .4),
                             lambda g, c: carrier_hub(g, c, 23.2)]

        def bobbins(g, c):
            for i in range(n):
                p = place(c, pol(rr, tau*i/n+pi/2))
                # A clearance groove lets the ring slide; the wave washer
                # holds it against the head without clamping.
                g.lathe(p, Y, [(-2.2, 0), (-2.2, rb+1.5), (-1.55, rb+1.5), (-1.55, rb-.35),
                               (1.25, rb-.35), (1.25, rb+1.4), (1.85, rb+1.3), (2.05, 0)], 'alloy', 24)
                g.ring(p+Y*1.05, Y, rb+1.3, rb-.25, .3, 'steel', 24, .05)
        layers['rivets'] = bobbins
        layers['fixings'] = lambda g, c: lockring(g, c)
    return layers


def draw(shapes, kind, c, R, adapter=False, fine=True):
    """Draw a design into a dict of Shapes keyed by layer, or one Shape."""
    FINE[0] = fine
    for key, items in design(kind, R).items():
        g = shapes.get(key) if isinstance(shapes, dict) else shapes
        # On the bike the hub's own lockring already clamps Center Lock rotors.
        if g is None or (adapter and key == 'fixings' and MOUNT[kind] == 'cl'):
            continue
        for item in (items if isinstance(items, list) else [items]):
            if callable(item):
                item(g, c)
            else:
                loops, y0, y1, mat, bevel = item
                # At bike scale the rounded edge is sub-pixel; square edges
                # halve the wall faces and keep the overview in budget.
                g.plate(c, loops, y0, y1, mat, bevel if fine else 0, 1)
    if adapter and MOUNT[kind] == '6-bolt':
        g = shapes.get('fixings') if isinstance(shapes, dict) else shapes
        if g is not None:
            cl_adapter(g, c)
