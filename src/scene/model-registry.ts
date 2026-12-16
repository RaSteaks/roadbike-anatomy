import { AnimationMixer, Box3, LoaderUtils, LoopOnce, Matrix3, Mesh, MeshStandardMaterial, Vector3 } from 'three'
import type { Object3D } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshBVH, acceleratedRaycast } from 'three-mesh-bvh'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { color, paths, props } from '../content/load'
import { state } from '../state/store'
import { assembly, build } from '../state/build'
import { downloadModel, modelUrl } from './download'
import { equipment } from './equipment'
import { hubCoastParts, hubHousings, hubSection } from './hub'
import { selectionLayer } from './outline'

interface Surface {
  mesh: Mesh
  part: string
  category: string
  carrier: string
  material: MeshStandardMaterial
  cog?: number
}

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
export async function loadModel(name: string, progress: (percent: number) => void) {
  const data = await downloadModel(name, progress)
  const file = await loader.parseAsync(data, LoaderUtils.extractUrlBase(modelUrl(name)))
  const root = file.scene
  // AnimationMixer resolves names through its root when sampling paused clips.
  root.animations = file.animations
  const mixer = new AnimationMixer(root)
  const actions = new Map(file.animations.map((clip) => [clip.name, mixer.clipAction(clip)]))
  const nodes = new Map<string, Object3D>()
  const surfaces: Surface[] = []
  const prepared = new WeakSet<Mesh>()
  function collect(obj: Object3D, owner: Object3D, cog?: number) {
    const index = obj.userData.sprocketIndex ?? cog
    const part = obj.userData.id ? obj : owner
    if (obj.userData.id) nodes.set(obj.userData.id, obj)
    if (obj instanceof Mesh && obj.material instanceof MeshStandardMaterial) {
      // glTF shares materials across parts. Separate highlight state per primitive.
      if (!prepared.has(obj)) {
        obj.material = obj.material.clone()
        prepared.add(obj)
      }
      const material = obj.material
      surfaces.push({
        mesh: obj,
        cog: index,
        part: part.userData.id,
        category: paths.get(part.userData.id)?.[0].id ?? '',
        // GLTFLoader wraps multi-material meshes in a group named after the GLB node.
        carrier: obj.parent?.name.startsWith('MESH_') ? obj.parent.name : obj.name,
        material,
      })
    }
    for (const child of obj.children) collect(child, part, index)
  }
  collect(root, root)
  const fit =
    name === 'bike' || name === 'detail/rim-section' ? equipment(loader, nodes) : undefined
  async function configure() {
    if (await fit?.()) {
      surfaces.length = 0
      collect(root, root)
    }
  }

  // A lifted part rides on top of whichever pose the clips give it. The offset
  // is undone before the mixer restores and samples, so it never accumulates.
  const lift = { node: undefined as Object3D | undefined, world: new Vector3() }
  const applied = new Vector3()
  let appliedTo: Object3D | undefined
  function setLift(node: Object3D | undefined, world: Vector3) {
    lift.node = node
    lift.world.copy(world)
  }

  function pose() {
    appliedTo?.position.sub(applied)
    appliedTo = undefined
    mixer.stopAllAction()
    if (state.clip) {
      const action = actions.get(state.clip)
      if (action) action.reset().play()
    } else {
      const action = actions.get(state.layer)
      if (action) {
        action.setLoop(LoopOnce, 1)
        action.clampWhenFinished = true
        action.play().paused = true
        action.time = state.amount * action.getClip().duration
      } else {
        // Custom GLB without a clip can still use the authoring displacement.
        for (const obj of nodes.values()) {
          const d = obj.userData
          obj.position.set(d.origin_mm[0], d.origin_mm[2], -d.origin_mm[1]).multiplyScalar(0.001)
          if (
            obj.parent === nodes.get(state.category?.id ?? '') ||
            state.detail ||
            (!state.category && d.level === 1)
          )
            obj.position.addScaledVector(
              new Vector3().fromArray(d.explode_dir),
              d.explode_dist * state.amount,
            )
        }
      }
    }
    mixer.update(0)
    const parent = lift.node?.parent
    if (parent && lift.world.lengthSq()) {
      parent.updateWorldMatrix(true, false)
      const toLocal = new Matrix3().setFromMatrix4(parent.matrixWorld).invert()
      applied.copy(lift.world).applyMatrix3(toLocal)
      lift.node!.position.add(applied)
      appliedTo = lift.node
    }
    root.updateMatrixWorld(true)
  }

  const outline = { color: '', width: 0 }
  function highlight(hover = '', hoveredCog?: number) {
    const focus = state.selected?.id ?? ''
    const isGroup = !state.detail && state.selected?.level === 1
    const mounted = (state.brakeView || state.hubOverview) && state.mounted && !state.amount
    const hubOverview = state.hubOverview
    const singleWheel = !state.detail && (state.brakeView || hubOverview || focus === 'rim')
    const mechanism = Boolean(state.clip)
    const hubView = mechanism && state.hubDetail && !state.hub.covered
    const coast = hubView && state.clip === 'mech_coast'
    const selected = nodes.has(focus) && (!mechanism || (hubView && focus === 'hub-ratchet-teeth'))
    const isolate = selected && !isGroup && !mounted && !mechanism
    // A group can include a whole wheel of closely spaced spokes.
    outline.width = isGroup ? 1 : 2
    outline.color = selected ? color(focus) : ''
    // Preserve the different metal finishes on the large, outlined
    // groupset close-ups instead of washing the entire casting in amber.
    const intensity = isGroup || state.category?.id === 'groupset' ? 0.05 : 0.12
    const preview = Boolean(hover) && (!mechanism || hubView)
    const show = assembly(state.selected?.id)
    const brakePreview = state.brakePreview
    const style = state.hubStyle
    const lacing = !build.wheelset.monocoque && ['c36', 'rapide'].includes(style) ? '2to1' : 'equal'
    const driver = style === 'c36' ? 'HG L2' : build.groupset.driver
    const meter = focus === 'power-pedal' ? 'pedal' : build.meter
    const revealRouting = state.amount > 0 && !state.detail
    const installed = (obj: Object3D) => {
      const d = obj.userData
      return (
        (!d.lettering || build.lettering) &&
        (!d.wordmark || d.wordmark === (build.frameset.sworks ? build.wordmark : 'brand')) &&
        (!d.cockpit || d.cockpit === show.cockpit) &&
        (!d.brake || d.brake === show.mount) &&
        (!d.actuation || d.actuation === show.actuation) &&
        (!d.shift || d.shift === show.shift) &&
        (!d.internal || revealRouting || obj.parent?.userData.id === focus) &&
        (!d.meter || (d.meter === 'passive' ? meter !== 'spider' : d.meter === meter)) &&
        (!d.nipple || d.nipple === build.nipple) &&
        (!d.bed || d.bed === build.bed || (d.bed === 'beaded' && build.bed !== 'tubular')) &&
        (!d.tube || build.tire !== 'tubeless') &&
        (!d.driver || d.driver === driver) &&
        (!d.hubStyle || d.hubStyle === style) &&
        (!d.lacing || d.lacing === lacing)
      )
    }
    root.traverse((obj) => {
      const d = obj.userData
      if (
        d.lettering ||
        d.cockpit ||
        d.brake ||
        d.actuation ||
        d.shift ||
        d.driver ||
        d.hubStyle ||
        d.lacing ||
        d.internal ||
        d.meter ||
        d.nipple ||
        d.bed ||
        d.tube
      )
        obj.visible = installed(obj)
      if (d.optional) obj.visible = d.id === state.selected?.id
      if (d.hubSystem) obj.visible = d.hubSystem === state.hub.system.id
      if (d.rotorType) obj.visible = d.rotorType === state.rotor.type
      if (d.chainType) obj.visible = d.chainType === state.chain.id
      if (d.teeth) obj.visible = d.teeth === state.teeth
      if (d.freehub) obj.visible = d.freehub === state.freehub
      if (d.cutaway) obj.visible = !mechanism
      if (d.id in props) obj.visible = state.clip === props[d.id]
    })
    const matches = (surface: Surface, id: string, cog?: number) => {
      if (cog !== undefined && surface.cog !== cog) return false
      if ((id === 'power-meter' || id === 'power-pedal') && meter === 'pedal')
        return surface.part === 'power-pedal' || (!state.amount && surface.part === 'pedal-spindle')
      // The axle, selected rear shell and driver are separate L2 carriers.
      if (
        hubOverview &&
        id === focus &&
        (surface.part === 'hub' || surface.part.startsWith('hub-'))
      )
        return true
      if (surface.part === id || surface.category === id) return true
      return hubView && id === 'hub-ratchet-teeth' && surface.part === 'hub-ratchet-floating'
    }
    for (const s of surfaces) {
      const active =
        selected &&
        matches(s, focus, state.cog) &&
        (!singleWheel || s.carrier.includes('-' + state.wheel))
      const hovered = preview && matches(s, hover, hoveredCog)
      // A pedal meter is physically attached to the pedal, but is also
      // selectable from the groupset alongside the crank and spider meters.
      const meterInGroup = focus === 'groupset' && meter === 'pedal' && s.part === 'power-pedal'
      const otherGroup =
        !active &&
        !meterInGroup &&
        !mounted &&
        !state.detail &&
        state.category &&
        state.category.id !== s.category
      let alpha = 1
      // Keep both cable ends in context, but never show the comparison
      // hardware against a frame with incompatible brake mounts.
      if (brakePreview && !active) {
        const cableEnd = (focus === 'brake-cable' && s.part === 'rim-brake') ||
          (focus === 'disc-cable' && s.part === 'cable-caliper') ||
          (focus === 'hose' && s.part === 'caliper')
        alpha = cableEnd ? 0.55 : 0
      } else if (hubOverview && !mounted && !active) alpha = 0
      else if (otherGroup) alpha = state.amount > 0.08 ? 0 : 0.075
      else if (coast && !hubCoastParts.has(s.part)) alpha = 0
      else if (isolate && !active) alpha = hovered ? 0.45 : 0.2
      else if (!isolate && preview && !hovered && !mechanism && !mounted) alpha = 0.45
      s.mesh.visible = alpha > 0 && installed(s.mesh)
      s.material.clippingPlanes = hubView && !coast && hubHousings.has(s.part) ? hubSection : null
      // Hover previews can brighten another part without losing the pinned selection.
      if (active) s.mesh.layers.enable(selectionLayer)
      else s.mesh.layers.disable(selectionLayer)
      if (hovered && (!active || isGroup)) {
        s.material.emissive.set(color(hover))
        s.material.emissiveIntensity = 0.59
      } else {
        s.material.emissive.set(active ? outline.color : 0)
        s.material.emissiveIntensity = intensity
      }
      if (s.material.transparent !== alpha < 1) {
        s.material.transparent = alpha < 1
        s.material.depthWrite = alpha === 1
        s.material.needsUpdate = true
      }
      s.material.opacity = alpha
    }
  }

  // Hover picking otherwise tests every triangle under the pointer. Bounding
  // volume trees are built in idle time, one mesh at a time; a mesh without one
  // still raycasts the ordinary way.
  let accelerating = false
  function accelerate() {
    if (accelerating) return
    accelerating = true
    const queue: Mesh[] = []
    root.traverse((obj) => {
      if (obj instanceof Mesh && obj.raycast !== acceleratedRaycast) queue.push(obj)
    })
    const idle = (step: (deadline: IdleDeadline) => void) =>
      'requestIdleCallback' in window
        ? requestIdleCallback(step, { timeout: 500 })
        : setTimeout(() => step({ didTimeout: true, timeRemaining: () => 8 }), 16)
    const step = (deadline: IdleDeadline) => {
      do {
        const mesh = queue.pop()
        if (!mesh) break
        const geometry = mesh.geometry
        // Indirect trees leave the shared index buffer and its groups untouched.
        geometry.boundsTree ??= new MeshBVH(geometry, { indirect: true })
        mesh.raycast = acceleratedRaycast
      } while (deadline.timeRemaining() > 2)
      if (queue.length) idle(step)
      else accelerating = false
    }
    idle(step)
  }

  function bounds(id?: string) {
    const box = new Box3()
    const node = id ? nodes.get(id) : root
    if (state.cog !== undefined && id === 'cassette-sprockets') {
      for (const surface of surfaces) {
        if (surface.cog === state.cog) box.expandByObject(surface.mesh)
      }
      return box
    }
    node?.traverseVisible((obj) => {
      if (!(obj instanceof Mesh)) return
      if (!obj.geometry.boundingBox) obj.geometry.computeBoundingBox()
      box.union(obj.geometry.boundingBox.clone().applyMatrix4(obj.matrixWorld))
    })
    return box
  }
  return { root, nodes, pose, setLift, mixer, highlight, bounds, configure, outline, accelerate }
}
export type Model = Awaited<ReturnType<typeof loadModel>>
