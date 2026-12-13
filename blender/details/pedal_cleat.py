from lib.geom import X,Y,Z,O
from lib.hierarchy import empty
from lib.anim import track
from parts.pedals import build as make_pedal


def build():
    root=empty('Clipless')
    make_pedal(root,True)
    pivot=next(o for o in root.children_recursive if o.name.startswith('HINGE_clip'))
    cleat=next(o for o in root.children_recursive if o.name.startswith('HINGE_cleat'))
    rest=cleat.location.copy()
    lifted=rest+Z*.027-X*.014
    track(cleat,'mech_clip',{
        'location':[(0,lifted),(21,rest),(82,rest),(99,rest),(120,lifted)],
        'rotation_euler':[(0,(0,.48,0)),(21,(0,.48,0)),(47,(0,0,0)),
                          (81,(0,0,0)),(99,(0,.48,0)),(120,(0,.48,0))]})
    track(pivot,'mech_clip',{'rotation_euler':[(f,(0,a,0)) for f,a in
          [(0,0),(29,0),(41,-.63),(49,0),(77,0),(85,-.63),(98,0),(120,0)]]})
    return root
