<script setup>
// One composition per kind of page. The article itself is the unchanged <Content />.
import VPPageMeta from '@theme/VPPageMeta.vue'
import VPPageNav from '@theme/VPPageNav.vue'
import { useBlogCategory } from '@vuepress/plugin-blog/client'
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { Content, RouteLink, onContentUpdated, usePageData, usePageFrontmatter, withBase } from 'vuepress/client'
import Plate from './Plate.vue'
import { KIND_NAME, PAINTINGS, categoryOf, day, plain, short } from './kinds.js'
import { ownArt } from './page-art.js'

const props = defineProps({ kind: { type: String, required: true } })
const page = usePageData()
const frontmatter = usePageFrontmatter()
const categories = useBlogCategory('category')

const art = PAINTINGS[props.kind] ? props.kind : 'index'
const own = ownArt(page.value.path)
const name = KIND_NAME[props.kind]
const isPost = computed(() => decodeURIComponent(page.value.path).startsWith('/posts/'))
const meta = computed(() => [day(frontmatter.value.date), ...[].concat(frontmatter.value.tag ?? [])].filter(Boolean))
const poster = computed(() => {
  const cover = [].concat(frontmatter.value.cover ?? [])[0]
  return cover ? withBase('/' + String(cover).replace(/^\/?(emma-notes\/)?/, '')) : ''
})
// the other posts on the same shelf
const others = computed(() => {
  if (!isPost.value) return []
  const items = categories.value.map?.[categoryOf(frontmatter.value)]?.items ?? []
  return items.filter((item) => item.path !== page.value.path)
})
// the shows in shelf order: the arrows beside the poster step through them, round the ends
const shelf = computed(() => (isPost.value ? categories.value.map?.[categoryOf(frontmatter.value)]?.items ?? [] : []))
const here = computed(() => shelf.value.findIndex((item) => item.path === page.value.path))
const prevShow = computed(() => (shelf.value.length > 1 && here.value >= 0 ? shelf.value[(here.value + shelf.value.length - 1) % shelf.value.length] : null))
const nextShow = computed(() => (shelf.value.length > 1 && here.value >= 0 ? shelf.value[(here.value + 1) % shelf.value.length] : null))
const coverOf = (info) => withBase('/' + String([].concat(info.cover ?? [])[0] ?? '').replace(/^\/?(emma-notes\/)?/, ''))

const body = ref(null)
const headers = ref([])
const query = ref('')
const total = ref(0)
const found = ref(null)

function search() {
  const q = query.value.trim().toLowerCase()
  let n = 0
  body.value?.querySelectorAll('tbody tr').forEach((row) => {
    const hit = !q || row.textContent.toLowerCase().includes(q)
    row.hidden = !hit
    if (hit) n += 1
  })
  found.value = q ? n : null
}
function collect() {
  headers.value = [...(body.value?.querySelectorAll('h2[id]') ?? [])].map((h) => ({ id: h.id, text: h.textContent.trim() }))
  total.value = body.value?.querySelectorAll('tbody tr').length ?? 0
  search()
}
onMounted(() => nextTick(collect))
onContentUpdated(() => nextTick(collect))
watch(query, search)
</script>

