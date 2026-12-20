import type { BufferGeometry, Mesh } from 'three'
import { acceleratedRaycast, MeshBVH } from 'three-mesh-bvh'
import type { SerializedBVH } from 'three-mesh-bvh'
import type { MeshSnapshot } from './picking.worker'

export interface PickingBatch {
  queue: Set<Mesh>
  // Undefined until needed. A failed worker is disabled only for this batch.
  worker?: Worker | null
}

export async function indexMeshes(batch: PickingBatch) {
  while (batch.queue.size) {
    const deadline = await idle()
    for (const mesh of batch.queue) {
      const geometry = mesh.geometry
      if (!geometry.boundsTree) geometry.boundsTree = await indexGeometry(batch, geometry)
      if (geometry.boundsTree) mesh.raycast = acceleratedRaycast
      batch.queue.delete(mesh)
      if (deadline.timeRemaining() <= 2) break
    }
  }
}

async function indexGeometry(batch: PickingBatch, geometry: BufferGeometry) {
  // At roughly 25k triangles a single primitive can exhaust a frame budget.
  const count = geometry.index?.count ?? geometry.attributes.position.count
  if (count <= 75000) return new MeshBVH(geometry, { indirect: true })
  // A synchronous large build cannot yield once it starts, even in an idle
  // callback. Keep ordinary raycasting until a later batch can retry it.
  if (batch.worker === null || typeof Worker === 'undefined') return
  try {
    batch.worker ??= new Worker(new URL('./picking.worker.ts', import.meta.url), { type: 'module' })
    const { data, changed } = await indexLargeMesh(batch.worker, geometry)
    const tree = MeshBVH.deserialize(data, geometry, { setIndex: false })
    // A wheel may have changed size since the worker received its snapshot.
    if (changed) tree.refit()
    return tree
  } catch (error) {
    batch.worker?.terminate()
    batch.worker = null
    console.warn('Keeping standard picking for large meshes in this batch', error)
  }
}

// Transfer only copies of positions and indices. The live geometry remains
// available for drawing and ordinary picking while the worker builds the tree.
function indexLargeMesh(worker: Worker, geometry: BufferGeometry) {
  const position = geometry.getAttribute('position')
  const interleaved = 'data' in position
  const buffer = interleaved ? position.data : position
  const version = buffer.version
  const snapshot: MeshSnapshot = {
    positions: position.array.slice(),
    stride: interleaved ? position.data.stride : position.itemSize,
    offset: interleaved ? position.offset : 0,
    normalized: position.normalized,
    index: geometry.index?.array.slice(),
  }
  return new Promise<{ data: SerializedBVH; changed: boolean }>((resolve, reject) => {
    worker.onmessage = ({ data }: MessageEvent<SerializedBVH>) =>
      resolve({ data, changed: version !== buffer.version })
    worker.onerror = (event) => {
      event.preventDefault()
      reject(new Error(event.message || 'Cannot load picking worker'))
    }
    const transfer = [snapshot.positions.buffer]
    if (snapshot.index) transfer.push(snapshot.index.buffer)
    worker.postMessage(snapshot, transfer)
  })
}

function idle() {
  return new Promise<Pick<IdleDeadline, 'timeRemaining'>>((resolve) => {
    if ('requestIdleCallback' in window) {
      requestIdleCallback(resolve, { timeout: 500 })
      return
    }
    setTimeout(() => {
      const end = performance.now() + 8
      resolve({ timeRemaining: () => end - performance.now() })
    }, 16)
  })
}
