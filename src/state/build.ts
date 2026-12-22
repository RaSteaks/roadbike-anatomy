import options from '../../content/builds.json'
import { hubSystem, wheelHub } from './hubs'
import { rimBrake } from './rim'
import type { HubSystem } from './hubs'
import { readPreference, savePreference } from './storage'

export { options }

// Derive the brand from the fitted frame so reloads and failed downloads
// restore both selectors together, with no second saved preference.
export const frameBrands = [...new Set(options.frameset.map((frame) => frame.brand))]
  .sort((a, b) => a.localeCompare(b, 'en'))
  .map((brand) => ({
    brand,
    models: options.frameset.filter((frame) => frame.brand === brand),
  }))
export const depths = [21, 24, 27, 28, 30, 32, 33, 35, 36, 40, 45, 48, 50, 51, 55, 58, 60, 62, 65, 80]
const minTireByRim = new Map([
  [15, 23],
  [17, 23],
  [18, 23],
  [19, 23],
  [20, 23],
  [21, 25],
  [23, 28],
  [25, 30],
])
export const widths = [...minTireByRim.keys()]
export const diameters = [622, 584]
export const tireWidths = [23, 25, 28, 30, 32]
export const meters = { spider: '盘爪式', crank: '曲柄贴片式', pedal: '脚踏式' }
export const brakes = { disc: '液压碟刹', 'cable-disc': '线拉碟刹', rim: '拉线圈刹' }
export const calipers = { disc: 'caliper', 'cable-disc': 'cable-caliper', rim: 'rim-brake' }
export const brakeLines = { disc: 'hose', 'cable-disc': 'disc-cable', rim: 'brake-cable' }
export const beds = { hooked: '有钩轮圈', hookless: '无钩轮圈', tubular: '管胎专用圈' }
export const tires = { tubeless: '真空胎', clincher: '开口胎（配内胎）', tubular: '管胎' }
export const nipples = {
  external: '外置辐条帽',
  internal: '内藏辐条帽',
  bonded: '无辐条帽（粘接）',
  molded: '一体成型（五辐）',
}

export type Rotor = (typeof options.rotor)[number]
// The "跟随套件" choice shows a teaching example from the kit's brand,
// not the rotor each groupset ships with.
const brandRotors: Record<string, string> = {
  Shimano: 'rotor-freeza',
  SRAM: 'rotor-paceline',
  Campagnolo: 'rotor-campagnolo',
}

export function rotorOption(id?: string | null) {
  return options.rotor.find((item) => item.id === id)
}

interface WheelSetup {
  bed: keyof typeof beds
  tire: keyof typeof tires
  nipple: keyof typeof nipples
  tireWidth: number
}

export function presetTires(wheel: (typeof options.wheelset)[number]): WheelSetup {
  const nipple = wheel.internalNipples ? 'internal' : 'external'
  return {
    bed: wheel.hookless ? 'hookless' : 'hooked',
    tire: wheel.clincherOnly ? 'clincher' : 'tubeless',
    tireWidth: 28,
    nipple: wheel.monocoque ? 'molded' : nipple,
  }
}

export const defaults = {
  frameset: options.frameset[0],
  lettering: true,
  // Specialized frames with an S-Works version print either wordmark.
  wordmark: 'brand' as 'brand' | 'sworks',
  meter: 'crank' as keyof typeof meters,
  ...presetTires(options.wheelset[0]),
  groupset: options.groupset[0],
  cockpit: options.cockpit[0],
  wheelset: options.wheelset[0],
  hub: 'auto' as 'auto' | HubSystem['id'],
  rotor: 'auto' as string,
  brake: 'disc' as keyof typeof brakes,
  diameter: diameters[0],
  front: options.wheelset[0].front,
  rear: options.wheelset[0].rear,
  width: options.wheelset[0].width,
}

export type Build = typeof defaults
const storage = 'roadbike.build.v1'
const saved = new URLSearchParams(readPreference(storage) ?? '')
const wheels = options.wheelset.find((x) => x.id === saved.get('wheelset')) ?? defaults.wheelset

function readChoice<T extends object>(list: T, value: string | null, fallback: keyof T) {
  return value && Object.hasOwn(list, value) ? (value as keyof T) : fallback
}

