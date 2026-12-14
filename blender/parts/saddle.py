from math import sin, cos, pi, radians, sqrt
from config import CLAMP
from lib.geom import X, Y, Z, Vector, curve
from lib.hierarchy import part

# Longitudinal stations: distance, outer and cutout half-width, rocker lift and
# end roll. A 143 mm short-nose shape, about 248 mm long, with a full cutout.
STATIONS = [(-111, 2, 0, 11, .42), (-110, 20, 0, 11, .76), (-106, 42, 0, 10, .93),
            (-101, 55, 0, 9, 1), (-94, 64, 0, 7, 1), (-78, 70.5, 3, 4, 1),
            (-54, 71.5, 13, 2, 1), (-31, 66, 17, 0, 1), (-3, 51, 16, -2, 1),
            (29, 34, 12, -3, 1), (59, 24, 8, -2, 1), (92, 19, 4, 0, 1),
            (108, 18, 0, 1, 1), (120, 17, 0, 1, 1), (129, 13.5, 0, 1, .93),
            (134, 9, 0, 1, .78), (137, 1, 0, 1, .42)]
# Layer heights above the rocker line. The cover skin wraps the padding and
# shell edges, then folds under the shell as on a stapled or bonded saddle.
SHELL, FOAM, TOP, SKIN, FOLD = (-3, 1), (1, 11.4), 13, 1.6, 5.5
ARC, SPAN, MID = 4, 10, 5


def crown(row, u):
    x, w, slot = row[:3]
    t = min(1, max(0, (u-slot)/max(w-slot, .01)))
    # Without a cutout the arch starts flat, so the two halves meet smoothly.
    return (3*sin(pi*t)**(2-min(1, slot/5))-6*t**4)*min(1, w/35)


def taper(row, u, h):
    """Padding thins toward the wing edge; the shell keeps its thickness."""
    x, w, slot = row[:3]
    t = min(1, max(0, (u-slot)/max(w-slot, .01)))
    base = h-crown(row, u)
    return h-3.5*t**4*min(1, w/35)*max(0, min(base, TOP)-FOAM[0])/(TOP-FOAM[0])


def at(row, side, u, h):
    """Map section coordinates (lateral u, height h) to the bike in mm."""
    x, _, _, lift, roll = row
    return CLAMP+Vector((x, side*u, 37+lift+MID+(taper(row, u, h)-MID)*roll))


def row_at(x):
    for a, b in zip(STATIONS, STATIONS[1:]):
        if a[0] <= x <= b[0]:
            k = (x-a[0])/(b[0]-a[0])
            return tuple(p+(q-p)*k for p, q in zip(a, b))
    return STATIONS[0] if x < STATIONS[0][0] else STATIONS[-1]


def underside(x, u):
    row = row_at(x)
    return at(row, 1, u, SHELL[0]+crown(row, u)).z


def arc(cx, cy, r, a, b):
    return [(cx+r*sin(radians(a+(b-a)*i/ARC)), cy+r*cos(radians(a+(b-a)*i/ARC)))
            for i in range(ARC+1)]


def radii(row):
    _, w, slot = row[:3]
    f = min(1, slot/5)
    return f, min(7, .28*(w-slot)), min(4, slot*.8)


def upper(row, d, top, R, ri):
    """Cutout edge, crowned top and rolled outer edge of one face."""
    _, w, slot = row[:3]
    f = radii(row)[0]
    a = slot+d*f
    b = max(a+.1, w-d)
    R, ri = max(0, min(R, (b-a)*.4)), max(0, min(ri, (b-a)*.25))
    h = lambda u: top+crown(row, u)
    pts = arc(a+ri, h(a+ri)-ri, ri, -90, 0)
    pts += [(u, h(u)) for u in (a+ri+(b-R-a-ri)*i/SPAN for i in range(1, SPAN))]
    return pts+arc(b-R, h(b-R)-R, R, 0, 90), a, b


def lower(row, a, b, bot, rb, rbi):
    h = lambda u: bot+crown(row, u)
    pts = arc(b-rb, h(b)+rb, rb, 90, 180)
    pts += [(u, h(u)) for u in (b-rb-(b-rb-a-rbi)*i/SPAN for i in range(1, SPAN))]
    return pts+arc(a+rbi, h(a)+rbi, rbi, 180, 270)


def slab(row, lo, hi, R, ri, rb):
    f = radii(row)[0]
    top, a, b = upper(row, SKIN, hi, R, ri)
    return top+lower(row, a, b, lo, rb, rb*f)


