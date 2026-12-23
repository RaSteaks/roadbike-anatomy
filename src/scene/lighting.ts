import { AmbientLight, DirectionalLight, PMREMGenerator } from 'three'
import type { Scene, WebGLRenderer, WebGLRenderTarget } from 'three'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'

// The studio light shared by the atlas and the comparison. The environment
// map is rendered on the GPU, so a context that comes back after being lost
// needs it drawn again; three.js restores everything else by itself.
export function light(renderer: WebGLRenderer, scene: Scene) {
  let target: WebGLRenderTarget | undefined
  const environment = () => {
    const room = new RoomEnvironment()
    const pmrem = new PMREMGenerator(renderer)
    target?.dispose()
    target = pmrem.fromScene(room, 0.03)
    scene.environment = target.texture
    pmrem.dispose()
    room.dispose()
  }
  environment()
  scene.environmentIntensity = 0.84
  const key = new DirectionalLight(0xfff8ed, 1.57)
  key.position.set(4, 6, 3)
  const rim = new DirectionalLight(0xd8ebff, 1.96)
  rim.position.set(-3, 2, -4)
  scene.add(key, rim, new AmbientLight(0xf4f7ff, 0.45))
  // Registered after the renderer's own listener, which rebuilds its state first.
  renderer.domElement.addEventListener('webglcontextrestored', environment)
  return () => {
    renderer.domElement.removeEventListener('webglcontextrestored', environment)
    target?.dispose()
  }
}
