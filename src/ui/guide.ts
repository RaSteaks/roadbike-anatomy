import { icon } from './icons'
import { tipsTitle } from '../content/tips'
import { readPreference, savePreference } from '../state/storage'
import './guide.css'

// A short how-to for first-time visitors. It opens once by itself and stays
// one click away behind the header's help button; it never steers the order
// in which people explore the bike.
const seenKey = 'guide'

const step = (n: number, name: string, title: string, text: string) =>
  `<li><span class="guide-step">${icon(name, 20)}<b>${n}</b></span><h3>${title}</h3><p>${text}</p></li>`

const row = (name: string, title: string, text: string) =>
  `<li>${icon(name, 17)}<div><b>${title}</b><span>${text}</span></div></li>`

export const guideMarkup = `
<dialog id="guide" aria-labelledby="guide-title">
  <form method="dialog" class="guide-head">
    <div>
      <h2 id="guide-title">使用说明</h2>
      <p>整车可以随意旋转、拆解，没有固定顺序。记住下面三步就够了。</p>
    </div>
    <button class="tool" value="close" aria-label="关闭使用说明" title="关闭">${icon('close')}</button>
  </form>
  <ol class="guide-steps">
    ${step(1, 'cube', '点一下，跳出', '点整车上的任意部位，它所在的部件或部件组会浮起来，<span class="guide-panel-name"></span>同时显示介绍。')}
    ${step(2, 'layers', '再点一次，拆开', '再点同一处，或点浮标上的「拆开」，就能看到爆炸图和内部结构。')}
    ${step(3, 'reset', '点空白，收回', '点模型外的空白处或左上角的「后退」逐级退回：拆开的部件先合拢，再放回车上<span class="guide-mouse">；按 <kbd>Esc</kbd> 也一样</span>。')}
  </ol>
  <p class="guide-search">${icon('search', 17)}<span>想直接找某个零件？用右上角的搜索<span class="guide-mouse">（按 <kbd>/</kbd>）</span>，零件名、型号和症状都能搜，比如「后拨」「R8150」「变速不准」。</span></p>
  <button type="button" class="guide-expand">查看全部功能 ${icon('right', 14)}</button>
  <section class="guide-more">
    <h3>调整视角</h3>
    <ul class="guide-chips guide-mouse">
      <li><b>拖动</b>旋转</li><li><b>滚轮</b>缩放</li><li><b>右键拖动</b>平移</li><li><b>触控板双指滑动</b>旋转</li>
    </ul>
    <ul class="guide-chips guide-touch">
      <li><b>单指拖动</b>旋转</li><li><b>双指捏合</b>缩放</li><li><b>双指拖动</b>平移</li>
    </ul>
  </section>
  <section class="guide-more">
    <h3>界面上还有</h3>
    <ul class="guide-list">
      ${row('menu', '结构目录', '<span class="guide-mouse">左侧</span><span class="guide-touch">左上角菜单里</span>按系统逐级列出全部零件，行尾的层叠图标可直接拆开。')}
      ${row('search', '搜索', '零件、型号、系列、名词和症状分组列出<span class="guide-mouse">，按 <kbd>/</kbd> 快速聚焦</span>。')}
      ${row('play', '爆炸程度', '底部播放键一键拆散或组装整车，也可以拖动滑块慢慢看。')}
      ${row('tag', '部件标注', '默认标出六大系统。点右上角的标注按钮改看主要零件，再点关闭。<span class="guide-mouse">鼠标悬停或用 Tab 聚焦标注可看作用。</span><span class="guide-touch">轻点名称查看部件档案。</span>')}
      ${row('cube', '部件档案', '<span class="guide-mouse">右侧</span><span class="guide-touch">从底部上拉</span>查看位置、原理、参数和保养；整车总览的「搭配」页可以换车架、套件、车把和轮组。')}
      ${row('groupset', '品牌与档次', '手柄、拨链器、牙盘、飞轮、轮组、车架等零件的档案里，都按品牌列出由入门到旗舰各档差在哪。')}
      ${row('cadence', '传动实验室', '在目录底部或飞轮档案里打开。点选牙盘和飞轮，比较保持踏频或车速时的换挡变化。')}
      ${row('wrench', tipsTitle, '在目录底部按框高查气嘴长度，查阅选配、组装和排故技巧，或逐项完成骑前检查。')}
      ${row('glossary', '名词解释', '「2×12 速」「齿比」「无钩」这类专业名词，在目录底部集中解释，也能直接搜索。')}
      ${row('library', '文档与白皮书', '目录底部汇集厂商资料，可对照阅读。')}
    </ul>
  </section>
  <form method="dialog" class="guide-foot">
    <span>随时点右上角 ${icon('help', 15)} 再次打开</span>
    <button class="guide-start" value="start" autofocus>开始探索 ${icon('arrow', 16)}</button>
  </form>
</dialog>`

export function setupGuide(button: HTMLElement, dialog: HTMLDialogElement, mobile: MediaQueryList) {
  const panelName = () => {
    for (const name of dialog.querySelectorAll('.guide-panel-name'))
      name.textContent = mobile.matches ? '底部档案' : '右侧档案'
  }
  button.onclick = () => {
    panelName()
    dialog.classList.remove('brief')
    dialog.showModal()
  }
  dialog.querySelector<HTMLButtonElement>('.guide-expand')!.onclick = () => {
    dialog.classList.remove('brief')
    dialog.querySelector<HTMLElement>('.guide-more h3')?.scrollIntoView({ block: 'nearest' })
  }
  // A click on the backdrop lands on the dialog element itself, but so does
  // one in the gaps between its sections. Only a point outside its box closes.
  dialog.addEventListener('click', (event) => {
    if (event.target !== dialog) return
    const box = dialog.getBoundingClientRect()
    const { clientX: x, clientY: y } = event
    if (x < box.left || x > box.right || y < box.top || y > box.bottom) dialog.close()
  })
  dialog.addEventListener('close', () => savePreference(seenKey, '1'))
  return {
    // Shown by itself only on a visitor's first 3D session.
    first() {
      if (readPreference(seenKey)) return
      panelName()
      // The first visit gets the three steps; the rest waits behind the help button.
      dialog.classList.add('brief')
      dialog.showModal()
    },
  }
}