const preset = presetTires(wheels)
// Persist identifiers only. Unknown selections from an older catalogue fall back
// independently so that one retired model does not reset the entire bicycle.
export let build: Build = compatible({
  meter: readChoice(meters, saved.get('meter'), defaults.meter),
  bed: readChoice(beds, saved.get('bed'), preset.bed),
  tire: readChoice(tires, saved.get('tire'), preset.tire),
  nipple: readChoice(nipples, saved.get('nipple'), preset.nipple),
  tireWidth: tireWidths.find((x) => x === Number(saved.get('tireWidth'))) ?? preset.tireWidth,
  lettering: saved.get('lettering') !== 'false',
  wordmark: saved.get('wordmark') === 'sworks' ? 'sworks' : 'brand',
  frameset: options.frameset.find((x) => x.id === saved.get('frameset')) ?? defaults.frameset,
  groupset: options.groupset.find((x) => x.id === saved.get('groupset')) ?? defaults.groupset,
  cockpit: options.cockpit.find((x) => x.id === saved.get('cockpit')) ?? defaults.cockpit,
  wheelset: wheels,
  hub: hubSystem(saved.get('hub') ?? '')?.id ?? 'auto',
  rotor: rotorOption(saved.get('rotor'))?.id ?? 'auto',
  brake: readChoice(brakes, saved.get('brake'), defaults.brake),
  diameter: diameters.find((x) => x === Number(saved.get('diameter'))) ?? defaults.diameter,
  front: depths.find((x) => x === Number(saved.get('front'))) ?? wheels.front,
  rear: depths.find((x) => x === Number(saved.get('rear'))) ?? wheels.rear,
  width: widths.find((x) => x === Number(saved.get('width'))) ?? wheels.width,
})

// The under-BB example is the BR-RS811-R with its in-line cable release.
// Only the two Shimano cable lever kits are modelled with that rear unit.
export function fitsFrame(frame: Build['frameset'], group: Build['groupset']) {
  if (frame.brakes.includes('disc')) return true
  return Boolean(group.rim) && (frame.rimMount !== 'under' || group.brand === 'Shimano')
}

export function canFitRimBrake(next: Build) {
  return next.frameset.brakes.includes('rim') && Boolean(next.groupset.rim) && fitsFrame(next.frameset, next.groupset)
}

// The cable option pairs a short-pull road lever with a third-party
// mechanical disc caliper. The shift mechanism is independent of this choice.
export function canFitCableDisc(next: Build) {
  return next.frameset.brakes.includes('disc') && Boolean(next.groupset.rim)
}

export function brakeLever() {
  return build.brake === 'disc' ? build.groupset.disc : build.groupset.rim!
}

export function rimCaliper(side: 'front' | 'rear') {
  const mount = build.frameset.rimMount
  if (side === 'rear' && mount === 'under')
    return { ...rimBrake('under'), seat: '五通下方双柱' }
  const direct = mount === 'direct' || mount === 'under'
  const id = mount ? (direct ? 'direct-' : 'center-') + build.groupset.id : 'center-dura-ace'
  const reference = rimBrake(id)
  const suffix = direct && reference.brand === 'Shimano' ? (side === 'front' ? '-F' : '-RS') : ''
  const front = direct ? '前叉双柱' : '叉冠中心孔'
  const rear = direct ? '后上叉双柱' : '后刹车桥中心孔'
  return {
    ...reference,
    name: reference.brand === 'Shimano' ? reference.name + suffix : reference.label,
    seat: side === 'front' ? front : rear,
  }
}

export function wheelChoices(next: Build) {
  // The 130 mm Shimano and OXiC examples carry HG. The two G3 sets
  // also have a Campagnolo driver. Never put a bare disc rim under pads.
  if (next.brake !== 'rim') return options.wheelset.filter((wheel) => !wheel.track)
  return options.wheelset.filter((wheel) => wheel.track && (next.groupset.driver === 'HG' || wheel.g3))
}

export function wheelWidths(wheel: Build['wheelset']) {
  if (!wheel.track || !wheel.outer) return widths.filter((width) => width >= 19)
  const walls = wheel.outer - wheel.width
  return widths.filter((width) => width + walls >= 20.8 && width + walls <= 28 && width <= 21)
}

export function quickReleaseFile(wheel = build.wheelset) {
  if (!wheel.track || wheel.id === 'rs500') return 'quick-release'
  return 'quick-release-' + wheel.id
}

