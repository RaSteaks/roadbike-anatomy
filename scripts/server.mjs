import { createHash } from 'node:crypto'
import { open, readdir, readFile } from 'node:fs/promises'
import { createServer } from 'node:http'
import { extname, join, relative, sep } from 'node:path'
import { pipeline } from 'node:stream/promises'
import { fileURLToPath } from 'node:url'

const root = fileURLToPath(new URL('../', import.meta.url))
const types = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.glb': 'model/gltf-binary',
  '.png': 'image/png',
  '.webp': 'image/webp',
}

// Only npm start compiles in-process. Managed updates build in a separate process.
async function compileSite() {
  const { build } = await import('vite')
  const result = await build({
    root,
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
  return loadRelease(join(root, 'public'), files)
}

// Enumerate regular files only. Never follow a release symlink into the host filesystem.
export async function loadRelease(directory, bundle) {
  const files = bundle ?? new Map()
  const entries = await readdir(directory, { recursive: true, withFileTypes: true })
  for (const entry of entries) {
    if (!entry.isFile()) continue
    const path = join(entry.parentPath, entry.name)
    const url = '/' + relative(directory, path).split(sep).join('/')
    if (url.includes('/.')) continue
    const media = /^\/models\/.+\.glb$|^\/previews\/.+\.(png|webp)$/.test(url)
    const compiled = url === '/index.html' || /^\/assets\/[^/]+\.(css|js)$/.test(url)
    if (media || (!bundle && compiled)) files.set(url, { path })
  }
  for (const url of ['/index.html', '/models/bike.glb', '/previews/bike.webp']) {
    if (!files.has(url)) throw new Error('Missing site asset: ' + url)
  }
  if (bundle) return files

  const html = await readFile(files.get('/index.html').path, 'utf8')
  const assets = [...html.matchAll(/(?:src|href)="(\/assets\/[^"]+)"/g)].map((match) => match[1])
  if (!assets.some((url) => url.endsWith('.js')) || !assets.some((url) => url.endsWith('.css'))) {
    throw new Error('Expected a root-relative production build')
  }
  for (const url of assets) {
    if (!files.has(url)) throw new Error('Missing compiled asset: ' + url)
  }
  return files
}

export async function createSite(manager) {
  const site = manager ?? { files: await compileSite() }
  return createServer((request, response) => {
    const path = request.url.split('?', 1)[0]
    response.setHeader('X-Content-Type-Options', 'nosniff')
    if (manager && (path === '/manager' || path.startsWith('/manager/'))) {
      manager.handle(request, response, path)
      return
    }
    const url = path === '/' ? '/index.html' : path
    const file = site.files.get(url) ?? site.previousAssets?.get(url)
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
    // Only Vite's hashed assets are safe to cache across updates.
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

export async function listen(manager) {
  const host = process.env.HOST || '127.0.0.1'
  const port = Number(process.env.PORT ?? 9999)
  if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error('PORT must be 1–65535')

  const server = await createSite(manager)
  server.listen(port, host, () => {
    console.log(`公路车解剖图鉴已启动 http://${host}:${port}/`)
  })
  function stop() {
    server.close()
  }
  process.once('SIGTERM', stop)
  process.once('SIGINT', stop)
}

if (process.argv[1] === fileURLToPath(import.meta.url)) await listen()
