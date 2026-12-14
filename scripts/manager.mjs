import { execFile } from 'node:child_process'
import { copyFile, mkdir, readFile, readdir, rename, rm, symlink, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { promisify } from 'node:util'
import { createAccount } from './manager-account.mjs'
import { listen, loadRelease } from './server.mjs'

const run = promisify(execFile)
const repository = 'https://github.com/RaSteaks/roadbike-anatomy.git'
const branch = 'main'
const root = fileURLToPath(new URL('../', import.meta.url))

async function git(...args) {
  const result = await run('git', ['-c', 'pack.threads=1', ...args], {
    timeout: 180_000,
    env: { PATH: process.env.PATH, GIT_TERMINAL_PROMPT: '0' },
  })
  return result.stdout.trim()
}

async function buildMain(remote, source, directory) {
  await rm(source, { recursive: true, force: true })
  await git('clone', '--quiet', '--depth=1', '--no-tags', '--branch', branch, remote, source)
  const revision = await git('-C', source, 'rev-parse', 'HEAD')
  await rm(join(source, '.git'), { recursive: true, force: true })

  // Vite copies public/ recursively. Reject links before copying or reading any build inputs.
  const entries = await readdir(source, { recursive: true, withFileTypes: true })
  if (entries.some((entry) => entry.isSymbolicLink())) throw new Error('Unexpected symlink in main')
  const lock = await readFile(join(root, 'package-lock.json'))
  if (!lock.equals(await readFile(join(source, 'package-lock.json')))) {
    throw new Error('Dependency lock changed. Install the matching server package before updating.')
  }

  // Use the installed build tools and config. Never run npm scripts from the downloaded branch.
  await copyFile(join(root, 'vite.config.ts'), join(source, 'vite.config.ts'))
  await symlink(join(root, 'node_modules'), join(source, 'node_modules'), 'dir')
  await run(process.execPath, [
    '--max-old-space-size=224', join(root, 'node_modules/vite/bin/vite.js'),
    'build', '--config', 'vite.config.ts', '--configLoader', 'runner', '--logLevel', 'error',
  ], {
    cwd: source,
    timeout: 180_000,
    env: { PATH: process.env.PATH, GOMAXPROCS: '1' },
  })
  await rename(join(source, 'dist'), directory)
  return revision
}

export async function createManager({ directory = root, remote = repository } = {}) {
  // Keep credentials and releases beside dist, outside both the public files and Vite's output.
  const state = join(directory, 'data')
  await mkdir(state, { recursive: true, mode: 0o700 })
  const account = await createAccount(state)
  const page = await readFile(new URL('../deploy/manager.html', import.meta.url))
  const pointer = join(state, 'current')
  let active
  try {
    active = await readFile(pointer, 'utf8')
    if (!/^[ab] [0-9a-f]{40}$/.test(active)) throw new Error('Invalid release pointer')
  } catch (error) {
    if (error.code !== 'ENOENT') throw error
  }

  let [slot, version] = active?.split(' ') ?? []
  let updating = false
  let result = 'idle'
  let checkedAt = null
  const manager = {
    files: await loadRelease(slot ? join(state, slot) : join(directory, 'dist')),
    handle,
  }
  return manager

  async function update() {
    const head = await git('ls-remote', '--exit-code', remote, 'refs/heads/' + branch)
    if (head.split('\t')[0] === version) return 'unchanged'

    // Always stage in the inactive slot, including after a failed or interrupted clone.
    const next = slot === 'a' ? 'b' : 'a'
    const directory = join(state, next)
    manager.previousAssets = undefined
    await rm(directory, { recursive: true, force: true })
    const source = join(state, 'source')
    const revision = await buildMain(remote, source, directory)
      .finally(() => rm(source, { recursive: true, force: true }))
    const files = await loadRelease(directory)

    // Commit on disk before switching the in-memory index. Open streams keep their file handles.
    await writeFile(pointer + '.new', next + ' ' + revision)
    await rename(pointer + '.new', pointer)
    slot = next
    version = revision
    // An already open tab may still need the preceding build's lazy 3D viewer.
    manager.previousAssets = new Map([...manager.files].filter(([url]) => url.startsWith('/assets/')))
    manager.files = files
    console.log('Activated roadbike release', version)
    return 'updated'
  }

  async function runUpdate() {
    updating = true
    try {
      result = await update()
    } catch (error) {
      result = 'failed'
      console.error('Roadbike update failed:', error.message)
    } finally {
      checkedAt = Date.now()
      updating = false
    }
  }

  function handle(request, response, path) {
    response.setHeader('Cache-Control', 'no-store')
    response.setHeader('X-Frame-Options', 'DENY')
    response.setHeader(
      'Content-Security-Policy',
      "default-src 'none'; img-src 'self'; connect-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'",
    )
    if (path === '/manager' || path === '/manager/') {
      if (request.method !== 'GET' && request.method !== 'HEAD') {
        return response.writeHead(405, { Allow: 'GET, HEAD' }).end()
      }
      return response.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }).end(page)
    }
    const action = path.slice('/manager/'.length)
    if (action !== 'setup' && action !== 'login' && !account.signedIn(request)) {
      return response.writeHead(401, { 'Content-Type': 'application/json' })
        .end(JSON.stringify({ setup: !account.username }))
    }
    if (action !== 'status') {
      if (request.method !== 'POST') return response.writeHead(405, { Allow: 'POST' }).end()
      // Cross-origin forms cannot set this header. No manager route enables CORS.
      const site = request.headers['sec-fetch-site']
      if (request.headers['x-roadbike-manager'] !== '1' || (site && site !== 'same-origin')) {
        return response.writeHead(403).end()
      }
      if (['setup', 'login', 'account', 'logout'].includes(action)) {
        return account.submit(request, response, action).catch((error) => {
          console.error('Manager account operation failed:', error.code)
          response.writeHead(500).end()
        })
      }
      if (action !== 'update') return response.writeHead(404).end()
      if (updating) return response.writeHead(409).end()
      runUpdate()
      return response.writeHead(202).end()
    }
    if (request.method !== 'GET' && request.method !== 'HEAD') {
      return response.writeHead(405, { Allow: 'GET, HEAD' }).end()
    }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({
      username: account.username,
      uptime: Math.floor(process.uptime()),
      rss: process.memoryUsage.rss(),
      version: version ?? null,
      updating, result, checkedAt,
    }))
  }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  await listen(await createManager())
}
