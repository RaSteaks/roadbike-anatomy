import { readModel } from './glb.mjs'
import { checkMotion } from './check-motion.mjs'
import { checkCadence } from './check-cadence.mjs'
import { tipGroups } from '../src/content/tips.ts'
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
  // Where it sits, the groupset's three jobs, and structured buying and care.
  if (node.where !== undefined) assert(typeof node.where === 'string' && node.where.trim(), id + ' where')
  for (const key of ['buy', 'care'])
    for (const item of node[key] ?? []) assert(typeof item === 'string' && item.trim(), id + ' ' + key)
  for (const problem of node.problems ?? [])
    assert(problem.symptom?.trim() && problem.cause?.trim() && problem.check?.trim(), id + ' problem')
  for (const child of node.children ?? []) validate(child, level + 1)
}
for (const category of catalog) validate(category, 1)
// Validate the same tip data the browser reads, including on builds without
// optional close-ups. Every article must have a stable catalogue target.
const tipIds = new Set()
for (const group of tipGroups) {
  for (const tip of group.items) {
    assert.match(tip.id, /^[a-z][a-z0-9-]+$/)
    assert(!tipIds.has(tip.id), 'Duplicate tip: ' + tip.id)
    tipIds.add(tip.id)
    assert(parts.has(tip.part), `Tip ${tip.id} refers to missing part ${tip.part}`)
    assert(tip.source[1].startsWith('https://'), tip.id + ' source')
  }
}
console.log(`Tips 通过 · ${tipGroups.length} 类 · ${tipIds.size} 条技巧及关联零件`)
// The groupset's parts are listed under its three jobs.
for (const child of parts.get('groupset').children)
  assert(['shift', 'drive', 'brake'].includes(child.role), child.id + ' role')
const details = [...parts.values()].filter((p) => p.detail)
assert.equal(details.length, 22)
console.log(`内容通过 · ${catalog.length} 大类 · ${parts.size} 节点 · ${details.length} 细节场景`)

