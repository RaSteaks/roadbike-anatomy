import { glossary, terms } from '../content/glossary'
import type { Term } from '../content/glossary'
import { catalog } from '../content/load'
import { partName } from '../state/store'
import { icon } from './icons'
import { compareButton } from './compare'
import './glossary.css'

const words = (term: Term) =>
  [term.name, term.en ?? '', ...(term.aliases ?? [])].map((word) => word.toLowerCase())

// How well a query names a term: 0 exact, 1 within a name, 2 within its text.
function rank(term: Term, query: string) {
  const names = words(term)
  if (names.includes(query)) return 0
  if (names.some((word) => word.includes(query))) return 1
  return (term.text + (term.example ?? '')).toLowerCase().includes(query) ? 2 : 3
}

// Terms for the header search, which mixes them with parts and documents.
export function glossaryResults(query: string) {
  if (query.length < 2) return ''
  return [...terms.values()]
    .map((term) => ({ term, rank: rank(term, query) }))
    .filter((match) => match.rank < 2)
    .sort((a, b) => a.rank - b.rank)
    .slice(0, 4)
    .map(
      ({ term }) =>
        `<button data-glossary="${term.id}">${term.name}<small>名词解释${term.en ? ' · ' + term.en : ''}</small></button>`,
    )
    .join('')
}

// The first sentence of a definition, for previews.
const gist = (term: Term) => term.text.split('。')[0] + '。'

function card(term: Term) {
  const part = term.part ? catalog.get(term.part) : undefined
  const related = (term.see ?? []).map((id) => terms.get(id)).filter((t): t is Term => Boolean(t))
  // Choices read as one stacked card per option rather than a cramped table.
  const options = term.options
    ? `<div class="term-options">${term.options
        .map(
          (o) => `<div class="term-option"><h4>${o.name}</h4>
          <p><b>优势</b>${o.good}</p><p><b>劣势</b>${o.bad}</p></div>`,
        )
        .join('')}</div>`
    : ''
  const compare = term.compare ? compareButton(term.compare.detail, term.compare.a, term.compare.b) : ''
  const lab = ['gear-ratio', 'cadence', 'cross-chain', 'speeds'].includes(term.id)
    ? `<button class="term-part" data-cadence>${icon('cadence', 15)}在传动实验室试换挡</button>`
    : ''
  // Actions open the 3D views; related terms are plain links within the page.
  const actions =
    part || compare || lab
      ? `<div class="term-actions">${lab}${compare}${
          part ? `<button class="term-part" data-exploded="${part.id}">${icon('layers', 14)}拆开看${partName(part)}</button>` : ''
        }</div>`
      : ''
  const see = related.length
    ? `<p class="term-see"><span>相关</span>${related
        .map((t) => `<button class="term-ref" data-term-jump="${t.id}" data-from="${term.id}" data-peek="${t.id}">${t.name}</button>`)
        .join('<i>·</i>')}</p>`
    : ''
  return `<article class="term${term.options ? ' wide' : ''}" id="term-${term.id}" tabindex="-1">
    <h3>${term.name}${term.en ? `<small lang="en">${term.en}</small>` : ''}</h3>
    <div class="term-body">
    <p>${term.text}</p>
    ${term.example ? `<p class="term-example"><b>例</b>${term.example}</p>` : ''}
    ${options}
    ${term.choose ? `<p class="term-choose"><b>如何选择</b>${term.choose}</p>` : ''}
    ${actions}${see}
    </div>
  </article>`
}

// The page currently shown, so the index and the back button can reach it.
let page: { root: HTMLElement; reset(): void } | undefined
const trail: string[] = []

// The glossary's own contents for the left column while the page is open.
export function glossaryIndex() {
  return `<nav class="glossary-index" aria-label="名词目录">${glossary
    .map(
      (group) => `<section><h3>${group.title}</h3>${group.terms
        .map((term) => `<button data-term-jump="${term.id}">${term.name}</button>`)
        .join('')}</section>`,
    )
    .join('')}</nav>`
}

function backButton() {
  const back = page?.root.querySelector<HTMLButtonElement>('.term-back')
  if (!back) return
  const from = terms.get(trail.at(-1) ?? '')
  back.hidden = !from
  if (from) back.innerHTML = `${icon('left', 14)}返回「${from.name}」`
}

