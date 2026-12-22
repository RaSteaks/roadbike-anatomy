import { build, fitsFrame, options } from '../state/build'
import { catalog, paths } from '../content/load'
import type { Part } from '../content/load'
import { partName } from '../state/store'
import { compareButton, components } from './compare'
import { ladders as seriesLadders, seriesOf } from './tiers'
import type { Tier } from './tiers'
import { icon } from './icons'
import './ladder.css'

// Brands and tiers for one part: what the tiers of each brand have in
// common, what each step up buys, and which row is on this bike. The data
// lives in content/ladders/<part>.json, one file per part.

interface Row {
  // A groupset series from content/series.json, or a tier named in place.
  series?: string
  tier?: string
  generation?: string
  class?: string
  // The groupset this row stands for, when a series has more than one.
  build?: string
  model: string
  // Frames or wheelsets this row stands for, and for frames with an S-Works
  // version, which wordmark marks it as the fitted tier.
  fits?: string[]
  wordmark?: 'brand' | 'sworks'
  values: Record<string, string>
  diff?: string
  source?: string
}
interface Brand {
  brand: string
  character: string
  rows: Row[]
  older?: string
}
export interface Ladder {
  part: string
  takeaway: string
  aspects: { id: string; name: string; why: string }[]
  brands: Brand[]
  cross?: string
  note?: string
}

const files = import.meta.glob<Ladder>('../../content/ladders/*.json', { eager: true, import: 'default' })
export const partLadders = new Map(Object.values(files).map((ladder) => [ladder.part, ladder]))

// The brand tab open for each part and whether rows show as a table; both
// outlive the panel being rebuilt.
const chosen = new Map<string, string>()
let tableView = false

const tierOf = (id?: string) => {
  for (const ladder of seriesLadders) {
    const tier = ladder.series.find((item) => item.id === id)
    if (tier) return tier
  }
  return undefined
}

// A row's stable key, for search results and the fitted mark.
export function rowKey(brand: Brand, row: Row) {
  return (row.build ?? row.series ?? brand.brand + '-' + (row.tier ?? row.model))
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
}

function rowName(row: Row, tier?: Tier) {
  return {
    title: row.tier ?? tier?.series ?? row.model,
    generation: row.generation ?? tier?.generation ?? '',
    rank: row.class ?? tier?.class ?? '',
  }
}

// The row fitted to this bike: its own build, or its series when no other
// row of the brand claims the build.
// The category a part belongs to decides which choice on the bike it follows.
const category = (part: Part) => paths.get(part.id)?.[0]?.id

// The brand fitted to this bike in the part's own category, if any.
function bikeBrand(part: Part) {
  return {
    groupset: build.groupset.brand,
    frameset: build.frameset.brand,
    wheelset: build.wheelset.brand,
  }[category(part) ?? '']
}

function fitted(brand: Brand, row: Row, part: Part) {
  if (row.fits) {
    const id = category(part) === 'wheelset' ? build.wheelset.id : build.frameset.id
    if (!row.fits.includes(id)) return false
    return !row.wordmark || !build.frameset.sworks || row.wordmark === build.wordmark
  }
  if (category(part) !== 'groupset') return false
  const id = build.groupset.id
  if (row.build) return row.build === id
  if (brand.rows.some((other) => other.build === id)) return false
  return Boolean(row.series) && seriesOf(id)?.tier.id === row.series
}

function actions(row: Row, tier: Tier | undefined, part: Part) {
  const builds = (row.build ? [{ id: row.build, label: '' }] : tier?.builds ?? []).map((item) => {
    const group = options.groupset.find((g) => g.id === item.id)
    if (!group) return ''
    const on = build.groupset.id === item.id
    const blocked = !fitsFrame(build.frameset, group)
    const label = item.label || group.model
    return `<button data-build="groupset" value="${item.id}" aria-pressed="${on}" ${blocked ? 'disabled title="与当前车架的圈刹接口不匹配"' : ''}
      aria-label="把 ${group.model} 装到车上">${on ? '已装' : '装上'} ${label}</button>`
  })
  // Parts modelled for every groupset can be set beside the fitted one.
  const detail = part.detail ?? paths.get(part.id)?.find((p) => p.detail)?.detail
  const other = row.build ?? tier?.builds?.[0]?.id
  const lever = detail === 'shifter' && build.brake === 'rim'
  const comparable = detail && components.some((c) => c.detail === detail) &&
    (!lever || options.groupset.find((kit) => kit.id === other)?.rim)
  const compare =
    comparable && other && other !== build.groupset.id ? compareButton(detail!, build.groupset.id, other, '3D 对比') : ''
  const source = row.source
    ? `<a href="${row.source}" target="_blank" rel="noopener noreferrer">官方资料 ↗</a>`
    : ''
  const all = builds.join('') + compare + source
  return all ? `<div class="ladder-actions">${all}</div>` : ''
}

