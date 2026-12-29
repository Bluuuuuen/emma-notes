import { defineClientConfig, withBase } from 'vuepress/client'
import EnglishHome from './components/EnglishHome.vue'
import Feedback from './gallery/Feedback.vue'
import JapaneseHome from './components/JapaneseHome.vue'
import GalleryArticles from './gallery/GalleryArticles.vue'
import GalleryCategory from './gallery/GalleryCategory.vue'
import GalleryLayout from './gallery/GalleryLayout.vue'
import GalleryNotFound from './gallery/GalleryNotFound.vue'
import GalleryTag from './gallery/GalleryTag.vue'
import GalleryTimeline from './gallery/GalleryTimeline.vue'
import { PAINTINGS } from './gallery/kinds.js'
import { watchReading } from './reading.js'
import { turnPages } from './turning.js'

// The paintings come first. The Chinese web font (1–3 MB a page) is asked for only when the page and its
// painting are in; then the other pages' paintings are fetched one at a time, so that turning to them does
// not mean waiting. Plain Image() requests, because Safari ignores <link rel="prefetch">.
const FONT = 'https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;500;600&display=swap'
// the six prints of the Japanese page (see JapaneseHome.vue)
const PRINTS = ['DP121524', 'DP121472', 'DP121510', 'DP130156', 'DP121555', 'DP121473'].map((id) => `/art/${id}.jpg`)
// the six small details on the home page (see GalleryHome.vue)
const DETAILS = ['words', 'write', 'shows', 'listen', 'translate', 'play'].map((name) => `/gallery/v-${name}.jpg`)

function afterPainting() {
  document.head.append(Object.assign(document.createElement('link'), { rel: 'stylesheet', href: FONT }))
  if (navigator.connection?.saveData) return
  const paintings = Object.values(PAINTINGS).flatMap((p) => [p.img, p.back?.img]).filter(Boolean)
  const queue = ['/window/art-f515052b.webp', ...DETAILS, ...paintings, ...PRINTS]
  const next = () => {
    const src = queue.shift()
    if (!src) return
    const image = new Image()
    image.onload = image.onerror = next
    image.src = withBase(src)
  }
  setTimeout(next, 3000)
}

// Without a network the site shows offline.html (see public/sw.js). A turn of page inside the site asks for
// no new document, so when there is no network it is made into an ordinary page load.
function watchNetwork(router) {
  if (!navigator.serviceWorker || __VUEPRESS_DEV__) return
  const register = () => navigator.serviceWorker.register(withBase('/sw.js')).catch(() => {})
  if (document.readyState === 'complete') register()
  else addEventListener('load', register, { once: true })
  router.beforeEach((to, from) => {
    if (navigator.onLine || !navigator.serviceWorker.controller || !from.matched.length || to.path === from.path) return
    // going back, the address has already changed: load it again; going on, go there
    const url = new URL(withBase(to.fullPath), location.origin)
    if (decodeURI(url.pathname) === decodeURI(location.pathname)) location.reload()
    else location.assign(url)
    return new Promise(() => {})
  })
}

// One count per page opened, sent to our own feedback server: the path only, nothing about the visitor.
// The Japanese lesson pages are plain files outside the app; sw.js counts those.
function countVisits(router) {
  if (location.hostname !== 'emmanotes.fyi') return
  router.afterEach((to, from) => {
    if (from.matched.length && to.path === from.path) return
    navigator.sendBeacon?.('https://feedback.emmanotes.fyi/visit', new URL(withBase(to.path), location.origin).pathname)
  })
}

export default defineClientConfig({
  enhance({ app, router }) {
    app.component('EnglishHome', EnglishHome)
    app.component('JapaneseHome', JapaneseHome)
    if (typeof window !== 'undefined') {
      watchReading(router)
      countVisits(router)
      turnPages(router)
      watchNetwork(router)
      if (document.readyState === 'complete') afterPainting()
      else addEventListener('load', afterPainting, { once: true })
    }
  },
  rootComponents: [Feedback],
  layouts: {
    Layout: GalleryLayout,
    NotFound: GalleryNotFound,
    Article: GalleryArticles,
    Category: GalleryCategory,
    Tag: GalleryTag,
    Timeline: GalleryTimeline,
  },
})
