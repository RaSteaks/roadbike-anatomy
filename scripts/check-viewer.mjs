import assert from 'node:assert/strict'

export async function checkViewer(browser, url, check, shot, errors) {
  const phone = await browser.newPage({
    viewport: { width: 667, height: 375 },
    reducedMotion: 'reduce',
    hasTouch: true,
  })
  phone.on('pageerror', (error) => errors.push(String(error)))
  try {
    await phone.goto(url)
    await check(phone, 'landscape viewer')
    await phone.click('#menu')
    await phone.click('#tree [data-id=frameset]')
    await check(phone, 'landscape frameset')
    // Between the right-hand tools and the dock, outside the WebGL canvas.
    await phone.mouse.move(607, 180)
    await phone.mouse.down()
    await phone.mouse.move(587, 180)
    await phone.mouse.up()
    assert.equal(await phone.textContent('#title'), '车架组', 'a drag is not a tap')
    await phone.touchscreen.tap(607, 180)
    assert.equal(await phone.textContent('#title'), '整车视图')

    await phone.setViewportSize({ width: 390, height: 844 })
    await phone.click('#labels')
    await check(phone, 'part labels after landscape back')
    const visibleParts = () =>
      phone.locator('.label:visible').evaluateAll((tags) => tags.map((tag) => tag.dataset.id))
    const initial = await visibleParts()
    assert(initial.includes('frame'))
    for (const group of ['frameset', 'groupset']) {
      await phone.click('#menu')
      await phone.click(`#tree [data-id="${group}"]`)
      await phone.click('.brand')
      await check(phone, 'part labels after ' + group)
      assert.deepEqual(await visibleParts(), initial, 'visible labels and Tab order survive navigation')
    }

    await phone.setViewportSize({ width: 375, height: 667 })
    await phone.click('#menu')
    await phone.click('#directory [data-compare]')
    const status = phone.locator('.compare-status')
    await status.waitFor({ state: 'hidden' })
    await checkFullSpread(phone)
    await shot(phone, 'compare-full-crankset')
    await phone.fill('#compare-amount', '45')
    await phone.selectOption('[data-component]', 'cassette')
    await status.waitFor({ state: 'hidden' })
    await checkFullSpread(phone)
    await shot(phone, 'compare-full-cassette')
    for (const name of ['rim-brake', 'quick-release']) {
      await phone.selectOption('[data-component]', name)
      await status.waitFor({ state: 'hidden' })
      await checkFullSpread(phone)
      await shot(phone, 'compare-full-' + name)
    }
    await phone.click('#library [data-return]')
    await check(phone, 'full comparison fits both phone viewports')
  } catch (error) {
    await shot(phone, 'viewer-phone-failure')
    throw error
  } finally {
    await phone.close()
  }

  const page = await browser.newPage({ viewport: { width: 560, height: 800 }, reducedMotion: 'reduce' })
  page.on('pageerror', (error) => errors.push(String(error)))
  try {
    // Only the first worker request fails. A new comparison must start its own batch.
    const worker = '**/picking.worker.ts*'
    await page.route(worker, (route) => route.abort(), { times: 1 })
    const failed = page.waitForEvent('requestfailed', (request) =>
      request.url().includes('picking.worker.ts'),
    )
    await page.goto(url)
    await failed
    await check(page, 'narrow desktop with unavailable picking worker')
    const frame = page.locator('.label[data-id=frameset]')
    await page.keyboard.press('Tab')
    await frame.focus()
    assert(await frame.locator('small').isVisible(), 'keyboard descriptions work on a narrow window')
    await page.keyboard.press('Tab')
    await frame.hover()
    assert(await frame.locator('small').isVisible(), 'hover descriptions work on a narrow window')

    await page.setViewportSize({ width: 1000, height: 550 })
    await check(page, 'compact desktop label placement')
    const wheel = page.locator('.label[data-id=wheelset]')
    await wheel.hover()
    const hint = await wheel.locator('small').boundingBox()
    const zoom = await page.locator('.zoom').boundingBox()
    assert(
      hint.x + hint.width <= zoom.x || hint.y >= zoom.y + zoom.height ||
        hint.x >= zoom.x + zoom.width || hint.y + hint.height <= zoom.y,
      'wheel description clears zoom controls',
    )

    const retried = page.waitForResponse(worker)
    await page.click('#directory [data-compare]')
    await page.locator('.compare-status').waitFor({ state: 'hidden' })
    assert((await retried).ok(), 'transient worker failure does not disable the next batch')
    await checkFailedPair(page)
    await page.click('#library [data-return]')
    await check(page, 'worker recovery and failed pair retry')
  } catch (error) {
    await shot(page, 'viewer-desktop-failure')
    throw error
  } finally {
    await page.close()
  }
}

async function checkFullSpread(page) {
  // Sample the actual transparent framebuffer in the same animation frame as
  // the draw. The split and outer edges must both have clear space.
  const halves = await page.locator('.compare-view canvas').evaluate(async (canvas) => {
    const slider = document.querySelector('#compare-amount')
    const ctx = new OffscreenCanvas(canvas.width, canvas.height).getContext('2d')
    await new Promise(requestAnimationFrame)
    slider.value = '100'
    slider.dispatchEvent(new Event('input', { bubbles: true }))
    await new Promise(requestAnimationFrame)
    ctx.drawImage(canvas, 0, 0)
    const { width, height, data } = ctx.getImageData(0, 0, canvas.width, canvas.height)
    const middle = Math.floor(width / 2)
    return [[0, middle], [middle, width]].map(([start, end]) => {
      let ink = 0
      let cropped = false
      for (let y = 0; y < height; y++) {
        for (let x = start; x < end; x++) {
          if (data[(y * width + x) * 4 + 3] < 128) continue
          ink++
          if (x === start || x === end - 1 || y === 0 || y === height - 1) cropped = true
        }
      }
      return { ink, cropped }
    })
  })
  for (const side of halves) assert(side.ink > 0 && !side.cropped, JSON.stringify(side))
}

async function checkFailedPair(page) {
  const gate = Promise.withResolvers()
  const pattern = '**/*cassette.glb'
  await page.route(pattern, async (route) => {
    if (route.request().url().includes('/variants/')) return route.fulfill({ status: 404 })
    await gate.promise
    await route.continue()
  })
  const status = page.locator('.compare-status')
  const late = page.waitForResponse('**/detail/cassette.glb')
  try {
    await page.selectOption('[data-component]', 'cassette')
    await status.filter({ hasText: '模型载入失败' }).waitFor()
  } finally {
    gate.resolve()
  }
  await (await late).finished()
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))))
  assert.match(await status.innerText(), /模型载入失败/)
  assert(await page.locator('.compare-view canvas').isHidden())
  assert.equal(await page.locator('.compare-part').count(), 0)
  assert(await page.locator('.compare-table').isVisible())
  await page.unroute(pattern)
  const choices = () => page.locator('[data-side]').evaluateAll((menus) => menus.map((menu) => menu.value))
  const selected = await choices()
  await status.getByRole('button', { name: '重试' }).click()
  await status.waitFor({ state: 'hidden' })
  await page.locator('.compare-view canvas').waitFor()
  await page.locator('.compare-part[data-part^="cassette-"]:visible').first().waitFor()
  assert.deepEqual(await choices(), selected)
}
