import {
  hubCrest,
  hubFreehubs,
  hubToothCounts,
  enveToothCounts,
  notify,
  reduced,
  state,
} from '../state/store'
import { hubSystems, hubSystem, shortHubTitle } from '../state/hubs'
import type { HubSystem } from '../state/hubs'
import { blackIncHub, installedHub } from '../state/build'
import { icon } from './icons'

const steps = [
  { phase: 0, label: '落座', caption: '两片齿环对齐，弹簧把浮动环推向固定齿环。' },
  {
    phase: 0.46,
    label: '爬坡',
    caption: '鼓壳带动固定齿环超前，缓坡把浮动环推向塔基，弹簧随之压短。',
  },
  { phase: hubCrest, label: '越峰', caption: '齿顶越过对面齿顶，浮动环退让最多，弹簧压缩最深。' },
  { phase: 1, label: '复位', caption: '弹簧把浮动环推回下一处齿谷。两环相对转过一整齿距。' },
]

const lessons = {
  shimano: {
    captions: [
      '两侧端齿贴合。滑环和两种弹簧位于鼓壳一侧。',
      '鼓壳侧超前，两组端齿沿斜面相对滑动。',
      '两侧齿顶交错，端面间距最大。',
      '端齿重新靠拢，进入下一处齿谷。',
    ],
    legends: ['鼓壳侧', '塔基侧'],
    torque: 'HG L2 塔基 → 接合面 → 鼓壳',
  },
  exp: {
    captions: steps.map((s) => s.caption),
    legends: ['固定齿环', '浮动齿环'],
    torque: '塔基 → 浮动环 → 固定齿环 → 鼓壳',
  },
  classic: {
    captions: [
      '左右锥簧把两片浮动齿环推向中间。',
      '齿环沿斜面分别向鼓壳和塔基退让。',
      '两片齿环分离最远，两只锥簧压缩最深。',
      '两只锥簧推回各自的齿环，端齿重新贴合。',
    ],
    legends: ['鼓壳侧浮环', '塔基侧浮环'],
    torque: '塔基 → 两片浮动齿环 → 鼓壳',
  },
  enve: {
    captions: [
      '鼓壳侧的波簧把两片内花键齿环压在一起。',
      '蓝环沿花键向鼓壳侧退让，波簧变短。',
      '两侧齿顶相遇，鼓壳侧波簧压缩最深。',
      '波簧推回蓝环，端齿进入下一处齿谷。',
    ],
    legends: ['鼓壳侧齿环', '塔基侧齿环'],
    torque: '塔基 → 内花键齿环 → 鼓壳',
  },
  '176d': {
    captions: [
      '三只棘爪同时抵住内齿陡面。',
      '内齿圈超前，斜坡把爪尖压向轴心。',
      '爪尖同时缩回，越过齿顶。',
      '弹片将三只棘爪同时推入下一处齿谷。',
    ],
    legends: ['内齿圈标记', '同步棘爪'],
    torque: '塔基 → 三只棘爪 → 内齿圈 → 鼓壳',
  },
  zr1: {
    captions: [
      '铜色三爪抵住齿面，蓝色三爪停在斜坡上。',
      '内齿圈超前，两组爪尖处于不同高度。',
      '相对转过半齿距，蓝色三爪落座，铜色三爪退让。',
      '转到下一齿谷，铜色三爪再次落座。',
    ],
    legends: ['第二组三爪', '第一组三爪'],
    torque: '塔基 → 已落座的三爪 → 内齿圈',
  },
  onyx: {
    captions: ['外圈超越内圈，楔块与滚道保持轻触，没有逐齿跳动。'],
    legends: ['外滚道标记', '楔块'],
    torque: '驱动内圈 → 楔块 → 外滚道',
  },
}

const angle = (degrees: number) => Number(degrees.toFixed(2)) + '°'
const phases = () => (state.hub.system.id === 'zr1' ? [0, 0.24, 0.5, 1] : steps.map((s) => s.phase))

export function currentHub() {
  return state.hubDetail ? state.hub.system : installedHub()
}

