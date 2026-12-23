import { beds, comparisonHub, brakeLever, brakes, build, frameBrands, installedHub, installedRotor, kitRotor, meters, nipples, onBike, rimCaliper, tires } from '../state/build'
import {
  configurable,
  configurator,
  gears,
  fittedPart,
  sectionControls,
  tireSize,
  trackFinish,
  wheelSize,
} from './configurator'
import { catalog, categories, color, paths, roles } from '../content/load'
import { terms } from '../content/glossary'
import { linkTerms } from './glossary'
import { ladderSection } from './ladder'
import type { Part } from '../content/load'
import { partName, state, visibleChildren } from '../state/store'
import { icon } from './icons'
import { currentHub, hubComparison, hubPanel } from './hub'
import { roadDocuments } from './road'
import { groupsetTiers } from './tiers'
import { compareButton } from './compare'
import { hubOwner, hubPreview, shortHubTitle } from '../state/hubs'
import { chainComparison, chainPanel, chainSource, chainSpecs, chainSummary } from './chain'
import { currentRotor, rotorComparison, rotorPanel, rotorSource, rotorSpecs, rotorSummary } from './rotor'

// Children in reading order: the groupset by its three jobs, and in every
// group the kinds fitted to this bike before those kept for comparison.
export function sortedChildren(children: Part[]) {
  const sections: { title: string; parts: Part[]; absent?: boolean }[] = []
  const fitted = children.filter((child) => onBike(child.id))
  const absent = children.filter((child) => !onBike(child.id))
  if (fitted.some((child) => child.role))
    for (const [role, title] of Object.entries(roles)) {
      const parts = fitted.filter((child) => child.role === role)
      if (parts.length) sections.push({ title, parts })
    }
  else if (fitted.length) sections.push({ title: '', parts: fitted })
  if (absent.length) sections.push({ title: '对照 · 这辆车上没有', parts: absent, absent: true })
  return sections
}

