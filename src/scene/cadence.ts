import {
  ACESFilmicToneMapping, Color, Group, InstancedMesh, LineSegments, LoaderUtils, Matrix4, Mesh, OrthographicCamera,
  Plane, Raycaster, Scene, Vector2, Vector3, WebGLRenderer,
} from 'three'
import type { Material, Object3D } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import type { Gear } from '../state/cadence'
import type { CadenceMotion, TransmissionLayout } from './cadence-motion'
import { bottomBracket, pitchRadius, turn } from './cadence-motion'
import { makeGear, makeWheel } from './cadence-gears'
import { downloadModel, modelUrl } from './download'
import { light } from './lighting'
import { resizeRenderer } from './viewport'

export type CadenceView = 'drive' | 'front' | 'rear' | 'wheel'

interface Hooks {
  select(gear: Gear): void
  preview(gear?: Gear): void
  failed(): void
}

function release(root: Object3D) {
  const materials = new Set<Material>()
  root.traverse((object) => {
    if (!(object instanceof Mesh) && !(object instanceof LineSegments)) return
    object.geometry.dispose()
    for (const material of [object.material].flat()) materials.add(material)
  })
  for (const material of materials) material.dispose()
}

function assemble(assets: Map<string, Object3D>, drive: CadenceMotion, layout: TransmissionLayout) {
  const root = new Group()
  root.scale.setScalar(.001)
  function mount(key: string, parent = root) {
    const object = new Group()
    const source = assets.get(key)!.clone()
    source.scale.multiplyScalar(1000)
    object.add(source)
    parent.add(object)
    return object
  }

  const crank = mount('crank')
  crank.position.set(bottomBracket.x, bottomBracket.y, 0)
  mount('cups').position.copy(crank.position)
  const hub = mount('hub')
  const lock = mount('lockring', hub)
  lock.position.z = layout.cogs.at(-1)!.z + 2.6
  const outline = makeWheel(drive.mm)
  hub.add(outline)
  const wheel = mount('wheel', hub)
  const size = drive.mm / (339 * turn)
  wheel.scale.set(size, size, 1)
  const gears = [
    ...layout.rings.map(({ teeth, z }, i) => makeGear(teeth, z, true, i === 0)),
    ...layout.cogs.map(({ teeth, z }) => makeGear(teeth, z, false, false)),
  ]
  for (const gear of gears) (gear.front ? crank : hub).add(gear.root)
  const spider = mount('spider', gears[0].root)
  const reach = (gears[0].radius - 13) / 84
  spider.scale.set(reach, reach, 1)
  const front = layout.frontMount ? mount('front-mount') : undefined
  if (front && layout.frontMount) front.position.copy(layout.frontMount)
  const lever = front && mount('front-lever', front)
  const fork = front && mount('front-guide', front)

  mount('hanger')
  const stays = [mount('stay'), mount('stay')]
  const carrier = mount('carrier')
  const cage = mount('cage')
  cage.scale.y = layout.cage / 106
  const jockeys = drive.kit.pulleys.map((teeth) => ({
    wheel: mount('pulley-' + teeth),
    bearing: mount('bearing'),
  }))

  // Meshopt applies a local decode transform, sometimes on a new child per
  // material. Keep it in the instance matrix instead of modifying the shared
  // normalized buffers. Two alternating batches replace 100+ moving objects.
  const links = ['link-inner', drive.kit.driver === 'XDR' ? 'link-flat' : 'link-outer'].map((key) => {
    const batches: { mesh: InstancedMesh; bind: Matrix4 }[] = []
    assets.get(key)!.traverse((node) => {
      if (!(node instanceof Mesh)) return
      const mesh = new InstancedMesh(node.geometry, node.material, layout.count / 2)
      // One brass outer plate makes the pitch travel visible at a glance.
      if (node.material.name === 'RBA.lab-nickel') mesh.setColorAt(0, new Color(2.6, 1.16, .19))
      mesh.frustumCulled = false
      root.add(mesh)
      batches.push({ mesh, bind: new Matrix4().makeScale(1000, 1000, 1000).multiply(node.matrixWorld) })
    })
    return batches
  })
  const x = new Vector3()
  const y = new Vector3()
  const z = new Vector3()
  const matrix = new Matrix4()
  const instance = new Matrix4()

  type Disc = (typeof gears)[number]
  let hover: Disc | undefined
  let selected: Gear | undefined
  let isolated = false
  function highlight(preview?: Disc) {
    hover = preview
    selected = drive.reading
    for (const gear of gears) {
      const active = gear.teeth === (gear.front ? selected.front : selected.rear)
      gear.highlight(active, gear === preview && !active, isolated)
    }
    spider.visible = !isolated || selected.front === gears[0].teeth
  }

  function pose(view: CadenceView) {
    const path = drive.path!
    if (selected !== drive.reading) highlight()
    wheel.visible = view === 'wheel'
    outline.visible = view === 'drive'
    crank.rotation.z = -(drive.crank % 1) * turn
    hub.rotation.z = -(drive.wheel % 1) * turn
    const [ring, tension, guide, cog] = path.spans
    if (fork && lever) {
      // The guide slides across the rings. Aim the lever down from the
      // fixed X axle to the pin 16 mm below it in the exported model.
      fork.position.z = drive.forkOffset
      lever.rotation.x = -Math.atan2(fork.position.z, 16)
    }
    if (!drive.shifting) {
      for (const gear of gears) {
        const span = gear.front ? ring : cog
        if (gear.teeth === span.wheel.teeth)
          gear.row.rotation.z = drive.phase(span) - (gear.front ? crank : hub).rotation.z
      }
    }
    for (const [i, pair] of jockeys.entries()) {
      const span = i ? tension : guide
      pair.wheel.position.copy(span.wheel)
      pair.wheel.rotation.z = drive.phase(span)
      pair.bearing.position.copy(span.wheel)
    }
    cage.position.copy(guide.wheel)
    cage.rotation.z = path.angle + Math.PI / 2
    carrier.position.copy(guide.wheel)
    for (const [i, stay] of stays.entries()) {
      const offset = i ? 7 : -7
      stay.position.set(-41, -66 + offset, 91)
      x.set(guide.wheel.x - 10, guide.wheel.y + offset, guide.wheel.z + 22).sub(stay.position)
      stay.scale.x = x.length() / 70
      stay.quaternion.setFromUnitVectors(y.set(1, 0, 0), x.normalize())
    }
    const pins = drive.pins
    for (let i = 0; i < pins.length; i++) {
      const a = pins[i]
      const b = pins[(i + 1) % pins.length]
      x.subVectors(b, a).normalize()
      y.set(-x.y, x.x, 0).normalize()
      z.crossVectors(x, y)
      matrix.makeBasis(x, y, z).setPosition(a.x, a.y, a.z)
      for (const batch of links[i % 2]) batch.mesh.setMatrixAt(i >> 1, instance.multiplyMatrices(matrix, batch.bind))
    }
    for (const pair of links) for (const batch of pair) batch.mesh.instanceMatrix.needsUpdate = true
  }

  // Pick concentric pitch bands in their own axial planes. A ray through
  // the front plate can still choose the inner ring behind its spider.
  const plane = new Plane(new Vector3(0, 0, 1))
  const point = new Vector3()
  function hit(ray: Raycaster) {
    let match: Disc | undefined
    let closest = Infinity
    for (const gear of gears) {
      plane.constant = -gear.root.position.z / 1000
      if (!ray.ray.intersectPlane(plane, point)) continue
      point.multiplyScalar(1000)
      if (gear.front) point.sub(crank.position)
      const r = Math.hypot(point.x, point.y)
      if (r < 10 || r > gear.radius + 5) continue
      const distance = Math.abs(r - gear.radius)
      if (distance < closest) {
        match = gear
        closest = distance
      }
    }
    return match
  }

  return {
    root, pose, hit,
    preview(disc?: Disc) {
      if (hover === disc) return false
      highlight(disc)
      return true
    },
    isolate(enabled: boolean) {
      isolated = enabled
      highlight()
    },
    dispose() {
      // The decoded GLB owns all cloned parts. Retain their shared buffers
      // for the next setup and release just this setup's generated meshes.
      spider.removeFromParent()
      for (const gear of gears) release(gear.root)
      release(outline)
      for (const pair of links) for (const batch of pair) batch.mesh.dispose()
      root.removeFromParent()
    },
  }
}

