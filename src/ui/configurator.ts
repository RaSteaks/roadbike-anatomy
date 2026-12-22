import {
  assembly,
  comparisonHub,
  brakes,
  brakeLever,
  build,
  canFitCableDisc,
  canFitRimBrake,
  beds,
  meters,
  nipples,
  presetTires,
  tires,
  tireWidths,
  installedHub,
  installedRotor,
  defaults,
  depths,
  diameters,
  options,
  frameBrands,
  fitsFrame,
  rimCaliper,
  wheelChoices,
  wheelWidths,
} from '../state/build'
import { hubOwner, hubSystems, wheelHub } from '../state/hubs'
import { state } from '../state/store'
import { icon } from './icons'
import { groupsetTiers } from './tiers'
import { compareButton, components, crankAxle, rival } from './compare'
import { rotorChoice, rotorNote } from './rotor'
import { hasLadder } from './ladder'
import './configurator.css'

// Same order and names as the structure directory on the left.
const titles = { frameset: '车架组', wheelset: '轮组', groupset: '套件', cockpit: '车把系统' }
type Section = keyof typeof titles

function choice(
  key: string,
  label: string,
  value: string | number,
  list: (string | number | string[])[],
) {
  return `<label class="choice"><span>${label}</span><select data-build="${key}" aria-label="${label}">
    ${list
      .map((entry) => {
        const [id, text] = Array.isArray(entry) ? entry : [entry, entry]
        return `<option value="${id}" ${id === value ? 'selected' : ''}>${text}</option>`
      })
      .join('')}</select>${icon('right', 13)}</label>`
}

function picture(id: string) {
  return `<img alt="" width="72" height="47" src="${import.meta.env.BASE_URL}previews/options/${id}.png">`
}

export function wheelSize() {
  return build.diameter === 622 ? '700C' : '650B'
}

export function gears() {
  const group = build.groupset
  return `${group.rings.join('/')}T · ${group.cogs.at(-1)}–${group.cogs[0]}T`
}

export function tireSize() {
  if (build.bed === 'tubular') return wheelSize() + ' · ' + build.tireWidth + ' mm 管胎'
  return build.tireWidth + '-' + build.diameter
}

function meterSettings() {
  const comparison = build.meter === 'spider' && build.groupset.brand === 'Shimano'
  return `<div class="meter-setting">
    ${choice('meter', '功率计', build.meter, Object.entries(meters))}
    ${comparison ? '<small>盘爪结构对照 · SIGEYI AXO 不能直接替换 Shimano 公路曲柄的一体盘爪。</small>' : ''}
  </div>`
}

function rimSettings() {
  const tubular = build.bed === 'tubular'
  const rim = build.brake === 'rim'
  const sizes = rim ? depths : depths.filter((d) => d >= 28)
  const hint = {
    hooked: '有钩圈可对照配内胎的开口胎与真空胎。',
    hookless: '无钩圈仅演示适配的真空胎。实车需核对胎款、尺寸和胎压上限。',
    tubular: '管胎粘在专用弧形胎床上，不使用胎唇和钩边。',
  }
  return `<div class="rim-fields">
    ${choice(
      'diameter',
      '轮径',
      String(build.diameter),
      diameters.filter((n) => build.brake !== 'rim' || n === 622).map((n) => [String(n), n === 622 ? '700C' : '650B']),
    )}
    ${choice('width', tubular ? '胎床宽度 (mm)' : '内宽 (mm)', build.width, wheelWidths(build.wheelset))}
    ${choice('front', '前框高 (mm)', build.front, sizes)}
    ${choice('rear', '后框高 (mm)', build.rear, sizes)}
    ${choice('bed', '轮圈类型', build.bed, Object.entries(beds).filter(([key]) => !rim || key === 'hooked'))}
    ${choice('nipple', '辐条连接', build.nipple, Object.entries(nipples).filter(
      ([kind]) => rim ? kind === 'external' : (kind === 'molded') === Boolean(build.wheelset.monocoque),
    ))}
    ${choice('tire', '轮胎类型', build.tire, Object.entries(tires).filter(
      ([kind]) => !rim || kind === 'clincher' || (kind === 'tubeless' && !build.wheelset.clincherOnly),
    ))}
    ${choice(
      'tireWidth',
      '标称胎宽',
      String(build.tireWidth),
      tireWidths.filter((w) => build.brake !== 'rim' || w <= 30).map((w) => [String(w), w + (build.diameter === 622 && !tubular ? 'C' : ' mm')]),
    )}
  </div><small class="fit-note">${build.wheelset.clincherOnly ? 'Zonda C17 示例使用开口胎和内胎。' : hint[build.bed]}轮圈和轮胎尺寸会随选择联动。</small>`
}