function fitWheels(next: Build, wheel: Build['wheelset']) {
  next.wheelset = wheel
  Object.assign(next, presetTires(wheel))
  next.hub = 'auto'
  next.front = wheel.front
  next.rear = wheel.rear
  next.width = wheel.width
  next.diameter = 622
}

// Keep the last control the rider chose. These are conservative teaching
// combinations, not a tyre manufacturer's compatibility or pressure table.
function compatible(next: Build, field?: string) {
  // A rim-only frame owns the brake choice, including on reload. Retain a
  // compatible lever, otherwise use a rim-capable series from the same brand.
  if (!next.frameset.brakes.includes('disc')) {
    next.brake = 'rim'
    if (!fitsFrame(next.frameset, next.groupset)) {
      next.groupset = options.groupset.find((g) => g.brand === next.groupset.brand && fitsFrame(next.frameset, g))
        ?? defaults.groupset
    }
  } else if (
    (next.brake === 'rim' && !canFitRimBrake(next)) ||
    (next.brake === 'cable-disc' && !canFitCableDisc(next))
  ) {
    next.brake = 'disc'
  }
  const wheels = wheelChoices(next)
  if (!wheels.includes(next.wheelset)) {
    // Older saved rim builds referred to a disc wheel with an added strip.
    // Keep the tyre size when substituting a wheel with a real braking land.
    const tireWidth = next.tireWidth
    fitWheels(next, wheels.find((w) => w.id === next.frameset.wheelset) ?? wheels[0])
    next.tireWidth = tireWidth
  }
  const allowedWidths = wheelWidths(next.wheelset)
  if (!allowedWidths.includes(next.width)) next.width = next.wheelset.width
  if (next.brake === 'rim') {
    next.diameter = 622
    next.tireWidth = Math.min(next.tireWidth, 30)
    next.hub = 'auto'
    next.nipple = 'external'
    next.bed = 'hooked'
    if (next.tire === 'tubular' || next.wheelset.clincherOnly) next.tire = 'clincher'
  } else {
    if (next.front < 28) next.front = next.wheelset.front
    if (next.rear < 28) next.rear = next.wheelset.rear
  }
  if (next.wheelset.monocoque || next.nipple === 'molded')
    next.nipple = presetTires(next.wheelset).nipple
  if (field === 'bed') {
    if (next.bed === 'tubular') next.tire = 'tubular'
    else if (next.bed === 'hookless' || next.tire === 'tubular') next.tire = 'tubeless'
  }
  if (next.tire === 'tubular') {
    next.bed = 'tubular'
    return next
  }
  if (next.tire === 'clincher' || next.bed === 'tubular') next.bed = 'hooked'
  if (field === 'tireWidth' && next.tireWidth === 23) next.bed = 'hooked'
  if (field === 'tireWidth') {
    const compatibleWidths = allowedWidths.filter((w) => minTireByRim.get(w)! <= next.tireWidth)
    next.width = Math.min(next.width, compatibleWidths.at(-1)!)
  }
  const minTire = minTireByRim.get(next.width)!
  next.tireWidth = Math.max(next.tireWidth, minTire, next.bed === 'hookless' ? 25 : 23)
  return next
}

export function installedHub() {
  return hubSystem(build.hub) ?? wheelHub(build.wheelset)
}

export function kitRotor(next: Build = build) {
  return rotorOption(brandRotors[next.groupset.brand]) ?? options.rotor[0]
}

export function installedRotor(next: Build = build): Rotor {
  return rotorOption(next.rotor) ?? kitRotor(next)
}

export function comparisonHub() {
  if (build.wheelset.hubName) return build.wheelset.hubName
  if (build.hub !== 'auto' || !build.wheelset.shell) return
  return 'Black Inc ' + build.wheelset.shell
}

// Only what is shown. A fallback after a failed download uses this alone,
// leaving the saved choice to be tried again on the next visit.
export function setBuild(next: Build) {
  build = next
}

export function saveBuild(next: Build) {
  setBuild(next)
  const data = new URLSearchParams()
  for (const [key, value] of Object.entries(next))
    data.set(key, typeof value === 'object' ? value.id : String(value))
  savePreference(storage, data.toString())
}

