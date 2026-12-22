import { catalog } from '../content/load'
import { rideChecks, tipGroups, tipsTitle } from '../content/tips'
import type { Tip } from '../content/tips'
import { build } from '../state/build'
import { partName } from '../state/store'
import { icon } from './icons'
import { setupValveSizer, valveMarkup } from './valve'
import './tips.css'

// Both searches use the same wording. A question or a synonym is a better
// destination from the header than a passing mention in a long explanation.
const index = tipGroups.flatMap((group) =>
  group.items.map((tip) => ({
    tip,
    group,
    title: [tip.question, tip.keywords, ...(tip.priorityFor ?? [])].join(' ').toLowerCase(),
    text: [group.label, group.title, ...group.aliases, tip.answer, tip.detail].join(' ').toLowerCase(),
  })),
)

function findTips(query: string) {
  const topic = tipGroups.find((group) => group.label === query || group.title === query || group.aliases.includes(query))
  const words = query.split(/\s+/)
  const hits = index.filter((entry) => {
    if (topic) return entry.group === topic
    return words.every((word) => entry.title.includes(word) || entry.text.includes(word))
  })
  // Only promote an explicit symptom, not generic words such as “刹车”.
  const priority = hits.find((entry) => entry.tip.priorityFor?.includes(query))
  return { topic, hits, priority }
}

export function tipsResults(query: string) {
  if (query.length < 2) return ''
  if (['tips', 'tip', '小技巧', '小贴士', '装车与保养', '技巧'].includes(query))
    return `<button data-tips="">查看全部 ${index.length} 条技巧<small>轮胎选配、装车、保养、骑前检查与排故</small></button>`
  const { topic, hits, priority } = findTips(query)
  if (topic)
    return `<button data-tips="${topic.label}">${topic.title}<small>查看这类的 ${topic.items.length} 条技巧</small></button>`
  const rank = (entry: (typeof index)[number]) => Number(entry === priority) * 2 + Number(entry.title.includes(query))
  return hits
    .sort((a, b) => rank(b) - rank(a))
    .slice(0, 3)
    .map(({ tip, group }) => `<button data-tips="${tip.id}">${tip.question}<small>${group.title}</small></button>`)
    .join('')
}

function partLink(tip: Tip) {
  // Older catalogues describe the quick release in the axle profile only.
  // A missing illustration must never take the text and source down with it.
  const profile = catalog.get(tip.part)
  if (!profile) return ''
  const part = profile.id === 'thru-axle' ? catalog.get('qr-cam') ?? profile : profile
  const exploded = part.detail || part.level === 3
  const label = part.id === 'tube-valve'
    ? '对照三种气嘴'
    : `<span data-tip-part="${part.id}">查看${partName(part)}</span>`
  return `<button data-${exploded ? 'exploded' : 'id'}="${part.id}">${icon(exploded ? 'layers' : 'cube', 15)}${label}</button>`
}

function links(tip: Tip) {
  return `<div class="tip-links">
    ${partLink(tip)}
    <a href="${tip.source[1]}" target="_blank" rel="noopener noreferrer">${tip.source[0]} ${icon('external', 13)}</a>
  </div>`
}

function capacityExample() {
  // The atlas lists chainrings and cogs largest first. This is the required
  // chain take-up, not a claim about the derailleur's rated capacity.
  const kit = build.groupset
  const smallRing = kit.rings.at(-1)!
  const smallCog = kit.cogs.at(-1)!
  const required = (kit.rings[0] - smallRing) + (kit.cogs[0] - smallCog)
  return `当前搭配 · ${kit.model}<br>
    (${kit.rings[0]} − ${smallRing}) + (${kit.cogs[0]} − ${smallCog}) = <b>${required}T</b>`
}

