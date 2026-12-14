import assert from 'node:assert/strict'
import { once } from 'node:events'
import { readFile } from 'node:fs/promises'
import { test } from 'node:test'
import { createSite } from './server.mjs'

test('standalone roadbike server', async (t) => {
  const server = await createSite()
  server.listen(0, '127.0.0.1')
  await once(server, 'listening')
  t.after(() => server.close())
  const base = 'http://127.0.0.1:' + server.address().port

  await t.test('serves the production entry and its hashed JavaScript and CSS', async () => {
    const page = await fetch(base + '/?visit=1')
    assert.equal(page.status, 200)
    assert.match(page.headers.get('content-type'), /^text\/html/)
    assert.equal(page.headers.get('cache-control'), 'no-cache')
    const html = await page.text()
    assert.equal(await (await fetch(base + '/index.html')).text(), html)
    assert.doesNotMatch(html, /\/src\/main\.ts|@vite\/client/)
    assert.match(html, /rel="preload" as="image" href="\/previews\/bike\.webp"/)
    const assets = [...html.matchAll(/(?:src|href)="(\/assets\/[^"]+)"/g)].map((m) => m[1])
    assert(assets.some((name) => name.endsWith('.js')))
    assert(assets.some((name) => name.endsWith('.css')))
    for (const name of assets) {
      const response = await fetch(base + name)
      assert.equal(response.status, 200, name)
      assert.match(response.headers.get('cache-control'), /immutable/)
      assert.match(
        response.headers.get('content-type'),
        name.endsWith('.css') ? /css/ : /javascript/,
      )
      assert((await response.arrayBuffer()).byteLength > 0)
    }
  })

  await t.test('streams binary assets and revalidates unchanged previews and models', async () => {
    for (const path of [
      '/models/bike.glb',
      '/models/detail/hub-dt-ratchet.glb',
      '/models/options/dogma.glb',
      '/models/variants/red-crankset-bb.glb',
      '/previews/bike.png',
      '/previews/bike.webp',
      '/previews/options/sl8.png',
    ]) {
      const url = base + path
      const head = await fetch(url, { method: 'HEAD' })
      assert.equal(head.status, 200, path)
      const types = { png: 'image/png', webp: 'image/webp', glb: 'model/gltf-binary' }
      assert.equal(head.headers.get('content-type'), types[path.split('.').at(-1)])
      assert.equal(head.headers.get('cache-control'), 'no-cache')
      assert.equal((await head.arrayBuffer()).byteLength, 0)
      const bytes = await readFile('public' + path)
      assert.equal(Number(head.headers.get('content-length')), bytes.length)
      const response = await fetch(url + '?v=2')
      assert.deepEqual(Buffer.from(await response.arrayBuffer()), bytes)
      const etag = head.headers.get('etag')
      assert(etag)
      assert.equal((await fetch(url, { headers: { 'If-None-Match': etag } })).status, 304)
    }
  })

  await t.test('never exposes project files or turns missing assets into HTML', async () => {
    for (const path of [
      '/.git/config',
      '/.env',
      '/package.json',
      '/src/main.ts',
      '/@vite/client',
      '/scripts/server.mjs',
      '/content/builds.json',
      '/blender/parts/frameset.py',
      '/qa/smoke.json',
      '/dist/index.html',
      '/models/missing.glb',
      '/models/%2e%2e%2fpackage.json',
    ]) {
      assert.equal((await fetch(base + path)).status, 404, path)
    }
    const post = await fetch(base, { method: 'POST' })
    assert.equal(post.status, 405)
    assert.equal(post.headers.get('allow'), 'GET, HEAD')
  })
})
