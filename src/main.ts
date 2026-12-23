import { brakeLines, build, calipers, choose, rotorOption, saveBuild } from './state/build'
import { gsap } from 'gsap'
import { catalog, previewUrl } from './content/load'
import { tipsTitle } from './content/tips'
import { preloadBike } from './scene/download'
import { chooseChain, chooseRotor, hubFreehubs, partName, state, notify, reduced, select, subscribe } from './state/store'
import { hubOwner, hubSystem } from './state/hubs'
import { chainType } from './state/chains'
import { back, backLabel, explodable, explode, openExploded, setAnimator, stage } from './state/navigate'
import { readPreference, savePreference } from './state/storage'
import { breadcrumb, infoPanel, mechanismPanel, tree } from './ui/panels'
import { results } from './ui/search'
import { ladderClick, prepareRow } from './ui/ladder'
import { icon } from './ui/icons'
import { showLibrary } from './ui/library'
import { showTips } from './ui/tips'
import { glossaryIndex, jumpToTerm, setupPeek, showGlossary } from './ui/glossary'
import { closeCompare, showCompare } from './ui/compare'
import { activateHubClip, handleHubButton, setHubPhase, updateHubPanel } from './ui/hub'
import { dragSheet, setSheet, sheetOpen, syncSheet } from './ui/sheet'
import { guideMarkup, setupGuide } from './ui/guide'
import './styles/site.css'
import './styles/hub.css'

const el = <T extends HTMLElement = HTMLElement>(selector: string) =>
  document.querySelector<T>(selector)!
const tool = (id: string, label: string, name: string) =>
  `<button id="${id}" class="tool" aria-label="${label}" title="${label}">${icon(name)}</button>`
// Each reference page covers the drawing without changing the camera or build.
// Directory buttons and search hits use the same data attribute to open it.
const pages = [
  { key: 'compare', label: '套件对比', icon: 'layers', show: showCompare },
  { key: 'cadence', label: '传动实验室', icon: 'cadence', show: openCadence },
  { key: 'tips', label: tipsTitle, icon: 'wrench', show: showTips },
  { key: 'glossary', label: '名词解释', icon: 'glossary', show: showGlossary },
  { key: 'library', label: '文档与白皮书', icon: 'library', show: showLibrary },
]
el('#app').innerHTML = `
<header>
  ${tool('menu', '打开目录', 'menu')}
  <button class="brand" data-id=""><b>${icon('chain', 25)}</b>公路车解剖图鉴</button>
  <nav id="path" aria-label="当前位置"></nav>
  <div class="search">${icon('search', 17)}<input id="search" aria-label="搜索零件、系列、技巧或文档" placeholder="搜索零件、技巧或文档" autocomplete="off"><kbd>/</kbd><div id="results" hidden></div></div>
  ${tool('help', '使用说明', 'help')}
  ${tool('theme', '切换深浅色', 'moon')}
</header>
<aside id="directory"><div class="heading">结构目录${tool('close', '关闭目录', 'close')}</div><nav id="tree" aria-label="结构目录"></nav>
<div class="directory-foot">${pages.map((item) =>
  `<button class="entry library-entry" data-${item.key}="">${icon(item.icon, 20)}<span>${item.label}</span></button>`,
).join('')}</div></aside>
<button id="veil" aria-label="收起目录" hidden></button>
<main>
  <div id="drawing"><i class="contact"></i><i class="contact"></i><img id="poster" src="${previewUrl(state.preview)}" alt="整车渲染预览"></div>
  <div class="view-title"><button id="back" class="step-back" hidden></button><b id="title">整车视图</b><span id="level" hidden></span></div>
  <div class="tools">${tool('labels', '显示部件标注', 'tag')}${tool('fit', '适应窗口', 'fit')}${tool('reset', '复位视角', 'reset')}${tool('wide', '收起两侧面板', 'panels')}</div>
  <div id="mechanism"></div>
  <div id="status" role="status">载入模型…</div>
  <div class="zoom">${tool('plus', '放大', 'plus')}${tool('minus', '缩小', 'minus')}</div>
  <div class="dock">
    <div class="scrubber">
      <button id="demo" aria-label="自动演示" title="开始拆解">${icon('play')}</button>
      <label for="slider">爆炸程度</label>
      <input id="slider" type="range" min="0" max="100" value="0" aria-label="爆炸程度">
      <output for="slider">0%</output>
    </div>
    <div class="gestures mouse">${icon('mouse', 15)} 点击跳出 <i></i> 再点拆开 <i></i> 点空白收回 <i></i> 拖动旋转</div>
    <div class="gestures touch">轻点跳出 <i></i> 再点拆开 <i></i> 点空白收回 <i></i> 双指缩放</div>
  </div>
</main>
<aside id="info"><button id="handle" aria-label="展开或收起部件信息"></button>
<div class="heading">${icon('cube', 17)} 部件档案</div><article id="panel"></article></aside>
<section id="library" aria-labelledby="library-title" hidden></section>
${guideMarkup}`