function example(id: string) {
  if (id === 'capacity') return `<p class="capacity-example">${capacityExample()}</p>`
  if (id === 'pressure')
    return `<div class="pressure-fields" role="group" aria-label="胎压换算">
      <label><input type="number" inputmode="decimal" min="0" step="any">bar</label>
      ${icon('swap', 16)}
      <label><input type="number" inputmode="decimal" min="0" step="any">psi</label>
    </div><small role="status">在任一栏输入胎压，换算结果取近似值。</small>`
  return ''
}

function article(tip: Tip) {
  if (tip.id === 'valve-length') return valveMarkup(tip, links(tip))
  if (tip.id === 'checklist')
    return `<article id="tip-checklist" class="ride-list" tabindex="-1">
      <h3>${tip.question}</h3><p>${tip.answer}</p>
      ${rideChecks.map((check) => `<label><input type="checkbox">${check}</label>`).join('')}
      <div class="ride-progress"><span role="status"></span><button data-reset-checks>重新检查</button></div>
      <p>${tip.detail}</p>${links(tip)}
    </article>`
  return `<details id="tip-${tip.id}" class="tip-row">
    <summary><b>${tip.question}</b><span>${tip.answer}</span>${icon('right', 16)}</summary>
    <div><p>${tip.detail}</p>${example(tip.id)}${links(tip)}</div>
  </details>`
}

export function showTips(root: HTMLElement, focus = '', wheel?: 'front' | 'rear') {
  root.innerHTML = `<div class="library-page tips-page">
    <div class="library-heading"><h1 id="library-title" tabindex="-1">${tipsTitle}</h1>
      <button data-return>${icon('left', 14)} 返回图鉴</button></div>
    <div class="library-controls tips-controls">
      <nav aria-label="技巧分类"><button data-topic="" aria-pressed="true">全部</button>
        ${tipGroups.map((group) => `<button data-topic="${group.label}" aria-pressed="false">${group.label}</button>`).join('')}
      </nav>
      <label>${icon('search', 16)}<input type="search" aria-label="搜索技巧" placeholder="搜索技巧或症状"></label>
    </div>
    <div class="tips-count" hidden><span role="status"></span><button data-clear>清除筛选</button></div>
    ${tipGroups.map((group) => `<section class="tip-group">
      <h2>${group.title}</h2>${group.items.map(article).join('')}
    </section>`).join('')}
  </div>`
  const syncWheels = setupValveSizer(root, wheel)
  setupPressure(root)
  setupChecklist(root)
  const controls = root.querySelector<HTMLElement>('.tips-controls')!
  // Firefox can leave a partially visible summary under the sticky filters
  // on Shift+Tab. Only move a keyboard target if the filters obscure it.
  root.querySelector('.tips-page')!.addEventListener('focusin', (event) => {
    const target = event.target
    if (!(target instanceof HTMLElement) || !target.matches('.tip-group :focus-visible')) return
    if (target.getBoundingClientRect().top < controls.getBoundingClientRect().bottom)
      target.scrollIntoView({ block: 'start' })
  })
  const navigate = setupFilters(root)
  navigate(focus)
  return {
    navigate,
    syncBuild() {
      syncWheels()
      root.querySelector('.capacity-example')!.innerHTML = capacityExample()
      // Some labels, such as the derailleur cage, also depend on the kit.
      for (const label of root.querySelectorAll<HTMLElement>('[data-tip-part]')) {
        const part = catalog.get(label.dataset.tipPart!)
        if (part) label.textContent = '查看' + partName(part)
      }
    },
  }
}

function setupPressure(root: HTMLElement) {
  const [bar, psi] = root.querySelectorAll<HTMLInputElement>('.pressure-fields input')
  const pressure = root.querySelector<HTMLElement>('.pressure-fields + small')!
  const hint = pressure.textContent
  // Convert from the edited reading only, never round-trip the rounded field.
  const psiPerBar = 100000 / 6894.757
  for (const input of [bar, psi]) {
    input.oninput = () => {
      const other = input === bar ? psi : bar
      pressure.textContent = input.validity.valid ? hint : '请输入非负的胎压读数。'
      const value = input.valueAsNumber
      const converted = input === bar ? value * psiPerBar : value / psiPerBar
      other.value = input.validity.valid && Number.isFinite(converted) ? converted.toFixed(2) : ''
    }
  }
}