function frameControls() {
  const frame = build.frameset
  const bar = options.cockpit.find((item) => item.id === frame.cockpit)
  const wheel = options.wheelset.find((item) => item.id === frame.wheelset)
  const kit = options.groupset.find((item) => item.id === frame.rimKit)
  const paired = (!kit || kit === build.groupset) &&
    bar === build.cockpit && wheel === build.wheelset && build.hub === 'auto' && !wheelPresetChanged()
  const rimFrames = options.frameset.filter((item) => item.rimMount)
  const presets = choice('rimBuild', '圈刹整车', paired && kit ? frame.id : '', [
    ['', '选择整车搭配 · ' + rimFrames.length + ' 款'],
    ...rimFrames.map((item) => [item.id, item.brand + ' ' + item.model.replace(' · 圈刹', '')]),
  ])
  return `${frameChoice()}
    <div class="frame-paint"><small>${frame.note}</small>
      <button type="button" class="lettering" data-build="lettering" aria-label="下管品牌文字"
        aria-pressed="${build.lettering}">字标<i aria-hidden="true"></i></button></div>
    ${frame.sworks ? `<div class="toggle wordmark-choice" role="group" aria-label="下管字标">
      ${[['brand', 'SPECIALIZED'], ['sworks', 'S-WORKS']]
        .map(([id, text]) => `<button type="button" data-build="wordmark" value="${id}" aria-pressed="${build.wordmark === id}" ${build.lettering ? '' : 'disabled'}>${text}</button>`)
        .join('')}</div>
      <small class="fit-note">S-Works 是 Specialized 最高档的车架线，许多 S-Works 车架下管印 S-WORKS；其他档次印 SPECIALIZED。</small>` : ''}
    ${frame.axle === 'qr' ? `<small class="fit-note">${rimCaliper('front').seat} · ${rimCaliper('rear').seat}<br>前后快拆 · 700C · ${build.groupset.rim}</small>` : ''}
    ${bar && wheel ? `<button class="section-link" data-build="pairing" ${paired ? 'disabled' : ''}>
      ${paired ? '已搭配' : '搭配'} ${kit ? kit.model + ' + ' : ''}${bar.model} + ${wheel.model} ${icon(paired ? 'adjust' : 'right', 13)}</button>` : ''}
    ${presets}`
}

// The brake type, shared by the groupset options and every brake part's profile.
function brakeChoices() {
  const group = build.groupset
  const rimEnabled = canFitRimBrake(build)
  const discEnabled = build.frameset.brakes.includes('disc')
  const limitation = group.rim ? '当前车架仅支持碟刹' : '该版手柄仅支持液压制动'
  return `<div class="config-line">制动<div class="toggle brake-choices" role="group" aria-label="制动方式">
      <button data-build="brake" value="disc" aria-pressed="${build.brake === 'disc'}" ${discEnabled ? '' : 'disabled'}>${brakes.disc}</button>
      <button data-build="brake" value="cable-disc" aria-pressed="${build.brake === 'cable-disc'}" ${canFitCableDisc(build) ? '' : 'disabled'}>${brakes['cable-disc']}</button>
      <button data-build="brake" value="rim" aria-pressed="${build.brake === 'rim'}" ${rimEnabled ? '' : 'disabled'}>${brakes.rim}</button>
    </div></div>
    <small>手柄 · ${brakeLever()} · ${discEnabled ? limitation : '当前车架仅支持圈刹'}</small>
    ${build.brake === 'cable-disc' ? '<small>教学搭配 · 公路拉线手柄 + TRP Spyre 双边机械卡钳</small>' : ''}`
}