<template>
  <main class="vp-page gx" :class="`gx-${kind}`">
    <!-- 查词汇: the scholar's screen as a frieze, the list as a dictionary -->
    <template v-if="kind === 'words'">
      <div class="gx-frieze"><Plate kind="words" :own="own" /></div>
      <div class="gx-paper gx-book">
        <aside class="gx-margin">
          <p class="gx-kicker"><i>{{ name.en }}</i>{{ name.zh }}</p>
          <label class="gx-search">
            <span>查一个词</span>
            <input v-model="query" type="search" placeholder="英文或中文" />
          </label>
          <p v-if="total" class="gx-count">{{ found === null ? `共 ${total} 条` : `找到 ${found} 条` }}</p>
          <nav v-if="headers.length" class="gx-toc" aria-label="本页目录">
            <a v-for="h in headers" :key="h.id" :href="`#${h.id}`">{{ h.text }}</a>
          </nav>
        </aside>
        <article class="gx-text">
          <p v-if="meta.length" class="gx-meta">{{ meta.join('　·　') }}</p>
          <div ref="body" vp-content><Content /></div>
          <nav v-if="others.length" class="gx-shelf" aria-label="同一类的其他页面">
            <h2>同架的书</h2>
            <RouteLink v-for="item in others" :key="item.path" :to="item.path">
              <b>{{ short(item.info.title) }}</b><span>{{ plain(item.info.excerpt) }}</span>
            </RouteLink>
          </nav>
          <RouteLink class="gx-back" to="/english/">← 返回 English</RouteLink>
          <VPPageMeta />
          <VPPageNav />
        </article>
      </div>
    </template>

    <!-- 看剧学英语: a stage, then a theatre programme -->
    <template v-else-if="kind === 'shows'">
      <div class="gx-paper gx-programme">
        <aside class="gx-margin">
          <div v-if="poster" class="gx-posterbar">
            <RouteLink v-if="prevShow" class="gx-turn" :to="prevShow.path" :aria-label="`上一部：${short(prevShow.info.title)}`" :title="short(prevShow.info.title)">‹</RouteLink>
            <img class="gx-poster" :src="poster" :alt="`${page.title} 海报`" />
            <RouteLink v-if="nextShow" class="gx-turn" :to="nextShow.path" :aria-label="`下一部：${short(nextShow.info.title)}`" :title="short(nextShow.info.title)">›</RouteLink>
          </div>
          <nav v-if="headers.length" class="gx-toc" aria-label="本页目录">
            <a v-for="h in headers" :key="h.id" :href="`#${h.id}`">{{ h.text }}</a>
          </nav>
        </aside>
        <article class="gx-text">
          <p class="gx-kicker"><i>{{ name.en }}</i>{{ name.zh }} · 节目单</p>
          <p v-if="meta.length" class="gx-meta">{{ meta.join('　·　') }}</p>
          <div ref="body" vp-content><Content /></div>
          <nav v-if="others.length" class="gx-bills" aria-label="其他剧集">
            <h2>下一场</h2>
            <RouteLink v-for="item in others" :key="item.path" :to="item.path">
              <img :src="coverOf(item.info)" :alt="short(item.info.title)" /><b>{{ short(item.info.title) }}</b>
            </RouteLink>
          </nav>
          <RouteLink class="gx-back" to="/english/">← 返回 English</RouteLink>
          <VPPageMeta />
          <VPPageNav />
        </article>
      </div>
    </template>

    <!-- 关于 / 学习方法 / 练写作 / 小游戏: the painting stays on the wall while the page turns beside it -->
    <div v-else class="gx-split">
      <aside class="gx-wall">
        <div class="gx-hang">
          <Plate :kind="art" :own="own" />
        </div>
      </aside>
      <article class="gx-paper gx-sheet">
        <p v-if="name" class="gx-kicker"><i>{{ name.en }}</i>{{ name.zh }}</p>
        <p v-if="isPost && meta.length" class="gx-meta">{{ meta.join('　·　') }}</p>
        <nav v-if="kind === 'guide' && headers.length" class="gx-steps" aria-label="本页目录">
          <a v-for="h in headers" :key="h.id" :href="`#${h.id}`">{{ h.text }}</a>
        </nav>
        <div ref="body" vp-content><Content /></div>
        <nav v-if="others.length" class="gx-shelf" aria-label="同一类的其他页面">
          <h2>同架的书</h2>
          <RouteLink v-for="item in others" :key="item.path" :to="item.path">
            <b>{{ short(item.info.title) }}</b><span>{{ plain(item.info.excerpt) }}</span>
          </RouteLink>
        </nav>
        <RouteLink v-if="isPost" class="gx-back" to="/english/">← 返回 English</RouteLink>
        <RouteLink v-else class="gx-back" to="/">← 回到首页</RouteLink>
        <VPPageMeta />
        <VPPageNav />
      </article>
    </div>
  </main>
</template>
