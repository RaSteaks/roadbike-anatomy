// npm test uses only a temporary Vite listener and an isolated headless Firefox profile.
import assert from 'node:assert/strict'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { constants, gunzipSync, gzipSync } from 'node:zlib'
import { checkBuild } from './smoke-build.mjs'
import { checkRimFrames } from './check-rim-frames.mjs'
import { checkTips } from './check-tips.mjs'
import { checkViewer } from './check-viewer.mjs'
import { checkCadenceUI } from './check-cadence-ui.mjs'
import { firefox } from 'playwright'
import { createServer } from 'vite'

const dir = 'qa'
await mkdir(dir + '/factor', { recursive: true })
await mkdir(dir + '/hub', { recursive: true })
await mkdir(dir + '/anatomy', { recursive: true })
// Serve under a project path so root-relative model and preview URLs fail as on GitHub Pages.
const base = '/roadbike-anatomy/'
const resumeBike = Promise.withResolvers()
const bike = await readFile('public/models/bike.glb')
const compressed = gzipSync(bike)
const split = Math.floor(compressed.length / 2)
const server = await createServer({
  base,
  server: { host: '127.0.0.1', port: 0 },
  logLevel: 'error',
  plugins: [{
    name: 'slow-gzip-bike',
    configureServer(server) {
      server.middlewares.use(base + 'models/bike.glb', (req, res, next) => {
        if (!req.headers['x-test-gzip']) return next()
        res.writeHead(200, {
          'Content-Type': 'model/gltf-binary',
          'Content-Encoding': 'gzip',
          'Content-Length': compressed.length,
        })
        res.write(compressed.subarray(0, split))
        resumeBike.promise.then(() => res.end(compressed.subarray(split)))
      })
    },
  }],
})
await server.listen()
const url = server.resolvedUrls.local[0]
const browser = await firefox.launch({
  headless: true,
  firefoxUserPrefs: { 'webgl.force-enabled': true },
})
// Most checks start as returning visitors so the first-visit guide stays
// closed; the storage-blocked profile below covers a first visit.
const openPage = browser.newPage.bind(browser)
browser.newPage = async (options) => {
  const page = await openPage(options)
  await page.addInitScript(() => localStorage.setItem('guide', '1'))
  return page
}
const log = []
const errors = []
const measurements = {}
async function check(page, label) {
  await page.locator('#drawing canvas').waitFor({ timeout: 15000 })
  await page.locator('#status').waitFor({ state: 'hidden', timeout: 12000 })
  await page.evaluate(
    () =>
      new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(() => resolve()))),
  )
  assert(
    await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
    label + ' width',
  )
  log.push(label)
  console.log(label)
}
async function shot(page, name) {
  await page.screenshot({ path: dir + '/' + name + '.png' })
}
async function hangerColors(page) {
  // Sample the composited drawing only, excluding the orange directory icons.
  const png = await page.locator('#drawing canvas').screenshot()
  return page.evaluate(async (base64) => {
    const image = new Image()
    image.src = 'data:image/png;base64,' + base64
    await image.decode()
    const ctx = new OffscreenCanvas(image.width, image.height).getContext('2d')
    ctx.drawImage(image, 0, 0)
    const pixels = ctx.getImageData(0, 0, image.width, image.height).data
    let stroke = 0
    let tint = 0
    for (let i = 0; i < pixels.length; i += 4) {
      const r = pixels[i]
      const g = pixels[i + 1]
      const b = pixels[i + 2]
      if (r > 210 && g < 140 && b < 95) stroke++
      else if (r > g + 15 && r > b + 10) tint++
    }
    return { stroke, tint }
  }, png.toString('base64'))
}
async function run(width, height, scheme) {
  const mobile = width < 900
  const page = await browser.newPage({
    viewport: { width, height },
    colorScheme: scheme,
    reducedMotion: 'reduce',
    hasTouch: mobile,
  })
  const files = []
  page.on('pageerror', (error) => errors.push(String(error)))
  page.on('response', (response) => {
    if (response.url().endsWith('.glb')) files.push(response.url().split('/').at(-1))
    if (response.status() >= 400) errors.push(response.status() + ' ' + response.url())
  })
  const name = width + '-' + scheme
  try {
    await page.goto(url)
    await check(page, name + ' assembled')
    assert.deepEqual(files, ['bike.glb'])
    assert.equal(await page.getAttribute('html', 'data-theme'), scheme)
    assert.equal(await page.locator('.labels .label:visible').count(), 6, 'all six systems are named')
    await shot(page, name)
    if (name === '1440-light') {
      await page.setViewportSize({ width: 1024, height: 768 })
      await check(page, 'compact desktop labels')
      assert.equal(await page.locator('.labels .label:visible').count(), 6)
      await page.hover('.label[data-id=wheelset]')
      assert.match(await page.innerText('.label[data-id=wheelset]'), /轮圈、辐条/)
      await page.setViewportSize({ width, height })
      await check(page, 'desktop labels restored')
      const box = await page.locator('#drawing canvas').boundingBox()
      // Look for the top of the front tyre in a narrow band, allowing for GPU rounding.
      for (let y = 0.36; y < 0.49; y += 0.004) {
        await page.mouse.move(box.x + box.width * 0.783, box.y + box.height * y)
        if (await page.locator('.hover').isVisible()) break
      }
      assert.equal(await page.locator('.hover b').textContent(), '轮组')
      await page.mouse.down()
      await page.mouse.up()
      assert.equal(await page.textContent('h1'), '轮组')
      await page.click('#demo')
      await check(page, 'L2 wheelset and 3D selection')
      await shot(page, 'wheelset')
      await page.click('.brand')
      await check(page, 'overview restored')

      // Click lifts a part out, the same part again opens it, empty space steps back.
      const tip = () =>
        page.evaluate(() => {
          const hover = document.querySelector('.hover')
          return !hover.hidden && hover.querySelector('b')?.textContent
        })
      async function find(label, x0, x1, y0, y1) {
        for (let y = y0; y <= y1; y += 0.016)
          for (let x = x0; x <= x1; x += 0.016) {
            await page.mouse.move(box.x + box.width * x, box.y + box.height * y)
            if ((await tip()) === label) return
          }
        throw new Error('no ' + label + ' on the drawing')
      }
      async function empty() {
        for (const [fx, fy] of [
          [0.04, 0.5],
          [0.96, 0.5],
          [0.5, 0.03],
          [0.04, 0.85],
        ]) {
          const [x, y] = [box.x + box.width * fx, box.y + box.height * fy]
          await page.mouse.move(x, y)
          const bare = await page.evaluate(
            ([x, y]) => document.elementFromPoint(x, y).tagName === 'CANVAS',
            [x, y],
          )
          if (bare && !(await tip())) return page.mouse.click(x, y)
        }
        throw new Error('no empty point on the drawing')
      }
      await find('后拨', 0.1, 0.45, 0.45, 0.8)
      // Lifting a part downloads its detail scene before it is opened.
      const prefetch = page.waitForResponse((r) => r.url().endsWith('/rear-derailleur.glb'))
      await page.mouse.down()
      await page.mouse.up()
      await prefetch
      await check(page, 'lifted rear derailleur')
      assert.equal(await page.textContent('h1'), '后拨')
      const rearPanel = await page.innerText('#panel')
      assert.match(rearPanel, /RD-R9250 · Di2 12 速/)
      assert.match(rearPanel, /11T \/ 11T/)
      assert.match(rearPanel, /导轮架与张紧弹簧/)
      assert.doesNotMatch(rearPanel, /尾钩 \/ Full Mount|导轮架与离合器/)
      assert.equal(await page.textContent('#level'), '已跳出')
      assert.match(await page.textContent('.pop'), /后拨.*拆开/)
      await shot(page, 'lift-rear-derailleur')
      await find('后拨 · 再点拆开', 0.3, 0.7, 0.3, 0.7)
      await page.mouse.down()
      await page.mouse.up()
      await check(page, 'opened rear derailleur')
      assert.equal(await page.textContent('#level'), '已拆开')
      assert.equal(await page.textContent('output'), '83%')
      assert.equal(await page.textContent('#back'), '合拢后拨')
      // The opened part first closes up in its own scene, then goes back on the bike.
      await empty()
      await page.waitForFunction(() => document.querySelector('output').textContent === '0%')
      await check(page, 'empty click closes up the detail')
      assert.equal(await page.textContent('#level'), '细节模型')
      assert.equal(await page.textContent('#back'), '放回车上')
      await page.click('#back')
      await check(page, 'back button leaves the detail')
      assert.equal(await page.textContent('#level'), '已跳出')
      assert.equal(await page.textContent('h1'), '后拨')
      assert.equal(await page.textContent('#back'), '回到整车')
      await page.keyboard.press('Escape')
      await check(page, 'Escape returns to the bike')
      assert.equal(await page.textContent('#title'), '整车视图')
      assert(await page.locator('#back').isHidden(), 'nothing to step back from on the bike')
      await find('车架组', 0.4, 0.75, 0.3, 0.5)
      await page.mouse.down()
      await page.mouse.up()
      await page.click('.pop [data-explode]')
      await check(page, 'chip opens the frameset')
      assert.equal(await page.textContent('output'), '72%')
      assert.equal(await page.textContent('#back'), '合拢车架组')
      assert(await page.locator('.pop').isHidden(), 'hide the reusable chip once the group is open')
      await empty()
      await empty()
      await check(page, 'empty clicks close and drop the group')
      assert.equal(await page.textContent('#title'), '整车视图')

      const narrow = (await page.locator('#drawing').boundingBox()).width
      await page.click('#wide')
      await check(page, 'side panels folded')
      assert(await page.locator('#tree').isHidden())
      assert((await page.locator('#drawing').boundingBox()).width > narrow * 1.5)
      await page.click('#wide')
      await check(page, 'side panels restored')
      assert(await page.locator('#tree').isVisible())
    }
    await page.click('#demo')
    await page.waitForFunction(() => document.querySelector('output').value === '100%')
    assert((await page.locator('.label').count()) >= 5)
    await check(page, name + ' exploded')
    if (scheme === 'light') await shot(page, name + '-exploded')
    await page.click('#demo')
    async function tree(id) {
      if (mobile) await page.click('#menu')
      await page.click('#tree [data-id="' + id + '"]')
    }
    if (scheme === 'dark') {
      await tree('frameset')
      await tree('hanger')
      await check(page, name + ' hanger selection')
      await shot(page, name + '-hanger')
      const selected = await hangerColors(page)
      assert(selected.stroke > 500 && selected.tint > 5000, 'distinct outline and shaded hanger')
      if (!mobile) {
        const box = await page.locator('#drawing canvas').boundingBox()
        // Aim at the chainstay below the lockring, clear of the relieved dropout.
        await page.mouse.move(box.x + box.width * 0.82, box.y + box.height * 0.48)
        assert.equal(await page.locator('.hover b').textContent(), '车架')
        const hovered = await hangerColors(page)
        assert(
          Math.abs(hovered.stroke - selected.stroke) < selected.stroke * 0.15,
          'hover keeps the outline on the hanger without outlining the frame',
        )
      }
      await page.click('.brand')
      assert((await hangerColors(page)).stroke < 50, 'overview clears the selected outline')
    }
    await tree('wheelset')
    if (scheme === 'dark') {
      assert.equal(await page.locator('#tree .level2[data-id^=hub]').count(), 1)
      assert.equal(await page.locator('#panel .parts [data-id^=hub]').count(), 1)
      await tree('hub')
      if (mobile) await page.click('#menu')
      const pawl = page.getByRole('button', { name: '花鼓子目录' })
      const ring = page.locator('#tree [data-id=pawl-ring]')
      assert(await ring.isVisible())
      await pawl.click()
      assert.equal(await pawl.getAttribute('aria-expanded'), 'false')
      assert(await ring.isHidden())
      await pawl.click()
      assert.equal(await pawl.getAttribute('aria-expanded'), 'true')
      assert(await ring.isVisible())

      const wheelset = page.getByRole('button', { name: '轮组子目录' })
      await wheelset.click()
      assert(await pawl.isHidden())
      assert.equal(await page.textContent('h1'), '花鼓')
      await wheelset.click()
      assert(await ring.isVisible())
      if (mobile) await page.click('#close')
      await check(page, name + ' directory collapse and reopen')
    }
    await tree('hub')
    assert.equal(await page.textContent('h1'), '花鼓')
    if (mobile) await page.click('#handle')
    assert.equal(await page.getAttribute('#panel .primary', 'data-system'), '176d')
    if (name === '1440-light' || name === '390-dark') {
      if (mobile) await page.click('#handle')
      await check(page, name + ' Zipp 303 S rear hub')
      await shot(page, 'hub/' + name + '-rear')
      await page.click('[data-wheel=front]')
      assert.equal(await page.textContent('h1'), '前花鼓')
      await check(page, name + ' front hub')
      await page.click('[data-wheel=rear]')
      if (mobile) await page.click('#handle')
      await page.click('#panel [data-system=shimano]')
      await check(page, name + ' Shimano C36 exploded')
      assert.equal(await page.locator('#tree .level2[data-id^=hub]').count(), 1)
      assert.equal(await page.locator('#tree [data-id=shimano-axle]').count(), 1)
      assert.equal(await page.locator('#tree [data-id=pawl-ring]').count(), 0)
      await shot(page, 'hub/' + name + '-shimano')
      for (const [system, expected] of [
        ['shimano', /DIRECT ENGAGEMENT/],
        ['enve', /6°/],
        ['176d', /36 = 10°/],
        ['zr1', /66 ≈ 5.45°/],
        ['onyx', /无固定齿距/],
      ]) {
        await page.selectOption('[data-hub-system]', system)
        await check(page, name + ' ' + system + ' model')
        assert.match(await page.innerText('.equation'), expected)
        if (system === 'shimano') {
          assert.match(await page.innerText('#panel'), /HG L2/)
          assert.equal(await page.locator('[data-teeth], [data-hub-freehub]').count(), 0)
        }
        if (system === 'enve') {
          for (const [count, angle] of [
            [100, '3.6°'],
            [80, '4.5°'],
            [40, '9°'],
            [60, '6°'],
          ]) {
            await page.click('[data-teeth="' + count + '"]')
            assert((await page.innerText('.equation')).includes(angle))
          }
        }
        await page.click('[data-clip=mech_coast]')
        await check(page, name + ' ' + system + ' coasting')
        if (system === 'onyx') assert.equal(await page.locator('[data-hub-phase]').count(), 0)
        else {
          const before = await page.locator('#drawing canvas').screenshot()
          await page.click('[data-hub-step="2"]')
          const after = await page.locator('#drawing canvas').screenshot()
          assert(!before.equals(after), system + ' changes pose')
          if (system === 'zr1') {
            assert.match(await page.innerText('[data-hub-caption]'), /蓝色三爪落座/)
            assert.equal(await page.innerText('[data-hub-angle]'), '已转 5.45°')
          }
        }
        const canvas = await page.locator('#drawing').boundingBox()
        const lesson = await page.locator('.hub-panel').boundingBox()
        assert(
          canvas.x >= lesson.x + lesson.width - 1 || canvas.y >= lesson.y + lesson.height - 1,
          'unobscured drawing',
        )
        await shot(page, 'hub/' + name + '-' + system + '-coast')
        await page.click('[data-clip=mech_drive]')
        await check(page, name + ' ' + system + ' driving')
        if (system === 'shimano') await shot(page, 'hub/' + name + '-shimano-drive')
        await page.click('[data-hub-action=play]')
        assert.equal(await page.innerText('[data-hub-action=play]'), '暂停')
      }
      // Hold the first EXP download until the visitor has used the controls.
      const detail = '**/detail/hub-dt-ratchet.glb'
      const gate = Promise.withResolvers()
      await page.route(
        detail,
        async (route) => {
          await gate.promise
          await route.continue()
        },
        { times: 1 },
      )
      const pending = page.waitForRequest(detail)
      try {
        await page.selectOption('[data-hub-system]', 'exp')
        await pending
        if (mobile) await page.locator('#slider').press('End')
        else {
          await page.click('[data-clip=mech_coast]')
          await page.click('[data-hub-step="2"]')
        }
      } finally {
        gate.resolve()
      }
      await check(page, name + ' controls during model download')
      if (mobile) assert.equal(await page.textContent('output'), '100%')
      else {
        assert.equal(await page.getAttribute('.hub-panel', 'data-mode'), 'coast')
        assert.equal(await page.getAttribute('[data-hub-step="2"]', 'aria-pressed'), 'true')
        assert.equal(await page.textContent('output'), '0%')
      }
    } else await page.click('#panel [data-system=exp]')
    await check(page, name + ' hub')
    assert(files.includes('hub-dt-ratchet.glb'))
    for (const [teeth, angle] of [
      [18, '20°'],
      [36, '10°'],
      [54, '6.67°'],
    ]) {
      await page.click('[data-teeth="' + teeth + '"]')
      assert((await page.textContent('.equation')).includes(angle))
      if (teeth === 18) {
        assert.equal(await page.inputValue('[data-hub-system]'), 'classic')
        if (name === '1440-light') {
          await page.click('[data-clip=mech_coast]')
          await page.click('[data-hub-step="2"]')
          await check(page, 'classic opposed springs')
          await shot(page, 'hub/classic-coast')
        }
        await page.selectOption('[data-hub-system]', 'exp')
      }
    }
    await page.selectOption('[data-hub-freehub]', 'XDR')
    await page.selectOption('[data-hub-freehub]', 'N3W')
    for (const clip of ['mech_coast', 'mech_drive']) {
      await page.click('[data-clip="' + clip + '"]')
      await check(page, name + ' ' + clip)
      assert.equal(await page.getAttribute('[data-clip="' + clip + '"]', 'aria-pressed'), 'true')
      if (clip === 'mech_coast' && scheme === 'light') {
        await page.click('[data-hub-step="2"]')
        assert.match(await page.innerText('[data-hub-caption]'), /压缩最深/)
        await shot(page, name + '-coast')
        await page.click('[data-hub-action=loop]')
        await page.waitForFunction(
          () => document.querySelector('[data-hub-phase]').valueAsNumber < 0.5,
        )
        if (!mobile) {
          await page.click('#directory [data-library]')
          const frozen = await page.inputValue('[data-hub-phase]')
          await page.evaluate(async () => {
            for (let i = 0; i < 5; i++) await new Promise(requestAnimationFrame)
          })
          assert.equal(await page.inputValue('[data-hub-phase]'), frozen, 'hidden hub stays still')
          await page.click('#library [data-return]')
          await page.waitForFunction(
            (previous) => document.querySelector('[data-hub-phase]').value !== previous,
            frozen,
          )
          await check(page, 'returning from documents resumes the hub')
        }
        await page.click('[data-hub-step="3"]')
        assert.equal(await page.innerText('[data-hub-angle]'), '已转 6.67°')
        assert.equal(await page.getAttribute('[data-hub-action=loop]', 'aria-pressed'), 'false')
        await page.click('[data-hub-action=play]')
        await page.waitForFunction(
          () => document.querySelector('[data-hub-phase]').valueAsNumber > 0.1,
        )
        await page.click('[data-hub-action=play]')
        assert.match(await page.innerText('[data-hub-action=play]'), /继续/)
        await check(page, name + ' hub crest, continuous and single-pitch playback')
      }
      if (clip === 'mech_drive' && name === '1440-light') {
        measurements.driveRaf = await page.evaluate(async () => {
          const frames = []
          for (let i = 0; i < 65; i++)
            frames.push(await new Promise((resolve) => requestAnimationFrame(resolve)))
          return Math.round(600000 / (frames[64] - frames[4])) / 10
        })
      }
    }
    await page.click('.equation')
    assert((await page.textContent('h1')).includes('棘轮齿'))
    await page.click('#theme')
    assert.notEqual(await page.getAttribute('html', 'data-theme'), scheme)
    await page.keyboard.press('/')
    await page.keyboard.type('chain')
    await page.keyboard.press('Enter')
    assert.equal(await page.textContent('h1'), '链条')
    await check(page, name + ' search')
    if (!mobile && scheme === 'light') {
      for (const [id, clip] of [
        ['chain'],
        ['cassette'],
        ['rim-brake', 'mech_rim_brake'],
        ['brake-cable'],
        ['thru-axle', 'mech_qr'],
        ['caliper', 'mech_brake'],
        ['cable-caliper', 'mech_cable_disc'],
        ['shifter'],
        ['front-derailleur'],
        ['crankset'],
        ['rear-derailleur', 'mech_shift'],
        ['headset'],
        ['rim'],
        ['tube-valve'],
        ['saddle'],
        ['pedals', 'mech_clip'],
        ['hub'],
      ]) {
        await page.locator('#search').fill(id)
        await page.click('#results [data-id="' + id + '"]')
        await page.click('#panel .primary[data-enter]')
        await check(page, name + ' ' + id)
        if (id === 'tube-valve') {
          await shot(page, 'valves')
          for (const label of ['内胎气嘴', '真空气嘴', '管胎气嘴', '并排对照']) {
            await page.locator('#mechanism').getByRole('button', { name: label, exact: true }).click()
            await check(page, label)
            assert.equal(await page.textContent('h1'), label === '并排对照' ? '内胎、气嘴与补胎液' : label)
          }
        }
        if (clip) {
          await page.click('[data-clip="' + clip + '"]')
          await check(page, name + ' ' + clip)
          await shot(page, clip)
        }
      }
      assert.equal(new Set(files).size, 22)
    }
  } catch (error) {
    await shot(page, name + '-failure')
    throw error
  } finally {
    await page.close()
  }
}
try {
  // Pause halfway through the compressed response. The decoded GLB is already
  // larger than Content-Length here, so clamping a wrong percentage would fail.
  const loading = await browser.newPage({ extraHTTPHeaders: { 'x-test-gzip': '1' } })
  const files = []
  loading.on('request', (request) => {
    if (/\/bike\.(glb|png|webp)$/.test(request.url())) files.push(new URL(request.url()).pathname)
  })
  try {
    await loading.goto(url, { waitUntil: 'domcontentloaded' })
    await loading.locator('#poster').evaluate((img) => img.decode())
    const partial = gunzipSync(compressed.subarray(0, split), { finishFlush: constants.Z_SYNC_FLUSH })
    const expected = Math.floor(100 * partial.length / bike.length)
    await loading.getByText('载入模型 ' + expected + '%', { exact: true }).waitFor({ timeout: 10000 })
    assert.equal(await loading.getByRole('progressbar').evaluate((bar) => bar.value), expected)
    await shot(loading, 'loading-poster')
    resumeBike.resolve()
    await check(loading, 'gzip progress and WebP poster')
    assert.deepEqual(files, [base + 'previews/bike.webp', base + 'models/bike.glb'])
    const early = await loading.evaluate(() => {
      const resources = performance.getEntriesByType('resource')
      const model = resources.find((r) => r.name.endsWith('/bike.glb'))
      const viewer = resources.find((r) => r.name.includes('/scene/viewer.ts'))
      return model.startTime <= viewer.responseEnd
    })
    assert(early, 'bike starts downloading before the viewer script finishes')
  } finally {
    resumeBike.resolve()
    await loading.close()
  }
  await checkViewer(browser, url, check, shot, errors)
  await checkTips(browser, url, check, shot, errors)
  await checkCadenceUI(browser, url, check, shot, errors)
  await checkRimFrames(browser, url, check, shot, errors)
  await checkBuild(browser, url, check, shot, errors)
  await checkBuild(browser, url, check, shot, errors, true)
  for (const width of [1440, 390])
    for (const scheme of ['light', 'dark']) await run(width, width === 1440 ? 900 : 844, scheme)
  await run(360, 780, 'light')
  const normal = await browser.newPage({
    viewport: { width: 1280, height: 800 },
    reducedMotion: 'no-preference',
  })
  normal.on('pageerror', (error) => errors.push(String(error)))
  await normal.goto(url)
  await check(normal, 'normal motion')
  assert(await normal.locator('#guide').isHidden(), 'guide stays closed for returning visitors')
  const heading = await normal.textContent('h1')
  await normal.click('#help')
  await normal.locator('#guide .guide-start').waitFor()
  await shot(normal, 'guide')
  await normal.keyboard.press('Escape')
  await normal.locator('#guide').waitFor({ state: 'hidden' })
  assert.equal(await normal.textContent('h1'), heading, 'Escape closes only the guide')
  await normal.click('#demo')
  // Moving a named part should not drop keyboard focus as the drawing updates.
  const frameLabel = normal.locator('.label[data-id=frameset]')
  await frameLabel.focus()
  await normal.waitForFunction(() => document.querySelector('output').value === '100%')
  assert(await frameLabel.evaluate((label) => label === document.activeElement))
  await normal.locator('#slider').press('Home')
  await normal.waitForFunction(() => document.querySelector('output').value === '0%')
  await normal.locator('#tree [data-id=wheelset]').focus()
  await normal.keyboard.press('ArrowRight')
  await normal.keyboard.press('ArrowDown')
  await normal.keyboard.press('Enter')
  assert.equal(await normal.textContent('h1'), '轮圈')
  // The row's explode action precedes its disclosure button.
  await normal.keyboard.press('Tab')
  assert(await normal.locator('#tree [data-open=rim]:focus').count())
  await normal.keyboard.press('Tab')
  assert(await normal.locator('#tree [data-branch=rim]:focus').count())
  await normal.keyboard.press('ArrowLeft')
  assert(await normal.locator('#tree [data-id=rim-bed]').isHidden())
  await normal.keyboard.press('ArrowRight')
  assert(await normal.locator('#tree [data-id=rim-bed]').isVisible())
  await check(normal, 'slider and keyboard')
  await normal.locator('#search').fill('DURA-ACE C36')
  await normal.keyboard.press('Enter')
  await check(normal, 'Shimano search')
  assert.equal(await normal.inputValue('[data-hub-system]'), 'shimano')
  await normal.click('[data-clip=mech_coast]')
  await normal.click('[data-hub-step="2"]')
  await check(normal, '1280px coast panel')
  const model = await normal.locator('#drawing').boundingBox()
  const controls = await normal.locator('.hub-panel').boundingBox()
  assert(model.x >= controls.x + controls.width, 'medium desktop reserves space for controls')
  await normal.click('#wide')
  await normal.waitForFunction(() => !document.querySelector('#app').getAnimations().length)
  await normal.fill('#search', 'CP Record 13')
  await normal.keyboard.press('Enter')
  await normal.waitForFunction(() => {
    const link = document.querySelector('#panel .road-lineup a:focus')
    if (!link || document.querySelector('#app').getAnimations().length) return false
    const rect = link.getBoundingClientRect()
    return document.elementFromPoint(rect.x + rect.width / 2, rect.y + rect.height / 2) === link
  })
  await check(normal, 'chart remains on screen after the panels expand')
  // Search groups its results; a model number lands on its row in the
  // part's brand-and-tier ladder, and a symptom finds the part that explains it.
  await normal.fill('#search', 'RD-R8150')
  assert.equal(await normal.textContent('#results .result-group h4'), '型号与系列')
  await normal.keyboard.press('Enter')
  await normal.locator('[data-ladder-row="shimano-ultegra"]:focus').waitFor()
  assert.equal(await normal.textContent('#panel h1'), '后拨')
  await normal.click('[data-ladder-brand=SRAM]')
  assert(await normal.isVisible('[data-ladder-row="sram-red"]'))
  assert(await normal.isHidden('[data-ladder-row="shimano-ultegra"]'))
  await normal.click('[data-ladder-table]')
  assert(await normal.isVisible('.ladder-brand:not([hidden]) .ladder-grid table'))
  await normal.click('[data-ladder-table]')
  await normal.fill('#search', '变速不准')
  assert.match(await normal.innerText('#results'), /介绍里提到[\s\S]*后拨/)
  await normal.keyboard.press('Escape')
  await check(normal, 'tier ladder and grouped search')
  // On the whole bike the label button cycles systems, parts and off.
  await normal.click('.brand')
  await normal.click('#labels')
  assert.equal(await normal.getAttribute('#labels', 'data-mode'), 'parts')
  await normal.waitForFunction(() => document.querySelectorAll('.labels .label').length > 10)
  await normal.click('#labels')
  assert.equal(await normal.getAttribute('#labels', 'data-mode'), 'off')
  await normal.click('#labels')
  assert.equal(await normal.getAttribute('#labels', 'data-mode'), 'systems')
  await check(normal, 'label modes')
  // The comparison names each part on both versions, lights one part on both
  // at once and can overlay the second version as a ghost.
  await normal.click('#directory [data-compare]')
  await normal.locator('.compare-status').waitFor({ state: 'hidden', timeout: 30000 })
  await normal.waitForFunction(() => document.querySelectorAll('.compare-part').length >= 6)
  await normal.hover('.compare-diff[data-part="crank-axle"]')
  assert.match(await normal.innerText('.compare-captions'), /曲柄轴与预压盖[\s\S]*曲柄轴与预压盖/)
  assert(await normal.locator('.compare-table tr.active').count())
  await normal.click('[data-compare-mode=overlay]')
  assert(await normal.locator('.compare-stage.overlay').count())
  assert.match(await normal.textContent('.compare-scale span'), /\d+ mm/)
  const bar = normal.locator('.compare-scale i')
  await normal.locator('.compare-view canvas').hover()
  const initialWidth = await bar.evaluate((el) => el.style.width)
  await normal.mouse.wheel(0, -180)
  await normal.waitForFunction(
    (width) => document.querySelector('.compare-scale i').style.width !== width,
    initialWidth,
  )
  const zoomedWidth = await bar.evaluate((el) => el.style.width)
  await normal.click('[data-compare-labels]')
  assert(await normal.locator('.compare-labels').isHidden())
  await normal.click('[data-compare-labels]')
  await normal.locator('.compare-part:visible').first().waitFor()
  assert.equal(await bar.evaluate((el) => el.style.width), zoomedWidth, 'labels preserve zoom')
  await normal.setViewportSize({ width: 390, height: 844 })
  await normal.locator('.compare-view.stacked').waitFor()
  assert(await normal.locator('#library').evaluate((el) => el.scrollWidth <= el.clientWidth))
  const captions = await normal.locator('.compare-captions b').evaluateAll((names) =>
    names.map((name) => name.getBoundingClientRect()),
  )
  assert(captions[0].bottom < captions[1].top, 'both overlay names fit above the phone drawing')
  const scale = await normal.locator('.compare-scale').boundingBox()
  const dock = await normal.locator('.compare-dock').boundingBox()
  assert(scale.y + scale.height <= dock.y, 'the phone slider leaves the scale readable')
  await shot(normal, 'compare-overlay-phone')
  await normal.setViewportSize({ width: 1280, height: 800 })
  await normal.click('[data-return]')
  await check(normal, 'paired comparison and overlay')
  // The glossary reads as one column with its own index; a related term
  // jumps within the page and the back button returns to where it came from.
  await normal.click('#directory [data-glossary]')
  assert(await normal.locator('#tree .glossary-index [data-term-jump="speeds"]').count())
  await normal.click('#term-speeds .term-see [data-term-jump="cross-chain"]')
  await normal.locator('.term-back:not([hidden])').waitFor()
  assert.match(await normal.textContent('.term-back'), /2×12 速/)
  await normal.click('.term-back')
  await normal.locator('.term-back[hidden]').waitFor({ state: 'attached' })
  await normal.click('#tree [data-term-jump="brands"]')
  assert.equal(await normal.locator('#term-brands .term-option').count(), 3)
  await normal.click('[data-return]')
  // Glossary words in a part's profile are marked and open the glossary.
  await normal.fill('#search', 'rear-derailleur')
  await normal.click('#results [data-id="rear-derailleur"]')
  assert((await normal.locator('#panel .term-ref').count()) >= 3)
  await normal.locator('#panel .term-ref').first().click()
  await normal.locator('.glossary-page').waitFor()
  await normal.click('[data-return]')
  await check(normal, 'glossary index, back trail and terms in profiles')
  await normal.close()

  // Reject cookies in a separate profile so both reads and writes to local
  // storage fail without replacing browser APIs.
  const restricted = await firefox.launch({
    headless: true,
    firefoxUserPrefs: { 'webgl.force-enabled': true, 'network.cookie.cookieBehavior': 2 },
  })
  try {
    const page = await restricted.newPage({ colorScheme: 'light', reducedMotion: 'reduce' })
    page.on('pageerror', (error) => errors.push(String(error)))
    await page.goto(url)
    // A first visit opens the guide once; with storage blocked it is kept for this page only.
    // It shows the three steps; the full list waits behind the help button.
    await page.locator('#guide .guide-start').waitFor()
    assert(await page.locator('#guide .guide-more').first().isHidden())
    await page.locator('#guide .guide-start').click()
    await page.locator('#guide').waitFor({ state: 'hidden' })
    await check(page, 'startup with storage blocked')
    await page.click('#theme')
    await page.click('.home-head [data-tab=config]')
    await page.click('.kit-head[data-config=frameset]')
    await page.click('[data-build=lettering]')
    await page.click('#wide')
    assert(await page.isHidden('#tree'))
    await page.click('#wide')
    await page.emulateMedia({ colorScheme: 'dark' })
    await page.emulateMedia({ colorScheme: 'light' })
    await check(page, 'session preferences with storage blocked')
    assert.equal(await page.getAttribute('html', 'data-theme'), 'dark')
    assert.equal(await page.getAttribute('[data-build=lettering]', 'aria-pressed'), 'false')
  } finally {
    await restricted.close()
  }

  const legacy = await firefox.launch({
    headless: true,
    firefoxUserPrefs: { 'webgl.disabled': true },
  })
  try {
    const page = await legacy.newPage()
    const models = []
    page.on('request', (request) => {
      if (request.url().endsWith('.glb')) models.push(request.url())
    })
    await page.goto(url)
    await page.waitForSelector('body.static')
    assert.equal(await page.getAttribute('#poster', 'src'), base + 'previews/bike.webp')
    assert.deepEqual(models, [])
    await page.click('#tree [data-id=wheelset]')
    await page.click('#tree [data-id=hub]')
    await page.click('#panel [data-system=exp]')
    await page.waitForFunction(() => document.querySelector('#poster').naturalWidth === 1600)
    assert.equal(await page.getAttribute('#poster', 'src'), base + 'previews/hub-dt-ratchet.png')
    await shot(page, 'fallback')
    for (const system of ['classic', 'zr1', 'shimano']) {
      await page.click('#panel .hub-catalog [data-system="' + system + '"]')
      await page.locator('#poster').evaluate((img) => img.decode())
      assert.equal(await page.getAttribute('#poster', 'src'), base + 'previews/hub-' + system + '.png')
    }
    await shot(page, 'hub/shimano-static')
    log.push('WebGL disabled, directory and static detail')
    await page.click('#directory [data-compare]')
    assert(await page.locator('.compare-tools').isHidden())
    assert(await page.locator('.compare-dock').isHidden())
    assert(await page.locator('.compare-table').isVisible())
    assert.deepEqual(models, [])
    await shot(page, 'compare-static')
    log.push('WebGL disabled, specifications without 3D controls')
    await page.click('#directory [data-cadence]')
    await page.locator('.lab-sketch').waitFor()
    await page.click('.lab-rings button:nth-child(2)')
    assert.equal(await page.textContent('#lab-gear'), '34 × 17')
    await page.click('.lab-chart-head button:last-child')
    assert.equal(await page.locator('.lab-data table button').count(), 24)
    assert.deepEqual(models, [])
    await shot(page, 'cadence-static')
    log.push('WebGL disabled, operable Cadence Lab without model requests')
  } finally {
    await legacy.close()
  }
  assert.deepEqual(errors, [])
  console.log('PASS', log.length, 'checks in Firefox', browser.version())
} finally {
  await writeFile(
    dir + '/smoke.json',
    JSON.stringify(
      {
        browser: 'Firefox ' + browser.version(),
        headless: true,
        measurements,
        checks: log,
        errors,
      },
      null,
      2,
    ) + '\n',
  )
  await browser.close()
  await server.close()
}
