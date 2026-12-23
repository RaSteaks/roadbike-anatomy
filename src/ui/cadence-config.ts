import { build, options } from '../state/build'
import { estimateCircumference, parseTeeth } from '../state/cadence'
import { icon } from './icons'

export function cadenceConfig(button: HTMLButtonElement, apply: () => void) {
  const dialog = document.createElement('dialog')
  dialog.className = 'lab-config'
  dialog.setAttribute('aria-labelledby', 'lab-config-title')
  dialog.innerHTML = `<div class="library-heading">
    <h2 id="lab-config-title">传动配置</h2>
    <button aria-label="取消配置">${icon('close')}</button></div>
    <p>只用于本次实验，保留图鉴中的配车。</p>
    <form novalidate>
      <label>套件预设<select name="preset"><option value="">跟随当前配车</option>
        ${options.groupset.map((kit) => `<option value="${kit.id}">${kit.brand} ${kit.model}</option>`).join('')}
      </select></label>
      <label>牙盘齿数（1–2 片）<input name="rings" autocomplete="off" placeholder="50/34"></label>
      <label>飞轮齿数（1–13 片）<textarea rows="2" name="cogs" autocomplete="off" spellcheck="false" placeholder="11,12,13,14,15,16,17,19,21,24,27,30"></textarea></label>
      <small>用逗号或斜线逐片分隔，自动从大到小排列。</small>
      <label>后轮滚动周长（mm）<input name="circumference" type="number" min="1" max="9999" step="1" inputmode="numeric" required></label>
      <div class="lab-estimate"><span></span><button type="button">恢复估算</button></div>
      <small>可以从气嘴着地处量起，输入带载滚过一整圈的实测距离。</small>
      <p role="alert" hidden></p>
      <div class="lab-form-actions"><button type="reset">恢复当前配车</button>
        <button class="lab-primary" type="submit">应用配置</button></div>
    </form>`
  button.after(dialog)
  const form = dialog.querySelector('form')!
  const preset = form.querySelector('select')!
  const front = form.querySelector<HTMLInputElement>('[name=rings]')!
  const rear = form.querySelector('textarea')!
  const wheel = form.querySelector<HTMLInputElement>('[name=circumference]')!
  const error = form.querySelector<HTMLElement>('[role=alert]')!
  const estimate = form.querySelector<HTMLElement>('.lab-estimate span')!
  const restore = form.querySelector<HTMLButtonElement>('.lab-estimate button')!
  const close = dialog.querySelector('button')!
  let base: typeof build.groupset | undefined
  let rings: number[] | undefined
  let cogs: number[] | undefined
  let measured: number | undefined
  let automatic = true

  // Overrides belong to individual fields. For example, replacing the front
  // rings never detaches the cassette from a pending build or its rollback.
  function current() {
    const kit = base ?? build.groupset
    const mm = measured ?? estimateCircumference(build)
    const custom = rings || cogs
    const name = custom ? '自定义传动' : kit.model
    button.innerHTML = `${icon('adjust', 17)}<span><b>${name}</b>
      <small>${measured === undefined ? '估算' : '实测'}轮周 ${mm} mm</small></span>
      <span>调整配置 ${icon('right', 13)}</span>`
    return {
      kit: {
        rings: rings ?? kit.rings, cogs: cogs ?? kit.cogs,
        pulleys: kit.pulleys, driver: kit.driver,
      },
      mm,
    }
  }

  function resetWheel() {
    automatic = true
    wheel.value = String(estimateCircumference(build))
    error.hidden = true
  }
  close.onclick = () => dialog.close()
  button.onclick = () => {
    const kit = base ?? build.groupset
    preset.value = base?.id ?? ''
    front.value = (rings ?? kit.rings).join('/')
    rear.value = (cogs ?? kit.cogs).join(',')
    automatic = measured === undefined
    wheel.value = String(measured ?? estimateCircumference(build))
    estimate.textContent = `按 ${build.tireWidth}-${build.diameter} 估算约 ${estimateCircumference(build)} mm`
    error.hidden = true
    dialog.showModal()
    preset.focus()
  }
  const selected = () => options.groupset.find((item) => item.id === preset.value)
  preset.onchange = () => {
    const kit = selected() ?? build.groupset
    front.value = kit.rings.join('/')
    rear.value = kit.cogs.join(',')
  }
  wheel.oninput = () => { automatic = false }
  restore.onclick = resetWheel
  form.oninput = () => { error.hidden = true }
  function invalid(field: HTMLInputElement | HTMLTextAreaElement, message: string) {
    field.focus()
    error.textContent = message
    error.hidden = false
  }
  form.onsubmit = (event) => {
    event.preventDefault()
    const nextRings = parseTeeth(front.value, 'rings')
    if (typeof nextRings === 'string') return invalid(front, nextRings)
    const nextCogs = parseTeeth(rear.value, 'cogs')
    if (typeof nextCogs === 'string') return invalid(rear, nextCogs)
    if (!wheel.validity.valid) return invalid(wheel, '轮周请填写 1–9999 之间的整数毫米数。')
    base = selected()
    const kit = base ?? build.groupset
    rings = nextRings.join() === kit.rings.join() ? undefined : nextRings
    cogs = nextCogs.join() === kit.cogs.join() ? undefined : nextCogs
    measured = automatic ? undefined : wheel.valueAsNumber
    dialog.close()
    apply()
  }
  form.onreset = () => {
    base = undefined
    rings = undefined
    cogs = undefined
    measured = undefined
    dialog.close()
    apply()
  }
  return current
}
