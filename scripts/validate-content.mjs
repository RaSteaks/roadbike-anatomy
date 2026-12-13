import { readModel } from './glb.mjs'
import { checkMotion } from './check-motion.mjs'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'

const categories = ['frameset', 'wheelset', 'groupset', 'cockpit', 'saddle', 'pedals']
const catalog = categories.map((id) => JSON.parse(readFileSync(`content/${id}.json`, 'utf8')))
const parts = new Map()
function validate(node, level) {
  const id = node.id
  assert.match(id, /^[a-z][a-z0-9-]+$/)
  assert(!parts.has(id), id)
  parts.set(id, node)
  assert.equal(node.level, level, id)
  assert.deepEqual(node.mesh, [['', 'CAT_', 'SUB_', 'PART_'][level] + id])
  for (const value of [
    node.name_zh,
    node.name_en,
    node.summary,
    node.description,
    ...node.anatomy,
    ...node.tips,
  ]) {
    assert(typeof value === 'string' && value.trim(), id)
  }
  assert(node.description.length >= 150 && node.description.length <= 400, id)
  assert(node.anatomy.length && node.specs.length, id)
  for (const spec of node.specs) assert(spec.label?.trim() && spec.value?.trim(), id)
  assert(node.brands.length > 0, id)
  assert.equal(new Set(node.brands).size, node.brands.length, id + ' duplicate brand')
  for (const brand of node.brands) {
    assert(typeof brand === 'string' && brand.trim(), id)
    assert.doesNotMatch(
      brand,
      /^(Shimano|SRAM|Campagnolo|DT Swiss|Sapim|Wahoo|LOOK|Garmin|Favero) /,
      id,
    )
  }
  for (const m of node.mechanisms ?? [])
    assert(m.clip.startsWith('mech_') && m.label && m.caption, id)
  for (const child of node.children ?? []) validate(child, level + 1)
}
for (const category of catalog) validate(category, 1)
const details = [...parts.values()].filter((p) => p.detail)
assert.equal(details.length, 17)
console.log(`内容通过 · ${catalog.length} 大类 · ${parts.size} 节点 · ${details.length} 细节场景`)

const bike = readModel('bike')
function checkNodes(json, items) {
  for (const part of items) {
    const matches = json.nodes.filter((n) => n.name === part.mesh[0])
    assert.equal(matches.length, 1, part.id)
    const node = matches[0]
    assert(node.children?.length && node.extras.id === part.id, part.id)
    assert.equal(node.extras.level, part.level, part.id)
    assert.equal(node.extras.explode_dir.length, 3, part.id)
    assert(
      json.nodes.some((n) => n.name === 'CAM_' + part.id && n.extras.target?.length === 3),
      part.id,
    )
  }
}
checkNodes(
  bike.json,
  [...parts.values()].filter((p) => p.level < 3),
)
console.log('整车', bike.bytes, 'bytes', bike.triangles, 'tris', bike.json.nodes.length, 'nodes')
assert(bike.triangles <= 600000)

function checkClip(json, name, expected) {
  const clip = json.animations.find((a) => a.name === name)
  assert(clip, name)
  const targets = clip.channels.map((channel) => json.nodes[channel.target.node].name)
  assert.deepEqual(new Set(targets), new Set(expected), name)
  assert(
    clip.channels.every((channel) => channel.target.path === 'translation'),
    name,
  )
  assert.equal(json.accessors[clip.samplers[0].input].max[0], 2)
}
assert.equal(bike.json.animations.length, 7)
checkClip(bike.json, 'L1_explode', [
  ...catalog.map((c) => c.mesh[0]),
  ...bike.json.nodes.filter((n) => n.name.startsWith('CAT_wheelset_')).map((n) => n.name),
])
for (const category of catalog)
  checkClip(
    bike.json,
    'L2_' + category.id,
    category.children.flatMap((c) => c.mesh),
  )
console.log('动画通过 ·', bike.json.animations.map((a) => a.name).join(' / '))

const report = []
for (const owner of [null, ...details]) {
  const name = owner ? 'detail/' + owner.detail : 'bike'
  const { json, bytes, triangles } = readModel(name)
  const clips = json.animations.map((a) => a.name)
  if (owner) {
    const pieces = owner.children ?? []
    checkNodes(json, pieces)
    assert.deepEqual(
      new Set(clips),
      new Set(['L3_explode', ...(owner.mechanisms ?? []).map((m) => m.clip)]),
      name,
    )
    const movement = json.animations.find((a) => a.name === 'L3_explode')
    const targets = movement.channels.map((c) => json.nodes[c.target.node].name)
    for (const part of pieces) assert(targets.includes(part.mesh[0]), part.id)
    assert(triangles <= (owner.id === 'hub' ? 400000 : 300000), name)
  }
  if (json.extensionsUsed?.includes('EXT_meshopt_compression'))
    assert(bytes <= (owner ? 4000000 : 8000000), name)
  report.push({ name: name + '.glb', bytes, triangles, clips: clips.join(', ') })
}
console.table(report)

