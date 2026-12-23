import {
  BufferGeometry, DoubleSide, ExtrudeGeometry, Float32BufferAttribute,
  Group, LineBasicMaterial, LineSegments, Mesh, MeshBasicMaterial, MeshStandardMaterial,
  Path, RingGeometry, Shape, Vector3,
} from 'three'
import { pitchRadius, turn } from './cadence-motion'

// Roller seat, flank and crest in fractions of a pitch and radial mm.
// An annular tooth row can be clocked to the chain without moving the
// mounting bolts or stretching the pitch of a different gear.
const profile = [
  [0, -3.82], [.09, -3.63], [.18, -3.14], [.235, -2.5], [.302, -1.04],
  [.375, 1.34], [.41, 2.03], [.46, 2.54], [.53, 2.64], [.60, 2.37],
  [.65, 1.4], [.71, -1.13], [.78, -2.67], [.86, -3.45], [.93, -3.72],
]

function toothRow(teeth: number, front: boolean) {
  const radius = pitchRadius(teeth)
  const half = front ? .92 : .82
  const positions: number[] = []
  const indices: number[] = []
  const samples = teeth * profile.length
  for (let i = 0; i < samples; i++) {
    const [fraction, height] = profile[i % profile.length]
    const angle = (turn * (Math.floor(i / profile.length) + fraction)) / teeth
    const x = Math.cos(angle)
    const y = Math.sin(angle)
    const tip = radius + height
    const root = radius - 6.8
    const section = [
      [root, -half], [tip - .52, -half], [tip, -.38],
      [tip, .35], [tip - .68, half], [root, half],
    ]
    for (const [r, z] of section) positions.push(r * x, r * y, z)
    const base = i * section.length
    const next = ((i + 1) % samples) * section.length
    for (let k = 0; k < section.length; k++) {
      const j = (k + 1) % section.length
      indices.push(base + k, next + k, next + j, base + k, next + j, base + j)
    }
  }
  const geometry = new BufferGeometry()
  geometry.setAttribute('position', new Float32BufferAttribute(positions, 3))
  geometry.setIndex(indices)
  geometry.computeVertexNormals()
  return geometry
}

function disc(radius: number, front: boolean, outer: boolean) {
  const plate = new Shape()
  plate.absarc(0, 0, radius - 6.5, 0, turn, false)
  const bore = new Path()
  bore.absarc(0, 0, 11.66, 0, turn, true)
  plate.holes.push(bore)
  const inner = front ? 22 : 15
  const land = outer ? Math.min(22, radius * .25) : 9
  const edge = radius - land
  const arms = front ? 4 : 6
  // Curved windows leave a continuous outer land. Small cogs only have
  // room for the splined centre and a solid band beneath the teeth.
  if (edge > inner + 5) {
    for (let i = 0; i < arms; i++) {
      const angle = turn * i / arms
      const spread = turn / arms
      const point = (r: number, t: number): [number, number] => [
        r * Math.cos(angle + t * spread), r * Math.sin(angle + t * spread),
      ]
      const cut = new Path()
      cut.moveTo(...point(inner + 2, .28))
      cut.quadraticCurveTo(...point(inner - 1, .51), ...point(inner + 2, .67))
      cut.bezierCurveTo(...point(inner + 5, .78), ...point(edge - 3, .89), ...point(edge - 1, .8))
      cut.absarc(0, 0, edge - 1, angle + .8 * spread, angle + .32 * spread, true)
      cut.quadraticCurveTo(...point(edge - 1, .21), ...point(inner + 2, .28))
      plate.holes.push(cut)
    }
  }
  const depth = outer ? 3.8 : 1.25
  const bevel = outer ? .72 : .18
  return new ExtrudeGeometry(plate, {
    depth: depth - 2 * bevel, bevelSegments: 2, bevelSize: bevel,
    bevelThickness: bevel, curveSegments: front ? 18 : 8,
  }).translate(0, 0, bevel - depth / 2)
}