// Scroll to a term on the open page, clearing a filter that hides it. A
// jump from another term remembers where it came from for the back button.
export function jumpToTerm(id: string, from = '') {
  if (!page) return
  let target = page.root.querySelector<HTMLElement>(`#term-${CSS.escape(id)}`)
  if (!target) {
    page.reset()
    target = page.root.querySelector<HTMLElement>(`#term-${CSS.escape(id)}`)
  }
  if (!target) return
  if (from) trail.push(from)
  backButton()
  target.classList.remove('flash')
  void target.offsetWidth
  target.classList.add('flash')
  target.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' })
  target.focus({ preventScroll: true })
}

export function showGlossary(root: HTMLElement, focus = '') {
  trail.length = 0
  // Entries carry their own offset below the pinned bar.
  root.style.scrollPaddingTop = '0px'
  root.innerHTML = `<div class="library-page glossary-page">
    <div class="library-heading"><h1 id="library-title" tabindex="-1">名词解释</h1>
      <button data-return>${icon('left', 14)} 返回图鉴</button></div>
    <p class="glossary-intro">公路车上常见的规格写法和专业名词。左侧目录可以直接跳到任一名词；涉及零部件的名词可以打开它的爆炸图。</p>
    <div class="library-controls glossary-controls">
      <form role="search" aria-label="查找名词">
        <label>${icon('search', 17)}<input type="search" aria-label="查找名词" placeholder="例如 2×12、齿比、无钩、Di2"></label>
      </form>
      <nav class="glossary-groups" aria-label="名词分类">
        <button data-group="" aria-pressed="true">全部</button>
        ${glossary.map((group) => `<button data-group="${group.id}" aria-pressed="false">${group.title}</button>`).join('')}
      </nav>
      <div class="library-count"><span role="status"></span></div>
    </div>
    <div class="glossary-list"></div>
    <button class="term-back" hidden></button>
  </div>`
  const search = root.querySelector<HTMLInputElement>('input')!
  const count = root.querySelector<HTMLElement>('[role=status]')!
  const list = root.querySelector<HTMLElement>('.glossary-list')!
  const chips = [...root.querySelectorAll<HTMLButtonElement>('[data-group]')]
  let group = ''
  let spy: IntersectionObserver | undefined
  // The index follows the reading position: the term nearest the top is marked.
  function watch() {
    spy?.disconnect()
    spy = new IntersectionObserver(
      (entries) => {
        const seen = entries.filter((e) => e.isIntersecting).map((e) => e.target.id.slice(5))
        if (!seen.length) return
        for (const entry of document.querySelectorAll<HTMLElement>('.glossary-index [data-term-jump]')) {
          const on = entry.dataset.termJump === seen[0]
          entry.classList.toggle('current', on)
          if (on) entry.scrollIntoView({ block: 'nearest' })
        }
      },
      { root, rootMargin: '-140px 0px -60% 0px' },
    )
    for (const article of list.querySelectorAll('.term')) spy.observe(article)
  }
  function refresh() {
    const query = search.value.trim().toLowerCase()
    let total = 0
    list.innerHTML =
      glossary
        .filter((item) => !group || item.id === group)
        .map((item) => {
          const shown = query
            ? item.terms
                .map((term) => ({ term, rank: rank(term, query) }))
                .filter((match) => match.rank < 3)
                .sort((a, b) => a.rank - b.rank)
                .map((match) => match.term)
            : item.terms
          total += shown.length
          return shown.length
            ? `<section aria-labelledby="group-${item.id}"><h2 id="group-${item.id}">${item.title}</h2>
              <div class="terms">${shown.map(card).join('')}</div></section>`
            : ''
        })
        .join('') || '<p class="glossary-empty">没有找到这个名词。试试更短的写法，或换成中文或英文。</p>'
    count.textContent = `共 ${total} 个名词`
    for (const chip of chips) chip.setAttribute('aria-pressed', String(chip.dataset.group === group))
    watch()
  }
  // Section titles pin just below the search bar, whatever its height.
  const controls = root.querySelector<HTMLElement>('.glossary-controls')!
  new ResizeObserver(() => root.style.setProperty('--controls', controls.offsetHeight + 'px')).observe(controls)
  page = {
    root,
    reset() {
      search.value = ''
      group = ''
      refresh()
    },
  }
  root.querySelector('form')!.onsubmit = (event) => event.preventDefault()
  search.oninput = () => {
    refresh()
    root.scrollTop = 0
  }
  for (const chip of chips)
    chip.onclick = () => {
      group = chip.dataset.group ?? ''
      refresh()
      root.scrollTop = 0
    }
  // Links between terms stay on this page; the back button retraces them.
  root.querySelector<HTMLButtonElement>('.term-back')!.onclick = () => {
    const id = trail.pop()
    backButton()
    if (id) jumpToTerm(id)
  }
  refresh()
  const target = focus && root.querySelector<HTMLElement>(`#term-${CSS.escape(focus)}`)
  if (target) {
    target.classList.add('flash')
    target.scrollIntoView({ block: 'start' })
    target.focus({ preventScroll: true })
  } else root.querySelector('h1')!.focus({ preventScroll: true })
}

