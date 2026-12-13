import { readdir } from 'node:fs/promises'
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { dedup, meshopt, prune, simplify } from '@gltf-transform/functions'
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer'
import { readModel } from './glb.mjs'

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
    await doc.transform(
      simplify({ simplifier: MeshoptSimplifier, ratio: 0.48, error: 0.0002, lockBorder: true }),
    )
  }
  // Default cleanup prunes the CAM_* empties used to frame selections.
  await doc.transform(
    dedup(),
    meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 16, cleanup: false }),
    prune({ keepLeaves: true, keepExtras: true }),
  )
  await io.write(path, doc)
  const after = readModel(name)
  console.log(name, before.bytes, '→', after.bytes, 'bytes', after.triangles, 'tris')
}
