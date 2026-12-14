import { readdir } from 'node:fs/promises'
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { dedup, meshopt, prune, simplifyPrimitive, weld } from '@gltf-transform/functions'
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer'
import sharp from 'sharp'
import { readModel, triangleLimits } from './glb.mjs'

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
  // Preserve the authored shapes whenever they fit. The GLB validator
  // checks the final count independently, including protected lettering.
  if (name === 'bike' && before.triangles > triangleLimits.bike) {
    const surface = {
      simplifier: MeshoptSimplifier,
      ratio: triangleLimits.bike / before.triangles,
      error: 0.0002,
      lockBorder: true,
    }
    await doc.transform(weld({ overwrite: false }))
    // Long chords across a projected glyph can disappear into the shell.
    const printed = /(^MESH_|-)name$|logo|^MESH_wing-|^MESH_rd-mark/
    for (const mesh of doc.getRoot().listMeshes()) {
      if (printed.test(mesh.getName())) continue
      for (const primitive of mesh.listPrimitives()) simplifyPrimitive(primitive, surface)
    }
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