function groupControls() {
  const group = build.groupset
  const available = options.groupset.filter((g) => fitsFrame(build.frameset, g))
  const byBrand = available.filter((g) => g.brand === group.brand)
  return `<div class="pair">
      ${choice('brand', '套件品牌', group.brand, [...new Set(available.map((g) => g.brand))])}
      ${choice(
        'groupset',
        '套件系列',
        group.id,
        byBrand.map((g) => [g.id, g.model]),
      )}
    </div>
    <div class="gear-note">${picture(group.id)}<span>${group.model}<small>2 × ${group.cogs.length} 速 · ${gears()}</small></span></div>
    <div class="config-line">变速<strong>${group.shift === 'electronic' ? '电子变速' : '机械变速'}</strong></div>
    ${brakeChoices()}
    ${build.brake === 'rim' ? `<div class="brake-compare">圈刹结构
      <button data-id="rim-brake">前后夹器</button>
      <button data-id="brake-cable">拉线与外管</button>
    </div><small>前 · ${rimCaliper('front').name}　后 · ${rimCaliper('rear').name}</small>
    ${build.frameset.rimMount === 'under' ? '<small>下置后刹示例仅提供两套 Shimano 线拉手柄。</small>' : ''}` :
    `<div class="brake-compare">对照卡钳
      <button data-id="caliper">油压 · 活塞</button>
      <button data-id="cable-caliper">线拉 · 摇臂</button>
    </div>${rotorSettings()}`}
    ${meterSettings()}
    ${groupsetTiers(false)}`
}

function rotorSettings(structure = true) {
  return `<div class="hub-choice">
      ${choice('rotor', '碟片', build.rotor, rotorChoice())}
      ${structure ? `<button class="wheel-hub" data-rotor="${installedRotor().id}">看结构 ${icon('right', 12)}</button>` : ''}
    </div><small>${rotorNote()}</small>`
}

function bars() {
  const bar = build.cockpit
  return `<div class="bar-types" role="group" aria-label="车把类型">${options.cockpit
    .filter((item) => item.id === item.type)
    .map(
      (item) =>
        `<button data-build="cockpit" value="${item.id}" aria-pressed="${item.type === bar.type}" title="${item.note}">
      ${picture(item.type === bar.type ? bar.id : item.id)}${item.model}</button>`,
    )
    .join('')}</div>
    ${choice('barModel', '把组型号', bar.id, options.cockpit.map((item) => [item.id, item.model]))}
    <small>${bar.note}</small>`
}

function wheelPresetChanged() {
  const wheel = build.wheelset
  const preset = presetTires(wheel)
  return (
    build.bed !== preset.bed ||
    build.nipple !== preset.nipple ||
    build.tire !== preset.tire ||
    build.tireWidth !== preset.tireWidth ||
    build.front !== wheel.front ||
    build.rear !== wheel.rear ||
    build.width !== wheel.width ||
    build.diameter !== 622
  )
}

function hubChoice() {
  const wheel = build.wheelset
  const hub = installedHub()
  if (wheel.track)
    return `<small class="fit-note">${wheel.hubName} · 快拆 100 / 130 mm</small>
      <button class="section-link" data-enter="thru-axle">拆开快拆杆与后花鼓 ${icon('right', 13)}</button>`
  return `<div class="hub-choice">
      ${choice('hub', '后花鼓', build.hub, [
        ['auto', '跟随轮组 · ' + (wheel.shell ? 'Black Inc ' + wheel.shell : wheelHub(wheel).title)],
        ...hubSystems.map((system) => [system.id, system.title]),
      ])}
      ${state.hubDetail ? '' : `<button class="wheel-hub" data-enter="${hub.owner}" data-system="${hub.id}">${comparisonHub() ? '看对照' : '看结构'} ${icon('right', 12)}</button>`}
    </div>`
}

const brandNames: Record<string, string> = {
  Specialized: '闪电', Giant: '捷安特', Trek: '崔克', Merida: '美利达',
  Pinarello: '皮娜瑞罗', Colnago: '梅花', Winspace: '银贝斯',
}

