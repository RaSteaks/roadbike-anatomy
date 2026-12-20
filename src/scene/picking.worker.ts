import { BufferAttribute, BufferGeometry, InterleavedBuffer, InterleavedBufferAttribute } from 'three'
import type { TypedArray } from 'three'
import { MeshBVH } from 'three-mesh-bvh'

export interface MeshSnapshot {
  positions: TypedArray
  stride: number
  offset: number
  normalized: boolean
  index?: TypedArray
}

self.onmessage = ({ data }: MessageEvent<MeshSnapshot>) => {
  // Meshopt positions are often normalized shorts with padding between
  // vertices. Retain that layout rather than unpacking them on the UI thread.
  const geometry = new BufferGeometry()
  const buffer = new InterleavedBuffer(data.positions, data.stride)
  geometry.setAttribute('position', new InterleavedBufferAttribute(buffer, 3, data.offset, data.normalized))
  if (data.index) geometry.setIndex(new BufferAttribute(data.index, 1))
  const tree = new MeshBVH(geometry, { indirect: true })
  const result = MeshBVH.serialize(tree, { cloneBuffers: false })
  // An indirect tree leaves the original GPU index order untouched.
  result.index = null
  self.postMessage(result, { transfer: [...result.roots, result.indirectBuffer!.buffer] })
}