export function choose(field: string, value: string): Build {
  const next = { ...build }
  if (field === 'reset') return defaults
  if (field === 'lettering') next.lettering = !build.lettering
  if (field === 'wordmark') next.wordmark = value === 'sworks' ? 'sworks' : 'brand'
  if (field === 'brand') {
    const choices = options.groupset.filter((x) => x.brand === value && fitsFrame(next.frameset, x))
    next.groupset =
      choices.find((x) => x.shift === build.groupset.shift) ?? choices[0] ?? build.groupset
  }
  if (field === 'meter') next.meter = readChoice(meters, value, build.meter)
  if (field === 'bed') next.bed = readChoice(beds, value, build.bed)
  if (field === 'tire') next.tire = readChoice(tires, value, build.tire)
  if (field === 'nipple') next.nipple = readChoice(nipples, value, build.nipple)
  if (field === 'tireWidth' && tireWidths.includes(Number(value))) next.tireWidth = Number(value)
  if (field === 'groupset')
    next.groupset = options.groupset.find((x) => x.id === value) ?? build.groupset
  if (field === 'frameBrand') {
    const models = frameBrands.find((item) => item.brand === value)?.models
    // Keep the rider's brake when the brand offers both disc and rim frames.
    const mount = build.brake === 'rim' ? 'rim' : 'disc'
    next.frameset = models?.find((frame) => frame.brakes.includes(mount)) ?? models?.[0] ?? build.frameset
  }
  if (field === 'frameset')
    next.frameset = options.frameset.find((x) => x.id === value) ?? build.frameset
  if (field === 'rimBuild') {
    const frame = options.frameset.find((item) => item.id === value && item.rimMount)
    if (!frame) return build
    next.frameset = frame
    field = 'pairing'
  }
  if (field === 'cockpit' || field === 'barModel')
    next.cockpit = options.cockpit.find((x) => x.id === value) ?? build.cockpit
  if (field === 'hub') next.hub = hubSystem(value)?.id ?? 'auto'
  if (field === 'rotor') next.rotor = rotorOption(value)?.id ?? 'auto'
  // A reference pairing is explicit. A frame-only change preserves compatible
  // parts, while the rim examples can also load a complete reference kit.
  if (field === 'pairing') {
    next.cockpit = options.cockpit.find((x) => x.id === next.frameset.cockpit) ?? build.cockpit
    next.groupset = options.groupset.find((x) => x.id === next.frameset.rimKit) ?? build.groupset
  }
  if (field === 'wheelset' || field === 'pairing') {
    const id = field === 'pairing' ? next.frameset.wheelset : value
    const preset = options.wheelset.find((x) => x.id === id) ?? build.wheelset
    fitWheels(next, preset)
  }
  if (field === 'brake') next.brake = readChoice(brakes, value, build.brake)
  if (field === 'front' || field === 'rear' || field === 'diameter' || field === 'width') {
    const valid = { front: depths, rear: depths, width: widths, diameter: diameters }
    if (valid[field].includes(Number(value))) next[field] = Number(value)
  }
  return compatible(next, field)
}

// Opening an unmounted alternative from the anatomy tree gives a temporary
// comparison. Returning to the overview always restores the rider's build.
export function assembly(part?: string) {
  let brake = build.brake
  let cockpit = build.cockpit.type
  let shift = build.groupset.shift
  if (part) {
    if (['caliper', 'hose', 'shifter-master'].includes(part) || (part.startsWith('rotor') && brake === 'rim'))
      brake = 'disc'
    if (part === 'cable-caliper' || part === 'disc-cable') brake = 'cable-disc'
    if (part === 'rim-brake' || part === 'brake-cable' || (part === 'shifter-cable' && brake === 'disc'))
      brake = 'rim'
    if (part === 'integrated-cockpit') cockpit = 'integrated'
    if (part === 'stem' || part === 'handlebar') cockpit = 'split'
    if (part === 'shift-cable') shift = 'mechanical'
    if (part === 'di2-axs') shift = 'electronic'
  }
  const mount = brake === 'rim' ? 'rim' : 'disc'
  const actuation = brake === 'disc' ? 'hydraulic' : 'cable'
  return { brake, mount, actuation, shift, cockpit }
}

// Whether this kind of part is fitted to the bike (a hose on a hydraulic
// build, a stem on a split cockpit) rather than kept for comparison.
export function onBike(part: string) {
  const reference = assembly(part)
  return (
    reference.brake === build.brake &&
    reference.cockpit === build.cockpit.type &&
    reference.shift === build.groupset.shift
  )
}
