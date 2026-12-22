import assert from 'node:assert/strict'
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { MeshoptDecoder } from 'meshoptimizer'
import { Matrix4, Vector3 } from 'three'

// Independent transforms are sampled in float32 by Blender. Compare complete
// timelines to sub-micron / sub-milliradian precision, including sample counts.
function sameMotion(first, second, label) {
  assert.equal(first.length, second.length, label)
  assert(
    first.every((row, i) => row.every((value, j) => Math.abs(value - second[i][j]) < 1e-6)),
    label,
  )
}

// Read the exported buffers, including compressed data, independently of Blender.
export async function checkMotion(groupsets) {
  await MeshoptDecoder.ready
  const io = new NodeIO()
    .registerExtensions(ALL_EXTENSIONS)
    .registerDependencies({ 'meshopt.decoder': MeshoptDecoder })
  const clips = new Map()
  const coastTimes = new Map()
  for (const file of [
    'hub-dt-ratchet',
    'hub-shimano',
    'hub-enve',
    'hub-pawl',
    'hub-onyx',
    'rear-derailleur',
    'caliper',
    'cable-caliper',
    'rim-brake',
    'quick-release',
    'pedal-cleat',
  ]) {
    const doc = await io.read('public/models/detail/' + file + '.glb')
    for (const clip of doc.getRoot().listAnimations()) {
      if (!clip.getName().startsWith('mech_')) continue
      const samples = new Map()
      for (const channel of clip.listChannels()) {
        const key = channel.getTargetNode().getName() + '.' + channel.getTargetPath()
        const output = channel.getSampler().getOutput()
        if (clip.getName() === 'mech_coast') {
          coastTimes.set(key, channel.getSampler().getInput().getArray())
        }
        const frames = Array.from({ length: output.getCount() }, (_, i) => output.getElement(i, []))
        // q and -q encode the same orientation at the loop seam.
        const sign =
          channel.getTargetPath() === 'rotation' && frames[0][3] * frames.at(-1)[3] < 0 ? -1 : 1
        assert(
          frames[0].every((x, i) => Math.abs(x - sign * frames.at(-1)[i]) < 1e-5),
          key + ' loop',
        )
        assert(
          frames.some((f) => f.some((x, i) => Math.abs(x - frames[0][i]) > 1e-5)),
          key + ' motion',
        )
        samples.set(key, frames)
      }
      // Hub files share the same two clip names but have independent drives.
      const prefix = file.startsWith('hub-') ? file + '/' : ''
      clips.set(prefix + clip.getName(), samples)
    }
  }
  const release = clips.get('mech_qr')
  const rod = release.get('PART_qr-rod.translation')
  const lever = release.get('SkewerLever.translation')
  const nut = release.get('PART_qr-nut.translation')
  assert(Math.max(...rod.map((p) => p[2])) > 0.0015)
  for (const [i, position] of rod.entries()) {
    assert(Math.abs(lever[i][2] - lever[0][2] - position[2]) < 1e-6, 'cam pin follows skewer')
    assert(Math.abs(nut[i][2] - nut[0][2] - position[2]) < 1e-6, 'nut follows skewer')
  }
  const drive = clips.get('hub-dt-ratchet/mech_drive')
  for (const values of drive.values())
    assert.deepEqual(values, drive.get('PART_hub-shell.rotation'))
  const coast = clips.get('hub-dt-ratchet/mech_coast')
  assert(!coast.has('PART_hub-freehub.rotation'))
  const turn = coast.get('PART_hub-ratchet-teeth.rotation')
  const turnTimes = coastTimes.get('PART_hub-ratchet-teeth.rotation')
  for (const n of [18, 36, 54]) {
    const shell = coast.get('Inner_Classic_' + n + '.translation')
    const driver = coast.get('Float_Classic_' + n + '.translation')
    const face = coast.get('Fixed_Classic_' + n + '.translation')
    sameMotion(face, shell, 'teeth follow inner ring')
    const leftSpring = coast.get('Return_Classic_' + n + '.scale')
    const rightSpring = coast.get('Coil_Classic_' + n + '.scale')
    sameMotion(leftSpring, rightSpring, 'both springs compress equally')
    assert(
      driver.every((p, i) => Math.abs(p[0] + shell[i][0]) < 1e-6),
      'opposing ring travel',
    )
    const key = n === 18 ? 'Classic_18' : n
    const offsets = coast.get('Float_' + key + '.translation').map((p) => p[0])
    const spring = coast.get('Coil_' + key + '.scale').map((p) => p[0])
    const times = coastTimes.get('Float_' + key + '.translation')
    const peaks = offsets.filter((v, i) => v > offsets[i - 1] && v > offsets[i + 1])
    assert.equal(peaks.length, n)
    const pitch = turnTimes.at(-1) / n
    const close = (a, b) => Math.abs(a - b) < 1e-5
    const stop = times.findIndex((t) => close(t, pitch))
    const crest = times.findIndex((t) => close(t, (pitch * 5) / 6))
    const pitchRotation = turn[turnTimes.findIndex((t) => close(t, pitch))]
    assert(
      close(2 * Math.acos(Math.abs(pitchRotation[3])), (2 * Math.PI) / n),
      'one pitch of rotation',
    )
    assert(close(offsets[stop], offsets[0]) && close(spring[stop], spring[0]), 'one-pitch return')
    assert.equal(offsets[crest], Math.max(...offsets), 'crest reaches maximum lift')
    for (let i = 1; i < offsets.length; i++) {
      assert((offsets[i] - offsets[i - 1]) * (spring[i] - spring[i - 1]) < 0, 'spring opposes lift')
    }
  }
  const shimano = clips.get('hub-shimano/mech_coast')
  sameMotion(
    shimano.get('Shimano_hub_face.rotation'),
    shimano.get('PART_shimano-shell.rotation'),
    'Direct Engagement hub side',
  )
  assert(!shimano.has('PART_shimano-body.rotation'))
  assert(Math.min(...shimano.get('Shimano_hub_face.translation').map((p) => p[0])) < -0.001)
  const enve = clips.get('hub-enve/mech_coast')
  for (const n of [40, 60, 80, 100]) {
    const offsets = enve.get('Enve_in_' + n + '.translation').map((p) => p[0])
    const spring = enve.get('Enve_wave_' + n + '.scale').map((p) => p[0])
    assert.equal(offsets.filter((v, i) => v < offsets[i - 1] && v < offsets[i + 1]).length, n)
    assert.equal(spring.indexOf(Math.min(...spring)), offsets.indexOf(Math.min(...offsets)))
  }
  const pawls = clips.get('hub-pawl/mech_coast')
  const pawlArm = (name, i) => pawls.get(name + '_pawl_' + i + '.rotation')
  for (const i of [1, 2]) assert.deepEqual(pawlArm('176d', 0), pawlArm('176d', i))
  for (const i of [2, 3, 4, 5]) assert.deepEqual(pawlArm('zr1', i % 2), pawlArm('zr1', i))
  // Count actual seating events in each group, excluding the repeated last frame.
  const seated = (group) => group.slice(0, -1).flatMap((q, i) => (Math.abs(q[0]) < 1e-5 ? [i] : []))
  assert.equal(seated(pawlArm('176d', 0)).length, 36)
  const first = seated(pawlArm('zr1', 0))
  const second = seated(pawlArm('zr1', 1))
  assert.equal(first.length, 33)
  assert.equal(second.length, 33)
  assert.equal(new Set([...first, ...second]).size, 66)
  assert(
    second.every((t, i) => t - first[i] === (first[1] - first[0]) / 2),
    'half-pitch stagger',
  )
  assert.deepEqual([...clips.get('hub-onyx/mech_coast').keys()], ['PART_onyx-outer.rotation'])
  for (const [family, shell, input] of [
    ['shimano', 'PART_shimano-shell', 'PART_shimano-body'],
    ['enve', 'EnveRing_-1', 'EnveRing_1'],
    ['pawl', 'PART_pawl-ring', 'PART_pawl-carrier'],
    ['onyx', 'PART_onyx-outer', 'PART_onyx-inner'],
  ]) {
    const loaded = clips.get('hub-' + family + '/mech_drive')
    assert(loaded.has(shell + '.rotation'))
    sameMotion(
      loaded.get(shell + '.rotation'),
      loaded.get(input + '.rotation'),
      family + ' locked drive',
    )
  }
  const brake = clips.get('mech_brake')
  const left = brake.get('caliper-pads-1.translation')
  const right = brake.get('caliper-pads1.translation')
  assert.deepEqual(left, brake.get('caliper-pistons-1.translation'))
  assert.deepEqual(right, brake.get('caliper-pistons1.translation'))
  assert(left.every((f, i) => Math.abs(f[2] + right[i][2]) < 1e-6))
  const mechanical = clips.get('mech_cable_disc')
  const yoke = mechanical.get('PART_cable-arm.rotation')
  const pull = mechanical.get('DiscCablePull.scale')
  const shoes = mechanical.get('cable-pads1.translation')
  for (const side of [-1, 1]) {
    sameMotion(yoke, mechanical.get('DiscRamp' + side + '.rotation'), 'yoke drives both ramps')
    const pads = mechanical.get('cable-pads' + side + '.translation')
    sameMotion(pads, mechanical.get('cable-cams' + side + '.translation'), 'pressure plate follows pad')
    sameMotion(pads, brake.get('caliper-pads' + side + '.translation'), 'identical rotor clearance')
  }
  // At contact, the cable must have shortened and the arm turned. Check
  // the exported samples across the entire hold, not just the endpoints.
  assert(Math.abs(Math.max(...shoes.map((f) => f[2])) - 0.00092) < 1e-6)
  assert(shoes.every((p, i) => p[2] < 0.0009 || (pull[i][1] < 0.8 && Math.abs(yoke[i][2]) > 0.1)))
  const rim = clips.get('mech_rim_brake')
  for (const side of ['Left', 'Right']) {
    const arm = rim.get('RimArm' + side + '.rotation')
    assert.deepEqual(arm, rim.get('RimShoe' + side + '.rotation'))
    assert.deepEqual(arm, rim.get('RimInsert' + side + '.rotation'))
    assert.deepEqual(arm, rim.get('RimCableStop' + side + '.rotation'))
  }
  const arm = rim.get('RimArmLeft.rotation')
  assert(arm.every((q, i) => Math.abs(q[0] + rim.get('RimArmRight.rotation')[i][0]) < 1e-5))
  const lengths = rim.get('RimCablePull.scale').map((point) => point[1])
  assert(Math.min(...lengths) < lengths[0] * 0.95, 'braking takes up cable')
  const calipers = ['detail/rim-brake', 'variants/rim-brake-under']
  for (const kit of groupsets.filter((g) => g.rim)) {
    if (kit.id !== 'dura-ace') calipers.push('variants/rim-brake-center-' + kit.id)
    calipers.push('variants/rim-brake-direct-' + kit.id)
  }
  for (const file of calipers) {
    // Measure the decoded tread against the actual land throughout the
    // stroke. The offset-pivot examples deliberately turn by unequal angles.
    const root = (await io.read('public/models/' + file + '.glb')).getRoot()
    const nodes = root.listNodes()
    const motion = root.listAnimations().find((clip) => clip.getName() === 'mech_rim_brake')
    const points = (node) => node.getMesh().listPrimitives().map((p) => p.getAttribute('POSITION'))
    const v = new Vector3()
    function extent(node, minimum) {
      const matrix = new Matrix4().fromArray(node.getWorldMatrix())
      let limit = minimum ? Infinity : 0
      for (const attr of points(node)) {
        for (let i = 0; i < attr.getCount(); i++) {
          v.fromArray(attr.getElement(i, [])).applyMatrix4(matrix)
          limit = minimum ? Math.min(limit, Math.abs(v.z)) : Math.max(limit, Math.abs(v.z))
        }
      }
      return limit
    }
    const track = extent(nodes.find((n) => n.getName() === 'MESH_rim-brake-track'), false)
    for (const side of ['Left', 'Right']) {
      const insert = nodes.find((n) => n.getName() === 'MESH_RimInsert' + side)
      const pivot = insert.getParentNode()
      const samples = motion.listChannels().find((c) => c.getTargetNode() === pivot && c.getTargetPath() === 'rotation')
        .getSampler().getOutput()
      const gaps = []
      for (let i = 0; i < samples.getCount(); i++) {
        pivot.setRotation(samples.getElement(i, []))
        gaps.push((extent(insert, true) - track) * 1000)
      }
      const label = file + ' ' + side
      assert(gaps[0] > 1 && Math.abs(gaps.at(-1) - gaps[0]) < 0.01, label + ' returns')
      assert(Math.min(...gaps) > -0.01, label + ' pad penetrates rim')
      assert(gaps.filter((gap) => gap < 0.01).length >= 15, label + ' missing sustained contact')
    }
  }
  for (const [index, kit] of groupsets.entries()) {
    const file = index ? 'variants/' + kit.id + '-rear-derailleur' : 'detail/rear-derailleur'
    const root = (await io.read('public/models/' + file + '.glb')).getRoot()
    const sprockets = root.listNodes().find((n) => n.getName() === 'MESH_rd-sprockets')
    const transform = sprockets.getWorldMatrix()
    // Measure each toothed steel band in the exported model, independently
    // of the generator's 11/12-speed cassette pitch and freehub choice.
    const teeth = sprockets
      .getMesh()
      .listPrimitives()
      .find((p) => p.getMaterial().getName() === 'RBA.steel')
    const vertices = teeth.getAttribute('POSITION')
    const depths = []
    for (let i = 0; i < vertices.getCount(); i++) {
      const [x, y, z] = vertices.getElement(i, [])
      if (Math.hypot(x * transform[0] + transform[12], y * transform[5] + transform[13]) > 0.027)
        depths.push(z * transform[10] + transform[14])
    }
    const bands = []
    for (const z of depths.sort((a, b) => a - b)) {
      if (!bands.length || z - bands.at(-1).max > 0.0012) bands.push({ min: z, max: z })
      else bands.at(-1).max = z
    }
    assert.equal(bands.length, 3, file + ' sprocket planes')
    const shift = root.listAnimations().find((c) => c.getName() === 'mech_shift')
    const track = shift
      .listChannels()
      .find((c) => c.getTargetNode().getName() === 'Shift_rd-pulleys')
    const sampler = track.getSampler()
    for (const [stop, band] of bands.reverse().entries()) {
      const frame = sampler
        .getInput()
        .getArray()
        .findIndex((t) => Math.abs(t - stop) < 1e-5)
      assert(frame >= 0, file + ' missing stop ' + stop)
      const position = sampler.getOutput().getElement(frame, [])
      assert(Math.abs(position[2] - (band.min + band.max) / 2) < 0.00001, file + ' gear ' + stop)
    }
  }
  console.log(
    '机构通过 · 5 款花鼓模型，DT 双簧与 EXP、Shimano 端齿、ENVE 四种齿数、Zipp 36/66 点、Onyx 超越，液压与线拉碟刹，圈刹双枢轴及拉索，' +
      groupsets.length +
      ' 款后拨三挡对齐',
  )
}
