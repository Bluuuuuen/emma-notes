<script setup>
// The English entry: the window-light page (窗影移光 · 四时) in its own frame, under the site's navbar.
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter, withBase } from 'vuepress/client'

const frame = ref(null)
const route = useRoute()
const router = useRouter()
const SECTIONS = ['#words', '#writing', '#shows', '#play']
let ready = false

const post = (message) => frame.value?.contentWindow?.postMessage(message, '*')
function openSection() {
  const i = SECTIONS.indexOf(route.hash)
  if (ready && i >= 0) {
    post({ type: 'section', i })
    // sent again a moment later in case the page was still settling the first time
    for (const ms of [400, 1400]) setTimeout(() => route.hash === SECTIONS[i] && post({ type: 'section', i }), ms)
  }
}
function onMessage(event) {
  if (event.source !== frame.value?.contentWindow) return
  const m = event.data || {}
  if (m.type === 'ready') {
    ready = true
    openSection()
    frame.value.focus({ preventScroll: true })
  }
  if (m.type === 'nav') router.push(m.to)
  if (m.type === 'post') router.push(`/posts/${encodeURIComponent(m.slug)}.html`)
}
watch(() => route.hash, openSection)
onMounted(() => {
  addEventListener('message', onMessage)
  frame.value.src = withBase('/window.html')
})
onBeforeUnmount(() => removeEventListener('message', onMessage))
</script>

<template>
  <div class="en-window">
    <iframe ref="frame" aria-label="查词汇、练写作、看剧学英语、小游戏" allow="autoplay"></iframe>
  </div>
</template>

<style>
.en-page .vp-page { padding-top: 0; padding-bottom: 0; }
.en-page .vp-page [vp-content] { max-width: none; margin: 0; padding: var(--navbar-height) 0 0; }
.en-page .vp-page-meta, .en-page .vp-page-nav { display: none; }
.en-window { height: calc(100vh - var(--navbar-height)); min-height: 520px; background: #2a241d; }
.en-window iframe { display: block; width: 100%; height: 100%; border: 0; }
@media (max-width: 759px) { .en-window { height: calc(100svh - var(--navbar-height)); } }
</style>
