"""Road side-pull brakes in local millimetres, +X outwards, +Z away from the axle.

The complete bike and the exploded mechanisms share these forgings. Keep both
cable seats on a common datum so a kit swap doesn't detach the frame's housing.
"""
from math import pi, tau
import bpy
from mathutils import Matrix
from lib.geom import O, X, Y, Z, Shape, Vector, curve, radial, thread
from lib.materials import FINISH
from parts import lettering
from parts.rotors import chaikin, stadium

BARREL = Vector((1,-34,64))
CLAMP = Vector((9,-35,29))
PIVOT = 29.5
SPACING = 49
FINISH.update({
    'brake-black': ('15171c',.60,.24), 'brake-slate': ('484c54',.69,.27),
    'brake-gloss': ('232429',.55,.18), 'brake-satin': ('272930',.50,.37),
    'brake-insert': ('383536',.03,.69), 'brake-edge': ('929ba5',.71,.24),
})
FINISHES = {'dura-ace':'brake-black','ultegra':'brake-slate','rival':'brake-satin',
            'chorus':'brake-gloss','under':'brake-slate'}


def pivot(kit,direct,side):
    if side<0 and not direct and kit in ('rival','chorus'):
        return Z*48
    return Y*(side*SPACING/2)+Z*PIVOT


def hardware(g,kit,direct):
    if not direct:
        center = Z*48
        g.rod(center-X*27,center+X*4,3.06,'steel',24)
        g.ring(center-X*4.6,X,7.4,3.12,4.2,'alloy',32,.4)
        g.ring(center-X*25,X,5.3,2.9,3.7,'dark',32,.38)
        if not g.overview:
            g.tube(thread(center-X*26,X,3.03,11,12,16),.18,'steel',6)
        # A single recessed bolt holds the yoke. Older asymmetric designs
        # use the central fixing itself as one of their working pivots.
        pts = [pivot(kit,direct,-1),Y*(-14)+Z*43,center,Y*14+Z*43,pivot(kit,direct,1)]
        if kit in ('rival','chorus'):
            pts=pts[2:]
        g.tube(curve([p-X*2 for p in pts],4),(3.3,4.2),'brake-black',20,X)
    for s in (-1,1):
        q = pivot(kit,direct,s)
        if direct:
            g.ring(q-X*4.2,X,6.1,2.8,4.8,'alloy',36,.3)
            g.rod(q-X*14,q+X*9,2.45,'steel',24)
            if not g.overview:
                g.tube(thread(q-X*13.9,X,2.47,7,8,18),.18,'steel',6)
        g.ring(q+X*3.2,X,5.6,2.4,11.5,'dark',36,.5)
        g.ring(q+X*9.2,X,5,2.7,1.3,'steel' if kit=='chorus' else 'black',36)
        g.bolt(q+X*10,X,3.65,'brake-edge' if kit!='dura-ace' else 'dark')
    if kit in ('dura-ace','ultegra') and not direct:
        g.bolt(Z*53.2-X*2,Z,2.5,'alloy')


