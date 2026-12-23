import type { Gear } from '../state/cadence'
import type { CadenceMotion } from './cadence-motion'
import { bottomBracket, pitchRadius, turn } from './cadence-motion'

// A side elevation uses the same moving pins as the GLB. Custom combinations
// beyond the cage's reach get a labelled two-wheel schematic instead.
export function cadenceSketch(canvas: HTMLCanvasElement, select: (gear: Gear) => void) {
  const ctx = canvas.getContext('2d')!
  let active: CadenceMotion
  let scale = 1
  let ox = 0
  let oy = 0
  let ink = ''
  let accent = ''
  let stage = ''
  const x = bottomBracket.x
  const y = bottomBracket.y
  function radius(teeth: number) {
    return active.layout ? pitchRadius(teeth) : 17 + Math.sqrt(teeth) * 10
  }
  function circle(a: number, b: number, r: number, color: string, width: number) {
    ctx.strokeStyle = color
    ctx.lineWidth = width
    ctx.beginPath()
    ctx.arc(a, b, r, 0, turn)
    ctx.stroke()
  }
  function line(ax: number, ay: number, bx: number, by: number, color: string, width: number) {
    ctx.strokeStyle = color
    ctx.lineWidth = width
    ctx.beginPath()
    ctx.moveTo(ax, ay)
    ctx.lineTo(bx, by)
    ctx.stroke()
  }
  function gear(a: number, b: number, teeth: number, angle: number) {
    const r = radius(teeth)
    ctx.save()
    ctx.translate(a, b)
    ctx.rotate(angle)
    circle(0, 0, r - 4, ink, 5)
    circle(0, 0, r - 8, accent, 3)
    for (let i = 0; i < 5; i++) {
      const t = i * turn / 5
      line(0, 0, Math.cos(t) * (r - 7), Math.sin(t) * (r - 7), ink, 4)
    }
    for (let i = 0; i < teeth; i++) {
      const t = (i + .5) * turn / teeth
      const u = Math.cos(t)
      const v = Math.sin(t)
      line(u * (r - 3), v * (r - 3), u * (r + 2), v * (r + 2), ink, 3)
    }
    ctx.restore()
  }

  function draw(drive: CadenceMotion) {
    if (canvas.hidden) return
    const w = canvas.clientWidth
    const h = canvas.clientHeight
    if (!w || !h) return
    const dpr = Math.min(devicePixelRatio, 2)
    const width = Math.round(w * dpr)
    const height = Math.round(h * dpr)
    if (canvas.width !== width || canvas.height !== height) {
      canvas.width = width
      canvas.height = height
    }
    if (active !== drive || !ink) {
      active = drive
      const style = getComputedStyle(canvas)
      ink = style.getPropertyValue('--text')
      accent = style.getPropertyValue('--accent')
      stage = style.getPropertyValue('--stage')
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    ctx.clearRect(0, 0, w, h)
    scale = Math.min((w - 16) / 724, (h - 22) / 434)
    ox = w / 2 - 235 * scale
    oy = h / 2 - 75 * scale
    ctx.translate(ox, oy)
    ctx.scale(scale, -scale)
    ctx.lineCap = 'round'
    const m = drive.reading
    ctx.globalAlpha = .36
    for (const n of drive.kit.cogs) if (n !== m.rear) circle(0, 0, radius(n), ink, 1.4)
    for (const n of drive.kit.rings) if (n !== m.front) circle(x, y, radius(n), ink, 2)
    ctx.globalAlpha = 1
    const parts = drive.path?.spans
    gear(x, y, m.front, parts && !drive.shifting ? drive.phase(parts[0]) : -drive.crank * turn)
    gear(0, 0, m.rear, parts && !drive.shifting ? drive.phase(parts[3]) : -drive.wheel * turn)
    if (parts) {
      for (const s of [parts[1], parts[2]]) gear(s.wheel.x, s.wheel.y, s.wheel.teeth, drive.phase(s))
      const pins = drive.pins
      for (let i = 0; i < pins.length; i++) {
        const a = pins[i]
        const b = pins[(i + 1) % pins.length]
        line(a.x, a.y, b.x, b.y, i % 2 ? ink : accent, 6)
        circle(a.x, a.y, 1.2, stage, 1.6)
      }
      const a = parts[1].wheel
      const b = parts[2].wheel
      line(a.x, a.y, b.x, b.y, ink, 10)
    } else {
      const front = radius(m.front)
      const rear = radius(m.rear)
      const normal = Math.atan2(y, x) + Math.acos((rear - front) / Math.hypot(x, y))
      const other = 2 * Math.atan2(y, x) - normal
      ctx.lineWidth = 5
      ctx.strokeStyle = accent
      ctx.setLineDash([6, 5])
      ctx.lineDashOffset = -drive.travel * 11
      ctx.beginPath()
      ctx.arc(x, y, front, normal, other, true)
      ctx.arc(0, 0, rear, other, normal, true)
      ctx.closePath()
      ctx.stroke()
      ctx.setLineDash([])
    }
    const angle = -.89 - drive.crank * turn
    const a = x + 172.5 * Math.cos(angle)
    const b = y + 172.5 * Math.sin(angle)
    line(x, y, a, b, ink, 22)
    circle(a, b, 7, accent, 4)
    const hub = -drive.wheel * turn
    circle(0, 0, 8, ink, 7)
    circle(8 * Math.cos(hub), 8 * Math.sin(hub), 2.2, accent, 3)
  }

  canvas.onclick = (event) => {
    const a = (event.offsetX - ox) / scale
    const b = (oy - event.offsetY) / scale
    const front = a > x / 2
    const distance = front ? Math.hypot(a - x, b - y) : Math.hypot(a, b)
    const sizes = front ? active.kit.rings : active.kit.cogs
    if (distance > radius(sizes[0]) + 10) return
    const error = (n: number) => Math.abs(radius(n) - distance)
    const n = sizes.reduce((p, q) => error(p) < error(q) ? p : q)
    select(front ? { front: n, rear: active.reading.rear } : { front: active.reading.front, rear: n })
  }
  const redraw = () => {
    ink = ''
    if (active) draw(active)
  }
  const theme = new MutationObserver(redraw)
  theme.observe(document.documentElement, { attributeFilter: ['data-theme'] })
  const resize = new ResizeObserver(redraw)
  resize.observe(canvas)
  return {
    draw,
    dispose() {
      theme.disconnect()
      resize.disconnect()
    },
  }
}
