import { createHash } from 'node:crypto'
import { open, readdir } from 'node:fs/promises'
import { createServer } from 'node:http'
import { extname, join, relative, sep } from 'node:path'
import { pipeline } from 'node:stream/promises'
import { fileURLToPath } from 'node:url'
import { build } from 'vite'

const root = fileURLToPath(new URL('../', import.meta.url))
const types = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.glb': 'model/gltf-binary',
  '.png': 'image/png',
  '.webp': 'image/webp',
}

export async function createSite() {
  // Compile once, before listening. No dev server, HMR or dist directory is involved.
  const result = await build({
    root,
    // The systemd service has a read-only checkout. Avoid bundling the config to disk.
    configLoader: 'runner',
    mode: 'production',
    build: { write: false, copyPublicDir: false, reportCompressedSize: false },
  })
  const files = new Map()
  for (const bundle of [result].flat()) {
    for (const item of bundle.output) {
      if (item.fileName !== 'index.html' && !item.fileName.startsWith('assets/')) continue
      const body = Buffer.from(item.type === 'chunk' ? item.code : item.source)
      files.set('/' + item.fileName, {
        body,
        etag: '"' + createHash('sha256').update(body).digest('hex') + '"',
      })
    }
  }

  // Only names from the two public asset trees can reach the filesystem.
  // The large GLBs stay on disk and are streamed on demand.
  const publicDir = join(root, 'public')
  for (const [folder, extensions] of [
    ['models', ['.glb']],
    ['previews', ['.png', '.webp']],
  ]) {
    const entries = await readdir(join(publicDir, folder), { recursive: true, withFileTypes: true })
    for (const entry of entries) {
      if (!entry.isFile() || !extensions.includes(extname(entry.name))) continue
      const path = join(entry.parentPath, entry.name)
      const url = '/' + relative(publicDir, path).split(sep).join('/')
      if (!url.includes('/.')) files.set(url, { path })
    }
  }
  for (const url of ['/index.html', '/models/bike.glb', '/previews/bike.webp']) {
    if (!files.has(url)) throw new Error('Missing site asset: ' + url)
  }

  return createServer((request, response) => {
    const path = request.url.split('?', 1)[0]
    const url = path === '/' ? '/index.html' : path
    const file = files.get(url)
    response.setHeader('X-Content-Type-Options', 'nosniff')
    if (request.method !== 'GET' && request.method !== 'HEAD') {
      response.writeHead(405, { Allow: 'GET, HEAD' }).end()
      return
    }
    if (!file) {
      response.writeHead(404).end()
      return
    }
    sendFile(request, response, url, file).catch((error) => {
      if (response.destroyed) return
      if (error.code === 'ENOENT') return response.writeHead(404).end()
      console.error(error)
      if (response.headersSent) response.destroy()
      else response.writeHead(500).end()
    })
  })
}

async function sendFile(request, response, url, file) {
  const handle = file.path ? await open(file.path) : null
  try {
    const stat = await handle?.stat()
    const etag = file.etag ?? `W/"${stat.size}-${stat.mtimeMs}"`
    // Only Vite's hashed assets are safe to cache across manual updates.
    response.setHeader(
      'Cache-Control',
      url.startsWith('/assets/') ? 'public, max-age=31536000, immutable' : 'no-cache',
    )
    response.setHeader('ETag', etag)
    if (request.headers['if-none-match']?.split(/,\s*/).includes(etag)) {
      response.writeHead(304).end()
      return
    }
    response.writeHead(200, {
      'Content-Type': types[extname(url)] ?? 'application/octet-stream',
      'Content-Length': stat?.size ?? file.body.length,
    })
    if (request.method === 'HEAD') response.end()
    else if (handle) await pipeline(handle.createReadStream({ autoClose: false }), response)
    else response.end(file.body)
  } finally {
    await handle?.close()
  }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const host = process.env.HOST || '127.0.0.1'
  const port = Number(process.env.PORT ?? 9999)
  if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error('PORT must be 1–65535')

  const server = await createSite()
  server.listen(port, host, () => {
    console.log(`公路车解剖图鉴已启动 http://${host}:${port}/`)
  })
  function stop() {
    server.close()
  }
  process.once('SIGTERM', stop)
  process.once('SIGINT', stop)
}
