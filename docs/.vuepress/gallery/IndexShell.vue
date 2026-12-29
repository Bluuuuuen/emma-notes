<script setup>
// Shared head of the four index pages: articles, categories, tags, timeline.
// The sections are the only menu; choosing another one leaves the page where it is.
import ParentLayout from '@vuepress/theme-default/layouts/Layout.vue'
import { useBlogCategory } from '@vuepress/plugin-blog/client'
import { computed, onMounted, ref } from 'vue'
import { RouteLink, useRoutePath, useRouter } from 'vuepress/client'
import Plate from './Plate.vue'
import { CATEGORY_KIND, KIND_NAME } from './kinds.js'
import { ownArt } from './page-art.js'

defineProps({ en: String, zh: String })
const route = useRoutePath()
const router = useRouter()
const categories = useBlogCategory('category')
const labels = ref(null)
// a different picture for every category, tag and list
const own = computed(() => ownArt(route.value))

const ORDER = ['words', 'write', 'shows', 'play']
const label = (name) => KIND_NAME[CATEGORY_KIND[name]]?.zh ?? name
const entries = computed(() =>
  Object.entries(categories.value.map ?? {}).sort(
    ([a], [b]) => ORDER.indexOf(CATEGORY_KIND[a]) - ORDER.indexOf(CATEGORY_KIND[b]),
  ),
)

const jump = (top, smooth) => window.scrollTo({ top, behavior: smooth ? 'smooth' : 'instant' })
function keepPlace() {
  const y = window.scrollY
  const stop = router.afterEach(() => {
    stop()
    const t0 = performance.now()
    const back = () => {
      jump(y, false)
      if (performance.now() - t0 < 500) requestAnimationFrame(back)
    }
    requestAnimationFrame(back)
  })
}

onMounted(() => { document.documentElement.dataset.gx = 'index' })
</script>

<template>
  <ParentLayout>
    <template #page>
      <main class="vp-page gx gx-index">
        <div class="gx-stage gx-landscape"><Plate kind="index" :own="own" /></div>
        <div class="gx-paper gx-catalogue">
          <header>
            <p class="gx-kicker"><i>{{ en }}</i>{{ zh }}</p>
            <nav ref="labels" class="gx-labels">
              <RouteLink v-for="[name, { items, path }] in entries" :key="name" :to="path" :class="{ on: route === path }" @click="keepPlace">
                {{ label(name) }}<sup>{{ items.length }}</sup>
              </RouteLink>
            </nav>
          </header>
          <slot />
        </div>
      </main>
    </template>
  </ParentLayout>
</template>