// Axial sections for face ratchets, end-on sections for pawls and sprags.
function section(system: HubSystem) {
  const id = system.id
  let drawing = ''
  if (id === '176d' || id === 'zr1' || id === 'onyx') {
    const count = { '176d': 3, zr1: 6, onyx: 12 }[id]
    drawing =
      '<circle cx="22" cy="19" r="16" stroke="currentColor" stroke-width="2"/><circle cx="22" cy="19" r="7" stroke="currentColor" stroke-width="2"/>' +
      Array.from(
        { length: count },
        (_, i) => `<g transform="rotate(${(i * 360) / count} 22 19)">
        ${
          id === 'onyx'
            ? '<rect x="20.4" y="4.3" width="3" height="6.2" rx="1" fill="var(--copper)" transform="rotate(-20 22 8)"/>'
            : `<path fill="${i % 2 && id === 'zr1' ? 'var(--blue)' : 'var(--copper)'}" d="M19 11l8-6 4 1-9 7z"/>`
        }
      </g>`,
      ).join('')
  } else {
    const left = id !== 'exp'
    const right = id === 'exp' || id === 'classic'
    drawing = `<path d="M2 19h40" stroke="currentColor" stroke-dasharray="6 2 1 2"/>
      <path fill="var(--blue)" d="M${left ? 14 : 5} 5H20l4 4-4 1v4H${left ? 14 : 5}Z"/>
      <path fill="var(--copper)" d="M22 5H${right ? 30 : 39}V14H22v-3l5-1Z"/>
      ${left ? '<path d="M3 6v7l3-6 2 6 3-6 2 6" stroke="currentColor" stroke-width="1.5"/>' : ''}
      ${right ? '<path d="M31 6l2 7 3-6 2 6 3-7v7" stroke="currentColor" stroke-width="1.5"/>' : ''}
      ${
        id === 'shimano'
          ? '<circle cx="9" cy="28" r="4" fill="var(--blue)"/><path d="M16 24h24v8H16z" fill="currentColor"/>'
          : '<path d="M4 24h16v9H4zM23 24h17v9H23z" fill="currentColor" opacity=".6"/>'
      }`
  }
  return `<svg aria-hidden="true" viewBox="0 0 44 38" fill="none">${drawing}</svg>`
}

export function hubComparison() {
  const current = currentHub()
  return `<div class="hub-catalog">
    <h3>后花鼓结构对照</h3>
    ${hubSystems
      .map(
        (item) => `<button data-enter="${item.owner}" data-system="${item.id}"
        aria-pressed="${state.hubDetail && item === current}">
      ${section(item)}<span>${item.title}<small>${item.label}${!blackIncHub() && item === installedHub() ? ' · 当前搭配' : ''}</small></span>
      ${icon(item === current && state.hubDetail ? 'layers' : 'right', 14)}</button>`,
      )
      .join('')}
    <p>选择结构只切换教学模型，保留整车搭配。</p>
    <details><summary>更多品牌与机构</summary>
      <p><a target="_blank" rel="noopener" href="https://bike.shimano.com/products/components/pdp.P-WH-R8170-C36-TL-R.html">Shimano ULTEGRA C36</a> 的 R8170 塔基可搭配公路 11 和 12 速飞轮。DURA-ACE R9270 的 HG L2 仅用于公路 12 速。</p>
      <p><a target="_blank" rel="noopener" href="https://www.mavic.com/en-int/t/systems-accessories-road-more-control-less-effort">Mavic ID360</a> 同样用两片端面棘轮。<a target="_blank" rel="noopener" href="https://media.campagnolo.com/seecommerce/original/W-WR-BORA-ULTRA-WTO-45-C23-DB-CT2EN#page=3">Campagnolo Bora Ultra WTO</a> 的塔基要按棘爪直径和轴规格匹配，N3W 指飞轮接口。</p>
      <p><a target="_blank" rel="noopener" href="https://chrisking.com/pages/technology">Chris King RingDrive</a> 通过螺旋花键让两片端齿在受力时压紧。<a target="_blank" rel="noopener" href="https://bike.shimano.com/en-UK/technologies/details/direct-engagement.html">Shimano DIRECT ENGAGEMENT</a> 也采用端面啮合，具体构造随系列而异。</p>
      <p><a target="_blank" rel="noopener" href="https://www.hopetech.com/news/the-all-new-pro-5-hub/">Hope Pro 5</a> 将六只爪分两组，每圈 108 个接合点。<a target="_blank" rel="noopener" href="https://industrynine.com/documents/catalogUSA.pdf#page=4">Industry Nine Hydra</a> 采用独立错相棘爪。<a target="_blank" rel="noopener" href="https://project321.com/pages/g3-hub-technology">Project321 G3</a> 靠磁力推动棘爪。</p>
      <p><a target="_blank" rel="noopener" href="https://www.sram.com/en/zipp/campaigns/zipp-hub-technology">Zipp Cognition V2</a> 用弹性体推动轴向离合机构，同品牌的 176D 和 ZR1 则采用棘爪。</p>
    </details>
  </div>`
}