function rows(ladder: Ladder, brand: Brand, part: Part) {
  return brand.rows
    .map((row) => {
      const tier = tierOf(row.series)
      const name = rowName(row, tier)
      const mine = fitted(brand, row, part)
      const values = ladder.aspects
        .filter((aspect) => row.values[aspect.id])
        .map((aspect) => `<div><dt>${aspect.name}</dt><dd>${row.values[aspect.id]}</dd></div>`)
        .join('')
      return `<li class="ladder-row${mine ? ' fitted' : ''}" data-ladder-row="${rowKey(brand, row)}" tabindex="-1">
        <div class="ladder-name">${name.rank ? `<em>${name.rank}</em>` : ''}<b>${name.title}</b>
          ${name.generation ? `<small>${name.generation}</small>` : ''}${mine ? '<span class="ladder-badge">这辆车</span>' : ''}</div>
        <div class="ladder-model">${row.model}</div>
        ${values ? `<dl>${values}</dl>` : ''}
        ${row.diff ? `<p class="ladder-diff">${row.diff}</p>` : ''}
        ${actions(row, tier, part)}
      </li>`
    })
    .join('')
}

// The same rows side by side: one column per tier, a cell marked where it
// differs from the tier above.
function table(ladder: Ladder, brand: Brand) {
  const heads = brand.rows.map((row) => rowName(row, tierOf(row.series)).title)
  const body = ladder.aspects
    .filter((aspect) => brand.rows.some((row) => row.values[aspect.id]))
    .map((aspect) => {
      const cells = brand.rows.map((row, i) => {
        const value = row.values[aspect.id] ?? '—'
        const before = i ? brand.rows[i - 1].values[aspect.id] ?? '—' : value
        return `<td${value !== before ? ' class="changed"' : ''}>${value}</td>`
      })
      return `<tr><th scope="row">${aspect.name}</th>${cells.join('')}</tr>`
    })
    .join('')
  return `<div class="ladder-table"><table><thead><tr><th></th>${heads
    .map((head) => `<th scope="col">${head}</th>`)
    .join('')}</tr></thead><tbody>${body}</tbody></table></div>`
}

// The brand on this bike first, then the others as comparisons.
function ordered(ladder: Ladder, part: Part) {
  const mine = bikeBrand(part)
  return [...ladder.brands].sort((a, b) => Number(b.brand === mine) - Number(a.brand === mine))
}

function brandOf(ladder: Ladder, brands: Brand[]) {
  const remembered = chosen.get(ladder.part)
  if (remembered && brands.some((b) => b.brand === remembered)) return remembered
  return brands[0].brand
}

// A part without a ladder of its own, inside one that has: point there.
function inherited(part: Part) {
  const owner = (paths.get(part.id) ?? [])
    .slice(0, -1)
    .reverse()
    .find((p) => partLadders.has(p.id))
  if (!owner) return ''
  return `<p>这个零件随「${partName(owner)}」整体分档，各品牌、各档次的差别都列在${partName(owner)}的档案里。</p>
    <button class="section-link" data-id="${owner.id}" data-jump="ladder">看${partName(owner)}的品牌与档次 ${icon('right', 13)}</button>`
}

export function hasLadder(part: Part) {
  return partLadders.has(part.id)
}

export function ladderSection(part: Part) {
  const ladder = partLadders.get(part.id)
  if (!ladder) return inherited(part)
  const list = ordered(ladder, part)
  const open = brandOf(ladder, list)
  const mine = bikeBrand(part)
  // Say plainly when the bike's own brand is missing, so the tabs read as
  // examples rather than as a comparison the visitor asked for.
  const missing =
    mine && !ladder.brands.some((b) => b.brand === mine)
      ? `<p class="ladder-missing">这辆车装的是 ${mine}，暂无经官方资料核实的 ${mine} 分档，下面是其他品牌的例子，用来说明分档的思路。</p>`
      : ''
  const tabs = list
    .map(
      (b) =>
        `<button role="tab" data-ladder-brand="${b.brand}" aria-selected="${b.brand === open}">${b.brand}</button>`,
    )
    .join('')
  const brands = list
    .map(
      (b) => `<div class="ladder-brand" data-brand="${b.brand}" ${b.brand === open ? '' : 'hidden'}>
      <p class="ladder-character">${b.character}</p>
      <ol class="ladder-rows" ${tableView ? 'hidden' : ''}>${rows(ladder, b, part)}</ol>
      <div class="ladder-grid" ${tableView ? '' : 'hidden'}>${table(ladder, b)}</div>
      ${b.older ? `<p class="ladder-older">${b.older}</p>` : ''}
    </div>`,
    )
    .join('')
  return `<div class="ladder" data-ladder="${part.id}">
    <p class="ladder-takeaway">${ladder.takeaway}</p>${missing}
    <div class="ladder-aspects">${ladder.aspects
      .map((aspect) => `<details><summary>${aspect.name}</summary><p>${aspect.why}</p></details>`)
      .join('')}</div>
    <div class="ladder-tabs" role="tablist" aria-label="品牌">${tabs}</div>
    ${brands}
    <button class="section-link ladder-view" data-ladder-table aria-pressed="${tableView}">${
      tableView ? '切换为逐档说明' : '切换为表格对比'
    } ${icon('right', 13)}</button>
    ${ladder.cross ? `<p class="ladder-cross">${ladder.cross}</p>` : ''}
    ${ladder.note ? `<p class="ladder-note">${ladder.note}</p>` : ''}
  </div>`
}

