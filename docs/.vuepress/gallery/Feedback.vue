<script setup>
// The feedback box, opened over whatever page you are on. The form itself is served by our own small program
// (theme-preview/意见箱/feedback.py), reached through Cloudflare so that it may be framed here.
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { openFeedback, wanted } from './feedback.js'

const box = ref(null)
const opened = ref(false) // the form is only fetched once somebody asks for it
watch(wanted, async () => {
  opened.value = true
  await nextTick()
  if (!box.value.open) box.value.showModal()
})

// the navbar item is an ordinary link to "#feedback"; catch it before the router does
function fromNavbar(event) {
  if (!event.target.closest?.('a[href$="#feedback"]')) return
  event.preventDefault()
  event.stopPropagation()
  openFeedback()
}
onMounted(() => document.addEventListener('click', fromNavbar, true))
onBeforeUnmount(() => document.removeEventListener('click', fromNavbar, true))
</script>

<template>
  <dialog ref="box" class="gx-box" aria-label="意见箱" @click.self="box.close()">
    <button type="button" class="gx-box-close" aria-label="关闭" @click="box.close()">×</button>
    <p class="gx-box-note">无需署名。采纳的建议会写进<a href="/updates.html" @click="box.close()">更新记录</a>。</p>
    <iframe v-if="opened" src="https://feedback.emmanotes.fyi/" title="意见箱"></iframe>
  </dialog>
</template>

<style>
.gx-box { width: min(600px, calc(100vw - 32px)); height: min(720px, calc(100vh - 48px)); height: min(720px, calc(100dvh - 48px)); padding: 0; border: 1px solid #c9b88f; border-radius: 8px; overflow: hidden; background: #f3ecdd; box-shadow: 0 24px 60px rgba(0, 0, 0, .45); }
.gx-box::backdrop { background: rgba(24, 18, 12, .62); }
.gx-box[open] { display: flex; flex-direction: column; }
.gx-box iframe { display: block; width: 100%; flex: 1; min-height: 0; border: 0; }
.gx-box-note { margin: 0; padding: 12px 44px 10px 18px; border-bottom: 1px solid #d8cba8; font: 13px/1.7 var(--gx-serif); color: #6f5f49; }
.gx-box-note a { color: inherit; text-decoration: underline; text-underline-offset: 3px; }
.gx-box-close { position: absolute; top: 8px; right: 12px; padding: 0 6px; border: 0; background: none; color: #6f5f49; font-size: 26px; line-height: 1.2; cursor: pointer; }
</style>

<style>
/* the navbar item only opens the box, so it is never the current page */
.vp-navbar a[href$='#feedback'].route-link-active::after, .vp-navbar a[href$='#feedback']::after { display: none; }
</style>