const slider = el<HTMLInputElement>('#slider')
const amountOutput = el('output')
const level = el('#level')
const poster = el<HTMLImageElement>('#poster')
const demo = el('#demo')
const search = el<HTMLInputElement>('#search')
const list = el('#results')
const directory = el('#directory')
const treeNav = el('#tree')
const library = el('#library')
let expanded = new Set<string>()
const panel = el('#panel')
const mechanism = el('#mechanism')
const mobile = matchMedia('(max-width: 900px)')
const dark = matchMedia('(prefers-color-scheme: dark)')
let tween: gsap.core.Tween | undefined
const guideDialog = el<HTMLDialogElement>('#guide')
const guide = setupGuide(el('#help'), guideDialog, mobile)
setupPeek()

function theme(mode: string) {
  document.documentElement.dataset.theme = mode
  el('#theme').innerHTML = icon(mode === 'dark' ? 'sun' : 'moon')
}
theme(readPreference('theme') ?? (dark.matches ? 'dark' : 'light'))
dark.onchange = () => {
  if (!readPreference('theme')) theme(dark.matches ? 'dark' : 'light')
}
el('#theme').onclick = () => {
  const mode = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'
  theme(mode)
  savePreference('theme', mode)
}

function drawer(open: boolean) {
  directory.classList.toggle('visible', open)
  el('#veil').hidden = !open
  if (open) el<HTMLButtonElement>('#tree button').focus()
}
el('#menu').onclick = () => drawer(true)
el('#close').onclick = el('#veil').onclick = () => drawer(false)
dragSheet(el('#handle'), panel, mobile)
// On a phone the directory slides in from the left, so a leftward swipe puts it away.
let swipe: { x: number; y: number } | undefined
directory.onpointerdown = (e) => {
  swipe = e.pointerType === 'mouse' ? undefined : { x: e.clientX, y: e.clientY }
}
directory.onpointerup = (e) => {
  if (!swipe || !mobile.matches) return
  const dx = e.clientX - swipe.x
  if (dx < -56 && Math.abs(dx) > 1.5 * Math.abs(e.clientY - swipe.y)) drawer(false)
  swipe = undefined
}
directory.onpointercancel = () => (swipe = undefined)