// Brand tabs and the list or table view change in place, without rebuilding
// the panel and losing its scroll position.
export function ladderClick(button: HTMLElement) {
  const box = button.closest<HTMLElement>('.ladder')
  if (!box) return false
  if (button.dataset.ladderBrand) {
    const brand = button.dataset.ladderBrand
    chosen.set(box.dataset.ladder!, brand)
    for (const tab of box.querySelectorAll<HTMLElement>('[data-ladder-brand]'))
      tab.setAttribute('aria-selected', String(tab.dataset.ladderBrand === brand))
    for (const pane of box.querySelectorAll<HTMLElement>('.ladder-brand'))
      pane.hidden = pane.dataset.brand !== brand
    return true
  }
  if (button.dataset.ladderTable !== undefined) {
    tableView = !tableView
    for (const list of box.querySelectorAll<HTMLElement>('.ladder-rows')) list.hidden = tableView
    for (const grid of box.querySelectorAll<HTMLElement>('.ladder-grid')) grid.hidden = !tableView
    button.setAttribute('aria-pressed', String(tableView))
    button.innerHTML = `${tableView ? '切换为逐档说明' : '切换为表格对比'} ${icon('right', 13)}`
    // The ladder changes height; keep its brand tabs where the eye was.
    box.querySelector('.ladder-tabs')?.scrollIntoView({ block: 'nearest' })
    return true
  }
  return false
}

// Before a search result opens its part, pick the brand tab holding the row.
export function prepareRow(part: string, key: string) {
  const ladder = partLadders.get(part)
  const brand = ladder?.brands.find((b) => b.rows.some((row) => rowKey(b, row) === key))
  if (brand) chosen.set(part, brand.brand)
  tableView = false
}

const compact = (text: string) => text.toLowerCase().replace(/[\s\-_/·（）()]+/g, '')

// Model numbers and named tiers from every ladder. Series names alone are
// left to the groupset's own results, or one query would list every part.
export function ladderResults(query: string) {
  const key = compact(query)
  if (key.length < 3) return ''
  const hits: string[] = []
  for (const ladder of partLadders.values()) {
    const part = catalog.get(ladder.part)
    if (!part) continue
    for (const brand of ladder.brands)
      for (const row of brand.rows) {
        const tier = tierOf(row.series)
        const named = row.tier ? compact(brand.brand + row.tier) : ''
        const model = compact(row.model)
        if (!(model.includes(key) || (named && (named.includes(key) || compact(row.tier!).includes(key))))) continue
        const name = rowName(row, tier)
        hits.push(`<button data-id="${part.id}" data-ladder="${rowKey(brand, row)}">${row.model}
          <small>${partName(part)} · ${brand.brand} ${name.title}${name.rank ? ' · ' + name.rank : ''}</small></button>`)
      }
  }
  return hits.slice(0, 6).join('')
}

// The official figures of one groupset's version of a part, for the side by
// side comparison: its own row when a row names the build, else its series.
export function ladderFacts(part: string, groupset: string) {
  const ladder = partLadders.get(part)
  if (!ladder) return []
  const series = seriesOf(groupset)?.tier.id
  for (const brand of ladder.brands) {
    const row =
      brand.rows.find((r) => r.build === groupset) ??
      (brand.rows.some((r) => r.build === groupset)
        ? undefined
        : brand.rows.find((r) => !r.build && r.series === series))
    if (row)
      return [
        { name: '型号', value: row.model },
        ...ladder.aspects
          .filter((a) => row.values[a.id])
          .map((a) => ({ name: a.name, value: row.values[a.id] })),
      ]
  }
  return []
}
