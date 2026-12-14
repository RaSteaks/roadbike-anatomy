import { paths } from '../content/load'
import { installedHub } from './build'
import { select, state } from './store'

// Gestures move the explode amount through the same tween as the dock slider,
// which main.ts registers. Without it (static page) the value jumps.
let animator = (value: number) => {
  state.amount = value
}
export function setAnimator(animate: (value: number) => void) {
  animator = animate
}

// Matches the threshold at which other groups disappear in model-registry.
const exploded = () => state.amount > 0.08

// A click on the bike lifts out the part when it has a detail scene of its
// own, otherwise the group it belongs to.
function popUnit(id: string) {
  const path = paths.get(id)
  if (!path) return ''
  const part = path.at(-1)!
  return part.detail || part.level === 1 ? id : path[0].id
}

// The selection a click on `id` leads to, given what is already lifted out.
export function target(id: string) {
  if (!id || state.detail) return id
  const group = paths.get(id)?.[0]
  const selected = state.selected
  if (selected && group && state.category === group) {
    // Inside an assembled group, any of its parts opens the whole group.
    if (selected === group) return exploded() ? id : group.id
    return id
  }
  return popUnit(id)
}

// Whether the next click on the selection opens it further.
export function explodable() {
  const part = state.selected
  if (!part || state.detail || state.clip) return false
  return Boolean(part.detail) || (part === state.category && !exploded())
}

export function explode() {
  if (!explodable()) return false
  const part = state.selected!
  if (part.id === 'hub') {
    const hub = installedHub()
    select(hub.owner, true, undefined, hub)
  } else if (part.detail) select(part.id, true)
  else animator(0.72)
  return true
}

// Go straight to the exploded view that shows a part best, from anywhere:
// its own detail scene, the detail scene it sits in, or, for a part with no
// scene of its own, its group pulled apart with the part selected.
export function openExploded(id: string) {
  const part = paths.get(id)?.at(-1)
  if (!part) return
  if (part.level === 3) {
    select(id, true)
    return
  }
  select(id)
  if (explode()) return
  animator(0.72)
}

// Step back one level: a part inside a detail scene, the detail scene, an
// exploded group, the lifted part or group, then the exploded bike.
export function back() {
  const part = state.selected
  const detail = state.detail
  if (detail) select(detail.id, part !== detail)
  else if (!part) {
    if (!state.amount) return false
    animator(0)
  } else if (exploded()) {
    if (part === state.category) animator(0)
    else select(state.category!.id)
  } else select('')
  return true
}

// Entering a detail scene starts assembled and opens once the model is shown.
export function reveal() {
  if (!state.reveal) return
  const value = state.reveal
  state.reveal = 0
  animator(value)
}
