import {
  Mesh,
  AmbientLight,
  AnimationMixer,
  Box3,
  DirectionalLight,
  LoopOnce,
  PerspectiveCamera,
  PMREMGenerator,
  Scene,
  Vector3,
  WebGLRenderer,
} from 'three'
import type { AnimationAction, Object3D } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { LoaderUtils } from 'three'
import { downloadModel, modelUrl } from './download'

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)

// The same viewing directions the main viewer uses for these detail scenes.
const views: Record<string, [number, number, number]> = {
  'crankset-bb': [1, 0.3, 0.66],
  cassette: [0.88, 0.24, 0.5],
  'front-derailleur': [0.52, 0.2, 1],
  'rear-derailleur': [0.73, 0.21, 1],
  shifter: [0.44, 0.34, 1],
  'pedal-cleat': [0.45, 0.66, 1],
  // Cleats lie flat; look from above and a little to the side.
  cleat: [0.35, 1, 0.5],
}

const props = ['rd-sprockets']

interface Side {
  root: Object3D
  action?: AnimationAction
  mixer: AnimationMixer
  box: Box3
}

async function load(name: string, progress: (pct: number) => void): Promise<Side> {
  const data = await downloadModel(name, progress)
  const file = await loader.parseAsync(data, LoaderUtils.extractUrlBase(modelUrl(name)))
  const root = file.scene
  // Some detail scenes carry teaching props that are not part of the
  // component, e.g. the rear derailleur's three reference sprockets that mark
  // where the pulley lines up. Side by side they read as part of the product.
  root.traverse((obj) => {
    if (props.includes(obj.userData.id)) obj.visible = false
    // Optional extras (a shoe sole, a power-meter pedal body) appear in the
    // main viewer only when selected; leave them out of the side-by-side view.
    if (obj.userData.optional || obj.userData.meter === 'pedal') obj.visible = false
  })
  const mixer = new AnimationMixer(root)
  const clip = file.animations.find((c) => c.name === 'L3_explode')
  const action = clip ? mixer.clipAction(clip) : undefined
  if (action) {
    action.setLoop(LoopOnce, 1)
    action.clampWhenFinished = true
    action.play().paused = true
  }
  return { root, action, mixer, box: new Box3() }
}

// Bounds of what is drawn; hidden teaching props do not count.
function visibleBox(root: Object3D) {
  const box = new Box3()
  root.updateMatrixWorld(true)
  root.traverseVisible((obj) => {
    if (obj instanceof Mesh) box.expandByObject(obj)
  })
  return box
}

function pose(side: Side, amount: number) {
  if (!side.action) return
  side.action.time = amount * side.action.getClip().duration
  side.mixer.update(0)
}

