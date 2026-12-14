import { build, options } from '../state/build'
import { lineups, shimanoSingle } from '../content/references'
import type { Lineup } from '../content/references'
import { compareButton, rival } from './compare'
import './tiers.css'

// Groupset tiers within each brand, entry level first. The generations and
// gear counts follow the lineup tables in content/*-road.json; `builds` names
// the groupsets this atlas can fit to the bike.
interface Tier {
  series: string
  generation: string
  gears: string
  role: string
  builds?: { id: string; label: string }[]
}

const ladders: { brand: string; note: string; tiers: Tier[] }[] = [
  {
    brand: 'Shimano',
    note: '同一代里，Di2 与机械版的齿比和换挡逻辑相同，差别在于由电机还是钢索推动拨链器。',
    tiers: [
      { series: 'CLARIS', generation: 'R2000', gears: '8 速 · 机械', role: '入门与通勤，结构最简单。' },
      {
        series: 'SORA',
        generation: 'R3000',
        gears: '9 速 · 机械',
        role: '入门公路车常见，另有机械碟刹版。',
      },
      {
        series: 'TIAGRA',
        generation: '4700 / R4000',
        gears: '10 / 11 速 · 机械',
        role: '进阶训练与长途。4700 另有液压碟刹版。',
      },
      {
        series: '105',
        generation: 'R7100',
        gears: '12 速 · 机械或 Di2',
        role: '业余训练与比赛的常见起点，也是 Shimano 公路线里最低的 12 速与 Di2 档次。',
        builds: [
          { id: '105', label: '机械' },
          { id: '105-di2', label: 'Di2' },
        ],
      },
      {
        series: 'ULTEGRA',
        generation: 'R8100',
        gears: '12 速 · 仅 Di2',
        role: '高阶业余，功能与旗舰一致，用料稍重。上一代 R8000 为 11 速机械。',
        builds: [{ id: 'ultegra', label: 'Di2' }],
      },
      {
        series: 'DURA-ACE',
        generation: 'R9200',
        gears: '12 速 · 仅 Di2',
        role: '职业比赛旗舰，同代中最轻。',
        builds: [{ id: 'dura-ace', label: 'Di2' }],
      },
    ],
  },
  {
    brand: 'SRAM',
    note: '公路系列现均为无线电子变速 AXS。SRAM 将 Apex 归入 Gravel。',
    tiers: [
      {
        series: 'Rival',
        generation: 'AXS E1',
        gears: '12 速 · 电子',
        role: '公路 AXS 的入门档。旧款 Rival 22 为 11 速机械。',
        builds: [{ id: 'rival', label: 'Rival 22' }],
      },
      {
        series: 'Force',
        generation: 'AXS E1 / D2',
        gears: '12 速 · 电子',
        role: '中高档，与旗舰共享无线换挡逻辑。',
        builds: [{ id: 'force', label: 'D2' }],
      },
      {
        series: 'RED',
        generation: 'AXS E1',
        gears: '12 速 · 电子',
        role: '旗舰，同代中最轻。',
        builds: [{ id: 'red', label: 'E1' }],
      },
    ],
  },
  {
    brand: 'Campagnolo',
    note: '13 速的 Record 与 Super Record 均为无线电子变速，分公路双盘、All Road 双盘和公路单盘。',
    tiers: [
      {
        series: 'Chorus',
        generation: '12s',
        gears: '12 速 · 机械',
        role: '图鉴中 Campagnolo 的入门档，有液压碟刹和圈刹两版。',
        builds: [{ id: 'chorus', label: '12s' }],
      },
      { series: 'Record', generation: '13', gears: '13 速 · 无线电子', role: '高阶档，与旗舰同为 13 速。' },
      {
        series: 'Super Record',
        generation: '13 / Wireless 12s',
        gears: '13 或 12 速 · 无线电子',
        role: '旗舰。12s 另有机械版。',
        builds: [{ id: 'record', label: 'Wireless 12s' }],
      },
    ],
  },
]

const aspects = [
  ['速别', '飞轮片数越多，相邻挡位越密，换挡时踏频变化越小。新速别通常先出现在旗舰，再逐步下放。'],
  ['变速方式', '机械用钢索拉动拨链器；电子由电机推动，按键更轻，换挡更一致。'],
  ['制动', '入门档常见圈刹或机械碟刹，中高档以液压碟刹为主，也保留圈刹版本。'],
  ['材质与重量', '越往上越多用碳纤维、中空曲柄和轻量螺栓，同样的零件更轻、更硬。'],
  ['价格', '每升一档价格涨幅越来越大，性能提升却越来越小。'],
]