// A drag replaces the short slider tween repeatedly. Only swap the SVG
// when the action shown on the playback button actually changes.
function updateDemo(playing: boolean) {
  const action = state.amount > 0.99 ? '重新组装' : '自动演示'
  const label = playing ? '暂停演示' : action
  if (demo.getAttribute('aria-label') === label) return
  demo.setAttribute('aria-label', label)
  demo.title = label === '自动演示' ? '开始拆解' : label
  demo.innerHTML = icon(playing ? 'pause' : 'play')
}
function stop() {
  if (!tween) return
  tween.kill()
  tween = undefined
  updateDemo(false)
}
function animate(value: number, auto = false, duration = auto ? 2.1 : 0.14) {
  // A slider or play request takes precedence even before the model is ready.
  state.reveal = 0
  stop()
  if (state.clip) {
    state.clip = ''
    state.hub.playing = false
    notify('mechanism')
  }
  if (reduced.matches) {
    state.amount = value
    notify('scrub')
    return
  }
  if (auto) updateDemo(true)
  tween = gsap.to(state, {
    amount: value,
    duration,
    ease: auto ? 'power1.inOut' : 'power1.out',
    onUpdate: () => notify('scrub'),
    onComplete: stop,
  })
}
// Opening or closing a part by clicking plays faster than the full demo.
setAnimator((value) => animate(value, true, 0.9))
slider.oninput = () => animate(slider.valueAsNumber / 100)
demo.onclick = () => {
  if (tween) {
    stop()
    return
  }
  animate(state.amount > 0.99 ? 0 : 1, true)
}
// One step back, the same as a click on empty space or Escape. The button
// names where the step leads and disappears on the assembled bike.
const backButton = el<HTMLButtonElement>('#back')
let backText = ''
backButton.onclick = () => back()
function updateBack() {
  const label = backLabel()
  if (label === backText) return
  backText = label
  if (!label && document.activeElement === backButton) {
    // Keep keyboard focus on the page once there is nothing left to step back from.
    const fallback = mobile.matches
      ? el('#menu')
      : getComputedStyle(directory).visibility === 'hidden'
        ? el('#wide')
        : el('#tree .home')
    fallback.focus({ preventScroll: true })
  }
  backButton.hidden = !label
  backButton.innerHTML = `${icon('left', 14)}<span>${label}</span>`
  backButton.title = label && '后退：' + label + '（Esc）'
  backButton.setAttribute('aria-label', '后退：' + label)
}
// On the whole bike the labels name the six systems, then the main parts,
// then go off. Inside a group or detail scene they simply turn on and off.
el('#labels').onclick = () => {
  if (state.selected || state.detail) state.labels = !state.labels
  else if (!state.labels) [state.labels, state.partLabels] = [true, false]
  else if (!state.partLabels) state.partLabels = true
  else state.labels = false
  notify('labels')
}
function labelMode() {
  const button = el('#labels')
  const visibleMode = state.selected ? 'detail' : state.partLabels ? 'parts' : 'systems'
  const mode = state.labels ? visibleMode : 'off'
  const label = {
    systems: '标注：六大系统 · 点击改为标注零件',
    parts: '标注：主要零件 · 点击关闭标注',
    detail: '标注：部件 · 点击关闭标注',
    off: state.selected ? '标注已关闭 · 点击标注零件' : '标注已关闭 · 点击标注六大系统',
  }[mode]
  button.dataset.mode = mode
  button.setAttribute('aria-pressed', String(state.labels))
  button.setAttribute('aria-label', label)
  button.title = label
}
// The drawing can take the whole width; the choice is kept in this browser.
function widen(on: boolean) {
  document.body.classList.toggle('wide', on)
  const button = el('#wide')
  button.setAttribute('aria-pressed', String(on))
  const label = on ? '展开两侧面板' : '收起两侧面板'
  button.setAttribute('aria-label', label)
  button.title = label
}
widen(readPreference('wide') === '1')
el('#wide').onclick = () => {
  const on = !document.body.classList.contains('wide')
  widen(on)
  savePreference('wide', on ? '1' : '0')
}

// The open group of the build summary; the phone sheet always shows one.
let editing = ''
// Which face of a selected part's panel shows: its profile or its build options.
let tab = 'info'
function showSection() {
  const open = editing || (mobile.matches ? 'frameset' : '')
  for (const section of panel.querySelectorAll<HTMLElement>('[data-section]')) {
    section.classList.toggle('active', section.dataset.section === open)
    section.querySelector('.kit-head')?.setAttribute('aria-expanded', String(section.dataset.section === open))
  }
  for (const button of panel.querySelectorAll<HTMLElement>('.kit-nav button'))
    button.setAttribute('aria-pressed', String(button.dataset.config === open))
  const tabs = panel.querySelector('.pane-tabs')
  const current = tabs ? tab : 'info'
  for (const button of panel.querySelectorAll<HTMLElement>('.pane-tabs [data-tab]'))
    button.setAttribute('aria-selected', String(button.dataset.tab === current))
  for (const pane of panel.querySelectorAll<HTMLElement>('[data-pane]'))
    pane.hidden = pane.dataset.pane !== current
  panel.classList.toggle('home', !state.selected)
  // The contents bar belongs to the profile face, and sections scroll into
  // view below the pinned head.
  const nav = panel.querySelector<HTMLElement>('.dossier-nav')
  if (nav) nav.hidden = current !== 'info'
  panel.style.setProperty('--head', (panel.querySelector<HTMLElement>('.panel-head')?.offsetHeight ?? 0) + 'px')
  syncSheet()
}

