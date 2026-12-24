import assert from 'node:assert/strict'
import {
  crossChain, estimateCircumference, gearTable, measure, nearestGear, parseTeeth, similarGear,
} from '../src/state/cadence.ts'
import { CadenceMotion, pitch } from '../src/scene/cadence-motion.ts'
import { readModel } from './glb.mjs'

function close(actual, expected, tolerance = 1e-9) {
  assert(Math.abs(actual - expected) < tolerance, `${actual} vs ${expected}`)
}

function checkLinks(drive, count) {
  assert.equal(drive.pins.length, count)
  close(drive.path.length, count, .0001)
  for (const [i, a] of drive.pins.entries()) {
    const b = drive.pins[(i + 1) % count]
    close(Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z), pitch, .05)
  }
}

export function checkCadence(kits) {
  const kit = kits[0]
  const mm = estimateCircumference({ diameter: 622, tireWidth: 28 })
  assert.equal(mm, 2130)
  assert.equal(estimateCircumference({ diameter: 584, tireWidth: 28 }), 2011)
  const fixed = { mode: 'rpm', value: 90 }
  const initial = measure({ front: 50, rear: 17 }, mm, fixed)
  const next = { front: 50, rear: 19 }
  const locked = { mode: 'speed', value: initial.speed }
  close(initial.distance, 6.26470588235294)
  close(initial.speed, 33.82941176470588)
  close(measure(next, mm, fixed).speed, 30.26842105263158)
  close(measure(next, mm, locked).rpm, 100.58823529411765)
  close(measure(next, 2100, { mode: 'speed', value: 30 }).rpm, 90.47619047619048)
  close(measure(initial, mm, locked).rpm, 90)
  assert.deepEqual(similarGear(kit, measure(next, mm, fixed)), { front: 34, rear: 13 })
  assert.deepEqual(nearestGear(kit, { front: 42, rear: 18 }), next)
  assert.equal(measure(next, mm, { mode: 'rpm', value: 0 }).speed, 0)
  assert.equal(measure(next, mm, { mode: 'speed', value: 0 }).rpm, 0)
  assert.deepEqual(parseTeeth(' 34 / 50 ', 'rings'), [50, 34])
  assert.deepEqual(parseTeeth('11, 12，13  15、17', 'cogs'), [17, 15, 13, 12, 11])
  for (const s of ['', '1.5', '-8', '11-30', '11,,12', '17,17', '9,0', '1e1', '11,12,13,14,15,16,17,18,19,20,21,22,23,24'])
    assert.equal(typeof parseTeeth(s, 'cogs'), 'string', s)
  assert.equal(typeof parseTeeth('50/40/30', 'rings'), 'string')
  const single = { ...kit, rings: [42], cogs: [52, 42, 30, 17, 10] }
  assert.equal(similarGear(single, measure({ front: 42, rear: 17 }, mm, fixed)), undefined)
  assert.equal(crossChain(single, { front: 42, rear: 10 }), false)
  assert.equal(gearTable(single, mm, fixed)[0][1].distance, 2.13)
  const extreme = { ...kit, rings: [66, 20], cogs: [52, 9] }
  const demo = new CadenceMotion(extreme, mm, measure({ front: 66, rear: 9 }, mm, fixed))
  assert.equal(demo.layout, undefined)
  assert.equal(demo.advance(1, 1), 1)
  close(demo.wheel, 7.333333333333333)

  const asset = readModel('variants/cadence')
  assert(asset.json.extensionsUsed.includes('EXT_meshopt_compression'))
  assert.equal(asset.json.animations?.length ?? 0, 0)
  const anchors = asset.json.nodes.filter((node) => node.extras?.labPart)
  const names = anchors.map((node) => node.extras.labPart)
  assert.equal(new Set(names).size, names.length)
  for (const node of anchors) {
    assert(node.children?.length, node.name)
    assert.deepEqual(node.extras.origin_mm, [0, 0, 0])
  }
  for (const key of ['crank', 'cups', 'spider', 'front-mount', 'front-lever', 'front-guide', 'hub', 'lockring', 'wheel', 'cage',
    'bearing', 'carrier', 'hanger', 'stay', 'link-outer', 'link-inner', 'link-flat',
    ...kits.flatMap((k) => k.pulleys.map((n) => 'pulley-' + n))])
    assert(names.includes(key), key)

  // Check every preset against the catalog and exercise both directions
  // through the entire chain, including the closing pin on the return side.
  let combinations = 0
  for (const k of [...kits, single]) {
    const table = gearTable(k, mm, fixed)
    assert.equal(table.length, k.rings.length)
    assert(table.every((row) => row.length === k.cogs.length && row.every((r, i) => !i || row[i-1].speed < r.speed)))
    const drive = new CadenceMotion(k, mm, table[0][0])
    const count = drive.pins.length
    assert(count > 0 && count % 2 === 0, k.id)
    if (k === single) assert.equal(drive.layout.frontMount, undefined)
    if (k === kit) assert.equal(count, 110)
    for (const r of table.flat()) {
      drive.select(r)
      assert.equal(drive.path.spans[0].wheel.teeth, r.front)
      assert.equal(drive.path.spans[3].wheel.teeth, r.rear)
      assert.equal(drive.path.spans[2].wheel.z, drive.path.spans[3].wheel.z)
      if (k !== single) close(drive.layout.frontMount.z + drive.forkOffset, drive.path.spans[0].wheel.z)
      const start = drive.crank
      const wheel = drive.wheel
      const travel = drive.travel
      for (let i = 0; i < 8; i++) {
        checkLinks(drive, count)
        drive.advance(1 / 12)
      }
      close(drive.crank - start, 1)
      close(drive.wheel - wheel, r.ratio)
      close(drive.travel - travel, r.front)
      close(measure(r, mm, { mode: 'speed', value: r.speed }).rpm, fixed.value)
      if (k !== single) combinations++
    }
  }

  // Interrupt a running rear shift with a front shift. Re-targeting should
  // not reset the curve to its first frame or leave the old gear queued.
  const drive = new CadenceMotion(kit, mm, initial)
  const mount = { ...drive.layout.frontMount }
  const outer = drive.forkOffset
  drive.select(measure(next, mm, locked), 'speed')
  drive.advance(.09)
  close(drive.forkOffset, outer)
  close(drive.path.spans[3].wheel.teeth, 18)
  assert(drive.path.spans[2].wheel.z < drive.path.spans[3].wheel.z)
  assert(drive.crank > .135 && drive.crank < .15, 'cadence accelerates gradually')
  const position = { ...drive.pins[0] }
  drive.select(measure({ front: 34, rear: 13 }, mm, locked), 'speed')
  assert.deepEqual(drive.pins[0], position)
  for (let i = 0; i < 30; i++) {
    drive.advance(.01)
    assert.deepEqual(drive.layout.frontMount, mount)
    checkLinks(drive, 110)
  }
  assert(!drive.shifting)
  assert.equal(drive.path.spans[0].wheel.teeth, 34)
  assert.equal(drive.path.spans[3].wheel.teeth, 13)
  close(outer - drive.forkOffset, 8)
  close(drive.wheel, 1.7205882352941178)
  const fixedCrank = new CadenceMotion(kit, mm, initial)
  fixedCrank.select(measure({ front: 34, rear: 17 }, mm, fixed), 'rpm')
  fixedCrank.advance(.14)
  // The guide leads the chain inward, then reverses from its current
  // position if the rider immediately switches back to the big ring.
  const midway = fixedCrank.forkOffset
  assert(midway > drive.forkOffset && mount.z + midway < fixedCrank.path.spans[0].wheel.z)
  close(fixedCrank.crank, .21)
  assert(fixedCrank.wheel > .42 && fixedCrank.wheel < .62, 'rear wheel slows during a front shift')
  fixedCrank.select(initial, 'rpm')
  fixedCrank.advance(0)
  close(fixedCrank.forkOffset, midway)
  fixedCrank.advance(.28)
  close(fixedCrank.forkOffset, outer)
  console.log(`传动实验室通过 · ${kits.length} 套 · ${combinations} 种组合 · ${names.length} 个模型锚点`)
}
