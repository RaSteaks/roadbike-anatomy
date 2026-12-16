"""Refresh the nine transmissions in the local multi-scene bike study.

Run in background with factory startup and -- prepare first. Then open the
existing bike.blend in background and use -- apply with the reference
catalog and originals in qa/drivetrain-hd/refs. Use -- boards to attach
registered comparison stills after rendering. The result is staged
beside the original for inspection; never overwrite the input here.
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import ROOT, BUILDS
from details import crankset_bb, front_derailleur, rear_derailleur
from lib.anim import move
from lib.hierarchy import empty
from parts import groupset

KITS = BUILDS['groupset']
WORK = ROOT/'qa/drivetrain-hd'
COMPARISONS = ROOT/'qa/fit-study'


def prepare(kit):
    # The detail rigs and earlier studies share the same named pivots.
    # Save only mesh data, so none of the factory scene's cameras, tracks
    # or object transforms can overwrite a hand-positioned study rig.
    key = kit['id']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rear_derailleur.build(kit,unloaded=True)
    front_derailleur.build(kit)
    if key!='105-di2':
        crankset_bb.build(kit)
    groupset.build(empty('Assembly'),kit,study=True)
    meshes = set()
    for obj in bpy.context.scene.objects:
        if obj.type!='MESH':
            continue
        parent = obj.parent
        node = parent
        while node and not node.get('id'):
            node = node.parent
        if not node:
            continue
        group = node['id']
        if group not in ('rear-derailleur','front-derailleur','chain','di2-axs','shift-cable') and not group.startswith(('rd-','fd-','crank-')):
            continue
        if obj.get('internal'):
            continue
        mesh = obj.data
        mesh['kit'] = key
        mesh['group'] = group
        mesh['role'] = obj.name.split('.')[0]
        mesh['anchor'] = parent.name.split('.')[0]
        mesh['center'] = list(parent['origin_mm'])
        mesh.name = f"{key} / {group} / {mesh['role'][5:]}"
        meshes.add(mesh)
    bpy.data.libraries.write(str(WORK/(key+'.blend')),meshes)
    print('Prepared',key,len(meshes),sum(len(m.vertices) for m in meshes),flush=True)


def scene_kit(name):
    if name.startswith('零件 · 套件 · '):
        return next((kit['id'] for kit in KITS if name.endswith(' · '+kit['model'])),None)
    if name.startswith(('零件 · 多视图 · D · ','零件 · 多视图 · GROUPSET · ')):
        return name.split(' · ')[-1]
    if name.startswith(('零件 · R9250 · ','整车 · ','车体 · 圈刹 · ','零件 · 图鉴2 · ')):
        if 'DOGMA' in name or 'SRAM RED' in name:
            return 'red'
        if 'Chorus' in name:
            return 'chorus'
        return 'dura-ace'


def install_mesh(node, target, mesh, offset, role):
    if target is None:
        target = bpy.data.objects.new(role,mesh)
        for collection in node.users_collection:
            collection.objects.link(target)
        if not node.users_collection:
            for scene in node.users_scene:
                scene.collection.objects.link(target)
        target.parent = node
    else:
        target.data = mesh
    target.location = offset*.001
    target['drivetrain_role'] = mesh['role']
    return target


def prepare_rig(node, meshes, start):
    # Preserve the existing pivots, selection IDs, NLA curves and cameras.
    # Older files shifted just the left edge of the strip past its end.
    # Set both bounds before evaluating any newly nested animation.
    anchors = {o.name.split('.')[0]:o for o in [node,*node.children_recursive] if o.type=='EMPTY'}
    for parent in anchors.values():
        if parent.animation_data and start is not None:
            for track in parent.animation_data.nla_tracks:
                if track.name=='L3_explode':
                    strip = track.strips[0]
                    strip.frame_end = start+60
                    strip.frame_start = start
                    strip.scale = 1
                    strip.extrapolation = 'HOLD'
    for mesh in meshes:
        name = mesh['anchor']
        if name in anchors:
            continue
        if name not in ('InnerRing','HalfAxle-drive','HalfAxle-left','PreloadCap'):
            raise ValueError((node.name,name))
        # These carriers were added after the original study was assembled.
        # Move them relative to the appropriate ring or axle, not the scene.
        carrier = bpy.data.objects.new(name,None)
        carrier.parent = node
        carrier['origin_mm'] = list(mesh['center'])
        carrier.empty_display_size = .00001
        for scene in node.users_scene:
            scene.collection.objects.link(carrier)
        delta,order = {'InnerRing':(45,2),'PreloadCap':(15,4),
                       'HalfAxle-drive':(-33,3),'HalfAxle-left':(33,3)}[name]
        move(carrier,'L3_explode',Vector((0,delta,0)),order)
        strip = carrier.animation_data.nla_tracks[0].strips[0]
        strip.frame_end = (start or 0)+60
        strip.frame_start = start or 0
        strip.scale = 1
        strip.extrapolation = 'HOLD'
        anchors[name] = carrier
    return anchors


def refresh(node, meshes, start):
    assembly = node.get('id')=='crankset'
    anchors = {} if assembly else prepare_rig(node,meshes,start)
    old = [o for o in node.children_recursive if o.type=='MESH' and not o.get('internal')]
    for mesh in meshes:
        parent = node if assembly else anchors[mesh['anchor']]
        role = mesh['role']
        if assembly:
            # The crankset is already centred on the BB. Its detail parts
            # are authored about individual pivots in that coordinate frame.
            offset = Vector(mesh['center'])
            role = {'MESH_crank-arms':'MESH_crankset',
                    'MESH_crank-spider':'MESH_passive-spider'}.get(role,role)
        else:
            offset = Vector(mesh['center'])-Vector(parent['origin_mm'])
        obj = next((o for o in old if o.parent==parent and o.name.split('.')[0]==role),None)
        if obj:
            old.remove(obj)
        installed = install_mesh(parent,obj,mesh,offset,role)
        if assembly and role=='MESH_passive-spider':
            installed['meter'] = 'passive'
    # Do not leave an obsolete wordmark suspended in front of a new shell.
    if old:
        raise ValueError(('Unmatched children',node.name,[o.name for o in old]))
    node['drivetrain_hd'] = True


def apply_study():
    from collections import defaultdict
    existing = bpy.data.texts.get('00 · 传动高清参考')
    library = defaultdict(list)
    for kit in KITS:
        with bpy.data.libraries.load(str(WORK/(kit['id']+'.blend'))) as (source,loaded):
            loaded.meshes = source.meshes
        for mesh in loaded.meshes:
            library[mesh['kit'],mesh['group']].append(mesh)
            if mesh['group'].startswith('crank-'):
                library[mesh['kit'],'crankset'].append(mesh)
    used = set()
    scenes = []
    for scene in bpy.data.scenes:
        key = scene_kit(scene.name)
        if not key:
            continue
        suite = scene.name.startswith('零件 · 套件 · ')
        changed = False
        for node in list(scene.objects):
            group = node.get('id','')
            crank = group.startswith('crank')
            lookup = '105' if key=='105-di2' and crank else key
            meshes = library.get((lookup,group))
            if not meshes or node in used or node.type!='EMPTY':
                continue
            # The revised front actuator and rear cable stops move the
            # exposed ends. Retain inactive alternatives and internal routing.
            if group in ('di2-axs','shift-cable'):
                mechanical = key in ('105','rival','chorus')
                if mechanical!=(group=='shift-cable'):
                    continue
                if not any(o.name.startswith('MESH_'+group) for o in node.children):
                    continue
            if group=='chain' and not node.children:
                continue
            start = None
            if suite:
                start = {'rd':24,'fd':216,'crank':312}[group.partition('-')[0]]
            refresh(node,meshes,start)
            used.add(node)
            changed = True
        if changed:
            # Cache new children's world transforms in inactive scenes as
            # well, so opening directly at the saved frame needs no scrub.
            frame = scene.frame_current
            scene.view_layers[0].update()
            scene.frame_set(frame+1)
            scene.frame_set(frame)
            scenes.append(scene.name)
            print('Updated',key,scene.name,flush=True)
    print('Replaced',len(used),'anchors in',len(scenes),'passes across shared scenes',flush=True)
    finish_study(existing)


def fit_part(scene, frame, group, direction=None, view=None):
    # Fit the assembled shot independently of the much wider exploded
    # view. The original animation markers and their cameras remain in use.
    scene.frame_set(frame)
    scene.view_layers[0].update()
    camera = next(m.camera for m in scene.timeline_markers if m.frame==frame)
    root = next(o for o in scene.objects if o.type=='EMPTY' and o.name.startswith(group+' · '))
    exploded = frame in (24,216,312)
    if exploded:
        # Preserve the original off-axis view while accounting for both
        # ends of each travel, including the nested inner ring / axle motion.
        rotation = camera.matrix_world.to_quaternion()
    elif view:
        # The raster comparison uses image coordinates (+Y down). Blender
        # cameras look along -Z, with the local positive Y pointing up.
        rows = view['view_matrix']
        rotation = Matrix([rows[0],-Vector(rows[1]),rows[2]]).transposed().to_quaternion()
    else:
        rotation = (-Vector(direction)).to_track_quat('-Z','Y')
    points = []
    for offset in ((0,30,60) if exploded else (0,)):
        scene.frame_set(frame+offset)
        scene.view_layers[0].update()
        points.extend(rotation.inverted() @ (o.matrix_world @ Vector(c))
                      for o in root.children_recursive if o.type=='MESH' and not o.hide_render
                      for c in o.bound_box)
    lo,hi = Vector(map(min,zip(*points))),Vector(map(max,zip(*points)))
    aspect = scene.render.resolution_x/scene.render.resolution_y
    camera.rotation_euler = rotation.to_euler()
    camera.location = rotation @ ((hi+lo)*.5+Vector((0,0,2)))
    camera.data.ortho_scale = max(hi.x-lo.x,(hi.y-lo.y)*aspect)*1.09


def reference_cameras(scene, entry, photos, guide):
    guide.write('\n'+entry['title']+'\n')
    for i,photo in enumerate(entry['images']):
        name = photo['file']
        if name not in photos:
            img = bpy.data.images.load(str(WORK/'refs'/name))
            img.name = 'HD · '+name
            assert tuple(img.size)==(photo['width'],photo['height'])
            img.pack()
            img['source'] = photo['url']
            photos[name] = img
        frame = 625+24*i
        label = 'HD · '+photo['caption']
        data = bpy.data.cameras.new(label)
        data.type = 'ORTHO'
        data.ortho_scale = 1.2
        data.show_background_images = True
        layer = data.background_images.new()
        layer.image = photos[name]
        layer.alpha = 1
        layer.display_depth = 'FRONT'
        layer.frame_method = 'FIT'
        camera = bpy.data.objects.new(label,data)
        scene.collection.objects.link(camera)
        camera.location = (-4,-2,0)
        camera.rotation_euler = Vector((0,1,0)).to_track_quat('-Z','Y').to_euler()
        scene.timeline_markers.new(label,frame=frame).camera = camera
        guide.write(f"{frame}  {photo['caption']}  {photo['width']} × {photo['height']}  {name}\n{photo['url']}\n")
    for doc in entry['pdfs']:
        guide.write(doc['file']+'\n'+doc['url']+'\n')
    scene.frame_end = 624+24*len(entry['images'])


def finish_study(existing):
    window = bpy.context.window
    guide = existing or bpy.data.texts.new('00 · 传动高清参考')
    guide.clear()
    guide.write('离车后拨采用无链时的参考姿态。整车按链条长度计算张紧轮位置。\n')
    guide.write('按「零件 · 套件」选择系列，数字键盘 0 切换相机。1 / 13 后拨外侧与内侧，193 前拨，289 牙盘与曲柄。\n'
                '24 / 216 / 312 开始拆解，625 起每 24 帧切换原图。图像编辑器搜索 HD 可按原始像素放大。\n'
                '原图供本地外形核对。尺寸和内部结构为教学近似，非生产图纸。PDF 保存在 qa/drivetrain-hd/refs。\n')
    catalog = json.loads((WORK/'refs/catalog.json').read_text())
    photos = {}
    for i,kit in enumerate(KITS,1):
        scene = next(s for s in bpy.data.scenes if s.name.startswith(f'零件 · 套件 · {i:02} · '))
        window.scene = scene
        # Isolate the product for both side views, then restore the adjacent
        # sprockets when the exploded view starts. Shift studies stay intact.
        sprockets = next(o for o in scene.objects if o.name.startswith('MESH_rd-sprockets'))
        for frame in (1,24):
            sprockets.hide_viewport = sprockets.hide_render = frame==1
            for prop in ('hide_viewport','hide_render'):
                sprockets.keyframe_insert(data_path=prop,frame=frame)
        if existing:
            # The local file already contains its original packed plates.
            # Reuse the cameras and keep extra user scenes intact.
            for marker in scene.timeline_markers:
                if marker.frame>=625 and marker.camera and marker.camera.data.background_images:
                    image = marker.camera.data.background_images[0].image
                    photos[image.name] = image
            entry = catalog[kit['id']]
            guide.write('\n'+entry['title']+'\n')
            for index,row in enumerate(entry['images']):
                guide.write(f"{625+index*24}  {row['caption']}  {row['width']} × {row['height']}  {row['file']}\n{row['url']}\n")
            for doc in entry['pdfs']:
                guide.write(doc['file']+'\n'+doc['url']+'\n')
        else:
            reference_cameras(scene,catalog[kit['id']],photos,guide)
        scene.view_layers[0].update()
        fit_part(scene,13,'后拨',(.35,1,.18))
        for frame,label in ((24,'后拨'),(216,'前拨'),(312,'牙盘')):
            fit_part(scene,frame,label)
        for frame,label,kind,direction in ((193,'前拨','fd',(.23,-1,.06)),
                                           (289,'牙盘','fc',(.18,-1,.12)),
                                           (1,'后拨','rd',(-.1,-1,-.13))):
            camera_file = COMPARISONS/'match'/(kind+'-'+kit['id'])/'camera.json'
            view = json.loads(camera_file.read_text()) if camera_file.exists() else None
            fit_part(scene,frame,label,direction,view)
        scene.camera = next(m.camera for m in scene.timeline_markers if m.frame==1)
        scene.display.shading.color_type = 'MATERIAL'
        scene.display.shading.show_cavity = True
        scene.display.shading.cavity_type = 'WORLD'
        scene.display.matcap_ssao_distance = .003
    window.scene = next(s for s in bpy.data.scenes if s.name.startswith('零件 · 套件 · 01'))
    for area in window.screen.areas:
        if area.type=='VIEW_3D':
            view = area.spaces.active
            view.region_3d.view_perspective = 'CAMERA'
            view.region_3d.view_camera_zoom = 10
            view.region_3d.view_camera_offset = (0,0)
            view.shading.type = 'SOLID'
            view.shading.color_type = 'MATERIAL'
            view.shading.show_cavity = True
            view.shading.cavity_type = 'WORLD'
            view.overlay.show_overlays = False
    print('Packed',len(photos),'full-size images',flush=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/bike-staged.blend'),compress=True)


# Review frames follow the original full-kit reference and precede the
# individual product shots. They display stills, leaving the NLA rigs live.
REVIEW = (
    (600,'rd','后拨'), (605,'fd','前拨'), (610,'fc','牙盘'),
    (615,'right','右曲柄'), (620,'left','左曲柄'),
)


def attach_boards():
    window = bpy.context.window
    name = '00 · 同角度对照'
    guide = bpy.data.texts.get(name) or bpy.data.texts.new(name)
    guide.clear()
    guide.write('每组左侧为原图，右侧为实际三维模型渲染。静态图板仅在相机视图显示。\n'
                '600 后拨 / 605 前拨 / 610 牙盘 / 615 右曲柄 / 620 左曲柄\n'
                '1、193、289 帧回到三维零件。625 帧起每 24 帧查看原始照片。\n'
                '相机为根据照片轮廓与相对深度拟合的正交视角。拍摄透视、反光和遮挡可能造成偏差。\n'
                '右曲柄与牙盘按相同取景裁切，左曲柄按独立照片取景。Force D2 左曲柄另参考 Wide 版臂身。\n'
                '完整对照见 qa/fit-study/proof/index.html。橙色为仅照片覆盖，蓝色为仅模型覆盖。\n')
    for i,kit in enumerate(KITS,1):
        scene = next(s for s in bpy.data.scenes if s.name.startswith(f'零件 · 套件 · {i:02} · '))
        window.scene = scene
        guide.write('\n'+kit['model']+'\n')
        for frame,part,title in REVIEW:
            label = '对照 · '+title
            marker = next((m for m in scene.timeline_markers if m.frame==frame),None)
            if marker:
                if marker.name!=label:
                    raise ValueError((scene.name,frame,marker.name))
                data = marker.camera.data
                data.background_images.clear()
            else:
                data = bpy.data.cameras.new(label)
                data.type = 'ORTHO'
                data.ortho_scale = 1.2
                camera = bpy.data.objects.new(label,data)
                scene.collection.objects.link(camera)
                camera.location = (-4,-2,0)
                camera.rotation_euler = Vector((0,1,0)).to_track_quat('-Z','Y').to_euler()
                scene.timeline_markers.new(label,frame=frame).camera = camera
            image_path = COMPARISONS/'proof/boards'/f"{part}-{kit['id']}.jpg"
            img = bpy.data.images.load(str(image_path))
            img.name = f"{i:02} · {label}"
            img.pack()
            data.show_background_images = True
            layer = data.background_images.new()
            layer.image = img
            layer.alpha = 1
            layer.display_depth = 'FRONT'
            layer.frame_method = 'FIT'
            guide.write(f"{frame}  {title}  {image_path.name}\n")
        scene.frame_set(1)
    window.scene = next(s for s in bpy.data.scenes if s.name.startswith('零件 · 套件 · 01'))
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/bike-review.blend'),compress=True)


def verify_study():
    """Run after reopening the staged file, including a complete pose cycle."""
    from bpy_extras.object_utils import world_to_camera_view
    guide = bpy.data.texts['00 · 传动高清参考']
    references = set()
    for i,kit in enumerate(KITS,1):
        scene = next(s for s in bpy.data.scenes if s.name.startswith(f'零件 · 套件 · {i:02} · '))
        bpy.context.window.scene = scene
        # Build the dependency graph for the newly activated scene before
        # sampling its NLA strips in background mode.
        scene.view_layers[0].update()
        assert scene.frame_current==1
        for start,prefix in ((24,'rd-'),(216,'fd-'),(312,'crank-')):
            nodes = [o for o in scene.objects if o.get('id','').startswith(prefix)]
            assert nodes and all(node.get('drivetrain_hd') for node in nodes),scene.name
            scene.frame_set(start-23)
            scene.view_layers[0].update()
            assembled = {o:o.location.copy() for o in nodes}
            for node in nodes:
                assert (node.location*1000-Vector(node['origin_mm'])).length<.01,node.name
                expected = '105' if kit['id']=='105-di2' and prefix=='crank-' else kit['id']
                pieces = [o for o in node.children_recursive if o.type=='MESH']
                assert pieces and all(o.data['kit']==expected for o in pieces),node.name
            for offset in (0,30,60):
                scene.frame_set(start+offset)
                scene.view_layers[0].update()
                for node in nodes:
                    for mesh in node.children_recursive:
                        if mesh.type!='MESH' or mesh.hide_render:
                            continue
                        for corner in mesh.bound_box:
                            pos = world_to_camera_view(scene,scene.camera,mesh.matrix_world @ Vector(corner))
                            assert 0<=pos.x<=1 and 0<=pos.y<=1,(scene.name,scene.frame_current,mesh.name)
            for node in nodes:
                travel = (node.location-assembled[node])*1000
                assert (travel-Vector(node['travel_mm'])).length<.01,node.name
            scene.frame_set(start-23)
            scene.view_layers[0].update()
            assert all((o.location-assembled[o]).length<.000001 for o in nodes)
        if bpy.data.texts.get('00 · 同角度对照'):
            for frame,part,title in REVIEW:
                scene.frame_set(frame)
                img = scene.camera.data.background_images[0].image
                assert img.packed_file and title in img.name,(scene.name,frame)
                assert tuple(img.size)==(2400,1500),img.name
        for frame in range(625,scene.frame_end+1,24):
            scene.frame_set(frame)
            image = scene.camera.data.background_images[0].image
            assert image.packed_file and image['source'] in guide.as_string(),image.name
            references.add(image)
        scene.frame_set(1)
        print('Verified',scene.name,flush=True)
    assert len(references)==61,len(references)
    print('Packed reference images',len(references))


if __name__=='__main__' and bpy.app.background:
    args = sys.argv[sys.argv.index('--')+1:]
    if args and args[0]=='prepare':
        WORK.mkdir(parents=True,exist_ok=True)
        for kit in KITS:
            if len(args)==1 or kit['id'] in args[1:]:
                prepare(kit)
    elif args==['apply']:
        apply_study()
    elif args==['boards']:
        attach_boards()
    elif args==['verify']:
        verify_study()
    else:
        raise ValueError('Expected -- prepare, -- apply, -- boards, or -- verify')
