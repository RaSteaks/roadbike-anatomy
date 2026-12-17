import {
  Mesh,
  AnimationMixer,
  Box3,
  Color,
  LoopOnce,
  MeshBasicMaterial,
  PerspectiveCamera,
  Raycaster,
  Scene,
  Sphere,
  Texture,
  Vector2,
  Vector3,
  WebGLRenderer,
} from 'three'
import type { AnimationAction, Material, Object3D } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { LoaderUtils } from 'three'
import { downloadModel, modelUrl } from './download'
import { light } from './lighting'
import { props } from '../content/load'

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

const accent = new Color(0x3d8bff)

interface Side {
  root: Object3D
  action?: AnimationAction
  mixer: AnimationMixer
  // The named parts of the component and the meshes that draw each one.
  parts: Map<string, Mesh[]>
}

// The part a mesh belongs to: its nearest ancestor carrying a part id.
function partOf(obj: Object3D | null) {
  for (let o = obj; o; o = o.parent) if (o.userData.id && o.userData.level) return o.userData.id as string
  return ''
}

async function load(name: string, progress: (pct: number) => void): Promise<Side> {
  const data = await downloadModel(name, progress)
  const file = await loader.parseAsync(data, LoaderUtils.extractUrlBase(modelUrl(name)))
  const root = file.scene
  const parts = new Map<string, Mesh[]>()
  root.traverse((obj) => {
    // Some detail scenes carry teaching props that are not part of the
    // component, e.g. the rear derailleur's reference sprockets. Optional
    // extras (a shoe sole, a power-meter pedal body) stay out as well.
    if (obj.userData.id in props) obj.visible = false
    if (obj.userData.optional || obj.userData.meter === 'pedal') obj.visible = false
    if (!(obj instanceof Mesh)) return
    // Own materials, so lighting up a part on one side leaves the other alone.
    obj.material = Array.isArray(obj.material)
      ? obj.material.map((m: Material) => m.clone())
      : (obj.material as Material).clone()
    const id = partOf(obj)
    if (id) parts.set(id, [...(parts.get(id) ?? []), obj])
  })
  const mixer = new AnimationMixer(root)
  const clip = file.animations.find((c) => c.name === 'L3_explode')
  const action = clip ? mixer.clipAction(clip) : undefined
  if (action) {
    action.setLoop(LoopOnce, 1)
    action.clampWhenFinished = true
    action.play().paused = true
  }
  return { root, action, mixer, parts }
}

// The renderer keeps every uploaded buffer until it is told otherwise, and
// a crankset alone has a million triangles. Each side owns its materials.
function release(side: Side) {
  side.mixer.stopAllAction()
  side.root.traverse((obj) => {
    if (!(obj instanceof Mesh)) return
    obj.geometry.dispose()
    for (const material of [obj.material].flat() as Material[]) {
      for (const value of Object.values(material)) if (value instanceof Texture) value.dispose()
      material.dispose()
    }
  })
}

// Bounds of what is drawn; hidden teaching props do not count.
function visibleBox(objects: Object3D[]) {
  const box = new Box3()
  for (const root of objects) {
    root.updateMatrixWorld(true)
    root.traverseVisible((obj) => {
      if (obj instanceof Mesh) box.expandByObject(obj)
    })
  }
  return box
}
const shown = (meshes: Mesh[]) => meshes.filter((m) => {
  for (let o: Object3D | null = m; o; o = o.parent) if (!o.visible) return false
  return true
})

function pose(side: Side, amount: number) {
  if (!side.action) return
  side.action.time = amount * side.action.getClip().duration
  side.mixer.update(0)
}

export type CompareMode = 'side' | 'overlay'
export interface CompareHooks {
  // A part pointed at on either model, or '' when the pointer leaves.
  hover(id: string): void
  // Where each part's label goes, in stage pixels.
  labels(items: { side: number; id: string; x: number; y: number }[]): void
  // Pixels for a round length in millimetres at the models' depth.
  scale(mm: number, px: number): void
}