// Match model codes with or without punctuation and accept Chinese brand names.
function frameKey(value: string) {
  return value.toLowerCase().normalize('NFD').replace(/[\p{M}\s.·-]/gu, '')
}

export function frameResults(query: string) {
  const key = frameKey(query)
  if (key.length < 2) return ''
  return options.frameset
    .filter((frame) => {
      if (frame.rimMount && ['圈刹', '圈刹整车', 'rimbrake', '圈刹车架'].includes(key)) return true
      const model = frameKey(frame.model)
      if (model.includes(key)) return true
      // A short code can omit the series, e.g. “闪电 SL9” for Tarmac SL9.
      return [frame.brand, brandNames[frame.brand]].some((brand) => {
        if (!brand) return false
        const prefix = frameKey(brand)
        return prefix.includes(key) || (key.startsWith(prefix) && model.includes(key.slice(prefix.length)))
      })
    })
    .sort((a, b) => Number(frameKey(b.model) === key) - Number(frameKey(a.model) === key))
    .map((frame) => `<button data-frame="${frame.id}">${frame.brand} ${frame.model}<small>换装车架</small></button>`)
    .join('')
}

function frameChoice() {
  const frame = build.frameset
  const models = frameBrands.find((item) => item.brand === frame.brand)!.models
  return `<div class="frame-picker">
    <div class="frame-brand">
      ${choice('frameBrand', '车架品牌', frame.brand, frameBrands.map(({ brand, models }) => {
        const label = brandNames[brand] ? brand + ' ' + brandNames[brand] : brand
        return [brand, label + ' · ' + models.length + ' 款']
      }))}
      ${picture(frame.id)}
    </div>
    ${choice('frameset', '系列与型号', frame.id, models.map((model) => [
      model.id, model.axle === 'qr' ? model.model : model.model + ' · 碟刹',
    ]))}
  </div>`
}

export function trackFinish() {
  if (build.wheelset.track === 'carbon') return 'AC3 碳圈制动边'
  if (build.wheelset.track === 'oxic') return 'OXiC 涂层制动边'
  return '车削铝制动边'
}

function wheelControls() {
  const wheel = build.wheelset
  const hub = installedHub()
  return `<div class="model-field">${picture(wheel.id)}
      ${choice(
        'wheelset',
        '轮组参考系列',
        wheel.id,
        wheelChoices(build).map((w) => [w.id, w.brand + ' · ' + w.model]),
      )}</div>
    <small>${wheelPresetChanged() ? '自定义 · ' : ''}${wheelSize()} · 前 ${build.front} / 后 ${build.rear} mm · ${build.tireWidth} mm ${tires[build.tire]}</small>
    ${hubChoice()}
    ${wheel.track ? `<small>前 / 后 ${wheel.spokes.join(' / ')} 辐 · ${wheel.g3 ? '后轮 G3 三根成组' : '前轮放射、后轮交叉'} · ${trackFinish()}</small>` : ''}
    ${!wheel.track && wheel.spokes && build.hub === 'auto' ? `<small>前 / 后 ${wheel.spokes.join(' / ')} 辐 · 内部机构以 ${hub.title} 对照</small>` : ''}
    ${hub.id === 'shimano' && (build.groupset.driver !== 'HG' || build.groupset.cogs.length !== 12) ? '<small>接口对照 · R9270 的 HG L2 与所选飞轮不匹配。</small>' : ''}
    ${rimSettings()}
    <button class="section-link" data-enter="rim">查看轮圈与轮胎截面 ${icon('right', 13)}</button>`
}

// The options for one group, shared by the build summary and a part's 搭配 tab.
export function sectionControls(key: string) {
  const bodies: Record<Section, () => string> = {
    frameset: frameControls,
    wheelset: wheelControls,
    groupset: groupControls,
    cockpit: bars,
  }
  return key in bodies ? bodies[key as Section]() : ''
}

