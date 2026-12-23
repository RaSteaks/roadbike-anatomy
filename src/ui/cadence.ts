import { build } from '../state/build'
import { reduced, state } from '../state/store'
import { crossChain, measure, nearestGear, similarGear } from '../state/cadence'
import type { Gear, Reading, Target } from '../state/cadence'
import { modelProgress } from '../scene/download'
import { CadenceMotion } from '../scene/cadence-motion'
import { cadenceSketch } from '../scene/cadence-sketch'
import type { CadenceStage, CadenceView } from '../scene/cadence'
import { cadenceChart, formatted, gearName } from './cadence-chart'
import { cadenceConfig } from './cadence-config'
import { icon } from './icons'
import './cadence.css'

const views: [CadenceView, string][] = [
  ['drive', '传动'], ['rear', '飞轮'], ['front', '牙盘'], ['wheel', '后轮'],
]

const markup = `<div class="library-heading">
    <h1 id="library-title" tabindex="-1">传动实验室 <span lang="en">Cadence Lab</span></h1>
    <button data-return>${icon('left', 14)} 返回图鉴</button></div>
  <div class="lab-readings">
    <div><span>当前挡位</span><strong id="lab-gear"></strong></div>
    <div><span>齿比</span><strong id="lab-ratio"></strong></div>
    <div><span>每圈前进</span><strong id="lab-distance"></strong> m</div>
    <div><span>踏频 <b id="lab-rpm-lock">固定</b></span><strong id="lab-rpm"></strong> rpm</div>
    <div><span>理论车速 <b id="lab-speed-lock" hidden>固定</b></span><strong id="lab-speed"></strong> km/h</div>
  </div>
  <div class="lab-bench">
    <div class="lab-stage">
      <div class="lab-art">
        <div class="lab-canvas"><canvas class="lab-sketch" aria-label="传动侧视示意，可点选盘片"></canvas></div>
        <div class="lab-views" hidden>
          <div class="lab-toggle" role="group" aria-label="观察部位">
            ${views.map(([id, name]) => `<button data-view="${id}" aria-pressed="${id === 'drive'}">${name}</button>`).join('')}
          </div>
          <button class="lab-xray" aria-pressed="false" title="淡化其他齿片，看清链条走向">透视</button>
          <button class="lab-reset" aria-label="复位视角" title="复位视角">${icon('reset', 16)}</button>
        </div>
        <div class="lab-status" role="status"></div>
        <div class="lab-pick" hidden></div>
      </div>
      <div class="lab-transport">
        <button class="lab-play lab-primary"></button>
        <button class="lab-once">${icon('reset', 15)}踩一圈</button>
        <select class="lab-rate" aria-label="播放速度"><option value="0.25">0.25×</option><option value="0.5">0.5×</option><option value="1">1×</option></select>
        <span class="lab-travel"></span>
      </div>
    </div>
    <div class="lab-settings">
      <div class="lab-toggle lab-mode" role="group" aria-label="模拟模式">
        <button aria-pressed="true">固定踏频</button><button aria-pressed="false">固定车速</button>
      </div>
      <div class="lab-target">
        <input class="lab-slider" type="range" min="0" step="any">
        <label><input class="lab-number" type="number" inputmode="decimal" step="any" min="0" required><span></span></label>
        <small role="alert" hidden>请输入 0 到 9999 之间的数值</small>
      </div>
      <div class="lab-field">
        <h3>牙盘 <small>前齿数</small></h3>
        <div class="lab-rings" role="group" aria-label="牙盘齿数"></div>
      </div>
      <div class="lab-field">
        <h3>飞轮 <small>后齿数</small><span class="lab-cross" hidden>交叉链</span></h3>
        <div class="lab-cogs" role="group" aria-label="飞轮齿数"></div>
      </div>
      <button class="lab-similar"></button>
      <button class="lab-setup" aria-label="调整配置" aria-haspopup="dialog"></button>
    </div>
  </div>
  <div class="lab-feedback"><div class="lab-change" role="status"></div><button class="lab-try"></button></div>
  <section class="lab-chart" aria-label="挡位对照"></section>
  <details class="lab-help">
    <summary>如何读懂这次换挡？</summary>
    <p>牙盘齿数除以飞轮齿数就是齿比。切到「后轮」点「踩一圈」，观察蓝色曲柄标记转一周时后轮转了几圈。齿比乘以后轮滚动周长，就是每踩一圈前进的距离。</p>
    <p>点「透视」可淡化未选中的盘片。金色链节帮助追踪链条的走向。换到小盘时，曲柄每转一圈带过的链节数随之减少。</p>
    <p>车速（km/h）= 踏频 × 齿比 × 轮周（m）× 0.06。固定车速时，换到更大的后齿片就要踩得更快。切换模式会锁定当下读数，试算另一种条件可先回到上一挡。</p>
    <p>换小盘时可以配较小的后齿片，减小踏频跳变。试试在默认套件的全挡矩阵里对照 50 × 19 和 34 × 13。</p>
    <p>计算假设持续踩踏、塔基接合且轮胎不打滑。动画演示传动关系，忽略了惯性、齿面接触和换挡载荷。大盘配最大飞、小盘配最小飞会提示交叉链。可试算的组合不代表实车一定兼容。</p>
  </details>`

