import type { Tip } from '../content/tips'
import { build } from '../state/build'
import { icon } from './icons'

// Examples sold in each construction, not an exhaustive size standard.
// Tubular tyres keep their own stem, so only the overall target applies.
const tubeLengths = [42, 48, 60, 80]
const tubelessLengths = [40, 44, 60, 80, 100]
const commonDepths = [24, 30, 35, 40, 45, 50, 55, 60, 65, 80]

function valveSizes(depth: number, allowance: number) {
  const length = Number((depth + allowance).toFixed(1))
  return {
    length,
    tube: tubeLengths.find((size) => size >= length),
    tubeless: tubelessLengths.find((size) => size >= length),
  }
}

export function valveMarkup(tip: Tip, links: string) {
  return `<article id="tip-valve-length">
    <h3>${tip.question}</h3>
    <div class="valve-tool">
      <div class="valve-drawing" aria-hidden="true"></div>
      <div class="valve-controls">
        <div class="valve-fields">
          <label>轮圈框高<span><input id="rim-depth" type="number" inputmode="decimal" min="10" max="120" step="0.1" required aria-label="轮圈框高（毫米）">mm</span></label>
          <label>气筒预留<select id="valve-allowance"><option value="15">15 mm</option><option value="20">20 mm</option></select></label>
        </div>
        <div class="valve-presets"></div>
        <div class="valve-result" role="status" aria-atomic="true"></div>
        <p>${tip.answer}管胎先核对自带嘴杆的长度。</p>
      </div>
    </div>
    <details class="valve-chart">
      <summary>${icon('right', 14)}常见框高速查表与选长依据</summary>
      <table>
        <caption></caption>
        <thead><tr><th scope="col">框高</th><th scope="col">目标总长</th><th scope="col">内胎示例</th><th scope="col">真空示例</th></tr></thead>
        <tbody></tbody>
      </table>
      <p>表中只列部分在售规格，可选不短于目标总长的其他规格。遇到“加长”，请找更长的嘴杆或匹配的延长杆，移芯式延长杆要求气门芯可拆。</p>
      <p>${tip.detail}</p>
      ${links}
    </details>
  </article>`
}

export function setupValveSizer(root: HTMLElement, wheel?: 'front' | 'rear') {
  const input = root.querySelector<HTMLInputElement>('#rim-depth')!
  const reserve = root.querySelector<HTMLSelectElement>('#valve-allowance')!
  const presets = root.querySelector<HTMLElement>('.valve-presets')!
  const result = root.querySelector<HTMLElement>('.valve-result')!
  const drawing = root.querySelector<HTMLElement>('.valve-drawing')!
  const example = (size?: number) => size ? size + ' mm' : '需加长'
  // Follow the selected wheel through an asynchronous build rollback, but
  // never overwrite a rider's own measurement, even if it equals a preset.
  let source: 'front' | 'rear' | 'both' | 'manual' = wheel ?? 'both'
  const labels = { front: '前轮', rear: '后轮', both: '共用备胎', manual: '手动试算' }
  function update() {
    const depth = input.valueAsNumber
    const allowance = Number(reserve.value)
    input.setAttribute('aria-invalid', String(!input.validity.valid))
    if (!input.validity.valid) {
      result.textContent = '请输入 10–120 mm 的框高，最多保留一位小数。'
      drawing.innerHTML = icon('wheelset', 68)
      return
    }
    const sizes = valveSizes(depth, allowance)
    result.innerHTML = `${labels[source]} · 法嘴总长至少 <strong>${sizes.length} mm</strong>
      <p>内胎法嘴 <b>${example(sizes.tube)}</b>　真空法嘴 <b>${example(sizes.tubeless)}</b></p>`
    drawing.innerHTML = crossSection(depth, allowance, sizes.length)
  }
  function updateChart() {
    const allowance = Number(reserve.value)
    root.querySelector('.valve-chart caption')!.textContent = `气筒预留 ${allowance} mm，表内单位均为毫米`
    root.querySelector('.valve-chart tbody')!.innerHTML = commonDepths.map((depth) => {
      const sizes = valveSizes(depth, allowance)
      return `<tr><th scope="row">${depth}</th><td>${sizes.length}</td><td>${sizes.tube ?? '加长'}</td><td>${sizes.tubeless ?? '加长'}</td></tr>`
    }).join('')
  }
  function followWheel() {
    if (source === 'manual') return
    // A shared spare must reach through the deeper of the two rims.
    input.value = String(source === 'both' ? Math.max(build.front, build.rear) : build[source])
    update()
  }
  function syncBuild() {
    presets.replaceChildren('当前搭配')
    const sides = build.front === build.rear ? ['both'] as const : ['front', 'rear'] as const
    for (const side of sides) {
      const depth = side === 'both' ? build.front : build[side]
      const button = document.createElement('button')
      button.dataset.depth = String(depth)
      button.textContent = `${side === 'both' ? '前后轮' : labels[side]} ${depth} mm`
      button.onclick = () => {
        source = side
        followWheel()
      }
      presets.append(button)
    }
    followWheel()
  }
  input.oninput = () => {
    source = 'manual'
    update()
  }
  reserve.onchange = () => {
    updateChart()
    update()
  }
  updateChart()
  syncBuild()
  return syncBuild
}

