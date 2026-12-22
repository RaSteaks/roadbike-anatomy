import {
  Box3,
  Mesh,
  MeshStandardMaterial,
  PerspectiveCamera,
  Raycaster,
  Scene,
  Spherical,
  Vector2,
  Vector3,
  WebGLRenderer,
} from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { gsap } from 'gsap'
import {
  state,
  notify,
  partName,
  reduced,
  select,
  sidedParts,
  subscribe,
  visibleChildren,
} from '../state/store'
import { back, explodable, explode, reveal, target } from '../state/navigate'
import { hubOwner } from '../state/hubs'
import { icon } from '../ui/icons'
import { setSheet, sheetOpen } from '../ui/sheet'
import { categories, color, catalog, previewUrl } from '../content/load'
import { loadModel } from './model-registry'
import { modelProgress } from './download'
import { comparisonHub, build, calipers, defaults, installedHub, onBike, quickReleaseFile, rimCaliper, saveBuild, setBuild } from '../state/build'
import type { Part } from '../content/load'
import type { Model } from './model-registry'
import { sampleHub } from './hub'
import { light } from './lighting'
import { selectionOutline } from './outline'
import { resizeRenderer } from './viewport'

// A name with one sentence on what the part does, for labels and the hover tip.
function describe(element: HTMLElement, name: string, summary = '') {
  const title = document.createElement('b')
  title.textContent = name
  element.replaceChildren(title)
  const purpose = summary.split('。')[0]
  if (!purpose) return
  const line = document.createElement('small')
  line.textContent = purpose + '。'
  element.append(line)
}

interface LabelHint {
  element: HTMLElement
  label: DOMRect
  below: boolean
  width: number
  height: number
}

function fits(rect: DOMRect, area: DOMRect, obstacles: DOMRect[]) {
  return (
    rect.top >= area.top + 4 && rect.bottom <= area.bottom - 4 &&
    rect.left >= area.left + 4 && rect.right <= area.right - 4 &&
    !obstacles.some(
      (r) =>
        rect.left < r.right + 5 && rect.right > r.left - 5 &&
        rect.top < r.bottom + 4 && rect.bottom > r.top - 4,
    )
  )
}

// Beside a toolbar, none of the four centred positions may be free. Slide
// along the edges of the blocking controls to find the nearest open space.
function positionHint(hint: LabelHint, area: DOMRect, controls: DOMRect[], occupied: DOMRect[]) {
  const { label, width, height } = hint
  const gap = 6
  const x = label.left + (label.width - width) / 2
  const y = hint.below ? label.bottom + gap : label.top - height - gap
  const fixed = [label, ...controls]
  const right = area.right - width - gap
  const bottom = area.bottom - height - gap
  const xs = [x, area.left + gap, right]
  const ys = [label.top + (label.height - height) / 2, area.top + gap, bottom]
  for (const r of fixed) {
    xs.push(r.left - width - gap, r.right + gap)
    ys.push(r.top - height - gap, r.bottom + gap)
  }
  const box = new DOMRect(0, 0, width, height)
  let hintX = Math.max(area.left + gap, Math.min(x, right))
  let hintY = Math.max(area.top + gap, Math.min(y, bottom))
  let best = Infinity
  for (const top of ys) {
    for (const left of xs) {
      box.x = left
      box.y = top
      if (!fits(box, area, fixed)) continue
      // Prefer clear names, but don't send a description across the stage
      // just to avoid temporarily covering another label.
      const cost = Math.hypot(left - x, top - y) + (fits(box, area, occupied) ? 0 : height)
      if (cost >= best) continue
      best = cost
      hintX = left
      hintY = top
    }
  }
  // Absolute offsets start just inside the label's 1px border.
  hint.element.style.left = hintX - label.left - 1 + 'px'
  hint.element.style.top = hintY - label.top - 1 + 'px'
}

