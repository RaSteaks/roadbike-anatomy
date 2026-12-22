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
  const files = []
  page.on('response', (response) => {
    if (response.url().endsWith('.glb')) files.push(response.url().split('/').at(-1))
  })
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
    // Migrate an older build that tried to fit a disc-only rim and hub.
    await page.evaluate(() => localStorage.setItem('roadbike.build.v1',
      'frameset=c64&groupset=chorus&wheelset=black-five&hub=onyx&bed=hookless&nipple=molded&brake=disc&rotor=rotor-wave'))
    files.length = 0
    await page.reload()
    await check(page, 'old QR selection restored without disc parts')
    assert.equal(await field('wheelset').inputValue(), 'bora-wto')
    assert.equal(await field('nipple').inputValue(), 'external')
    assert.equal(await field('bed').inputValue(), 'hooked')
    assert.equal(await field('hub').count(), 0)
    assert.equal(await field('rotor').count(), 0)
    assert(!files.some((name) => name.startsWith('rotor-') || name === 'black-five.glb'))
    await pick('frameset', 'rimBuild', 'sl6')
    assert.equal(await field('groupset').inputValue(), 'dura-ace')
    assert.equal(await field('wheelset').inputValue(), 'bora-wto')
    assert.equal(await field('wheelset').locator('option').count(), 4)
    await pick('wheelset', 'wheelset', 'zonda')
    assert.equal(await field('tire').inputValue(), 'clincher')
    await page.fill('#search', '圈刹')
    assert.equal(await page.locator('#results [data-frame]').count(), 12)
    await visit('spokes')
    assert.match(await page.innerText('#panel'), /14 \/ 7 · G3/)
    await visit('hub')
    await page.click('#panel .primary[data-enter=thru-axle]')
    await ready()
    assert(files.includes('quick-release-zonda.glb'))
    await page.click('[data-clip=mech_qr]')
    await check(page, 'QR hub and eccentric lever')
    await shot(page, 'rim-qr')
    await page.click('.brand')
    await pick('frameset', 'rimBuild', 'foil-rc-rim')
    assert.equal(await field('brand').locator('option').count(), 1)
    await visit('rim-brake')
    await page.click('[data-wheel=rear]')
    await ready()
    assert.match(await page.innerText('#panel'), /BR-RS811-R/)
    assert(await page.locator('.road-docs a[href$="/BR-RS811-R"]').count())
    await shot(page, 'rim-under')
    await page.click('#panel .primary[data-enter=rim-brake]')
    await ready()
    assert(files.includes('rim-brake-under.glb'))
    await page.click('[data-wheel=front]')
    await ready()
    assert(files.includes('rim-brake-direct-dura-ace.glb'))
    await page.selectOption('#panel select[data-build=groupset]', 'ultegra')
    await ready()
    assert(files.includes('rim-brake-direct-ultegra.glb'))
    assert(await page.locator('.road-docs a[href$="/BR-R8110-F"]').count())
    await page.click('#panel [data-compare^="rim-brake|"]')
    await page.locator('.compare-status').waitFor({ state: 'hidden' })
    assert.equal(await page.inputValue('[data-side=a]'), 'direct-ultegra')
    assert.equal(await page.locator('[data-side=a] option').count(), 9)
    await page.selectOption('[data-component]', 'quick-release')
    await page.locator('.compare-status').waitFor({ state: 'hidden' })
    assert.equal(await page.locator('[data-side=a] option').count(), 4)
    await page.selectOption('[data-component]', 'shifter')
    await page.locator('.compare-status').waitFor({ state: 'hidden' })
    assert.equal(await page.locator('[data-side=a] option').count(), 4)
    assert.doesNotMatch(await page.innerText('.compare-table'), /碟刹手柄/)
    await page.click('#library [data-return]')
    await check(page, 'rim part comparison')
    await page.click('.brand')
    await ready()
    await checkRimGeometry(page)
    await check(page, 'rim tracks, pad travel, kits and rear brake positions')
  } catch (error) {
    await shot(page, 'rim-failure')
    throw error
  } finally {
    await page.close()
  }
}