def arm(g,kit,direct,side):
    finish = FINISHES[kit]
    pin = pivot(kit,direct,side)
    # The shoes slide radially in open slots. The winding of the profile is
    # independent of side, so the bevel stays outside each slot.
    base = 25.8*side
    slot = stadium((base,0),pi/2,13.2,5.9,8)
    outer = stadium((base,.6),pi/2,21.6,10,9)
    g.plate(O,[outer,slot],-5.1,2.5,finish,.52,frame=(Y,Z))
    shoulder = [Vector((1.3,base,8)),Vector((2,side*26.1,15)),
                Vector((2.6,side*25.9,22)),Vector((3,side*24.5,29.5))]
    if pin.y==0:
        shoulder += [Vector((2.2,-21,38)),Vector((1,-12,46)),pin]
    g.tube(curve(shoulder,4),(3.85,4.5),finish,20,X)
    if side<0:
        # The housing stop sits on the back arm. Light passes through the
        # triangular web of the Rival and Campagnolo castings.
        hollow = kit in ('rival','chorus')
        outline = [(-29,28),(-19,31),(-14,42),(-2,44),(8,45),(14,49),(-4,54),
                   (-21,62),(-30,68),(-36,66),(-35,60),(-27,53),(-24,44)]
        if kit=='under':
            outline = [(-29,28),(-18,30),(-14,42),(8,44),(11,49),(-8,51),
                       (-31,66),(-36,65),(-34,60),(-25,49)]
        loops=[chaikin(outline)]
        if hollow:
            loops.append(chaikin([(-21,48),(-21,58),(-8,50)],2))
        g.plate(O,loops,-4.5,2.3,finish,.72,frame=(Y,Z))
        g.ring(BARREL,Z,5.7,2.65,6.4,finish,28,.65)
        g.tube(curve([BARREL-X*2,Vector((0,-23,57)),Vector((1,-11,52)),Z*48]),
               (2.2,2.6),finish,18,X)
        return
    # The face arm carries the pinch bolt. The bottom of the arch must
    # clear the 30 mm casing even at mid-stroke.
    outer = [(-41,30),(-38,35),(-26,39),(-14,45),(1,51),(13,49),
             (24,42),(31,34),(31,27),(27,23),(21,24),(16,34),
             (8,39),(-5,40),(-19,36),(-30,30),(-35,24),(-40,25)]
    if kit=='rival':
        outer = [(-41,29),(-36,36),(-13,44),(7,51),(21,45),(30,34),(29,25),
                 (22,24),(16,35),(8,40),(-5,40),(-23,34),(-36,23)]
    if kit=='under':
        outer = [(-40,29),(-37,36),(-10,46),(7,49),(25,42),(30,30),
                 (26,23),(21,24),(15,37),(2,40),(-10,39),(-36,24)]
    loops=[chaikin(outer)]
    if kit=='chorus' and not direct:
        loops.append(chaikin([(-28,36),(-13,42),(3,48),(16,45),(12,42),(-9,42),(-28,34)],2))
    g.plate(O,loops,-10.5,-4.75,finish,.62,frame=(Y,Z))
    g.ring(CLAMP-X*1.5,X,5.8,2.4,6.9,finish,32,.68)
    if kit in ('dura-ace','ultegra','rival'):
        facet=[(-33,34.6),(-17,41.8),(-2,47.8),(7,48.4),(14,46.1),
               (6,44),(-8,42.6),(-24,36.9)]
        g.plate(O,[chaikin(facet)],-10.74,-10.36,
                'steel' if kit=='rival' else 'brake-slate',.08,frame=(Y,Z))


def arm_mark(mesh,kit,direct,origin=O):
    # Project onto the moving face arm. The open Chorus bridge has no
    # continuous landing for type, nor does the hidden chainstay brake.
    if kit=='under' or (kit=='chorus' and not direct):
        return
    label={'dura-ace':'DURA-ACE','ultegra':'ULTEGRA','rival':'RIVAL','chorus':'Campagnolo'}[kit]
    path=curve([origin+Y*y+Z*z for y,z in
                [(-30,34),(-23,37.2),(-14,40.8),(-7,43.6),(1,45.6),(8,46.2)]],5)
    mark=lettering.project(mesh,path,label,'Arial Bold Italic',15 if kit=='rival' else 21,
                           2.5,.52,.15,'black' if kit=='rival' else 'edge',
                           'brake-signature',front=True,lift=.08,resolution=4)
    mark['lettering']=True
    return mark


def holder(g,kit,side):
    # A continuous U-channel faces the rim. The stop and the small retaining
    # screw are at opposite ends, mirrored for the two shoes.
    s=side
    g.rod(Y*s*20.5,Y*s*32,2.75,'steel',20)
    for y,r,t,mat in [(22.1,5.5,2.2,'alloy'),(30.9,5.1,1.1,'steel'),(32.3,4.75,1.8,'dark')]:
        g.ring(Y*s*y,Y,r,2.8,t,mat,24,.27)
    g.bolt(Y*s*33.5,Y,4.2,'steel',s)
    finish = 'dark' if kit in ('ultegra','under') else 'brake-black'
    g.block(Y*s*20.6,(51,9.8,2.5),finish,1.1,Y)
    for z in (-4.4,4.4):
        g.block(Y*s*19.2+Z*z,(49,1.4,2.4),finish,.55,Y)
    g.block(X*24.6+Y*s*19.1,(1.5,9,3),finish,.6,Y)
    g.bolt(-X*21.3+Y*s*22,Y,1.6,'steel',s)
    if kit!='rival':
        # Lead-in guide below the trailing end of the cartridge.
        g.tube(curve([X*x+Z*z+Y*s*y for x,z,y in [(-20,-3,21),(-17,-8,20),
                    (-13,-11,19.5),(-7,-10,19.4),(-6,-4,20.7)]],3),.96,'dark',10)


