import { references } from '../content/references'
import type { Reference } from '../content/references'
import { icon } from './icons'
import './library.css'

function options(label: string, items: string[]) {
  return (
    `<option value="">全部${label}</option>` +
    [...new Set(items)].map((item) => `<option>${item}</option>`).join('')
  )
}

function entry(doc: Reference) {
  return `<a class="publication${doc.preview ? ' paper' : ''}" href="${doc.url}" target="_blank" rel="noopener noreferrer">
    ${doc.preview ? `<img src="${import.meta.env.BASE_URL}previews/options/${doc.preview}.png" alt="">` : icon('document', 20)}
    <span><strong>${doc.title}</strong>
    <small>${doc.brand}${doc.series.length ? ' · ' + doc.series.join(' / ') : ''}</small></span>
    <span class="publication-type">${doc.type}</span><small>${doc.format}</small>${icon('external', 16)}
  </a>`
}

export function showLibrary(root: HTMLElement, brand: string) {
  root.innerHTML = `<div class="library-page">
    <div class="library-controls">
    <div class="library-heading"><h1 id="library-title" tabindex="-1">文档与白皮书</h1>
      <button data-return>${icon('left', 14)} 返回图鉴</button></div>
    <form role="search" aria-label="筛选官方资料">
      <label>${icon('search', 17)}<input type="search" aria-label="搜索文档" placeholder="查找文档、组件或型号"></label>
      <select aria-label="文档品牌">${options('品牌', references.map((doc) => doc.brand).sort())}</select>
      <select aria-label="文档系列"></select>
      <select aria-label="文档类型">${options(
        '类型',
        references.map((doc) => doc.type),
      )}</select>
    </form>
    <div class="library-count"><span role="status"></span><button data-clear>清除筛选</button></div>
    </div>
    <div class="publications"></div>
  </div>`
  const form = root.querySelector('form')!
  const search = form.querySelector('input')!
  const [manufacturer, series, type] = form.querySelectorAll('select')
  const clear = root.querySelector<HTMLButtonElement>('[data-clear]')!
  const count = root.querySelector<HTMLElement>('[role=status]')!
  const results = root.querySelector<HTMLElement>('.publications')!
  manufacturer.value = brand
  function refresh(resetSeries = false) {
    const docs = references.filter((doc) => !manufacturer.value || doc.brand === manufacturer.value)
    if (resetSeries)
      series.innerHTML = options(
        '系列',
        docs.flatMap((doc) => doc.series),
      )
    const terms = search.value.trim().toLowerCase().split(/\s+/)
    const matches = docs.filter((doc) => {
      if (type.value && doc.type !== type.value) return false
      if (series.value && !doc.series.includes(series.value)) return false
      const keywords = [
        doc.brand,
        ...doc.series,
        doc.title,
        doc.type,
        doc.format,
        doc.brand === 'Campagnolo' ? 'cp' : '',
        doc.url.split('/').at(-1),
      ]
        .join(' ')
        .toLowerCase()
      return terms.every((term) => keywords.includes(term))
    })
    clear.disabled = !(search.value || manufacturer.value || series.value || type.value)
    count.textContent = `共 ${matches.length} 份官方资料`
    root.scrollTop = 0
    results.innerHTML =
      matches.map(entry).join('') || '<p>没有匹配的文档。试试更短的型号或清除筛选。</p>'
  }
  form.onsubmit = (event) => event.preventDefault()
  form.oninput = (event) => refresh(event.target === manufacturer)
  clear.onclick = () => {
    form.reset()
    refresh(true)
    search.focus()
  }
  refresh(true)
  root.querySelector('h1')!.focus({ preventScroll: true })
}