// Two models seen through one shared camera. Side by side, each has its own
// viewport and turns about its own centre, so both always face the same way;
// overlaid, the second is drawn as a translucent ghost over the first.
export function startCompare(host: HTMLElement, status: HTMLElement, initial: number, hooks: CompareHooks) {
  const canvas = document.createElement('canvas')
  host.prepend(canvas)
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true })
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
  const scene = new Scene()
  const camera = new PerspectiveCamera(32, 1, 0.001, 50)
  const controls = new OrbitControls(camera, canvas)
  controls.zoomSpeed = 0.74
  light(renderer, scene)
  const ghost = new MeshBasicMaterial({ color: 0x3d8bff, transparent: true, opacity: 0.3, depthWrite: false })
  let sides: Side[] = []
  let amount = initial
  let mode: CompareMode = 'side'
  let focus = ''
  let token = 0
  let frame = 0
  let detailShown = ''
  let loading = false
  let lost = false
  let closed = false

  // The viewports in CSS pixels: two halves, stacked on a tall stage, or one.
  function viewports() {
    const w = canvas.clientWidth
    const h = canvas.clientHeight
    if (mode === 'overlay') return [{ x: 0, y: 0, w, h }]
    if (h > w * 1.1) return [{ x: 0, y: 0, w, h: h / 2 }, { x: 0, y: h / 2, w, h: h / 2 }]
    return [{ x: 0, y: 0, w: w / 2, h }, { x: w / 2, y: 0, w: w / 2, h }]
  }

  function only(index: number | undefined) {
    sides.forEach((side, i) => (side.root.visible = index === undefined || i === index))
  }

  function draw() {
    frame = 0
    if (lost) return
    const h = canvas.clientHeight
    const ports = viewports()
    camera.aspect = ports[0].w / ports[0].h
    camera.updateProjectionMatrix()
    renderer.setScissorTest(true)
    renderer.autoClear = false
    renderer.clear()
    if (mode === 'overlay') {
      const v = ports[0]
      renderer.setViewport(v.x, h - v.y - v.h, v.w, v.h)
      renderer.setScissor(v.x, h - v.y - v.h, v.w, v.h)
      only(0)
      renderer.render(scene, camera)
      only(1)
      // The ghost keeps the depth test: blue shows where the second version
      // reaches beyond or in front of the first, which is where they differ.
      scene.overrideMaterial = ghost
      renderer.render(scene, camera)
      scene.overrideMaterial = null
    } else {
      ports.forEach((v, i) => {
        renderer.setViewport(v.x, h - v.y - v.h, v.w, v.h)
        renderer.setScissor(v.x, h - v.y - v.h, v.w, v.h)
        only(i)
        renderer.render(scene, camera)
      })
    }
    only(undefined)
    renderer.setScissorTest(false)
    report(ports)
  }

  // Label anchors and the scale bar follow the view.
  function report(ports: ReturnType<typeof viewports>) {
    const items: { side: number; id: string; x: number; y: number }[] = []
    const p = new Vector3()
    sides.forEach((side, i) => {
      const v = mode === 'overlay' ? ports[0] : ports[i]
      for (const [id, meshes] of side.parts) {
        const visible = shown(meshes)
        if (!visible.length) continue
        // Above the part's top edge on screen: parts threaded on one axle
        // share a centre, but each reaches a different height.
        const { min, max } = visibleBox(visible)
        let x = 0
        let y = -Infinity
        for (const cx of [min.x, max.x])
          for (const cy of [min.y, max.y])
            for (const cz of [min.z, max.z]) {
              p.set(cx, cy, cz).project(camera)
              x += p.x / 8
              y = Math.max(y, p.y)
            }
        items.push({ side: i, id, x: v.x + ((x + 1) / 2) * v.w, y: v.y + ((1 - y) / 2) * v.h - 10 })
      }
    })
    hooks.labels(items)
    // Millimetres per pixel at the orbit centre, rounded to a readable bar.
    const right = new Vector3().setFromMatrixColumn(camera.matrixWorld, 0)
    const a = controls.target.clone().project(camera)
    const b = controls.target.clone().addScaledVector(right, 0.01).project(camera)
    const pxPerMm = (Math.abs(b.x - a.x) / 2) * ports[0].w / 10
    const mm = [5, 10, 20, 25, 50, 100, 200].find((n) => n * pxPerMm >= 70) ?? 200
    hooks.scale(mm, mm * pxPerMm)
  }

  const invalidate = () => {
    if (!frame) frame = requestAnimationFrame(draw)
  }
  controls.addEventListener('change', invalidate)
  // Leaving the page gives the context up on purpose; only an unexpected
  // loss is worth a word. The table below keeps working meanwhile.
  canvas.addEventListener('webglcontextlost', () => {
    if (closed) return
    lost = true
    status.textContent = '3D 视图暂时中断，规格对比仍可查看。如未自动恢复，请刷新页面。'
    status.hidden = false
  })
  canvas.addEventListener('webglcontextrestored', () => {
    lost = false
    if (!loading) status.hidden = true
    invalidate()
  })

  function resize() {
    const w = host.clientWidth
    const h = host.clientHeight
    if (!w || !h) return
    renderer.setSize(w, h, false)
    if (sides.length) fit()
    invalidate()
  }
  const observer = new ResizeObserver(resize)
  observer.observe(host)

  // Each model is centred on the origin by its assembled bounds, so the two
  // line up when overlaid and stay put while the slider takes them apart.
  function centre() {
    for (const side of sides) {
      side.root.position.set(0, 0, 0)
      pose(side, 0)
      const c = visibleBox([side.root]).getCenter(new Vector3())
      side.root.position.copy(c.negate())
    }
  }

  // Frame the larger model in one viewport, at the current spread or at
  // least half open, so scrubbing does not push parts out of view at once.
  function fit() {
    const direction = new Vector3(...(views[detailShown] ?? [0.44, 0.34, 1])).normalize()
    let radius = 0
    for (const side of sides) {
      pose(side, Math.max(amount, 0.5))
      radius = Math.max(radius, visibleBox([side.root]).getBoundingSphere(new Sphere()).radius)
      pose(side, amount)
    }
    const v = viewports()[0]
    camera.aspect = v.w / v.h
    const vertical = Math.tan((camera.fov * Math.PI) / 360)
    const fill = Math.min(vertical, vertical * camera.aspect)
    const distance = (radius * 1.08) / fill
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
    loading = true
    status.hidden = false
    status.textContent = '载入模型…'
    const progress = [0, 0]
    const report = (i: number) => (pct: number) => {
      progress[i] = pct
      if (mine === token) status.textContent = '载入模型 ' + Math.round((progress[0] + progress[1]) / 2) + '%'
    }
    try {
      const loaded = await Promise.all([load(a, report(0)), load(b, report(1))])
      // A superseded pair was never drawn, so nothing of it reached the GPU.
      if (mine !== token) return false
      loading = false
      for (const side of sides) {
        scene.remove(side.root)
        release(side)
      }
      sides = loaded
      for (const side of sides) scene.add(side.root)
      detailShown = detail
      centre()
      renderer.setSize(host.clientWidth, host.clientHeight, false)
      fit()
      for (const side of sides) pose(side, amount)
      highlight(focus)
      if (!lost) status.hidden = true
      invalidate()
      return sides.some((side) => side.action)
    } catch {
      if (mine === token) {
        loading = false
        status.textContent = '模型载入失败，可以重新选择以重试。'
      }
      return false
    }
  }

  function setAmount(value: number) {
    amount = value
    for (const side of sides) pose(side, amount)
    invalidate()
  }

  function setMode(next: CompareMode) {
    mode = next
    fit()
    invalidate()
  }

  // Light up one part on both models. Returns the sides that lack it, so the
  // page can say so instead of leaving one model unmarked.
  function highlight(id: string) {
    focus = id
    const missing: number[] = []
    sides.forEach((side, i) => {
      for (const [part, meshes] of side.parts)
        for (const mesh of meshes)
          for (const m of [mesh.material].flat() as Material[]) {
            const lit = m as Material & { emissive?: Color; emissiveIntensity?: number }
            if (!lit.emissive) continue
            lit.userData.base ??= lit.emissive.clone()
            lit.emissive.copy(part === id ? accent : lit.userData.base)
            lit.emissiveIntensity = part === id ? 0.55 : 1
          }
      if (id && !shown(side.parts.get(id) ?? []).length) missing.push(i)
    })
    invalidate()
    return missing
  }

  // Pointing at a part on either model lights it on both.
  const ray = new Raycaster()
  const pointer = new Vector2()
  let hovered = ''
  canvas.addEventListener('pointermove', (e) => {
    if (e.buttons) return
    const rect = canvas.getBoundingClientRect()
    const x = e.clientX - rect.left
    const y = e.clientY - rect.top
    const ports = viewports()
    const i = ports.findIndex((v) => x >= v.x && x < v.x + v.w && y >= v.y && y < v.y + v.h)
    let id = ''
    if (i >= 0) {
      const v = ports[i]
      pointer.set(((x - v.x) / v.w) * 2 - 1, -((y - v.y) / v.h) * 2 + 1)
      camera.aspect = v.w / v.h
      camera.updateProjectionMatrix()
      ray.setFromCamera(pointer, camera)
      // Overlaid, the solid model is the one under the pointer.
      const target = sides[mode === 'overlay' ? 0 : i]
      if (target) {
        const hit = ray.intersectObject(target.root, true).find((h) => shown([h.object as Mesh]).length)
        id = partOf(hit?.object ?? null)
      }
    }
    if (id === hovered) return
    hovered = id
    canvas.style.cursor = id ? 'pointer' : 'grab'
    hooks.hover(id)
  })
  canvas.addEventListener('pointerleave', () => {
    if (!hovered) return
    hovered = ''
    hooks.hover('')
  })

  function dispose() {
    token++
    closed = true
    observer.disconnect()
    cancelAnimationFrame(frame)
    controls.dispose()
    ghost.dispose()
    renderer.dispose()
    renderer.forceContextLoss()
    canvas.remove()
  }
  resize()
  return { show, setAmount, setMode, highlight, refit: () => (fit(), invalidate()), dispose }
}
export type CompareStage = ReturnType<typeof startCompare>