export async function startCadence(
  host: HTMLElement,
  signal: AbortSignal,
  progress: (percent: number) => void,
  hooks: Hooks,
) {
  const name = 'variants/cadence'
  const data = await downloadModel(name, progress, signal)
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
  const file = await loader.parseAsync(data, LoaderUtils.extractUrlBase(modelUrl(name)))
  signal.throwIfAborted()
  file.scene.updateMatrixWorld(true)
  const assets = new Map<string, Object3D>()
  file.scene.traverse((node) => {
    if (node.userData.labPart) assets.set(node.userData.labPart, node)
  })
  const canvas = document.createElement('canvas')
  canvas.setAttribute('aria-label', '公路车传动系统。拖动旋转，点选盘片切换挡位。')
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true })
  renderer.toneMapping = ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.04
  const scene = new Scene()
  const unlight = light(renderer, scene)
  const camera = new OrthographicCamera(-1, 1, 1, -1, .001, 8)
  const controls = new OrbitControls(camera, canvas)
  controls.minZoom = .55
  controls.maxZoom = 8
  let view: CadenceView = 'drive'
  let isolated = false
  let active: CadenceMotion | undefined
  let rig: ReturnType<typeof assemble> | undefined
  const draw = () => {
    if (rig && !canvas.hidden) renderer.render(scene, camera)
  }
  function resize() {
    const w = host.clientWidth
    const h = host.clientHeight
    if (!w || !h || !active) return
    resizeRenderer(renderer, w, h)
    const radius = active.mm / (turn * 1000)
    const bounds = {
      drive: [.36, .201],
      front: [.143, Math.max(.142, pitchRadius(active.kit.rings[0]) / 1000 + .044)],
      rear: [.106, Math.max(.101, pitchRadius(active.kit.cogs[0]) / 1000 + .035)],
      wheel: [(radius + .64) / 2, radius + .045],
    }
    const [x, y] = bounds[view]
    const half = Math.max(x, y * w / h)
    camera.left = -half
    camera.right = half
    camera.top = half * h / w
    camera.bottom = -camera.top
    camera.updateProjectionMatrix()
    draw()
  }
  function look(next: CadenceView) {
    view = next
    camera.zoom = 1
    const focus = {
      drive: [.256, -.066, .04], front: [.403, -.07, .045], rear: [.01, -.021, .044],
      wheel: [(.60 - (active?.mm ?? 2130) / (turn * 1000)) / 2, 0, 0],
    }
    const direction = { drive: [-.27, .17, 1], front: [.38, .2, 1], rear: [-.82, .28, 1], wheel: [-.14, .06, 1] }
    rig?.pose(view)
    controls.target.fromArray(focus[view])
    camera.position.fromArray(direction[view]).add(controls.target)
    controls.update()
    resize()
  }

  const ray = new Raycaster()
  const pointer = new Vector2()
  function point(event: PointerEvent) {
    const box = canvas.getBoundingClientRect()
    pointer.set(2 * (event.clientX - box.left) / box.width - 1, 1 - 2 * (event.clientY - box.top) / box.height)
    ray.setFromCamera(pointer, camera)
    const disc = rig?.hit(ray)
    if (!disc || !active) return
    const gear = disc.front
      ? { front: disc.teeth, rear: active.reading.rear }
      : { front: active.reading.front, rear: disc.teeth }
    return { disc, gear }
  }
  let press: PointerEvent | undefined
  function clear() {
    const changed = rig?.preview()
    canvas.style.cursor = ''
    hooks.preview()
    if (changed) draw()
  }
  canvas.onpointerdown = (event) => {
    press = event.isPrimary && event.button === 0 ? event : undefined
  }
  canvas.onpointermove = (event) => {
    if (press && Math.hypot(press.clientX - event.clientX, press.clientY - event.clientY) > 5) press = undefined
    if (event.buttons || event.pointerType === 'touch') return
    const picked = point(event)
    if (!rig?.preview(picked?.disc)) return
    canvas.style.cursor = picked ? 'pointer' : ''
    hooks.preview(picked?.gear)
    draw()
  }
  canvas.onpointerup = (event) => {
    if (press?.pointerId === event.pointerId) {
      const picked = point(event)
      if (picked) hooks.select(picked.gear)
    }
    press = undefined
    clear()
  }
  canvas.onpointercancel = () => { press = undefined }
  canvas.onpointerleave = clear
  const observer = new ResizeObserver(resize)
  observer.observe(host)
  controls.addEventListener('change', draw)
  canvas.addEventListener('webglcontextlost', hooks.failed)
  host.append(canvas)
  return {
    look,
    isolate(enabled: boolean) {
      isolated = enabled
      rig?.isolate(enabled)
      draw()
    },
    draw(drive: CadenceMotion) {
      if (active !== drive) {
        rig?.dispose()
        rig = undefined
        active = drive
        canvas.hidden = !drive.layout
        if (!drive.layout) return
        rig = assemble(assets, drive, drive.layout)
        rig.isolate(isolated)
        scene.add(rig.root)
        look(view)
      }
      rig?.pose(view)
      draw()
    },
    dispose() {
      observer.disconnect()
      controls.dispose()
      canvas.removeEventListener('webglcontextlost', hooks.failed)
      rig?.dispose()
      release(file.scene)
      unlight()
      renderer.dispose()
      renderer.forceContextLoss()
      canvas.remove()
    },
  }
}

export type CadenceStage = Awaited<ReturnType<typeof startCadence>>
