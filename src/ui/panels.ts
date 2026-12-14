import { beds, blackIncHub, brakeLever, brakes, build, frameBrands, installedHub, installedRotor, kitRotor, meters, nipples, tires } from '../state/build'
import {
  configurable,
  configurator,
  gears,
  fittedPart,
  frameResults,
  sectionControls,
  tireSize,
  wheelSize,
} from './configurator'
import { catalog, categories, color } from '../content/load'
import type { Part } from '../content/load'
import { partName, state, visibleChildren } from '../state/store'
import { icon } from './icons'
import { currentHub, hubComparison, hubPanel } from './hub'
import { roadDocuments, roadResults } from './road'
import { groupsetTiers } from './tiers'
import { glossaryResults } from './glossary'
import { compareButton } from './compare'
import { hubOwner, hubPreview, hubSystems, shortHubTitle } from '../state/hubs'
import { chainComparison, chainPanel, chainResults, chainSource, chainSpecs, chainSummary } from './chain'
import { currentRotor, rotorComparison, rotorPanel, rotorResults, rotorSource, rotorSpecs, rotorSummary } from './rotor'

export function tree(expanded: ReadonlySet<string>, library = false) {
  const row = (part: Part): string => {
    const active =
      state.selected === part || (part.id === 'hub' && Boolean(hubOwner(state.selected?.id)))
    const children = visibleChildren(part)
    const open = children && expanded.has(part.id)
    const name = partName(part)
    // Groups open into an exploded view, parts with a detail scene into it.
    const opens = (part.level === 1 || Boolean(part.detail)) && state.detail !== part
    const entry = `<button class="entry level${part.level}" style="--part:${color(part.id)}"
      data-id="${part.id}" ${active && !library ? 'aria-current="true"' : ''}
      ${part.level === 1 ? `title="${name} · ${part.name_en}"` : ''}>
      ${part.level === 1 ? icon(part.id, 20) : '<i></i>'}<span>${name}</span></button>`
    const actions =
      (opens
        ? `<button class="row-open" data-open="${part.id}" aria-label="拆开${name}" title="拆开">${icon('layers', 14)}</button>`
        : '') +
      (children
        ? `<button class="row-branch" data-branch="${part.id}" aria-label="${name}子目录" aria-expanded="${open}">${icon('right', 14)}</button>`
        : '')
    const rowHtml = `<div class="row level${part.level}${active && !library ? ' current' : ''}${open ? ' open' : ''}"
      style="--part:${color(part.id)}">${entry}${actions}</div>`
    return open ? `<div class="group">${rowHtml}${children.map(row).join('')}</div>` : rowHtml
  }
  return `<button class="entry home" data-id="" ${state.selected || library ? '' : 'aria-current="true"'}>${icon('bike', 20)}<span>整车总览</span></button>
    ${categories.map(row).join('')}`
}

export function breadcrumb() {
  return (
    [
      '<button data-id="">整车</button>',
      ...state.path.map(
        (p) => `<button data-id="${hubOwner(p.id) ? 'hub' : p.id}">${partName(p)}</button>`,
      ),
    ].join(icon('right', 12)) + (state.detail ? icon('right', 12) + '<span>细节</span>' : '')
  )
}