// One line per group naming what is fitted now.
function current(key: Section) {
  const group = build.groupset
  const wheel = build.wheelset
  return {
    frameset: build.frameset.brand + ' ' + build.frameset.model,
    wheelset: (wheelPresetChanged() ? '自定义 · ' : '') + wheel.brand + ' ' + wheel.model,
    groupset: group.brand + ' ' + group.model,
    cockpit: build.cockpit.model,
  }[key]
}

export function configurator() {
  const section = (key: Section) =>
    `<section class="kit" data-section="${key}">
      <h3><button class="kit-head" data-config="${key}" aria-expanded="false" aria-controls="kit-${key}">
        ${icon(key, 18)}<span>${titles[key]}</span><small>${current(key)}</small>${icon('right', 14)}</button></h3>
      <div class="kit-body" id="kit-${key}">${sectionControls(key)}</div></section>`
  const changed = (Object.keys(defaults) as (keyof typeof defaults)[]).some(
    (key) => build[key] !== defaults[key],
  )
  return `<div id="config">
    <div class="config-head"><h2>整车搭配</h2>
      <button data-build="reset" ${changed ? '' : 'disabled'}>${icon('reset', 14)}恢复默认</button></div>
    <div class="kit-nav">${Object.entries(titles)
      .map(([key, title]) => `<button data-config="${key}">${title}</button>`)
      .join('')}</div>
    ${(Object.keys(titles) as Section[]).map(section).join('')}
    <p class="kit-note">「圈刹整车」可一次装上车架、套件、把组和轮组。单换车架时保留兼容选件。图中搭配用于结构对照。</p>
  </div>`
}

// Whether a selected part belongs to a group with build options.
// Only a group's own page offers its whole set of options in a 搭配 tab.
// A single part shows just the choice that changes it, in its profile.
export function configurable() {
  const category = state.category?.id
  return Boolean(
    category && category in titles && !state.detail && state.selected === state.category,
  )
}

const brakeParts = ['caliper', 'cable-caliper', 'rim-brake', 'hose', 'brake-cable', 'disc-cable']