export function startCompare(host: HTMLElement, status: HTMLElement, initial: number) {
  const canvas = document.createElement('canvas')
  host.prepend(canvas)
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true })
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
  const scene = new Scene()
  const camera = new PerspectiveCamera(32, 1, 0.001, 50)
  const controls = new OrbitControls(camera, canvas)
  controls.zoomSpeed = 0.74
  const room = new RoomEnvironment()
  const pmrem = new PMREMGenerator(renderer)
  scene.environment = pmrem.fromScene(room, 0.03).texture
  pmrem.dispose()
  room.dispose()
  scene.environmentIntensity = 0.84
  const key = new DirectionalLight(0xfff8ed, 1.57)
  key.position.set(4, 6, 3)
  const rim = new DirectionalLight(0xd8ebff, 1.96)
  rim.position.set(-3, 2, -4)
  scene.add(key, rim, new AmbientLight(0xf4f7ff, 0.45))
  const captions = [...host.querySelectorAll<HTMLElement>('[data-caption]')]
  let sides: Side[] = []
  let amount = initial
  let token = 0
  let frame = 0

  function draw() {
    frame = 0
    renderer.render(scene, camera)
    // Each caption follows the top of its own model as the view turns.
    const w = canvas.clientWidth
    const h = canvas.clientHeight
    // Each caption sits above the highest point of its model on screen, so a
    // flat part seen from above is not covered by its own name.
    const corner = new Vector3()
    sides.forEach((side, i) => {
      const { min, max } = side.box
      let x = 0
      let y = -Infinity
      for (const cx of [min.x, max.x])
        for (const cy of [min.y, max.y])
          for (const cz of [min.z, max.z]) {
            corner.set(cx, cy, cz).project(camera)
            x += corner.x / 8
            y = Math.max(y, corner.y)
          }
      const p = { x, y }
      const caption = captions[i]
      if (!caption) return
      caption.style.left = ((p.x + 1) / 2) * w + 'px'
      caption.style.top = Math.max(8, ((1 - p.y) / 2) * h - 34) + 'px'
    })
  }
  const invalidate = () => {
    if (!frame) frame = requestAnimationFrame(draw)
  }
  controls.addEventListener('change', invalidate)

  function resize() {
    const w = host.clientWidth
    const h = host.clientHeight
    if (!w || !h) return
    camera.aspect = w / h
    camera.updateProjectionMatrix()
    renderer.setSize(w, h, false)
    // Turning a phone changes whether the pair should stack.
    if (arranged && sides.length && stacked !== camera.aspect < 0.9) arrange(arranged)
    invalidate()
  }
  const observer = new ResizeObserver(resize)
  observer.observe(host)

  // Two models stand side by side across the view direction, spaced by their
  // fully exploded size so the slider never makes them overlap.
  let arranged = ''
  let stacked = false
  function arrange(detail: string) {
    arranged = detail
    const direction = new Vector3(...(views[detail] ?? [0.44, 0.34, 1])).normalize()
    const right = new Vector3().crossVectors(new Vector3(0, 1, 0), direction).normalize()
    // A tall stage, as on a phone, stacks the pair instead of setting it side by side.
    stacked = camera.aspect < 0.9
    const across = stacked ? new Vector3().crossVectors(direction, right).normalize() : right
    let radius = 0
    const centers: Vector3[] = []
    for (const side of sides) {
      side.root.position.set(0, 0, 0)
      pose(side, 1)
      side.root.updateMatrixWorld(true)
      const box = visibleBox(side.root)
      centers.push(box.getCenter(new Vector3()))
      radius = Math.max(radius, box.getSize(new Vector3()).length() / 2)
    }
    sides.forEach((side, i) => {
      const shift = across.clone().multiplyScalar((i ? 1 : -1) * radius * (stacked ? -1.05 : 1.05))
      side.root.position.copy(shift.sub(centers[i]))
    })
    place()
    // Fit the pair across the width and one model across the height.
    const vertical = Math.tan((camera.fov * Math.PI) / 360)
    const horizontal = vertical * camera.aspect
    const distance = stacked
      ? Math.max((radius * 1.15) / horizontal, (radius * 2.15) / vertical)
      : Math.max((radius * 2.15) / horizontal, (radius * 1.15) / vertical)
    controls.target.set(0, 0, 0)
    camera.position.copy(direction).multiplyScalar(distance)
    camera.near = distance / 200
    camera.far = distance * 20
    camera.updateProjectionMatrix()
    controls.minDistance = distance * 0.08
    controls.maxDistance = distance * 4
    controls.update()
  }

  // Show two models, named as in public/models, framed for `detail`.
  // Resolves whether either one has an exploded pose to scrub through.
  async function show(detail: string, a: string, b: string): Promise<boolean> {
    const mine = ++token
    status.hidden = false
    status.textContent = '载入模型…'
    const progress = [0, 0]
    const report = (i: number) => (pct: number) => {
      progress[i] = pct
      if (mine === token) status.textContent = '载入模型 ' + Math.round((progress[0] + progress[1]) / 2) + '%'
    }
    try {
      const loaded = await Promise.all([
        load(a, report(0)),
        load(b, report(1)),
      ])
      if (mine !== token) return false
      for (const side of sides) scene.remove(side.root)
      sides = loaded
      for (const side of sides) scene.add(side.root)
      resize()
      arrange(detail)
      status.hidden = true
      invalidate()
      return sides.some((side) => side.action)
    } catch {
      if (mine === token) status.textContent = '模型载入失败，可以重新选择以重试。'
      return false
    }
  }

  // Pose both models at the shared amount and note where each caption sits.
  function place() {
    for (const side of sides) {
      pose(side, amount)
      side.root.updateMatrixWorld(true)
      const box = visibleBox(side.root)
      side.box.copy(box)
    }
  }

  function setAmount(value: number) {
    amount = value
    place()
    invalidate()
  }

  function dispose() {
    token++
    observer.disconnect()
    cancelAnimationFrame(frame)
    controls.dispose()
    renderer.dispose()
    renderer.forceContextLoss()
    canvas.remove()
  }
  resize()
  return { show, setAmount, dispose }
}
export type CompareStage = ReturnType<typeof startCompare>
