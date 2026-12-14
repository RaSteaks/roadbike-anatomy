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

function card(term: Term) {
  const part = term.part ? catalog.get(term.part) : undefined
  const related = (term.see ?? []).map((id) => terms.get(id)).filter((t): t is Term => Boolean(t))
  const options = term.options
    ? `<table class="term-options"><thead><tr><th scope="col">方案</th><th scope="col">优势</th><th scope="col">劣势</th></tr></thead>
      <tbody>${term.options
        .map((o) => `<tr><th scope="row">${o.name}</th><td>${o.good}</td><td>${o.bad}</td></tr>`)
        .join('')}</tbody></table>`
    : ''
  const compare = term.compare ? compareButton(term.compare.detail, term.compare.a, term.compare.b) : ''
  return `<article class="term${term.options ? ' wide' : ''}" id="term-${term.id}" tabindex="-1">
    <h3>${term.name}${term.en ? `<small lang="en">${term.en}</small>` : ''}</h3>
    <p>${term.text}</p>
    ${term.example ? `<p class="term-example"><b>例</b>${term.example}</p>` : ''}
    ${options}
    ${term.choose ? `<p class="term-choose"><b>如何选择</b>${term.choose}</p>` : ''}
    ${
      part || related.length || compare
        ? `<div class="term-links">
      ${compare}
      ${part ? `<button class="term-part" data-exploded="${part.id}">${icon('layers', 14)}拆开看${partName(part)}</button>` : ''}
      ${related.map((t) => `<button data-glossary="${t.id}">${t.name}</button>`).join('')}
    </div>`
        : ''
    }
  </article>`
}

export function showGlossary(root: HTMLElement, focus = '') {
  root.innerHTML = `<div class="library-page glossary-page">
    <div class="library-controls">
      <div class="library-heading"><h1 id="library-title" tabindex="-1">名词解释</h1>
        <button data-return>${icon('left', 14)} 返回图鉴</button></div>
      <p class="glossary-intro">公路车上常见的规格写法和专业名词。涉及零部件的名词可以直接打开它的爆炸图，也能继续查看相关名词。</p>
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
  </div>`
  const search = root.querySelector<HTMLInputElement>('input')!
  const count = root.querySelector<HTMLElement>('[role=status]')!
  const list = root.querySelector<HTMLElement>('.glossary-list')!
  const chips = [...root.querySelectorAll<HTMLButtonElement>('[data-group]')]
  let group = ''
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
  refresh()
  const target = focus && root.querySelector<HTMLElement>(`#term-${CSS.escape(focus)}`)
  if (target) {
    target.classList.add('flash')
    target.scrollIntoView({ block: 'center' })
    target.focus({ preventScroll: true })
  } else root.querySelector('h1')!.focus({ preventScroll: true })
}
