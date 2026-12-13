import { Color, MeshBasicMaterial, RedFormat, ShaderMaterial, Vector2, WebGLRenderTarget } from 'three'
import type { Camera, Scene, WebGLRenderer } from 'three'
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js'

export const selectionLayer = 1

export function selectionOutline(renderer: WebGLRenderer, scene: Scene, camera: Camera) {
  // One mask for the whole selection keeps material boundaries and mesh seams
  // out of the outline. The regular render still owns shading and transparency.
  const mask = new WebGLRenderTarget(1, 1, { format: RedFormat, depthBuffer: false, samples: 4 })
  const solid = new MeshBasicMaterial()
  const size = new Vector2()
  const radius = new Vector2()
  const ink = new Color()
  const overlay = new FullScreenQuad(
    new ShaderMaterial({
      transparent: true,
      depthTest: false,
      depthWrite: false,
      uniforms: { mask: { value: mask.texture }, radius: { value: radius }, ink: { value: ink } },
      vertexShader: `
        varying vec2 vUv;
        void main() {
          vUv = uv;
          gl_Position = vec4(position.xy, 0.0, 1.0);
        }`,
      fragmentShader: `
        varying vec2 vUv;
        uniform sampler2D mask;
        uniform vec2 radius;
        uniform vec3 ink;
        void main() {
          float center = texture2D(mask, vUv).r;
          // Dilate the silhouette and use the same samples to soften its inner rim.
          float outer = 0.0;
          float coverage = 0.0;
          for (int i = 0; i < 8; i++) {
            float angle = float(i) * 0.785398163;
            vec2 offset = radius * vec2(cos(angle), sin(angle));
            float neighbor = texture2D(mask, vUv + offset).r;
            outer = max(outer, neighbor);
            coverage += neighbor * 0.125;
          }
          float stroke = max(outer - center, 0.0);
          gl_FragColor = vec4(ink, stroke + 0.45 * center * (1.0 - coverage));
          #include <colorspace_fragment>
        }`,
    }),
  )

  return (color: string, width: number) => {
    renderer.getDrawingBufferSize(size)
    mask.setSize(size.x, size.y)
    // Express the stroke in CSS pixels so zoom and display density don't change it.
    radius.setScalar(width * renderer.getPixelRatio()).divide(size)
    ink.set(color).multiplyScalar(1.35)

    const layers = camera.layers.mask
    camera.layers.set(selectionLayer)
    scene.overrideMaterial = solid
    renderer.setRenderTarget(mask)
    renderer.render(scene, camera)
    renderer.setRenderTarget(null)
    scene.overrideMaterial = null
    camera.layers.mask = layers

    renderer.autoClear = false
    overlay.render(renderer)
    renderer.autoClear = true
  }
}
