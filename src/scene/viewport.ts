import { Mesh } from 'three'
import type { Object3D, WebGLRenderer } from 'three'
import type { PickingBatch } from './picking'

const mobile = matchMedia('(max-width: 900px)')

// The canvas fills its host via CSS. Resize the buffer once, including
// when rotating a high-density device across the mobile breakpoint.
export function resizeRenderer(renderer: WebGLRenderer, width: number, height: number) {
  const ratio = Math.min(devicePixelRatio, mobile.matches ? 1.5 : 2)
  // Three floors the buffer size but rounds its viewport. Snap both to
  // the same physical pixel at fractional densities (e.g. 375 × 1.5).
  renderer.setDrawingBufferSize(Math.floor(width * ratio) / ratio, Math.floor(height * ratio) / ratio, ratio)
}

// A build change adds meshes to the running batch. Replacing a comparison
// pair drops the previous batch, even if the lazy module is still loading.
export function pickingIndex(root: Object3D) {
  let pending: PickingBatch | undefined
  function dispose() {
    pending?.queue.clear()
    pending?.worker?.terminate()
    pending = undefined
  }

  async function accelerate() {
    const queue = pending?.queue ?? new Set<Mesh>()
    root.traverse((obj) => {
      if (obj instanceof Mesh && obj.raycast === Mesh.prototype.raycast) queue.add(obj)
    })
    if (pending || !queue.size) return
    const batch = { queue }
    pending = batch
    try {
      const { indexMeshes } = await import('./picking')
      await indexMeshes(batch)
    } catch (error) {
      // A missing lazy chunk must not disable picking on the loaded model.
      console.warn('Keeping standard raycasting for unindexed meshes', error)
    } finally {
      if (pending === batch) dispose()
    }
  }
  return { accelerate, dispose }
}
