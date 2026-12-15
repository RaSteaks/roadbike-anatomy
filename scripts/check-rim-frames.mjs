import assert from 'node:assert/strict'

// Exercise the same defaults, persisted choices and mesh replacements as the
// configurator. The test page is isolated from the user's browser storage.
export async function checkRimFrames(browser, url, check, shot, errors) {
  const page = await browser.newPage({
    viewport: { width: 1440, height: 900 },
    colorScheme: 'light',
    reducedMotion: 'reduce',
  })
  page.on('pageerror', (error) => errors.push(String(error)))
  const field = (name) => page.locator(`#config ${name === 'groupset' ? 'select' : ''}[data-build="${name}"]`)
  const expand = async (group) => {
    // Build options are on the overview's 搭配 tab.
    const tab = page.locator('.home-head [data-tab=config]')
    if ((await tab.count()) && (await tab.getAttribute('aria-selected')) !== 'true') await tab.click()
    const head = page.locator(`.kit-head[data-config="${group}"]`)
    if (await head.getAttribute('aria-expanded') === 'false') await head.click()
  }
  const ready = async () => {
    await page.locator('#status').waitFor({ state: 'hidden', timeout: 15000 })
    await page.evaluate(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done))))
    assert(await page.isHidden('#poster'))
  }
  const pick = async (group, name, value) => {
    await expand(group)
    await field(name).selectOption(value)
    await ready()
    assert.equal(await field(name).inputValue(), value)
  }
  const visit = async (id) => {
    await page.fill('#search', id)
    await page.click(`#results [data-id="${id}"]`)
    await ready()
  }
  try {
    await page.goto(url)
    await check(page, 'rim frame setup')
    await pick('groupset', 'groupset', '105')
    await pick('wheelset', 'diameter', '584')
    await pick('wheelset', 'tireWidth', '32')
    for (const [brand, id, kit, lever] of [
      ['Ritchey', 'road-logic', 'dura-ace', 'ST-R9250'],
      ['Cannondale', 'caad12', 'ultegra', 'ST-R8150'],
      ['Specialized', 'sl5', 'rival', 'Rival 22 DoubleTap'],
    ]) {
      if (id === 'caad12') await pick('groupset', 'groupset', 'ultegra')
      if (id === 'sl5') await pick('groupset', 'brand', 'SRAM')
      const loaded = page.waitForResponse((r) => r.url().endsWith('/options/' + id + '.glb'))
      await pick('frameset', 'frameBrand', brand)
      assert.equal(await field('frameset').inputValue(), id)
      assert((await loaded).ok())
      assert.equal(await field('groupset').inputValue(), kit)
      assert.equal(await field('diameter').inputValue(), '622')
      assert.equal(await field('tireWidth').inputValue(), '30')
      assert((await page.innerText('#config')).includes(lever))
      assert(await field('brake').filter({ hasText: '液压碟刹' }).isDisabled())
      assert(await field('brake').filter({ hasText: '线拉碟刹' }).isDisabled())
      assert.equal(await field('brake').filter({ hasText: '拉线圈刹' }).getAttribute('aria-pressed'), 'true')
      assert.equal(await field('rotor').count(), 0)
      await shot(page, id)
      await check(page, 'rim assembly ' + id)
    }
    await page.reload()
    await check(page, 'saved rim assembly')
    assert.equal(await field('frameset').inputValue(), 'sl5')
    await visit('rim-brake')
    assert.equal(await page.getAttribute('[data-mount]', 'aria-pressed'), 'true')
    await page.click('[data-wheel=rear]')
    await ready()
    await shot(page, 'rear-bridge')
    await visit('caliper')
    assert.equal(await page.locator('[data-mount]').count(), 0)
    await visit('thru-axle')
    assert.match(await page.innerText('#panel h1'), /快拆/)
    await page.click('.brand')
    await pick('groupset', 'brand', 'Campagnolo')
    assert.equal(await field('groupset').inputValue(), 'chorus')
    await pick('frameset', 'frameset', 'sl8')
    assert.equal(await field('brake').filter({ hasText: '液压碟刹' }).getAttribute('aria-pressed'), 'true')
    assert.equal(await field('rotor').count(), 1)
    await check(page, 'rim to disc restoration')
  } catch (error) {
    await shot(page, 'rim-failure')
    throw error
  } finally {
    await page.close()
  }
}
