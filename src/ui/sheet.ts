// The part sheet docked at the bottom on phones. The page and the viewer both
// open and close it, so the layout classes stay in one place.

const info = () => document.getElementById('info')!

export function sheetOpen() {
  return info().classList.contains('expanded')
}

export function setSheet(open: boolean) {
  const sheet = info()
  sheet.classList.remove('dragging')
  sheet.style.removeProperty('height')
  sheet.classList.toggle('expanded', open)
  syncSheet()
}

// The open sheet shrinks to leave room for the bike while build options show.
// WebKit does not restyle an ancestor matched through :has() when a
// descendant's class changes, so the shared layout keys off the app itself.
export function syncSheet() {
  const shown = info().querySelector('[data-pane="config"]:not([hidden]) #config')
  document.getElementById('app')!.classList.toggle('sheet-config', sheetOpen() && Boolean(shown))
}

// The handle follows the finger and settles by direction and speed. A short
// tap toggles. Dragging the content itself also works at its scroll edges:
// up from the collapsed summary, down from the top of the open sheet.
export function dragSheet(handle: HTMLElement, panel: HTMLElement, narrow: MediaQueryList) {
  const sheet = info()
  let drag: { y: number; height: number; was: boolean; moved: boolean; v: number; t: number } | undefined
  const begin = (y: number, t: number) => {
    drag = { y, height: sheet.getBoundingClientRect().height, was: sheetOpen(), moved: false, v: 0, t }
  }
  const move = (y: number, t: number) => {
    if (!drag) return
    const dy = y - drag.y
    if (!drag.moved && Math.abs(dy) < 6) return
    drag.moved = true
    sheet.classList.add('dragging')
    const height = Math.min(innerHeight * 0.88, Math.max(56, drag.height - dy))
    // Growth speed of the last movement, in px/ms, so a flick counts more than the distance.
    const previous = parseFloat(sheet.style.height) || drag.height
    drag.v = (height - previous) / Math.max(1, t - drag.t)
    drag.t = t
    sheet.style.height = height + 'px'
  }
  const end = (y: number, tap: boolean) => {
    if (!drag) return
    const { was, moved, v } = drag
    const dy = y - drag.y
    drag = undefined
    if (!moved) {
      if (tap) setSheet(!was)
      return
    }
    setSheet(Math.abs(v) > 0.35 ? v > 0 : Math.abs(dy) > 48 ? dy < 0 : was)
  }
  handle.onpointerdown = (e) => {
    handle.setPointerCapture(e.pointerId)
    begin(e.clientY, e.timeStamp)
  }
  handle.onpointermove = (e) => move(e.clientY, e.timeStamp)
  handle.onpointerup = (e) => end(e.clientY, true)
  handle.onpointercancel = (e) => end(e.clientY, false)
  // Keyboard activation has no pointer sequence.
  handle.onclick = (e) => {
    if (!e.detail) setSheet(!sheetOpen())
  }

  // Content drags use touch events: the panel keeps native scrolling, and
  // the sheet takes over only once the scroll has nowhere left to go.
  let start: { x: number; y: number; top: number } | undefined
  panel.addEventListener(
    'touchstart',
    (e) => {
      if (!narrow.matches || e.touches.length > 1) return (start = undefined)
      const touch = e.touches[0]
      start = { x: touch.clientX, y: touch.clientY, top: panel.scrollTop }
      if ((e.target as Element).closest('select,input,.kit-nav,.parts')) start = undefined
    },
    { passive: true },
  )
  panel.addEventListener(
    'touchmove',
    (e) => {
      if (!start) return
      const touch = e.touches[0]
      const dx = touch.clientX - start.x
      const dy = touch.clientY - start.y
      const open = sheetOpen()
      if (!drag) {
        if (Math.abs(dy) < 10 || Math.abs(dx) > Math.abs(dy)) return
        const pull = open ? dy > 0 && start.top <= 0 && panel.scrollTop <= 0 : dy < 0
        if (!pull) return (start = undefined)
        begin(start.y, e.timeStamp)
      }
      e.preventDefault()
      move(touch.clientY, e.timeStamp)
    },
    { passive: false },
  )
  const finish = (e: TouchEvent) => {
    if (!start) return
    start = undefined
    if (drag) end(e.changedTouches[0].clientY, false)
  }
  panel.addEventListener('touchend', finish)
  panel.addEventListener('touchcancel', finish)
}