// What the part in view is on this bike, and the one choice that changes it.
export function fittedPart() {
  // The three valve samples are independent of the fitted wheelset.
  if (state.detail?.id === 'tube-valve' || state.detail?.id === 'thru-axle') return ''
  const part = state.selected
  const category = state.category?.id
  if (part?.id === 'power-pedal')
    return `<div class="current-kit"><button data-id="power-meter">${icon('adjust', 16)}比较功率计 · 当前选用${meters[build.meter]}${icon('right', 14)}</button></div>`
  if (!part || !category || !(category in titles)) return ''
  const group = build.groupset
  const wheel = build.wheelset
  const owner = state.detail?.id
  // A group's page names the fitted set and opens its options.
  if (part === state.category && !owner)
    return `<div class="current-kit"><button data-tab="config">
      ${icon('adjust', 16)}${current(category as Section)}${icon('right', 14)}</button></div>`
  const ids = new Set([...state.path.map((p) => p.id), owner ?? ''])
  const within = (...list: string[]) => list.some((id) => ids.has(id))
  const reference = assembly(owner && owner !== 'shifter' ? owner : part.id)
  const comparing =
    reference.brake !== build.brake ||
    reference.cockpit !== build.cockpit.type ||
    reference.shift !== group.shift
  let note = !comparing
    ? ''
    : state.brakePreview && reference.mount !== assembly().mount
      ? '结构对照 · 当前车架仅支持' + (build.brake === 'rim' ? '圈刹' : '碟刹')
      : '结构对照 · 当前车上未装配'
  const name = (text: string) => `<b>${text}</b>`
  let line = ''
  let controls = ''
  // The bottom bracket joins frame and crank: the frame's shell decides
  // whether the cups thread or press in, the crankset decides the bearing bore.
  const bracket = () =>
    `车架五通 ${name(build.frameset.brand + ' ' + build.frameset.model)}：决定碗组是螺纹旋入还是压入<br>` +
    `牙盘主轴 ${name(crankAxle(group.id) || group.model)}：决定轴承内径，随套件 ${group.model}`
  if (within('bottom-bracket')) {
    line = bracket()
    controls = `<button class="section-link" data-exploded="crank-cups">看牙盘组里的中轴碗组 ${icon('right', 13)}</button>`
  } else if (within('crank-cups')) {
    line = bracket()
    controls = `<button class="section-link" data-id="bottom-bracket">看车架上的中轴 ${icon('right', 13)}</button>`
  } else if (category === 'groupset') {
    // Where a choice applies, the control itself names what is fitted.
    if (within('rim-brake') && build.brake === 'rim') {
      const brake = rimCaliper(state.wheel)
      line = name(brake.name) + ' · ' + brake.seat + ' · ' + trackFinish()
      controls = choice('groupset', '圈刹套件', group.id, options.groupset
        .filter((kit) => fitsFrame(build.frameset, kit))
        .map((kit) => [kit.id, kit.brand + ' ' + kit.model]))
    } else if (within(...brakeParts)) controls = brakeChoices()
    else if (within('rotor')) {
      if (build.brake === 'rim') line = '当前为圈刹，车上没有碟片。'
      else controls = rotorSettings(!state.rotorDetail)
    } else if (within('power-meter')) controls = meterSettings()
    else {
      line = '随套件 ' + name(group.brand + ' ' + group.model)
      // A part with its own brand-and-tier ladder points down to it.
      controls = hasLadder(part)
        ? `<button class="section-link" data-jump="ladder">看各品牌、各档次的差别 ${icon('right', 13)}</button>`
        : `<button class="section-link" data-id="groupset">换套件，看各档次的差别 ${icon('right', 13)}</button>`
      // Parts modelled for every groupset can be set beside another brand's.
      const variant = components.find(
        (c) => state.detail?.detail === c.detail || state.path.some((p) => p.detail === c.detail),
      )
      if (variant) controls += compareButton(variant.detail, group.id, rival(group.id))
    }
  } else if (category === 'wheelset') {
    line = '轮组 ' + name((wheelPresetChanged() ? '自定义 · 参考 ' : '') + wheel.brand + ' ' + wheel.model)
    if (state.hubDetail || part.id === 'hub' || hubOwner(part.id)) controls = hubChoice()
    else if (['rim', 'tire', 'tube-valve', 'spokes'].includes(part.id) || owner === 'rim') {
      controls =
        rimSettings() +
        (!owner && part.id !== 'rim'
          ? `<button class="section-link" data-enter="rim">查看轮圈与轮胎截面 ${icon('right', 13)}</button>`
          : '')
    }
  } else if (category === 'frameset') {
    const frame = build.frameset.brand + ' ' + build.frameset.model
    if (within('frame', 'fork')) {
      line = '车架 ' + name(frame)
      controls = frameChoice() + `<small>${build.frameset.note}</small>`
    } else line = '随车架 ' + name(frame)
  } else if (category === 'cockpit') {
    // A split bar and stem, or a one-piece cockpit, shown while the other
    // kind is fitted: say so plainly and offer to fit this kind instead.
    const kinds = { integrated: '一体把', split: '分体把' }
    const shown = within('integrated-cockpit') ? 'integrated' : within('handlebar', 'stem') ? 'split' : ''
    const fitted = build.cockpit.type as keyof typeof kinds
    if (shown && shown !== fitted) {
      note = ''
      line =
        shown === 'split'
          ? `这辆车装的是${name('一体把')}，弯把和把立做成了一体，没有单独的${part.name_zh}。现在看到的是分体把的${part.name_zh}，便于对照。`
          : `这辆车装的是${name('分体把')}（弯把加把立）。现在看到的是一体把的结构，便于对照。`
      controls = `<button class="section-link" data-build="cockpit" value="${shown}">换成${kinds[shown]}，装到车上看 ${icon('right', 13)}</button>`
    } else {
      line = '把组 ' + name(build.cockpit.model)
      if (!within('bar-tape')) controls = bars()
    }
  }
  return `<section class="fitted" aria-label="这辆车上">
    <h3>这辆车上</h3>
    ${note ? `<p class="fitted-note">${note}</p>` : ''}
    ${line ? `<p class="fitted-line">${line}</p>` : ''}
    ${controls}
  </section>`
}
