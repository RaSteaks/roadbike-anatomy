import { catalog, paths, props } from '../content/load'
import type { Part } from '../content/load'
import { hubOwner, hubPreview, hubSystem } from './hubs'
import type { HubSystem } from './hubs'
import { assembly, build, calipers, installedHub, installedRotor, quickReleaseFile, rimCaliper } from './build'
import type { Rotor } from './build'
import { kitChain } from './chains'
import type { Chain } from './chains'

// Blender's mating profile reaches its crest at five sixths of a tooth pitch.
export const hubCrest = 5 / 6
export const hubToothCounts = [18, 36, 54] as const
export const enveToothCounts = [40, 60, 80, 100] as const
export const hubFreehubs = ['HG', 'XDR', 'N3W'] as const

export const state = {
  selected: undefined as Part | undefined,
  detail: undefined as Part | undefined,
  amount: 0,
  // Navigation and the viewer switch to the opened group at the same point.
  get exploded() {
    return this.amount > 0.08
  },
  // Explode amount a newly opened detail scene animates to once it is shown.
  reveal: 0,
  clip: '',
  teeth: 36 as (typeof hubToothCounts | typeof enveToothCounts)[number],
  freehub: 'HG' as (typeof hubFreehubs)[number],
  hub: {
    system: installedHub(),
    phase: 0,
    pitchIndex: 0,
    loop: false,
    playing: false,
    covered: false,
  },
  get hubDetail() {
    return this.detail?.id === this.hub.system.owner
  },
  // Construction shown in the rotor detail; the bike keeps its own rotor.
  rotor: installedRotor() as Rotor,
  get rotorDetail() {
    return this.detail?.id === 'rotor'
  },
  chain: kitChain(build.groupset.id) as Chain,
  get chainDetail() {
    return this.detail?.id === 'chain'
  },
  get detailPreview() {
    if (this.detail?.id === 'rim-brake') return rimCaliper(this.wheel).file
    if (this.detail?.id === 'thru-axle') return quickReleaseFile()
    if (this.hubDetail && this.detail?.detail)
      return hubPreview(this.hub.system, this.detail.detail)
    if (this.rotorDetail && this.rotor.type !== 'freeza') return 'rotor-' + this.rotor.type
    if (this.chainDetail && this.chain.id !== 'm9100') return 'chain-' + this.chain.id
    return this.detail?.detail
  },
  get preview() {
    if (this.detailPreview) return this.detailPreview
    const split = this.amount > 0.45
    if (build.brake === 'rim') return 'rim/' + build.frameset.id + (split ? '-exploded' : '')
    return split ? 'exploded' : 'bike'
  },
  get hubOverview() {
    return !this.detail && this.selected?.id === 'hub'
  },
  get hubStyle() {
    return hubSystem(build.hub)?.shell ?? build.wheelset.id
  },
  // For ZR1, one physical pitch spans two pickup positions. For Shimano
  // the sampler follows the schematic mesh without claiming a factory count.
  get hubPitches() {
    if (this.hub.system.id === 'zr1') return 33
    return this.teeth
  },
  labels: true,
  // Labels on the whole bike name its six systems, or its main parts.
  partLabels: false,
  // The pedal detail scene can show a three-bolt road pedal or Speedplay.
  pedalSystem: 'three-bolt' as 'three-bolt' | 'speedplay',
  wheel: 'rear' as 'front' | 'rear',
  mounted: true,
  cog: undefined as number | undefined,
  get brakeView() {
    return !this.detail && brakeParts.includes(this.selected?.id ?? '')
  },
  get brakePreview() {
    return !this.detail && assembly(this.selected?.id).brake !== build.brake
  },
  get path() {
    return paths.get(this.selected?.id ?? '') ?? []
  },
  get category() {
    return this.path[0] as Part | undefined
  },
  get layer() {
    if (this.detail) return 'L3_explode'
    return this.category ? 'L2_' + this.category.id : 'L1_explode'
  },
}
export const reduced = matchMedia('(prefers-reduced-motion: reduce)')
// Selected on one wheel at a time; `state.wheel` says which.
const brakeParts = Object.values(calipers)
export const sidedParts = ['rim', ...brakeParts, 'hub']

// The GLBs require separate owners for each mechanism. Present one hub in
// the directory, with the parts of the mechanism being inspected underneath.
// Layers each construction has; one-piece rotors have no carrier or rivets.
export function rotorLayers(type: string) {
  const layers = ['rotor-track', 'rotor-fixings']
  if (type !== 'centerline' && type !== 'wave') layers.push('rotor-carrier', 'rotor-rivets')
  if (type === 'freeza') layers.push('rotor-core')
  return layers
}

