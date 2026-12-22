import { build, defaults, options, quickReleaseFile, rimCaliper } from '../state/build'
import { rimBrake, rimBrakes } from '../state/rim'
import { icon } from './icons'
import { catalog } from '../content/load'
import { ladderFacts } from './ladder'
import { seriesOf } from './tiers'
import type { CompareLabel, CompareStage } from '../scene/compare'
import './compare.css'

type Groupset = (typeof options.groupset)[number]

// A part shown side by side, and the versions it can be shown in.
interface Choice {
  id: string
  label: string
  short: string
  model: string
  note: string
}
interface Kind {
  detail: string
  name: string
  choices: () => Choice[]
  rows: Row[]
  pair: (current: string) => [string, string]
  // The ladder in content/ladders that carries official figures for it.
  ladder?: string
}
// A specification row: its name, its value per version, and the part it is about.
type Row = [string, (id: string) => string, string?]

const group = (id: string) => options.groupset.find((g) => g.id === id) ?? options.groupset[0]
const label = (g: Groupset) => g.brand + ' ' + g.model

// A partner for the fitted groupset: the other brand's counterpart.
export function rival(id = build.groupset.id) {
  return group(id).brand === 'Shimano' ? 'red' : 'dura-ace'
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

export const crankAxle = (id: string) => cranks[id]?.axle ?? ''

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

// Groupset parts that have a detail model for every groupset.
const groupsetParts = [
  { detail: 'crankset-bb', name: '牙盘组' },
  { detail: 'cassette', name: '飞轮' },
  { detail: 'rear-derailleur', name: '后拨' },
  { detail: 'front-derailleur', name: '前拨' },
  { detail: 'shifter', name: '刹变手柄' },
]

function groupsetRows(detail: string): Row[] {
  const g = (id: string) => group(id)
  const common: Row[] = [
    ['品牌', (id) => g(id).brand],
    ['系列', (id) => g(id).model],
    ['变速', (id) => (g(id).shift === 'electronic' ? '电子变速' : '机械变速')],
    ['速别', (id) => `${g(id).rings.length} × ${g(id).cogs.length} 速`],
  ]
  const specific: Record<string, Row[]> = {
    'crankset-bb': [
      ['牙盘齿数', (id) => g(id).rings.join(' / ') + 'T', 'crank-rings'],
      ['中轴主轴', (id) => cranks[id]?.axle ?? '—', 'crank-axle'],
      ['盘片安装', (id) => cranks[id]?.rings ?? '—', 'crank-spider'],
      ['最轻挡齿比', (id) => (g(id).rings.at(-1)! / g(id).cogs[0]).toFixed(2)],
      ['最重挡齿比', (id) => (g(id).rings[0] / g(id).cogs.at(-1)!).toFixed(2)],
    ],
    cassette: [
      ['齿数范围', (id) => `${g(id).cogs.at(-1)}-${g(id).cogs[0]}T`, 'cassette-sprockets'],
      ['逐片齿数', (id) => [...g(id).cogs].reverse().join(' · '), 'cassette-sprockets'],
      ['塔基', (id) => g(id).driver, 'cassette-freehub'],
    ],
    'rear-derailleur': [
      ['型号', (id) => g(id).rearDerailleur],
      ['驱动', (id) => (g(id).shift === 'electronic' ? '电机' : '钢索'), 'rd-link'],
      ['导轮 / 张紧轮', (id) => g(id).pulleys.join('T / ') + 'T', 'rd-pulleys'],
    ],
    'front-derailleur': [['驱动', (id) => (g(id).shift === 'electronic' ? '电机' : '钢索'), 'fd-drive']],
    shifter: build.brake === 'rim' ? [
      ['拉线手柄', (id) => g(id).rim!, 'shifter-cable'],
      ['刹车线', () => '线头座与钢索', 'shifter-cable'],
    ] : [
      ['碟刹手柄', (id) => g(id).disc, 'shifter-master'],
      ['圈刹手柄', (id) => g(id).rim ?? '无圈刹版本'],
    ],
  }
  return [...common, ...(specific[detail] ?? [])]
}

// Pedal systems and cleats: what the specification sheets of each system say.
const systems: Record<string, { holes: string; entry: string; float: string; mechanism: string; walk: string; use: string }> = {
  'three-bolt': {
    holes: '三孔',
    entry: '单面入锁',
    float: '看锁片：SPD-SL 0–6°，KÉO 0–9°',
    mechanism: '前钩与后卡扣在踏板上',
    walk: '锁片外露，走路打滑',
    use: '公路训练与比赛',
  },
  'spd-sl': {
    holes: '三孔',
    entry: '单面入锁',
    float: '红 0° / 蓝 2° / 黄 6°',
    mechanism: '卡扣与弹簧在踏板上',
    walk: '锁片外露，走路打滑',
    use: '公路训练与比赛',
  },
  keo: {
    holes: '三孔',
    entry: '单面入锁',
    float: '黑 0° / 灰 4.5° / 红 9°',
    mechanism: '卡扣与弹簧在踏板上',
    walk: '锁片外露，走路打滑',
    use: '公路训练与比赛',
  },
  speedplay: {
    holes: '四孔（三孔鞋需转接底座）',
    entry: '双面入锁',
    float: '在锁片上调整，部分型号 0–15°',
    mechanism: '弹簧装在锁片里',
    walk: '锁片较厚，可加护套行走',
    use: '公路，重视低堆叠与可调浮动',
  },
  spd: {
    holes: '双孔',
    entry: '双面入锁',
    float: '约 4°',
    mechanism: '卡扣与弹簧在踏板上',
    walk: '锁片嵌在鞋底，走路方便',
    use: '通勤、砾石与越野',
  },
}
const systemRows: Row[] = [
  ['鞋底孔位', (id) => systems[id].holes, 'cleat'],
  ['入锁', (id) => systems[id].entry, 'pedal-body'],
  ['浮动角', (id) => systems[id].float, 'cleat'],
  ['卡扣机构', (id) => systems[id].mechanism, 'pedal-retention'],
  ['下车走路', (id) => systems[id].walk],
  ['适合', (id) => systems[id].use],
]

const rimWheels = options.wheelset.filter((wheel) => wheel.track)
const rimWheel = (id: string) => rimWheels.find((wheel) => wheel.id === id)!

const kinds: Kind[] = [
  ...groupsetParts.map((part) => ({
    ...part,
    choices: () =>
      options.groupset.filter((g) => part.detail !== 'shifter' || build.brake !== 'rim' || g.rim).map((g) => ({
        id: g.id,
        label: label(g),
        short: g.model,
        model:
          g.id === defaults.groupset.id ? 'detail/' + part.detail : 'variants/' + g.id + '-' + part.detail,
        note: part.detail === 'shifter' && g.id === 'rival'
          ? 'Rival 22 用 DoubleTap 单拨片控制机械变速，独立刹把负责制动。'
          : notes[part.detail][g.brand] ?? '',
      })),
    get rows() {
      return groupsetRows(part.detail)
    },
    ladder: part.detail === 'crankset-bb' ? 'crankset' : part.detail,
    pair: (current: string): [string, string] => {
      const a = group(current || build.groupset.id).id
      if (part.detail === 'shifter' && build.brake === 'rim')
        return [a, group(a).brand === 'Shimano' ? 'rival' : 'dura-ace']
      return [a, rival(a)]
    },
  })),
  {
    detail: 'rim-brake',
    name: '圈刹夹器',
    choices: () => rimBrakes.map((brake) => ({
      id: brake.id, label: brake.label, short: brake.name,
      model: (brake.file === 'rim-brake' ? 'detail/' : 'variants/') + brake.file,
      note: brake.label + ' · ' + brake.arm + '，快放位置在' + brake.release + '。',
    })),
    rows: [
      ['品牌', (id) => rimBrake(id).brand],
      ['夹臂', (id) => rimBrake(id).arm, 'rim-brake-arms'],
      ['安装座', (id) => rimBrake(id).mount === 'center' ? '中心孔' : '双柱', 'rim-brake-mount'],
      ['后刹位置', (id) => id === 'under' ? '五通下方' : '后上叉', 'rim-brake-pivots'],
      ['快放', (id) => rimBrake(id).release, 'rim-brake-adjuster'],
      ['制动面', () => '轮圈侧壁', 'rim-brake-track'],
    ],
    pair: (current) => {
      const a = current || rimCaliper('front').id
      return [a, a.startsWith('center-') ? 'direct-dura-ace' : 'center-chorus']
    },
  },
  {
    detail: 'quick-release',
    name: '圈刹快拆花鼓',
    choices: () => rimWheels.map((wheel) => ({
      id: wheel.id, label: wheel.brand + ' ' + wheel.model, short: wheel.model,
      model: (wheel.id === 'rs500' ? 'detail/' : 'variants/') + quickReleaseFile(wheel),
      note: wheel.hubName + ' · ' + (wheel.g3 ? 'G3 后轮每组三根辐条。' : '后轮两侧辐条数量相同。'),
    })),
    rows: [
      ['花鼓', (id) => rimWheel(id).hubName!, 'qr-shell'],
      ['前 / 后辐条', (id) => rimWheel(id).spokes!.join(' / '), 'qr-shell'],
      ['支承', (id) => id === 'pr-oxic' ? '独立轴承' : '杯锥滚珠', 'qr-bearings'],
      ['啮合示意', (id) => id === 'pr-oxic' ? '双簧端齿环' : '棘爪与内齿圈', 'qr-engagement'],
      ['后轮安装宽度', () => '130 mm', 'qr-axle'],
    ],
    pair: (current) => {
      const a = current || (build.wheelset.track ? build.wheelset.id : 'zonda')
      return [a, a === 'pr-oxic' ? 'bora-wto' : 'pr-oxic']
    },
  },
  {
    detail: 'pedal-cleat',
    name: '锁踏',
    choices: () => [
      {
        id: 'three-bolt',
        label: '公路三孔（SPD-SL / KÉO 类）',
        short: '三孔锁踏',
        model: 'detail/pedal-cleat',
        note: '三孔锁踏的前钩挂住锁片前缘，后卡扣靠弹簧压住锁片后端；踏板只有一面能入锁，弹簧松紧通常可调。',
      },
      {
        id: 'speedplay',
        label: 'Wahoo Speedplay（棒棒糖）',
        short: 'Speedplay',
        model: 'variants/speedplay-pedal-cleat',
        note: 'Speedplay 的踏板只是一个圆形踏面，弹簧和卡扣装在锁片里；两面都能入锁，浮动角在锁片上调整。',
      },
    ],
    rows: systemRows,
    pair: () => ['three-bolt', 'speedplay'],
  },
  {
    detail: 'cleat',
    name: '锁片',
    choices: () =>
      [
        ['spd-sl', 'Shimano SPD-SL', 'SPD-SL 锁片面积大、三孔固定，颜色表示浮动角。'],
        ['keo', 'LOOK KÉO', 'KÉO 同为三孔，外形与 SPD-SL 不同，两者不能混用。'],
        ['speedplay', 'Wahoo Speedplay', 'Speedplay 锁片里装着卡扣弹簧，底座用四孔固定。'],
        ['spd', 'Shimano SPD（双孔）', 'SPD 锁片小巧，用两颗螺丝装在鞋底凹槽里。'],
      ].map(([id, name, note]) => ({ id, label: name, short: name, model: 'variants/cleat-' + id, note })),
    rows: systemRows,
    pair: () => ['spd-sl', 'speedplay'],
  },
]

const kindOf = (detail: string) => kinds.find((k) => k.detail === detail) ?? kinds[0]

// The parts that can be compared, for menus and profile links elsewhere.
export const components = kinds.map(({ detail, name }) => ({ detail, name }))

export function compareButton(detail: string, a: string, b: string, text?: string) {
  const kind = kindOf(detail)
  const short = (id: string) => kind.choices().find((c) => c.id === id)?.short ?? id
  const name = text ?? `3D 对比 ${short(a)} 与 ${short(b)} 的${kind.name}`
  return `<button class="compare-link" data-compare="${detail}|${a}|${b}">${icon('layers', 14)}${name}</button>`
}

// The specification rows, then the official figures from the part's tier
// ladder that the rows above do not already cover.
function table(kind: Kind, a: string, b: string): { name: string; left: string; right: string; part?: string }[] {
  const base = kind.rows.map(([name, value, part]) => ({ name, left: value(a), right: value(b), part }))
  if (!kind.ladder) return base
  const left = ladderFacts(kind.ladder, a)
  const right = ladderFacts(kind.ladder, b)
  const names = [...new Set([...left, ...right].map((f) => f.name))].filter(
    (name) => !base.some((row) => row.name === name),
  )
  const value = (facts: typeof left, name: string) => facts.find((f) => f.name === name)?.value ?? '—'
  return [...base, ...names.map((name) => ({ name: '官方 · ' + name, left: value(left, name), right: value(right, name) }))]
}

// Groupsets by brand, each named with its tier, e.g. DURA-ACE R9200 Di2 · 旗舰.
function sideOptions(kind: Kind, value: string) {
  const choices = kind.choices()
  const option = (c: Choice) => {
    const tier = options.groupset.some((g) => g.id === c.id) ? seriesOf(c.id)?.tier.class : ''
    return `<option value="${c.id}" ${c.id === value ? 'selected' : ''}>${c.label}${tier ? ' · ' + tier : ''}</option>`
  }
  const brands = [...new Set(choices.map((c) => options.groupset.find((g) => g.id === c.id)?.brand ?? ''))]
  if (brands.length < 2) return choices.map(option).join('')
  return brands
    .map(
      (brand) =>
        `<optgroup label="${brand}">${choices
          .filter((c) => options.groupset.find((g) => g.id === c.id)?.brand === brand)
          .map(option)
          .join('')}</optgroup>`,
    )
    .join('')
}

// What a part is called on one version; SRAM's chainrings bolt straight on.
function partLabel(kind: Kind, id: string, choice: string) {
  if (id === 'crank-spider' && kind.detail === 'crankset-bb' && group(choice).brand === 'SRAM') return '直装盘片接口'
  return catalog.get(id)?.name_zh ?? id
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
  let kind = kindOf(askDetail)
  const valid = (id: string | undefined) => Boolean(id && kind.choices().some((c) => c.id === id))
  let [a, b] = kind.pair(valid(askA) ? askA : '')
  if (valid(askA)) a = askA
  if (valid(askB)) b = askB
  root.innerHTML = `<div class="library-page compare-page">
    <div class="library-heading"><h1 id="library-title" tabindex="-1">套件对比</h1>
      <button data-return>${icon('left', 14)} 返回图鉴</button></div>
    <p class="glossary-intro">选两种款式，拖动模型同步旋转。指向零件或规格行，可在两款模型上查看对应位置。</p>
    <form class="compare-controls" aria-label="对比设置">
      <label class="compare-field"><span>部件</span><select data-component>${kinds
        .map((k) => `<option value="${k.detail}" ${k === kind ? 'selected' : ''}>${k.name}</option>`)
        .join('')}</select></label>
      <label class="compare-field"><span>左侧</span><select data-side="a"></select></label>
      <button type="button" class="compare-swap" aria-label="交换左右" title="交换左右">${icon('swap', 16)}</button>
      <label class="compare-field"><span>右侧</span><select data-side="b"></select></label>
    </form>
    <div class="compare-stage">
      <div class="compare-view">
        <div class="compare-labels" aria-hidden="true"></div>
        <div class="compare-captions"><b data-caption="a"></b><b data-caption="b"></b></div>
        <p class="compare-status" role="status"></p>
      </div>
      <div class="compare-bar">
        <div class="compare-scale" aria-hidden="true"><i></i><span></span></div>
        <div class="compare-tools" role="group" aria-label="显示方式">
          <button type="button" data-compare-mode="side" aria-pressed="true">并排</button>
          <button type="button" data-compare-mode="overlay" aria-pressed="false">重叠</button>
          <button type="button" data-compare-labels aria-pressed="true">零件名</button>
        </div>
        <div class="compare-dock"><label for="compare-amount">拆解程度</label>
          <input id="compare-amount" type="range" min="0" max="100" value="45"><output for="compare-amount">45%</output></div>
      </div>
    </div>
    <div class="compare-diffs" aria-label="差异要点"></div>
    <div class="compare-notes"></div>
    <table class="compare-table"><thead><tr><th scope="col">项目</th><th scope="col" data-head="a"></th><th scope="col" data-head="b"></th></tr></thead><tbody></tbody></table>
  </div>`
  const host = root.querySelector<HTMLElement>('.compare-stage')!
  const view = root.querySelector<HTMLElement>('.compare-view')!
  const status = root.querySelector<HTMLElement>('.compare-status')!
  const slider = root.querySelector<HTMLInputElement>('#compare-amount')!
  const output = root.querySelector('output')!
  const dock = root.querySelector<HTMLElement>('.compare-dock')!
  const layer = root.querySelector<HTMLElement>('.compare-labels')!
  const scaleBar = root.querySelector<HTMLElement>('.compare-scale i')!
  const scaleText = root.querySelector<HTMLElement>('.compare-scale span')!
  const [captionA, captionB] = root.querySelectorAll<HTMLElement>('[data-caption]')
  const [sideA, sideB] = root.querySelectorAll<HTMLSelectElement>('[data-side]')
  const part = root.querySelector<HTMLSelectElement>('[data-component]')!
  const fill = () => {
    sideA.innerHTML = sideOptions(kind, a)
    sideB.innerHTML = sideOptions(kind, b)
  }
  const pick = (id: string) => kind.choices().find((c) => c.id === id)!
  const show = () => {
    void stage?.show(kind.detail, pick(a).model, pick(b).model).then((moving) => {
      // Only the latest pair can decide whether the slider has a clip to play.
      if (moving !== undefined) dock.hidden = !moving
    })
  }

  // One part named everywhere at once: on both models, in the chips and in
  // the table. A version without it says so under its caption.
  let focus = ''
  function focusPart(id: string) {
    focus = id
    const missing = stage?.highlight(id) ?? []
    for (const el of root.querySelectorAll<HTMLElement>('[data-part]'))
      el.classList.toggle('active', Boolean(id) && el.dataset.part === id)
    const names = [a, b].map((choice) => (id ? partLabel(kind, id, choice) : ''))
    ;[captionA, captionB].forEach((caption, i) => {
      const base = pick(i ? b : a).label
      caption.textContent = id ? base + ' · ' + (missing.includes(i) ? '无此部件' : names[i]) : base
      caption.classList.toggle('missing', missing.includes(i))
    })
  }
  const hoverable = (el: HTMLElement) => {
    el.onmouseenter = el.onfocus = () => focusPart(el.dataset.part ?? '')
    el.onmouseleave = el.onblur = () => focusPart('')
  }

  function render() {
    const rowsShown = table(kind, a, b)
    for (const [key, id] of [['a', a], ['b', b]] as const)
      root.querySelector(`[data-head="${key}"]`)!.textContent = pick(id).label
    root.querySelector('tbody')!.innerHTML = rowsShown
      .map(
        (row) =>
          `<tr class="${row.left === row.right ? '' : 'differs'}" ${row.part ? `data-part="${row.part}" tabindex="0"` : ''}>
          <th scope="row">${row.name}</th><td>${row.left}</td><td>${row.right}</td></tr>`,
      )
      .join('')
    // The differences that matter, as chips right under the models.
    // Brand and series are in the captions already; a long list of teeth
    // reads better in the table than in a chip.
    const diffs = rowsShown
      .filter(
        (row) =>
          row.left !== row.right &&
          ![row.left, row.right].includes('—') &&
          !['品牌', '系列', '官方 · 型号'].includes(row.name) &&
          row.left.length + row.right.length < 64,
      )
      .slice(0, 6)
    root.querySelector('.compare-diffs')!.innerHTML = diffs.length
      ? `<h2>差异要点</h2><div>${diffs
          .map(
            (row) => `<button type="button" class="compare-diff" ${row.part ? `data-part="${row.part}"` : ''}>
            <b>${row.name.replace('官方 · ', '')}</b><span>${row.left}</span><i>vs</i><span>${row.right}</span></button>`,
          )
          .join('')}</div>`
      : '<h2>差异要点</h2><p>两者在列出的规格上相同，差别见下方结构说明。</p>'
    for (const el of root.querySelectorAll<HTMLElement>('.compare-diffs [data-part], tbody [data-part]')) hoverable(el)
    const notesShown = [...new Set([pick(a).note, pick(b).note])].filter(Boolean)
    root.querySelector('.compare-notes')!.innerHTML = notesShown.map((note) => `<p>${note}</p>`).join('')
    focusPart('')
    show()
  }

  // A pair reports parts in model order. Reuse those slots while orbiting
  // or scrubbing, and measure the actual names before testing for overlap.
  const tags: HTMLSpanElement[] = []
  function labels(items: CompareLabel[]) {
    while (tags.length > items.length) tags.pop()!.remove()
    items.forEach((item, i) => {
      let tag = tags[i]
      if (!tag) {
        tag = document.createElement('span')
        tag.className = 'compare-part'
        layer.append(tag)
        tags.push(tag)
      }
      const name = partLabel(kind, item.id, item.side ? b : a)
      if (tag.textContent !== name) tag.textContent = name
      if (tag.dataset.part !== item.id) tag.dataset.part = item.id
      tag.classList.toggle('active', item.id === focus)
    })
    const rects = tags.map((tag, i) => {
      const { x, y, viewport } = items[i]
      const width = tag.offsetWidth
      const height = tag.offsetHeight
      const top = Math.max(viewport.y + 2, y - height / 2)
      const left = Math.max(viewport.x + 4, Math.min(x - width / 2, viewport.x + viewport.w - width - 4))
      return new DOMRect(Math.round(left), Math.round(top), width, height)
    })
    const placed: DOMRect[] = []
    rects.forEach((rect, i) => {
      const { x, y, viewport } = items[i]
      const outside =
        x < viewport.x || x > viewport.x + viewport.w ||
        y < viewport.y - rect.height || rect.bottom > viewport.y + viewport.h
      const clash = placed.some(
        (r) => rect.left < r.right + 5 && rect.right > r.left - 5 &&
          rect.top < r.bottom + 4 && rect.bottom > r.top - 4,
      )
      const tag = tags[i]
      tag.style.visibility = outside || clash ? 'hidden' : ''
      if (outside || clash) return
      tag.style.transform = `translate(${rect.x}px, ${rect.y}px)`
      placed.push(rect)
    })
  }

  root.querySelector('form')!.onchange = (event) => {
    if (event.target === part) {
      kind = kindOf(part.value)
      ;[a, b] = kind.pair('')
      fill()
    } else {
      a = sideA.value
      b = sideB.value
    }
    render()
  }
  root.querySelector<HTMLButtonElement>('.compare-swap')!.onclick = () => {
    ;[a, b] = [b, a]
    fill()
    render()
  }
  for (const button of root.querySelectorAll<HTMLButtonElement>('[data-compare-mode]'))
    button.onclick = () => {
      const mode = button.dataset.compareMode === 'overlay' ? 'overlay' : 'side'
      for (const other of root.querySelectorAll<HTMLElement>('[data-compare-mode]'))
        other.setAttribute('aria-pressed', String(other === button))
      host.classList.toggle('overlay', mode === 'overlay')
      stage?.setMode(mode)
    }
  root.querySelector<HTMLButtonElement>('[data-compare-labels]')!.onclick = (event) => {
    layer.hidden = !layer.hidden
    ;(event.currentTarget as HTMLElement).setAttribute('aria-pressed', String(!layer.hidden))
    if (!layer.hidden) stage?.invalidate()
  }
  fill()
  render()
  root.querySelector<HTMLElement>('h1')!.focus({ preventScroll: true })
  if (document.body.classList.contains('static')) {
    host.classList.add('unsupported')
    status.textContent = '此设备未启用 WebGL 2，仅显示规格对比。'
    return
  }
  status.textContent = '载入模型…'
  slider.oninput = () => {
    output.textContent = slider.value + '%'
    stage?.setAmount(slider.valueAsNumber / 100)
  }
  void openStage()

  async function openStage() {
    const { startCompare } = await import('../scene/compare')
    // The user can leave or choose a display mode while the module loads.
    if (root.hidden || !host.isConnected) return
    stage = startCompare(view, status, slider.valueAsNumber / 100, {
      loadFailed() {
        status.innerHTML = '模型载入失败<button type="button" class="library-link">重试</button>'
        status.querySelector('button')!.onclick = show
      },
      get labelsVisible() {
        return !layer.hidden
      },
      hover: focusPart,
      labels,
      scale: (mm, px) => {
        scaleBar.style.width = px + 'px'
        if (scaleText.textContent !== mm + ' mm') scaleText.textContent = mm + ' mm'
      },
    })
    if (host.classList.contains('overlay')) stage.setMode('overlay')
    show()
  }
}
