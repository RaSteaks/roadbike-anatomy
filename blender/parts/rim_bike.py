"""Assemble only the parts installed on a reference rim bike, for stills and studies."""
import bpy
from config import BUILDS, CATEGORIES, FRONT, REAR, BSD
from lib.anim import explode
from lib.geom import Shape, Z, Vector
from lib.hierarchy import empty, node
from lib.materials import material
from parts import cockpit, frameset, groupset, pedals, rim_frames, rim_wheels, saddle, wheelset


def build(frame, *, study=False):
    wheel=next(w for w in BUILDS['wheelset'] if w['id']==frame['wheelset'])
    kit=next(k for k in BUILDS['groupset'] if k['id']==frame['rimKit'])
    assert wheel.get('track') and kit.get('rim') and frame['brakes']==['rim']
    root=empty(frame['brand']+' '+frame['model'])
    root['frameset'],root['wheelset'],root['groupset']=frame['id'],wheel['id'],kit['id']
    systems={key:node(root,key,delta) for key,delta in CATEGORIES.items()}
    frameset.build(systems['frameset'],frame,study=study)
    frameset.bottom_bracket(systems['frameset'])
    rim_wheels.build(systems['wheelset'],wheel)
    tire=node(systems['wheelset'],'tire',(0,430,0),REAR)
    valve=node(systems['wheelset'],'tube-valve',(0,0,-165),FRONT-Z*279)
    for side,p in (('front',FRONT),('rear',REAR)):
        wheelset.tire(Shape(tire,'tire-'+side),p)
        wheelset.valve(Shape(valve,'tube-valve-'+side),p,BSD/2-wheel[side])
    groupset.build(systems['groupset'],kit,qr=True,study=study)
    rim_frames.brake_parts(systems['groupset'],frame,kit['id'])
    cockpit.build(systems['cockpit'])
    saddle.build(systems['saddle'])
    pedals.build(systems['pedals'])
    for obj in list(root.children_recursive)[::-1]:
        if (obj.get('optional') or obj.get('meter') in ('spider','pedal') or
            obj.get('cockpit',frame['cockpit'])!=frame['cockpit'] or
            obj.get('shift',kit['shift'])!=kit['shift'] or
            obj.get('driver',kit['driver'])!=kit['driver']):
            for child in list(obj.children_recursive)[::-1]:
                bpy.data.objects.remove(child,do_unlink=True)
            bpy.data.objects.remove(obj,do_unlink=True)
    for obj in root.children_recursive:
        if obj.get('internal'):
            obj.hide_render=True
            obj.hide_set(True)
        if obj.type!='MESH':
            continue
        if obj.get('rimKit'):
            # Front and rear share one mesh. Fit its pads once in the local
            # caliper coordinates, before applying the two mounting matrices.
            if obj.data.get('fitted'):
                continue
            obj.data['fitted']=True
            for v in obj.data.vertices:
                weight=max(0,min(1,(.0295-v.co.z)/.0225))
                v.co.y+=(1 if v.co.y>0 else -1)*(wheel['outer']-28)*weight*.0005
            if wheel['track']!='alloy':
                k=obj.data.materials.find('RBA.brake-insert')
                obj.data.materials[k]=material('red' if wheel['track']=='carbon' else 'blue')
        elif obj.name.startswith('MESH_tire-'):
            # The 28 mm reference tyre narrows only at its bead.
            axle=FRONT if obj.name.split('.')[0].endswith('-front') else REAR
            offset=(Vector(tire['origin_mm'])-axle)*.001
            for v in obj.data.vertices:
                q=v.co+offset
                r=(q.x*q.x+q.z*q.z)**.5
                v.co.y*=1+(wheel['width']/23-1)*max(0,min(1,(.323-r)/.008))
    for obj in list(bpy.context.scene.objects):
        if obj.name.startswith('CAM_'):
            bpy.data.objects.remove(obj,do_unlink=True)
    explode(root)
    for obj in root.children_recursive:
        if obj.animation_data:
            for track in obj.animation_data.nla_tracks:
                track.mute=track.name!='L1_explode'
    bpy.context.scene.frame_set(0)
    return root