export function startViewer(host: HTMLElement, canvas: HTMLCanvasElement, status: HTMLElement) {
  const scene = new Scene()
  const camera = new PerspectiveCamera(32, 1, 0.0001, 60)
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true })
  const outline = selectionOutline(renderer, scene, camera)
  renderer.localClippingEnabled = true
  const labels = document.createElement('div')
  labels.className = 'labels'
  const contacts = host.querySelectorAll<HTMLElement>('.contact')
  const contact = new Vector3()
  const tip = document.createElement('div')
  tip.className = 'hover'
  tip.hidden = true
  host.append(canvas, labels, tip)
  const controls = new OrbitControls(camera, canvas)
  // Names the lifted part and offers the next level beside it.
  // It is placed in screen space each frame so it never orbits out of view.
  const chip = document.createElement('div')
  chip.className = 'pop'
  chip.hidden = true
  labels.append(chip)
  let chipBox: Box3 | undefined
  let chipSize: { w: number; h: number } | undefined
  let chipSide: 'above' | 'below' | 'inside' = 'above'
  const corner = new Vector3()
  const stage = host.parentElement!
  const overlays = [
    ...stage.querySelectorAll<HTMLElement>('.view-title, .tools, .zoom, .dock, #mechanism'),
  ]
  controls.minDistance = 0.018
  controls.maxDistance = 12
  controls.zoomSpeed = 0.74
  light(renderer, scene)
  const raycaster = new Raycaster()
  const models = new Map<string, Promise<Model>>()
  let anchors = new Map<string, { element: HTMLButtonElement; position: Vector3; below: boolean }>()
  let model: Model | undefined
  let current = ''
  let opening = true
  // The WebGL context is gone until the browser gives it back.
  let lost = false
  let hover = ''
  let hoveredCog: number | undefined
  let requested = 0
  let last = 0
  let flight: gsap.core.Tween | undefined
  const poster = host.querySelector('img')!
  const progress = modelProgress(status)
  const library = document.getElementById('library')!
  function invalidate() {
    if (!requested && library.hidden && !document.hidden && !lost)
      requested = requestAnimationFrame(draw)
  }
  // The reference pages hide the drawing without resizing it. Restart a
  // playing mechanism from its last sample when the drawing is visible again.
  function resume() {
    last = 0
    invalidate()
  }
  new MutationObserver(resume).observe(library, { attributeFilter: ['hidden'] })
  document.addEventListener('visibilitychange', resume)
  function draw(now: number) {
    requested = 0
    if (!model || lost || !library.hidden || document.hidden) return
    if (state.clip) {
      const elapsed = last ? Math.min(0.08, (now - last) / 1000) : 0
      if (state.hubDetail) {
        if (sampleHub(model.mixer, elapsed)) {
          if (state.clip === 'mech_coast') notify('hub-phase')
          else invalidate()
        }
      } else {
        model.mixer.update(elapsed)
        invalidate()
      }
    }
    last = now
    camera.near = Math.max(0.00008, camera.position.distanceTo(controls.target) * 0.012)
    camera.updateProjectionMatrix()
    if (!state.selected && !state.amount) {
      camera.updateMatrixWorld()
      const level = (622 - build.diameter) / 2000 + (28 - build.tireWidth) / 1000
      contacts.forEach((mark, i) => {
        contact.set(i ? 0.589 : -0.404, level, 0).project(camera)
        mark.style.left = (contact.x + 1) * 50 + '%'
        mark.style.top = (1 - contact.y) * 50 + '%'
      })
    }
    renderer.render(scene, camera)
    if (model.outline.color) outline(model.outline.color, model.outline.width)
    layoutLabels()
  }

  // Opening a description while the camera is still needs only a DOM layout.
  labels.addEventListener('focusin', layoutLabels)
  function layoutLabels() {
    if (!chipBox && !anchors.size) return
    const area = host.getBoundingClientRect()
    const obstacles = overlays.map((el) => el.getBoundingClientRect()).filter((r) => r.width && r.height)
    if (chipBox) obstacles.push(positionChip(area, obstacles))
    if (!anchors.size) return

    // Anchors are already in world space. Project only these points instead
    // of traversing the GLB a second time, and finish all layout reads first.
    const measured = Array.from(anchors.values(), (anchor) => {
      const tag = anchor.element
      const hint = tag.matches('.pointed, :focus-visible') ? tag.querySelector('small') : null
      return {
        anchor,
        width: tag.offsetWidth,
        height: tag.offsetHeight,
        hint: hint && { element: hint, width: hint.offsetWidth, height: hint.offsetHeight },
      }
    })
    const occupied = [...obstacles]
    const hints: LabelHint[] = []
    for (const { anchor, width, height, hint } of measured) {
      const tag = anchor.element
      const point = corner.copy(anchor.position).project(camera)
      const x = Math.round((point.x + 1) * area.width / 2)
      const y = Math.round((1 - point.y) * area.height / 2)
      if (Math.abs(point.z) > 1 || x < 0 || x > area.width || y < 0 || y > area.height) {
        tag.style.visibility = 'hidden'
        continue
      }
      // Shift just the title near an edge. The leader stays on its part.
      const left = Math.max(6, Math.min(x - width / 2, area.width - 6 - width))
      let below = anchor.below
      const rect = new DOMRect(area.left + left, area.top + y + (below ? 24 : -24 - height), width, height)
      if (!fits(rect, area, occupied)) {
        below = !below
        rect.y = area.top + y + (below ? 24 : -24 - height)
        if (!fits(rect, area, occupied)) {
          tag.style.visibility = 'hidden'
          continue
        }
      }
      occupied.push(rect)
      tag.style.visibility = ''
      tag.classList.toggle('below', below)
      tag.style.transform = `translate(${left}px, ${rect.top - area.top}px)`
      tag.style.setProperty('--pin', x - left + 'px')
      if (hint) hints.push({ ...hint, label: rect, below })
    }
    for (const hint of hints) positionHint(hint, area, obstacles, occupied)
  }
  controls.addEventListener('change', invalidate)
  controls.addEventListener('start', () => flight?.kill())
  // A lost context draws nothing, often on a phone short of memory. three.js
  // asks for it back; until then the still stands in for the drawing.
  canvas.addEventListener('webglcontextlost', () => {
    lost = true
    canvas.style.visibility = labels.style.visibility = 'hidden'
    tip.hidden = true
    poster.src = previewUrl(state.preview)
    poster.hidden = false
    status.textContent = '3D 视图暂时中断，先显示渲染预览。如未自动恢复，请刷新页面。'
    status.hidden = false
  })
  canvas.addEventListener('webglcontextrestored', () => {
    lost = false
    canvas.style.visibility = labels.style.visibility = ''
    // A scene still downloading keeps its own still and progress.
    if (model) poster.hidden = status.hidden = true
    invalidate()
  })
  // Trackpad two-finger swipes orbit the model; pinch (ctrlKey) and mouse
  // wheels still zoom through OrbitControls. The host listens in capture so
  // the canvas never sees a swipe it would otherwise treat as zoom.
  const orbit = new Spherical()
  const offset = new Vector3()
  let swipeUntil = 0
  host.addEventListener(
    'wheel',
    (event) => {
      if (event.target !== canvas || event.ctrlKey || event.deltaMode !== 0) return
      const legacy = (event as WheelEvent & { wheelDeltaY?: number }).wheelDeltaY
      const swipe =
        event.timeStamp < swipeUntil ||
        event.deltaX !== 0 ||
        !Number.isInteger(event.deltaY) ||
        (legacy !== undefined && legacy === -3 * event.deltaY)
      if (!swipe) return
      // Momentum and axis-locked frames keep the gesture's classification.
      swipeUntil = event.timeStamp + 160
      event.preventDefault()
      event.stopPropagation()
      flight?.kill()
      const k = (2 * Math.PI * controls.rotateSpeed) / canvas.clientHeight
      offset.copy(camera.position).sub(controls.target)
      orbit.setFromVector3(offset)
      orbit.theta += event.deltaX * k
      orbit.phi = Math.min(
        Math.max(orbit.phi + event.deltaY * k, Math.max(controls.minPolarAngle, 0.0001)),
        Math.min(controls.maxPolarAngle, Math.PI - 0.0001),
      )
      offset.setFromSpherical(orbit)
      camera.position.copy(controls.target).add(offset)
      controls.update()
    },
    { capture: true, passive: false },
  )
  function frame(animate = true, preserve = false) {
    if (!model) return
    flight?.kill()
    const detail = state.detail
    const selected = state.selected
    let id = selected?.id
    if (detail === selected || state.clip) id = undefined
    let bounds = model.bounds(id)
    if (bounds.isEmpty()) bounds = model.bounds()
    let aim = bounds.getCenter(new Vector3())
    let direction = new Vector3(0.26, 0.14, 1)
    // For axial assemblies, look across the spacing instead of down the shaft.
    const views: Record<string, number[]> = {
      'hub-pawl': [-0.86, 0.23, 1],
      'hub-onyx': [-0.97, 0.26, 1],
      'hub-enve': [0.69, 0.28, 1],
      'crankset-bb': [1, 0.3, 0.66],
      chain: [0.78, 0.75, 0.68],
      caliper: [1, 0.42, 0.53],
      'cable-caliper': [0.78, 0.48, -1],
      cassette: [0.88, 0.24, 0.5],
      'rim-brake': [1, 0.34, 0.58],
      'brake-cable': [0.23, 0.39, 1],
      'quick-release': [1, 0.5, 0.36],
      'front-derailleur': [0.52, 0.2, 1],
      'rear-derailleur': [0.73, 0.21, 1],
      'rim-section': [1, 0.41, 0.44],
      valves: [0.22, 0.38, 1],
      'pedal-cleat': [0.45, 0.66, 1],
      // The outboard face, where the rivet heads and lockring sit.
      rotor: [0.42, 0.3, -1],
    }
    if (detail) direction.fromArray(views[detail.detail!] ?? [0.44, 0.34, 1])
    if (state.clip === 'mech_rim_brake') direction.set(1, 0.14, 0.19)
    if (state.clip === 'mech_brake') direction.set(1, 0.2, 0.22)
    if (state.clip === 'mech_cable_disc') direction.set(1, 0.22, -0.32)
    if (id) {
      const mark = model.root.getObjectByName('CAM_' + id)
      if (mark) {
        const target = new Vector3().fromArray(mark.userData.target)
        direction = mark.position.clone().sub(target)
        // Use the selected end's own geometry. The bounding box of both
        // calipers would center the camera in the gap between the wheels.
        if (state.brakeView || (id === 'rim' && !detail)) {
          const end = model.root.getObjectByName('MESH_' + id + '-' + state.wheel)!
          bounds.setFromObject(end)
          if (state.brakeView) {
            if (id !== 'rim-brake' && state.wheel === 'front')
              bounds.expandByObject(model.root.getObjectByName('MESH_' + id + '-front-adapter')!)
            bounds.expandByScalar(0.018)
            if (id === 'rim-brake' && state.wheel === 'rear' && build.frameset.rimMount === 'under')
              direction.set(-0.24, -1, -0.56)
            else if (id === 'rim-brake') direction.set(state.wheel === 'front' ? 1 : -1, 0.25, -0.6)
            else direction.set(state.wheel === 'front' ? -0.36 : 0.27, 0.32, -1)
          }
          aim = bounds.getCenter(new Vector3())
        }
        // Bilateral parts and twin wheels can be viewed individually.
        const size = bounds.getSize(new Vector3())
        if (
          selected?.level === 2 &&
          !detail &&
          !['rim', 'hose', 'shift-cable', 'brake-cable', 'disc-cable', 'di2-axs'].includes(id) &&
          !state.brakeView &&
          (size.x > 0.92 || size.z > 0.31)
        ) {
          const radius = ['tire', 'rim', 'spokes'].includes(id) ? 0.375 : 0.132
          aim = model.nodes.get(id)!.getWorldPosition(new Vector3())
          bounds = new Box3().setFromCenterAndSize(
            aim,
            new Vector3(2 * radius, 2 * radius, 2 * radius),
          )
        }
      }
      if (state.category && selected === state.category) direction.set(0.43, 0.22, 1)
    }
    if (id === 'shoe') direction.set(0.42, 0.55, 1)
    if (id === 'seatpost' && build.frameset.isp) {
      // Include the fixed mast below the removable topper.
      bounds.expandByPoint(new Vector3(-0.14, 0.72, 0))
      aim = bounds.getCenter(new Vector3())
    }
    if (id === 'power-pedal' || (id === 'power-meter' && build.meter === 'pedal')) {
      bounds.setFromObject(model.root.getObjectByName('MESH_meter-pedal-right')!)
      aim = bounds.getCenter(new Vector3())
      direction.set(0.83, 0.54, 1)
      bounds.expandByScalar(0.041)
    } else if (id === 'power-meter') {
      bounds.expandByScalar(0.024)
      direction.set(0.34, 0.25, 1)
    }
    if (state.hubOverview) {
      const front = state.wheel === 'front'
      const center = model.nodes.get(front ? 'spokes' : 'rim')!.userData.origin_mm
      // The shared hub carrier moves along the axle in L2. Follow its travel
      // but frame only the front or rear assembly, including the end caps.
      aim = model.nodes.get('hub')!.getWorldPosition(new Vector3())
      aim.x = center[0] * 0.001
      bounds = new Box3().setFromCenterAndSize(aim, new Vector3(0.062, 0.062, front ? 0.1 : 0.142))
      direction.set(1, 0.45, front ? -0.62 : 0.69)
    }
    if (state.hubDetail && state.clip) {
      if (detail?.id === 'hub-pawl' || detail?.id === 'hub-onyx') {
        direction.set(-1, 0.12, 0.14)
        aim.set(0, 0, 0)
        bounds = new Box3().setFromCenterAndSize(aim, new Vector3(0.019, 0.059, 0.059))
      } else if (state.clip === 'mech_coast' && !state.hub.covered) {
        aim.set(detail?.id === 'hub' ? 0.026 : 0.022, 0, 0)
        bounds = new Box3().setFromCenterAndSize(aim, new Vector3(0.038, 0.046, 0.047))
        direction.set(0.09, 0.18, 1)
      } else {
        aim.set(detail?.id === 'hub-enve' ? 0.024 : 0.001, 0, 0)
        direction.set(0.24, 0.52, 1)
      }
    }
    if (state.cog !== undefined) direction.set(0.32, 0.22, 1)
    if (preserve) direction = camera.position.clone().sub(controls.target)
    direction.normalize()
    const right = new Vector3().crossVectors(camera.up, direction).normalize()
    const up = new Vector3().crossVectors(direction, right)
    const ext = bounds.getSize(new Vector3()).multiplyScalar(0.5)
    const aspect =
      state.hubDetail || state.hubOverview ? host.clientWidth / host.clientHeight : camera.aspect
    const projected = (v: Vector3) =>
      Math.abs(v.x) * ext.x + Math.abs(v.y) * ext.y + Math.abs(v.z) * ext.z
    const distance =
      (Math.max(projected(right) / aspect, projected(up)) /
        Math.tan((camera.fov * Math.PI) / 360)) *
        (selected ? 1.17 : 1.055) +
      projected(direction) * 0.49
    const to = aim.clone().addScaledVector(direction, Math.max(0.025, distance))
    const origin = camera.position.clone()
    const start = controls.target.clone()
    const progress = { t: 0 }
    const update = () => {
      camera.position.lerpVectors(origin, to, progress.t)
      controls.target.lerpVectors(start, aim, progress.t)
      controls.update()
      invalidate()
    }
    if (!animate || reduced.matches) {
      progress.t = 1
      update()
      return
    }
    flight = gsap.to(progress, { t: 1, duration: 0.72, ease: 'power3.inOut', onUpdate: update })
  }

  // The parts a newcomer meets first, named on the whole bike when the
  // labels are switched from the six systems to parts.
  function coreParts() {
    const bar = build.cockpit.type === 'integrated' ? ['integrated-cockpit'] : ['handlebar', 'stem']
    return ['saddle', 'seatpost', 'frame', 'fork', ...bar, 'shifter', calipers[build.brake],
      'front-derailleur', 'crankset', 'chain', 'cassette', 'rear-derailleur', 'pedals', 'rim', 'tire', 'hub']
      .map((id) => catalog.get(id))
      .filter((part): part is Part => Boolean(part))
  }
  // One of a pair, so a leader meets the part instead of the gap between two.
  const single: Record<string, string> = {
    wheelset: 'MESH_tire-front',
    hub: 'MESH_hub-front',
    pedals: 'MESH_pedal-body',
    caliper: 'MESH_caliper-front',
    'cable-caliper': 'MESH_cable-caliper-front',
    'rim-brake': 'MESH_rim-brake-front',
  }
  // Labels of a lifted group ride up with it; this is how far they already have.
  let labelLift = 0
  let liftedLabels = false

  function labelItems(assembled: boolean) {
    if (!state.labels || state.clip) return []
    // A lifted group names its parts, but a single part stays bare until opened.
    if (state.detail?.id === 'tube-valve' && state.selected !== state.detail) return []
    if (assembled && state.selected && (state.detail || state.selected !== state.category))
      return []
    if (state.detail) return state.detail.children ?? []
    if (state.category) return visibleChildren(state.category) ?? []
    return state.partLabels ? coreParts() : categories
  }

  function annotate() {
    if (!model) {
      for (const anchor of anchors.values()) anchor.element.remove()
      anchors.clear()
      return
    }
    const assembled = state.amount < 0.14
    const items = labelItems(assembled)
    const partsLayer = state.partLabels && !state.selected
    liftedLabels = assembled && Boolean(state.selected) && state.selected === state.category
    labelLift = lift.t
    // Reuse buttons (and keyboard focus), but give collision priority to
    // the current catalogue order, independent of which group was open.
    const previous = anchors
    anchors = new Map()
    for (const [index, item] of items.entries()) {
      // On the bike, a kind of part kept only for comparison is not named.
      if (!state.detail && item !== state.selected && item.level > 1 && !onBike(item.id)) continue
      // The chip above the lifted part already names it.
      if (item === state.selected && explodable()) continue
      const pedalMeter = item.id === 'power-meter' && build.meter === 'pedal'
      // Track the derailleur throughout the explosion so the groupset label
      // never jumps across the cranks or obscures the pedal.
      const meshName = pedalMeter ? 'MESH_meter-pedal-right' : single[item.id]
      const one = !state.detail && meshName && model.root.getObjectByName(meshName)
      const box = one && one.visible
        ? new Box3().setFromObject(one)
        : model.bounds(item.id === 'groupset' ? 'rear-derailleur' : item.id)
      if (box.isEmpty()) continue
      let anchor = previous.get(item.id)
      if (!anchor) {
        const tag = document.createElement('button')
        tag.className = 'label'
        tag.dataset.id = item.id
        tag.style.setProperty('--part', color(item.id))
        // Firefox may dispatch pointerover before :hover affects layout.
        // Reveal first so even a stationary camera measures the real bubble.
        tag.onpointerenter = (event) => {
          if (event.pointerType === 'touch') return
          tag.classList.add('pointed')
          layoutLabels()
        }
        tag.onpointerleave = () => tag.classList.remove('pointed')
        anchor = { element: tag, position: new Vector3(), below: false }
      }
      previous.delete(item.id)
      anchors.set(item.id, anchor)
      const name = partName(item)
      if (anchor.element.firstElementChild?.textContent !== name)
        describe(anchor.element, name, item.summary)
      anchor.below = (state.hubDetail && index % 2 === 1) ||
        (items === categories && (item.id === 'pedals' || item.id === 'groupset'))
      box.getCenter(anchor.position)
      // Keep the threads and the sealing interfaces visible below the labels.
      if (state.detail?.id === 'tube-valve') anchor.position.y = box.max.y
      // The labels for paired bearings otherwise land in empty space inside the shell.
      if (item.id === 'shimano-balls') {
        model.root.getObjectByName('Retainer_13')!.getWorldPosition(anchor.position)
      }
      // A pair of wheels has an empty midpoint. Attach leaders to the
      // appropriate tyre, rim or hub instead of the space between axles.
      if ((state.category?.id === 'wheelset' || (partsLayer && ['rim', 'tire'].includes(item.id))) && !state.detail) {
        model.nodes.get(item.id)!.getWorldPosition(anchor.position)
        if (item.id === 'hub' && state.hubOverview && state.wheel === 'front') {
          anchor.position.x = model.nodes.get('spokes')!.userData.origin_mm[0] * 0.001
        }
        if (item.id === 'rim') anchor.position.y += (build.diameter - build.rear) / 2000
        if (item.id === 'tire') anchor.position.x -= (build.diameter + build.tireWidth) / 2000
        if (item.id === 'spokes') anchor.position.x += 0.146
      }
      // Point at the upper outer arc of the moving front tyre.
      if (item.id === 'wheelset') {
        anchor.position.x += (box.max.x - anchor.position.x) * Math.SQRT1_2
        anchor.position.y += (box.max.y - anchor.position.y) * Math.SQRT1_2
      }
      if (item.id === 'frameset') anchor.position.y = box.max.y - 0.19
      if (item.id === 'cockpit') anchor.position.y = box.max.y - 0.02
    }
    for (const anchor of previous.values()) anchor.element.remove()
    // Match Tab order to placement priority. Leave already ordered buttons
    // in place so scrubbing doesn't detach a focused label.
    let preceding: Element = chip
    for (const { element } of anchors.values()) {
      if (preceding.nextElementSibling !== element) preceding.after(element)
      preceding = element
    }
  }

  // Bounds of the selection, limited to the wheel it was picked on.
  function selectionBounds(id: string) {
    const end =
      sidedParts.includes(id) && model!.root.getObjectByName('MESH_' + id + '-' + state.wheel)
    return end ? new Box3().setFromObject(end) : model!.bounds(id)
  }

  function placeChip() {
    const box = selectionBounds(state.selected!.id)
    chipBox = box.isEmpty() ? undefined : box
    return Boolean(chipBox)
  }

  // Sit above the part's on-screen footprint, else below it, else inside its
  // top edge; always clamped into the drawing and clear of the overlays, so
  // the chip stays reachable however far the view turns or zooms.
  function positionChip(frame: DOMRect, obstacles: DOMRect[]) {
    const w = frame.width
    const h = frame.height
    const pad = 12
    const gap = 10
    chipSize ??= { w: chip.offsetWidth, h: chip.offsetHeight }
    const { w: cw, h: ch } = chipSize
    let left = Infinity
    let right = -Infinity
    let top = Infinity
    let bottom = -Infinity
    const { min, max } = chipBox!
    for (let i = 0; i < 8; i++) {
      corner.set(i & 1 ? max.x : min.x, i & 2 ? max.y : min.y, i & 4 ? max.z : min.z)
      corner.project(camera)
      // A corner behind the camera means the part surrounds the view.
      if (corner.z > 1) {
        left = top = 0
        right = w
        bottom = h
        break
      }
      const x = ((corner.x + 1) * w) / 2
      const y = ((1 - corner.y) * h) / 2
      left = Math.min(left, x)
      right = Math.max(right, x)
      top = Math.min(top, y)
      bottom = Math.max(bottom, y)
    }
    const clamp = (v: number, lo: number, hi: number) => Math.min(Math.max(v, lo), Math.max(lo, hi))
    const minX = pad
    const maxX = w - pad - cw
    const minY = pad
    const maxY = h - pad - ch
    // Centre over the part's visible span; off-screen parts pull it to the nearest edge.
    let x = clamp((Math.max(left, 0) + Math.min(right, w)) / 2 - cw / 2, minX, maxX)
    const visibleTop = Math.max(top, 0)
    const visibleBottom = Math.min(bottom, h)
    const above = visibleTop - gap - ch
    const below = visibleBottom + gap
    const fitsAbove = above >= minY && above <= maxY
    const fitsBelow = below >= minY && below <= maxY
    let y: number
    // Keep the side it already took while both fit, so orbiting doesn't flicker.
    if (fitsAbove && !(chipSide === 'below' && fitsBelow)) {
      y = above
      chipSide = 'above'
    } else if (fitsBelow) {
      y = below
      chipSide = 'below'
    } else {
      y = clamp(visibleTop + gap, minY, maxY)
      chipSide = 'inside'
    }
    // Step clear of the title, toolbars and the explode dock.
    for (const r of obstacles) {
      const oLeft = r.left - frame.left - 6
      const oRight = r.right - frame.left + 6
      const oTop = r.top - frame.top - 6
      const oBottom = r.bottom - frame.top + 6
      if (x >= oRight || x + cw <= oLeft || y >= oBottom || y + ch <= oTop) continue
      if (oTop + oBottom < h) y = oBottom
      else y = oTop - ch
      // A part wedged between overlays can still fall back to a side shift.
      if (y < minY || y > maxY) {
        y = clamp(y, minY, maxY)
        x = oLeft + oRight < w ? clamp(oRight, minX, maxX) : clamp(oLeft - cw, minX, maxX)
      }
    }
    x = Math.round(x)
    y = Math.round(y)
    chip.style.transform = `translate(${x}px, ${y}px)`
    return new DOMRect(frame.left + x, frame.top + y, cw, ch)
  }

  function mark() {
    chipBox = undefined
    chip.hidden = true
    const part = state.selected
    if (!model || !part || !explodable() || !placeChip()) return
    const front = state.hubOverview && state.wheel === 'front'
    // Only rear hubs have a mechanism scene; the panel button says the same.
    const action = state.hubOverview && (front || (comparisonHub() && !build.wheelset.track)) ? '对照后花鼓' : '拆开'
    chip.innerHTML = `<b>${front ? '前花鼓' : partName(part)}</b><button data-explode>${icon('layers', 14)}${action}</button>`
    chip.hidden = false
    chipSize = undefined
    prefetch()
  }

  // What stands lifted out of the bike: the selected part, or its whole group
  // once the group is open. Mounted views and detail scenes lift nothing.
  function liftTarget() {
    const part = state.selected
    if (!part || state.detail || state.clip || state.hubOverview || state.brakeView || state.brakePreview)
      return ''
    return part.level === 1 || state.exploded ? state.category!.id : part.id
  }
  const lift = { id: '', t: 0, offset: new Vector3() }
  let rising: gsap.core.Tween | undefined
  function liftNode(id: string) {
    if (sidedParts.includes(id))
      return model!.root.getObjectByName('MESH_' + id + '-' + state.wheel) ?? model!.nodes.get(id)
    return model!.nodes.get(id)
  }
  function applyLift() {
    if (!model) return
    const node = lift.id ? liftNode(lift.id) : undefined
    model.setLift(node, lift.offset.clone().multiplyScalar(lift.t))
  }
  function raise() {
    applyLift()
    model!.pose()
    if (chipBox) placeChip()
    if (liftedLabels) {
      const step = lift.offset.clone().multiplyScalar(lift.t - labelLift)
      for (const anchor of anchors.values()) anchor.position.add(step)
      labelLift = lift.t
    }
    invalidate()
  }
  function updateLift() {
    const id = liftTarget()
    if (id === lift.id) return
    rising?.kill()
    if (!id) {
      // Settle back into the bike, then let go of the part.
      const settled = () => {
        lift.id = ''
        lift.t = 0
        applyLift()
      }
      if (reduced.matches || !lift.t) settled()
      else
        rising = gsap.to(lift, {
          t: 0,
          duration: 0.3,
          ease: 'power2.out',
          onUpdate: raise,
          onComplete: () => {
            settled()
            raise()
          },
        })
      return
    }
    lift.id = id
    lift.t = 0
    const node = liftNode(id)
    if (!node) return
    // Up the screen and a little toward the viewer, scaled to the part.
    const box = new Box3().setFromObject(node)
    const size = box.getSize(new Vector3()).length()
    const toward = camera.position.clone().sub(box.getCenter(new Vector3())).normalize()
    lift.offset
      .set(0, 1, 0)
      .applyQuaternion(camera.quaternion)
      .multiplyScalar(0.85)
      .addScaledVector(toward, 0.35)
      .normalize()
      .multiplyScalar(Math.min(0.045, Math.max(0.01, size * 0.06)))
    if (reduced.matches) lift.t = 1
    else rising = gsap.to(lift, { t: 1, duration: 0.55, ease: 'back.out(2.2)', onUpdate: raise })
    applyLift()
  }
  // A new scene starts with nothing lifted; the old model keeps its own offset.
  function dropLift() {
    rising?.kill()
    lift.id = ''
    lift.t = 0
  }

  let wasClosed = true
  let wasExploded = false
  function sync(mode: 'animate' | 'still' | 'preserve' | 'scrub') {
    if (!model) return
    // Materials and the lift target only change at the start of separation
    // (internal cables appear) and when the other groups disappear.
    const sameAppearance =
      mode === 'scrub' && wasClosed === !state.amount && wasExploded === state.exploded
    wasClosed = !state.amount
    wasExploded = state.exploded
    if (!sameAppearance) {
      host.classList.toggle('assembled', !state.selected && !state.amount)
      updateLift()
    }
    model.pose()
    if (!sameAppearance) {
      model.highlight()
      mark()
    } else if (chipBox) placeChip()
    annotate()
    frame(mode === 'animate', mode === 'preserve' || mode === 'scrub')
    reveal()
  }
  let installed = defaults
  let revision = 0
  const variants = ['shifter', 'front-derailleur', 'rear-derailleur', 'crankset-bb', 'cassette']
  function modelName(detail?: string) {
    if (!detail) return 'bike'
    if (detail === 'rim-brake' || detail === 'quick-release') {
      const file = detail === 'rim-brake' ? rimCaliper(state.wheel).file : quickReleaseFile()
      if (file !== detail) return 'variants/' + file
    }
    if (detail === 'pedal-cleat' && state.pedalSystem === 'speedplay')
      return 'variants/speedplay-pedal-cleat'
    if (variants.includes(detail) && build.groupset !== defaults.groupset)
      return 'variants/' + build.groupset.id + '-' + detail
    return 'detail/' + detail
  }
  const ready = new Set<string>()
  function fetchModel(name: string) {
    let pending = models.get(name)
    if (!pending) {
      const request = loadModel(name, (pct) => {
        if (current === name && !lost) progress(pct)
      })
      pending = request
      models.set(name, request)
      // A failed download is retried by the next request.
      request.then(
        () => ready.add(name),
        () => {
          if (models.get(name) === request) models.delete(name)
        },
      )
    }
    return pending
  }
  // The detail scene downloads while its part is lifted out, before it is opened.
  function prefetch() {
    const part = state.selected
    if (!part || state.detail || !explodable()) return
    let detail = part.detail
    if (part.id === 'hub')
      detail = build.wheelset.track ? 'quick-release' : catalog.get(installedHub().owner)?.detail
    if (detail) void fetchModel(modelName(detail))
  }
  // Moving between the bike and a detail scene: close in on the part when
  // opening it, pull back when leaving, while the drawing fades out.
  function depart(deeper: boolean) {
    flight?.kill()
    const from = camera.position.clone()
    const to = from.clone().lerp(controls.target, deeper ? 0.35 : -0.3)
    const progress = { t: 0 }
    return new Promise<void>((done) => {
      flight = gsap.to(progress, {
        t: 1,
        duration: 0.26,
        ease: 'power2.in',
        onUpdate: () => {
          camera.position.lerpVectors(from, to, progress.t)
          canvas.style.opacity = String(1 - progress.t)
          invalidate()
        },
        onComplete: done,
        onInterrupt: done,
      })
    })
  }
  async function load(changing = false) {
    const token = ++revision
    const name = modelName(state.detail?.detail)
    if (current === name && model) {
      if (!changing && installed === build) {
        status.hidden = true
        sync('animate')
        return
      }
      status.hidden = false
      status.textContent = '正在装配…'
      try {
        await model.configure()
        if (token !== revision) return
        installed = build
        void model.accelerate()
        status.hidden = true
        if (changing && !state.selected) {
          // Keep the user's exact inspection angle and zoom when changing parts.
          model.pose()
          model.highlight()
          annotate()
          invalidate()
        } else sync(changing ? 'preserve' : 'animate')
      } catch {
        if (token !== revision) return
        saveBuild(installed)
        notify('restore')
        status.textContent = '选件未能载入，已保留原搭配。可重新选择。'
        status.hidden = false
      }
      return
    }
    flight?.kill()
    current = name
    // The previous scene stays drawn, but no longer answers clicks, while it fades.
    const leaving = model
    const deeper = Boolean(state.detail)
    model = undefined
    dropLift()
    annotate()
    mark()
    const pending = fetchModel(name)
    host.classList.toggle('detail', deeper)
    const downloading = !ready.has(name)
    if (downloading) {
      status.hidden = false
      status.textContent = '载入模型…'
    }
    if (leaving) {
      if (!reduced.matches) await depart(deeper)
      scene.remove(leaving.root)
    }
    if (token !== revision) return
    // A still stands in only while a download is still running.
    if (downloading && !ready.has(name)) {
      poster.src = previewUrl(state.preview)
      poster.hidden = false
    }
    try {
      const loaded = await pending
      if (token !== revision) return
      if (downloading) status.textContent = '正在装配…'
      let notice = ''
      try {
        await loaded.configure()
      } catch (error) {
        if (token !== revision) return
        if (name !== 'bike' || build === installed) throw error
        // An option failed to download, perhaps only for now. Show the last
        // fitted bike (the default one on a first visit) but leave the saved
        // choice alone, so the next visit tries it again.
        setBuild(installed)
        notify('restore')
        await loaded.configure()
        notice = `选件未能载入，暂时显示${installed === defaults ? '默认' : '上一套'}搭配，保存的选择不变。刷新页面可重试。`
      }
      if (token !== revision) return
      if (name === 'bike') installed = build
      model = loaded
      // Coming back to a cached model: forget the part it last had lifted.
      loaded.setLift(undefined, new Vector3())
      scene.add(loaded.root)
      sync('still')
      void loaded.accelerate()
      if (leaving && !deeper && !reduced.matches) {
        // Back on the bike, settle out from close to the part it came from.
        const end = camera.position.clone()
        const from = end.clone().lerp(controls.target, 0.3)
        const progress = { t: 0 }
        flight = gsap.to(progress, {
          t: 1,
          duration: 0.5,
          ease: 'power2.out',
          onUpdate: () => {
            camera.position.lerpVectors(from, end, progress.t)
            invalidate()
          },
        })
      }
      if (opening && !state.selected && !state.amount && !reduced.matches) {
        const offset = camera.position.clone().sub(controls.target)
        const up = new Vector3(0, 1, 0)
        const pose = { yaw: 0.25 }
        flight = gsap.to(pose, {
          yaw: 0,
          duration: 3.8,
          ease: 'power2.out',
          onUpdate: () => {
            camera.position.copy(offset).applyAxisAngle(up, pose.yaw).add(controls.target)
            controls.update()
          },
        })
      }
      opening = false
      if (!lost) poster.hidden = status.hidden = true
      if (notice) {
        status.textContent = notice
        status.hidden = false
      }
      gsap.killTweensOf(canvas)
      if (reduced.matches) canvas.style.opacity = ''
      else gsap.fromTo(canvas, { opacity: 0 }, { opacity: 1, duration: 0.28 })
    } catch (error) {
      models.delete(name)
      if (token !== revision) return
      poster.src = previewUrl(state.preview)
      poster.hidden = false
      status.textContent = '模型加载失败，显示渲染预览。重新选择可重试。'
      console.error(error)
    }
  }
  subscribe((change) => {
    if (change === 'restore') return
    if (change === 'select' || change === 'build') {
      hover = ''
      hoveredCog = undefined
      tip.hidden = true
      void load(change === 'build')
      return
    }
    if (change === 'labels') {
      annotate()
      invalidate()
      return
    }
    if (change === 'hub-phase') {
      invalidate()
      return
    }
    if (change === 'variant' && state.hubDetail && state.clip) {
      model?.highlight(hover)
      invalidate()
      return
    }
    if (change === 'scrub') sync('scrub')
    else sync(change === 'mechanism' ? 'animate' : 'still')
  })
  new ResizeObserver(() => {
    const w = host.clientWidth,
      h = host.clientHeight
    if (!w || !h) return
    camera.aspect = w / h
    camera.updateProjectionMatrix()
    resizeRenderer(renderer, w, h)
    chipSize = undefined
    // Refit to the new size from the angle the visitor turned to: folding the
    // side panels or opening the phone's build sheet must not undo an orbit.
    if (!flight?.isActive()) frame(false, true)
    else invalidate()
  }).observe(host)

  type Wheel = 'front' | 'rear' | undefined
  const side = (name: string) => /-(front|rear)(?:-|$)/.exec(name)?.[1] as Wheel
  type Hit = { id: string; cog: number | undefined; wheel: Wheel }
  // A fingertip covers far more than a pixel, and tubes, cables and spokes are
  // thin on a phone. When the exact point misses, look in rings around it and
  // take the part most of the nearest ring lands on.
  function pick(e: PointerEvent): Hit {
    const exact = pickAt(e.clientX, e.clientY)
    if (exact.id || e.pointerType === 'mouse') return exact
    for (const radius of [9, 18]) {
      const hits: Hit[] = []
      for (let i = 0; i < 8; i++) {
        const angle = (i * Math.PI) / 4
        const hit = pickAt(e.clientX + radius * Math.cos(angle), e.clientY + radius * Math.sin(angle))
        if (hit.id) hits.push(hit)
      }
      if (!hits.length) continue
      const count = (hit: Hit) => hits.filter((other) => other.id === hit.id).length
      return hits.reduce((best, hit) => (count(hit) > count(best) ? hit : best))
    }
    return exact
  }
  function pickAt(x: number, y: number): Hit {
    if (!model) return { id: '', cog: undefined, wheel: undefined }
    const rect = canvas.getBoundingClientRect()
    const point = new Vector2(
      ((x - rect.left) / rect.width) * 2 - 1,
      1 - ((y - rect.top) / rect.height) * 2,
    )
    raycaster.setFromCamera(point, camera)
    const hits = raycaster.intersectObject(model.root)
    for (const hit of hits) {
      if (!(hit.object instanceof Mesh)) continue
      if (
        hit.object.material instanceof MeshStandardMaterial &&
        hit.object.material.clippingPlanes?.some((plane) => plane.distanceToPoint(hit.point) < 0)
      )
        continue
      let visible = true
      let id = ''
      let cog: number | undefined = hit.object.userData.sprocketIndex
      let toothFace = Boolean(hit.object.userData.hubToothFace)
      let wheel = side(hit.object.name)
      hit.object.traverseAncestors((p) => {
        cog ??= p.userData.sprocketIndex
        wheel ??= side(p.name)
        if (!p.visible) visible = false
        if (!id && p.userData.id) id = p.userData.id
        if (p.userData.hubToothFace) toothFace = true
      })
      if (!visible || !hit.object.visible || !id) continue
      // Clicking the shared axle while comparing another shell must not
      // switch back to the wheel preset or send a front hub to the rear.
      if (state.hubOverview && (id === 'hub' || id.startsWith('hub-')))
        return { id: state.selected!.id, cog, wheel }
      if (!state.detail && hubOwner(id)) id = 'hub'
      if (toothFace) return { id: 'hub-ratchet-teeth', cog, wheel }
      return { id: target(id), cog, wheel }
    }
    return { id: '', cog: undefined, wheel: undefined }
  }
  function highlight(id: string, cog?: number) {
    if (hover === id && hoveredCog === cog) return
    hoveredCog = cog
    hover = id
    tip.hidden = !id
    const part = catalog.get(id)
    if (cog !== undefined) describe(tip, build.groupset.cogs[cog] + 'T 齿片')
    else if (part)
      describe(
        tip,
        partName(part) + (part === state.selected && explodable() ? ' · 再点拆开' : ''),
        part.summary,
      )
    else tip.replaceChildren()
    canvas.style.cursor = id ? 'pointer' : 'grab'
    model?.highlight(id, cog)
    invalidate()
  }
  const down = new Vector2()
  // A pinch lifts two fingers; neither release is a tap.
  const pointers = new Set<number>()
  let pinch = false
  // In landscape the grid extends past the canvas beside the controls.
  // Share tap/drag and multi-touch detection, but never pick outside the canvas.
  stage.onpointerdown = (e) => {
    if (e.target !== canvas && e.target !== stage) return
    if (e.target === stage) stage.setPointerCapture(e.pointerId)
    if (!pointers.size) pinch = false
    pointers.add(e.pointerId)
    if (pointers.size > 1) pinch = true
    down.set(e.clientX, e.clientY)
    highlight('')
  }
  stage.onpointercancel = (e) => {
    pointers.delete(e.pointerId)
    pinch = true
  }
  // Click lifts a part out, the same part again opens it, empty space steps back.
  stage.onpointerup = (e) => {
    if (!pointers.delete(e.pointerId)) return
    // Between scenes there is nothing to pick, and empty space must not step back.
    if (!model || pinch || e.button || down.distanceTo(new Vector2(e.clientX, e.clientY)) > 5)
      return
    const hit = e.target === canvas ? pick(e) : undefined
    if (!hit?.id) {
      // An open sheet on a phone is the nearest thing to put away.
      if (sheetOpen() && getComputedStyle(document.getElementById('handle')!).display !== 'none')
        setSheet(false)
      else back()
      return
    }
    const same =
      hit.id === state.selected?.id &&
      hit.cog === state.cog &&
      (!sidedParts.includes(hit.id) || !hit.wheel || hit.wheel === state.wheel)
    if (same) explode()
    else select(hit.id, false, hit.cog, undefined, hit.wheel)
  }
  canvas.onpointermove = (e) => {
    if (e.buttons || e.pointerType === 'touch') return
    const hit = pick(e)
    highlight(hit.id, hit.cog)
    tip.style.left = Math.min(host.clientWidth - tip.offsetWidth - 6, e.offsetX + 14) + 'px'
    tip.style.top = Math.max(0, e.offsetY - tip.offsetHeight - 10) + 'px'
  }
  canvas.onpointerleave = () => highlight('')
  document.getElementById('reset')!.onclick = () => frame()
  document.getElementById('fit')!.onclick = () => frame(true, true)
  for (const id of ['plus', 'minus'])
    document.getElementById(id)!.onclick = () => {
      flight?.kill()
      camera.position.lerp(controls.target, id === 'plus' ? 0.2 : -0.25)
      controls.update()
    }
  void load()
}