// Groupset series and the brand-and-tier ladders of each part: every
// reference resolves, every value belongs to a named aspect, every source
// is an https link.
const builds = JSON.parse(readFileSync('content/builds.json', 'utf8'))
const buildIds = new Set(builds.groupset.map((g) => g.id))
const series = JSON.parse(readFileSync('content/series.json', 'utf8'))
const seriesIds = new Set()
for (const brand of series.brands) {
  assert(brand.brand && brand.note && brand.series.length, 'series brand')
  for (const tier of brand.series) {
    assert(!seriesIds.has(tier.id), tier.id)
    seriesIds.add(tier.id)
    assert(tier.series && tier.generation && tier.class && tier.gears && tier.role, tier.id)
    for (const fit of tier.builds ?? []) assert(buildIds.has(fit.id), tier.id + ' build ' + fit.id)
  }
}
let rowCount = 0
const ladderFiles = readdirSync('content/ladders').filter((name) => name.endsWith('.json'))
for (const name of ladderFiles) {
  const ladder = JSON.parse(readFileSync('content/ladders/' + name, 'utf8'))
  assert.equal(ladder.part + '.json', name, name)
  assert(parts.has(ladder.part), name + ' part')
  assert(ladder.takeaway?.trim() && ladder.aspects.length && ladder.brands.length, name)
  const aspects = new Set(ladder.aspects.map((a) => a.id))
  assert.equal(aspects.size, ladder.aspects.length, name + ' aspects')
  for (const aspect of ladder.aspects) assert(aspect.name && aspect.why, name + ' ' + aspect.id)
  for (const brand of ladder.brands) {
    assert(brand.brand && brand.character && brand.rows.length, name + ' ' + brand.brand)
    const keys = new Set()
    for (const row of brand.rows) {
      rowCount++
      const label = name + ' ' + row.model
      assert(row.model?.trim(), label)
      assert(row.series || row.tier, label + ' names a series or tier')
      if (row.series) assert(seriesIds.has(row.series), label + ' series')
      if (row.build) assert(buildIds.has(row.build), label + ' build')
      // A row marked as fitted names frames or wheelsets this atlas offers.
      for (const id of row.fits ?? [])
        assert([...builds.frameset, ...builds.wheelset].some((item) => item.id === id), label + ' fits ' + id)
      if (row.wordmark) assert(['brand', 'sworks'].includes(row.wordmark), label + ' wordmark')
      for (const key of Object.keys(row.values)) assert(aspects.has(key), label + ' value ' + key)
      if (row.source) assert(row.source.startsWith('https://'), label + ' source')
      const key = row.build ?? row.series ?? row.tier ?? row.model
      assert(!keys.has(key), label + ' duplicate row')
      keys.add(key)
    }
  }
}
console.log(`档次通过 · ${seriesIds.size} 个套件系列 · ${ladderFiles.length} 份零件档次 · ${rowCount} 行`)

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
  }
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
const rimBoards = readFileSync('docs/RIM-REFERENCES.md', 'utf8')
const rimLinks = [...rimBoards.matchAll(/\[(\d{3}) [^\]]+\]\(<(https:\/\/[^>]+)>\)/g)]
assert(rimLinks.length >= 365)
assert.equal(new Set(rimLinks.map((m) => m[2])).size, rimLinks.length)
for (const [index, entry] of rimLinks.entries()) {
  assert.equal(Number(entry[1]), index + 1)
  assert.doesNotMatch(entry[0], /rotor|center.?lock|disc[ -]?brake|碟/i)
}
console.log('圈刹图板通过 ·', rimLinks.length, '张独立参考')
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
        assert(['center', 'direct', 'under'].includes(item.rimMount))
        assert(options.groupset.find((g) => g.id === item.rimKit)?.rim, item.id)
        assert(options.wheelset.find((w) => w.id === item.wheelset)?.track, item.id)
        for (const suffix of ['', '-exploded'])
          assert(readFileSync('public/previews/rim/' + item.id + suffix + '.png').length, item.id)
        assert(!frame.json.nodes.some((n) => n.extras?.brake === 'disc'), item.id)
        for (const name of ['frame-rim-mount', 'fork-rim-mount', 'rim-brake-front', 'rim-brake-rear'])
          assert(frame.json.nodes.some((n) => n.name === 'MESH_' + name), item.id + ' ' + name)
        for (const side of ['front', 'rear']) {
          const mount = frame.json.nodes.find((n) => n.name === (side === 'front' ? 'MESH_fork-rim-mount' : 'MESH_frame-rim-mount'))
          const direct = item.rimMount !== 'center'
          assert.equal(mount.extras.posts ?? 1, direct ? 2 : 1, item.id)
          const arms = frame.json.nodes.filter((n) => n.extras?.rimKit && n.name.endsWith('-' + side))
          const designs = item.rimMount === 'under'
            ? (side === 'rear' ? ['under'] : ['dura-ace', 'ultegra'])
            : ['dura-ace', 'ultegra', 'rival', 'chorus']
          assert.deepEqual(arms.map((n) => n.extras.rimKit).sort(), designs.sort(), item.id + ' ' + side)
          for (const arm of arms) {
            assert.equal(arm.extras.rimMount, direct ? 'direct' : 'center')
            assert.equal(arm.extras.rim_radial.length, 3)
          }
        }
      }
      assert(
        frame.json.nodes.some((n) => n.name === 'MESH_frame-name' && n.extras.lettering),
        item.id,
      )
      // Wilier’s small second line must hide with the main lettering.
      if (item.brand === 'Wilier')
        assert(
          frame.json.nodes.some((n) => n.name === 'MESH_frame-triestina' && n.extras?.lettering),
          item.id + ' TRIESTINA',
        )
      // S-Works frames carry both wordmarks, told apart by `wordmark`.
      if (item.sworks)
        for (const [name, kind] of [['frame-name', 'brand'], ['frame-name-sworks', 'sworks']])
          assert(
            frame.json.nodes.some((n) => n.name === 'MESH_' + name && n.extras.wordmark === kind),
            item.id + ' ' + name,
          )
    }
    if (category === 'groupset') {
      if (item.rim) {
        const qr = readModel('variants/qr-' + item.id)
        assert(qr.bytes < 2000000)
        assert.equal(qr.json.animations?.length ?? 0, 0, item.id + ' inherits the bike carriers')
        assert(!qr.json.nodes.some((n) => n.extras?.brake === 'disc' || n.extras?.actuation === 'hydraulic'))
        assert(qr.json.nodes.some((n) => n.name === 'MESH_hood-cable'))
        const regular = index ? readModel('options/' + item.id) : bike
        const anchors = (file) => file.json.nodes.filter((n) => n.name.startsWith('SUB_'))
        for (const { name, extras } of anchors(qr)) {
          assert.deepEqual(extras.origin_mm, anchors(regular).find((n) => n.name === name).extras.origin_mm, name)
        }
      }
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
    if (category === 'wheelset' && item.track) {
      assert(!json.nodes.some((n) => /rotor|disc/.test(n.name)), item.id)
      const sample = item.id === 'rs500'
      const id = sample ? 'quick-release' : 'quick-release-' + item.id
      const cutaway = readModel((sample ? 'detail/' : 'variants/') + id)
      assert.equal(cutaway.json.nodes.find((n) => n.name === 'QuickRelease')?.extras.wheel, item.id)
      assert(readFileSync('public/previews/' + id + '.png').length)
      checkNodes(cutaway.json, parts.get('thru-axle').children)
      assert.deepEqual(cutaway.json.animations.map((clip) => clip.name).sort(), ['L3_explode', 'mech_qr'])
      for (const side of ['front', 'rear']) {
        const land = json.nodes.find((n) => n.name === 'MESH_brake-track-' + side)
        assert.equal(land?.extras.track, item.track, item.id)
        assert.equal(land?.extras.brake, 'rim', item.id)
      }
    }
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
for (const variant of readdirSync('public/models/variants').filter((f) => f.startsWith('rim-brake-'))) {
  const name = variant.slice(0, -4)
  const { json } = readModel('variants/' + name)
  checkNodes(json, parts.get('rim-brake').children)
  assert.deepEqual(json.animations.map((clip) => clip.name).sort(), ['L3_explode', 'mech_rim_brake'])
  assert(readFileSync('public/previews/' + name + '.png').length, name)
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
checkCadence(options.groupset)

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
