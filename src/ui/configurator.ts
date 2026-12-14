import {
  assembly,
  blackIncHub,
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
  widths,
} from '../state/build'
import { hubSystems, wheelHub } from '../state/hubs'
import { state } from '../state/store'
import { icon } from './icons'
import { roadLineups } from './road'
import { groupsetTiers } from './tiers'
import { rotorChoice, rotorNote } from './rotor'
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
    ${choice('width', tubular ? '胎床宽度 (mm)' : '内宽 (mm)', build.width, widths)}
    ${choice('front', '前框高 (mm)', build.front, depths)}
    ${choice('rear', '后框高 (mm)', build.rear, depths)}
    ${choice('bed', '轮圈类型', build.bed, Object.entries(beds))}
    ${choice('nipple', '辐条连接', build.nipple, Object.entries(nipples).filter(
      ([kind]) => (kind === 'molded') === Boolean(build.wheelset.monocoque),
    ))}
    ${choice('tire', '轮胎类型', build.tire, Object.entries(tires))}
    ${choice(
      'tireWidth',
      '标称胎宽',
      String(build.tireWidth),
      tireWidths.filter((w) => build.brake !== 'rim' || w <= 30).map((w) => [String(w), w + (build.diameter === 622 && !tubular ? 'C' : ' mm')]),
    )}
  </div><small class="fit-note">${hint[build.bed]}轮圈和轮胎尺寸会随选择联动。</small>`
}

function frameControls() {
  const frame = build.frameset
  const bar = options.cockpit.find((item) => item.id === frame.cockpit)
  const wheel = options.wheelset.find((item) => item.id === frame.wheelset)
  const paired =
    bar === build.cockpit && wheel === build.wheelset && build.hub === 'auto' && !wheelPresetChanged()
  return `<div class="model-field">${picture(frame.id)}
      ${choice(
        'frameset',
        '车架品牌与系列',
        frame.id,
        options.frameset.map((f) => [
          f.id,
          f.axle === 'qr' ? '圈刹 · ' + f.brand + ' ' + f.model.replace(' · 圈刹', '') : f.brand + ' · ' + f.model,
        ]),
      )}</div>
    <div class="frame-paint"><small>${frame.note}</small>
      <button type="button" class="lettering" data-build="lettering" aria-label="下管品牌文字"
        aria-pressed="${build.lettering}">字标<i aria-hidden="true"></i></button></div>
    ${frame.axle === 'qr' ? `<small class="fit-note">圈刹 · 前后快拆 · 700C<br>联动手柄 ${build.groupset.rim}，可在套件中更换。</small>` : ''}
    ${bar && wheel ? `<button class="section-link" data-build="pairing" ${paired ? 'disabled' : ''}>
      ${paired ? '已搭配' : '搭配'} ${bar.model} + ${wheel.model} ${icon(paired ? 'adjust' : 'right', 13)}</button>` : ''}`
}

function groupControls() {
  const group = build.groupset
  const rimEnabled = canFitRimBrake(build)
  const discEnabled = build.frameset.brakes.includes('disc')
  const limitation = group.rim ? '当前车架仅支持碟刹' : '该版手柄仅支持液压制动'
  const byBrand = options.groupset.filter((g) => g.brand === group.brand && (discEnabled || g.rim))
  return `<div class="pair">
      ${choice('brand', '套件品牌', group.brand, [...new Set(options.groupset.map((g) => g.brand))])}
      ${choice(
        'groupset',
        '套件系列',
        group.id,
        byBrand.map((g) => [g.id, g.model]),
      )}
    </div>
    <div class="gear-note">${picture(group.id)}<span>${group.model}<small>2 × ${group.cogs.length} 速 · ${gears()}</small></span></div>
    <div class="config-line">变速<strong>${group.shift === 'electronic' ? '电子变速' : '机械变速'}</strong></div>
    <div class="config-line">制动<div class="toggle brake-choices" role="group" aria-label="制动方式">
      <button data-build="brake" value="disc" aria-pressed="${build.brake === 'disc'}" ${discEnabled ? '' : 'disabled'}>${brakes.disc}</button>
      <button data-build="brake" value="cable-disc" aria-pressed="${build.brake === 'cable-disc'}" ${canFitCableDisc(build) ? '' : 'disabled'}>${brakes['cable-disc']}</button>
      <button data-build="brake" value="rim" aria-pressed="${build.brake === 'rim'}" ${rimEnabled ? '' : 'disabled'}>${brakes.rim}</button>
    </div></div>
    <small>手柄 · ${brakeLever()} · ${discEnabled ? limitation : '当前车架仅支持圈刹'}</small>
    ${build.brake === 'cable-disc' ? '<small>教学搭配 · 公路拉线手柄 + TRP Spyre 双边机械卡钳</small>' : ''}
    <div class="brake-compare">对照卡钳
      <button data-id="caliper">油压 · 活塞</button>
      <button data-id="cable-caliper">线拉 · 摇臂</button>
    </div>
    ${build.brake !== 'rim' ? rotorSettings() : ''}
    ${meterSettings()}
    ${groupsetTiers()}
    ${roadLineups()}`
}

function rotorSettings() {
  return `<div class="hub-choice">
      ${choice('rotor', '碟片', build.rotor, rotorChoice())}
      <button class="wheel-hub" data-rotor="${installedRotor().id}">看结构 ${icon('right', 12)}</button>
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

