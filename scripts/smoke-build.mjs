import { writeFile } from 'node:fs/promises'
import assert from 'node:assert/strict'

// Exercise the same UI used by visitors, including an actual download failure
// and a delayed frame that must not replace the user's newer selection.
export async function checkBuild(browser, url, check, shot, errors, mobile = false) {
  const page = await browser.newPage({
    viewport: mobile ? { width: 390, height: 844 } : { width: 1440, height: 900 },
    hasTouch: mobile,
    colorScheme: 'dark',
    reducedMotion: 'reduce',
  })
  const files = []
  page.on('pageerror', (e) => errors.push(String(e)))
  page.on('response', (r) => {
    if (r.url().endsWith('.glb')) files.push(r.url().split('/').at(-1))
    if (r.status() >= 400) errors.push(r.status() + ' ' + r.url())
  })
  // The overview's build tab may be hidden behind its 认识 tab; its values still read.
  const field = (key) =>
    page.locator(`${key === 'groupset' ? 'select' : ''}[data-build="${key}"]:not(.pane[hidden]:not(.home-config) *)`)
  // The overview opens on its 认识 tab; build options are on the 搭配 tab.
  const homeConfig = async () => {
    const config = page.locator('.home-head [data-tab=config]')
    if (!(await config.count()) || (await config.getAttribute('aria-selected')) === 'true') return
    if (mobile && !(await config.isVisible())) await page.click('.quick-build [data-config]')
    else await config.click()
  }
  // Desktop groups start collapsed. Mobile uses the tabs above the sheet.
  const tab = async (name) => {
    await homeConfig()
    if (mobile) return page.locator(`.kit-nav [data-config="${name}"]`).click()
    const head = page.locator(`.kit-head[data-config="${name}"]`)
    if (await head.getAttribute('aria-expanded') === 'false') await head.click()
  }
  const showControl = async (control) => {
    await homeConfig()
    const group = await control.evaluate((el) => el.closest('.kit')?.dataset.section)
    if (group) await tab(group)
  }
  const wait = async () => {
    await page.locator('#status').waitFor({ state: 'hidden', timeout: 10000 })
    await page.evaluate(
      () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))),
    )
    assert(await page.isVisible('#drawing canvas'))
    assert(await page.isHidden('#poster'))
  }
  const pick = async (key, value) => {
    await showControl(field(key))
    await field(key).selectOption(value)
    await wait()
    assert.equal(await field(key).inputValue(), value)
  }
  const press = async (key, value) => {
    const button = page.locator(`[data-build="${key}"][value="${value}"]`)
    await showControl(button)
    await button.click()
    await wait()
    assert.equal(await button.getAttribute('aria-pressed'), 'true')
  }
  const visit = async (id) => {
    await page.locator('#search').fill(id)
    await page.click(`#results [data-id="${id}"]`)
    await wait()
  }
  const checkDocs = async (part, manual, ...models) => {
    await visit(part)
    assert.deepEqual(
      await page.locator('.road-docs a').evaluateAll((links) => links.map((a) => a.href)),
      [
        ...models.map((model) => 'https://productinfo.shimano.com/en/product/' + model),
        'https://si.shimano.com/zh-CN/dm/' + manual,
      ],
    )
  }
  const image = async () => {
    // Move away from the overlaid camera controls before comparing the view.
    await page.mouse.move(8, 8)
    return page.locator('#drawing canvas').screenshot()
  }
  // Firefox can produce a single different highlight on a static high-poly
  // frame. Require two identical renders independently on each side of the
  // comparison. Redraw only, without resetting the camera or changing parts.
  const settledImage = async () => {
    let previous = await image()
    for (let attempt = 0; attempt < 5; attempt++) {
      await page.evaluate(async () => {
        const store = await import('./src/state/store.ts')
        store.notify('labels')
      })
      await wait()
      const current = await image()
      if (current.equals(previous)) return current
      previous = current
    }
    throw new Error('The assembled view did not settle on two identical frames')
  }
  try {
    await page.goto(url)
    await check(page, mobile ? 'mobile build' : 'desktop build')
    if (mobile) await page.click('#menu')
    await page.click('#directory [data-library]')
    const library = page.locator('#library')
    const publications = library.locator('.publication')
    const initialCount = await publications.count()
    assert(await library.isVisible())
    assert(await library.evaluate((el) => el.scrollWidth <= el.clientWidth))
    assert(await page.isHidden('#drawing canvas'))
    assert(
      await publications.evaluateAll(
        (docs) =>
          docs.every(
            (doc) =>
              doc.protocol === 'https:' &&
              doc.target === '_blank' &&
              doc.relList.contains('noopener'),
          ) && new Set(docs.map((doc) => doc.href)).size === docs.length,
      ),
    )
    await shot(page, mobile ? 'anatomy/documents-mobile' : 'anatomy/documents-desktop')
    await library.getByLabel('文档品牌').selectOption({ label: 'Factor' })
    await library.getByLabel('文档系列').selectOption({ label: 'OSTRO VAM' })
    assert(await library.locator('a[href="https://factorbikes.com/bikes/ostro-vam"]').isVisible())
    await library.getByText('清除筛选').click()
    await library.getByLabel('文档类型').selectOption({ label: '白皮书' })
    assert.match(await library.innerText(), /Tarmac SL8/)
    assert.match(await library.innerText(), /Zipp/)
    await library.getByLabel('文档品牌').selectOption({ label: 'Campagnolo' })
    assert.equal(await publications.count(), 0)
    await library.getByLabel('文档类型').selectOption({ label: '技术手册' })
    await library.getByLabel('文档系列').selectOption({ label: 'Chorus' })
    await library.getByLabel('搜索文档').fill('后拨')
    assert.equal(await publications.count(), 1)
    assert.match(await publications.getAttribute('href'), /C-RD-CHORUS-12S-TM1EN$/)
    await library.getByText('清除筛选').click()
    assert.equal(await publications.count(), initialCount)
    await library.getByText('返回图鉴').click()
    await check(page, (mobile ? 'mobile' : 'desktop') + ' technical library filters and return')
    if (!mobile) {
      await page.click('#tree [data-id=frameset]')
      await page.click('#tree [data-id=frame]')
      await page.click('#tree [data-branch=frameset]')
      await page.click('#directory [data-library]')
      await page.keyboard.press('Escape')
      assert(await page.isHidden('#tree [data-id=frame]'))
      assert(await page.isVisible('#tree [data-id=frameset]:focus'))
      assert.equal(await page.textContent('#panel h1'), '车架')
      await check(page, 'library returns focus to the collapsed parent')
      await page.click('.brand')
    }
    if (mobile) await page.click('.quick-build [data-config]')
    await page.click('#reset')
    await wait()
    const defaultBike = await settledImage()
    assert.equal(await field('frameBrand').inputValue(), 'Specialized')
    await pick('frameset', 'sl9')
    assert(files.includes('sl9.glb'))
    assert(!(await image()).equals(defaultBike))
    await pick('frameBrand', 'Wilier')
    assert.equal(await field('frameset').locator('option[value=sl9]').count(), 0)
    await pick('frameset', 'verticale-slr')
    assert(files.includes('verticale-slr.glb'))
    if (!mobile) {
      await page.fill('#search', '闪电 SL9')
      assert.equal(await page.locator('#results button').first().getAttribute('data-frame'), 'sl9')
      await page.fill('#search', '梅花 Y1Rs')
      await page.keyboard.press('Enter')
      await wait()
      assert.equal(await field('frameBrand').inputValue(), 'Colnago')
      assert.equal(await field('frameset').inputValue(), 'y1rs')
      assert(files.includes('y1rs.glb'))
      await page.click('.brand')
    }
    await pick('frameBrand', 'Factor')
    await pick('frameset', 'ostro-vam')
    assert.equal(await field('wheelset').inputValue(), 'zipp')
    await homeConfig()
    await field('pairing').click()
    await wait()
    assert.equal(await field('barModel').inputValue(), 'ab02')
    assert.equal(await field('wheelset').inputValue(), 'black-4858')
    assert.equal(await field('front').inputValue(), '48')
    assert.equal(await field('rear').inputValue(), '58')
    assert.equal(await field('nipple').inputValue(), 'internal')
    assert(await field('pairing').isDisabled())
    assert(!(await image()).equals(defaultBike))
    await shot(page, mobile ? 'factor/mobile' : 'factor/ostro-vam')
    if (!mobile) {
      await page.reload()
      await check(page, 'Factor pairing restored')
      assert.equal(await field('barModel').inputValue(), 'ab02')
      assert.equal(await field('rear').inputValue(), '58')
      for (const [frame, bar, wheel] of [
        ['factor-one', 'one-bar', 'black-62'],
        ['monza', 'hb04', 'black-45'],
        ['o2-vam', 'black-integrated', 'black-2833'],
      ]) {
        await pick('frameset', frame)
        await homeConfig()
        await field('pairing').click()
        await wait()
        assert.equal(await field('barModel').inputValue(), bar)
        assert.equal(await field('wheelset').inputValue(), wheel)
        for (const id of [frame, bar, wheel]) assert(files.includes(id + '.glb'), id)
        await shot(page, 'factor/' + frame)
      }
      await pick('barModel', 'ab03')
      await pick('wheelset', 'black-five')
      assert.equal(await field('nipple').inputValue(), 'molded')
      await shot(page, 'factor/five')
      await page.click('#demo')
      await wait()
      assert.equal(await page.innerText('output'), '100%')
      await shot(page, 'factor/exploded')
      await page.click('#demo')
      await wait()
      await visit('spokes')
      assert.match(await page.innerText('#panel'), /5 \/ 5/)
      await page.click('.brand')
      await pick('wheelset', 'hyper-62')
      await pick('barModel', 'black-road')
      await check(page, 'Black Inc HYPER 62 and split cockpit')
      assert.equal(await field('nipple').inputValue(), 'internal')
      await pick('hub', 'shimano')
      await pick('hub', 'auto')
      await visit('spokes')
      assert.match(await page.innerText('#panel'), /16 \/ 20/)
      await page.click('.brand')
    }
    await homeConfig()
    await field('reset').click()
    await wait()
    await page.click('#reset')
    await wait()
    const unpaired = await settledImage()
    if (!unpaired.equals(defaultBike)) {
      await writeFile('qa/factor/before-pairing.png', defaultBike)
      await writeFile('qa/factor/after-pairing-reset.png', unpaired)
    }
    assert(unpaired.equals(defaultBike), 'reset restores wheel carriers and bars')
    if (!mobile) {
      await tab('groupset')
      const rimBrake = page.locator('[data-build=brake][value=rim]')
      assert(await rimBrake.isDisabled())
      assert.match(await page.innerText('#config'), /ST-R9270 · 当前车架仅支持碟刹/)
      await checkDocs('shifter-cable', 'RACBR10', 'ST-R9250-L', 'ST-R9250-R')
      await page.click('.brand')
      await pick('groupset', 'ultegra')
      assert(await rimBrake.isDisabled())
      await checkDocs('shifter-cable', 'RACBR10', 'ST-R8150-L', 'ST-R8150-R')
      await checkDocs('shifter', 'RADBR10', 'ST-R8171-L', 'ST-R8171-R')
      await visit('rear-derailleur')
      assert.match(await page.innerText('#panel'), /RD-R8150/)
      await shot(page, 'anatomy/ultegra-r8150')
      // A derailleur's profile offers no brake options; brake parts carry their own.
      assert.equal(await page.locator('#panel [data-build=brake]').count(), 0)
      await visit('caliper')
      await press('brake', 'cable-disc')
      assert.match(await page.innerText('#panel'), /ST-R8150[\s\S]*TRP Spyre/)
      await visit('rotor')
      assert.equal(await field('rotor').count(), 1)
      await page.reload()
      await wait()
      assert.equal(await page.getAttribute('[data-build=brake][value=cable-disc]', 'aria-pressed'), 'true')
      await checkDocs('shifter', 'RACBR10', 'ST-R8150-L', 'ST-R8150-R')
      await page.click('[data-enter=shifter]')
      await wait()
      assert(await page.locator('.label[data-id=shifter-cable]').count())
      assert.equal(await page.locator('.label[data-id=shifter-master]').count(), 0)
      await visit('cable-caliper')
      assert.equal(await page.getAttribute('[data-mount]', 'aria-pressed'), 'true')
      assert(await page.isVisible('.road-docs a[href$="/products/spyre"]'))
      await shot(page, 'anatomy/cable-front')
      await page.click('[data-wheel=rear]')
      await wait()
      await shot(page, 'anatomy/cable-rear')
      await press('brake', 'disc')
      assert.match(await page.innerText('#panel h1'), /液压碟刹/)
      await press('brake', 'cable-disc')
      assert.match(await page.innerText('#panel h1'), /线拉碟刹/)
      await visit('disc-cable')
      await press('brake', 'disc')
      assert.match(await page.innerText('#panel h1'), /液压油管/)
      await press('brake', 'cable-disc')
      assert.match(await page.innerText('#panel h1'), /碟刹拉线/)
      await page.click('.brand')
      await pick('groupset', '105-di2')
      assert.equal(await page.getAttribute('[data-build=brake][value=disc]', 'aria-pressed'), 'true')
      assert(await page.locator('[data-build=brake][value=cable-disc]').isDisabled())
      assert(await rimBrake.isDisabled())
      assert.equal(await rimBrake.getAttribute('aria-pressed'), 'false')
      assert.match(await page.innerText('#config'), /ST-R7170/)
      const selectedChart = page
        .locator('.road-lineup [data-chart]')
        .filter({ hasText: '已选' })
        .locator('a')
      assert.equal(
        await selectedChart.getAttribute('href'),
        'https://productinfo.shimano.com/en/lineup/105-r7100-2x12-di2',
      )
      await checkDocs('front-derailleur', 'RAFD011', 'FD-R7150')
      await page.click('.brand')
      await pick('groupset', '105')
      assert(await page.locator('[data-build=brake][value=cable-disc]').isDisabled())
      assert(await rimBrake.isDisabled())
      assert.match(await page.innerText('#config'), /机械变速/)
      assert.equal(
        await selectedChart.getAttribute('href'),
        'https://productinfo.shimano.com/en/lineup/105-r7100-2x12',
      )
      await shot(page, 'anatomy/105')
      await checkDocs('front-derailleur', 'RAFD012', 'FD-R7100-F')
      await shot(page, 'anatomy/shimano-front')
      await checkDocs('rd-pulleys', 'RARD011', 'RD-R7100')
      await page.click('.brand')
      await pick('groupset', 'dura-ace')
      await pick('frameBrand', 'Giant')
      await pick('frameset', 'propel')
      await shot(page, 'anatomy/propel')
      await visit('hose')
      await shot(page, 'anatomy/routing')
      await visit('seatpost')
      assert.match(await page.innerText('#panel [data-pane=info] dl'), /一体式座管/)
      await shot(page, 'anatomy/isp')
      await visit('shoe')
      await shot(page, 'anatomy/shoe')
      await page.locator('#search').fill('盘抓功率计')
      await page.keyboard.press('Enter')
      await wait()
      assert.equal(await page.textContent('h1'), '功率计')
      assert.match(await page.innerText('#panel [data-pane=info] dl'), /P = τ × ω/)
      const crankSensor = await image()
      await shot(page, 'anatomy/crank')
      await pick('meter', 'spider')
      assert(!(await image()).equals(crankSensor))
      assert.match(await page.innerText('#panel'), /SIGEYI AXO/)
      await shot(page, 'anatomy/spider')
      await pick('meter', 'pedal')
      assert.match(await page.innerText('#panel [data-pane=info] dl'), /脚踏式/)
      assert(!(await image()).equals(crankSensor))
      await shot(page, 'anatomy/pedal')
      await visit('rim')
      await page.click('#panel .primary')
      await wait()
      assert.equal(await field('bed').inputValue(), 'hookless')
      const hookless = await image()
      await pick('bed', 'hooked')
      assert(!(await image()).equals(hookless), 'bead hooks change the cross section')
      await pick('tire', 'clincher')
      await pick('tireWidth', '23')
      assert.equal(await field('width').inputValue(), '20')
      assert.match(await page.innerText('#panel [data-pane=info] dl'), /23-622/)
      await shot(page, 'anatomy/clincher')
      await pick('bed', 'hookless')
      assert.equal(await field('tire').inputValue(), 'tubeless')
      assert.equal(await field('tireWidth').inputValue(), '25')
      const external = await image()
      await pick('nipple', 'internal')
      assert(!(await image()).equals(external), 'hidden nipples move into the rim cavity')
      await shot(page, 'anatomy/hookless')
      await pick('tire', 'tubular')
      assert.equal(await field('bed').inputValue(), 'tubular')
      const internal = await image()
      await pick('nipple', 'bonded')
      assert(!(await image()).equals(internal), 'bonded ends replace separate nipples')
      assert.match(await page.innerText('#tree'), /管胎粘接层/)
      await shot(page, 'anatomy/tubular')
      await page.reload()
      await check(page, 'ISP, shoe, meter variants, rim sections and tyre selection')
      assert.equal(await field('meter').inputValue(), 'pedal')
      assert.equal(await field('tire').inputValue(), 'tubular')
      assert.equal(await field('nipple').inputValue(), 'bonded')
      // A legacy rim-capable lever cannot override the disc frame.
      await page.evaluate(() =>
        localStorage.setItem(
          'roadbike.build.v1',
          'groupset=ultegra&brake=rim&tire=clincher&bed=hookless&meter=unknown&frameset=propel',
        ),
      )
      await page.reload()
      await check(page, 'legacy incompatible settings')
      await tab('groupset')
      assert.equal(await field('frameset').inputValue(), 'propel')
      assert.equal(await field('groupset').inputValue(), 'ultegra')
      assert.match(await page.innerText('#config'), /ST-R8171/)
      assert.equal(await field('meter').inputValue(), 'crank')
      assert.equal(await field('bed').inputValue(), 'hooked')
      assert.equal(await rimBrake.getAttribute('aria-pressed'), 'false')
      assert(await rimBrake.isDisabled())
      await homeConfig()
      await field('reset').click()
      await wait()
      await page.click('#reset')
      await wait()
      for (const [wheel, hub] of [
        ['c36', 'shimano'],
        ['ses', 'enve'],
        ['rapide', 'exp'],
        ['arc', 'exp'],
        ['zipp', '176d'],
      ]) {
        await pick('wheelset', wheel)
        assert.equal(await page.getAttribute('.wheel-hub[data-system]', 'data-system'), hub)
      }
      await pick('hub', 'shimano')
      assert.equal(await field('wheelset').inputValue(), 'zipp')
      assert.equal(await field('rear').inputValue(), '45')
      assert(!(await image()).equals(defaultBike), 'a hub override changes the assembled wheel')
      await page.reload()
      await check(page, 'independent hub after reload')
      assert.equal(await field('hub').inputValue(), 'shimano')
      await tab('wheelset')
      await page.click('.wheel-hub[data-system]')
      await check(page, 'configured Shimano hub opens its own model')
      assert.equal(await page.inputValue('[data-hub-system]'), 'shimano')
      await page.selectOption('[data-hub-system]', 'zr1')
      await wait()
      await page.click('.brand')
      await wait()
      assert.equal(await field('hub').inputValue(), 'shimano', 'comparison preserves the build')
      await pick('wheelset', 'c36')
      assert.equal(await field('hub').inputValue(), 'auto')
      await visit('hub')
      await check(page, 'C36 16:8 hub and HG L2')
      assert.equal(await page.getAttribute('#panel .primary', 'data-system'), 'shimano')
      await shot(page, 'hub/c36-rear')
      await page.click('[data-mount]')
      await wait()
      await shot(page, 'hub/c36-mounted')
      await page.click('.brand')
      await homeConfig()
      await field('reset').click()
      await wait()
      assert.equal(await field('hub').inputValue(), 'auto')
      await page.click('#reset')
      await wait()
    }
    await tab('frameset')
    assert.equal(await field('lettering').getAttribute('aria-pressed'), 'true')
    await field('lettering').click()
    await wait()
    assert(!(await image()).equals(defaultBike), 'down tube lettering is visible on the model')
    await field('lettering').click()
    await wait()
    assert(
      (await settledImage()).equals(defaultBike),
      'lettering can be restored without reloading geometry',
    )
    // Specialized frames with an S-Works version switch wordmarks in place.
    await press('wordmark', 'sworks')
    assert(!(await image()).equals(defaultBike), 'S-Works wordmark replaces SPECIALIZED')
    await press('wordmark', 'brand')
    assert((await settledImage()).equals(defaultBike), 'SPECIALIZED wordmark returns')
    await pick('frameBrand', 'Pinarello')
    assert.equal(await field('wordmark').count(), 0, 'only S-Works frames offer the switch')
    assert.equal(await field('frameset').inputValue(), 'dogma')
    assert(files.includes('dogma.glb'))
    assert(!(await image()).equals(defaultBike))
    await tab('groupset')
    await page.click('#config .road-lineup summary')
    assert.match(
      await page.innerText('.road-lineup'),
      /DURA-ACE[\s\S]*ULTEGRA[\s\S]*105[\s\S]*TIAGRA[\s\S]*SORA[\s\S]*CLARIS/,
    )
    assert.equal(await page.locator('.road-lineup a[href*="/lineup/"]').count(), 16)
    if (!mobile) await page.click('#wide')
    await page.locator('#search').fill('R4000')
    await page.keyboard.press('Enter')
    await check(page, (mobile ? 'mobile' : 'desktop') + ' Shimano ROAD reference')
    assert.equal(
      await page.getAttribute('.road-lineup a:focus', 'href'),
      'https://productinfo.shimano.com/en/lineup/tiagra-r4000-2x11',
    )
    assert(await page.isVisible('#panel .road-lineup a:focus'))
    if (!mobile) assert.equal(await page.getAttribute('#wide', 'aria-pressed'), 'false')
    assert(await page.locator('#panel').evaluate((panel) => panel.scrollWidth <= panel.clientWidth))
    await shot(page, mobile ? 'anatomy/road-mobile' : 'anatomy/road-desktop')
    await page.locator('#search').fill('105 机械')
    await page.keyboard.press('Enter')
    assert.equal(
      await page.getAttribute('.road-lineup a:focus', 'href'),
      'https://productinfo.shimano.com/en/lineup/105-r7100-2x12',
    )
    for (const [query, expected] of [
      ['CP Record 13', 'https://www.campagnolo.com/us-en/record-13/'],
      ['Force AXS D2', 'https://www.sram.com/en/sram/road/series/force-axs-d2'],
    ]) {
      await page.locator('#search').fill(query)
      await page.keyboard.press('Enter')
      assert.equal(await page.getAttribute('.road-lineup[open] a:focus', 'href'), expected)
    }
    await page.click('.brand')
    if (mobile) {
      await page.click('.quick-build [data-config]')
      await tab('groupset')
    }
    assert.equal(await field('groupset').inputValue(), 'dura-ace', 'reference preserves the build')
    await pick('brand', 'SRAM')
    assert.equal(await field('groupset').inputValue(), 'red')
    assert(await page.locator('[data-build=brake][value=rim]').isDisabled())
    assert((await page.innerText('.gear-note')).includes('48/35T'))
    if (!mobile) {
      await shot(page, 'dogma-red-axs')
      await pick('groupset', 'force')
      assert(await page.locator('[data-build=brake][value=rim]').isDisabled())
      await visit('rear-derailleur')
      assert(await page.isVisible('.road-docs a[href$="/rd-frc-e-d2"]'))
      assert(await page.isVisible('.road-docs a[href*="2bJvdvYz3DCAfCZVNeUucG"]'))
      await page.click('.road-docs [data-library]')
      assert.equal(await library.getByLabel('文档品牌').inputValue(), 'SRAM')
      await page.keyboard.press('Escape')
      assert.equal(await page.innerText('#panel h1'), '后拨')
      await page.click('.brand')
      await pick('groupset', 'red')
    }
    if (mobile) await tab('cockpit')
    const integrated = await image()
    await press('cockpit', 'split')
    assert(!(await image()).equals(integrated))
    if (mobile) await tab('wheelset')
    await pick('wheelset', 'rapide')
    assert.equal(await field('front').inputValue(), '51')
    assert.equal(await field('rear').inputValue(), '60')
    await pick('diameter', '584')
    await pick('width', '25')
    await pick('front', '28')
    await pick('rear', '80')
    assert.equal(await field('diameter').inputValue(), '584')
    await shot(page, mobile ? '390-config' : '1440-config')
    if (mobile) {
      await tab('groupset')
      await pick('groupset', 'rival')
      assert.equal(await field('groupset').inputValue(), 'rival')
      assert(await page.locator('[data-build=brake][value=rim]').isDisabled())
      await press('brake', 'cable-disc')
      assert.match(await page.innerText('#config'), /Rival 22 DoubleTap/)
      await shot(page, 'anatomy/cable-mobile')
      await page.click('#handle')
      await check(page, 'mobile SRAM Rival 22 on disc frame')
      await shot(page, '390-config-collapsed')
      await page.click('.quick-build [data-config]')
      await homeConfig()
      await field('reset').click()
      await wait()
      assert.equal(await field('frameset').inputValue(), 'sl8')
      return
    }
    await page.reload()
    await check(page, 'custom build after reload')
    assert(await page.isHidden('#tree'), 'chart search preserves the saved wide view')
    await page.click('#wide')
    for (const [key, value] of Object.entries({
      frameset: 'dogma',
      groupset: 'red',
      width: '25',
      diameter: '584',
      front: '28',
      rear: '80',
    }))
      assert.equal(await field(key).inputValue(), value)
    await page.click('#demo')
    await wait()
    assert.equal(await page.innerText('output'), '100%')
    await pick('frameBrand', 'Trek')
    assert.equal(await field('frameset').inputValue(), 'madone')
    assert.equal(await page.innerText('output'), '100%')
    await shot(page, '1440-config-exploded')
    await page.click('#demo')
    await pick('brand', 'Campagnolo')
    assert(await page.locator('[data-build=brake][value=rim]').isDisabled())
    await visit('cassette')
    assert(await page.isVisible('.road-docs a[href$="C-CS-SUPER-RECORD-WRL-DB-12S-UM1"]'))
    await page.click('.brand')
    await pick('groupset', 'chorus')
    assert.equal(await field('groupset').inputValue(), 'chorus')
    assert(await page.locator('[data-build=brake][value=rim]').isDisabled())
    const savedBike = await page.evaluate(() => localStorage.getItem('roadbike.build.v1'))
    await visit('rim-brake')
    assert.equal(await page.locator('[data-mount]').count(), 0)
    assert.match(await page.innerText('.fitted'), /当前车架仅支持碟刹/)
    await shot(page, 'rim-front')
    await page.click('[data-wheel=rear]')
    await wait()
    await shot(page, 'rim-rear')
    await visit('brake-cable')
    await shot(page, 'rim-cable')
    await visit('shifter-cable')
    assert(files.includes('chorus-shifter.glb'))
    assert(await page.locator('.label[data-id=shifter-cable]').count())
    assert.equal(await page.locator('.label[data-id=shifter-master]').count(), 0)
    await shot(page, 'chorus-shifter')
    assert.equal(await page.evaluate(() => localStorage.getItem('roadbike.build.v1')), savedBike)
    await visit('shifter')
    await page.click('[data-enter=shifter]')
    await wait()
    assert(await page.locator('.label[data-id=shifter-master]').count())
    assert.equal(await page.locator('.label[data-id=shifter-cable]').count(), 0)
    await visit('cassette')
    assert.equal(await page.locator('.road-docs a[href*="shimano.com"]').count(), 0)
    assert(await page.isVisible('.road-docs a[href$="C-CS-SUPER-RECORD-12S-TM1EN"]'))
    const brands = await page.innerText('.brands')
    assert.match(brands, /Shimano/)
    assert.match(brands, /SRAM/)
    assert.match(brands, /Campagnolo/)
    assert.doesNotMatch(brands, /105|Dura-Ace|顶级|性价比|Force/)
    assert((await page.innerText('#panel [data-pane=info] dl')).includes('N3W'))
    await page.click('[data-enter=cassette]')
    await wait()
    assert(files.includes('chorus-cassette.glb'))
    assert.equal(await page.locator('[data-cog]').count(), 12)
    await shot(page, 'chorus-cassette')
    await page.getByRole('button', { name: '11T', exact: true }).click()
    await wait()
    assert.match(await page.innerText('#panel [data-pane=info] dl'), /4.36/)
    await shot(page, 'chorus-11t')
    await page.click('[data-cog="0"]')
    await wait()
    assert.match(await page.innerText('#panel [data-pane=info] dl'), /29T/)
    await visit('tire')
    assert.doesNotMatch(await page.innerText('#panel'), /顶级|国产与高性价比/)
    await visit('rim')
    await page.click('#panel .primary[data-enter=rim]')
    await wait()
    const rear = await image()
    await page.click('[data-wheel=front]')
    await wait()
    assert(!(await image()).equals(rear), 'front and rear rim sections must differ')
    await pick('width', '19')
    await shot(page, 'custom-rim-section')
    await page.click('.brand')
    await wait()
    assert.equal(await field('width').inputValue(), '19')
    await homeConfig()
    await field('reset').click()
    await wait()
    for (const id of ['front-derailleur', 'rear-derailleur', 'crankset']) {
      await visit(id)
      await shot(page, 'dura-ace-' + id)
      await page.click(`[data-enter="${id}"]`)
      await wait()
      assert((await page.locator('.label').count()) >= 4)
    }
    await visit('caliper')
    await shot(page, 'disc-front')
    await page.click('[data-wheel=rear]')
    await wait()
    await shot(page, 'disc-rear')
    await page.click('[data-mount]')
    assert.equal(await page.getAttribute('[data-mount]', 'aria-pressed'), 'false')
    await page.click('[data-enter=caliper]')
    await wait()
    assert(await page.locator('.label[data-id=caliper-adapter]').count())
    await shot(page, 'caliper-expanded')
    await page.click('.brand')
    await wait()
    await page.route('**/options/tcr.glb', (route) => route.abort(), { times: 1 })
    await tab('frameset')
    await field('frameBrand').selectOption('Giant')
    await page.waitForFunction(
      () => document.querySelector('[data-build=frameset]').value === 'sl8',
    )
    await pick('frameBrand', 'Giant')
    assert.equal(await field('frameset').inputValue(), 'tcr')
    let resume
    const gate = new Promise((resolve) => {
      resume = resolve
    })
    await page.route('**/options/aeroad.glb', async (route) => {
      await gate
      await route.continue()
    })
    const slow = page.waitForRequest('**/options/aeroad.glb')
    await field('frameBrand').selectOption('Canyon')
    await slow
    await pick('frameBrand', 'Specialized')
    assert.equal(await field('frameset').inputValue(), 'sl8')
    const ready = page.waitForResponse('**/options/aeroad.glb')
    resume()
    await ready
    await wait()
    assert.equal(await field('frameset').inputValue(), 'sl8')
    // Changing parts preserves zoom. Normalize the camera after visiting
    // several close-ups and a smaller wheel size before comparing pixels.
    await page.click('#reset')
    await wait()
    const restored = await settledImage()
    if (!restored.equals(defaultBike)) {
      await writeFile('qa/factor/before-reset.png', defaultBike)
      await writeFile('qa/factor/after-reset.png', restored)
    }
    assert(restored.equals(defaultBike), 'reset and stale downloads preserve the original pixels')
    await checkWheelFit(page)
    await check(page, 'configurator models, variants, measurements, braking, reset and retry')
  } catch (error) {
    await shot(page, mobile ? 'mobile-config-failure' : 'desktop-config-failure')
    throw error
  } finally {
    await page.close()
  }
}