const options = JSON.parse(readFileSync('content/builds.json', 'utf8'))
const expected = new Map(
  bike.json.nodes.filter((n) => n.name.startsWith('SUB_')).map((n) => [n.name, n]),
)
for (const [category, items] of Object.entries(options)) {
  assert.equal(new Set(items.map((item) => item.id)).size, items.length)
  for (const [index, item] of items.entries()) {
    assert(readFileSync('public/previews/options/' + item.id + '.png').length > 0, item.id)
    if (category === 'frameset') {
      if (item.cockpit || item.wheelset) {
        assert(options.cockpit.some((bar) => bar.id === item.cockpit), item.id)
        assert(options.wheelset.some((wheel) => wheel.id === item.wheelset), item.id)
      }
      const frame = index ? readModel('options/' + item.id) : bike
      assert(
        frame.json.nodes.some((n) => n.name === 'MESH_frame-name' && n.extras.lettering),
        item.id,
      )
    }
    if (category === 'groupset') {
      const file = index ? 'variants/' + item.id + '-cassette' : 'detail/cassette'
      const cogs = readModel(file)
        .json.nodes.filter((n) => n.extras?.sprocketIndex !== undefined)
        .sort((a, b) => a.extras.sprocketIndex - b.extras.sprocketIndex)
      assert.deepEqual(
        cogs.map((n) => n.extras.sprocketTeeth),
        item.cogs,
        file,
      )
    }
    if (!index || (category === 'cockpit' && item.id === item.type)) continue
    if (category === 'wheelset' && !item.spokes) continue
    const { json, bytes } = readModel('options/' + item.id)
    assert(bytes < 2000000, item.id)
    const ids = {
      frameset: ['frame', 'fork', 'seatpost', ...(item.brand === 'Factor' ? ['headset'] : [])],
      cockpit: [
        ...(item.type === 'split' ? ['stem', 'handlebar'] : ['integrated-cockpit']),
        'bar-tape',
        'bar-end',
        'computer-mount',
      ],
      wheelset: ['hub', 'rim', 'spokes'],
      groupset: [
        'crankset',
        'power-meter',
        'cassette',
        'chain',
        'front-derailleur',
        'rear-derailleur',
        'shifter',
        'di2-axs',
        'shift-cable',
      ],
    }[category]
    const sub = json.nodes.filter((n) => n.name.startsWith('SUB_'))
    assert.deepEqual(new Set(sub.map((n) => n.extras.id)), new Set(ids), item.id)
    for (const node of sub) {
      assert(node.children?.length, node.name)
      assert.deepEqual(node.extras.origin_mm, expected.get(node.name).extras.origin_mm, node.name)
      if (category === 'wheelset') {
        const slots = expected.get(node.name).children.map((i) => bike.json.nodes[i].name)
        for (const index of node.children) {
          const mesh = json.nodes[index]
          const slot = mesh.extras?.slot ?? mesh.name.slice('MESH_'.length)
          assert(slots.includes('CAT_wheelset_' + slot), item.id + ' ' + slot)
        }
        if (node.extras.id === 'spokes') {
          for (const [side, index] of [['front', 0], ['rear', 1]]) {
            const mesh = json.nodes.find((m) => m.name === 'MESH_spokes-' + side)
            assert.equal(mesh.extras.spokeCount, item.spokes[index], item.id)
          }
        }
      }
    }
    if (category !== 'groupset') continue
    for (const id of ['shifter', 'front-derailleur', 'rear-derailleur', 'crankset', 'cassette']) {
      const part = parts.get(id)
      const variant = readModel('variants/' + item.id + '-' + part.detail)
      checkNodes(variant.json, part.children)
      assert.deepEqual(
        new Set(variant.json.animations.map((clip) => clip.name)),
        new Set(['L3_explode', ...(part.mechanisms ?? []).map((m) => m.clip)]),
        item.id + ' ' + id,
      )
    }
  }
}
console.log('搭配通过 · 选件缩略图、装配节点、锚点、套件细节与动画')
await checkMotion(options.groupset)
