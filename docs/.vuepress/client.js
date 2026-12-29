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
import { ownArt } from './gallery/page-art.js'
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

// The other pages' own pictures are too many to fetch ahead: each is asked for when a link to its page
// is pointed at (or touched), a moment before the page is turned.
const asked = new Set()
function warm(event) {
  const link = event.target.closest?.('a[href]')
  if (!link || link.origin !== location.origin) return
  const art = ownArt(link.pathname)
  if (!art || asked.has(art.img)) return
  asked.add(art.img)
  new Image().src = withBase(art.img)
}

export default defineClientConfig({
  enhance({ app, router }) {
    app.component('EnglishHome', EnglishHome)
    app.component('JapaneseHome', JapaneseHome)
    if (typeof window !== 'undefined') {
      watchReading(router)
      turnPages(router)
      addEventListener('pointerover', warm, { passive: true })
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
