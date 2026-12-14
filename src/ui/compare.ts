import { build, options } from '../state/build'
import { icon } from './icons'
import type { CompareStage } from '../scene/compare'
import './compare.css'

type Groupset = (typeof options.groupset)[number]

// The groupset parts that have a detail model for every groupset.
export const components = [
  { detail: 'crankset-bb', name: '牙盘组' },
  { detail: 'cassette', name: '飞轮' },
  { detail: 'rear-derailleur', name: '后拨' },
  { detail: 'front-derailleur', name: '前拨' },
  { detail: 'shifter', name: '刹变手柄' },
] as const

const group = (id: string) => options.groupset.find((g) => g.id === id) ?? options.groupset[0]
const label = (g: Groupset) => g.brand + ' ' + g.model
const componentName = (detail: string) =>
  components.find((c) => c.detail === detail)?.name ?? '牙盘组'

// A partner for the fitted groupset: the other brand's counterpart.
export function rival(id = build.groupset.id) {
  return group(id).brand === 'Shimano' ? 'red' : 'dura-ace'
}

export function compareButton(detail: string, a: string, b: string, text?: string) {
  const name = text ?? `3D 对比 ${group(a).model} 与 ${group(b).model} 的${componentName(detail)}`
  return `<button class="compare-link" data-compare="${detail}|${a}|${b}">${icon('layers', 14)}${name}</button>`
}

// Construction facts per groupset that the specification data does not carry.
const cranks: Record<string, { axle: string; rings: string }> = {
  'dura-ace': { axle: 'HOLLOWTECH II · 24 mm 钢轴', rings: '四爪盘爪 · 110 mm 非对称孔距' },
  ultegra: { axle: 'HOLLOWTECH II · 24 mm 钢轴', rings: '四爪盘爪 · 110 mm 非对称孔距' },
  '105': { axle: 'HOLLOWTECH II · 24 mm 钢轴', rings: '四爪盘爪 · 110 mm 非对称孔距' },
  '105-di2': { axle: 'HOLLOWTECH II · 24 mm 钢轴', rings: '四爪盘爪 · 110 mm 非对称孔距' },
  red: { axle: 'DUB · 28.99 mm 铝轴', rings: '直装一体盘片，无盘爪' },
  force: { axle: 'DUB · 28.99 mm 铝轴', rings: '直装一体盘片，无盘爪' },
  rival: { axle: 'GXP · 24 / 22 mm 阶梯轴', rings: '五爪盘爪 · 110 mm 孔距' },
  // Campagnolo crankset technical manual (rev. 08/10-2026), section 1.
  record: { axle: 'Ultra-Torque · 两段半轴端面齿连接', rings: '四爪盘爪 · 内盘 88 mm / 外盘 121 mm 孔距' },
  chorus: { axle: 'Ultra-Torque · 两段半轴端面齿连接', rings: '四爪盘爪 · 内盘 96 mm / 外盘 123 mm 孔距' },
}

// What sets each brand's version of a component apart, in one sentence.
const notes: Record<string, Record<string, string>> = {
  'crankset-bb': {
    Shimano: 'Shimano 把 24 mm 钢轴固定在右曲柄上，四爪盘爪与曲柄一体，盘片用螺栓固定，可单独更换。',
    SRAM: 'SRAM AXS 用更粗的 28.99 mm DUB 铝轴，盘片直接装在曲柄上，不用盘爪和盘钉，可与功率计整体更换。',
    Campagnolo: 'Campagnolo Ultra-Torque 的左右曲柄各带半根轴，在中间用端面齿咬合，再用中央螺栓锁紧。',
  },
  cassette: {
    Shimano: 'Shimano 公路 12 速飞轮装在 HG 塔基上，最小 11T。',
    SRAM: 'SRAM AXS 飞轮装在 XDR 塔基上，最小 10T，所以能配更小的牙盘。',
    Campagnolo: 'Campagnolo 飞轮使用 N3W 塔基，最小 10T。',
  },
  'rear-derailleur': {
    Shimano: 'Shimano 12 速 Di2 后拨与电池有线连接；机械版由钢索拉动。',
    SRAM: 'SRAM AXS 后拨自带可拆电池，与手柄无线通信。',
    Campagnolo: 'Campagnolo Wireless 后拨自带电池，与手柄无线通信。',
  },
  'front-derailleur': {
    Shimano: 'Shimano Di2 前拨由车上的电池供电；机械版由钢索拉动。',
    SRAM: 'SRAM AXS 前拨自带电池，无需走线。',
    Campagnolo: 'Campagnolo 机械前拨由钢索拉动，Wireless 版本自带电池。',
  },
  shifter: {
    Shimano: 'Shimano STI 手柄：刹把内侧的按键负责换挡。',
    SRAM: 'SRAM AXS 手柄：右侧按键换到更重的挡位，左侧换到更轻的挡位，同时按两侧切换牙盘。',
    Campagnolo: 'Campagnolo Ergopower 手柄：拇指拨键加刹把后方的拨片。',
  },
}

