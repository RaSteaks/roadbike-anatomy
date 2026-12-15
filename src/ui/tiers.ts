import { build, options } from '../state/build'
import seriesData from '../../content/series.json'
import { lineups, shimanoSingle } from '../content/references'
import type { Lineup } from '../content/references'
import { compareButton, rival } from './compare'
import './tiers.css'

// Groupset tiers within each brand, flagship first. The generations and
// gear counts follow the lineup tables in content/*-road.json; `builds` names
// the groupsets this atlas can fit to the bike.
export interface Tier {
  id: string
  series: string
  generation: string
  class: string
  gears: string
  role: string
  builds?: { id: string; label: string }[]
  aliases?: string[]
}

export const ladders: { brand: string; note: string; series: Tier[] }[] = seriesData.brands

// The series a fitted groupset belongs to, e.g. 105 Di2 → Shimano 105.
export function seriesOf(groupset: string) {
  for (const ladder of ladders)
    for (const tier of ladder.series)
      if (tier.builds?.some((item) => item.id === groupset)) return { brand: ladder.brand, tier }
  return undefined
}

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
      <ol reversed>${ladder.series
        .map((tier, i) => tierRow(tier, ladder.series.length - i, ladder.series.length, lineup))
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
    <h4>套件档次：差在哪</h4>
    <p>同一品牌把套件分成几个档次。各档都完成变速、传动和制动三件事，往上走主要换来更轻的重量、更多的速别和更利落的手感，价格也随之上升。</p>
    <dl class="tier-aspects">${aspects.map(([name, text]) => `<div><dt>${name}</dt><dd>${text}</dd></div>`).join('')}</dl>
    <div class="tier-actions">${compareButton('crankset-bb', build.groupset.id, rival(), '3D 并排对比两款套件')}
    <button class="library-link" data-glossary="brands">各品牌的优劣与怎么选</button>
    <button class="library-link" data-glossary="speeds">看不懂「2×12 速」「Di2」？查看名词解释</button></div>
    ${brands}
  </section>`
}
