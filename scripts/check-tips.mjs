import assert from 'node:assert/strict'

// Delay just one replacement model until Tips has read its pending specs.
// The viewer must revert to the fitted bike without closing the page.
async function failedOption(page, field, id, inspect) {
  await page.click(`#tree [data-id="${field}"]`)
  await page.click('#panel .pane-tabs [data-tab=config]')
  await page.locator('#status').waitFor({ state: 'hidden' })
  const route = `**/options/${id}.glb`
  const release = Promise.withResolvers()
  await page.route(route, async (request) => {
    await release.promise
    await request.abort()
  }, { times: 1 })
  try {
    const requested = page.waitForRequest(route)
    await page.selectOption(`#panel select[data-build="${field}"]`, id)
    await requested
    await page.click('#directory [data-tips]')
    await inspect()
  } finally {
    release.resolve()
  }
  await page.waitForFunction(() => document.querySelector('#status').textContent.includes('已保留原搭配'))
}

async function checkFocus(page) {
  const placement = await page.evaluate(() => {
    const box = document.activeElement.getBoundingClientRect()
    const bar = document.querySelector('.tips-controls').getBoundingClientRect()
    return { id: document.activeElement.closest('[id]')?.id, top: box.top, bottom: box.bottom, bar: bar.bottom }
  })
  assert(placement.top >= placement.bar && placement.bottom <= page.viewportSize().height,
    'focus should be clear of the toolbar ' + JSON.stringify(placement))
}

