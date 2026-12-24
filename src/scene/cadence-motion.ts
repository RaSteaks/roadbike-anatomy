import type { Gear, Reading, Target, Transmission } from '../state/cadence'

// Millimetres in the exported drive-side view. X points forward, Y up,
// Z towards the rider's right. Only the scene root converts mm to metres.
export const pitch = 12.7
export const turn = Math.PI * 2
export const bottomBracket = { x: Math.sqrt(410 ** 2 - 70 ** 2), y: -70 }
export const pitchRadius = (teeth: number) => pitch / (2 * Math.sin(Math.PI / teeth))

interface Point {
  x: number
  y: number
  z: number
}

interface Wheel extends Point {
  teeth: number
  radius: number
  sign: number
}

interface Chainline extends Gear {
  frontZ: number
  rearZ: number
  guideZ: number
  forkZ: number
}

interface Span {
  wheel: Wheel
  start: number
  rate: number
  offset: number
  wrap: number
  from: Point
  to: Point
  run: number
}

interface ChainPath {
  spans: Span[]
  angle: number
  length: number
}

const tucked = (-165 * Math.PI) / 180
const extended = (-25 * Math.PI) / 180

// The chain passes the chainring, tension wheel, guide wheel and sprocket
// in that order. Only the guide bends it in the opposite direction.
function trace(line: Chainline, pulleys: readonly number[], cage: number, angle: number): ChainPath {
  const radius = pitchRadius(line.rear)
  const upper = pitchRadius(pulleys[0])
  const gap = radius + upper + 14
  const y = -Math.sqrt(gap * gap - 30 ** 2)
  const wheels: Wheel[] = [
    { ...bottomBracket, z: line.frontZ, teeth: line.front, radius: pitchRadius(line.front), sign: -1 },
    {
      x: 30 + cage * Math.cos(angle), y: y + cage * Math.sin(angle), z: line.guideZ,
      teeth: pulleys[1], radius: pitchRadius(pulleys[1]), sign: -1,
    },
    { x: 30, y, z: line.guideZ, teeth: pulleys[0], radius: upper, sign: 1 },
    { x: 0, y: 0, z: line.rearZ, teeth: line.rear, radius, sign: -1 },
  ]
  const normals = wheels.map((a, i) => {
    const b = wheels[(i + 1) % 4]
    const dx = b.x - a.x
    const dy = b.y - a.y
    return Math.atan2(dy, dx) + Math.acos((b.sign * b.radius - a.sign * a.radius) / Math.hypot(dx, dy))
  })
  const tangent = (wheel: Wheel, normal: number) => ({
    x: wheel.x - wheel.sign * wheel.radius * Math.cos(normal),
    y: wheel.y - wheel.sign * wheel.radius * Math.sin(normal),
    z: wheel.z,
  })
  let length = 0
  const spans = wheels.map((wheel, i) => {
    const offset = length
    const previous = normals[(i + 3) % 4]
    const start = previous + (wheel.sign > 0 ? Math.PI : 0)
    const rate = (wheel.sign * turn) / wheel.teeth
    // Roller pitch is a chord on a wheel. Measuring the arc in mm instead
    // makes a small pulley drift by several teeth after repeated revolutions.
    const sweep = ((wheel.sign * (normals[i] - previous)) % turn + turn) % turn
    const wrap = sweep / Math.abs(rate)
    const from = tangent(wheel, normals[i])
    const to = tangent(wheels[(i + 1) % 4], normals[i])
    const run = Math.hypot(to.x - from.x, to.y - from.y, to.z - from.z) / pitch
    length += wrap + run
    return { wheel, start, rate, offset, wrap, from, to, run }
  })
  return { spans, angle, length }
}

