"""Compact profile modeller. Each moving assembly batches all its static solids."""
from math import cos, sin, pi, tau
import bpy
import bmesh
from mathutils import Vector
from lib.materials import material

X, Y, Z = (Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
O = Vector()


def radial(a, axis=Y):
    if axis == Y:
        return X*cos(a) + Z*sin(a)
    if axis == X:
        return Y*cos(a) + Z*sin(a)
    if axis == Z:
        return X*cos(a) + Y*sin(a)
    # Tilted sockets and end plugs need a circular section normal to the
    # shaft. Preserve the clocking above for the animated principal axes.
    u = (Y if abs(axis.y) < .9 else X).cross(axis).normalized()
    return u*cos(a) + axis.cross(u)*sin(a)


def arc(p, r, a, b, count=20, axis=Y):
    return [Vector(p)+radial(a+(b-a)*i/count, axis)*r for i in range(count+1)]


def curve(points, steps=5):
    pts = [Vector(p) for p in points]
    padded = [pts[0], *pts, pts[-1]]
    path = []
    for a, b, c, d in zip(padded, padded[1:], padded[2:], padded[3:]):
        for i in range(steps):
            t = i / steps
            path.append(b + .5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a))))
    return path+[pts[-1]]


def thread(p, axis, radius, length, turns, n=28):
    return [Vector(p)+axis*(length*i/(n*turns))+radial(tau*i/n, axis)*radius
            for i in range(n*turns+1)]


