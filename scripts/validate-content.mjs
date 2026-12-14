import { readModel, triangleLimits } from './glb.mjs'
import { checkMotion } from './check-motion.mjs'
import assert from 'node:assert/strict'
import { readFileSync, readdirSync } from 'node:fs'
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { MeshoptDecoder } from 'meshoptimizer'
import { BufferAttribute, Triangle } from 'three'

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
assert.equal(details.length, 20)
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
assert(bike.triangles <= triangleLimits.bike, `bike: ${bike.triangles} > ${triangleLimits.bike} triangles`)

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
    const limit = owner.detail.startsWith('hub-') ? triangleLimits.hub : triangleLimits.detail
    assert(triangles <= limit, `${name}: ${triangles} > ${limit} triangles`)
  }
  if (json.extensionsUsed?.includes('EXT_meshopt_compression'))
    assert(bytes <= (owner ? 4000000 : 8000000), name)
  report.push({ name: name + '.glb', bytes, triangles, clips: clips.join(', ') })
}
console.table(report)

const options = JSON.parse(readFileSync('content/builds.json', 'utf8'))
// The study keeps the photographs local. Count distinct per-image links
// in each numbered board without fetching third-party media during CI.
const boards = readFileSync('docs/REFERENCES.md', 'utf8').split(/^#### /m)
for (const item of options.groupset) {
  const title = item.brand + ' ' + item.model
  const board = boards.find((text) => text.startsWith(title + '\n'))
  assert(board, title + ' missing photo board')
  const urls = [...board.matchAll(/\[\d+ [^\]]+\]\(<(https:\/\/[^>]+)>\)/g)].map((m) => m[1])
  assert(new Set(urls).size > 10, title + ' needs more than ten distinct references')
}
console.log('建模参考通过 ·', options.groupset.length, '套独立图板')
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
      if (item.axle === 'qr') {
        assert.deepEqual(item.brakes, ['rim'], item.id)
        assert(!frame.json.nodes.some((n) => n.extras?.brake === 'disc'), item.id)
        for (const name of ['frame-rim-mount', 'fork-rim-mount', 'rim-brake-front', 'rim-brake-rear'])
          assert(frame.json.nodes.some((n) => n.name === 'MESH_' + name), item.id + ' ' + name)
      }
      assert(
        frame.json.nodes.some((n) => n.name === 'MESH_frame-name' && n.extras.lettering),
        item.id,
      )
    }
    if (category === 'groupset') {
      const shifter = readModel(index ? 'variants/' + item.id + '-shifter' : 'detail/shifter')
      for (const [id, kind] of [['shifter-master', 'hydraulic'], ['shifter-cable', 'cable']]) {
        const part = shifter.json.nodes.find((n) => n.extras?.id === id)
        assert.equal(part?.extras.actuation, kind, item.id + ' ' + id)
        assert(shifter.json.nodes.some((n) => n.name === 'MESH_hood-' + kind && n.extras.actuation === kind))
      }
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
      frameset: [
        'frame', 'fork', 'seatpost',
        ...(item.brand === 'Factor' || item.axle === 'qr' ? ['headset'] : []),
        ...(item.axle === 'qr' ? ['thru-axle', 'hanger', 'rim-brake', 'brake-cable'] : []),
      ],
      cockpit: [
        ...(item.type === 'split' ? ['stem', 'handlebar'] : ['integrated-cockpit']),
        'bar-tape',
        'bar-end',
        'computer-mount',
      ],
      wheelset: ['hub', 'rim', 'spokes'],
      rotor: ['rotor'],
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
// Every construction in the selector has a still and its own variant in the
// detail scene, under exactly the layers the directory lists for it.
const rotorDetail = readModel('detail/rotor').json
for (const item of options.rotor) {
  const variants = rotorDetail.nodes.filter((n) => n.extras?.rotorType === item.type)
  assert(variants.length >= 2, item.id)
  assert(readFileSync('public/previews/' + (index(item) ? 'rotor-' + item.type : 'rotor') + '.png').length, item.id)
}
function index(item) {
  return options.rotor.indexOf(item)
}
// The chain comparison (src/state/chains.ts) shows one chainType at a time.
const chainDetail = readModel('detail/chain').json
for (const [i, id] of ['m9100', 'm8100', 'red', 'force', 'pc1130', 'generic'].entries()) {
  const variants = chainDetail.nodes.filter((n) => n.extras?.chainType === id)
  assert.equal(variants.length, 5, id)
  assert(readFileSync('public/previews/' + (i ? 'chain-' + id : 'chain') + '.png').length, id)
}
console.log('搭配通过 · 选件缩略图、装配节点、锚点、套件细节与动画')
await checkMotion(options.groupset)

// Check the actual decoded buffers. A valid Blender face can collapse when
// its positions are quantized, even if its three indices are still distinct.
await MeshoptDecoder.ready
const io = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.decoder': MeshoptDecoder })
const files = readdirSync('public/models', { recursive: true }).filter((f) => f.endsWith('.glb'))
const triangle = new Triangle()
for (const file of files) {
  const doc = await io.read('public/models/' + file)
  for (const mesh of doc.getRoot().listMeshes()) {
    for (const primitive of mesh.listPrimitives()) {
      const positions = new BufferAttribute(primitive.getAttribute('POSITION').getArray(), 3)
      const indices = primitive.getIndices().getArray()
      assert(indices.length && indices.length % 3 === 0, file + ' ' + mesh.getName())
      for (let i = 0; i < indices.length; i += 3) {
        triangle.setFromAttributeAndIndices(positions, indices[i], indices[i + 1], indices[i + 2])
        if (!(triangle.getArea() > 0)) assert.fail(`${file} ${mesh.getName()} invalid face ${i / 3}`)
      }
    }
  }
}
console.log('网格通过 ·', files.length, '个 GLB，未检测到零面积三角面')