function currentSpecs(p: Part) {
  if (state.detail?.id === 'tube-valve') return p.specs
  if (build.frameset.axle === 'qr') {
    if (p.id === 'thru-axle')
      return [{ label: '固定方式', value: '前后快拆（QR）' }, { label: '勾爪', value: '下开口' }]
    if (p.id === 'frame' || p.id === 'fork')
      return [
        { label: '车架', value: build.frameset.model },
        { label: '制动座', value: p.id === 'frame' ? '后上叉刹车桥' : '前叉冠中心孔' },
        { label: '轮轴', value: '快拆' },
      ]
  }
  if (p.id === 'rotor') return rotorSpecs()
  if (p.id === 'chain') return chainSpecs()
  if (p.id === 'hub' && state.hubDetail)
    return [
      { label: '结构', value: state.hub.system.label },
      { label: '端齿', value: state.teeth + 'T' },
      { label: '塔基对照', value: state.freehub },
    ]
  if (p.id === 'hub' && state.wheel === 'front')
    return [
      build.frameset.axle === 'qr' ? { label: '前轮', value: '快拆' } : { label: '前筒轴', value: '12 × 100 mm' },
      { label: '支承', value: '两侧轴承' },
      { label: '制动', value: build.brake !== 'rim' ? 'Center Lock' : '圈刹' },
    ]
  const kit = build.groupset
  if (p.id === 'rear-derailleur' || p.id === 'rd-pulleys') {
    const di2 = kit.brand === 'Shimano' && kit.shift === 'electronic'
    return [
      { label: '型号', value: kit.rearDerailleur + ' · ' + (di2 ? 'Di2 ' : '') + kit.cogs.length + ' 速' },
      { label: '驱动', value: kit.shift === 'mechanical' ? '变速拉线' : '电机' },
      { label: '图中安装', value: kit.brand === 'SRAM' ? '尾钩直连' : '尾钩与转接连杆' },
      { label: '导向轮 / 张紧轮', value: kit.pulleys.join('T / ') + 'T' },
      ...(kit.id === 'dura-ace' ? [{ label: '总容量', value: '37T' }] : []),
    ]
  }
  if (p.id === 'integrated-cockpit' && build.cockpit.reach)
    return [
      { label: '把组', value: build.cockpit.model },
      { label: '前伸 / 下沉', value: build.cockpit.reach + ' / ' + build.cockpit.drop + ' mm' },
    ]
  if (p.id === 'seatpost' && build.frameset.id === 'o2-vam')
    return [
      { label: '结构', value: '外套式座杆' },
      { label: '固定段', value: '车架立管向上延伸' },
      { label: '可拆件', value: '上段座杆与夹环' },
    ]
  if (p.id === 'seatpost' && build.frameset.isp)
    return [
      { label: '结构', value: '一体式座管（ISP）' },
      { label: '随车架成型', value: '立管延伸段' },
      { label: '可拆件', value: '顶部夹座' },
    ]
  if (p.id === 'power-meter') return [{ label: '测量位置', value: meters[build.meter] }, ...p.specs]
  const tubular = build.tire === 'tubular'
  const tire = [
    { label: '轮胎类型', value: tires[build.tire] },
    { label: '标称尺寸', value: tireSize() },
  ]
  if (['wheelset', 'rim', 'rim-bed', 'rim-wall'].includes(p.id))
    return [
      tubular
        ? { label: '轮径', value: wheelSize() }
        : { label: '胎座直径', value: wheelSize() + ' / ' + build.diameter + ' mm' },
      { label: '轮圈类型', value: beds[build.bed] },
      { label: '前 / 后框高', value: build.front + ' / ' + build.rear + ' mm' },
      { label: tubular ? '胎床宽度' : '内宽', value: build.width + ' mm' },
      { label: '辐条连接', value: nipples[build.nipple] },
      ...tire,
    ]
  if (['tire', 'tube-valve', 'rim-tire', 'rim-tape'].includes(p.id))
    return [...tire, { label: '胎床', value: beds[build.bed] }]
  if (p.id === 'spokes') {
    const wheel = build.wheelset
    const front = wheel.spokes?.[0] ?? 24
    const rear = build.hub === 'auto' || wheel.monocoque ? wheel.spokes?.[1] ?? 24 : 24
    return [
      { label: '轮圈端', value: nipples[build.nipple] },
      { label: '前 / 后辐条数', value: front + ' / ' + rear },
      wheel.monocoque
        ? { label: '辐条形式', value: '五片翼形碳辐' }
        : {
            label: '后轮驱动侧 / 非驱动侧',
            value: ['c36', 'rapide'].includes(state.hubStyle) ? '16 / 8' : rear / 2 + ' / ' + rear / 2,
          },
    ]
  }
  if (p.id === 'shifter')
    return [
      { label: '手柄版本', value: brakeLever() },
      { label: '变速方式', value: kit.shift === 'electronic' ? '电子变速' : '机械变速' },
      { label: '制动方式', value: brakes[build.brake] },
    ]
  if (p.id === 'groupset')
    return [
      { label: '品牌', value: kit.brand },
      { label: '系列', value: kit.model },
      {
        label: '变速',
        value: (kit.shift === 'mechanical' ? '机械' : '电子') + ' · 2 × ' + kit.cogs.length,
      },
      { label: '手柄版本', value: brakeLever() },
      { label: '制动示意', value: brakes[build.brake] },
    ]
  if (p.id === 'cassette-sprockets' && state.cog !== undefined) {
    const teeth = kit.cogs[state.cog]
    return [
      { label: '当前齿片', value: teeth + 'T' },
      { label: '从大到小', value: '第 ' + (state.cog + 1) + ' / ' + kit.cogs.length + ' 片' },
      ...kit.rings.map((n) => ({ label: n + 'T 牙盘传动比', value: (n / teeth).toFixed(2) })),
    ]
  }
  if (p.id === 'cassette')
    return [
      { label: '飞轮片数', value: kit.cogs.length + ' 速' },
      { label: '塔基', value: kit.driver },
      { label: '逐片齿数', value: [...kit.cogs].reverse().join(' · ') },
    ]
  if (p.id === 'crankset' || p.id === 'crank-rings')
    return [
      { label: '双盘齿数', value: kit.rings.join(' / ') + 'T' },
      ...p.specs.filter((s) => !s.value.includes('34T')),
    ]
  if (p.id === 'crank-spider') {
    const spider = kit.id === 'rival' ? '五爪结构' : '四爪结构'
    return [
      { label: '模型', value: kit.driver === 'XDR' ? '直装盘组' : spider },
      ...p.specs.slice(1),
    ]
  }
  return p.specs
}