function customWheel() {
  return wheelPresetChanged() || build.brake === 'rim'
}

function wheelControls() {
  const wheel = build.wheelset
  const hub = installedHub()
  return `<div class="model-field">${picture(wheel.id)}
      ${choice(
        'wheelset',
        '轮组参考系列',
        wheel.id,
        options.wheelset.map((w) => [w.id, w.brand + ' · ' + w.model]),
      )}</div>
    <small>${customWheel() ? '自定义 · ' : ''}${wheelSize()} · 前 ${build.front} / 后 ${build.rear} mm · ${build.tireWidth} mm ${tires[build.tire]}</small>
    <div class="hub-choice">
      ${choice('hub', '后花鼓', build.hub, [
        ['auto', '跟随轮组 · ' + (wheel.shell ? 'Black Inc ' + wheel.shell : wheelHub(wheel).title)],
        ...hubSystems.map((system) => [system.id, system.title]),
      ])}
      <button class="wheel-hub" data-enter="${hub.owner}" data-system="${hub.id}">${blackIncHub() ? '看对照' : '看结构'} ${icon('right', 12)}</button>
    </div>
    ${wheel.spokes && build.hub === 'auto' ? `<small>前 / 后 ${wheel.spokes.join(' / ')} 辐 · 内部机构以 ${hub.title} 对照</small>` : ''}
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
    wheelset: (customWheel() ? '自定义 · ' : '') + wheel.brand + ' ' + wheel.model,
    groupset: group.brand + ' ' + group.model,
    cockpit: build.cockpit.model,
  }[key]
}

export function configurator() {
  const group = build.groupset
  const section = (key: Section) =>
    `<section class="kit" data-section="${key}">
      <h3><button class="kit-head" data-config="${key}" aria-expanded="false" aria-controls="kit-${key}">
        ${icon(key, 18)}<span>${titles[key]}</span><small>${current(key)}</small>${icon('right', 14)}</button></h3>
      <div class="kit-body" id="kit-${key}">${sectionControls(key)}</div></section>`
  const changed = (Object.keys(defaults) as (keyof typeof defaults)[]).some(
    (key) => build[key] !== defaults[key],
  )
  return `<div id="config">
    <div class="config-head"><h1>整车搭配</h1>
      <button data-build="reset" ${changed ? '' : 'disabled'}>${icon('reset', 14)}恢复默认</button></div>
    <div class="quick-build"><strong>${build.frameset.brand} ${build.frameset.model}</strong>
      <small>${group.brand} ${group.model} · ${build.cockpit.model} · ${build.wheelset.brand} ${build.wheelset.model}</small>
      <button data-config="frameset">自由搭配 ${icon('right', 14)}</button></div>
    <div class="kit-nav">${Object.entries(titles)
      .map(([key, title]) => `<button data-config="${key}">${title}</button>`)
      .join('')}</div>
    ${(Object.keys(titles) as Section[]).map(section).join('')}
    <p class="kit-note">切换到圈刹车架时，系统会保留兼容手柄或改用同品牌圈刹套件。轮组刹车边为教学示意。</p>
  </div>`
}

// Whether a selected part belongs to a group with build options.
export function configurable() {
  const category = state.category?.id
  return Boolean(category && category in titles && !state.detail)
}

export function selectedBuild() {
  // The three valve samples are independent of the fitted wheelset.
  if (state.detail?.id === 'tube-valve') return ''
  const part = state.selected
  const category = state.category?.id
  if (part?.id === 'power-pedal')
    return `<div class="current-kit"><button data-id="power-meter">${icon('adjust', 16)}比较功率计 · 当前选用${meters[build.meter]}${icon('right', 14)}</button></div>`
  if (!part || !category || !(category in titles)) return ''
  const group = build.groupset
  const wheel = build.wheelset
  const owner = state.detail?.id
  const reference = assembly(owner && owner !== 'shifter' ? owner : part.id)
  const comparison = state.brakePreview && reference.mount !== assembly().mount
    ? '结构对照 · 当前车架仅支持' + (build.brake === 'rim' ? '圈刹' : '碟刹')
    : '结构对照 · 当前未装配'
  const comparing =
    reference.brake !== build.brake ||
    reference.cockpit !== build.cockpit.type ||
    reference.shift !== group.shift
  const note = {
    frameset: build.frameset.brand + ' ' + build.frameset.model,
    groupset: group.brand + ' ' + group.model,
    cockpit: build.cockpit.model,
    wheelset: state.hubDetail
      ? '花鼓选配 · ' + (blackIncHub() ?? installedHub().title)
      : (customWheel() ? '自定义 · 参考 ' : '') + wheel.brand + ' ' + wheel.model,
  }[category as Section]
  const rim =
    ['rim', 'tire', 'tube-valve', 'spokes'].includes(part.id) || state.detail?.id === 'rim'
  const target = configurable() ? 'data-tab="config"' : `data-config="${category}"`
  return `<div class="current-kit"><button ${target}>
    ${icon('adjust', 16)}${comparing ? comparison : note}${icon('right', 14)}</button>
    ${part.id === 'power-meter' ? meterSettings() : ''}
    ${rim ? rimSettings() : ''}
    ${rim && !state.detail && part.id !== 'rim' ? '<button data-enter="rim">查看轮圈与轮胎截面</button>' : ''}</div>`
}
