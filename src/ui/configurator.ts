import {
  assembly,
  blackIncHub,
  build,
  beds,
  meters,
  nipples,
  presetTires,
  tires,
  tireWidths,
  installedHub,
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
import './configurator.css'

const titles = { frameset: '车架组', groupset: '套件', cockpit: '车把', wheelset: '轮组' }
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
      diameters.map((n) => [String(n), n === 622 ? '700C' : '650B']),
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
      tireWidths.map((w) => [String(w), w + (build.diameter === 622 && !tubular ? 'C' : ' mm')]),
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
        options.frameset.map((f) => [f.id, f.brand + ' · ' + f.model]),
      )}</div>
    <div class="frame-paint"><small>${frame.note}</small>
      <button type="button" class="lettering" data-build="lettering" aria-label="下管品牌文字"
        aria-pressed="${build.lettering}">字标<i aria-hidden="true"></i></button></div>
    ${bar && wheel ? `<button class="section-link" data-build="pairing" ${paired ? 'disabled' : ''}>
      ${paired ? '已搭配' : '搭配'} ${bar.model} + ${wheel.model} ${icon(paired ? 'adjust' : 'right', 13)}</button>` : ''}`
}

function groupControls() {
  const group = build.groupset
  const byBrand = options.groupset.filter((g) => g.brand === group.brand)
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
    <div class="config-line">制动<div class="toggle" role="group" aria-label="制动方式">
      <button data-build="brake" value="disc" aria-pressed="${build.brake === 'disc'}">液压碟刹</button>
      <button data-build="brake" value="rim" aria-pressed="${build.brake === 'rim'}" ${group.rim ? '' : 'disabled'}>拉线圈刹</button>
    </div></div>
    <small>手柄 · ${group[build.brake]}${group.rim ? '' : ' · 此版本仅配碟刹'}</small>
    ${meterSettings()}
    ${roadLineups()}`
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

export function configurator() {
  const group = build.groupset
  const section = (key: Section, body: string) =>
    `<section class="kit" data-section="${key}"><h3>${icon(key, 18)}${titles[key]}</h3>${body}</section>`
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
    ${section('frameset', frameControls())}
    ${section('groupset', groupControls())}
    ${section('cockpit', bars())}
    ${section('wheelset', wheelControls())}
    <p class="kit-note">制动选项按套件手柄区分。车架、轮组和功率计混搭仅作结构对照，实车兼容性请查对应型号手册。</p>
  </div>`
}

export function selectedBuild() {
  const part = state.selected
  const category = state.category?.id
  if (part?.id === 'power-pedal')
    return `<div class="current-kit"><button data-id="power-meter">${icon('adjust', 16)}比较功率计 · 当前选用${meters[build.meter]}${icon('right', 14)}</button></div>`
  if (!part || !category || !(category in titles)) return ''
  const group = build.groupset
  const wheel = build.wheelset
  const reference = assembly(part.id)
  const comparing =
    reference.brake !== build.brake ||
    reference.cockpit !== build.cockpit.type ||
    reference.shift !== group.shift ||
    (state.detail?.id === 'caliper' && build.brake === 'rim') ||
    (state.detail?.id === 'rim-brake' && build.brake === 'disc')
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
  return `<div class="current-kit"><button data-config="${category}">
    ${icon('adjust', 16)}${comparing ? '结构对照 · 当前未装配' : note}${icon('right', 14)}</button>
    ${part.id === 'power-meter' ? meterSettings() : ''}
    ${rim ? rimSettings() : ''}
    ${rim && !state.detail && part.id !== 'rim' ? '<button data-enter="rim">查看轮圈与轮胎截面</button>' : ''}</div>`
}
