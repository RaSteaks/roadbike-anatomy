import { readFileSync } from 'node:fs'
export function readModel(name) {
  const buffer = readFileSync(`public/models/${name}.glb`)
  const json = JSON.parse(buffer.toString('utf8', 20, 20 + buffer.readUInt32LE(12)))
  const triangles = json.meshes
    .flatMap((mesh) => mesh.primitives)
    .reduce(
      (count, primitive) =>
        count + json.accessors[primitive.indices ?? primitive.attributes.POSITION].count / 3,
      0,
    )
  return { json, bytes: buffer.length, triangles }
}