function specs(values: Part['specs']) {
  return (
    '<dl>' +
    values.map((s) => `<div><dt>${s.label}</dt><dd>${s.value}</dd></div>`).join('') +
    '</dl>'
  )
}

function overview() {
  const hub = installedHub()
  return `${configurator()}
    <h3 class="static-overview">公路自行车 · 默认装配预览</h3>
    <h3>整车几何</h3>
    <svg class="geometry" role="img" aria-label="五通至头管顶端的水平前伸 390 毫米，垂直堆高 565 毫米" viewBox="0 0 260 142">
      <g fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round">
        <path d="M32 108 81 46l90-8 8 25-77 57-70-12Zm70 12L76 31M179 63l29 45M171 38l-3-10" />
        <path d="M23 108h195M102 120V12m69 26V12m-69 108h136M171 38h67" stroke-width=".8" stroke-dasharray="3 3"/>
      </g>
      <g stroke="var(--accent)" stroke-width="1.2" fill="none"><path d="M102 19h69m-69-4v8m69-8v8M231 38v82m-4 0h8m-8-82h8"/>
        <circle cx="102" cy="120" r="4" fill="var(--surface)"/><circle cx="171" cy="38" r="3" fill="var(--surface)"/></g>
      <g fill="var(--accent)" font-size="11" text-anchor="middle"><text x="136" y="13">390</text><text x="245" y="82">565</text></g>
    </svg>
    ${specs([
      { label: '轮径', value: wheelSize() },
      { label: '轮胎', value: tireSize() },
      { label: '堆高 / 前伸', value: '565 / 390 mm' },
      { label: '双盘与飞轮', value: gears() },
      build.brake !== 'rim'
        ? { label: '前后碟片', value: '160 / 140 mm · ' + installedRotor().label }
        : { label: '圈刹', value: '前后双轴夹器' },
    ])}
    <h3>机构精选</h3>
    <button class="feature" data-enter="${hub.owner}" data-system="${hub.id}"><img src="${import.meta.env.BASE_URL}previews/${hubPreview(hub, catalog.get(hub.owner)!.detail!)}.png" alt=""><span>${hub.title}<small>花鼓 · ${hub.label}</small></span>${icon('right', 15)}</button>`
}

