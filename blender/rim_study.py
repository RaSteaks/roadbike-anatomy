"""Build the local rim study in a factory-startup background Blender 3.6.

    -P blender/rim_study.py -- build [scene ids ...]
    -P blender/rim_study.py -- pack
    -P blender/rim_study.py -- render [scene ids ...]

A cache of independent scenes keeps the material palettes isolated and makes
a single model reproducible without opening the artist's existing project.
"""
from functools import partial
from pathlib import Path
import json
import sys
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import BB, BARS, BUILDS, FRONT, REAR, ROOT
from lib.anim import explode
from lib.geom import X, Y, Z
from lib.hierarchy import empty
from details import brake_cable, quick_release, rim_brake, shifter
from parts import brakes, rim_bike, rim_frames, rim_wheels, wheelset

WORK=ROOT/'qa/rim-series'
CACHE=WORK/'scenes'
FRAMES=[item for item in BUILDS['frameset'] if item.get('rimMount')]
KITS=[item for item in BUILDS['groupset'] if item.get('rim')]
WHEELS=[item for item in BUILDS['wheelset'] if item.get('track')]


def views(scene,stations):
    for frame,label,target,eye,width in stations:
        data=bpy.data.cameras.new(label)
        data.type='ORTHO'
        data.ortho_scale=width*.001
        data.clip_start=.0001
        data.display_size=.018
        camera=bpy.data.objects.new(label,data)
        scene.collection.objects.link(camera)
        camera.location=target*.001+Vector(eye).normalized()*3
        camera.rotation_euler=(-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        scene.timeline_markers.new(label,frame=frame).camera=camera
        if frame==1:
            scene.camera=camera


def delay_explosion(root,name,offset):
    # Keep the assembled views and the mechanism demonstration ahead of
    # the explosion. Other clips remain editable in the NLA editor.
    for obj in root.children_recursive:
        if not obj.animation_data:
            continue
        for track in obj.animation_data.nla_tracks:
            if track.name!=name:
                continue
            strip=track.strips[0]
            action=strip.action
            track.strips.remove(strip)
            track.strips.new(action.name,offset,action)


def bike_scene(scene,frame):
    root=rim_bike.build(frame,study=True)
    delay_explosion(root,'L1_explode',313)
    # The rear camera follows the real normal of the mounting face, including
    # the down-facing Foil brake. All cameras target millimetre model datums.
    p,u,w=brakes.rim_basis(rim_frames.FRONT_SPEC)
    q,v,t=brakes.rim_basis(rim_frames.rear_spec(frame))
    center=Vector((91,0,516))
    views(scene,[
        (1,'Drive',center,(0,-1,.01),1930),
        (25,'Front quarter',center,(.72,-1,.24),1910),
        (49,'Opposite',center,(0,1,.01),1930),
        (73,'Front',center,(1,0,.03),1800),
        (97,'Rear quarter',center,(-.92,1,.27),1910),
        (121,'Top',center,(0,-.001,1),1950),
        (145,'Front brake',p+w*31,u+Y*.43+w*.16,224),
        (169,'Rear brake',q+t*31,v+Y*.52+t*.19,232),
        (193,'Front QR',FRONT+Z*13,(.56,1,.19),196),
        (217,'Rear QR',REAR+Z*11,(-.54,1,.27),213),
        (241,'Cable lever',BARS-Y*200+X*126-Z*39,(.66,-1,.14),295),
        (265,'Cockpit',BARS+X*49-Z*46,(.08,-.26,1),690),
        (289,'Drivetrain',BB-X*190-Z*24,(-.02,-1,.09),713),
        (313,'Exploded',center,(.42,-1,.36),2850),
    ])
    scene.frame_end=373
    assert not any(o.get('brake')=='disc' or o.get('actuation')=='hydraulic'
                   or 'rotor' in o.name.lower() for o in scene.objects)


def wheel_pair(option):
    from lib.geom import Shape
    root=empty('Wheel pair')
    rim_wheels.build(root,option)
    for obj in list(root.children_recursive):
        if obj.get('driver')=='N3W':
            bpy.data.objects.remove(obj,do_unlink=True)
    for axle,end in ((FRONT,'front'),(REAR,'rear')):
        valve=Shape(root,'valve-'+end)
        wheelset.valve(valve,axle,311-option[end])
    return root


def detail_scene(scene,kind,make):
    root=make()
    if kind=='wheels':
        center=(FRONT+REAR)*.5
        views(scene,[(1,'Wheel pair',center,(0,-1,.05),1870),
                     (25,'Flanges',REAR,(.55,-1,.35),263),
                     (49,'Brake land',REAR+Z*295,(1,-1,.29),212),
                     (73,'Front flange',FRONT,(.46,1,.23),239)])
        scene.frame_end=96
        return
    if kind=='controls':
        # The isolated cable mechanism is the one paired with the QR bikes.
        for obj in list(root.children_recursive)[::-1]:
            if obj.get('actuation')=='hydraulic':
                for child in list(obj.children_recursive)[::-1]:
                    bpy.data.objects.remove(child,do_unlink=True)
                bpy.data.objects.remove(obj,do_unlink=True)
    explode(root,True)
    delay_explosion(root,'L3_explode',97)
    center,width,direction,wide={
        'brakes':(Z*30,202,(1,-.45,.28),396),
        'hubs':(Z*3,259,(1,-.38,.29),485),
        'cable':(X*4,205,(.22,-1,.39),274),
        'controls':(-X*20-Z*27,317,(.4,-1,.23),537),
    }[kind]
    views(scene,[(1,'Mechanism',center,direction,width),
                 (61,'Face',center,(1,0,.01),width),
                 (73,'Side',center,(.04,-1,.14),width),
                 (85,'Back',center,(-1,.48,.16),width),
                 (97,'Exploded',center,direction,wide)])
    scene.frame_end=157


def jobs():
    work={}
    for i,f in enumerate(FRAMES,1):
        label=f['brand']+' '+f['model'].replace(' · 圈刹','')
        work[f['id']]=(f'整车 · 圈刹 {i:02} · '+label,partial(bike_scene,frame=f))
    for kit in KITS:
        for direct in (False,True):
            name=kit['id']+('-direct' if direct else '-center')
            text=('双柱' if direct else '中心')+' · '+{
                'dura-ace':'BR-R9210' if direct else 'BR-R9200',
                'ultegra':'BR-R8110' if direct else 'BR-R8100',
                'rival':'SRAM S-900' if direct else 'SRAM Rival 22',
                'chorus':'Campagnolo DM' if direct else 'Campagnolo Chorus',
            }[kit['id']]
            work[name]=('零件 · 圈刹 · '+text,partial(detail_scene,kind='brakes',make=partial(rim_brake.build,kit['id'],direct)))
        work[kit['id']+'-lever']=('零件 · 圈刹手柄 · '+kit['rim'],partial(detail_scene,kind='controls',make=partial(shifter.build,kit)))
    work['under']=('零件 · 圈刹 · 下置 BR-RS811-R',partial(detail_scene,kind='brakes',make=partial(rim_brake.build,'under',True)))
    work['cable']=('零件 · 圈刹 · 拉线与外管',partial(detail_scene,kind='cable',make=brake_cable.build))
    for wheel in WHEELS:
        for kind,make,label in [('wheels',wheel_pair,'轮组'),('hubs',quick_release.build,'快拆花鼓')]:
            work[wheel['id']+'-'+kind]=('零件 · 圈刹'+label+' · '+wheel['model'],
                partial(detail_scene,kind=kind,make=partial(make,wheel)))
    return work


def build_scene(key,job):
    title,build=job
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name=title
    scene['rim_study']=key
    scene['source_project']='rim-series.blend'
    scene['source_scene']=title
    scene.frame_start=1
    scene.frame_set(0)
    scene.render.fps=30
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='MILLIMETERS'
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.color_type='MATERIAL'
    scene.display.shading.show_cavity=True
    scene.display.shading.cavity_type='WORLD'
    scene.display.matcap_ssao_distance=.004
    scene.view_settings.view_transform='Standard'
    scene.render.film_transparent=True
    scene.render.resolution_x,scene.render.resolution_y=1920,1200
    scene.render.resolution_percentage=100
    build(scene)
    for obj in list(scene.objects):
        if obj.name.startswith('CAM_'):
            bpy.data.objects.remove(obj,do_unlink=True)
    scene.frame_set(1)
    bpy.data.libraries.write(str(CACHE/(key+'.blend')),{scene},fake_user=True,compress=True)
    print('BUILT',key,scene.name,len(scene.objects),flush=True)


def frame_cameras(scene):
    # A delayed location track must hold its first key *before* the strip.
    # Otherwise Blender resets the nonzero arm and shoe pivots to the origin.
    # The separate QR clip must relinquish translation for the explosion.
    for obj in scene.objects:
        # The web cutaway can switch between two drivers. Use one at a time
        # in the study as well, and leave the other available in the Outliner.
        if scene['rim_study'].endswith('-hubs') and obj.get('driver')=='N3W':
            obj.hide_render=True
            obj.hide_set(True)
        if not obj.animation_data:
            continue
        tracks=list(obj.animation_data.nla_tracks)
        for i,track in enumerate(tracks):
            if track.name in ('L1_explode','L3_explode'):
                # On the rod and nut the mechanism already supplies the
                # assembled translation. A higher strip must not mask it.
                driven=any(t.name=='mech_qr' for t in tracks[:i])
                track.strips[0].extrapolation='HOLD_FORWARD' if driven else 'HOLD'
            if track.name=='mech_qr':
                track.strips[0].extrapolation='HOLD' if i==0 else 'NOTHING'
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    # Use evaluated bounds at the end of the animation, not the assembled
    # centre. The pedal and cockpit systems travel in opposite directions.
    for marker in scene.timeline_markers:
        camera=marker.camera
        if marker.name=='Cable lever':
            camera.data.ortho_scale=.344
        if marker.name not in ('Exploded','Face','Side','Back','Mechanism'):
            continue
        rotation=camera.rotation_euler.to_quaternion()
        inverse=rotation.inverted()
        points=[]
        frames=[marker.frame]
        if marker.name=='Exploded':
            frames.append(scene.frame_end)
        if marker.name=='Mechanism':
            frames.extend((15,30))
        for frame in frames:
            scene.frame_set(frame)
            graph.update()
            for original in scene.objects:
                if original.type!='MESH' or original.hide_render:
                    continue
                obj=original.evaluated_get(graph)
                points.extend(inverse@(obj.matrix_world@Vector(v)) for v in obj.bound_box)
        low=Vector(map(min,zip(*points)))
        high=Vector(map(max,zip(*points)))
        camera.data.ortho_scale=max(high.x-low.x,(high.y-low.y)*1.6)*1.12
        camera.location=rotation@((low+high)*.5+Z*3)
    scene.frame_set(1)


def combine(work):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    initial=bpy.context.scene
    index=bpy.data.texts.new('00 · 圈刹系列索引')
    index.use_fake_user=True
    index.write('公路圈刹｜实物参考与建模\n整车 1–289 帧每 24 帧一个视角，313–373 帧拆解。夹器和快拆 1–60 帧演示动作，97–157 帧拆解。\n')
    index.write('轮组 1、25、49、73 帧看整组、后花鼓、制动边和前花鼓。各车型共用轮轴和五通坐标。尺寸用于示意。\n\n')
    scenes=[]
    for key in work:
        with bpy.data.libraries.load(str(CACHE/(key+'.blend')),link=False) as (a,b):
            b.scenes=list(a.scenes)
        scene=b.scenes[0]
        bpy.context.window.scene=scene
        frame_cameras(scene)
        scenes.append(scene)
        index.write(scene.name+'  |  '+key+'\n')
    bpy.context.window.scene=scenes[0]
    bpy.data.scenes.remove(initial)
    # Optional reference pack. Images are never embedded in public GLBs.
    if (WORK/'references.json').exists():
        index.write('\n图像编辑器搜索 RIM 和图号。条目附原图与出处，照片仅供本地核对。\n')
        for i,ref in enumerate(json.loads((WORK/'references.json').read_text()),1):
            im=bpy.data.images.load(str(WORK/ref['file']))
            im.name=f'RIM {i:03} · '+ref['title']
            im['subject']=ref['model']
            im['source']=ref['source']
            im['original']=ref['url']
            im.use_fake_user=True
            im.pack()
            im.filepath='//../qa/rim-series/'+ref['file']
            index.write(im.name+'  |  '+ref['model']+'  |  '+ref['url']+'\n')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.overlay.show_overlays=False
                space.shading.color_type='MATERIAL'
                space.region_3d.view_perspective='CAMERA'
    # Blender retains the append sources in memory until the file is reopened.
    # Check the saved project, including its packed reference data.
    path=ROOT/'blender/rim-series.blend'
    assert len(bpy.data.scenes)==len(work)
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
    assert not bpy.data.libraries
    assert {scene['rim_study'] for scene in bpy.data.scenes}==set(work)
    assert '00 · 圈刹系列索引' in bpy.data.texts
    images=[image for image in bpy.data.images if image.name.startswith('RIM ')]
    assert all(image.packed_file for image in images)
    print('REOPENED',path.name,len(work),'scenes',len(images),'packed images')


def render_scene(key):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(CACHE/(key+'.blend')),link=False) as (a,b):
        b.scenes=list(a.scenes)
    scene=b.scenes[0]
    bpy.context.window.scene=scene
    frame_cameras(scene)
    out=WORK/'renders'/key
    out.mkdir(parents=True,exist_ok=True)
    scene.display.render_aa='16'
    for marker in sorted(scene.timeline_markers,key=lambda m:m.frame):
        frame=scene.frame_end if marker.name=='Exploded' else marker.frame
        scene.frame_set(frame)
        scene.render.filepath=str(out/(f'{frame:03}-'+marker.name+'.png'))
        bpy.ops.render.render(write_still=True)


if __name__=='__main__' and bpy.app.background:
    mode,*keys=sys.argv[sys.argv.index('--')+1:]
    tasks=jobs()
    CACHE.mkdir(parents=True,exist_ok=True)
    if mode=='pack':
        combine(tasks)
    elif mode in ('build','render'):
        for k in keys or tasks:
            if mode=='build':
                build_scene(k,tasks[k])
            else:
                render_scene(k)
    else:
        raise ValueError('Expected build, pack or render')
