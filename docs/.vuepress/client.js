import { defineClientConfig } from 'vuepress/client'
import EnglishHome from './components/EnglishHome.vue'
import Feedback from './gallery/Feedback.vue'
import JapaneseHome from './components/JapaneseHome.vue'
import GalleryArticles from './gallery/GalleryArticles.vue'
import GalleryCategory from './gallery/GalleryCategory.vue'
import GalleryLayout from './gallery/GalleryLayout.vue'
import GalleryNotFound from './gallery/GalleryNotFound.vue'
import GalleryTag from './gallery/GalleryTag.vue'
import GalleryTimeline from './gallery/GalleryTimeline.vue'
import { watchReading } from './reading.js'

export default defineClientConfig({
  enhance({ app, router }) {
    app.component('EnglishHome', EnglishHome)
    app.component('JapaneseHome', JapaneseHome)
    if (typeof window !== 'undefined') {
      watchReading(router)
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