function setupChecklist(root: HTMLElement) {
  const checks = [...root.querySelectorAll<HTMLInputElement>('.ride-list input')]
  const progress = root.querySelector<HTMLElement>('.ride-progress span')!
  const reset = root.querySelector<HTMLButtonElement>('[data-reset-checks]')!
  function updateChecks() {
    const done = checks.filter((check) => check.checked).length
    progress.textContent = `已检查 ${done} / ${checks.length} 项`
    reset.disabled = done === 0
  }
  for (const check of checks) check.onchange = updateChecks
  reset.onclick = () => {
    for (const check of checks) check.checked = false
    updateChecks()
    checks[0].focus({ preventScroll: true })
    checks[0].closest('.tip-group')!.scrollIntoView({ block: 'start' })
  }
  updateChecks()
}

function setupFilters(root: HTMLElement) {
  const search = root.querySelector<HTMLInputElement>('input[type=search]')!
  const buttons = root.querySelectorAll<HTMLButtonElement>('[data-topic]')
  const count = root.querySelector<HTMLElement>('.tips-count')!
  const sections = root.querySelectorAll<HTMLElement>('.tip-group')
  // Hide, rather than replace, matches so trying another topic preserves the
  // valve measurements, checked items and any questions already opened.
  const rows = new Map(index.map((entry) => [entry.tip.id, root.querySelector<HTMLElement>('#tip-' + entry.tip.id)!]))
  let topic = ''
  let restoreOrder: (() => void) | undefined
  function filter() {
    restoreOrder?.()
    restoreOrder = undefined
    const query = search.value.trim().toLowerCase()
    const { hits, priority } = findTips(query)
    const shown = hits.filter((entry) => !topic || entry.group.label === topic)
    for (const row of rows.values()) row.hidden = true
    for (const entry of shown) rows.get(entry.tip.id)!.hidden = false
    for (const section of sections)
      section.hidden = !section.querySelector(':scope > :is(details, article):not([hidden])')
    // Keep keyboard and visual order identical. Move the existing nodes so
    // opening a different result never clears an answer or a measurement.
    if (priority && shown.includes(priority)) {
      const row = rows.get(priority.tip.id)!
      const section = row.parentElement!
      const nextSection = section.nextSibling
      const nextRow = row.nextSibling
      count.after(section)
      section.querySelector('h2')!.after(row)
      restoreOrder = () => {
        section.insertBefore(row, nextRow)
        count.parentElement!.insertBefore(section, nextSection)
      }
    }
    for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.topic === topic))
    count.hidden = !query
    count.querySelector('span')!.textContent = shown.length ? `找到 ${shown.length} 条技巧` : '没有匹配的技巧，试试更短的关键词。'
    root.scrollTop = 0
  }
  search.oninput = filter
  for (const button of buttons) {
    button.onclick = () => {
      topic = button.dataset.topic!
      filter()
    }
  }
  root.querySelector<HTMLButtonElement>('[data-clear]')!.onclick = () => {
    topic = ''
    search.value = ''
    filter()
    search.focus()
  }
  return (focus: string) => {
    const target = rows.get(focus)
    // A header search can point outside the current filters. Clear them only
    // if needed, or when the user explicitly chooses a category or all tips.
    if (!target || target.hidden) {
      topic = tipGroups.find((group) => group.label === focus)?.label ?? ''
      search.value = ''
      filter()
    }
    if (!target || focus === 'valve-length') {
      root.scrollTop = 0
      root.querySelector('h1')!.focus({ preventScroll: true })
      return
    }
    if (target instanceof HTMLDetailsElement) target.open = true
    const heading = target.querySelector('summary') ?? target
    heading.focus({ preventScroll: true })
    target.scrollIntoView({ block: 'start' })
  }
}
