import { build } from '../state/build'
import { chains, kitChain } from '../state/chains'
import { state } from '../state/store'
import { icon } from './icons'

export function currentChain() {
  return state.chainDetail ? state.chain : kitChain(build.groupset.id)
}

export function chainSpecs() {
  const chain = currentChain()
  return [
    { label: '示例', value: chain.brand + ' ' + chain.model },
    { label: '速别', value: chain.speeds },
    { label: '销钉', value: chain.pin },
    { label: '接头', value: chain.link },
    { label: '节距', value: '½″，约 12.7 mm' },
  ]
}

export function chainSummary() {
  const chain = currentChain()
  return chain.label + ' · ' + chain.note + '。'
}

export function chainSource() {
  const chain = currentChain()
  return `<a class="hub-source" target="_blank" rel="noopener" href="${chain.source}">${chain.sourceName} ↗</a>`
}

export function chainComparison() {
  const current = currentChain()
  const fitted = kitChain(build.groupset.id)
  return `<div class="hub-catalog chain-catalog">
    <h3>链条结构对照</h3>
    ${chains
      .map(
        (item) => `<button data-chain="${item.id}" aria-pressed="${state.chainDetail && item === current}">
      ${icon('chain', 20)}<span>${item.brand === '通用' ? item.model : item.brand + ' ' + item.model}<small>${item.label}${item === fitted ? ' · 当前套件' : ''}</small></span>
      ${icon(item === current && state.chainDetail ? 'layers' : 'right', 14)}</button>`,
      )
      .join('')}
    <p>选择只切换教学模型，整车链条随套件更换。</p>
    <details><summary>怎样区分</summary>
      <p>Shimano HYPERGLIDE+ 链条的内板下缘加长，帮助链条保持在齿上；DURA-ACE 版本使用中空销。SRAM Flattop 链板一侧边缘平直，把材料移到顶部以便做薄链板，需要 Flattop 专用 PowerLock。11 速 PC-1130 仍是传统 8 字形链板。</p>
      <p>快扣不能跨速别或跨品牌混用。Shimano 说明 SM-CN910-12 只用于其 12 速链条，且不可重复使用。</p>
    </details>
  </div>`
}

export function chainPanel() {
  return `<div class="detail-row rotor-nav">
    <button data-id="chain">${icon('left', 14)} 返回</button>
    <select aria-label="链条型号" data-chain-type>${chains
      .map(
        (item) =>
          `<option value="${item.id}" ${item === state.chain ? 'selected' : ''}>${item.brand === '通用' ? '通用示意' : item.brand + ' · ' + item.label}</option>`,
      )
      .join('')}</select>
  </div>`
}

export function chainResults(query: string) {
  if (!query || query === '链条') return ''
  return chains
    .filter((item) =>
      (item.brand + ' ' + item.model + ' ' + item.label + ' ' + item.link + ' 链条 chain')
        .toLowerCase()
        .includes(query),
    )
    .map(
      (item) =>
        `<button data-chain="${item.id}">${item.brand === '通用' ? item.model : item.brand + ' ' + item.model}<small>链条 · ${item.label}</small></button>`,
    )
    .join('')
}