export function tree(expanded: ReadonlySet<string>, library = false) {
  const row = (part: Part, absent = false): string => {
    const active =
      state.selected === part || (part.id === 'hub' && Boolean(hubOwner(state.selected?.id)))
    const children = visibleChildren(part)
    const open = children && expanded.has(part.id)
    const name = partName(part)
    // Groups open into an exploded view, parts with a detail scene into it.
    const opens = (part.level === 1 || Boolean(part.detail)) && state.detail !== part
    const entry = `<button class="entry level${part.level}" style="--part:${color(part.id)}"
      data-id="${part.id}" ${active && !library ? 'aria-current="true"' : ''}
      ${part.level === 1 ? `title="${name} · ${part.name_en}"` : absent ? 'title="这辆车上没有装，可作结构对照"' : ''}>
      ${part.level === 1 ? icon(part.id, 20) : '<i></i>'}<span>${name}</span></button>`
    const actions =
      (opens
        ? `<button class="row-open" data-open="${part.id}" aria-label="拆开${name}" title="拆开">${icon('layers', 14)}</button>`
        : '') +
      (children
        ? `<button class="row-branch" data-branch="${part.id}" aria-label="${name}子目录" aria-expanded="${open}">${icon('right', 14)}</button>`
        : '')
    const rowHtml = `<div class="row level${part.level}${active && !library ? ' current' : ''}${open ? ' open' : ''}${absent ? ' absent' : ''}"
      style="--part:${color(part.id)}">${entry}${actions}</div>`
    if (!open) return rowHtml
    // Only levels with several kinds of part get captions; a single
    // unnamed section reads as a plain list.
    const sections = part.level === 1 ? sortedChildren(children) : [{ title: '', parts: children }]
    const body = sections
      .map(
        (section) =>
          (section.title && sections.length > 1
            ? `<div class="tree-role${'absent' in section ? ' absent' : ''}">${section.title}</div>`
            : '') + section.parts.map((child) => row(child, 'absent' in section)).join(''),
      )
      .join('')
    return `<div class="group">${rowHtml}${body}</div>`
  }
  return `<button class="entry home" data-id="" ${state.selected || library ? '' : 'aria-current="true"'}>${icon('bike', 20)}<span>整车总览</span></button>
    ${categories.map((part) => row(part)).join('')}`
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
  if (p.id === 'thru-axle' && (build.frameset.axle === 'qr' || state.detail === p))
    return [{ label: '固定方式', value: '前后快拆（QR）' }, { label: '安装宽度', value: '前 100 / 后 130 mm' }, { label: '勾爪', value: '下开口' }]
  if (p.id === 'rim-brake') {
    const brake = rimCaliper(state.wheel)
    return [
      { label: state.wheel === 'front' ? '前夹器' : '后夹器', value: brake.name },
      { label: '固定位置', value: brake.seat },
      { label: '快放位置', value: brake.release },
      { label: '制动面', value: build.brake === 'rim' ? trackFinish() : '独立结构对照' },
    ]
  }
  if (state.detail?.id === 'thru-axle') {
    const wheel = build.wheelset
    if (p.id === 'qr-driver')
      return [{ label: '塔基示例', value: wheel.track ? build.groupset.driver : 'HG' }]
    if (p.id === 'qr-bearings')
      return [{ label: '支承方式', value: wheel.id === 'pr-oxic' ? '独立轴承' : '杯锥滚珠' }]
    if (p.id === 'qr-engagement')
      return [{ label: '结构示意', value: wheel.id === 'pr-oxic' ? '双簧端齿环' : '棘爪与内齿圈' }]
  }
  if (build.frameset.axle === 'qr') {
    if (p.id === 'frame' || p.id === 'fork')
      return [
        { label: '车架', value: build.frameset.model },
        { label: '制动座', value: rimCaliper(p.id === 'frame' ? 'rear' : 'front').seat },
        { label: '轮轴', value: '快拆' },
      ]
    if (p.id === 'hub' && state.hubOverview)
      return [
        { label: '轮组', value: build.wheelset.brand + ' ' + build.wheelset.model },
        { label: '花鼓', value: state.wheel === 'front' ? '前快拆 · 100 mm' : '后快拆 · 130 mm' },
        { label: '制动', value: trackFinish() },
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
  if (p.id === 'seatpost' && ['o2-vam', 'emonda-slr-rim'].includes(build.frameset.id))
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
      ...(build.wheelset.track ? [{ label: '制动边', value: trackFinish() }] : []),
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
    const drive = wheel.g3 || ['c36', 'rapide'].includes(state.hubStyle) ? (2 * rear) / 3 : rear / 2
    return [
      { label: '轮圈端', value: nipples[build.nipple] },
      { label: '前 / 后辐条数', value: front + ' / ' + rear },
      wheel.monocoque
        ? { label: '辐条形式', value: '五片翼形碳辐' }
        : {
            label: '后轮驱动侧 / 非驱动侧',
            value: drive + ' / ' + (rear - drive) + (wheel.g3 ? ' · G3' : ''),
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

// The overview: how the bike divides into six systems and the parts of each
// fitted now, so a visitor can learn the names first and open any of them.
// The build options sit on the second tab.
function overview() {
  const hub = installedHub()
  const group = build.groupset
  const systems = categories
    .map((category) => {
      const parts = (visibleChildren(category) ?? []).filter((child) => onBike(child.id))
      return `<li style="--part:${color(category.id)}">
        <button class="system-head" data-id="${category.id}">${icon(category.id, 19)}<span>${category.name_zh}<small lang="en">${category.name_en}</small></span>${icon('right', 14)}</button>
        <p>${category.summary}</p>
        ${parts.length ? `<div class="parts">${parts.map((c) => `<button data-id="${c.id}">${partName(c)}</button>`).join('')}</div>` : ''}
      </li>`
    })
    .join('')
  return `<div class="panel-head home-head"><div class="panel-title"><h1>整车总览</h1><div lang="en">Road Bike Overview</div></div>
    <div class="pane-tabs" role="tablist" aria-label="整车总览">
      <button role="tab" data-tab="info" aria-selected="true">认识这辆车</button>
      <button role="tab" data-tab="config" aria-selected="false">${icon('adjust', 14)}搭配</button></div></div>
    <div class="quick-build"><strong>${build.frameset.brand} ${build.frameset.model}</strong>
      <small>${group.brand} ${group.model} · ${build.cockpit.model} · ${build.wheelset.brand} ${build.wheelset.model}</small>
      <div class="quick-actions"><button data-tab="info">认识这辆车</button>
      <button data-config="frameset">自由搭配 ${icon('right', 14)}</button></div></div>
    <div class="pane" data-pane="info">
    <h3 class="static-overview">${build.brake === 'rim' ? build.frameset.model + ' · 参考搭配预览' : '公路自行车 · 默认装配预览'}</h3>
    <p class="summary">一辆公路车可以分成六个系统。点系统名看它整体怎么工作，点零件名让它从车上跳出来。</p>
    <p class="home-build">这辆车：${build.frameset.brand} ${build.frameset.model} · ${group.brand} ${group.model} · ${build.wheelset.brand} ${build.wheelset.model}
      <button class="section-link" data-tab="config">换搭配 ${icon('right', 13)}</button></p>
    <ol class="systems">${systems}</ol>
    <h3>机构精选</h3>
    ${build.brake === 'rim'
      ? `<button class="feature" data-enter="rim-brake"><img src="${import.meta.env.BASE_URL}previews/${rimCaliper('front').file}.png" alt=""><span>${rimCaliper('front').name}<small>圈刹夹器 · 夹合与回位</small></span>${icon('right', 15)}</button>`
      : `<button class="feature" data-enter="${hub.owner}" data-system="${hub.id}"><img src="${import.meta.env.BASE_URL}previews/${hubPreview(hub, catalog.get(hub.owner)!.detail!)}.png" alt=""><span>${hub.title}<small>花鼓 · ${hub.label}</small></span>${icon('right', 15)}</button>`}
    <h3>车架几何怎么看</h3>
    <svg class="geometry" role="img" aria-label="堆高是五通到头管顶端的垂直距离，前伸是两者的水平距离" viewBox="0 0 260 142">
      <g fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round">
        <path d="M32 108 81 46l90-8 8 25-77 57-70-12Zm70 12L76 31M179 63l29 45M171 38l-3-10" />
        <path d="M23 108h195M102 120V12m69 26V12m-69 108h136M171 38h67" stroke-width=".8" stroke-dasharray="3 3"/>
      </g>
      <g stroke="var(--accent)" stroke-width="1.2" fill="none"><path d="M102 19h69m-69-4v8m69-8v8M231 38v82m-4 0h8m-8-82h8"/>
        <circle cx="102" cy="120" r="4" fill="var(--surface)"/><circle cx="171" cy="38" r="3" fill="var(--surface)"/></g>
      <g fill="var(--accent)" font-size="11" text-anchor="middle"><text x="136" y="13">前伸 Reach</text><text x="245" y="82" writing-mode="tb">堆高 Stack</text></g>
    </svg>
    <p>堆高是五通到头管顶端的垂直距离，前伸是两者的水平距离。堆高越高、前伸越短，骑姿越直立；反过来越低趴。每款车架、每个尺码都不一样，以厂商几何表为准。</p>
    ${specs([
      { label: '轮径', value: wheelSize() },
      { label: '轮胎', value: tireSize() },
      { label: '双盘与飞轮', value: gears() },
      build.brake !== 'rim'
        ? { label: '前后碟片', value: '160 / 140 mm · ' + installedRotor().label }
        : { label: '圈刹', value: rimCaliper('front').seat + ' · ' + rimCaliper('rear').seat },
    ])}
    </div>
    <div class="pane home-config" data-pane="config" hidden>${configurator()}</div>`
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
  } else if (state.hubOverview && build.wheelset.track) {
    action = `<button class="primary" data-enter="thru-axle">${icon('layers')} ${front ? '对照快拆后花鼓' : '拆开快拆后花鼓'} ${icon('arrow')}</button>`
  } else if (state.hubOverview) {
    action = `<button class="primary" data-enter="${hub.owner}" data-system="${hub.id}">${icon('layers')} ${front || comparisonHub() ? '对照后花鼓' : '拆开'} · ${shortHubTitle(hub)} ${icon('arrow')}</button>`
  } else if (p.id === 'thru-axle' && build.frameset.axle !== 'qr') {
    action = `<button class="primary" data-enter="thru-axle">${icon('layers')} 对照快拆结构 ${icon('arrow')}</button>`
  } else if (p.detail) {
    action = `<button class="primary" data-enter="${p.id}">${icon('layers')} 拆开 ${icon('arrow')}</button>`
  }
  const children = state.hubOverview ? undefined : visibleChildren(p)
  const chips = (parts: Part[]) => parts.map((c) => `<button data-id="${c.id}">${partName(c)}</button>`).join('')
  const sections = children?.length ? (p.level === 1 ? sortedChildren(children) : [{ title: '', parts: children }]) : []
  const links =
    sections.length > 1
      ? sections
          .map(
            (section) => `<div class="parts-section${'absent' in section ? ' absent' : ''}">
              ${section.title ? `<h4>${section.title}</h4>` : ''}<div class="parts">${chips(section.parts)}</div></div>`,
          )
          .join('')
      : sections.length
        ? `<div class="parts">${chips(sections[0].parts)}</div>`
        : ''
  const title = front ? '前花鼓' : partName(p)
  let en = hubPage && owner ? hub.title : p.name_en
  let summary = p.summary
  if (p.id === 'thru-axle' && (build.frameset.axle === 'qr' || owner === p)) {
    en = 'Quick Release'
    summary = '快拆杆穿过空心轮轴，偏心手柄和调节螺母夹紧两侧的开口勾爪。'
  }
  if (build.frameset.axle === 'qr') {
    if (p.id === 'frame') summary = build.frameset.note + '，后夹器固定在' + rimCaliper('rear').seat + '。'
    if (p.id === 'fork') summary = rimCaliper('front').seat + '承接前夹器，左右叉腿末端采用开口勾爪。'
    if (p.id === 'spokes' && build.wheelset.g3) summary = '后轮七组三辐，每组两根来自传动侧，一根来自另一侧。前轮使用放射编法。'
    if (p.id === 'rim-brake' && state.detail) summary = rimCaliper(state.wheel).name + ' · 拆解与动画使用固定外宽的轮圈弧段。'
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
  if (state.hubOverview && !front && comparisonHub())
    summary = comparisonHub() + ' · 整车展示鼓壳和辐条座，内部机构可与下方各款花鼓对照。'
  if (state.hubOverview && !front && build.wheelset.track)
    summary = build.wheelset.hubName + ' · 拆开后可看快拆拉杆、轴承、塔基和鼓壳内部的啮合机构。'
  if (p.id === 'thru-axle' && owner === p)
    summary = (build.wheelset.hubName ?? 'RS500 圈刹后花鼓对照') + ' · 剖开鼓壳，沿轴向拆出支承与传动件。'
  if (p.id === 'seatpost' && build.frameset.id === 'o2-vam')
    summary = 'O2 VAM 的可拆座杆套在车架立管的外侧。拆解时，立管延伸段随车架保留。'
  if (p.id === 'seatpost' && build.frameset.id === 'emonda-slr-rim')
    summary = 'Émonda 的座杆套在加长的立管上，底端的环形夹座锁紧两段管件。'
  if (p.id === 'spokes' && build.wheelset.monocoque)
    summary = 'FIVE 的五片翼形碳辐与轮圈一体成型。图中分开显示，方便观察截面。'
  const source =
    hubPage && !front && !(state.hubOverview && build.wheelset.track)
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
  // Where it is and what it does, what is fitted here, then five sections
  // behind a pinned contents bar: numbers and parts, how it works, brands
  // and tiers, buying and care, and further reading.
  const ladder = p.id === 'groupset' ? groupsetTiers() : ladderSection(p)
  const comparisons =
    (p.id === 'rim-brake' ? compareButton('rim-brake', rimCaliper(state.wheel).id, '', '3D 对比圈刹夹器') : '') +
    (p.id === 'thru-axle' && (owner || build.wheelset.track)
      ? compareButton('quick-release', build.wheelset.track ? build.wheelset.id : 'rs500', '', '3D 对比快拆花鼓') : '') +
    (hubPage && owner ? hubComparison() : '') +
    (p.id === 'rotor' ? rotorComparison() : '') +
    (p.id === 'chain' ? chainComparison() : '')
  const terms = glossaryFor(p.id)
  // Glossary words in the running text, each marked once per profile.
  const used = new Set<string>()
  const link = (text: string) => linkTerms(text, used)
  const blocks: [string, string, string][] = [
    ['overview', '概览', `<h3>关键参数</h3>${specs(currentSpecs(p))}
      ${links ? `<h3>${p.id === 'tube-valve' ? '气嘴分类' : '组成部件'}</h3>${links}` : ''}`],
    ['principle', '原理', `<h3>工作原理</h3><p>${link(p.description).replaceAll('\n\n', '</p><p>')}</p>
      <h4>拆开后看这些地方</h4><ul>${p.anatomy.map((item) => '<li>' + link(item) + '</li>').join('')}</ul>`],
    ['ladder', '品牌与档次', `<h3>品牌与档次</h3>${ladder}${comparisons}
      <h4>${frameCatalog ? '可选品牌' : '常见品牌'}</h4><p class="brands">${brands.join('、')}</p>`],
    ['care', '选购保养', care(p, link)],
    ['sources', '资料', resources || terms ? `<h3>资料</h3>${resources ? `<div class="resources">${resources}</div>` : ''}${terms}` : ''],
  ]
  const shown = blocks.filter(([, , body]) => body.trim())
  const where = [trail(p), p.where].filter(Boolean).join(' · ')
  const nav = `<nav class="dossier-nav" aria-label="档案目录">${shown
    .map(([id, label]) => `<button data-jump="${id}">${label}</button>`)
    .join('')}</nav>`
  return `<div class="panel-head"><div class="panel-title"><h1>${title}</h1><div lang="en">${en}</div></div>${tabs}${nav}</div>
    ${tabs ? `<div class="pane" data-pane="config" hidden>${sectionControls(state.category!.id)}</div>` : ''}
    <div class="pane" data-pane="info">
    ${where ? `<p class="where">${where}</p>` : ''}
    <p class="summary">${summary}</p>${action}
    ${['crankset', 'crank-rings', 'cassette', 'cassette-sprockets'].includes(p.id)
      ? `<button class="library-link" data-cadence>${icon('cadence', 16)}在传动实验室试换挡</button>`
      : ''}
    ${p.id === 'rim' || p.id === 'tube-valve' || owner?.id === 'tube-valve'
      ? `<button class="library-link" data-tips="valve-length">${icon('wrench', 15)}按轮圈框高选气嘴长度</button>`
      : ''}
    ${p.id === 'caliper' || p.id === 'cable-caliper' ? `<div class="parts">
      <button data-enter="${p.id === 'caliper' ? 'cable-caliper' : 'caliper'}">对照${p.id === 'caliper' ? '线拉碟刹摇臂' : '液压碟刹活塞'}</button>
      <button data-id="${p.id === 'caliper' ? 'hose' : 'disc-cable'}">查看${p.id === 'caliper' ? '液压油管' : '碟刹拉线'}</button></div>` : ''}
    ${state.hubOverview && !front && !build.wheelset.track ? hubComparison() : ''}
    ${fittedPart()}
    ${state.category?.id === 'pedals' ? `<div class="pedal-compare">
      ${compareButton('pedal-cleat', 'three-bolt', 'speedplay', '3D 对比三孔锁踏与 Speedplay')}
      ${compareButton('cleat', 'spd-sl', 'speedplay', '3D 对比不同锁片')}
      <button class="library-link" data-glossary="pedal-choose">锁踏与锁片怎么选</button></div>` : ''}
    ${shown.map(([id, , body]) => `<section class="dossier" id="dossier-${id}">${body}</section>`).join('')}
    ${note}</div>`
}

// Where a part sits in the directory, e.g. 套件 › 变速, also telling apart
// search results with similar names such as the derailleurs' cage plates.
export function trail(p: Part) {
  const path = (paths.get(p.id) ?? []).slice(0, -1).map(partName)
  if (p.role) path.push(roles[p.role])
  return path.join(' › ')
}

// What to check before buying, what goes wrong and why, and routine care.
// Parts without the structured fields keep their short tips.
function care(p: Part, link: (text: string) => string) {
  const list = (title: string, items?: string[]) =>
    items?.length ? `<h4>${title}</h4><ul>${items.map((item) => `<li>${link(item)}</li>`).join('')}</ul>` : ''
  // Stacked rather than tabled: the panel is too narrow for three columns.
  const problems = p.problems?.length
    ? `<h4>常见问题</h4><ul class="problems">${p.problems
        .map(
          (x) => `<li><b>${x.symptom}</b><span><em>常见原因</em>${link(x.cause)}</span><span><em>先查</em>${link(x.check)}</span></li>`,
        )
        .join('')}</ul>`
    : ''
  const structured = list('选购时看', p.buy) + problems + list('日常保养', p.care)
  return `<h3>选购与保养</h3>${structured}${structured ? `<h4>小提示</h4>` : ''}<p>${link(p.tips.join(' '))}</p>`
}

// Glossary terms that explain this part, as shortcuts to the glossary page.
function glossaryFor(id: string) {
  const related = [...terms.values()].filter((term) => term.part === id)
  return related.length
    ? `<h4>相关名词</h4><div class="parts">${related
        .map((term) => `<button class="library-link" data-glossary="${term.id}">${term.name}</button>`)
        .join('')}</div>`
    : ''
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
    return `<div class="detail-row">${sides}</div>`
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
    return `<div class="detail-row"><select aria-label="踏板系统" data-pedal-system>
        <option value="three-bolt" ${state.pedalSystem === 'three-bolt' ? 'selected' : ''}>公路三孔</option>
        <option value="speedplay" ${state.pedalSystem === 'speedplay' ? 'selected' : ''}>Wahoo Speedplay</option>
      </select>
      ${mechanisms.map((m) => `<button data-clip="${m.clip}" aria-pressed="${m === selected}">${icon(m === selected ? 'pause' : 'play', 13)}${m.label}</button>`).join('')}</div>
      ${selected ? `<div class="caption">${state.pedalSystem === 'speedplay' ? 'Speedplay 两面都能入锁：锁片从正上方压下，锁片里的弹簧张开后合拢，扣住踏板边缘。' : selected.caption}</div>` : ''}`
  }
  if (owner.id === 'cassette')
    return `<div class="detail-row"><button data-enter="cassette">全部齿片</button>
      <button data-cadence>${icon('cadence', 15)}试换挡</button></div>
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
  // Stepping back is the view's own back button; only demonstrations stay here.
  if (!mechanisms.length) return ''
  return `<div class="detail-row">${owner.id === 'rim-brake' && build.frameset.rimMount === 'under' ? sides : ''}${mechanisms.map((m) => `<button data-clip="${m.clip}" aria-pressed="${m === selected}">${icon(m === selected ? 'pause' : 'play', 13)}${m.label}</button>`).join('')}</div>
    ${selected ? `<div class="caption">${selected.caption}</div>` : ''}`
}
