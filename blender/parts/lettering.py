"""Typeset surface markings and paint transitions on fused carbon shells."""
from math import exp
from pathlib import Path
import bpy
import bmesh
from config import BB, CROWN, STEER
from lib.geom import X, Y, Z, Shape, Vector, curve
from lib.materials import FINISH, material

# System faces approximate the photographed wordmarks. Text, font, shear and
# character spacing belong to the brand, independently of the tube geometry.
FACTOR = 'DIN Alternate Bold'
TYPE = {
    'Specialized': ('SPECIALIZED', 'Arial Narrow Bold Italic', .21, 1.02),
    'Pinarello': ('PINARELLO', 'Arial Bold', .10, .98),
    # On the drive side the C is at the BB. The strokes lean back towards it.
    'Canyon': ('CANYON', 'Arial Narrow', -.76, 1.78),
    'Giant': ('GIANT', 'Arial Black', .22, 1.01),
    'Trek': ('TREK', 'Arial Black', .17, 1.03),
    'Cervélo': ('cervélo', 'Arial Rounded Bold', 0, 1.01),
    'Colnago': ('COLNAGO', 'Arial Bold', .06, 1.02),
    'Merida': ('MERIDA', 'DIN Alternate Bold', .23, 1.02),
    'Orbea': ('ORBEA', 'Arial Bold', .05, 1.02),
    'Factor': ('FACTOR', FACTOR, .17, 1.08),
    'CUBE': ('CUBE', 'Arial Black', .04, .99),
    'Wilier': ('Wilier', 'Brush Script', .08, 1.00),
    'Lotus': ('LOTUS', 'Arial Bold', 0, 1.26),
    'Argon 18': ('ARGON 18', 'Arial Black', .06, .99),
    'Winspace': ('WINSPACE', 'Arial Bold Italic', .04, 1.03),
    'Scott': ('SCOTT', 'Arial Black', .25, .99),
    'Cannondale': ('cannondale', 'Arial Bold', 0, .99),
    'BMC': ('BMC', 'Arial Black', .08, 1.02),
    'Bianchi': ('Bianchi', 'Arial Black', .12, .98),
}