function delta(n: number, places = 2) {
  return (n < 0 ? '−' : n > 0 ? '+' : '') + formatted(Math.abs(n), places)
}

export function showCadence(root: HTMLElement) {
  const page = document.createElement('div')
  page.className = 'library-page cadence-page'
  page.innerHTML = markup
  root.replaceChildren(page)
  root.style.scrollPaddingTop = '12px'
  const el = <T extends HTMLElement = HTMLElement>(selector: string) => page.querySelector<T>(selector)!
  const config = cadenceConfig(el<HTMLButtonElement>('.lab-setup'), configure)
  const chart = cadenceChart(el('.lab-chart'), shift)
  const host = el('.lab-canvas')
  const canvas = el<HTMLCanvasElement>('.lab-sketch')
  const sketch = cadenceSketch(canvas, shift)
  const status = el('.lab-status')
  const pick = el('.lab-pick')
  const controls = el('.lab-views')
  const xray = el('.lab-xray')
  const similar = el('.lab-similar')
  const play = el<HTMLButtonElement>('.lab-play')
  const once = el<HTMLButtonElement>('.lab-once')
  const rate = el<HTMLSelectElement>('.lab-rate')
  const travel = el('.lab-travel')
  const number = el<HTMLInputElement>('.lab-number')
  const slider = el<HTMLInputElement>('.lab-slider')
  const invalid = el('.lab-target small')
  const [cadence, speed] = page.querySelectorAll<HTMLButtonElement>('.lab-mode button')
  const change = el('.lab-change')
  const suggestion = el<HTMLButtonElement>('.lab-try')
  const staticMode = document.body.classList.contains('static')
  const session = new AbortController()
  const initial = config()
  const cog = state.cog === undefined ? undefined : build.groupset.cogs[state.cog]
  const start = nearestGear(initial.kit, { front: initial.kit.rings[0], rear: cog ?? 17 })
  let target: Target = { mode: 'rpm', value: 90 }
  let reference = 90
  let drive = new CadenceMotion(initial.kit, initial.mm, measure(start, initial.mm, target))
  let previous: Reading | undefined
  let stage: CadenceStage | undefined
  let view: CadenceView = 'drive'
  let playing = !reduced.matches
  let step: number | undefined
  let frame = 0
  let stamp: number | undefined
  let visible = true
  let failed = false

  function showView(id: CadenceView) {
    view = id
    stage?.look(id)
    for (const b of controls.querySelectorAll('button[data-view]'))
      b.setAttribute('aria-pressed', String(b.getAttribute('data-view') === id))
  }
  for (const [id] of views) el(`[data-view="${id}"]`).onclick = () => showView(id)
  el('.lab-reset').onclick = () => showView('drive')
  xray.onclick = () => {
    const enabled = xray.getAttribute('aria-pressed') !== 'true'
    xray.setAttribute('aria-pressed', String(enabled))
    stage?.isolate(enabled)
  }

  function preview(gear?: Gear) {
    pick.hidden = !gear
    if (gear) pick.textContent = gearName(gear) + ' · 齿比 ' + formatted(gear.front / gear.rear)
    chart.preview(gear)
  }

  function display() {
    const use3D = stage && drive.layout
    canvas.hidden = Boolean(use3D)
    controls.hidden = !use3D
    status.hidden = Boolean(use3D)
    if (!drive.layout) status.textContent = '简化链路 · 此配置超出 3D 示意范围'
    else if (staticMode) status.textContent = '二维示意 · 此设备未启用 WebGL 2'
    else if (failed) {
      status.innerHTML = '二维示意 · 3D 载入失败 <button type="button">重试</button>'
      status.querySelector('button')!.onclick = load
    }
    // A formerly valid 3D setup must also release its old rig when a
    // custom configuration only has a schematic.
    if (stage && !drive.layout) stage.draw(drive)
    draw()
  }

  function fallback() {
    stage?.dispose()
    stage = undefined
    failed = true
    preview()
    display()
  }

  async function load() {
    failed = false
    status.textContent = '正在载入 3D 模型…'
    const report = modelProgress(status)
    try {
      const { startCadence } = await import('../scene/cadence')
      if (session.signal.aborted) return
      stage = await startCadence(host, session.signal, report, { select: shift, preview, failed: fallback })
      stage.isolate(xray.getAttribute('aria-pressed') === 'true')
      stage.look(view)
      display()
    } catch (error) {
      if (session.signal.aborted) return
      console.warn('Cadence Lab uses the side view because the 3D stage failed to load.', error)
      fallback()
    }
  }

  function draw() {
    if (stage && drive.layout) stage.draw(drive)
    else sketch.draw(drive)
    updateTravel()
  }

  function updateTravel() {
    const m = drive.reading
    const reading = step === undefined
      ? `后轮 ${formatted(m.rpm * m.ratio, 1)} rpm`
      : `后轮 ${formatted(step * m.ratio)} 圈 · ${formatted(step * m.distance)} m`
    const text = drive.shifting ? '换挡中…' : reading
    if (travel.textContent !== text) travel.textContent = text
  }

  function tick(now: number) {
    const elapsed = stamp === undefined ? 0 : Math.min((now - stamp) / 1000, .1)
    stamp = now
    const turns = drive.advance(elapsed * Number(rate.value), step === undefined ? Infinity : 1 - step)
    if (step !== undefined) step = Math.min(1, step + turns)
    draw()
    if (step === 1) {
      playing = false
      playback()
    } else frame = requestAnimationFrame(tick)
  }

  function playback() {
    if (session.signal.aborted) return
    cancelAnimationFrame(frame)
    stamp = undefined
    if (!drive.reading.rpm) playing = false
    play.disabled = once.disabled = !drive.reading.rpm
    play.innerHTML = icon(playing ? 'pause' : 'play', 17)
    play.setAttribute('aria-label', playing ? '暂停传动' : '播放传动')
    updateTravel()
    if (playing && visible && !document.hidden && !el<HTMLDialogElement>('dialog').open)
      frame = requestAnimationFrame(tick)
  }

  play.onclick = () => {
    if (step === 1) step = undefined
    playing = !playing
    if (!playing && drive.shifting) {
      drive.settle()
      draw()
    }
    playback()
  }
  once.onclick = () => {
    step = 0
    playing = true
    drive.settle()
    playback()
  }
  const visibility = new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting
    playback()
  }, { root })
  visibility.observe(host)
  document.addEventListener('visibilitychange', playback, { signal: session.signal })
  reduced.addEventListener('change', () => {
    if (!reduced.matches) return
    playing = false
    drive.settle()
    draw()
    playback()
  }, { signal: session.signal })
  const modal = new MutationObserver(playback)
  modal.observe(el('dialog'), { attributeFilter: ['open'] })

  function buttons(front: boolean) {
    const options = front ? drive.kit.rings : drive.kit.cogs
    const container = el(front ? '.lab-rings' : '.lab-cogs')
    const nodes = options.map((n) => {
      const button = document.createElement('button')
      button.dataset.size = String(n)
      button.textContent = n + (front ? 'T' : '')
      button.setAttribute('aria-label', (front ? '牙盘 ' : '飞轮 ') + n + 'T')
      const gear = () => front ? { front: n, rear: drive.reading.rear } : { front: drive.reading.front, rear: n }
      button.onclick = () => shift(gear())
      button.onpointerenter = button.onfocus = () => chart.preview(gear())
      button.onpointerleave = button.onblur = () => chart.preview()
      return button
    })
    container.replaceChildren(...nodes)
  }

  function shift(gear: Gear) {
    const m = drive.reading
    if (m.front === gear.front && m.rear === gear.rear) return
    previous = m
    drive.select(measure(gear, drive.mm, target), playing && !reduced.matches ? target.mode : undefined)
    render()
  }

  function configure() {
    const next = config()
    const was = drive.reading
    const gear = nearestGear(next.kit, was)
    previous = undefined
    drive = new CadenceMotion(next.kit, next.mm, measure(gear, next.mm, target))
    buttons(true)
    buttons(false)
    render()
    if (gear.front !== was.front || gear.rear !== was.rear)
      change.textContent = '配置已更新，已选择齿数最接近的挡位 ' + gearName(gear) + '。'
  }

  function setTarget(mode: Target['mode'], value: number) {
    if (mode === target.mode && value === target.value) return
    if (mode !== target.mode) reference = drive.reading.rpm
    target = { mode, value }
    previous = undefined
    drive.select(measure(drive.reading, drive.mm, target))
    render()
  }
  // Lock the exact current result. Reading back a rounded input would
  // introduce a systematic drift when switching modes repeatedly.
  cadence.onclick = () => setTarget('rpm', drive.reading.rpm)
  speed.onclick = () => setTarget('speed', drive.reading.speed)
  slider.oninput = () => {
    const scale = target.mode === 'rpm' ? 1 : 10
    setTarget(target.mode, Math.round(slider.valueAsNumber * scale) / scale)
  }
  number.oninput = () => {
    invalid.hidden = number.validity.valid && number.valueAsNumber <= 9999
    if (invalid.hidden) setTarget(target.mode, number.valueAsNumber)
  }
  number.onblur = updateInput

  function updateInput() {
    const rpm = target.mode === 'rpm'
    const label = rpm ? '目标踏频' : '目标车速'
    const unit = rpm ? 'rpm' : 'km/h'
    slider.max = String(Math.max(rpm ? 180 : 90, Math.ceil(target.value / 10) * 10))
    slider.value = String(target.value)
    slider.style.setProperty('--level', (100 * target.value / Number(slider.max)) + '%')
    slider.setAttribute('aria-label', label)
    number.setAttribute('aria-label', label + '数值')
    if (document.activeElement !== number) {
      invalid.hidden = true
      number.value = String(Number(target.value.toFixed(rpm ? 1 : 2)))
    }
    el('.lab-target label span').textContent = unit
    cadence.setAttribute('aria-pressed', String(rpm))
    speed.setAttribute('aria-pressed', String(!rpm))
    el('#lab-rpm-lock').hidden = !rpm
    el('#lab-speed-lock').hidden = rpm
  }

  function explain() {
    const m = drive.reading
    const otherRing = similarGear(drive.kit, m)
    similar.hidden = !otherRing
    if (otherRing) {
      const diff = (otherRing.front / otherRing.rear / m.ratio - 1) * 100
      const ring = otherRing.front < m.front ? '小盘' : '大盘'
      similar.innerHTML = `<span>${ring}最接近</span><b>${gearName(otherRing)}</b>
        <span>齿比 ${delta(diff)}%</span>${icon('arrow', 15)}`
      similar.onclick = () => shift(otherRing)
    }
    const fixed = target.mode === 'rpm'
    if (!previous) {
      const cogs = drive.kit.cogs
      const next = cogs[cogs.indexOf(m.rear) - 1] ?? cogs[1]
      suggestion.hidden = !next
      if (!next) {
        change.textContent = `踩一圈，后轮转 ${formatted(m.ratio)} 圈，前进 ${formatted(m.distance)} m。`
        return
      }
      const gear = { front: m.front, rear: next }
      const n = measure(gear, drive.mm, target)
      const diff = fixed ? delta(n.speed - m.speed) + ' km/h' : delta(n.rpm - m.rpm, 1) + ' rpm'
      change.innerHTML = `换到 ${next}T，${fixed ? '车速' : '踏频'}变化 <strong>${diff}</strong>`
      suggestion.textContent = `试换 ${next}T`
      suggestion.onclick = () => shift(gear)
      return
    }
    const old = previous
    const counter = measure(m, drive.mm, fixed ? { mode: 'speed', value: old.speed } : { mode: 'rpm', value: old.rpm })
    const result = fixed
      ? `${formatted(old.speed)} → ${formatted(m.speed)} km/h（${delta(m.speed - old.speed)}）`
      : `${formatted(old.rpm, 1)} → ${formatted(m.rpm, 1)} rpm（${delta(m.rpm - old.rpm, 1)}）`
    const other = fixed
      ? `维持原车速需 ${formatted(counter.rpm, 1)} rpm（${delta(counter.rpm - old.rpm, 1)}）`
      : `维持原踏频可达 ${formatted(counter.speed)} km/h（${delta(counter.speed - old.speed)}）`
    change.innerHTML = `<span>${gearName(old)} → ${gearName(m)}　<strong>${result}</strong></span>
      <small>齿比 ${delta((m.ratio / old.ratio - 1) * 100, 1)}%　${other}</small>`
    suggestion.hidden = false
    suggestion.textContent = '上一挡'
    suggestion.onclick = () => shift(old)
  }

  function render() {
    const m = drive.reading
    step = undefined
    el('#lab-gear').textContent = gearName(m)
    el('#lab-ratio').textContent = formatted(m.ratio)
    el('#lab-distance').textContent = formatted(m.distance)
    el('#lab-rpm').textContent = formatted(m.rpm, 1)
    el('#lab-speed').textContent = formatted(m.speed)
    el('.lab-cross').hidden = !crossChain(drive.kit, m)
    for (const b of page.querySelectorAll('.lab-rings button'))
      b.setAttribute('aria-pressed', String(b.getAttribute('data-size') === String(m.front)))
    for (const b of page.querySelectorAll('.lab-cogs button'))
      b.setAttribute('aria-pressed', String(b.getAttribute('data-size') === String(m.rear)))
    updateInput()
    explain()
    chart.update({ kit: drive.kit, mm: drive.mm, current: m, previous, target, reference })
    display()
    playback()
  }

  function navigate() {
    root.scrollTop = 0
    el('h1').focus({ preventScroll: true })
  }
  buttons(true)
  buttons(false)
  navigate()
  render()
  if (!staticMode) void load()
  return {
    navigate, syncBuild: configure,
    dispose() {
      session.abort()
      cancelAnimationFrame(frame)
      visibility.disconnect()
      modal.disconnect()
      chart.dispose()
      sketch.dispose()
      stage?.dispose()
      page.remove()
    },
  }
}