export function infoPanel() {
  const p = state.selected
  const owner = state.detail
  const note = '<footer>品牌仅作举例，具体规格以厂商对应系列为准。</footer>'
  if (!p) return overview() + note
  const hub = currentHub()
  const hubPage = state.hubOverview || (state.hubDetail && p === owner)
  const front = state.hubOverview && state.wheel === 'front'
  let action = ''
  if (owner) {
    action = `<button class="primary" data-id="${state.hubDetail ? 'hub' : owner.id}">${icon('left', 15)} 返回${partName(owner)}视图</button>`
  } else if (state.hubOverview) {
    action = `<button class="primary" data-enter="${hub.owner}" data-system="${hub.id}">${icon('layers')} ${front || blackIncHub() ? '对照后花鼓' : '拆开'} · ${shortHubTitle(hub)} ${icon('arrow')}</button>`
  } else if (p.detail) {
    action = `<button class="primary" data-enter="${p.id}">${icon('layers')} 拆开 ${icon('arrow')}</button>`
  }
  const links =
    (state.hubOverview ? undefined : visibleChildren(p))
      ?.map((c) => `<button data-id="${c.id}">${partName(c)}</button>`)
      .join('') ?? ''
  const title = front ? '前花鼓' : partName(p)
  let en = hubPage && owner ? hub.title : p.name_en
  let summary = p.summary
  if (build.frameset.axle === 'qr') {
    if (p.id === 'thru-axle') {
      en = 'Quick Release'
      summary = '快拆杆穿过空心轮轴，偏心手柄和调节螺母夹紧两侧的开口勾爪。'
    }
    if (p.id === 'frame') summary = build.frameset.note + '，后上叉之间的刹车桥固定后夹器。'
    if (p.id === 'fork') summary = '叉冠中心孔承接前夹器，左右叉腿末端采用开口勾爪。'
  }
  if (p.id === 'rear-derailleur' && build.groupset.brand === 'Shimano')
    summary = '上导轮在外壳内侧，转到背面能看到两只导轮。上轮引导链条换挡，下轮收紧回程链条。'
  if (p.id === 'rd-cage' && ['red', 'force'].includes(build.groupset.id)) en = 'Cage & Fluid Damper'
  if (p.id === 'power-meter') {
    const types = {
      spider: ['Spider-based Power Meter', '盘爪连接曲柄和盘片，测量左右腿汇合后传向盘片的扭矩。'],
      crank: ['Crank Arm Power Meter', '贴片式传感器固定在曲柄内侧。图中为左侧单边测量。'],
      pedal: ['Pedal-based Power Meter', '脚踏轴心感测受力，双边版本可独立记录两腿输出。'],
    }
    en = types[build.meter][0]
    summary = types[build.meter][1]
  }
  if (p.id === 'seatpost' && build.frameset.isp) {
    en = 'Integrated Seatpost (ISP) & Topper'
    summary = '立管向上延伸，与车架一体成型。高亮的顶部夹座套在延伸段上，拆解时只有夹座移开。'
  }
  if (p.id === 'rim-tape' && build.tire !== 'tubeless') {
    en = build.tire === 'tubular' ? 'Tubular Adhesive' : 'Rim Strip'
    summary =
      build.tire === 'tubular' ? '粘接层连接管胎底布和专用弧形胎床。' : '衬带隔开内胎与轮圈孔缘。'
  }
  if (p.id === 'rotor' && (state.rotorDetail || build.brake !== 'rim')) summary = rotorSummary()
  if (p.id === 'chain') summary = chainSummary()
  // In the Speedplay scene the retention lives in the cleat, not the pedal.
  if (state.detail?.id === 'pedals' && state.pedalSystem === 'speedplay') {
    if (p.id === 'pedals') summary = 'Wahoo Speedplay：圆形的「棒棒糖」踏面两面都能入锁，卡扣弹簧装在锁片里，浮动角在锁片上调整。'
    if (p.id === 'pedal-retention') summary = 'Speedplay 的卡扣弹簧装在锁片里，入锁时向外张开，再合拢扣住踏板边缘。'
    if (p.id === 'cleat') summary = 'Speedplay 锁片用四孔底座固定在鞋底，里面装着卡扣弹簧，浮动角可在锁片上调整。'
  }
  if (hubPage && owner) summary = hub.label + ' · ' + hub.note
  if (front) summary = '轴心固定在前叉上，左右轴承支撑鼓壳。前轮没有塔基和后轮驱动机构。'
  if (state.hubOverview && !front) summary = hub.title + ' · ' + hub.note
  if (state.hubOverview && !front && blackIncHub())
    summary = blackIncHub() + ' · 整车展示鼓壳和辐条座，内部机构可与下方各款花鼓对照。'
  if (p.id === 'seatpost' && build.frameset.id === 'o2-vam')
    summary = 'O2 VAM 的可拆座杆套在车架立管的外侧。拆解时，立管延伸段随车架保留。'
  if (p.id === 'spokes' && build.wheelset.monocoque)
    summary = 'FIVE 的五片翼形碳辐与轮圈一体成型。图中分开显示，方便观察截面。'
  const source =
    hubPage && !front
      ? `<a class="hub-source" target="_blank" rel="noopener" href="${hub.source}">${hub.sourceName} ↗</a>`
      : ''
  const meterSource =
    p.id === 'power-meter' && build.meter === 'spider'
      ? '<a class="hub-source" target="_blank" rel="noopener" href="https://www.sigeyishop.com/faq/">SIGEYI AXO 适配说明 ↗</a>'
      : ''
  const tabs = configurable()
    ? `<div class="pane-tabs" role="tablist" aria-label="${title}">
      <button role="tab" data-tab="info" aria-selected="true">档案</button>
      <button role="tab" data-tab="config" aria-selected="false">${icon('adjust', 14)}搭配</button></div>`
    : ''
  // Manufacturer papers belong to the groupset's own parts. A rotor from
  // another maker carries its own source instead of the kit rotor's manual.
  const ownRotor = p.id === 'rotor' || owner?.id === 'rotor'
  const documents =
    state.category?.id === 'groupset' && p.level > 1 && !(ownRotor && currentRotor().id !== kitRotor().id)
      ? roadDocuments(p.id, state.path[1].id)
      : ''
  const resources =
    documents +
    source +
    meterSource +
    (p.id === 'rotor' ? rotorSource() : '') +
    (p.id === 'chain' ? chainSource() : '')
  const frameCatalog = ['frameset', 'frame', 'fork'].includes(p.id)
  const brands = frameCatalog ? frameBrands.map((item) => item.brand) : p.brands
  // What it does, what is fitted here, its numbers and parts, how it works,
  // then care and further reading.
  return `<div class="panel-head"><div class="panel-title"><h1>${title}</h1><div lang="en">${en}</div></div>${tabs}</div>
    ${tabs ? `<div class="pane" data-pane="config" hidden>${sectionControls(state.category!.id)}</div>` : ''}
    <div class="pane" data-pane="info">
    <p class="summary">${summary}</p>${action}
    ${p.id === 'caliper' || p.id === 'cable-caliper' ? `<div class="parts">
      <button data-enter="${p.id === 'caliper' ? 'cable-caliper' : 'caliper'}">对照${p.id === 'caliper' ? '线拉碟刹摇臂' : '液压碟刹活塞'}</button>
      <button data-id="${p.id === 'caliper' ? 'hose' : 'disc-cable'}">查看${p.id === 'caliper' ? '液压油管' : '碟刹拉线'}</button></div>` : ''}
    ${state.hubOverview && !front ? hubComparison() : ''}
    ${fittedPart()}
    ${state.category?.id === 'pedals' ? `<div class="pedal-compare">
      ${compareButton('pedal-cleat', 'three-bolt', 'speedplay', '3D 对比三孔锁踏与 Speedplay')}
      ${compareButton('cleat', 'spd-sl', 'speedplay', '3D 对比不同锁片')}
      <button class="library-link" data-glossary="pedal-choose">锁踏与锁片怎么选</button></div>` : ''}
    <h3>关键参数</h3>${specs(currentSpecs(p))}
    ${links ? `<h3>${p.id === 'tube-valve' ? '气嘴分类' : '组成部件'}</h3><div class="parts">${links}</div>` : ''}
    ${p.id === 'groupset' ? groupsetTiers() : ''}
    <h3>工作原理</h3><p>${p.description.replaceAll('\n\n', '</p><p>')}</p>
    ${hubPage && owner ? hubComparison() : ''}
    ${p.id === 'rotor' ? rotorComparison() : ''}
    ${p.id === 'chain' ? chainComparison() : ''}
    <h3>结构要点</h3><ul>${p.anatomy.map((item) => '<li>' + item + '</li>').join('')}</ul>
    <h3>选购与保养</h3><p>${p.tips.join(' ')}</p>
    <h3>${frameCatalog ? '可选品牌' : '主流品牌'}</h3><p class="brands">${brands.join('、')}</p>
    ${resources ? `<h3>资料</h3><div class="resources">${resources}</div>` : ''}${note}</div>`
}