export function transmissionLayout(kit: Transmission) {
  // Keep the calculator available even when a custom wheel would cross
  // the spindle or the fixed hub of this illustrative 3D assembly.
  if (kit.rings.some((n) => n < 20 || n > 66) || kit.cogs.some((n) => n < 9 || n > 52)) return
  const spacing = kit.cogs.length === 11 ? 3.55 : 3.45
  const [base, step] = { XDR: [27.2, 3.62], N3W: [27.5, 3.48] }[kit.driver] ?? [28.5, spacing]
  const rings = kit.rings.map((teeth, i) => ({ teeth, z: kit.rings.length === 1 ? 46 : 50 - i * 8 }))
  // Set the mounting height once from the big ring. The upper chain
  // tangent changes with both gears and is not a frame attachment point.
  const frontMount = rings.length === 2 ? {
    x: bottomBracket.x - 34,
    y: bottomBracket.y + pitchRadius(rings[0].teeth) + 30,
    z: (rings[0].z + rings[1].z) / 2,
  } : undefined
  const cogs = kit.cogs.map((teeth, i) => ({ teeth, z: base + i * step }))
  const lines = rings.flatMap((ring) =>
    cogs.map((cog) => ({
      front: ring.teeth, rear: cog.teeth, frontZ: ring.z, rearZ: cog.z, guideZ: cog.z, forkZ: ring.z,
    })),
  )
  // One even number of links must work for the whole transmission. The
  // longer teaching cage also accommodates wide custom cassettes.
  for (const cage of [106, 125, 145]) {
    const min = Math.max(...lines.map((line) => trace(line, kit.pulleys, cage, extended).length))
    const max = Math.min(...lines.map((line) => trace(line, kit.pulleys, cage, tucked).length))
    const count = 2 * Math.round((min + max) / 4)
    if (!(min <= count && count <= max)) continue

    function solve(line: Chainline) {
      let a = tucked
      let b = extended
      // Increasing the cage angle shortens the return strand.
      for (let i = 0; i < 20; i++) {
        const path = trace(line, kit.pulleys, cage, (a + b) / 2)
        if (path.length > count) a = path.angle
        else b = path.angle
      }
      return trace(line, kit.pulleys, cage, (a + b) / 2)
    }
    const gears = lines.map((line) => ({ line, path: solve(line) }))
    if (gears.some(({ path }) => !(Math.abs(path.length - count) < 0.0001))) continue
    return {
      rings, cogs, frontMount, cage, count, solve,
      gear: (gear: Gear) => gears.find(({ line }) => line.front === gear.front && line.rear === gear.rear)!,
    }
  }
}

export type TransmissionLayout = NonNullable<ReturnType<typeof transmissionLayout>>

function interpolateLine(a: Chainline, b: Chainline, mix: number): Chainline {
  // The guide initiates the lateral motion. Limit its lead even on a
  // multi-sprocket jump and meet the selected plane exactly at engagement.
  const lead = mix * (1 - mix)
  const offset = Math.max(-6, Math.min(6, (b.guideZ - a.guideZ) * .6))
  return {
    front: a.front + (b.front - a.front) * mix,
    rear: a.rear + (b.rear - a.rear) * mix,
    frontZ: a.frontZ + (b.frontZ - a.frontZ) * mix,
    rearZ: a.rearZ + (b.rearZ - a.rearZ) * mix,
    guideZ: a.guideZ + (b.guideZ - a.guideZ) * mix + offset * lead,
    forkZ: a.forkZ + (b.forkZ - a.forkZ) * (mix + .45 * lead),
  }
}

// Reuse the same pin coordinates at every frame, including shifts. The
// lateral chainline changes only on the straight portions between wheels.
function positionPins(path: ChainPath, advance: number, pins: Point[]) {
  const offset = advance % pins.length
  for (let i = 0; i < pins.length; i++) {
    const distance = (offset + i) % pins.length
    let index = 3
    while (index > 0 && distance < path.spans[index].offset) index--
    const s = path.spans[index]
    const local = distance - s.offset
    const p = pins[i]
    if (local < s.wrap) {
      const angle = s.start + s.rate * local
      p.x = s.wheel.x + s.wheel.radius * Math.cos(angle)
      p.y = s.wheel.y + s.wheel.radius * Math.sin(angle)
      p.z = s.wheel.z
    } else {
      const t = (local - s.wrap) / s.run
      p.x = s.from.x + (s.to.x - s.from.x) * t
      p.y = s.from.y + (s.to.y - s.from.y) * t
      p.z = s.from.z + (s.to.z - s.from.z) * t
    }
  }
}

