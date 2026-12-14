import { icon } from './icons'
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
    ${step(3, 'reset', '点空白，收回', '点模型外的空白处逐级退回<span class="guide-mouse">，按 <kbd>Esc</kbd> 也一样</span>。')}
  </ol>
  <section>
    <h3>调整视角</h3>
    <ul class="guide-chips guide-mouse">
      <li><b>拖动</b>旋转</li><li><b>滚轮</b>缩放</li><li><b>右键拖动</b>平移</li><li><b>触控板双指滑动</b>旋转</li>
    </ul>
    <ul class="guide-chips guide-touch">
      <li><b>单指拖动</b>旋转</li><li><b>双指捏合</b>缩放</li><li><b>双指拖动</b>平移</li>
    </ul>
  </section>
  <section>
    <h3>界面上还有</h3>
    <ul class="guide-list">
      ${row('menu', '结构目录', '<span class="guide-mouse">左侧</span><span class="guide-touch">左上角菜单里</span>按系统逐级列出全部零件，行尾的层叠图标可直接拆开。')}
      ${row('search', '搜索', '输入零件、系列或品牌名直接跳转<span class="guide-mouse">，按 <kbd>/</kbd> 快速聚焦</span>。')}
      ${row('play', '爆炸程度', '底部播放键一键拆散或组装整车，也可以拖动滑块慢慢看。')}
      ${row('tag', '部件标注', '默认开启，标出每个部件的名称<span class="guide-mouse">和作用；鼠标停在模型上也会提示</span><span class="guide-touch">，点名称看作用</span>。右上角可开关。')}
      ${row('cube', '部件档案', '<span class="guide-mouse">右侧</span><span class="guide-touch">从底部上拉</span>查看介绍、参数，并能更换配置看不同组合装上车的样子。')}
      ${row('groupset', '套件档次', '点开「套件」，档案里按品牌列出由入门到旗舰的各档差别，可直接装到车上对比。')}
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
    dialog.showModal()
  }
  // A click on the backdrop lands on the dialog element itself.
  dialog.addEventListener('click', (event) => {
    if (event.target === dialog) dialog.close()
  })
  dialog.addEventListener('close', () => savePreference(seenKey, '1'))
  return {
    // Shown by itself only on a visitor's first 3D session.
    first() {
      if (readPreference(seenKey)) return
      panelName()
      dialog.showModal()
    },
  }
}
