import { crossChain, gearTable, measure } from '../state/cadence'
import type { Gear, Reading, Target, Transmission } from '../state/cadence'

interface Experiment {
  kit: Transmission
  mm: number
  current: Reading
  previous?: Reading
  target: Target
  reference: number
}

export const gearName = (gear: Gear) => `${gear.front} × ${gear.rear}`
export const formatted = (value: number, places = 2) =>
  Math.abs(value) >= 10000 ? value.toExponential(1) : value.toFixed(places)

export function cadenceChart(host: HTMLElement, select: (gear: Gear) => void) {
  host.innerHTML = `<div class="lab-chart-head">
    <h2></h2><div class="lab-toggle" role="group" aria-label="挡位对照方式">
      <button aria-pressed="true">关系图</button><button aria-pressed="false">全挡矩阵</button>
    </div></div>
    <div class="lab-key"><div class="lab-legend"></div>
      <button class="lab-reference" hidden></button><span class="lab-inspect"></span>
    </div><div class="lab-data"></div>`
  const title = host.querySelector('h2')!
  const legend = host.querySelector<HTMLElement>('.lab-legend')!
  const inspect = host.querySelector<HTMLElement>('.lab-inspect')!
  const data = host.querySelector<HTMLElement>('.lab-data')!
  const [plot, table] = host.querySelectorAll<HTMLButtonElement>('.lab-toggle button')
  const reference = host.querySelector<HTMLButtonElement>('.lab-reference')!
  let experiment: Experiment
  let matrix = false
  let referenceSpeed = false
  let width = 0

  function preview(gear?: Gear) {
    const lock = target()
    const m = measure(gear ?? experiment.current, experiment.mm, lock)
    const variable = lock.mode === 'rpm' ? formatted(m.speed) + ' km/h' : formatted(m.rpm, 1) + ' rpm'
    inspect.textContent = `${gearName(m)}　齿比 ${formatted(m.ratio)}　${formatted(m.distance)} m/圈　${variable}`
  }

  function target(): Target {
    // A constant speed would give identical cells. The optional speed
    // comparison uses one cadence captured on entry, even after shifting.
    if (referenceSpeed) return { mode: 'rpm', value: experiment.reference }
    return experiment.target
  }

  function render() {
    width = data.clientWidth
    if (!width) return
    const speed = target().mode === 'rpm'
    const unit = speed ? 'km/h' : 'rpm'
    const prefix = referenceSpeed ? `参考 ${formatted(experiment.reference, 1)} rpm · ` : '各挡'
    title.textContent = prefix + (speed ? '理论车速（km/h）' : '所需踏频（rpm）')
    plot.setAttribute('aria-pressed', String(!matrix))
    table.setAttribute('aria-pressed', String(matrix))
    reference.hidden = !matrix || experiment.target.mode === 'rpm'
    reference.textContent = referenceSpeed ? '查看所需踏频' : '按参考踏频看车速'
    const kit = experiment.kit
    const current = experiment.current
    const old = experiment.previous
    legend.innerHTML = kit.rings.map((n) => `<span>${n}T</span>`).join('') + (old ? '<span class="previous">上一挡</span>' : '')
    preview()
    const rows = gearTable(kit, experiment.mm, target())
    const value = (r: Reading) => speed ? r.speed : r.rpm
    const label = (r: Reading) => formatted(value(r), speed ? 2 : 1)
    const focus = document.activeElement
    const restore = focus instanceof HTMLElement && data.contains(focus) ? focus.dataset.gear : undefined

    function button(r: Reading, position = '') {
      const now = r.front === current.front && r.rear === current.rear
      const was = r.front === old?.front && r.rear === old.rear
      const note = crossChain(kit, r) ? '，交叉链' : ''
      const description = `牙盘 ${r.front}T，飞轮 ${r.rear}T，齿比 ${formatted(r.ratio)}，${label(r)} ${unit}${note}`
      return `<button data-gear="${r.front}-${r.rear}" aria-label="${description}" aria-pressed="${now}"
        ${was ? 'class="previous"' : ''} ${position}>${matrix ? label(r) : ''}</button>`
    }

    if (matrix) {
      const flip = width < (kit.cogs.length + 1) * 58
      const columns = flip ? kit.rings : kit.cogs
      const headings = flip ? kit.cogs : kit.rings
      data.innerHTML = `<table aria-label="${title.textContent}"><thead><tr><th scope="col">${flip ? '飞轮' : '牙盘'}</th>
        ${columns.map((n) => `<th scope="col">${n}T</th>`).join('')}</tr></thead><tbody>
        ${headings.map((n, i) => `<tr><th scope="row">${n}T</th>${columns.map((_, j) =>
          `<td>${button(flip ? rows[j][i] : rows[i][j])}</td>`).join('')}</tr>`).join('')}
        </tbody></table>`
    } else {
      const max = Math.max(...rows.flat().map(value)) || 1
      const base = 10 ** Math.floor(Math.log10(max / 4))
      const step = ([1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10].find((n) => n * base >= max / 4) ?? 10) * base
      const ticks = [0, 1, 2, 3, 4].map((i) => Number((i * step).toPrecision(3)))
      const left = Math.max(...ticks.map((t) => String(t).length)) * 7 + 15
      const spacing = (width - left - 17) / Math.max(1, kit.cogs.length - 1)
      const x = (i: number) => kit.cogs.length === 1 ? width / 2 : left + spacing * i
      const y = (n: number) => 144 - (n / (step * 4)) * 128
      const active = kit.cogs.indexOf(current.rear)
      const stride = spacing < 28 ? 2 : 1
      // Cogs are discrete gears. Equal horizontal steps preserve the
      // jumps between neighbouring cogs even with uneven tooth counts.
      data.innerHTML = `<div class="lab-plot"><svg width="${width}" height="174" aria-hidden="true">
        ${ticks.map((n) => `<line x1="${left}" x2="${width - 17}" y1="${y(n)}" y2="${y(n)}"/>
          <text x="${left - 9}" y="${y(n) + 4}" text-anchor="end">${n}</text>`).join('')}
        <line class="lab-column" x1="${x(active)}" x2="${x(active)}" y1="12" y2="144"/>
        ${kit.cogs.map((n, i) => {
          if (i !== active && (i % stride || Math.abs(i - active) < stride)) return ''
          return `<text class="${i === active ? 'current' : ''}" x="${x(i)}" y="168" text-anchor="middle">${n}T</text>`
        }).join('')}
        ${rows.map((row) => `<polyline points="${row.map((r, i) => `${x(i)},${y(value(r))}`).join(' ')}"/>`).join('')}
        </svg>${rows.map((row) => `<div class="lab-series">${row.map((r, i) =>
          button(r, `style="left:${x(i)}px;top:${y(value(r))}px"`)).join('')}</div>`).join('')}</div>`
    }
    for (const button of data.querySelectorAll<HTMLButtonElement>('[data-gear]')) {
      const [front, rear] = button.dataset.gear!.split('-').map(Number)
      const gear = { front, rear }
      button.onfocus = button.onpointerenter = () => preview(gear)
      button.onblur = button.onpointerleave = () => preview()
      button.onclick = () => select(gear)
      if (restore === button.dataset.gear) button.focus({ preventScroll: true })
    }
  }

  plot.onclick = () => {
    matrix = false
    referenceSpeed = false
    render()
  }
  table.onclick = () => {
    matrix = true
    render()
  }
  reference.onclick = () => {
    referenceSpeed = !referenceSpeed
    render()
  }
  // Transposing the matrix changes its height. Redraw after the current
  // resize delivery, otherwise WebKit reports a ResizeObserver loop.
  let redraw = 0
  const observer = new ResizeObserver(() => {
    if (width === data.clientWidth || redraw) return
    redraw = requestAnimationFrame(() => {
      redraw = 0
      if (width !== data.clientWidth) render()
    })
  })
  observer.observe(data)
  return {
    update(next: Experiment) {
      experiment = next
      if (next.target.mode !== 'speed') referenceSpeed = false
      render()
    },
    preview,
    dispose() {
      observer.disconnect()
      cancelAnimationFrame(redraw)
    },
  }
}
