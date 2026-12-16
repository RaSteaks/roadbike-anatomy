from config import BUILDS
from lib.geom import Vector
from lib.hierarchy import empty, part
from parts.front_derailleur import mounting, links, drive, front_battery, outer_plate, inner_plate, plate_mark, drive_mark


def build(option=BUILDS['groupset'][0]):
    root = empty('FrontDerailleur')
    p = Vector((0,0,-18))
    # Separate the two plates across the chainline. The mounting seat and
    # the drive part in opposite directions to expose the paired pivots.
    for key, make, offset, travel in (
        ('fd-outer',outer_plate,(-8,-7,0),(-9,-42,-44)),
        ('fd-inner',inner_plate,(-7,8,-4),(14,43,-7)),
        ('fd-link',links,(0,2,25),(0,-16,0)),
        ('fd-mount',mounting,(13,18,33),(50,24,7)),
        ('fd-drive',drive,(-5,5,48),(-42,0,31)),
    ):
        g = part(root,key,travel,p+Vector(offset),direction=(.52,-1,.2))
        make(g,p,option)
        # On the complete bike these packs belong to the electrical system.
        if key=='fd-drive' and option['shift']=='electronic' and option['brand']!='Shimano':
            front_battery(g,p,option)
        mesh = g.finish()
        if key=='fd-outer':
            plate_mark(mesh,p,option)
        if key=='fd-drive':
            drive_mark(mesh,p,option,detail=True)
    return root
