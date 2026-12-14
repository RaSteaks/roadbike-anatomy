import frameset from '../../content/frameset.json'
import wheelset from '../../content/wheelset.json'
import groupset from '../../content/groupset.json'
import cockpit from '../../content/cockpit.json'
import saddle from '../../content/saddle.json'
import pedals from '../../content/pedals.json'

export interface Part {
  id: string
  level: number
  name_zh: string
  name_en: string
  aliases?: string[]
  description: string
  summary: string
  mesh: string[]
  specs: { label: string; value: string }[]
  anatomy: string[]
  brands: string[]
  tips: string[]
  children?: Part[]
  detail?: string
  mechanisms?: { clip: string; label: string; caption: string }[]
}

export const categories: Part[] = [frameset, wheelset, groupset, cockpit, saddle, pedals]
export const colors = ['#df592d', '#2982b2', '#c58a26', '#8d66bc', '#299369', '#d04661']
export const catalog = new Map<string, Part>()
export const paths = new Map<string, Part[]>()

function index(part: Part, path: Part[]) {
  catalog.set(part.id, part)
  paths.set(part.id, [...path, part])
  part.children?.forEach((child) => index(child, [...path, part]))
}
categories.forEach((part) => index(part, []))

export function color(id: string) {
  const category = paths.get(id)?.[0]
  return category ? colors[categories.indexOf(category)] : '#2565d6'
}

export function previewUrl(name = 'bike') {
  const file = name === 'bike' ? 'bike.webp' : name + '.png'
  return import.meta.env.BASE_URL + 'previews/' + file
}