function link(url: string, label: string) {
  return `<a href="${url}" target="_blank" rel="noopener noreferrer">${label} ↗</a>`
}

// The manufacturer's configuration charts for one series, every generation listed.
function charts(lineup: Lineup, series: string) {
  const group = build.groupset
  const rows = lineup.rows.filter((row) => row.series.toLowerCase() === series.toLowerCase())
  if (!rows.length) return ''
  return `<div class="tier-charts">${rows
    .map(
      (row) => `<div class="tier-gen"><small>${row.generation}</small><div class="tier-chart-links">${row.charts
        .map((chart) => {
          const active = chart.build === group.id && (!chart.brake || chart.brake === build.brake)
          return `<span data-chart="${chart.page}">${link(new URL(chart.page, lineup.base).href, chart.label)}${active ? '<em>已选</em>' : ''}</span>`
        })
        .join('')}</div></div>`,
    )
    .join('')}</div>`
}

function tierRow(tier: Tier, rank: number, top: number, lineup?: Lineup) {
  const rimOnly = !build.frameset.brakes.includes('disc')
  const fits = (tier.builds ?? []).map((item) => {
    const group = options.groupset.find((g) => g.id === item.id)!
    const fitted = build.groupset.id === item.id
    const blocked = rimOnly && !group.rim
    return `<button data-build="groupset" value="${item.id}" aria-pressed="${fitted}" ${blocked ? 'disabled title="当前车架仅支持圈刹"' : ''}
      aria-label="把 ${group.model} 装到车上">${fitted ? '已装' : '装上'} ${item.label}</button>`
  })
  return `<li style="--rank:${rank / top}">
    <div class="tier-name"><b>${tier.series}</b><small>${tier.generation}</small></div>
    <div class="tier-gears">${tier.gears}</div>
    <p>${tier.role}</p>
    ${fits.length ? `<div class="tier-fit">${fits.join('')}</div>` : ''}
    ${lineup ? charts(lineup, tier.series) : ''}
  </li>`
}

// One block per brand: its tiers with what sets them apart, the groupsets
// this atlas can fit, and the maker's configuration charts. Flagship on top,
// so the list reads like a ladder. The full profile explains the differences
// and lists every brand; the build options show only the fitted brand.
export function groupsetTiers(profile = true) {
  const current = build.groupset.brand
  const brands = ladders
    .filter((ladder) => profile || ladder.brand === current)
    .map((ladder) => {
      const lineup = lineups.find((item) => item.brand === ladder.brand)
      return `<details class="tier-ladder road-lineup"${ladder.brand === current && profile ? ' open' : ''}>
      <summary>${ladder.brand} · 由入门到旗舰</summary>
      <ol reversed>${ladder.tiers
        .map((tier, i) => tierRow(tier, i + 1, ladder.tiers.length, lineup))
        .reverse()
        .join('')}</ol>
      <p class="tier-note">${ladder.note}${lineup ? ' ' + lineup.intro : ''}</p>
      ${lineup ? `<div class="tier-links">
        ${ladder.brand === 'Shimano' ? link(shimanoSingle, '跨系列 弯把液压碟刹 1×12 Di2') : ''}
        ${link(lineup.index, lineup.brand + ' 官方系列总表')}
        <button class="library-link" data-library="${lineup.brand}">查阅 ${lineup.brand} 文档</button></div>` : ''}
    </details>`
    })
    .join('')
  if (!profile) return `<section class="tiers" aria-label="套件档次">${brands}</section>`
  return `<section class="tiers" aria-label="套件档次">
    <h3>套件档次：差在哪</h3>
    <p>同一品牌把套件分成几个档次。各档都完成变速、传动和制动三件事，往上走主要换来更轻的重量、更多的速别和更利落的手感，价格也随之上升。</p>
    <dl class="tier-aspects">${aspects.map(([name, text]) => `<div><dt>${name}</dt><dd>${text}</dd></div>`).join('')}</dl>
    <div class="tier-actions">${compareButton('crankset-bb', build.groupset.id, rival(), '3D 并排对比两款套件')}
    <button class="library-link" data-glossary="brands">各品牌的优劣与怎么选</button>
    <button class="library-link" data-glossary="speeds">看不懂「2×12 速」「Di2」？查看名词解释</button></div>
    ${brands}
  </section>`
}