export function visibleChildren(part: Part) {
  if (part.id === 'rotor') {
    const type = (state.rotorDetail ? state.rotor : installedRotor()).type
    return part.children?.filter((child) => rotorLayers(type).includes(child.id))
  }
  if (part.id === 'wheelset')
    return part.children?.filter((child) => child.id === 'hub' || !hubOwner(child.id))
  if (part.id === 'hub') {
    if (build.wheelset.track && !state.hubDetail) return undefined
    if (state.hubOverview && state.wheel === 'front') return undefined
    const hub = state.hubDetail ? state.hub.system : installedHub()
    return catalog.get(hub.owner)?.children
  }
  return part.children?.filter((child) => !(child.id in props))
}

export function partName(part: Part) {
  if (hubOwner(part.id)) return '花鼓'
  if (part.id === 'rd-cage' && ['red', 'force'].includes(build.groupset.id)) return '导轮架与液压阻尼器'
  if (part.id === 'thru-axle') {
    if (state.detail === part) return '快拆杆与后花鼓'
    if (build.frameset.axle === 'qr') return '前后快拆杆'
  }
  if (part.id === 'seatpost' && build.frameset.isp) return '一体式座管与顶部夹座'
  if (part.id === 'rim-tape') {
    if (build.tire === 'tubular') return '管胎粘接层'
    if (build.tire === 'clincher') return '轮圈衬带'
  }
  return part.name_zh
}
export type Change =
  'restore' | 'build' | 'select' | 'scrub' | 'mechanism' | 'variant' | 'labels' | 'hub-phase'
const listeners = new Set<(change: Change) => void>()
export function subscribe(listener: (change: Change) => void) {
  listeners.add(listener)
}
export function notify(change: Change) {
  listeners.forEach((listener) => listener(change))
}

let pendingRotor: Rotor | undefined
let pendingChain: Chain | undefined

export function chooseChain(chain: Chain) {
  if (state.chainDetail) {
    state.chain = chain
    notify('variant')
    return
  }
  pendingChain = chain
  select('chain', true)
}

export function chooseRotor(rotor: Rotor) {
  if (state.rotorDetail) {
    state.rotor = rotor
    // A part missing from the next construction returns to the whole rotor.
    if (state.selected && state.selected.id !== 'rotor' && !rotorLayers(rotor.type).includes(state.selected.id))
      state.selected = state.detail
    notify('variant')
    return
  }
  pendingRotor = rotor
  select('rotor', true)
}

export function select(
  id: string,
  enter = false,
  cog?: number,
  system?: HubSystem,
  wheel?: 'front' | 'rear',
) {
  // Back navigation from a mechanism also returns to the shared hub.
  if (!enter && hubOwner(id)) id = 'hub'
  const part = catalog.get(id)
  const path = paths.get(id) ?? []
  const next = path.find((p) => p.detail)
  const detail =
    enter || part?.level === 3 || (state.detail && next === state.detail && part !== next)
      ? next
      : undefined
  const previous = state.layer
  // Opening the rotor detail starts from the fitted rotor unless a
  // construction was picked in the comparison list.
  if (detail?.id === 'rotor' && detail !== state.detail) state.rotor = pendingRotor ?? installedRotor()
  if (detail?.id === 'chain' && detail !== state.detail)
    state.chain = pendingChain ?? kitChain(build.groupset.id)
  pendingRotor = pendingChain = undefined
  const preset = installedHub()
  const matching = detail?.id === preset.owner ? preset : hubOwner(detail?.id)
  const design = system ?? (detail !== state.detail ? matching : undefined)
  if (design) {
    state.hub.system = design
    state.teeth = design.id === 'enve' ? 60 : 36
    if (design.id === 'classic') state.teeth = 18
    state.hub.phase = 0
    state.hub.pitchIndex = 0
    state.hub.loop = false
    state.hub.covered = false
  }
  if (!detail && hubOwner(id)) {
    state.amount = 0
    state.wheel = 'rear'
    state.mounted = false
  }
  const hubTeeth = detail?.id === 'hub' && id === 'hub-ratchet-teeth'
  if (hubTeeth) {
    // Selecting a tooth during playback freezes its current contact position.
    if (state.clip !== 'mech_coast') {
      state.hub.phase = hubCrest
      state.hub.pitchIndex = 0
    }
    state.hub.covered = false
  }
  if (brakeParts.includes(id)) {
    // Keep the chosen end when opening or leaving the mechanism. In
    // particular the Foil rear caliper is a different construction.
    if (state.selected?.id !== id && state.detail?.id !== id) state.wheel = 'front'
    state.mounted = assembly(id).brake === build.brake
  }
  if (id === 'rim' && state.selected?.id !== 'rim' && state.detail !== next) state.wheel = 'rear'
  // A part clicked on the bike opens on the wheel it was picked from.
  if (wheel && !detail && sidedParts.includes(id)) state.wheel = wheel
  state.hub.playing = false
  state.cog = cog
  state.selected = part
  state.detail = detail
  state.clip = hubTeeth ? 'mech_coast' : ''
  state.reveal = 0
  if (hubTeeth) state.amount = 0
  else if (design || previous !== state.layer || !part) {
    state.amount = 0
    if (detail) state.reveal = 0.83
  }
  notify('select')
}
