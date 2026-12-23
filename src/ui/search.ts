import { catalog, categories, color, props } from '../content/load'
import type { Part } from '../content/load'
import { tipsTitle } from '../content/tips'
import { onBike } from '../state/build'
import { partName } from '../state/store'
import { hubOwner, hubSystems } from '../state/hubs'
import { frameResults } from './configurator'
import { glossaryResults } from './glossary'
import { tipsResults } from './tips'
import { roadResults } from './road'
import { rotorResults } from './rotor'
import { chainResults } from './chain'
import { ladderResults } from './ladder'
import { trail } from './panels'

// The header search. Results come in labelled groups so a part, a model
// number, a term and a passing mention never look alike; Enter opens the
// first button, so the strongest group goes first.

const escape = (text: string) =>
  text.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;')

function group(title: string, html: string) {
  return html ? `<section class="result-group"><h4>${title}</h4>${html}</section>` : ''
}

function partButton(part: Part, note = '') {
  const where = trail(part)
  const absent = part.level > 1 && !onBike(part.id) ? ' · 对照' : ''
  return `<button data-id="${part.id}" style="--part:${color(part.id)}"><span><i></i>${partName(part)}</span>
    <small>${note || (where ? where + absent : part.name_en)}</small></button>`
}

// How well a query names a part: 0 exact, 1 a prefix, 2 within a name.
function rank(part: Part, query: string) {
  const names = [part.name_zh, partName(part), part.name_en, part.id, ...(part.aliases ?? [])].map(
    (name) => name.toLowerCase(),
  )
  if (names.includes(query)) return 0
  if (names.some((value) => value.startsWith(query))) return 1
  if (names.some((value) => value.includes(query))) return 2
  return 3
}

// A few words around the first mention, with the match marked.
function snippet(text: string, query: string) {
  const at = text.toLowerCase().indexOf(query)
  const start = Math.max(0, at - 10)
  const end = Math.min(text.length, at + query.length + 18)
  return (
    (start ? '…' : '') +
    escape(text.slice(start, at)) +
    '<mark>' +
    escape(text.slice(at, at + query.length)) +
    '</mark>' +
    escape(text.slice(at + query.length, end)) +
    (end < text.length ? '…' : '')
  )
}

// Parts whose profile mentions the query: a listed symptom first, then
// care tips and the running text.
function mentions(part: Part, query: string) {
  for (const problem of part.problems ?? []) {
    const text = problem.symptom + '：' + problem.cause
    if (text.toLowerCase().includes(query)) return { order: 0, text: '常见问题 · ' + snippet(text, query) }
  }
  const texts = [
    ...(part.tips ?? []),
    ...(part.buy ?? []),
    ...(part.care ?? []),
    part.where ?? '',
    part.summary,
    part.description,
    ...part.anatomy,
  ]
  const text = texts.find((value) => value.toLowerCase().includes(query))
  return text ? { order: 1, text: snippet(text, query) } : undefined
}

const searchable = () => [...catalog.values()].filter((p) => !(p.id in props) && (!hubOwner(p.id) || p.id === 'hub'))

export function results(term: string) {
  const query = term.trim().toLowerCase()
  if (!query)
    return (
      group('六大系统', categories.map((part) => partButton(part)).join('')) +
      '<p class="result-hint">可以搜零件、型号或系列（R8150、Force）、名词，也可以搜技巧和症状，如「气嘴长度」「变速不准」。</p>'
    )
  const named = searchable()
    .map((part) => ({ part, rank: rank(part, query) }))
    .filter((match) => match.rank < 3)
    .sort((a, b) => a.rank - b.rank)
  const parts = group('零件', named.slice(0, 8).map(({ part }) => partButton(part)).join(''))
  const hubs = hubSystems
    .filter(
      (s) =>
        query !== '花鼓' &&
        (s.title + ' ' + s.label + ' ' + s.note + ' ' + catalog.get(s.owner)!.name_zh)
          .toLowerCase()
          .includes(query),
    )
    .map((s) => `<button data-enter="${s.owner}" data-system="${s.id}">${s.title}<small>花鼓 · ${s.label}</small></button>`)
    .join('')
  const models = group(
    '型号与系列',
    // A series or generation (105, R7100) before the single parts that carry it.
    roadResults(query) + ladderResults(query) + frameResults(query) + hubs + rotorResults(query) + chainResults(query),
  )
  const terms = group('名词', glossaryResults(query))
  const cadence = ['cadence lab', 'cadence', 'cadencelab', '传动实验室', '踏频', '齿比', '传动比', '车速', '换挡', '挡位', 'rpm']
    .includes(query)
    ? '<button data-cadence>传动实验室<small>Cadence Lab · 试换挡，比较踏频与车速</small></button>'
    : ''
  const shown = new Set(named.slice(0, 8).map(({ part }) => part))
  const mentioned =
    query.length < 2
      ? ''
      : searchable()
          .filter((part) => !shown.has(part))
          .map((part) => ({ part, hit: mentions(part, query) }))
          .filter((match) => match.hit)
          .sort((a, b) => a.hit!.order - b.hit!.order)
          .slice(0, 5)
          .map(({ part, hit }) => partButton(part, hit!.text))
          .join('')
  const documents =
    query.length >= 2 && '文档与白皮书 用户手册 技术手册 technical library documents white paper'.includes(query)
      ? '<button data-library="">文档与白皮书<small>Technical Library</small></button>'
      : ''
  // A part named by the query leads; otherwise a model or series does.
  const strong = named.length > 0 && named[0].rank <= 1
  return (
    group('实验', cadence) +
      (strong ? parts + models : models + parts) +
      terms +
      group(tipsTitle, tipsResults(query)) +
      group('介绍里提到', mentioned) +
      group('文档', documents) ||
    '<p class="result-hint">没有找到。可以试试零件名、型号或症状，例如「后拨」「R8150」「刹车异响」。</p>'
  )
}