class Shape:
    def __init__(self, parent, name=''):
        self.parent = parent
        self.name = 'MESH_' + (name or parent.name.split('_', 1)[-1])
        self.verts, self.faces, self.indices, self.keys = [], [], [], []

    def loft(self, rows, mat, loop=False, caps=True, closed=True):
        if mat not in self.keys:
            self.keys.append(mat)
        start = len(self.verts)
        count, n = len(rows), len(rows[0])
        for row in rows:
            self.verts.extend(row)
        before = len(self.faces)
        for i in range(count if loop else count-1):
            a, b = start+i*n, start+((i+1) % count)*n
            for j in range(n if closed else n-1):
                k = (j+1) % n
                self.faces.append((a+j, a+k, b+k, b+j))
        if caps and not loop:
            self.faces.extend((tuple(reversed(range(start, start+n))),
                               tuple(range(start+n*(count-1), start+n*count))))
        self.indices.extend([self.keys.index(mat)]*(len(self.faces)-before))

    def tube(self, pts, radius, mat, n=12, ref=None, aero=0):
        pts = list(map(Vector, pts))
        rows = []
        # Parallel-transport a cross-section to avoid twisting through drop bends.
        u = ref
        for i, p in enumerate(pts):
            tangent = (pts[min(i+1, len(pts)-1)] - pts[max(0, i-1)]).normalized()
            if u is None or abs(tangent.dot(u)) > .995:
                u = Y if abs(tangent.y) < .9 else X
            v = tangent.cross(u).normalized()
            u = v.cross(tangent).normalized()
            r = radius[i] if isinstance(radius, list) else radius
            w, h = r if isinstance(r, tuple) else (r, r)
            row = []
            for j in range(n):
                a = tau*j/n
                # A rounded leading edge with a clipped trailing profile.
                row.append(p + u*(w*cos(a)*(1+aero*sin(a))) + v*(h*max(-1+aero, sin(a))))
            rows.append(row)
        self.loft(rows, mat)

    def rod(self, p, q, r, mat, n=16):
        self.tube([p, q], r, mat, n)

    def lathe(self, p, axis, profile, mat, n=48, span=tau, angle=0):
        p = Vector(p)
        full = span == tau
        self.loft([[p+axis*d+radial(angle+span*i/n, axis)*r for d, r in profile]
                   for i in range(n if full else n+1)], mat, loop=full)

    def ring(self, p, axis, r, inner, width, mat, n=48, bevel=.25, span=tau, angle=0):
        d, b = width/2, min(bevel, width*.35, (r-inner)*.35)
        profile = [(-d, inner), (-d, r-b), (b-d, r), (d-b, r), (d, r-b), (d, inner)]
        if not b:
            profile = [(-d, inner), (-d, r), (d, r), (d, inner)]
        self.lathe(p, axis, profile, mat, n, span, angle)

    def ball(self, p, r, mat, n=12):
        steps = max(5, n//2)
        start = len(self.verts)
        angles = [pi*(i/steps-.5) for i in range(1,steps)]
        self.loft([[p+Z*(r*sin(a))+radial(tau*j/n,Z)*(r*cos(a)) for j in range(n)]
                   for a in angles], mat, caps=False)
        # A single vertex per pole avoids collapsing tiny cap rings when
        # the complete assembly is quantized for glTF.
        for sign, row in ((-1,start), (1,start+n*(steps-2))):
            pole = len(self.verts)
            self.verts.append(p+Z*(sign*r))
            self.faces.extend((pole,row+j,row+(j+1)%n) for j in range(n))
            self.indices.extend([self.keys.index(mat)]*n)

    def block(self, p, size, mat, b=1, axis=Z):
        w, h, d = (s/2 for s in size)
        u, v = (X, Y) if axis == Z else ((X, Z) if axis == Y else (Y, Z))
        b = min(b, w*.93, h*.93, d*.9)
        profile = []
        for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            a = len(profile)//4*pi/2
            profile.extend([u*(sx*(w-b)+b*cos(a+j*pi/6))+v*(sy*(h-b)+b*sin(a+j*pi/6)) for j in range(4)])
        self.loft([[Vector(p)+axis*z+q*s for q in profile]
                   for z, s in [(-d, 1-b*.24/min(w,h)), (b-d, 1), (d-b, 1), (d, 1-b*.24/min(w,h))]], mat)

    def bolt(self, p, axis, r=3, mat='steel', sign=1):
        p = Vector(p)
        out = axis*sign
        # Match the circular head to six straight socket walls. Keep the
        # recess below the bevel even on the reverse side of a mirrored part.
        rows = []
        for i in range(24):
            a = tau*i/24
            ray = radial(a,axis)*r
            corner = .43/cos((i%4-2)*pi/12)
            rows.append([p+ray*w+out*(r*h) for w,h in (
                (corner,-.27),(.93,-.27),(1,-.2),(1,.17),(.90,.28),
                (corner+.055,.28),(corner,.22))])
        self.loft(rows,mat,loop=True)
        self.rod(p-out*r*.27,p-out*r*.09,.51*r,'black',6)

    def gear(self, p, teeth, radius, hole, width, mat='steel', axis=Y, phase=0, inward=False):
        d = width/2
        rows = []
        for i in range(teeth):
            for t, f in ((0, -1), (.22, -1), (.37, .84), (.48, 1), (.69, .85), (.81, -1)):
                ray = radial(phase+tau*(i+t)/teeth, axis)
                edge = radius + f*min(2.65, radius*.1)
                if inward:
                    edge = radius + (t-.45)*4
                rows.append([p+ray*r+axis*z for r,z in
                             ((hole,-d), (edge-.4,-d), (edge,-d*.5), (edge,d*.5), (edge-.4,d), (hole,d))])
        self.loft(rows, mat, loop=True)

    def finish(self, name=None, *, collapse_edges=False):
        if not self.verts:
            return
        mesh = bpy.data.meshes.new(name or self.name)
        off = Vector(self.parent.get('origin_mm', (0, 0, 0)))
        mesh.from_pydata([(v-off)*.001 for v in self.verts], [], self.faces)
        for key in self.keys:
            mesh.materials.append(material(key))
        mesh.polygons.foreach_set('material_index', self.indices)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        if collapse_edges:
            # A rounded section can taper to a point, e.g. at the end of
            # a saddle cutout. Collapse only connected zero-length edges.
            bmesh.ops.dissolve_degenerate(bm, edges=list(bm.edges), dist=1e-8)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.polygons.foreach_set('use_smooth', [True]*len(mesh.polygons))
        mesh.use_auto_smooth = True
        mesh.auto_smooth_angle = .70
        mesh.update()
        obj = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.parent = self.parent
        return obj


def fuse(obj, size=2.4, smooth_steps=6):
    """Blend carbon tube junctions at layup scale, before adding metal inserts."""
    view = bpy.context.view_layer
    view.objects.active = obj
    obj.select_set(True)
    obj.data.remesh_voxel_size = size/1000
    bpy.ops.object.voxel_remesh()
    smooth = obj.modifiers.new('Layup', 'SMOOTH')
    smooth.factor = .78
    smooth.iterations = smooth_steps
    dec = obj.modifiers.new('Surface', 'DECIMATE')
    dec.ratio = .32
    for modifier in (smooth, dec):
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    obj.data.polygons.foreach_set('use_smooth', [True]*len(obj.data.polygons))
    obj.select_set(False)
