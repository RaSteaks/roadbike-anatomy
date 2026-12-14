"""Typeset surface markings and paint transitions on fused carbon shells."""
from math import exp
from pathlib import Path
import bpy
import bmesh
from config import BB, CROWN, STEER
from lib.geom import X, Y, Z, Shape, Vector, curve
from lib.materials import FINISH, material

# Typeset brand names. Both the font data and temporary curve stay out of the GLB.
# Width along the down tube, cap height and relative centre on the working profile.
# System faces chosen for the character of each wordmark: rounded lowercase
# for Cervélo and Orbea, geometric DIN for Canyon and Factor, condensed faces
# for Merida and Trek. They are stand-ins, not the makers' own lettering.
PRINT = {
    'sl8': ('Arial Bold Italic', 347, 33, .535, .16),
    'dogma': ('Arial Black', 358, 39, .533, .16),
    'aeroad': ('DIN Alternate Bold', 332, 51, .508, .22),
    'tcr': ('Arial Black', 309, 38, .531, .23),
    'propel': ('Arial Black', 318, 43, .525, .23),
    'madone': ('Impact', 316, 36, .519, .16),
    's5': ('Arial Rounded Bold', 346, 61, .49, 0),
    'v4rs': ('Arial Bold', 350, 38, .526, .09),
    'reacto': ('DIN Condensed Bold', 333, 47, .525, .12),
    'orca': ('Arial Rounded Bold', 294, 31, .518, .1),
    'litening': ('Arial Black', 290, 49, .502, .12),
    'factor-one': ('DIN Alternate Bold', 365, 54, .514, .19),
    'ostro-vam': ('DIN Alternate Bold', 373, 51, .508, .17),
    'monza': ('DIN Alternate Bold', 354, 52, .516, .17),
    'o2-vam': ('DIN Alternate Bold', 346, 39, .513, .16),
}
FACTOR = 'DIN Alternate Bold'


def wordmark(shell, option, line):
    key = option['id']
    family, length, height, center, slant = PRINT[key]
    body = option['brand'].lower() if key=='s5' else option['brand'].upper()
    path = curve([BB+X*x+Z*z for x,z,_,_ in line],12)
    ink = 'script-'+key
    FINISH[ink] = (option['letter'],.48,.30)
    project(shell, path, body, family, length, height, center, slant, ink, 'frame-name')['lettering'] = True


def fork_mark(fork, option):
    # Cast from the outside of each blade. The ONE's widely spaced legs
    # put the lettering much farther from the wheel's centre plane.
    wide = option['id']=='factor-one'
    path = [BB+X*(474 if wide else 460)+Z*355, BB+X*576+Z*105]
    ink = 'edge' if option['id']=='ostro-vam' else 'script-'+option['id']
    project(fork,path,'FACTOR',FACTOR,153,18,.5,.16,ink,'fork-name')


def head_mark(shell,option):
    one = option['id']=='factor-one'
    path = [CROWN+STEER*139,CROWN+STEER*6]
    ink = 'alloy' if one else 'script-'+option['id']
    project(shell,path,'FACTOR',FACTOR,77 if one else 104,7 if one else 15,
            .5,.16,ink,'head-name',front=True)