function rows(detail: string, a: Groupset, b: Groupset) {
  const shift = (g: Groupset) => (g.shift === 'electronic' ? '电子变速' : '机械变速')
  const common: [string, (g: Groupset) => string][] = [
    ['品牌', (g) => g.brand],
    ['系列', (g) => g.model],
    ['变速', shift],
    ['速别', (g) => `${g.rings.length} × ${g.cogs.length} 速`],
  ]
  const specific: Record<string, [string, (g: Groupset) => string][]> = {
    'crankset-bb': [
      ['牙盘齿数', (g) => g.rings.join(' / ') + 'T'],
      ['中轴主轴', (g) => cranks[g.id]?.axle ?? '—'],
      ['盘片安装', (g) => cranks[g.id]?.rings ?? '—'],
      ['最轻挡齿比', (g) => (g.rings.at(-1)! / g.cogs[0]).toFixed(2)],
      ['最重挡齿比', (g) => (g.rings[0] / g.cogs.at(-1)!).toFixed(2)],
    ],
    cassette: [
      ['齿数范围', (g) => `${g.cogs.at(-1)}-${g.cogs[0]}T`],
      ['逐片齿数', (g) => [...g.cogs].reverse().join(' · ')],
      ['塔基', (g) => g.driver],
    ],
    'rear-derailleur': [
      ['型号', (g) => g.rearDerailleur],
      ['驱动', (g) => (g.shift === 'electronic' ? '电机' : '钢索')],
      ['导轮 / 张紧轮', (g) => g.pulleys.join('T / ') + 'T'],
    ],
    'front-derailleur': [['驱动', (g) => (g.shift === 'electronic' ? '电机' : '钢索')]],
    shifter: [
      ['碟刹手柄', (g) => g.disc],
      ['圈刹手柄', (g) => g.rim ?? '无圈刹版本'],
    ],
  }
  return [...common, ...(specific[detail] ?? [])]
    .map(([name, value]) => {
      const left = value(a)
      const right = value(b)
      return `<tr${left === right ? '' : ' class="differs"'}><th scope="row">${name}</th><td>${left}</td><td>${right}</td></tr>`
    })
    .join('')
}

function selectGroup(name: string, value: string) {
  return `<label class="compare-field"><span>${name}</span><select data-side="${name}">${options.groupset
    .map((g) => `<option value="${g.id}" ${g.id === value ? 'selected' : ''}>${label(g)}</option>`)
    .join('')}</select></label>`
}

let stage: CompareStage | undefined

// The comparison holds its own WebGL context. Release it when leaving the page.
export function closeCompare() {
  stage?.dispose()
  stage = undefined
}

export function showCompare(root: HTMLElement, request = '') {
  closeCompare()
  const [askDetail, askA, askB] = request.split('|')
  let detail = components.some((c) => c.detail === askDetail) ? askDetail : 'crankset-bb'
  let a = group(askA || build.groupset.id).id
  let b = group(askB || rival(a)).id
  root.innerHTML = `<div class="library-page compare-page">
    <div class="library-heading"><h1 id="library-title" tabindex="-1">套件对比</h1>
      <button data-return>${icon('left', 14)} 返回图鉴</button></div>
    <p class="glossary-intro">选一个部件和两款套件，并排查看拆开后的结构，下方列出规格差别。</p>
    <form class="compare-controls" aria-label="对比设置">
      <label class="compare-field"><span>部件</span><select data-component>${components
        .map((c) => `<option value="${c.detail}" ${c.detail === detail ? 'selected' : ''}>${c.name}</option>`)
        .join('')}</select></label>
      ${selectGroup('左侧', a)}
      <button type="button" class="compare-swap" aria-label="交换左右" title="交换左右">${icon('swap', 16)}</button>
      ${selectGroup('右侧', b)}
    </form>
    <div class="compare-stage">
      <div class="compare-captions"><b data-caption="a"></b><b data-caption="b"></b></div>
      <p class="compare-status" role="status"></p>
      <div class="compare-dock"><label for="compare-amount">拆解程度</label>
        <input id="compare-amount" type="range" min="0" max="100" value="83"><output>83%</output></div>
    </div>
    <div class="compare-notes"></div>
    <table class="compare-table"><thead><tr><th scope="col">项目</th><th scope="col" data-head="a"></th><th scope="col" data-head="b"></th></tr></thead><tbody></tbody></table>
  </div>`
  const host = root.querySelector<HTMLElement>('.compare-stage')!
  const status = root.querySelector<HTMLElement>('.compare-status')!
  const slider = root.querySelector<HTMLInputElement>('#compare-amount')!
  const output = root.querySelector('output')!
  const [sideA, sideB] = root.querySelectorAll<HTMLSelectElement>('[data-side]')
  const part = root.querySelector<HTMLSelectElement>('[data-component]')!
  function render() {
    const ga = group(a)
    const gb = group(b)
    for (const [key, g] of [['a', ga], ['b', gb]] as const) {
      root.querySelector(`[data-caption="${key}"]`)!.textContent = label(g)
      root.querySelector(`[data-head="${key}"]`)!.textContent = label(g)
    }
    root.querySelector('tbody')!.innerHTML = rows(detail, ga, gb)
    const brands = [...new Set([ga.brand, gb.brand])]
    root.querySelector('.compare-notes')!.innerHTML = brands
      .map((brand) => `<p><b>${brand}</b>${notes[detail][brand] ?? ''}</p>`)
      .join('')
    void stage?.show(detail, a, b)
  }
  root.querySelector('form')!.onchange = () => {
    detail = part.value
    a = sideA.value
    b = sideB.value
    render()
  }
  root.querySelector<HTMLButtonElement>('.compare-swap')!.onclick = () => {
    ;[a, b] = [b, a]
    sideA.value = a
    sideB.value = b
    render()
  }
  render()
  if (document.body.classList.contains('static')) {
    host.classList.add('unsupported')
    status.textContent = '此设备未启用 WebGL 2，仅显示规格对比。'
  } else {
    status.textContent = '载入模型…'
    void import('../scene/compare').then(({ startCompare }) => {
      if (!host.isConnected) return
      stage = startCompare(host, status, slider.valueAsNumber / 100)
      slider.oninput = () => {
        output.textContent = slider.value + '%'
        stage?.setAmount(slider.valueAsNumber / 100)
      }
      void stage.show(detail, a, b)
    })
  }
  root.querySelector<HTMLElement>('h1')!.focus({ preventScroll: true })
}