// Bring a profile section, or one row of its tier ladder, into view. The
// panel may be folded away on a phone or in the wide drawing.
function showPanel() {
  if (mobile.matches) setSheet(true)
  else if (document.body.classList.contains('wide')) widen(false)
}
function jumpTo(section: string) {
  const target = panel.querySelector<HTMLElement>('#dossier-' + section)
  if (!target) return
  showPanel()
  target.scrollIntoView({ block: 'start', behavior: reduced.matches ? 'auto' : 'smooth' })
}
function revealRow(key: string) {
  const row = panel.querySelector<HTMLElement>(`[data-ladder-row="${key}"]`)
  if (!row) return
  showPanel()
  row.scrollIntoView({ block: 'center' })
  row.classList.remove('flash')
  void row.offsetWidth
  row.classList.add('flash')
  row.focus({ preventScroll: true })
}

function applyBuild(field: string, value: string) {
  const next = choose(field, value)
  if (next.groupset !== build.groupset || field === 'reset') {
    state.freehub = hubFreehubs.find((type) => type === next.groupset.driver) ?? 'HG'
  }
  // Keep the selected wheel and the configuration tab when changing the
  // brake in a close-up. Otherwise the previous part forces a comparison.
  if (field === 'brake' || next.brake !== build.brake) {
    if (state.brakeView) {
      state.selected = catalog.get(calipers[next.brake])
      state.mounted = true
    }
    if (state.selected && Object.values(brakeLines).includes(state.selected.id))
      state.selected = catalog.get(brakeLines[next.brake])
  }
  saveBuild(next)
  notify('build')
}

function changeBuild(control: HTMLButtonElement | HTMLSelectElement) {
  const field = control.dataset.build!
  applyBuild(field, control.value)
  const selector =
    control instanceof HTMLButtonElement && control.value
      ? `[data-build="${field}"][value="${control.value}"]`
      : `[data-build="${field}"]`
  // A control can appear on both faces of the panel; keep focus on the shown one.
  const shown = [...panel.querySelectorAll<HTMLElement>(selector)].find((c) => c.offsetParent)
  shown?.focus({ preventScroll: true })
}
panel.onchange = (event) => {
  const select = event.target
  if (select instanceof HTMLSelectElement && select.dataset.build) changeBuild(select)
}

function updateSearch() {
  list.innerHTML = results(search.value)
  list.hidden = false
}

let page = pages[0]
interface ReferenceView {
  navigate(request: string): void
  syncBuild(): void
  dispose?(): void
}
let pageView: ReferenceView | void

// Defer the solver and UI as well as the model. A detached placeholder
// identifies a visit that ended before its module arrived.
function openCadence(root: HTMLElement): ReferenceView {
  const pending = document.createElement('div')
  pending.className = 'library-page'
  root.replaceChildren(pending)
  let lab: ReferenceView | undefined
  async function open() {
    pending.textContent = '正在载入传动实验室…'
    let module
    try {
      module = await import('./ui/cadence')
    } catch (error) {
      if (!pending.isConnected) return
      console.warn('Cannot open Cadence Lab', error)
      pending.innerHTML = '传动实验室未能载入。<button class="library-link">重试</button> <button data-return>返回图鉴</button>'
      pending.querySelector('button')!.onclick = open
      return
    }
    if (pending.isConnected) lab = module.showCadence(root)
  }
  void open()
  return {
    navigate: (request) => lab?.navigate(request),
    syncBuild: () => lab?.syncBuild(),
    dispose() {
      pending.remove()
      lab?.dispose?.()
    },
  }
}

function closeReference() {
  closeCompare()
  pageView?.dispose?.()
  pageView = undefined
}

function navigation() {
  el('#path').innerHTML = library.hidden
    ? breadcrumb()
    : `<button data-id="">整车</button>${icon('right', 12)}<span>${page.label}</span>`
  // On the glossary page the left column becomes its index of terms.
  treeNav.innerHTML = !library.hidden && page.key === 'glossary' ? glossaryIndex() : tree(expanded, !library.hidden)
  for (const entry of document.querySelectorAll<HTMLElement>('.library-entry')) {
    const current = !library.hidden && entry.dataset[page.key] !== undefined
    if (current) entry.setAttribute('aria-current', 'page')
    else entry.removeAttribute('aria-current')
  }
}