export function mechanismPanel() {
  const owner = state.detail
  const sides = `<button data-wheel="front" aria-pressed="${state.wheel === 'front'}">前轮</button>
    <button data-wheel="rear" aria-pressed="${state.wheel === 'rear'}">后轮</button>`
  if (state.hubOverview)
    return `<div class="detail-row hub-switch">${sides}<button data-mount>查看装配</button></div>`
  if (state.brakeView && state.brakePreview) return `<div class="detail-row">${sides}</div>`
  if (state.brakeView)
    return `<div class="detail-row">${sides}<button data-mount>查看装配</button></div>`
  if (state.selected?.id === 'rim' || owner?.id === 'rim')
    return `<div class="detail-row">${owner ? '<button data-id="rim">返回</button>' : ''}${sides}</div>`
  if (!owner) return ''
  if (owner.id === 'tube-valve')
    return `<div class="detail-row">
      <button data-enter="tube-valve" aria-pressed="${state.selected === owner}">并排对照</button>
      ${owner.children?.map((part) =>
        `<button data-id="${part.id}" aria-pressed="${state.selected === part}">${part.name_zh}</button>`,
      ).join('')}
    </div>`
  if (state.hubDetail) return hubPanel()
  if (owner.id === 'rotor') return rotorPanel()
  if (owner.id === 'chain') return chainPanel()
  if (owner.id === 'pedals') {
    const mechanisms = owner.mechanisms ?? []
    const selected = mechanisms.find((m) => m.clip === state.clip)
    return `<div class="detail-row"><button data-id="pedals">${icon('left', 14)} 返回</button>
      <select aria-label="踏板系统" data-pedal-system>
        <option value="three-bolt" ${state.pedalSystem === 'three-bolt' ? 'selected' : ''}>公路三孔</option>
        <option value="speedplay" ${state.pedalSystem === 'speedplay' ? 'selected' : ''}>Wahoo Speedplay</option>
      </select>
      ${mechanisms.map((m) => `<button data-clip="${m.clip}" aria-pressed="${m === selected}">${icon(m === selected ? 'pause' : 'play', 13)}${m.label}</button>`).join('')}</div>
      ${selected ? `<div class="caption">${state.pedalSystem === 'speedplay' ? 'Speedplay 两面都能入锁：锁片从正上方压下，锁片里的弹簧张开后合拢，扣住踏板边缘。' : selected.caption}</div>` : ''}`
  }
  if (owner.id === 'cassette')
    return `<div class="detail-row"><button data-id="cassette">${icon('left', 14)} 返回</button>
      <button data-enter="cassette">全部齿片</button></div>
      <div class="cogs" role="group" aria-label="按齿数选择飞轮片">
        ${build.groupset.cogs
          .map(
            (teeth, i) =>
              `<button data-cog="${i}" aria-pressed="${state.cog === i}">${teeth}T</button>`,
          )
          .join('')}
      </div>`
  const mechanisms = owner.mechanisms ?? []
  const selected = mechanisms.find((m) => m.clip === state.clip)
  return `<div class="detail-row"><button data-id="${state.hubDetail ? 'hub' : owner.id}">${icon('left', 14)} 返回</button>
    ${mechanisms.map((m) => `<button data-clip="${m.clip}" aria-pressed="${m === selected}">${icon(m === selected ? 'pause' : 'play', 13)}${m.label}</button>`).join('')}</div>
    ${selected ? `<div class="caption">${selected.caption}</div>` : ''}`
}