async function checkWheelFit(page) {
  const result = await page.evaluate(async () => {
    // Load the actual GLB through the viewer and measure the assembled geometry
    // in mm. Include both extremes and a round trip to the default wheel size.
    const { loadModel } = await import('./src/scene/model-registry.ts')
    const { choose, saveBuild, defaults } = await import('./src/state/build.ts')
    const { Raycaster } = await import('./@id/three')
    const bike = await loadModel('bike', () => {})
    const fit = []
    const { state } = await import('./src/state/store.ts')
    const { catalog } = await import('./src/content/load.ts')
    // A visible connector must survive on the assembled bike. Only opening
    // the hose should reveal the long run through the handlebar and frame.
    await bike.configure()
    bike.pose()
    bike.highlight()
    const stowed = bike.bounds('hose').max.y
    state.selected = catalog.get('hose')
    bike.highlight()
    const exposed = bike.bounds('hose').max.y
    state.selected = undefined
    if (stowed < 0.38 || stowed > 0.55 || exposed < 0.85)
      throw new Error('unexpected hose heights ' + stowed + ' / ' + exposed)

    if (choose('brake', 'rim').brake !== 'disc') throw new Error('SL8 accepted rim brakes')
    for (const id of ['rim-brake', 'brake-cable']) {
      state.selected = catalog.get(id)
      bike.highlight()
      if (bike.bounds(id).isEmpty()) throw new Error('missing comparison ' + id)
      for (const part of ['frame', 'fork', 'rim', 'caliper', 'rotor']) {
        if (!bike.bounds(part).isEmpty()) throw new Error(id + ' displayed with ' + part)
      }
    }
    state.selected = undefined
    bike.highlight()
    if (bike.bounds('caliper').isEmpty() || !bike.bounds('rim-brake').isEmpty())
      throw new Error('comparison did not restore disc brakes')
    saveBuild(choose('brake', 'cable-disc'))
    bike.highlight()
    for (const id of ['cable-caliper', 'disc-cable', 'rotor', 'di2-axs'])
      if (bike.bounds(id).isEmpty()) throw new Error('missing cable disc part ' + id)
    for (const id of ['caliper', 'hose', 'rim-brake', 'brake-cable', 'shift-cable'])
      if (!bike.bounds(id).isEmpty()) throw new Error('unexpected cable disc part ' + id)
    state.selected = catalog.get('rotor')
    bike.highlight()
    if (bike.bounds('cable-caliper').isEmpty()) throw new Error('rotor changed brake actuation')
    state.selected = undefined
    saveBuild(defaults)
    bike.highlight()

    // The large, interleaved frame uses a worker, unlike smaller tire
    // meshes. A ray through the down tube must hit the same triangle as
    // Three's standard picker, even with normalized Meshopt coordinates.
    const frame = bike.root.getObjectByName('MESH_frame_monocoque')
    const raycaster = new Raycaster()
    raycaster.ray.origin.set(0.2, 0.49, 1)
    const original = raycaster.intersectObject(frame)[0]
    if (!original) throw new Error('missing down tube before indexing')
    // Build the trees on the original 700C tires before testing a resize.
    const tires = bike.nodes.get('tire').getObjectsByProperty('isMesh', true)
    bike.accelerate()
    const deadline = performance.now() + 10000
    while (!frame.geometry.boundsTree || tires.some((mesh) => !mesh.geometry.boundsTree)) {
      if (performance.now() > deadline) throw new Error('frame or tire picking trees were not built')
      await new Promise(requestAnimationFrame)
    }
    const indexed = raycaster.intersectObject(frame)[0]
    if (indexed?.faceIndex !== original.faceIndex || indexed.point.distanceTo(original.point) > 1e-6)
      throw new Error('indexed picking changed the down tube hit')
    for (const selection of [
      defaults,
      {
        ...defaults,
        diameter: 584,
        front: 28,
        rear: 80,
        width: 19,
        tireWidth: 23,
        bed: 'hooked',
      },
      { ...defaults, diameter: 622, front: 80, rear: 28, width: 25, tireWidth: 32 },
      defaults,
    ]) {
      saveBuild(selection)
      await bike.configure()
      bike.pose()
      bike.highlight()
      for (const side of ['front', 'rear']) {
        const center = bike.nodes.get(side === 'front' ? 'spokes' : 'rim').position
        const r = {
          side,
          diameter: selection.diameter,
          depth: selection[side],
          width: selection.width,
          tireWidth: selection.tireWidth,
        }
        for (const kind of ['rim', 'tire', 'spokes', 'tube-valve', 'brake-track', 'rim-brake']) {
          const anchor = bike.root.getObjectByName('MESH_' + kind + '-' + side)
          let min = Infinity,
            max = 0,
            half = 0
          anchor.traverse((child) => {
            if (!child.isMesh) return
            if (kind === 'rim-brake' && child.material.name !== 'RBA.brake-insert') return
            const attr = child.geometry.getAttribute('position')
            const pos = center.clone()
            for (let i = 0; i < attr.count; i++) {
              pos
                .fromBufferAttribute(attr, i)
                .applyMatrix4(child.matrixWorld)
                .sub(center)
                .multiplyScalar(1000)
              const radius = Math.hypot(pos.x, pos.y)
              min = Math.min(min, radius)
              max = Math.max(max, radius)
              half = Math.max(half, Math.abs(pos.z))
            }
          })
          r[kind] = [min, max, half].map((n) => Number(n.toFixed(2)))
          if (kind === 'tire') {
            // Pick halfway up the measured sidewall from the drive side.
            raycaster.ray.origin.copy(center)
            raycaster.ray.origin.y += (min + max) / 2000
            raycaster.ray.origin.z += 0.5
            r.tirePicked = raycaster.intersectObject(anchor).length > 0
          }
        }
        fit.push(r)
      }
    }
    return fit
  })
  await writeFile('qa/wheel-fit.json', JSON.stringify(result, null, 2) + '\n')
  for (const r of result) {
    assert(r.tirePicked, `missed ${r.side} tire on ${r.diameter} mm wheel`)
    assert.equal(r.tire[1].toFixed(1), (r.diameter / 2 + r.tireWidth).toFixed(1))
    assert(Math.abs(r.rim[0] - (r.diameter / 2 - r.depth)) < 0.05, 'rim fairing depth')
    assert(Math.abs(r.rim[0] - r.spokes[1]) < 0.5, 'nipple to rim')
    assert(Math.abs(r.rim[0] - r['tube-valve'][1]) < 2, 'valve to rim')
    assert(Math.abs(r.rim[1] - r.tire[1] + r.tireWidth - 3) < 0.1, 'tire to rim')
    assert(
      r['rim-brake'][0] < r['rim-brake'][1] &&
        r['rim-brake'][0] >= r['brake-track'][0] && r['rim-brake'][1] <= r['brake-track'][1],
      'pad rests within track',
    )
  }
  assert.deepEqual(result.slice(0, 2), result.slice(-2))
}
