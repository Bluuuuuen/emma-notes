import { defineClientConfig } from 'vuepress/client'
import EnglishHome from './components/EnglishHome.vue'
import Article from './layouts/Article.vue'
import Category from './layouts/Category.vue'
import Tag from './layouts/Tag.vue'
import Timeline from './layouts/Timeline.vue'

export default defineClientConfig({
  enhance({ app }) {
    app.component('EnglishHome', EnglishHome)
  },
  // we provide some blog layouts
  layouts: {
    Article,
    Category,
    Tag,
    Timeline,
  },
})