export function makeGear(teeth: number, z: number, front: boolean, outer: boolean) {
  const root = new Group()
  root.name = (front ? 'Chainring-' : 'Cog-') + teeth
  root.position.z = z
  const radius = pitchRadius(teeth)
  const metal = new MeshStandardMaterial({ metalness: .8, roughness: .34 })
  const silver = front ? 0x8d979d : 0x818d9c
  const ringColor = outer ? 0x252d36 : 0x515f6e
  const finish = new MeshStandardMaterial({
    color: front ? ringColor : 0x596574,
    metalness: .72, roughness: .32,
  })
  const row = new Mesh(toothRow(teeth, front), metal)
  const body = new Mesh(disc(radius, front, outer), finish)
  const surfaces = [metal, finish]
  const ghostOpacity = front ? .16 : .065
  const trim = new MeshBasicMaterial({ color: 0x2181ff, side: DoubleSide })
  const track = new Mesh(new RingGeometry(radius - 8.9, radius - 6.9, teeth * 6), trim)
  track.position.z = outer ? 1.94 : .74
  const back = track.clone()
  back.position.z *= -1
  root.add(body, row, track, back)
  if (front && !outer) {
    const edge = new Mesh(new RingGeometry(radius - 10.5, radius - 9.9, teeth * 5), metal)
    edge.position.z = track.position.z
    root.add(edge)
  }
  if (outer) {
    const land = new Mesh(new RingGeometry(radius - 16, radius - 10, teeth * 5),
      new MeshStandardMaterial({ color: 0x363f48, metalness: .73, roughness: .24 }))
    land.position.z = 1.93
    surfaces.push(land.material)
    root.add(land)
  }
  return {
    root, teeth, radius, row, front,
    highlight(active: boolean, preview: boolean, isolate: boolean) {
      const ghost = isolate && !active && !preview
      for (const material of surfaces) {
        if (material.transparent === ghost) continue
        material.transparent = ghost
        material.opacity = ghost ? ghostOpacity : 1
        material.depthWrite = !ghost
        material.needsUpdate = true
      }
      track.visible = back.visible = active || preview
      trim.color.setHex(preview ? 0xe88a25 : 0x2181ff)
      const color = preview ? 0xffa137 : 0x1275e6
      metal.color.setHex((active || preview) && !front ? color : silver)
      metal.emissive.setHex(active && !front ? 0x042f89 : 0x000000)
      finish.emissive.setHex(active && !front ? 0x0c3e89 : 0x000000)
    },
  }
}

// A light wheel silhouette keeps the chain readable in the close views.
// Its valve marker and the freehub turn together while the rider pedals.
export function makeWheel(mm: number) {
  const wheel = new Group()
  const radius = mm / turn
  const grey = 0x7291a9
  const rim = new MeshBasicMaterial({ color: grey, opacity: .14, transparent: true, side: DoubleSide, depthWrite: false })
  const spokes = new LineBasicMaterial({ color: grey, opacity: .29, transparent: true, depthWrite: false })
  const ends: Vector3[] = []
  for (let i = 0; i < 24; i++) {
    const a = i * turn / 24
    const b = a + (i % 4 < 2 ? .87 : -.87)
    ends.push(
      new Vector3(21 * Math.cos(b), 21 * Math.sin(b), i % 2 ? 19 : -29),
      new Vector3((radius - 30) * Math.cos(a), (radius - 30) * Math.sin(a), 0),
    )
  }
  const marker = new MeshBasicMaterial({ color: 0x1974ee, side: DoubleSide })
  wheel.add(
    new Mesh(new RingGeometry(radius - 32, radius, 160), rim),
    new LineSegments(new BufferGeometry().setFromPoints(ends), spokes),
    new Mesh(new RingGeometry(radius - 48, radius, 12, 1, -Math.PI / 2 - .025, .05), marker),
  )
  return wheel
}
