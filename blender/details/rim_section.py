from math import sin, cos
from lib.geom import X, Y, Z, O, Vector, Shape
from lib.hierarchy import empty, part


def build():
    root=empty('RimSection')
    # Bend each actual hollow cross section along a short arc of a 622 rim.
    def segment(g, section, material):
        rows=[]
        for j in range(31):
            a=(j-15)*.009
            rows.append([Vector(((311+z)*sin(a),y,(311+z)*cos(a)-311)) for y,z in section])
        g.loft(rows,material)
    g=part(root,'rim-wall',(0,0,-20),-Z*24,direction=(1,-.45,.45))
    for s in [-1,1]:
        segment(g,[(s*y,z) for y,z in [(14,-4),(14,-15),(11,-31),(7,-42),(3,-46),
                  (0,-46),(0,-43),(3,-43),(5,-41),(9,-30),(12,-15),(12,-4)]],'carbon')
        for j in range(5):
            segment(g,[(s*y,z-j*1.1) for y,z in [(14,-7),(14.1,-7),(14.1,-7.38),(14,-7.38)]],'dark')
    g.finish()
    for kind in ('external','internal','bonded'):
        ends = Shape(g.parent,'section-'+kind)
        for x in (-28,28):
            axis = Vector((sin(x/311),0,cos(x/311)))
            port = axis*265-Z*311
            if kind == 'bonded':
                ends.tube([port-axis*12,port,port+axis*2],[(.7,1.6),(2,5),(2.4,6)],'carbon')
            else:
                body = port+axis*(6 if kind=='internal' else -3)
                ends.ring(body,axis,2.4,1,10,'steel',8)
                ends.ring(port+axis*3,axis,3.4,1,2,'gold',24)
                ends.ring(body-axis*4.4,axis,2.55,1.1,1.2,'alloy',12)
        ends.finish()['nipple'] = kind

    g=part(root,'rim-bed',(0,0,7),O,direction=(1,-.5,.5))
    for kind, section in {
        'hooked': [(0,-5),(6,-5),(8,-4),(14,-4),(14,6),(9.6,6),(9.6,4),(11,3),(11,0),(7,0),(5,-3),(0,-3)],
        'hookless': [(0,-5),(6,-5),(8,-4),(14,-4),(14,6),(11,6),(11,0),(7,0),(5,-3),(0,-3)],
        'tubular': [(0,-5),(14,-5),(14,5),(11,3),(8,1),(4,-.6),(0,-1)],
    }.items():
        bed = Shape(g.parent,'bed-'+kind)
        for s in [-1,1]:
            segment(bed,[(y*s,z) for y,z in section],'alloy')
        bed.finish()['bed'] = kind
    g=part(root,'rim-tape',(0,0,21),Z,direction=(1,-.45,.55))
    for kind in ('tubular','beaded'):
        tape = Shape(g.parent,'tape-'+kind)
        upper = [(-11,.45),(-7,.45),(-5,-2.5),(5,-2.5),(7,.45),(11,.45)]
        if kind=='tubular':
            upper = [(-11,3.5),(-8,1.5),(-4,-.1),(0,-.5),(4,-.1),(8,1.5),(11,3.5)]
        segment(tape,upper+[(y,z-.45) for y,z in reversed(upper)],'gold')
        tape.finish()['bed'] = kind

    # Cut through the casing so the tube, open beads and sewn base can be
    # compared without looking through the opaque tyre of the full bicycle.
    g=part(root,'rim-tire',(0,0,40),Z*14,direction=(1,-.46,.25))
    for s in (-1,1):
        profile = [(0,28),(5,27.1),(10,24),(13,19),(14,14),(13,9),(12,9),
                   (12.6,14),(11.4,18.6),(8.9,22.7),(4.5,25.4),(0,26)]
        segment(g,[(s*y,z) for y,z in profile],'rubber')
        segment(g,[(s*y,z) for y,z in [(14,14),(13,9),(13.3,9),(14.3,14),(13.3,19),(13,19)]],'tan')
    g.finish()
    for kind, profile in {
        'beaded': [(13,9),(10,4),(11,2),(10,.4),(8,.4),(7,2),(8,4),(12,9)],
        'tubular': [(13,9),(11,4),(8,1.5),(4,0),(0,-.5),(0,1),(4,1.5),(7,3),(10,5),(12,9)]
    }.items():
        lower = Shape(g.parent,'casing-'+kind)
        for s in (-1,1):
            segment(lower,[(s*y,z) for y,z in profile],'rubber')
        lower.finish()['bed'] = kind
    tube = Shape(g.parent,'inner-tube')
    for s in (-1,1):
        arc = [(s*r*sin(i*.15708),13.5+r*cos(i*.15708)) for r,steps in
               ((11.2,range(21)),(10.4,range(20,-1,-1))) for i in steps]
        segment(tube,arc,'foam')
    tube.finish()['tube'] = True
    return root
