<script setup>
// The English entry: the window-light page (窗影移光 · 四时) in its own frame, under the site's navbar.
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter, withBase } from 'vuepress/client'

const frame = ref(null)
const route = useRoute()
const router = useRouter()
const SECTIONS = ['#words', '#writing', '#shows', '#play']
let ready = false
const shown = ref(false) // the frame fades in over the still picture once it has something to show
let fallback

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
    shown.value = true
    openSection()
    frame.value.focus({ preventScroll: true })
  }
  // note the open section in this history entry, so Back returns to it
  if (m.type === 'sec') router.replace({ path: route.path, hash: SECTIONS[m.i] ?? '' })
  if (m.type === 'nav') router.push(m.to)
  if (m.type === 'post') router.push(`/posts/${encodeURIComponent(m.slug)}.html`)
}
watch(() => route.hash, openSection)
onMounted(() => {
  addEventListener('message', onMessage)
  // set only now: a frame loading before the page's styles would lay itself out as a phone, then reload
  frame.value.src = withBase('/window.html')
  fallback = setTimeout(() => (shown.value = true), 4000) // should no word come back
})
onBeforeUnmount(() => {
  removeEventListener('message', onMessage)
  clearTimeout(fallback)
})
</script>

<template>
  <div class="en-window">
    <iframe ref="frame" :class="{ shown }" aria-label="查词汇、练写作、看剧学英语、小游戏" allow="autoplay"></iframe>
  </div>
</template>

<style>
.en-page .vp-page { padding-top: 0; padding-bottom: 0; }
.en-page .vp-page [vp-content] { max-width: none; margin: 0; padding: var(--navbar-height) 0 0; }
.en-page .vp-page-meta, .en-page .vp-page-nav { display: none; }
.en-window { height: calc(100vh - var(--navbar-height)); min-height: 520px; background: #2a241d url(data:image/webp;base64,UklGRhgEAABXRUJQVlA4IAwEAACQJgCdASqAAIUAPm0wkkYkIyYhLrRqqMANiWVs0FiD/KXMY7dkPgOoB//6/s873XmbwS0KSoUVrlJnH1QQat8rsdQAKOGHs0hf115xTlgw6VVmPWdsqWvc39ZYhiLHD4PupSfu62YQejCcfIR+4UXe+SOnU2ByFX6km98Hzy3FACadTkZyjT2OHxH47SoYTftru9memp1++/TF1lkHezDLxnuuf7v4hVwR+HTQrMrLLMaETSp1zgRIxbl21nT54Tk16cSieVXfGGGb0kDoGjDuWhfF/YHhOSgDd/fpJojvXHKa7BBEweq7pUt2t0q8EDduv3ZMNhSZW6CY6V38p490AQ/MamuUl1usipXb1toZ32vMMuxYWvs86wrCztMs3pHn/XDXUxjO5fVLfYcP1LgOAz8a63gl8+z0Dj1PUAD+8yWPcSf9/XD8mje1TejcjiQ1xG3Yk1zx1VtwItEFzWXmGjHst4e9soqJSueuYmnryssIDFZ+r1RXOo6iWDiaVRaGBIiIARHy+waWueHpXPkP4KnnhSvfxNCUgyS+ghaqkrwceZnct8n5Ux5Y2+f0S4GKB+IvOsI3Bk2O1B66EA6/yEAUzOKhlj6IRKDQjrc3ZpDmPqKzCeOYJllubOdQg0uB/9R2L/faGWx7Pw5dyfd2FQRIUi05y5HYFCpGpwkeRnb3Tu/0SZ+lowcfcEj899Jdcz7HqwZP04lRWNK9kasqUBG5Kk6OavgpcdqpwzxdpHrguAu7mQGe/mSUow32xgxG4PkPuimvxRgdTVJMNyYvHUdaW/ONEKOx+HrtxkORoxtjcAS2gUwVcJvudG+ufwQZ5Q3mZNVOe0sjS5ADtAetxLlbMYrrbHPGqf8TKcAXipitrw+BPFmdvu0Z/IK1ZR8bLtSB1AkdXa3ue2z6m188gth809uUQboMGzxB2EDf8l7R2ziC0PtodNwhZ/8wzsZcmCWF/G4Rxz/fYTaqgZ2dAl3jtZxchYZBAZTkGkKgP7lZqGpESL440A87v/ko/3EIKeoCjoGd0kzH/nn662YuloXYUhKNAEnTuNxRn7kihJdeos176j1k2UdGuMEKug6/njtYC2VQ0V81VLBqoArwuG/O8Te6hf8fXYG2Aq0MokKwyFM/vU7HVAEboFk79RZDK4mlCuAvoQpn3ArJDNcSv24eiHzy4aPeAyO9SqGel3p3Zh9a/vS5xogDlWemoBUbxcIZYof/YqQAkxpJaKz9aqhNkuyzTdC05SzRG5g20ZqLT4uta49KtxyOc1ymONxwGzl40ToeGv7wEz66a5FypS9VxfwNJjvSiTT0xceQSEZi86DrW0/PVUkGI3QdphsX7i+5K33Asw/057Ps5X84boScsRSyIYnp0AAA) center / auto 100% no-repeat; }
.en-window iframe { display: block; width: 100%; height: 100%; border: 0; opacity: 0; transition: opacity .6s ease; }
.en-window iframe.shown { opacity: 1; }
@media (max-width: 759px) { .en-window { height: calc(100svh - var(--navbar-height)); background-position: center 44px; background-size: min(100%, 560px) auto; } }
</style>