// One clock drives the mechanical view and the fallback. Turns are accumulated
// rather than recomputed from elapsed time when the target or gear changes.
export class CadenceMotion {
  readonly kit: Transmission
  readonly mm: number
  reading: Reading
  readonly layout
  readonly pins: Point[]
  path?: ChainPath
  crank = 0
  wheel = 0
  travel = 0
  private line?: Chainline
  private shift?: { from: Chainline; elapsed: number; duration: number; lock: Target['mode'] }

  constructor(kit: Transmission, mm: number, reading: Reading) {
    this.kit = kit
    this.mm = mm
    this.reading = reading
    // A wheel smaller than the crank's reach below its axle would draw the
    // pedal through the ground. Keep this input available in the sketch.
    this.layout = mm / turn > 172.5 - bottomBracket.y ? transmissionLayout(kit) : undefined
    this.pins = Array.from({ length: this.layout?.count ?? 0 }, () => ({ x: 0, y: 0, z: 0 }))
    this.settle()
  }

  select(reading: Reading, lock?: Target['mode']) {
    const from = this.line
    this.reading = reading
    if (lock && from && reading.rpm && (reading.front !== from.front || reading.rear !== from.rear)) {
      this.shift = { from, lock, elapsed: 0, duration: from.front === reading.front ? 0.18 : 0.28 }
    } else {
      this.settle()
    }
  }

  settle() {
    this.shift = undefined
    if (!this.layout) return
    const gear = this.layout.gear(this.reading)
    this.line = gear.line
    this.path = gear.path
    positionPins(this.path, this.travel, this.pins)
  }

  get shifting() {
    return this.shift !== undefined
  }

  get forkOffset() {
    const mount = this.layout?.frontMount
    return mount && this.line ? this.line.forkZ - mount.z : 0
  }

  // A single-turn demonstration must stop at exactly one revolution even
  // if the last frame straddles its end. Time is already scaled for slow motion.
  advance(seconds: number, remaining = Infinity) {
    const rpm = this.reading.rpm
    let movingTurns = 0
    if (this.shift && this.layout && this.line) {
      const shift = this.shift
      const slice = Math.min(seconds, shift.duration - shift.elapsed)
      shift.elapsed += slice
      seconds -= slice
      const t = shift.elapsed / shift.duration
      const target = this.layout.gear(this.reading)
      const line = interpolateLine(shift.from, target.line, t * t * (3 - 2 * t))
      // Integrate through the changing pitch circles, holding the chosen
      // axle speed constant. The readout already shows the destination gear.
      const front = (this.line.front + line.front) / 2
      const rear = (this.line.rear + line.rear) / 2
      const links = (slice * rpm / 60) * (shift.lock === 'rpm' ? front : this.reading.ratio * rear)
      movingTurns = links / front
      this.wheel += links / rear
      this.travel += links
      this.line = line
      this.path = t < 1 ? this.layout.solve(line) : target.path
      if (t >= 1) this.shift = undefined
    }
    const turns = Math.min(remaining, seconds * rpm / 60)
    this.crank += turns + movingTurns
    this.wheel += turns * this.reading.ratio
    this.travel += turns * this.reading.front
    if (this.path) positionPins(this.path, this.travel, this.pins)
    return turns + movingTurns
  }

  // The nearest pin in the wrap lies in a tooth valley. Only the fractional
  // revolution matters, so a long session cannot amplify angle error.
  phase(span: Span) {
    return span.start + (((this.travel - span.offset) * span.rate) % turn)
  }
}