def project(shell, path, body, family, length, height, center, slant, ink, name, *,
            front=False, drive_only=False, top=False, lift=.32, resolution=7):
    text = bpy.data.curves.new('Down tube type', 'FONT')
    text.body = body
    file = Path('/System/Library/Fonts/Supplemental')/(family+'.ttf')
    if not file.exists():
        raise FileNotFoundError(file)
    text.font = bpy.data.fonts.load(str(file), check_existing=True)
    text.space_character = 1.04 if body=='PINARELLO' else 1.08
    text.shear = slant
    # Finer glyph outlines: round letters showed flats at close range.
    text.resolution_u = resolution
    obj = bpy.data.objects.new('Layout', text)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    bm = bmesh.new()
    bm.from_mesh(obj.to_mesh())
    obj.to_mesh_clear()
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(text)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.00001)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    xmin, xmax = min(v.co.x for v in bm.verts), max(v.co.x for v in bm.verts)
    ymin, ymax = min(v.co.y for v in bm.verts), max(v.co.y for v in bm.verts)
    for v in bm.verts:
        v.co.x = (v.co.x-xmin)/(xmax-xmin)*length
        v.co.y = ((v.co.y-ymin)/(ymax-ymin)-.5)*height
    # Rotate skinny diagonals while each glyph is still planar. A line
    # of collinear points can otherwise fold into several overlapping
    # triangles as soon as it is subdivided or projected.
    bmesh.ops.beautify_fill(bm,faces=list(bm.faces),edges=list(bm.edges))
    # Split long diagonals before projecting. A planar glyph otherwise sinks
    # into the sidewall near its edges when the tube narrows or changes sweep.
    # A 4.4 mm chord sags about 0.12 mm on a 20 mm tube radius, inside the
    # 0.32 mm lift. Only the span across the tube (text height) curves, so
    # split edges by that component and leave runs along the tube long.
    for _ in range(5):
        edges = [edge for edge in bm.edges
                 if abs(edge.verts[0].co.y-edge.verts[1].co.y)>4.4 or edge.calc_length()>14]
        if not edges:
            break
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.verts.index_update()
    distances = [0.]
    for a,b in zip(path,path[1:]):
        distances.append(distances[-1]+(b-a).length)
    origin = Vector(shell.parent['origin_mm'])
    g = Shape(shell.parent)
    g.keys = [ink]
    for s in ([-1] if front or drive_only or top else [-1,1]):
        base = len(g.verts)
        for v in bm.verts:
            d = center*distances[-1]-s*(v.co.x-length*.5)
            i = next(k for k,x in enumerate(distances) if x>d)
            tangent = (path[min(i+1,len(path)-1)]-path[i-1]).normalized()
            p = path[i-1].lerp(path[i],(d-distances[i-1])/(distances[i]-distances[i-1]))
            outward = Z if top else X if front else Y*s
            p += (Z.cross(tangent) if top else X.cross(tangent) if front else tangent.cross(Y))*v.co.y
            reach = 40 if top else 108 if front else 85
            hit, loc, normal, _ = shell.ray_cast((p+outward*reach-origin)*.001, -outward)
            if not hit:
                raise ValueError(f'{body} lettering misses {name} at {p}')
            g.verts.append(origin+loc*1000+normal*lift)
        for face in bm.faces:
            ids = tuple(base+v.index for v in face.verts)
            g.faces.append(ids if s<0 else ids[::-1])
            g.indices.append(0)
    bm.free()
    return g.finish('MESH_'+name)


def icon_blue(obj, fork):
    origin = Vector(obj.parent['origin_mm'])-BB
    for i in range(1,17):
        key = 'icon-blue-'+str(i)
        rgb = [round(a+(b-a)*i/16) for a,b in zip((37,41,50),(0,165,244))]
        FINISH[key] = (bytes(rgb).hex(),.46,.25)
        obj.data.materials.append(material(key))
    indices = []
    for face in obj.data.polygons:
        x,y,z = origin+face.center*1000
        if fork:
            color = (237-z)/88
        elif x < -60 and z>238:
            color = min((z-238)/73, (x+295)/95)
        elif z>445:
            color = (205-x)/180
        else:
            color = 0
        indices.append(round(16*min(1,max(0,color))))
    obj.data.polygons.foreach_set('material_index',indices)
    obj.data.update()


def bronze(obj, fork):
    # A paint ramp over the front of the fork, rear shoulders and underside
    # of the top tube. Use material slots so Blender solid view also shows it.
    slots = obj.data.materials
    shades = 24
    for i in range(1,shades+1):
        key = 'bronze-'+str(i)
        level = i/shades
        rgb = [round(a+(b-a)*level) for a,b in zip((31,28,32),(226,140,71))]
        FINISH[key] = (bytes(rgb).hex(), .57, .31)
        slots.append(material(key))
    origin = Vector(obj.parent['origin_mm'])-BB
    indices = []
    for face in obj.data.polygons:
        x,y,z = origin+face.center*1000
        if fork:
            tone = min(1,max(0,(z-200)/165)) * min(1,max(0,(x+.51*z-613)/32))
        else:
            nose = exp(-((x-451)/44)**2-((z-480)/97)**2)
            upper = exp(-((x-224)/158)**2-((z-510)/15)**2)
            shoulder = exp(-((x+168)/79)**2-((z-312)/68)**2)
            shoulder *= max(0,min(1,(-x-.3*z-9)/35))
            tone = max(nose, upper, shoulder)
        indices.append(round(shades*tone))
    obj.data.polygons.foreach_set('material_index',indices)
    obj.data.update()