def skin_face(row, d, top, bot):
    """One face of the cover, from the cutout fold to the outer fold."""
    f, R, ri = radii(row)
    pts, a, b = upper(row, d, top, R-d, ri-d*f)
    h = lambda u: bot+crown(row, u)
    # Limit the underside return at the narrow nose and tail. A full-width
    # fold there would run past the centreline into the opposite half.
    fold = min(FOLD, (b-a)*.45)
    rb = min(2-d, fold*.8)
    # The cover only drops into the cutout as far as the opening is deep.
    inner = top+crown(row, a)-(top-bot)*f
    side = arc(a+rb*f, inner+rb*f, rb*f, 180, 270)
    return ([(a+fold*f, inner)]+side+pts+arc(b-rb, h(b)+rb, rb, 90, 180)
            + [(b-fold, h(b-fold))])


def surface(row, u):
    """Top of the padding at u, following its rolled edges."""
    f, R, ri = radii(row)
    pts = upper(row, SKIN, FOAM[1], R-SKIN, ri-SKIN*f)[0]
    for (u0, h0), (u1, h1) in zip(pts, pts[1:]):
        if u0 <= u <= u1:
            return h0+(h1-h0)*(u-u0)/max(u1-u0, 1e-6)
    return pts[-1][1] if u > pts[-1][0] else pts[0][1]


def lattice(g, s, a, b):
    """Tetrahedral beams, open on all sides, clipped to the padding envelope."""
    def pt(row, t, h):
        f = radii(row)[0]
        lo, hi = row[2]+SKIN*f+.8, row[1]-SKIN-1.2
        u = lo+(hi-lo)*t
        return at(row, s, u, min(h, surface(row, u)-1.1)+crown(row, u))
    n = max(1, round((b[0]-a[0])/6))
    for i in range(n):
        rows = [tuple(x+(y-x)*(i+j)/n for x, y in zip(a, b)) for j in (0, .5, 1)]
        m = max(1, round((rows[1][1]-rows[1][2])/6))
        for j in range(m):
            peak = pt(rows[1], (j+.5)/m, 11)
            for row in (rows[0], rows[2]):
                for t in [j/m, (j+1)/m]:
                    g.rod(pt(row, t, 1.5), peak, .94, 'foam', 5)
            g.rod(peak, pt(rows[2], (j+.5)/m, 10), .85, 'alloy', 5)


def shell_rows():
    # Densify the rim without moving the measured cross sections or
    # changing the lattice and rail pickup points. Clamp at the slot ends.
    widths = curve([row[:3] for row in STATIONS],2)
    heights = curve([(row[3],row[4],0) for row in STATIONS],2)
    return [(p.x,p.y,max(0,p.z),q.x,min(1,q.y)) for p,q in zip(widths,heights)]


