declare const __MODEL_BYTES__: Readonly<Record<string, number>>

let bikeRequest: Promise<Response> | undefined

export function modelUrl(name: string) {
  return import.meta.env.BASE_URL + 'models/' + name + '.glb'
}

export function preloadBike() {
  // WebKit may download a <link as="fetch"> again. Hand the same response to the viewer.
  bikeRequest = fetch(modelUrl('bike'))
  bikeRequest.catch(() => {
    // If the network failed before the viewer started, let it make a fresh request.
    bikeRequest = undefined
  })
}

export async function downloadModel(name: string, progress: (percent: number) => void) {
  const request = name === 'bike' ? bikeRequest : undefined
  if (request) bikeRequest = undefined
  const response = await (request ?? fetch(modelUrl(name)))
  if (!response.ok) throw new Error(`Cannot load ${name}.glb (HTTP ${response.status})`)

  // Fetch streams decoded bytes even if Content-Length is compressed or missing.
  const bytes = __MODEL_BYTES__[name]
  if (!bytes || !response.body) return response.arrayBuffer()
  let loaded = 0
  const stream = response.body.pipeThrough(
    new TransformStream<Uint8Array, Uint8Array>({
      transform(chunk, controller) {
        loaded += chunk.byteLength
        progress(Math.min(100, Math.floor((loaded * 100) / bytes)))
        controller.enqueue(chunk)
      },
    }),
  )
  return new Response(stream).arrayBuffer()
}