// --- Terms inside part profiles ---

// Words that name a glossary term, longest first. Words that are also part
// names are left out: the atlas itself explains those.
let keys: { word: string; id: string; ascii: boolean }[] | undefined
function termKeys() {
  if (keys) return keys
  const parts = new Set([...catalog.values()].map((p) => p.name_zh))
  const list: { word: string; id: string; ascii: boolean }[] = []
  for (const term of terms.values()) {
    // A headword counts from two characters; an alias, being looser, from
    // three, so 张力 in a spring's description does not point at spokes.
    const names = term.name.split(/\s*[/·（）()]\s*/).map((w) => w.trim())
    const aliases = (term.aliases ?? []).map((w) => w.trim())
    for (const [word, alias] of [...names.map((w) => [w, false] as const), ...aliases.map((w) => [w, true] as const)]) {
      const ascii = /^[\x00-\x7f]+$/.test(word)
      if (word.length < (ascii || alias ? 3 : 2) || /^\d/.test(word) || parts.has(word)) continue
      if (list.some((k) => k.word === word)) continue
      list.push({ word, id: term.id, ascii })
    }
  }
  keys = list.sort((a, b) => b.word.length - a.word.length)
  return keys
}

// Mark the first mention of each glossary term in a profile's plain text.
// `used` is shared across the profile so each term is marked once.
export function linkTerms(text: string, used: Set<string>, limit = 10) {
  const all = termKeys()
  const pattern = new RegExp(all.map((k) => k.word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|'), 'gi')
  return text.replace(pattern, (match, offset: number, whole: string) => {
    const key = all.find((k) => k.word.toLowerCase() === match.toLowerCase())
    if (!key || used.has(key.id) || used.size >= limit) return match
    // Latin words count only as whole words: "AXS" but not "MAXSPEED".
    if (key.ascii && /[A-Za-z0-9]/.test((whole[offset - 1] ?? '') + (whole[offset + match.length] ?? '')))
      return match
    used.add(key.id)
    return `<button class="term-ref" data-glossary="${key.id}" data-peek="${key.id}">${match}</button>`
  })
}

// A short definition under any element marked with data-peek, on hover or
// keyboard focus. It is a preview only; the element itself opens the term.
export function setupPeek() {
  const tip = document.createElement('div')
  tip.className = 'term-peek'
  tip.hidden = true
  tip.setAttribute('role', 'tooltip')
  document.body.append(tip)
  const show = (el: HTMLElement) => {
    const term = terms.get(el.dataset.peek ?? '')
    if (!term) return
    tip.innerHTML = `<b>${term.name}</b><span>${gist(term)}</span>`
    tip.hidden = false
    const r = el.getBoundingClientRect()
    const w = tip.offsetWidth
    tip.style.left = Math.max(8, Math.min(innerWidth - w - 8, r.left + r.width / 2 - w / 2)) + 'px'
    const below = r.bottom + 8 + tip.offsetHeight < innerHeight
    tip.style.top = (below ? r.bottom + 8 : r.top - tip.offsetHeight - 8) + 'px'
  }
  const hide = () => (tip.hidden = true)
  document.addEventListener('pointerover', (e) => {
    if (e.pointerType !== 'mouse') return
    const el = (e.target as Element).closest<HTMLElement>('[data-peek]')
    if (el) show(el)
    else hide()
  })
  document.addEventListener('focusin', (e) => {
    const el = (e.target as Element).closest<HTMLElement>('[data-peek]')
    if (el) show(el)
    else hide()
  })
  document.addEventListener('scroll', hide, true)
  document.addEventListener('click', hide)
}
