export interface Transmission {
  rings: readonly number[]
  cogs: readonly number[]
  pulleys: readonly number[]
  driver: string
}

export interface Gear {
  front: number
  rear: number
}

export interface Target {
  mode: 'rpm' | 'speed'
  value: number
}

export interface Reading extends Gear {
  ratio: number
  distance: number
  rpm: number
  speed: number
}

export function measure(gear: Gear, mm: number, target: Target): Reading {
  const ratio = gear.front / gear.rear
  const distance = (ratio * mm) / 1000
  const rpm = target.mode === 'rpm' ? target.value : target.value / (distance * 0.06)
  const speed = target.mode === 'speed' ? target.value : rpm * distance * 0.06
  return { ...gear, ratio, distance, rpm, speed }
}

export function gearTable(kit: Transmission, mm: number, target: Target) {
  return kit.rings.map((front) => kit.cogs.map((rear) => measure({ front, rear }, mm, target)))
}

// The atlas uses the nominal tyre width as the height above the bead seat.
// A rider's measured rollout can replace this estimate independently of the kit.
export function estimateCircumference(wheel: { diameter: number; tireWidth: number }) {
  return Math.round(Math.PI * (wheel.diameter + 2 * wheel.tireWidth))
}

export function nearestGear(kit: Transmission, gear: Gear): Gear {
  // Lists are largest first, so ties keep the larger tooth count.
  const nearest = (sizes: readonly number[], wanted: number) =>
    sizes.reduce((a, b) => (Math.abs(b - wanted) < Math.abs(a - wanted) ? b : a))
  return { front: nearest(kit.rings, gear.front), rear: nearest(kit.cogs, gear.rear) }
}

// When changing chainrings the closest tooth count is seldom the closest
// ratio. Compare actual gears, including overlapping ratios in the matrix.
export function similarGear(kit: Transmission, current: Reading) {
  const front = kit.rings.find((teeth) => teeth !== current.front)
  if (front === undefined) return
  const gap = (rear: number) => Math.abs(front / rear - current.ratio)
  const rear = kit.cogs.reduce((a, b) => gap(b) < gap(a) ? b : a)
  return { front, rear }
}

export function crossChain(kit: Transmission, gear: Gear) {
  return (
    kit.rings.length === 2 &&
    kit.cogs.length > 1 &&
    ((gear.front === kit.rings[0] && gear.rear === kit.cogs[0]) ||
      (gear.front === kit.rings[1] && gear.rear === kit.cogs.at(-1)))
  )
}

export function parseTeeth(text: string, group: 'rings' | 'cogs') {
  const pieces = text.trim().split(/\s*[,，、/／]\s*|\s+/)
  const front = group === 'rings'
  const label = front ? '牙盘' : '飞轮'
  if (!pieces.every((piece) => /^\d{1,2}$/.test(piece) && Number(piece) > 0))
    return `${label}请逐片填写 1–99 的整数齿数，用逗号或斜线分隔。`
  const counts = pieces.map(Number)
  if (counts.length > (front ? 2 : 13)) return front ? '牙盘支持 1–2 片。' : '飞轮支持 1–13 片。'
  if (new Set(counts).size !== counts.length) return `${label}齿数有重复，请逐片核对。`
  return counts.sort((a, b) => b - a)
}