// Exercise the page over a real, asymmetric build and a selected part.
export async function checkTips(browser, url, check, shot, errors) {
  const page = await browser.newPage({
    viewport: { width: 1280, height: 800 },
    reducedMotion: 'reduce',
  })
  page.on('pageerror', (error) => errors.push(String(error)))
  try {
    await page.goto(url)
    await page.click('#tree [data-id=wheelset]')
    await page.click('#panel .pane-tabs [data-tab=config]')
    await page.selectOption('#panel [data-build=front]', '28')
    await page.selectOption('#panel [data-build=rear]', '80')
    await check(page, 'custom front and rear rims before opening Tips')
    const saved = await page.evaluate(() => localStorage.getItem('roadbike.build.v1'))
    const library = page.locator('#library')
    const entry = page.locator('#directory [data-tips]')
    const depth = library.locator('#rim-depth')
    const result = library.locator('.valve-result')
    const back = library.locator('[data-return]')
    const header = page.locator('#search')
    await entry.click()
    assert.equal(await library.locator('.tip-group > :is(article, details)').count(), 40)
    assert.equal(await library.locator('#tip-axle .tip-links button').count(), 1)
    assert.equal(await entry.getAttribute('aria-current'), 'page')
    assert.equal(await depth.inputValue(), '80')
    assert.equal(await result.locator('strong').innerText(), '95 mm')
    assert.match(await result.innerText(), /加长.*100 mm/)
    await library.getByRole('button', { name: '前轮 28 mm' }).click()
    assert.equal(await depth.inputValue(), '28')
    assert.match(await result.innerText(), /48 mm.*44 mm/)
    await depth.fill('45')
    assert.equal(await result.locator('strong').innerText(), '60 mm')
    await library.locator('#valve-allowance').selectOption('20')
    assert.equal(await result.locator('strong').innerText(), '65 mm')
    await library.locator('.valve-chart summary').click()
    const row = library.getByRole('row', { name: /^45 / })
    assert.deepEqual(await row.locator('td').allTextContents(), ['65', '80', '80'])
    await library.locator('.valve-chart summary').click()
    for (const invalid of ['', '0', '121']) {
      await depth.fill(invalid)
      assert.match(await result.innerText(), /请输入/)
      assert.equal(await library.locator('.valve-section').count(), 0, 'no stale dimensions')
    }
    await depth.fill('40.5')
    assert.equal(await result.locator('strong').innerText(), '60.5 mm')
    await shot(page, 'tips-valve')
    await page.keyboard.press('Escape')
    assert(await library.isHidden())
    assert.equal(await page.textContent('#title'), '轮组')
    assert.equal(await page.evaluate(() => localStorage.getItem('roadbike.build.v1')), saved)

    await page.click('#tree [data-id=rim]')
    await page.click('#mechanism [data-wheel=front]')
    await page.click('#panel [data-tips=valve-length]')
    assert.equal(await depth.inputValue(), '28')
    await back.click()
    await page.click('#directory [data-glossary]')
    await entry.click()
    assert.equal(await depth.inputValue(), '80', 'a previous rim selection must not override the deeper wheel')
    await back.click()
    await header.fill('气嘴长度')
    await header.press('Enter')
    assert.equal(await depth.inputValue(), '80')
    await back.click()
    await check(page, 'Tips uses the selected wheel only from its rim profile')

    await page.fill('#search', '维护保养')
    await page.keyboard.press('Enter')
    assert.equal(await library.locator('[data-topic=保养]').getAttribute('aria-pressed'), 'true')
    assert(await library.locator('#tip-trainer').isVisible())
    assert(await library.locator('#tip-valve-length').isHidden())
    await library.locator('[data-return]').click()
    await page.fill('#search', '后拨总容量')
    await page.keyboard.press('Enter')
    assert(await library.locator('#tip-capacity[open] summary:focus').count(), 'Enter leaves the answer open')
    assert.match(await library.locator('#tip-capacity[open]').innerText(), /35T/)
    await page.keyboard.press('/')
    const search = library.getByRole('searchbox')
    assert(await search.evaluate((el) => el === document.activeElement))
    for (const title of await library.locator('.tip-group h2').allTextContents()) {
      await search.fill(title)
      assert.deepEqual(await library.locator('.tip-group:visible h2').allTextContents(), [title])
    }
    for (const [query, id] of [['刹车无力', 'brakes'], ['摔车', 'impact']]) {
      await search.fill(query)
      assert.equal(await library.locator('.tip-row:visible').first().getAttribute('id'), 'tip-' + id)
      await header.fill(query)
      assert.equal(await page.locator('#results button').first().getAttribute('data-tips'), id)
      await header.press('Enter')
      assert(await library.locator(`#tip-${id}[open] summary:focus`).count())
    }
    await search.fill('')
    assert.equal(await library.locator('.tip-group h2').first().innerText(), '轮胎与气嘴')
    await search.fill('链条 上油')
    assert(await library.locator('#tip-lube').isVisible())
    await search.fill('胎压换算')
    await library.locator('#tip-pressure summary').click()
    const bar = library.getByRole('spinbutton', { name: 'bar' })
    const psi = library.getByRole('spinbutton', { name: 'psi' })
    await bar.fill('4')
    assert.equal(await psi.inputValue(), '58.02')
    await psi.fill('65')
    assert.equal(await bar.inputValue(), '4.48')
    await bar.fill('-1')
    assert.equal(await psi.inputValue(), '')
    await search.fill('不存在的技巧')
    assert.equal(await library.locator('.tip-group:visible').count(), 0)
    await library.locator('[data-clear]').click()
    await depth.fill('56')
    await library.locator('#valve-allowance').selectOption('20')
    await psi.fill('65')
    await library.locator('[data-topic=骑前]').click()
    const first = library.getByRole('checkbox').first()
    await first.check()
    await library.locator('[data-topic=保养]').click()
    assert(await first.isHidden())
    await library.locator('[data-topic=骑前]').click()
    assert(await first.isChecked())
    await header.fill('雨骑')
    await header.press('Enter')
    assert(await library.locator('#tip-wash[open]').isVisible())
    assert(await first.isChecked())
    assert.equal(await depth.inputValue(), '56')
    assert.equal(await result.locator('strong').innerText(), '76 mm')
    assert.equal(await bar.inputValue(), '4.48')
    await back.click()
    await check(page, 'Tips symptom priority, full category names and same-page state')

    await failedOption(page, 'wheelset', 'black-2833', async () => {
      assert.equal(await depth.inputValue(), '33')
      assert(!(await first.isChecked()), 'new visit clears the checklist')
      await library.locator('#valve-allowance').selectOption('20')
    })
    assert.equal(await depth.inputValue(), '80')
    assert.equal(await result.locator('strong').innerText(), '100 mm')
    assert(await library.getByRole('button', { name: '后轮 80 mm' }).isVisible())
    await back.click()
    await failedOption(page, 'groupset', 'ultegra', async () => {
      await depth.fill('56')
      await first.check()
      await library.locator('#tip-capacity summary').click()
      assert.match(await library.locator('.capacity-example').innerText(), /ULTEGRA[\s\S]*39T/)
    })
    assert.match(await library.locator('.capacity-example').innerText(), /DURA-ACE[\s\S]*35T/)
    assert.equal(await depth.inputValue(), '56')
    assert(await first.isChecked())
    await back.click()
    await page.click('.brand')
    await check(page, 'Tips follows wheel and gear rollbacks without losing manual inputs')

    await entry.click()
    await page.setViewportSize({ width: 375, height: 620 })
    await library.locator('[data-topic=骑前]').click()
    await first.check()
    await library.locator('[data-reset-checks]').click()
    assert.equal(await library.locator('input:checked').count(), 0)
    assert(await first.evaluate((el) => el === document.activeElement))
    await checkFocus(page)
    await shot(page, 'tips-checklist-reset')
    await page.setViewportSize({ width: 390, height: 690 })
    await library.locator('[data-topic=保养]').click()
    await library.locator('#tip-trainer summary').focus()
    for (let i = 0; i < 7; i++) {
      await page.keyboard.press('Shift+Tab')
      await checkFocus(page)
    }
    await back.click()
    await check(page, 'Tips checklist reset and reverse keyboard focus below the sticky filters')

    await page.setViewportSize({ width: 360, height: 780 })
    await page.click('#menu')
    await entry.click()
    assert(await page.locator('#directory').isHidden())
    assert(await library.evaluate((el) => el.scrollWidth <= el.clientWidth))
    await shot(page, 'tips-phone')
    await library.locator('#tip-valve-extension summary').click()
    await library.locator('#tip-valve-extension [data-exploded=tube-valve]').click()
    await check(page, 'mobile Tips to valve comparison')
    assert(await page.isVisible('#mechanism [data-id=inner-tube-valve]'))
  } catch (error) {
    await shot(page, 'tips-failure')
    throw error
  } finally {
    await page.close()
  }
}