export function results(term: string) {
  const query = term.trim().toLowerCase()
  // Exact terms win over nearby words, e.g. "Chain" before "Chainrings".
  function rank(part: Part) {
    const names = [
      part.name_zh,
      partName(part),
      part.name_en,
      part.id,
      ...(part.aliases ?? []),
    ].map((name) => name.toLowerCase())
    if (names.includes(query)) return 0
    if (names.some((value) => value.startsWith(query))) return 1
    if (names.some((value) => value.includes(query))) return 2
    return part.summary.toLowerCase().includes(query) ? 3 : 4
  }
  // An exact part name must stay ahead of series and glossary suggestions
  // because Enter activates the first result.
  const parts = [...catalog.values()]
    .filter((p) => !hubOwner(p.id) || p.id === 'hub')
    .map((part) => ({ part, rank: rank(part) }))
    .filter((match) => match.rank < 4)
    .sort((a, b) => a.rank - b.rank)
    .slice(0, 14)
  const partButton = (p: Part) => `<button data-id="${p.id}">${partName(p)}<small>${p.name_en}</small></button>`
  return (
    parts.filter((match) => match.rank === 0).map(({ part }) => partButton(part)).join('') +
    frameResults(query) +
    hubSystems
      .filter(
        (s) =>
          query &&
          (s.title + ' ' + s.label + ' ' + s.note + ' ' + catalog.get(s.owner)!.name_zh)
            .toLowerCase()
            .includes(query) &&
          query !== '花鼓',
      )
      .map(
        (s) =>
          `<button data-enter="${s.owner}" data-system="${s.id}">${s.title}<small>${s.label}</small></button>`,
      )
      .join('') +
      glossaryResults(query) +
      roadResults(query) +
      rotorResults(query) +
      chainResults(query) +
      (query.length >= 2 && '文档与白皮书 用户手册 技术手册 technical library documents white paper'.includes(query)
        ? '<button data-library="">文档与白皮书<small>Technical Library</small></button>'
        : '') +
      parts.filter((match) => match.rank !== 0).map(({ part }) => partButton(part))
        .join('') || '<p>没有找到匹配的零件</p>'
  )
}