def insert(g,kit,side):
    # A thin common backing keeps the separate tread lands attached.
    # The rest position gives 1.1 mm clearance per side on a 28 mm rim.
    s=side
    g.block(Y*s*18.96,(48,7.4,1.65),'brake-insert',.56,Y)
    count = 3 if kit in ('chorus','rival') else 4
    for i in range(count):
        width = 48/count
        x = -24+(i+.5)*width
        start=len(g.verts)
        g.block(X*x+Y*s*16.82,(width-1.05,8.1,3.44),'brake-insert',.69,Y)
        # Skew the drainage cuts, while keeping the two outer ends square.
        for v in g.verts[start:]:
            v.x += v.z*.19*max(0,min(1,(24-abs(v.x))/2))


def adjuster(g,kit,side):
    if side<0:
        if kit=='under':
            g.ring(BARREL+Z*6,Z,3.65,1.25,10,'dark',24)
            return
        g.ring(BARREL+Z*2,Z,3.5,1.1,16,'alloy',28,.32)
        if not g.overview:
            g.tube(thread(BARREL-Z*6,Z,3.4,7,8,18),.19,'dark',6)
        height=8 if kit=='rival' else 4.3
        g.ring(BARREL+Z*6,Z,5.1,3.4,height,'black',32,.42)
        g.ring(BARREL+Z*9.6,Z,4.1,2.54,2.6,'steel' if kit=='chorus' else 'dark',24)
        for j in range(12):
            q=BARREL+radial(tau*j/12,Z)*5
            g.rod(q+Z*(6-height*.38),q+Z*(6+height*.38),.42,'brake-edge',8)
        return
    g.ring(CLAMP+X*2.5,X,5.1,2.5,3.4,'alloy',32,.36)
    g.bolt(CLAMP+X*4.6,X,3.85,'steel')
    if kit not in ('chorus','under'):
        # Campagnolo releases at the hood, the hidden rear brake in-line.
        g.tube(curve([CLAMP+X*3-Y,Z*23-Y*37+X*13,Z*17-Y*36+X*13,
                      Z*14-Y*35+X*12]),(1.5,2.6),'brake-satin',16,X)


def spring(g,kit):
    r = 2.45 if kit=='under' else 3.45
    for s in (-1,1):
        p = Y*s*18+Z*37-X*4
        g.tube(thread(p,X,r,4,2,20),.73,'steel',8)
        g.tube(curve([Y*s*y+Z*z-X*x for y,z,x in [(25,26,1),(23,33,3),
                  (18,37+r,4),(10,43,4),(0,44,4)]]),.76,'steel',10)


def build(parent,spec,side,kit='dura-ace',direct=False,*,study=False,template=None,spacer=0):
    from parts.brakes import rim_basis
    p, face, w = rim_basis(spec)
    origin = Vector(parent['origin_mm'])
    suffix = '' if kit in ('dura-ace','under') else '-'+kit
    name = f'MESH_rim-brake{suffix}-{side}'
    # A front/rear pair shares the casting in caliper-local coordinates.
    # Only the mounting plane changes. The viewer clones resized attributes.
    if template:
        mesh = template.copy()
        mesh.name = name
        bpy.context.scene.collection.objects.link(mesh)
        for child in template.children:
            mark=child.copy()
            mark.parent=mesh
            bpy.context.scene.collection.objects.link(mark)
    else:
        g = Shape(parent)
        g.overview = not study
        hardware(g,kit,direct)
        if spacer:
            g.ring(Z*48-X*(6.7+spacer/2),X,6.5,3.14,spacer,'alloy',28,.25)
        for s in (-1,1):
            arm(g,kit,direct,s)
            holder(g,kit,s)
            insert(g,kit,s)
            adjuster(g,kit,s)
        spring(g,kit)
        g.verts[:] = [origin+v for v in g.verts]
        mesh = g.finish(name)
        mark=arm_mark(mesh,kit,direct,origin)
        if mark:
            mark.parent=mesh
    mesh.location = (p-origin)*.001
    mesh.rotation_mode = 'QUATERNION'
    mesh.rotation_quaternion = Matrix((face,w.cross(face),w)).transposed().to_quaternion()
    mesh['rimKit'] = kit
    mesh['rimMount'] = 'direct' if direct else 'center'
    # glTF extras keep Blender axes. Store the reference points explicitly
    # in glTF-local metres for the viewer's rigid pad displacement.
    q = (p-origin)*.001
    anchor = (p+w*PIVOT-origin)*.001
    mesh['rim_pivot'] = [anchor.x,anchor.z,-anchor.y]
    mesh['rim_radial'] = [w.x,w.z,-w.y]
    mesh['rim_pad'] = [q.x,q.z,-q.y]
    return mesh
