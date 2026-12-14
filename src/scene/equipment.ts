import type { Object3D } from 'three'
import type { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { build, defaults, installedRotor, options } from '../state/build'
import type { Build } from '../state/build'
import { wheelAdjustment } from './wheels'

type Parts = Map<Object3D, Object3D[]>

export function equipment(loader: GLTFLoader, nodes: Map<string, Object3D>) {
  const resize = wheelAdjustment(nodes)
  const cache = new Map<string, Promise<{ parts: Parts; adjust?: () => void }>>()
  const original: Parts = new Map()
  let active: Parts = new Map()
  function load(id: string, wheel?: Build['wheelset']) {
    let file = cache.get(id)
    if (!file) {
      file = loader
        .loadAsync(import.meta.env.BASE_URL + 'models/options/' + id + '.glb')
        .then((gltf) => {
          const parts: Parts = new Map()
          const inserts = new Map<string, Object3D>()
          gltf.scene.traverse((obj) => {
            const key = obj.userData.id
            if (!key) return
            const anchor = nodes.get(key)!
            // Rim frames carry their own rear bridge angle. Include the
            // matching calipers in the same pad adjustment as the base bike.
            if (key === 'rim-brake') inserts.set(key, obj)
            if (!wheel) {
              parts.set(anchor, [...obj.children])
              return
            }
            // Wheel halves move independently during L1. Keep the animated
            // carriers and attach the lettering to the same one as the rim.
            inserts.set(key, obj)
            for (const child of obj.children) {
              const slot = child.userData.slot ?? child.name.slice('MESH_'.length)
              const carrier = anchor.getObjectByName('CAT_wheelset_' + slot)!
              parts.set(carrier, [...(parts.get(carrier) ?? []), child])
            }
          })
          return { parts, adjust: inserts.size ? wheelAdjustment(inserts, wheel) : undefined }
        })
        .catch((error) => {
          cache.delete(id)
          throw error
        })
      cache.set(id, file)
    }
    return file
  }

  return async () => {
    if (!nodes.has('frameset')) {
      resize()
      return false
    }
    const request = build
    const bar = request.cockpit
    const wheel = request.wheelset
    // The bike file carries the first rotor; others swap into its node.
    const rotor = installedRotor(request)
    const changes = await Promise.all([
      request.frameset !== defaults.frameset && load(request.frameset.id),
      request.groupset !== defaults.groupset && load(request.groupset.id),
      bar.id !== bar.type && load(bar.id),
      wheel.spokes && load(wheel.id, wheel),
      rotor !== options.rotor[0] && load(rotor.id),
    ])
    // Install a whole pairing atomically. A slower download cannot undo a
    // newer selection. Restore anchors absent from the next option as well.
    if (request !== build) return false
    const next: Parts = new Map()
    for (const option of changes) {
      if (!option) continue
      option.adjust?.()
      for (const [anchor, meshes] of option.parts) {
        // A manual rear hub brings its matching lacing. The molded FIVE
        // keeps its blades, which are part of the wheel itself.
        if (request.hub !== 'auto' && anchor.name.endsWith('-rear')) {
          const owner = anchor.parent?.userData.id
          if (owner === 'hub' || (owner === 'spokes' && !wheel.monocoque)) continue
        }
        next.set(anchor, meshes)
      }
    }
    let replaced = false
    for (const anchor of new Set([...active.keys(), ...next.keys()])) {
      if (next.get(anchor) === active.get(anchor)) continue
      if (!original.has(anchor)) original.set(anchor, [...anchor.children])
      anchor.clear().add(...(next.get(anchor) ?? original.get(anchor)!))
      replaced = true
    }
    active = next
    resize()
    return replaced
  }
}
