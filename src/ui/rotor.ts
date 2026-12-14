import { build, installedRotor, kitRotor, options } from '../state/build'
import type { Rotor } from '../state/build'
import { state } from '../state/store'
import { icon } from './icons'
import '../styles/rotor.css'

const structures: Record<string, string> = {
  centerline: '一体式',
  wave: '一体式 · 波浪边',
  paceline: '两件式 · 铆接',
  campagnolo: '两件式 · 铆接',
  freeza: '三层夹心 · 散热鳍片',
  floating: '浮动式',
}

// Sorted by how each rotor is built, for the list under the detail view.
const groups = [
  { title: '一体式', types: ['centerline', 'wave'] },
  { title: '两件式', types: ['paceline', 'campagnolo'] },
  { title: '散热与浮动', types: ['freeza', 'floating'] },
]

export function currentRotor() {
  return state.rotorDetail ? state.rotor : installedRotor()
}

export function rotorName(rotor: Rotor) {
  return rotor.brand + ' ' + rotor.model
}

function picture(rotor: Rotor) {
  return `<img alt="" width="54" height="35" src="${import.meta.env.BASE_URL}previews/options/${rotor.id}.png">`
}

export function rotorSpecs(): { label: string; value: string }[] {
  const rotor = currentRotor()
  return [
    { label: '示例', value: rotorName(rotor) },
    { label: '结构', value: structures[rotor.type] },
    { label: '安装接口', value: rotor.mount },
    { label: '模型前后', value: '160 / 140 mm' },
  ]
}

export function rotorSummary() {
  const rotor = currentRotor()
  return rotor.label + ' · ' + rotor.note + (rotor.mount === '六钉' && !state.detail ? '。整车经 Center Lock 转接座安装。' : '。')
}

export function rotorSource() {
  const rotor = currentRotor()
  return `<a class="hub-source" target="_blank" rel="noopener" href="${rotor.source}">${rotor.sourceName} ↗</a>`
}

export function rotorComparison() {
  const current = currentRotor()
  const fitted = installedRotor()
  const rows = groups
    .map(
      (group) =>
        `<h4>${group.title}</h4>` +
        group.types
          .map((type) => options.rotor.find((item) => item.type === type)!)
          .map(
            (item) => `<button data-rotor="${item.id}" aria-pressed="${state.rotorDetail && item === current}">
          ${picture(item)}<span>${rotorName(item)}<small>${item.label} · ${item.mount}${item === fitted ? ' · 当前搭配' : ''}</small></span>
          ${icon(item === current && state.rotorDetail ? 'layers' : 'right', 14)}</button>`,
          )
          .join(''),
    )
    .join('')
  return `<div class="hub-catalog rotor-catalog">
    <h3>碟片结构对照</h3>${rows}
    <p>选择结构只切换教学模型，整车碟片在「搭配 → 套件」中更换。</p>
    <details><summary>尺寸与接口</summary>
      <p>公路车常见 140 与 160 mm，山地车多用 180 与 203 mm。卡钳转接座决定可用的盘径。</p>
      <p>六钉碟片的螺栓孔距为 44 mm，用 T25 螺栓；Center Lock 碟片靠花键与锁环固定。<a target="_blank" rel="noopener" href="https://www.sram.com/en/service/articles/SRAM-Brake-Rotor-Overview">SRAM 碟片总览</a> 列出了各系列的厚度和接口。</p>
    </details>
  </div>`
}

export function rotorPanel() {
  const rotor = state.rotor
  return `<div class="detail-row rotor-nav">
    <button data-id="rotor">${icon('left', 14)} 返回</button>
    <select aria-label="碟片结构" data-rotor-type>${options.rotor
      .map(
        (item) =>
          `<option value="${item.id}" ${item === rotor ? 'selected' : ''}>${item.label} · ${item.brand}</option>`,
      )
      .join('')}</select>
  </div>`
}

export function rotorChoice() {
  const kit = kitRotor()
  return [['auto', '跟随套件 · ' + rotorName(kit)], ...options.rotor.map((item) => [item.id, rotorName(item)])]
}

export function rotorNote() {
  const rotor = installedRotor()
  return `${rotor.label} · ${rotor.mount}${build.brake === 'disc' ? '' : ' · 圈刹时不安装'}`
}

export function rotorResults(query: string) {
  if (!query || query === '碟片') return ''
  return options.rotor
    .filter((item) =>
      (rotorName(item) + ' ' + item.label + ' ' + item.mount + ' ' + item.note + ' 碟片 rotor')
        .toLowerCase()
        .includes(query),
    )
    .map(
      (item) => `<button data-rotor="${item.id}">${rotorName(item)}<small>碟片 · ${item.label}</small></button>`,
    )
    .join('')
}