def build(cat, detail=False):
    rows = shell_rows()
    g = part(cat, 'saddle-cover', (0, 0, 152), CLAMP+Z*(37+TOP))
    for s in (-1, 1):
        g.loft([[at(row, s, *p) for p in skin_face(row, 0, TOP, SHELL[0]-SKIN)
                 + skin_face(row, SKIN, FOAM[1], SHELL[0])[::-1]] for row in rows], 'leather')
    g.finish(collapse_edges=True,join_center=True)

    g = part(cat, 'saddle-padding', (0, 0, 97), CLAMP+Z*(37+FOAM[0]))
    for s in (-1, 1):
        if detail:
            for a, b in zip(STATIONS, STATIONS[1:]):
                lattice(g, s, a, b)
            # A thin printed base skin keeps the beams on one bonded footprint.
            g.loft([[at(row, s, *p) for p in slab(row, FOAM[0], FOAM[0]+1.2, 1, 1, 0)]
                    for row in rows], 'foam')
        else:
            g.loft([[at(row, s, *p) for p in slab(row, *FOAM, radii(row)[1]-SKIN,
                                                    radii(row)[2]-SKIN*radii(row)[0], 0)]
                    for row in rows], 'foam')
    g.finish(collapse_edges=True,join_center=True)

    g = part(cat, 'saddle-shell', (0, 0, 39), CLAMP+Z*(37+SHELL[0]))
    for s in (-1, 1):
        g.loft([[at(row, s, *p) for p in slab(row, *SHELL, 1.4, 1.2*radii(row)[0], 1.6)]
                for row in rows], 'carbon')
        # Raised lip around the cutout carries load past the opening.
        g.tube([at(row, s, row[2]+SKIN+1.6, SHELL[0]+crown(row, row[2]+SKIN+1.6)-.6)
                for row in STATIONS[5:12]], 1.5, 'carbon', 8)
    # Moulded rail cups: two in the rear wings and one in the nose.
    for s in (-1, 1):
        x, y = -83, 45
        g.tube([Vector((CLAMP.x+d,s*u,underside(d,u)-3.2)) for d,u in
                [(-92,46),(-86,45),(-80,44),(-73,41)]],
               [(5,3.8),(9,5.7),(8,5.6),(4,3.6)],'ink',24,Y)
    g.block(Vector((CLAMP.x+111, 0, underside(111, 0)-2.6)), (18, 22, 7), 'ink', 3)
    g.finish(collapse_edges=True,join_center=True)

    g = part(cat, 'saddle-shape', (0, 0, 192), CLAMP+Z*48)
    opening = [i for i,row in enumerate(rows) if row[2]>0]
    rim = rows[opening[0]-1:opening[-1]+2]
    for s in (-1, 1):
        path = []
        # End the piping where the slot closes. Running both mirrored
        # strands down the solid nose left a doubled ridge and two cut ends.
        for row in rim:
            f, _, ri = radii(row)
            r = ri+.5
            u = max(0, row[2]+ri-r*.71)
            path.append(at(row, s, u, TOP+crown(row, row[2]+ri)-ri+r*.71))
        g.tube(path, [min(1.4,.35+.55*min(i,len(path)-1-i))
                      for i in range(len(path))], 'dark',16)
    g.finish()

    g = part(cat, 'saddle-rails', (0, 0, -18), CLAMP)
    rear = [underside(-84, 45)-CLAMP.z-2, underside(-77, 43)-CLAMP.z-7]
    side = [(-85, 45.5, rear[0]), (-77, 43, rear[1]), (-62, 36, 15), (-37, 22, 4), (34, 22, 4),
            (68, 15.5, 9), (92, 10, 21), (106, 8.5, 30.5)]
    nose = [(115, 4.5, 33.5), (117.5, 0, 34)]
    path = ([(x, -y, z) for x, y, z in side]+[(x, -y, z) for x, y, z in nose]
            + [(x, y, z) for x, y, z in nose[-2::-1]]+side[::-1])
    path = [CLAMP+Vector(q) for q in path]
    # One bent rod: the nose turn is continuous and the two tails seat in the rear cups.
    # Do not let the spline bow out of the straight clamping section.
    rail = curve(path,6)
    for point in rail:
        if -37 <= point.x-CLAMP.x <= 34:
            point.y = 22 if point.y > 0 else -22
            point.z = CLAMP.z+4
    g.tube(rail,3.5,'alloy',24)
    for y in (-22, 22):
        # Printed limit marks bound the straight clamp zone.
        for x in (-33, 30):
            g.rod(CLAMP+Vector((x-.7, y, 4)), CLAMP+Vector((x+.7, y, 4)), 3.62, 'edge', 16)
        for x in (-29,-26,24,27):
            g.ring(CLAMP+Vector((x,y,4)),X,3.61,3.4,.55,'dark',24,.06)
    g.finish()

    x = -89
    top = underside(x, 0)
    g = part(cat, 'saddle-mount', (-54, 0, -30), Vector((CLAMP.x+x+4, 0, top-6)))
    g.block(Vector((CLAMP.x+x, 0, top-4)), (21, 46, 8), 'ink', 4)
    for s in [-1, 1]:
        q = Vector((CLAMP.x+x, 15*s, top-10))
        g.ring(q,Z,6.8,5,6,'carbon',32)
        g.ring(q,Z,5,2.6,6.2,'steel',28)
    g.finish()

    # Two-bolt clamp: a cradle under the rails, a grooved plate over them and
    # barrel nuts across the top. Rails stay visible in the slit between.
    g = part(cat, 'seatpost-clamp', (0, 0, -74), CLAMP)
    g.block(CLAMP-Z*2.8, (44, 51, 6.4), 'dark', 2.4)
    g.block(CLAMP+Z*9.8, (36, 50.5, 4.4), 'dark', 1.8)
    for s in (-1, 1):
        rail_center = CLAMP+Y*s*22+Z*4
        for a, length in ((pi+.24,42),(.24,35)):
            g.ring(rail_center,X,5.35,3.54,length,'dark',24,.32,pi-.48,a)
        p = CLAMP+X*13*s
        g.rod(p-Z*9, p+Z*14, 2.5, 'steel', 12)
        g.bolt(p-Z*9, -Z, 4.2)
        g.rod(p+Z*14.5-Y*7, p+Z*14.5+Y*7, 3.4, 'steel', 16)
    g.finish()