function returnToBike() {
  closeReference()
  library.hidden = true
  navigation()
  if (mobile.matches) return el('#menu').focus()
  if (getComputedStyle(directory).visibility === 'hidden') return el('#wide').focus()
  // A collapsed branch omits its children. Keep it closed and focus the
  // nearest visible ancestor, using the shared row for all hub designs.
  for (const part of [...state.path].reverse()) {
    const id = hubOwner(part.id) ? 'hub' : part.id
    const entry = treeNav.querySelector<HTMLButtonElement>(`[data-id="${id}"]`)
    if (entry) return entry.focus()
  }
  el('#tree .home').focus()
}
search.oninput = search.onfocus = updateSearch
document.addEventListener('click', (event) => {
  const target = event.target as Element
  // The guide's own buttons close it through its forms.
  if (target.closest('#guide')) return
  if (!target.closest('.search')) list.hidden = true
  const button = target.closest('button')
  if (!button) return
  const data = button.dataset
  // A term in the glossary index or a related-term link: stay on the page.
  if (data.termJump) {
    drawer(false)
    jumpToTerm(data.termJump, data.from ?? '')
    return
  }
  const nextPage = pages.find((item) => data[item.key] !== undefined)
  if (nextPage) {
    drawer(false)
    search.value = ''
    list.hidden = true
    const request = data[nextPage.key]!
    // Searching within the current Tips visit should not discard a checklist
    // or a measurement. Returning from the bike starts a fresh visit.
    if (!library.hidden && nextPage === page && pageView) {
      pageView.navigate(request)
      return
    }
    closeReference()
    library.hidden = false
    library.scrollTop = 0
    library.style.removeProperty('scroll-padding-top')
    page = nextPage
    navigation()
    // The underlying selection also survives a detour through other pages.
    // Only the rim profile's own action requests one particular wheel.
    const fromRim = data.tips === 'valve-length' && panel.contains(button) && state.selected?.id === 'rim'
    pageView = fromRim ? showTips(library, request, state.wheel) : page.show(library, request)
    treeNav.querySelector('[aria-current]')?.scrollIntoView({ block: 'nearest' })
    return
  }
  if (data.return !== undefined) {
    returnToBike()
    return
  }
  // Brand tabs and the table switch of a tier ladder change in place.
  if (ladderClick(button)) return
  // The dossier's contents bar jumps within the open profile.
  if (data.jump && data.id === undefined) {
    jumpTo(data.jump)
    return
  }
  if (data.frame) {
    select('frame')
    applyBuild('frameset', data.frame)
    if (mobile.matches) setSheet(true)
    else if (document.body.classList.contains('wide')) widen(false)
    return
  }
  if (data.chain) {
    const chain = chainType(data.chain)
    if (chain) chooseChain(chain)
    if (target.closest('#panel'))
      panel.querySelector<HTMLElement>(`[data-chain="${data.chain}"]`)?.focus({ preventScroll: true })
    return
  }
  if (data.rotor) {
    const rotor = rotorOption(data.rotor)
    if (rotor) chooseRotor(rotor)
    // The panel is rebuilt; keep focus on the same entry for keyboard users.
    if (target.closest('#panel'))
      panel.querySelector<HTMLElement>(`[data-rotor="${data.rotor}"]`)?.focus({ preventScroll: true })
    return
  }
  if (data.exploded) {
    // From a reference page, go straight to the part's exploded view.
    openExploded(data.exploded)
    return
  }
  if (data.explode !== undefined) {
    explode()
    return
  }
  if (data.open) {
    // A row's own explode button: lift the part or group out, then open it.
    if (state.selected?.id !== data.open) select(data.open)
    explode()
    if (!mobile.matches)
      el<HTMLButtonElement>(`#tree [data-id="${data.open}"]`)?.focus({ preventScroll: true })
    return
  }
  if (data.tab) {
    tab = data.tab
    showSection()
    // The collapsed phone sheet offers both faces of the overview as buttons.
    if (mobile.matches && button.closest('.quick-build')) {
      setSheet(true)
      panel.scrollTop = 0
    }
    panel.querySelector<HTMLElement>(`.pane-tabs [data-tab="${tab}"]`)?.focus({ preventScroll: true })
    return
  }
  if (data.branch) {
    if (expanded.has(data.branch)) expanded.delete(data.branch)
    else expanded.add(data.branch)
    treeNav.innerHTML = tree(expanded, !library.hidden)
    el<HTMLButtonElement>(`#tree [data-branch="${data.branch}"]`).focus({ preventScroll: true })
    return
  }
  if (data.cog !== undefined) {
    const index = Number(data.cog)
    if (state.cog === index) select('cassette', true)
    else select('cassette-sprockets', false, index)
    mechanism.querySelector<HTMLButtonElement>(`[data-cog="${index}"]`)?.focus()
    return
  }
  if (data.wheel === 'front' || data.wheel === 'rear') {
    state.wheel = data.wheel
    notify(state.detail ? 'build' : 'mechanism')
    mechanism.querySelector<HTMLButtonElement>(`[data-wheel="${data.wheel}"]`)?.focus()
    return
  }
  if (data.mount !== undefined) {
    stop()
    if (state.amount) {
      state.amount = 0
      state.mounted = true
    } else state.mounted = !state.mounted
    notify('mechanism')
    mechanism.querySelector<HTMLButtonElement>('[data-mount]')?.focus()
    return
  }
  if (data.build) {
    changeBuild(button)
    return
  }
  if (data.config) {
    // On the desktop summary a second click on an open group folds it again.
    const fold = !mobile.matches && !state.selected && button.classList.contains('kit-head')
    editing = fold && editing === data.config ? '' : data.config
    if (state.selected) select('')
    // Build options live on the overview's second tab.
    tab = 'config'
    showSection()
    if (!editing) return
    if (mobile.matches) {
      setSheet(true)
      panel.scrollTop = 0
    } else {
      const section = panel.querySelector<HTMLElement>(`[data-section="${editing}"]`)!
      section.scrollIntoView({ block: 'nearest' })
      const head = section.querySelector<HTMLElement>('.kit-head')
      if (button.classList.contains('kit-head')) head?.focus({ preventScroll: true })
      else
        section
          .querySelector<HTMLElement>('.kit-body select, .kit-body button')
          ?.focus({ preventScroll: true })
    }
    return
  }
  if (data.id !== undefined || data.enter) {
    const id = data.enter ?? data.id ?? ''
    // The selection listener replaces the tree, detaching the original button.
    const inTree = target.closest('#tree')
    if (data.ladder) prepareRow(id, data.ladder)
    select(id, Boolean(data.enter), undefined, hubSystem(data.system))
    // A model number from search lands on its row in the part's tier ladder.
    if (data.ladder) revealRow(data.ladder)
    else if (data.jump) jumpTo(data.jump)
    if (data.chart) {
      // Search opens the chart for reference without changing the assembled bike.
      // The configuration tab also contains a copy for the selected brand.
      const chart = panel.querySelector<HTMLAnchorElement>(`[data-pane="info"] [data-chart="${data.chart}"] a`)!
      chart.closest('details')!.open = true
      // Reveal the result without changing the saved panel preference.
      if (mobile.matches) setSheet(true)
      else if (document.body.classList.contains('wide')) widen(false)
      chart.focus({ preventScroll: true })
      // During expansion the narrow column wraps the table into extra lines.
      // Center the final row only if the visitor is still on this result.
      const center = () => {
        if (document.activeElement === chart) chart.scrollIntoView({ block: 'center' })
      }
      const resize = el('#app')
        .getAnimations()
        .find(
          (motion) =>
            motion instanceof CSSTransition && motion.transitionProperty === 'grid-template-columns',
        )
      if (resize) resize.addEventListener('finish', center, { once: true })
      else center()
    }
    if (inTree && !mobile.matches) el<HTMLButtonElement>(`#tree [data-id="${id}"]`).focus()
    if (button.classList.contains('equation'))
      mechanism.querySelector<HTMLButtonElement>('.equation')?.focus()
  }
  if (data.clip) {
    state.reveal = 0
    stop()
    if (state.hubDetail) {
      activateHubClip(data.clip)
      mechanism.querySelector<HTMLButtonElement>(`[data-clip="${data.clip}"]`)?.focus()
      return
    }
    state.clip = state.clip === data.clip ? '' : data.clip
    state.amount = 0
    notify('mechanism')
  }
  if (state.hubDetail) handleHubButton(button)
})
mechanism.oninput = (event) => {
  const input = event.target
  if (input instanceof HTMLInputElement && input.hasAttribute('data-hub-phase'))
    setHubPhase(input.valueAsNumber)
}
mechanism.onchange = (event) => {
  const input = event.target
  if (!(input instanceof HTMLSelectElement)) return
  if (input.hasAttribute('data-chain-type')) {
    const chain = chainType(input.value)
    if (chain) chooseChain(chain)
    mechanism.querySelector<HTMLSelectElement>('[data-chain-type]')?.focus()
    return
  }
  if (input.hasAttribute('data-pedal-system')) {
    state.pedalSystem = input.value === 'speedplay' ? 'speedplay' : 'three-bolt'
    // A different GLB: reload the scene the same way a build change does.
    notify('build')
    mechanism.querySelector<HTMLSelectElement>('[data-pedal-system]')?.focus()
    return
  }
  if (input.hasAttribute('data-rotor-type')) {
    const rotor = rotorOption(input.value)
    if (rotor) chooseRotor(rotor)
    mechanism.querySelector<HTMLSelectElement>('[data-rotor-type]')?.focus()
    return
  }
  if (input.hasAttribute('data-hub-system')) {
    const design = hubSystem(input.value)
    if (design) select(design.owner, true, undefined, design)
    mechanism.querySelector<HTMLSelectElement>('[data-hub-system]')?.focus()
    return
  }
  if (!input.hasAttribute('data-hub-freehub')) return
  const freehub = hubFreehubs.find((kind) => kind === input.value)
  if (!freehub || freehub === state.freehub) return
  state.freehub = freehub
  notify('variant')
  mechanism.querySelector<HTMLSelectElement>('[data-hub-freehub]')?.focus()
}
document.addEventListener('keydown', (e) => {
  // Native dialogs handle Escape before it can navigate away from a page.
  if (guideDialog.open || library.querySelector('dialog[open]')) return
  if (e.key === 'Escape') {
    if (!library.hidden && !directory.classList.contains('visible') && list.hidden) {
      returnToBike()
      return
    }
    // With nothing open to dismiss, Escape steps back like a click on empty space.
    const open =
      directory.classList.contains('visible') ||
      !list.hidden ||
      sheetOpen() ||
      e.target === search
    if (!open && library.hidden) back()
    drawer(false)
    list.hidden = true
    search.blur()
    setSheet(false)
    return
  }
  if (e.key === '/' && !(e.target instanceof HTMLInputElement)) {
    e.preventDefault()
    const field = library.querySelector<HTMLInputElement>('input[type=search]')
    if (library.hidden || !field) search.focus()
    else field.focus()
    return
  }
  const key = e.key
  if (e.target === search && key === 'Enter') {
    // Opening a hit can focus a summary. Don't let the same Enter key
    // activate it again and collapse the answer we just revealed.
    if (e.isComposing) return
    e.preventDefault()
    list.querySelector('button')?.click()
    search.blur()
    return
  }
  const target = e.target as HTMLElement
  const area = target.closest('#tree,.search')
  if (!area) return
  // The name and its disclosure button occupy one row for up/down navigation.
  const entries = [
    ...area.querySelectorAll<HTMLButtonElement>(
      'button[data-id], button[data-enter], button[data-library], button[data-glossary], button[data-tips], button[data-cadence], button[data-frame], button[data-rotor], button[data-chain]',
    ),
  ]
  const i = entries.findIndex(
    (entry) =>
      entry === target || (target.dataset.branch && entry.dataset.id === target.dataset.branch),
  )
  if (key === 'ArrowDown' || key === 'ArrowUp') {
    e.preventDefault()
    entries[i + (key === 'ArrowDown' ? 1 : -1)]?.focus()
  }
  if (area.id === 'tree' && i >= 0) {
    if (target.dataset.branch) {
      if (key === 'ArrowLeft' && expanded.has(target.dataset.branch)) target.click()
      if (key === 'ArrowRight' && !expanded.has(target.dataset.branch)) target.click()
      return
    }
    if (key === 'ArrowRight') entries[i].click()
    if (key === 'ArrowLeft') {
      const p = state.path.at(-2)
      select(p?.id ?? '')
      el<HTMLButtonElement>('#tree [aria-current]')?.focus()
    }
  }
})