// Only the two axial dimensions are to scale. Keep the stem diameter and
// tyre cutaway readable even at the extremes of the input range.
function crossSection(depth: number, allowance: number, length: number) {
  // The pump grips the stem, not the narrow pin protruding above it.
  const stem = 31
  const bed = 184
  const edge = stem + (bed - stem) * allowance / length
  const label = (x: number, y: number, name: string, mm: number) =>
    `<text x="${x}" y="${y - 3}" font-size="12">${name}<tspan x="${x}" dy="17" font-weight="650" font-size="14">${mm} mm</tspan></text>`
  return `<svg class="valve-section" viewBox="0 0 340 228" fill="none" text-anchor="middle">
    <defs>
      <linearGradient id="valve-metal">
        <stop stop-color="#143e7d"/><stop offset=".32" stop-color="#73b6ff"/>
        <stop offset=".62" stop-color="#3476ca"/><stop offset="1" stop-color="#10356e"/>
      </linearGradient>
      <pattern id="valve-thread" width="16" height="3" patternUnits="userSpaceOnUse">
        <path d="M0 3 16 0" stroke="#122f58" stroke-opacity=".55"/>
      </pattern>
      <pattern id="rim-weave" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(38)">
        <rect width="5" height="5" fill="#3e5065"/><path d="M0 0V5" stroke="#8496a7" stroke-width="2"/>
      </pattern>
    </defs>
    <path d="M137 179C111 213 126 262 170 262S229 213 203 179L195 184C217 214 202 252 170 252S123 214 145 184Z" fill="#273544" stroke="#142130"/>
    <path d="M138 183Q119 213 135 239M202 183Q221 213 207 239" stroke="#9d774d" stroke-width="3"/>
    <path fill="url(#rim-weave)" fill-rule="evenodd" stroke="#122337" stroke-width="1.5"
      d="M161 ${edge}Q126 ${edge + 6} 126 169V191H135V180H151L158 185H182L189 180H205V191H214V169Q214 ${edge + 6} 179 ${edge}Z
         M161 ${edge + 6}Q132 ${edge + 12} 132 169V174H154L161 179H179L186 174H208V169Q208 ${edge + 12} 179 ${edge + 6}Z"/>
    <path d="M136 182H151L158 187H182L189 182H204" stroke="#ca8d33" stroke-width="3"/>
    <rect x="163" y="31" width="14" height="156" rx="2" fill="url(#valve-metal)" stroke="#174686"/>
    <rect x="163" y="31" width="14" height="148" fill="url(#valve-thread)"/>
    <path d="M168 31V18H172V31" fill="#57728c" stroke="#183551"/>
    <rect x="165" y="21" width="10" height="6" rx="1" fill="#d9ae62" stroke="#75532e"/>
    <path d="M161 184H179L184 196H156Z" fill="#243545" stroke="#122337"/>
    <g transform="translate(154 ${edge - 8})">
      <rect width="32" height="8" rx="2" fill="url(#valve-metal)" stroke="#0c356d"/>
      <path d="M4 1v5m4-5v5m4-5v5m4-5v5m4-5v5m4-5v5m4-5v5" stroke="#b4d9ff" opacity=".7"/>
    </g>
    <g stroke="var(--muted)" stroke-width=".9">
      <path d="M79 ${stem}H156M184 ${stem}H261M79 ${edge}H144M79 ${bed}H117M223 ${bed}H261" stroke-dasharray="3 3"/>
      <path d="M83 ${edge}V${bed}M79 ${bed}H87"/>
    </g>
    <g fill="var(--text)">${label(44, (edge + bed) / 2, '框高', depth)}</g>
    <g fill="var(--accent)">
      <path d="M83 ${stem}V${edge}M79 ${stem}H87M79 ${edge}H87M257 ${stem}V${bed}M253 ${stem}H261M253 ${bed}H261" stroke="currentColor" stroke-width="1.6"/>
      ${label(44, (edge + stem) / 2, '预留', allowance)}
      ${label(297, (stem + bed) / 2, '总长', length)}
    </g>
  </svg>`
}