async function checkRimGeometry(page) {
  // Inspect the meshes actually installed and resized by the viewer. The
  // shared bike file also contains comparison components that must stay hidden.
  const measurements = await page.evaluate(async () => {
    const { loadModel } = await import('./src/scene/model-registry.ts')
    const { build, choose, options, setBuild } = await import('./src/state/build.ts')
    const bike = await loadModel('bike', () => {})
    const measurements = []
    const setups = options.frameset.filter((f) => f.rimMount).map((f) => ['rimBuild', f.id])
    setups.push(['rimBuild', 'sl6'], ['groupset', 'rival'], ['wheelset', 'rs500'], ['width', '21'],
      ['wheelset', 'pr-oxic'], ['groupset', 'chorus'], ['wheelset', 'bora-wto'], ['width', '15'])
    try {
      for (const [field, value] of setups) {
        const current = choose(field, value)
        setBuild(current)
        await bike.configure()
        bike.pose()
        bike.highlight()
        for (const id of ['rotor', 'rotor-mount', 'caliper', 'cable-caliper', 'disc-cable', 'hose'])
          if (!bike.bounds(id).isEmpty()) throw new Error(current.frameset.id + ' displays ' + id)
        for (const id of ['rim-brake', 'brake-cable', 'thru-axle', 'hub', 'rim', 'shifter'])
          if (bike.bounds(id).isEmpty()) throw new Error(current.frameset.id + ' missing ' + id)
        const pair = bike.nodes.get('rim-brake').children
        if (pair.length !== 2) throw new Error('wrong caliper count')
        for (const side of ['front', 'rear']) {
          const center = bike.nodes.get(side === 'front' ? 'spokes' : 'rim').position
          const brake = bike.root.getObjectByName('MESH_rim-brake-' + side)
          const land = bike.root.getObjectByName('MESH_brake-track-' + side)
          const spoke = bike.root.getObjectByName('MESH_spokes-' + side)
          const pad = { min: Infinity, max: 0, faces: [Infinity, Infinity] }
          const track = { min: Infinity, max: 0, faces: [0, 0] }
          for (const [part, extent] of [[brake, pad], [land, track]]) {
            part.traverseVisible((mesh) => {
              if (!mesh.isMesh || (part === brake && mesh.material.name !== 'RBA.brake-insert')) return
              const points = mesh.geometry.attributes.position
              const p = center.clone()
              for (let i = 0; i < points.count; i++) {
                p.fromBufferAttribute(points, i).applyMatrix4(mesh.matrixWorld).sub(center).multiplyScalar(1000)
                const r = Math.hypot(p.x, p.y)
                extent.min = Math.min(extent.min, r)
                extent.max = Math.max(extent.max, r)
                const face = Number(p.z > 0)
                const fn = part === brake ? Math.min : Math.max
                extent.faces[face] = fn(extent.faces[face], Math.abs(p.z))
              }
            })
          }
          measurements.push({
            frame: current.frameset.id, side, pad, track, kit: current.groupset.id,
            actual: brake.userData.rimKit, height: brake.getWorldPosition(center.clone()).y,
            expectedWidth: current.wheelset.outer + current.width - current.wheelset.width,
            expectedSpokes: current.wheelset.spokes[Number(side === 'rear')], spokes: spoke.userData.spokeCount,
          })
        }
      }
    } finally {
      setBuild(build)
    }
    return measurements
  })
  for (const row of measurements) {
    const label = row.frame + ' ' + row.side + ' ' + row.kit
    const under = row.frame === 'foil-rc-rim' && row.side === 'rear'
    assert.equal(row.actual, under ? 'under' : row.kit, label)
    assert(under ? row.height < 0.3 : row.height > 0.55, label + ' mounting location')
    assert.equal(row.spokes, row.expectedSpokes, label)
    assert(row.track.min <= row.pad.min && row.pad.min < row.pad.max && row.pad.max <= row.track.max, label)
    for (const [side, face] of row.track.faces.entries()) {
      assert(Math.abs(face * 2 - row.expectedWidth) < 0.12, label + ' track width')
      const gap = row.pad.faces[side] - face
      assert(gap > 0.95 && gap < 1.2, label + ' gap ' + gap)
    }
  }
}
