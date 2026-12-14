import { readdir } from 'node:fs/promises'
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { dedup, meshopt, prune, simplifyPrimitive, weld } from '@gltf-transform/functions'
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer'
import sharp from 'sharp'
import { readModel } from './glb.mjs'

// Keep the transparent full-size poster, but avoid competing with the GLB for bandwidth.
await sharp('public/previews/bike.png')
  .webp({ quality: 84, effort: 6 })
  .toFile('public/previews/bike.webp')

await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready])
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({
  'meshopt.encoder': MeshoptEncoder,
  'meshopt.decoder': MeshoptDecoder,
})
const names = ['bike']
for (const folder of ['detail', 'options', 'variants']) {
  const files = await readdir('public/models/' + folder)
  for (const file of files) if (file.endsWith('.glb')) names.push(folder + '/' + file.slice(0, -4))
}
for (const name of names) {
  const before = readModel(name)
  if (before.json.extensionsUsed?.includes('EXT_meshopt_compression')) continue
  const path = 'public/models/' + name + '.glb'
  const doc = await io.read(path)
  // Only the overview bundles both braking systems and every hub shell.
  // Keep material seams locked and leave all L3 and replacement meshes intact.
  if (name === 'bike') {
    const surface = { simplifier: MeshoptSimplifier, error: 0.0002, lockBorder: true }
    await doc.transform(weld({ overwrite: false }))
    // Printed lettering keeps its projected vertices. Collapsing them leaves
    // long chords that cut into curved tubes and clip the edges of letters.
    const printed = /(^MESH_|-)name$|logo|^MESH_wing-|^MESH_rd-mark/
    for (const mesh of doc.getRoot().listMeshes()) {
      if (printed.test(mesh.getName())) continue
      for (const primitive of mesh.listPrimitives())
        simplifyPrimitive(primitive, { ...surface, ratio: 0.42 })
    }
    // The integral collar needs a fine voxel grid in Blender. Reduce only
    // its continuous shell for the overview, keeping the bore boundaries locked.
    const bar = doc.getRoot().listMeshes().find((mesh) => mesh.getName() === 'MESH_integrated_bar')
    for (const primitive of bar.listPrimitives())
      simplifyPrimitive(primitive, { ...surface, ratio: 0.38 })
  }
  // Default cleanup prunes the CAM_* empties used to frame selections.
  await doc.transform(
    dedup(),
    meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 16, cleanup: false }),
    prune({ keepLeaves: true, keepExtras: true }),
  )
  // A triangle with distinct float positions can collapse onto a line on
  // the 16-bit grid. Keep every nonzero face, including thin lettering.
  for (const mesh of doc.getRoot().listMeshes()) {
    for (const primitive of mesh.listPrimitives()) {
      const positions = primitive.getAttribute('POSITION').getArray()
      const indices = primitive.getIndices()
      const source = indices.getArray()
      let kept = 0
      let compact
      for (let i = 0; i < source.length; i += 3) {
        const a = source[i] * 3
        const b = source[i + 1] * 3
        const c = source[i + 2] * 3
        const ux = positions[b] - positions[a]
        const uy = positions[b + 1] - positions[a + 1]
        const uz = positions[b + 2] - positions[a + 2]
        const vx = positions[c] - positions[a]
        const vy = positions[c + 1] - positions[a + 1]
        const vz = positions[c + 2] - positions[a + 2]
        if (ux * vy === uy * vx && uy * vz === uz * vy && uz * vx === ux * vz) {
          compact ??= source.slice()
          continue
        }
        if (compact) compact.set(source.subarray(i, i + 3), kept)
        kept += 3
      }
      if (compact) {
        // Different meshes can share an index accessor after deduplication.
        primitive.setIndices(indices.clone().setArray(compact.slice(0, kept)))
        if (!indices.listParents().some((parent) => parent !== doc.getRoot())) indices.dispose()
      }
    }
  }
  await io.write(path, doc)
  const after = readModel(name)
  console.log(name, before.bytes, '→', after.bytes, 'bytes', after.triangles, 'tris')
}