export function hubPanel() {
  const system = currentHub()
  const id = system.id
  const coast = state.clip === 'mech_coast'
  const drive = state.clip === 'mech_drive'
  const mode = coast ? 'coast' : drive ? 'drive' : 'exploded'
  const dt = system.owner === 'hub'
  const toothed = id !== 'onyx'
  const points = id === 'zr1' ? 66 : state.teeth
  const counts = id === 'enve' ? enveToothCounts : hubToothCounts
  const titles = id === 'zr1' ? ['铜爪落座', '滑移', '蓝爪落座', '复位'] : steps.map((s) => s.label)
  let formula = `啮合角 360° ÷ ${points} ${360 % points ? '≈' : '='} ${angle(360 / points)}`
  if (id === 'onyx') formula = '楔块锁紧 · 无固定齿距'
  if (id === 'shimano') formula = 'DIRECT ENGAGEMENT'
  const legend = lessons[id].legends
  return `<section class="hub-panel" data-mode="${mode}" aria-label="花鼓机构演示">
    <div class="detail-row hub-nav">
      <button data-id="hub">${icon('left', 14)} 返回</button>
      <select aria-label="花鼓品牌与结构" data-hub-system>${hubSystems
        .map(
          (s) =>
            `<option value="${s.id}" ${s === system ? 'selected' : ''}>${shortHubTitle(s)}</option>`,
        )
        .join('')}</select>
      <button data-clip="mech_coast" aria-pressed="${coast}">滑行</button>
      <button data-clip="mech_drive" aria-pressed="${drive}">踩踏</button>
    </div>
    <div class="detail-row hub-options">
      ${dt || id === 'enve' ? counts.map((teeth) => `<button data-teeth="${teeth}" aria-pressed="${state.teeth === teeth}" ${id === 'exp' && teeth === 18 ? 'title="切换至经典双簧 18T"' : ''}>${teeth}T${id === 'exp' && teeth === 18 ? ' 双簧' : ''}</button>`).join('') : ''}
      ${dt ? `<select data-hub-freehub aria-label="塔基制式">${hubFreehubs.map((f) => `<option ${state.freehub === f ? 'selected' : ''}>${f}</option>`).join('')}</select>` : ''}
      ${id === 'shimano' ? '<span>R9270 · HG L2 · 公路 12 速</span>' : ''}
      ${state.clip && (dt || id === 'shimano') ? `<button data-hub-action="cover" aria-pressed="${state.hub.covered}">完整外壳</button>` : ''}
    </div>
    <div class="hub-lesson">
      <div class="hub-angle" style="--hub-pitch:${360 / points}deg">
        ${!toothed || id === 'shimano' ? section(system) : '<div class="hub-angle-graphic" aria-hidden="true"><i></i><i></i><i></i></div>'}
        <div>
          ${dt ? `<button class="equation" data-id="hub-ratchet-teeth" title="点击观察三维齿面">${formula}</button>` : `<strong class="equation">${formula}</strong>`}
          <p class="hub-angle-note">${id === 'shimano' ? '齿面和行程为原理示意' : system.note}${coast && toothed ? ' · <span data-hub-angle></span>' : ''}</p>
        </div>
      </div>
      ${
        coast && toothed
          ? `<div class="hub-stages" role="group" aria-label="单齿滑行相位">
        ${titles.map((title, index) => `<button data-hub-step="${index}" aria-pressed="false">${title}</button>`).join('')}
      </div>`
          : ''
      }
      ${
        state.clip
          ? `<div class="hub-playback">
        <button data-hub-action="play"></button>
        ${coast && toothed ? '<input type="range" data-hub-phase min="0" max="1" step="0.001" aria-label="单齿滑行相位"><button data-hub-action="loop" aria-pressed="false">连续滑行</button>' : `<span class="hub-torque">${coast ? '外圈自由超越' : lessons[id].torque}</span>`}
      </div>
      <p class="hub-caption" data-hub-caption></p>
      <div class="hub-legend"><span>${legend[0]}</span><span>${legend[1]}</span></div>`
          : ''
      }
    </div>
  </section>`
}

