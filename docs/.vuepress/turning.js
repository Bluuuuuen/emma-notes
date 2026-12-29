// Turning from one page to another: the screen being left dissolves into the next one (View Transitions:
// Safari 18+, Chrome, Firefox 144+; older browsers change pages at once). A picture still on its way when
// the page is turned fades in as it arrives, instead of popping up.
import { nextTick } from 'vue'

const PICTURES = '.gx-plate img, .gx-entry img, .ja-col img'

function fadeLatePictures() {
  for (const img of document.querySelectorAll(PICTURES)) {
    if (img.complete) continue
    img.classList.add('gx-late')
    const arrive = () => img.classList.replace('gx-late', 'gx-arrived')
    img.addEventListener('load', arrive, { once: true })
    img.addEventListener('error', arrive, { once: true })
  }
}

export function turnPages(router) {
  const holding = [] // the transitions still showing the old screen
  let swiped = false
  // a swipe back in Safari has already moved the screen; a second effect on top of it would flicker
  addEventListener('popstate', (event) => { swiped = !!event.hasUAVisualTransition }, true)

  // VuePress's own guard has run by now, so the next page's code is already here
  router.beforeResolve((to, from) => {
    if (to.path === from.path || !from.matched.length || swiped || !document.startViewTransition) return
    return new Promise((proceed) => {
      const turn = document.startViewTransition(() => new Promise((done) => {
        holding.push(done)
        setTimeout(done, 800) // never hold the screen for long
        proceed()
      }))
      for (const promise of [turn.ready, turn.finished, turn.updateCallbackDone]) promise.catch(() => {})
      setTimeout(proceed, 500)
    })
  })

  router.afterEach((to, from) => {
    swiped = false
    if (to.path === from.path || !from.matched.length) return
    // once Vue has drawn the new page and the router has scrolled it
    nextTick(() => setTimeout(() => {
      fadeLatePictures()
      holding.splice(0).forEach((done) => done())
    }))
  })
}
