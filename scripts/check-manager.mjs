import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { randomBytes } from 'node:crypto'
import { once } from 'node:events'
import { copyFile, mkdir, mkdtemp, readFile, realpath, rm, stat, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test } from 'node:test'
import { setTimeout } from 'node:timers/promises'
import { pathToFileURL } from 'node:url'
import { createManager } from './manager.mjs'
import { createSite } from './server.mjs'

test('managed site with a local main branch', async (t) => {
  const dir = await mkdtemp(join(await realpath(tmpdir()), 'roadbike-'))
  t.after(() => rm(dir, { recursive: true, force: true }))
  const directory = join(dir, '站点 with spaces')
  const initial = join(directory, 'dist')
  const repo = join(dir, 'repo')
  const state = join(directory, 'data')
  await t.test('renders a systemd unit for the installation path from a different working directory', async () => {
    const deploy = join(directory, 'deploy')
    await mkdir(deploy, { recursive: true })
    for (const file of ['install-service.sh', 'roadbike.service']) {
      await copyFile(join('deploy', file), join(deploy, file))
    }
    const unit = execFileSync('bash', [join(deploy, 'install-service.sh'), '--print'], {
      cwd: dir, encoding: 'utf8',
    })
    assert(unit.includes('WorkingDirectory=' + directory + '\n'))
    assert(unit.includes('ReadWritePaths="' + state + '"'))
    assert.doesNotMatch(unit, /^StateDirectory=/m)
  })
  for (const folder of [initial, join(repo, 'public')]) {
    for (const name of ['models', 'previews']) {
      await mkdir(join(folder, name), { recursive: true })
    }
    await writeFile(join(folder, 'models/bike.glb'), 'model')
    await writeFile(join(folder, 'previews/bike.webp'), 'poster')
  }
  await mkdir(join(initial, 'assets'))
  await writeFile(join(initial, 'index.html'),
    '<script src="/assets/old.js"></script><link href="/assets/old.css">')
  await writeFile(join(initial, 'assets/old.js'), 'old')
  await writeFile(join(initial, 'assets/old.css'), 'body {}')
  await copyFile('package-lock.json', join(repo, 'package-lock.json'))
  await writeFile(join(repo, 'index.html'), '<script type="module" src="/main.ts"></script>')
  await writeFile(join(repo, 'style.css'), 'body { color: red }')
  await writeFile(join(repo, 'main.ts'), 'import "./style.css"; console.log("new version")')
  const git = (...args) => execFileSync('git', [
    '-c', 'user.name=Test', '-c', 'user.email=test@example.com', '-c', 'commit.gpgsign=false', ...args,
  ], { cwd: repo, encoding: 'utf8' }).trim()
  git('init', '-q', '-b', 'main')
  git('add', '.')
  git('commit', '-qm', 'first')
  git('switch', '-qc', 'unrelated')

  async function start() {
    const server = await createSite(await createManager({ directory, remote: pathToFileURL(repo).href }))
    server.listen(0, '127.0.0.1')
    await once(server, 'listening')
    t.after(() => server.close())
    return 'http://127.0.0.1:' + server.address().port
  }

  let base = await start()
  const headers = { 'X-Roadbike-Manager': '1' }
  const post = (action, fields) => fetch(base + '/manager/' + action, {
    method: 'POST', headers, body: new URLSearchParams(fields),
  })
  const status = async () => (await fetch(base + '/manager/status', { headers })).json()
  const saveSession = (response) => {
    assert.equal(response.status, 204)
    const cookie = response.headers.get('set-cookie')
    assert.match(cookie, /HttpOnly; Secure; SameSite=Strict/)
    headers.Cookie = cookie.split(';')[0]
  }
  const credentials = { username: 'owner', password: randomBytes(20).toString('hex') }
  const replacement = { username: 'manager2', password: randomBytes(20).toString('hex') }
  async function asset() {
    const html = await (await fetch(base)).text()
    const path = html.match(/src="(\/assets\/[^"]+.js)"/)[1]
    return (await fetch(base + path)).text()
  }
  async function waitForUpdate(result) {
    for (let i = 0; i < 400; i++) {
      const data = await status()
      if (!data.updating) {
        assert.equal(data.result, result)
        return data
      }
      await setTimeout(25)
    }
    assert.fail('Update did not finish')
  }

  await t.test('requires the server setup code, persists only a hash and consumes the code', async () => {
    assert.equal(await asset(), 'old')
    const code = (await readFile(join(state, 'setup-code'), 'utf8')).trim()
    assert.equal((await fetch(base + '/data/setup-code')).status, 404)
    const page = await fetch(base + '/manager')
    assert.equal(page.headers.get('cache-control'), 'no-store')
    assert(!(await page.text()).includes(code))
    assert.deepEqual(await status(), { setup: true })
    assert.equal((await post('update')).status, 401)
    assert.equal((await post('setup', { ...credentials, current: 'wrong' })).status, 401)
    assert.equal((await post('setup', credentials)).status, 429)
    await setTimeout(1550)
    const setup = { ...credentials, current: code }
    assert.equal((await post('setup', { ...setup, password: 'weak' })).status, 400)
    saveSession(await post('setup', setup))
    assert.equal((await post('setup', setup)).status, 409)
    await assert.rejects(readFile(join(state, 'setup-code')), { code: 'ENOENT' })
    assert(!(await readFile(join(state, 'account.json'), 'utf8')).includes(credentials.password))
    assert.equal((await fetch(base + '/data/account.json')).status, 404)
    assert.equal((await status()).username, credentials.username)
    assert.equal((await fetch(base + '/manager/update', {
      method: 'POST', headers: { Cookie: headers.Cookie },
    })).status, 403)
  })

  await t.test('changes credentials, revokes sessions and supports logging out', async () => {
    const oldSession = headers.Cookie
    saveSession(await post('account', { ...replacement, current: credentials.password }))
    assert.equal((await fetch(base + '/manager/status', { headers: { Cookie: oldSession } })).status, 401)
    assert.equal((await post('logout')).status, 204)
    assert.deepEqual(await status(), { setup: false })
    assert.equal((await post('login', credentials)).status, 401)
    await setTimeout(1550)
    saveSession(await post('login', replacement))
  })

  await t.test('keeps a browser that signed in before usable while guesses elsewhere are throttled', async () => {
    const attempt = (fields, cookie) => fetch(base + '/manager/login', {
      method: 'POST',
      headers: { 'X-Roadbike-Manager': '1', ...(cookie && { Cookie: cookie }) },
      body: new URLSearchParams(fields),
    })
    const login = await attempt(replacement)
    saveSession(login)
    const issued = login.headers.getSetCookie().find((item) => item.startsWith('roadbike_device='))
    assert.match(issued, /HttpOnly; Secure; SameSite=Strict; Max-Age=15552000$/)
    const trusted = issued.split(';')[0]
    assert(!(await readFile(join(state, 'account.json'), 'utf8')).includes(trusted.split('=')[1]))
    const wrong = { ...replacement, password: randomBytes(20).toString('hex') }
    // A stranger's wrong guess holds back other unknown browsers, including
    // a made-up device cookie, but not this one.
    assert.equal((await attempt(wrong)).status, 401)
    assert.equal((await attempt(replacement)).status, 429)
    assert.equal((await attempt(replacement, 'roadbike_device=forged')).status, 429)
    const again = await attempt(replacement, trusted)
    saveSession(again)
    assert.equal(again.headers.getSetCookie()[1].split(';')[0], trusted)
    // Its own wrong guess still pauses it.
    assert.equal((await attempt(wrong, trusted)).status, 401)
    assert.equal((await attempt(replacement, trusted)).status, 429)
    await setTimeout(1550)
    saveSession(await attempt(replacement, trusted))
  })

  await t.test('builds main, rejects concurrent updates and keeps account and version on restart', async () => {
    const responses = await Promise.all([post('update'), post('update')])
    assert.deepEqual(responses.map((r) => r.status).sort(), [202, 409])
    const data = await waitForUpdate('updated')
    assert.equal(data.version, git('rev-parse', 'main'))
    assert.equal((await fetch(base + '/data/current')).status, 404)
    await assert.rejects(stat(join(state, 'source')), { code: 'ENOENT' })
    assert.match(await asset(), /new version/)
    assert.equal(await (await fetch(base + '/assets/old.js')).text(), 'old')
    base = await start()
    assert.deepEqual(await status(), { setup: false })
    saveSession(await post('login', replacement))
    assert.equal((await status()).version, data.version)
    assert.equal((await post('update')).status, 202)
    await waitForUpdate('unchanged')
  })

  await t.test('keeps serving the previous release after a bad build and recovers', async () => {
    git('switch', '-q', 'main')
    await writeFile(join(repo, 'main.ts'), 'import "./missing.js"')
    git('commit', '-qam', 'broken import')
    assert.equal((await post('update')).status, 202)
    const data = await waitForUpdate('failed')
    assert.equal(data.version, git('rev-parse', 'HEAD~1'))
    assert.match(await asset(), /new version/)
    await writeFile(join(repo, 'main.ts'), 'import "./style.css"; console.log("recovered")')
    git('commit', '-qam', 'fix')
    assert.equal((await post('update')).status, 202)
    await waitForUpdate('updated')
    assert.match(await asset(), /recovered/)
    await writeFile(join(repo, 'package-lock.json'), '{}')
    git('commit', '-qam', 'different lock')
    assert.equal((await post('update')).status, 202)
    await waitForUpdate('failed')
    assert.match(await asset(), /recovered/)
  })
})