# Length and full ink height in mm, then centre along the BB-to-head path.
# Fit each model's free span and depth, including the accents on lowercase marks.
PRINT = {
    'sl8': (350, 37, .55),
    'sl9': (354, 46, .55),
    'aethos-2': (329, 29, .54),
    'roubaix-sl8': (368, 40, .54),
    'allez-sprint': (351, 41, .55),
    'allez-sport': (335, 35, .55),

    'dogma': (418, 38, .535),
    'dogma-x': (407, 36, .535),
    'f7': (413, 38, .535),
    'x5': (406, 35, .535),

    'aeroad': (407, 57, .49),
    'ultimate-cfr': (394, 40, .51),
    'endurace-cfr': (406, 51, .50),
    'endurace-cf': (388, 40, .51),
    'endurace-allroad': (380, 39, .51),

    'tcr': (312, 38, .55),
    'propel': (322, 46, .55),
    'defy-advanced-sl': (294, 36, .55),
    'contend-ar': (323, 37, .55),
    'contend-sl-disc': (317, 37, .55),

    'madone': (159, 22, .30),
    'domane-slr-gen-4': (293, 42, .52),
    'domane-al-gen-4': (287, 36, .53),
    'emonda-alr-disc': (310, 39, .54),

    's5': (386, 69, .49),
    'soloist': (383, 55, .51),
    'r5': (371, 36, .51),
    'caledonia-5': (369, 46, .50),

    'v4rs': (359, 40, .55),
    'c72-road': (350, 40, .53),
    'y1rs': (369, 50, .54),
    'v5rs': (357, 40, .54),
    'v4': (360, 41, .55),
    'steelnovo': (280, 24, .54),
    'c68-road': (342, 39, .51),
    'c68-allroad': (329, 37, .50),

    'reacto': (390, 47, .52),
    'scultura-team': (403, 38, .53),
    'scultura-endurance': (392, 37, .53),

    'orca': (362, 34, .54),
    'orca-aero': (380, 49, .53),
    'avant': (354, 36, .54),

    'factor-one': (382, 54, .514),
    'ostro-vam': (390, 53, .508),
    'monza': (385, 55, .516),
    'o2-vam': (369, 39, .513),

    'litening': (393, 62, .49),
    'litening-air': (381, 47, .49),

    'filante-ultimate': (337, 58, .57),
    'filante-slr-id2': (337, 56, .57),
    'filante-slr': (321, 49, .57),
    'filante-sl': (319, 48, .57),
    'verticale-slr': (289, 34, .58),
    'granturismo-slr': (298, 40, .57),
    'granturismo-sl': (298, 39, .57),
    'garda': (279, 38, .60),
    'zero-slr': (296, 33, .58),

    'type-136': (330, 49, .51),

    'nitrogen-pro': (407, 49, .55),
    'nitrogen': (406, 48, .55),
    'sum-pro': (405, 42, .55),
    'sum': (404, 41, .55),
    'krypton-pro': (405, 51, .56),
    'krypton': (398, 46, .56),

    't1600-ultra': (353, 50, .51),
    't1600': (378, 43, .52),
    'slc5-0': (369, 36, .52),
    'slc3-0': (355, 30, .52),
    't1550-gen-2': (353, 37, .52),
    'agile': (359, 34, .52),
    'c5-aero': (364, 36, .52),

    'foil-rc': (361, 50, .52),
    'addict-rc': (365, 41, .52),
    'addict-10': (355, 40, .52),
    'speedster-10': (351, 35, .52),

    'supersix-evo-gen-5': (381, 45, .49),
    'caad14': (398, 36, .50),
    'synapse-carbon': (374, 43, .48),

    'teammachine-r': (319, 57, .52),
    'teammachine-slr': (308, 46, .52),
    'roadmachine': (304, 47, .51),

    'oltre-rc': (399, 62, .49),
    'specialissima-rc': (398, 43, .51),
    'infinito': (392, 42, .50),
}


def wordmark(shell, option, line):
    key = option['id']
    length, height, center = PRINT[key]
    body, family, slant, spacing = TYPE[option['brand']]
    if key=='t1600-ultra':
        body = 'winspace'
    path = curve([BB+X*x+Z*z for x,z,_,_ in line],12)
    ink = 'script-'+key
    FINISH[ink] = (option['letter'],.48,.30)
    mark = project(shell, path, body, family, length, height, center, slant, ink, 'frame-name',
                   spacing=spacing)
    mark['lettering'] = True
    if option['brand']=='Wilier':
        # The small line sits over the trailing flourish on both sides.
        project(shell, path, 'TRIESTINA', 'Arial Black', length*.25, height*.17,
                center, .2, ink, 'frame-triestina', offset=(length*.38, height*.43))['lettering'] = True
    # Specialized's top frames carry the S-Works wordmark instead. Both are
    # printed on the shell; the viewer shows the one the visitor picks.
    if option.get('sworks'):
        mark['wordmark'] = 'brand'
        works = project(shell, path, 'S-WORKS', 'Arial Black', length*.74, height*1.08,
                        center, .2, ink, 'frame-name-sworks')
        works['lettering'] = True
        works['wordmark'] = 'sworks'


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
            front=False, drive_only=False, non_drive_only=False, top=False, lift=.32, resolution=7,
            spacing=1.08, offset=(0,0)):
    text = bpy.data.curves.new('Down tube type', 'FONT')
    text.body = body
    file = Path('/System/Library/Fonts/Supplemental')/(family+'.ttf')
    if not file.exists():
        raise FileNotFoundError(file)
    text.font = bpy.data.fonts.load(str(file), check_existing=True)
    text.space_character = spacing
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
        # Offset in reading coordinates before reversing the run on the far side.
        v.co.x = (v.co.x-xmin)/(xmax-xmin)*length + offset[0]
        v.co.y = ((v.co.y-ymin)/(ymax-ymin)-.5)*height + offset[1]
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
    sides = [-1] if front or drive_only or top else [-1,1]
    for s in ([1] if non_drive_only else sides):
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