export function updateHubPanel(container: HTMLElement) {
  const panel = container.querySelector<HTMLElement>('.hub-panel')
  if (!panel || !state.clip) return
  const id = state.hub.system.id
  const coast = state.clip === 'mech_coast'
  const phase = state.hub.phase
  let step = 0
  if (id === 'zr1') {
    if (phase >= 0.97) step = 3
    else if (Math.abs(phase - 0.5) < 0.03) step = 2
    else if (phase > 0) step = 1
  } else if (id !== 'onyx') {
    if (phase > hubCrest + 0.025) step = 3
    else if (phase >= hubCrest - 0.025) step = 2
    else if (phase > 0) step = 1
  }
  const play = panel.querySelector<HTMLButtonElement>('[data-hub-action="play"]')!
  const caption = panel.querySelector<HTMLElement>('[data-hub-caption]')!
  let label = '播放踩踏'
  if (state.hub.playing) label = '暂停'
  else if (coast && id === 'onyx') label = '播放滑行'
  else if (coast) label = phase > 0 && phase < 1 && !state.hub.loop ? '继续' : '慢放一齿'
  if (play.textContent !== label)
    play.innerHTML = icon(state.hub.playing ? 'pause' : 'play', 12) + label
  const text = coast
    ? lessons[id].captions[step]
    : state.detail!.mechanisms!.find((m) => m.clip === state.clip)!.caption
  if (caption.textContent !== text) caption.textContent = text
  if (!coast || id === 'onyx') return
  panel
    .querySelector('[data-hub-action=loop]')!
    .setAttribute('aria-pressed', String(state.hub.loop && state.hub.playing))
  // Two staggered groups give two pickup intervals per tooth.
  const interval = id === 'zr1' && phase > 0.5 ? phase - 0.5 : phase
  const pitch = 360 / state.hubPitches
  panel
    .querySelector<HTMLElement>('.hub-angle')!
    .style.setProperty('--hub-turn', interval * pitch + 'deg')
  const turned =
    id === 'shimano' ? '相位 ' + Math.round(phase * 100) + '%' : '已转 ' + angle(phase * pitch)
  panel.querySelector<HTMLElement>('[data-hub-angle]')!.textContent = turned
  const slider = panel.querySelector<HTMLInputElement>('[data-hub-phase]')!
  slider.valueAsNumber = phase
  const controls = panel.querySelectorAll<HTMLButtonElement>('[data-hub-step]')
  slider.setAttribute('aria-valuetext', controls[step].textContent + '，' + turned)
  for (const next of controls)
    next.setAttribute('aria-pressed', String(Number(next.dataset.hubStep) === step))
}

export function activateHubClip(clip: string) {
  if (state.clip === clip) return
  state.clip = clip
  state.amount = 0
  state.hub.phase = 0
  state.hub.pitchIndex = 0
  state.hub.loop = false
  state.hub.covered = false
  state.hub.playing = !reduced.matches
  notify('mechanism')
}

export function setHubPhase(phase: number) {
  state.hub.phase = phase
  state.hub.loop = false
  state.hub.playing = false
  notify('hub-phase')
}

export function handleHubButton(button: HTMLButtonElement) {
  const data = button.dataset
  if (data.teeth) {
    const counts = state.hub.system.id === 'enve' ? enveToothCounts : hubToothCounts
    const teeth = counts.find((count) => String(count) === data.teeth)
    if (teeth && teeth !== state.teeth) {
      if (teeth === 18) state.hub.system = hubSystem('classic')!
      state.teeth = teeth
      state.hub.pitchIndex = 0
      notify('variant')
      document.querySelector<HTMLButtonElement>(`#mechanism [data-teeth="${teeth}"]`)?.focus()
    }
  }
  if (data.hubStep !== undefined) setHubPhase(phases()[Number(data.hubStep)])
  if (data.hubAction === 'play') {
    if (!state.hub.playing) {
      state.hub.loop = false
      if (state.hub.phase === 1) {
        state.hub.pitchIndex = (state.hub.pitchIndex + 1) % state.hubPitches
        state.hub.phase = 0
      }
    }
    state.hub.playing = !state.hub.playing
    notify('hub-phase')
  }
  if (data.hubAction === 'loop') {
    state.hub.playing = !(state.hub.playing && state.hub.loop)
    state.hub.loop = state.hub.playing
    notify('hub-phase')
  }
  if (data.hubAction === 'cover') {
    state.hub.covered = !state.hub.covered
    notify('mechanism')
    document.querySelector<HTMLButtonElement>('#mechanism [data-hub-action="cover"]')?.focus()
  }
}