function updateAmount() {
  const percent = Math.round(state.amount * 100)
  if (!tween || tween.duration() > 0.3) slider.value = String(percent)
  const value = percent + '%'
  if (amountOutput.textContent !== value) {
    slider.style.setProperty('--t', value)
    amountOutput.textContent = value
  }
  const label = stage()
  if (level.textContent !== label) {
    level.textContent = label
    level.hidden = !label
  }
  if (!tween) updateDemo(false)
  updateBack()
  // The touch hint shows only on the assembled bike, before anything is opened.
  el('.dock').classList.toggle('home', !state.selected && !state.amount)
  const shortcut = treeNav.querySelector<HTMLElement>('.row.current .row-open')
  if (shortcut) {
    const hide = !explodable()
    if (shortcut.hidden !== hide) shortcut.hidden = hide
  }
  const mount = mechanism.querySelector('[data-mount]')
  if (mount) mount.setAttribute('aria-pressed', String(state.mounted && state.amount === 0))
  if (!poster.hidden && document.body.classList.contains('static')) {
    const src = previewUrl(state.preview)
    if (poster.getAttribute('src') !== src) poster.src = src
  }
}

subscribe((change) => {
  if (change === 'hub-phase') {
    updateHubPanel(mechanism)
    return
  }
  // Slider input and automatic playback leave the profile and title intact.
  if (change === 'scrub') return updateAmount()
  if (change === 'labels') return labelMode()
  if (change === 'select') {
    closeReference()
    library.hidden = true
    stop()
    drawer(false)
    search.blur()
    search.value = ''
    list.hidden = true
    setSheet(false)
    // Navigation reveals the selection. Toggling a branch alone must not reset the viewer.
    expanded = new Set(state.path.map((part) => part.id))
    tab = 'info'
    if (state.hubDetail) expanded.add('hub')
  }
  if (
    change === 'select' ||
    change === 'build' ||
    change === 'restore' ||
    (state.rotorDetail && change === 'variant') ||
    (state.hubOverview && change === 'mechanism')
  ) {
    navigation()
    if (change === 'select') el('#tree [aria-current]')?.scrollIntoView({ block: 'nearest' })
  }
  if (change === 'restore')
    state.freehub = hubFreehubs.find((type) => type === build.groupset.driver) ?? 'HG'
  if (!library.hidden && (change === 'restore' || change === 'build')) pageView?.syncBuild()
  // Without the viewer, the still image shows the opened state directly.
  if (state.reveal && document.body.classList.contains('static')) {
    state.amount = state.reveal
    state.reveal = 0
  }
  if (
    change === 'select' ||
    change === 'build' ||
    change === 'restore' ||
    (state.hubDetail && change === 'variant') ||
    (state.rotorDetail && change === 'variant') ||
    (state.chainDetail && change === 'variant') ||
    (state.brakeView && change === 'mechanism') ||
    (state.hubOverview && change === 'mechanism')
  ) {
    const scroll = change === 'select' ? 0 : panel.scrollTop
    panel.innerHTML = infoPanel()
    showSection()
    panel.scrollTop = scroll
    if (sheetOpen()) setSheet(true)
  }
  mechanism.innerHTML = mechanismPanel()
  if (state.hubDetail) updateHubPanel(mechanism)
  labelMode()
  updateAmount()
  // The title names what is in view; the chip beside it says whether it is
  // lifted out, opened, or a close-up model.
  const shown = state.selected
  el('#title').textContent =
    state.hubDetail && shown === state.detail
      ? state.hub.system.label
      : shown
        ? state.hubOverview && state.wheel === 'front'
          ? '前花鼓'
          : partName(shown)
        : '整车视图'
  poster.alt = (state.detail ? partName(state.detail) : '整车') + '渲染预览'
})
state.freehub = hubFreehubs.find((type) => type === build.groupset.driver) ?? 'HG'
notify('select')
const drawing = el('#drawing')
const status = el('#status')
const canvas = document.createElement('canvas')
if (canvas.getContext('webgl2', { antialias: true, alpha: true })) {
  preloadBike()
  guide.first()
  const { startViewer } = await import('./scene/viewer')
  startViewer(drawing, canvas, status)
} else {
  document.body.classList.add('static')
  status.textContent = '静态预览 · 此设备未启用 WebGL 2'
}
