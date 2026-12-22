import { BufferAttribute, Matrix4, Mesh, Vector3 } from 'three'
import type { Object3D } from 'three'
import { state } from '../state/store'
import { build, defaults } from '../state/build'

// Meshopt stores each primitive in quantized local coordinates. Work in the
// unanimated assembly space, always starting from the untouched Blender buffer.
export function wheelAdjustment(nodes: Map<string, Object3D>, preset = defaults.wheelset) {
  const adjust: (() => void)[] = []
  const point = new Vector3()
  const origin = (node: Object3D) => {
    const [x, y, z] = node.userData.origin_mm
    return new Vector3(x, z, -y).multiplyScalar(0.001)
  }
  const front = nodes.get('spokes')
  const rear = nodes.get('rim')
  for (const id of [
    'rim',
    'tire',
    'spokes',
    'tube-valve',
    'rim-brake',
    'rim-bed',
    'rim-wall',
    'rim-tape',
    'rim-tire',
  ]) {
    const node = nodes.get(id)
    if (!node) continue
    const section = id.startsWith('rim-') && id !== 'rim-brake'
    node.traverse((mesh) => {
      if (!(mesh instanceof Mesh)) return
      const toLocal = new Matrix4()
      let carrier: Object3D = mesh
      // Stop below the SUB / wheel carrier. Their translation is animated.
      for (
        let obj: Object3D = mesh;
        obj !== node && !obj.name.startsWith('CAT_');
        obj = obj.parent!
      ) {
        obj.updateMatrix()
        toLocal.premultiply(obj.matrix)
        carrier = obj
      }
      const side = carrier.name.endsWith('-front') ? 'front' : 'rear'
      const shoe = id === 'rim-brake'
      const track = carrier.name.startsWith('MESH_brake-track')
      if (!shoe) {
        const axle = section ? new Vector3(0, -0.311, 0) : origin(side === 'front' ? front! : rear!)
        toLocal.setPosition(point.setFromMatrixPosition(toLocal).add(origin(node)).sub(axle))
      }
      const inverse = toLocal.clone().invert()
      const data = carrier.userData
      const radial = shoe ? new Vector3().fromArray(data.rim_radial) : new Vector3()
      const pivot = shoe ? radial.dot(new Vector3().fromArray(data.rim_pivot)) : 0
      // Stop stretching 7 mm before the pad centre. The whole shoe and its
      // carrier must translate rigidly or the top edge rides above a 650B track.
      const span = shoe ? radial.dot(new Vector3().fromArray(data.rim_pad)) - pivot + 0.007 : 1
      const geometry = mesh.geometry.clone()
      mesh.geometry = geometry
      const source = geometry.getAttribute('position')
      const target = new BufferAttribute(new Float32Array(source.count * 3), 3)
      geometry.setAttribute('position', target)
      adjust.push(() => {
        const radius = build.diameter / 2000
        const difference = radius - 0.311
        const depth = build[section ? state.wheel : side] / 1000
        const baseline = section ? 0.046 : preset[side] / 1000
        const offset = difference - depth + baseline
        // A QR wheel is drawn at its own outside width. Only the pads and
        // the legacy standalone comparison start from the common 28 mm datum.
        const wall = build.wheelset.outer
        const widthChange = wall
          ? wall - 28 + build.width - build.wheelset.width
          : build.width - defaults.width
        for (let i = 0; i < source.count; i++) {
          point.fromBufferAttribute(source, i).applyMatrix4(toLocal)
          if (shoe) {
            // Move the pads with the braking surface, leaving both pivots fixed.
            const weight = Math.max(0, Math.min(1, (radial.dot(point) - pivot) / span))
            point.addScaledVector(radial, difference * weight)
            point.z += (Math.sign(point.z) * weight * widthChange) / 2000
          } else if (id === 'tube-valve') {
            point.y -= offset
          } else {
            const r = Math.hypot(point.x, point.y)
            let shift = difference
            if (id === 'spokes') {
              // The nipple travels to the new rim bed. Flange attachments stay put.
              shift = offset * Math.max(0, Math.min(1, (r - 0.027) / (0.311 - baseline - 0.027)))
            }
            if (id === 'tire' || id === 'rim-tire') {
              // Keep the bead seat fixed. The crown grows with nominal tyre
              // width while the two feet of the casing follow the rim bed.
              const height = r - 0.311
              const scale = build.tireWidth / 28
              const blend = Math.min(1, Math.max(0, (height - 0.004) / 0.008))
              const base = build.width / (section ? 22 : defaults.width)
              point.z *= base + (scale - base) * blend
              shift += Math.max(0, height) * (scale - 1)
            } else if (id === 'rim' || section) {
              // Keep the lip and brake track intact when changing fairing depth.
              const lip = section && !build.wheelset.track ? 0.005 : 0.013
              if (!track && r < 0.311 - lip)
                shift += (baseline - depth) * ((0.311 - lip - r) / (baseline - lip))
              if (section) {
                // Map the bead and the two braking faces independently.
                // RS500 and Bora have different wall thicknesses at the same
                // custom inner width. Don't scale the friction land with it.
                const y = Math.abs(point.z)
                if (build.wheelset.track && y > 0.011 && (id === 'rim-wall' || id === 'rim-bed')) {
                  const shell = (28 + widthChange - build.width) / 2000
                  point.z = Math.sign(point.z) * (build.width / 2000 + shell * (y - 0.011) / 0.003)
                } else point.z *= build.width / 22
              } else if (track) {
                const change = preset.track ? build.width - preset.width : widthChange
                point.z += (Math.sign(point.z) * change) / 2000
              } else {
                // Keep the authored external width and sidewall lettering
                // together when applying a custom internal width.
                point.z *= 1 + (build.width - preset.width) / (preset.outer ?? 28)
              }
            }
            if (section) {
              // Keep the cut at the crown while changing its curvature.
              const angle = (Math.atan2(point.x, point.y) * 0.311) / radius
              point.x = Math.sin(angle) * (r + shift)
              point.y = Math.cos(angle) * (r + shift) - difference
            } else {
              point.x *= 1 + shift / r
              point.y *= 1 + shift / r
            }
          }
          point.applyMatrix4(inverse)
          target.setXYZ(i, point.x, point.y, point.z)
        }
        target.needsUpdate = true
        geometry.computeBoundingBox()
        geometry.computeBoundingSphere()
        // BVHs built before resizing still have the old bounds for each triangle group.
        geometry.boundsTree?.refit()
      })
    })
  }
  let previous = ''
  return () => {
    const key = [
      build.wheelset.id,
      build.diameter,
      build.width,
      build.tireWidth,
      build.front,
      build.rear,
      state.detail ? state.wheel : null,
    ].join('/')
    if (previous === key) return
    for (const update of adjust) update()
    previous = key
  }
}
