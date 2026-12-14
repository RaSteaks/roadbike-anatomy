import { randomBytes, scrypt, timingSafeEqual } from 'node:crypto'
import { readFile, rename, rm, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { promisify } from 'node:util'

const derive = promisify(scrypt)
const cookie = 'roadbike_session='
const flags = '; Path=/manager; HttpOnly; Secure; SameSite=Strict'

// Keep password hashing off the HTTP thread and bound memory on a shared host.
function hashPassword(password, salt) {
  return derive(password, salt, 64, { N: 32768, r: 8, p: 3, maxmem: 48 * 1024 * 1024 })
}

export async function createAccount(state) {
  const file = join(state, 'account.json')
  const codeFile = join(state, 'setup-code')
  let account
  let code
  try {
    account = JSON.parse(await readFile(file, 'utf8'))
  } catch (error) {
    if (error.code !== 'ENOENT') throw error
    // Only an operator with server access can claim the first account.
    code = randomBytes(24).toString('hex')
    await writeFile(codeFile, code + '\n', { mode: 0o600 })
  }
  let session
  let busy = false
  let retryAfter = 0

  function signedIn(request) {
    return session && session.expires > Date.now() &&
      request.headers.cookie?.split(/;\s*/).includes(cookie + session.token)
  }

  async function submit(request, response, action) {
    if (action === 'logout') {
      session = undefined
      response.setHeader('Set-Cookie', cookie + flags + '; Max-Age=0')
      return response.writeHead(204).end()
    }
    if (Number(request.headers['content-length']) > 4096) return response.writeHead(413).end()
    const chunks = []
    let length = 0
    for await (const chunk of request) {
      length += chunk.length
      if (length > 4096) return response.writeHead(413).end()
      chunks.push(chunk)
    }
    const fields = new URLSearchParams(Buffer.concat(chunks).toString())
    const username = fields.get('username')?.trim()
    const password = fields.get('password') ?? ''
    const current = fields.get('current') ?? ''
    if (!username || password.length > 128 || !password) return response.writeHead(400).end()

    // Serialize the check and write so two first-time submissions cannot both win.
    if (busy || Date.now() < retryAfter) return response.writeHead(429).end()
    const needsSetup = !account
    if ((action === 'setup') !== needsSetup) return response.writeHead(409).end()
    busy = true
    try {
      let valid
      if (action === 'setup') {
        valid = current === code
      } else {
        const hash = await hashPassword(action === 'login' ? password : current, account.salt)
        valid = timingSafeEqual(hash, Buffer.from(account.hash, 'hex')) &&
          (action !== 'login' || username === account.username)
      }
      if (!valid) {
        retryAfter = Date.now() + 1500
        return response.writeHead(401).end()
      }
      if (action !== 'login') {
        if (!/^[\p{L}\p{N}_.-]{3,32}$/u.test(username) || password.length < 12) {
          return response.writeHead(400).end()
        }
        const salt = randomBytes(16).toString('hex')
        const hash = await hashPassword(password, salt)
        const next = { username, salt, hash: hash.toString('hex') }
        await writeFile(file + '.new', JSON.stringify(next), { mode: 0o600 })
        await rename(file + '.new', file)
        account = next
        code = undefined
        await rm(codeFile, { force: true })
      }
      // One administrator, one live session. Re-login or credential changes revoke the old cookie.
      session = { token: randomBytes(32).toString('hex'), expires: Date.now() + 12 * 3600_000 }
      response.setHeader('Set-Cookie', cookie + session.token + flags + '; Max-Age=43200')
      response.writeHead(204).end()
    } finally {
      busy = false
    }
  }

  return {
    signedIn,
    submit,
    get username() { return account?.username },
  }
}
