<script setup>
// The original home page (hero, three buttons, six features, introduction, footer), re-hung.
import VPAutoLink from '@theme/VPAutoLink.vue'
import VPHomeFooter from '@theme/VPHomeFooter.vue'
import { computed } from 'vue'
import { Content, RouteLink, usePageFrontmatter, useRouter, useSiteData, withBase } from 'vuepress/client'
import { openFeedback } from './feedback.js'
import Plate from './Plate.vue'

const frontmatter = usePageFrontmatter()
const site = useSiteData()
const router = useRouter()

// leaving for another page: this one eases out first, the next eases in (styles: .gx-leaving, gx-in)
function leave(event, to) {
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.button) return
  event.preventDefault()
  event.stopImmediatePropagation()
  document.querySelector('.gx-home')?.classList.add('gx-leaving')
  setTimeout(() => router.push(to), 300)
}

// the buttons keep their words; the flag and star emoji are left off
const plainText = (text) => text.replace(/[\p{Extended_Pictographic}\p{Regional_Indicator}‍️]/gu, '').trim()
const actions = computed(() => (frontmatter.value.actions ?? []).map((a) => ({ text: plainText(a.text), link: a.link })))

// each feature: a detail cut from the painting of the page it leads to
const ENTRY = {
  查词汇: ['v-words', '/category/%E3%80%90emma%E3%80%91%E8%8B%B1%E6%B1%89%E5%AF%B9%E8%AF%91%E8%A1%A8/', 'Words'],
  练写作: ['v-write', '/category/%E3%80%90emma%E3%80%91writing%E4%B8%87%E8%8A%B1%E7%AD%92/', 'Writing'],
  看剧学英语: ['v-shows', '/category/%E7%94%B5%E5%BD%B1%E6%8E%A8%E8%8D%90/', 'Shows'],
  日语听读: ['v-listen', '/japanese/', '聴読'],
  日语翻译练习: ['v-translate', '/japanese/', '翻訳'],
  小游戏: ['v-play', '/posts/worlde.html', 'Play'],
}
const features = computed(() => (frontmatter.value.features ?? []).map((f) => ({ ...f, entry: ENTRY[f.title] })))
</script>

<template>
  <main class="vp-page gx gx-home">
    <section class="gx-hero">
      <Plate kind="home" />
      <header class="gx-title">
        <p class="gx-overline">手记</p>
        <h1>{{ site.title }}</h1>
        <p class="gx-tagline">{{ frontmatter.tagline || site.description }}</p>
        <p class="gx-actions">
          <VPAutoLink v-for="action in actions" :key="action.text" class="gx-button" :config="action" />
        </p>
        <a class="gx-down" href="#contents">目录</a>
      </header>
    </section>

    <section id="contents" class="gx-paper gx-contents">
      <h2 class="gx-heading"><i>Contents</i><span>目录</span></h2>
      <div class="gx-entries">
        <component
          :is="f.entry ? RouteLink : 'div'"
          v-for="(f, i) in features"
          :key="f.title"
          class="gx-entry"
          v-bind="f.entry ? { to: f.entry[1], onClickCapture: (e) => leave(e, f.entry[1]) } : {}"
        >
          <img v-if="f.entry" :src="withBase(`/gallery/${f.entry[0]}.jpg`)" alt="" />
          <em v-if="f.entry">{{ f.entry[2] }}</em>
          <strong>{{ f.title }}</strong>
          <span>{{ f.details }}</span>
        </component>
      </div>
      <div class="gx-intro" vp-content><Content /></div>
      <VPHomeFooter />
      <p class="gx-suggest"><button type="button" @click="openFeedback">意见箱</button></p>
    </section>
  </main>
</template>

<style>
.gx-suggest { margin: 4px 0 0; text-align: center; }
.gx-suggest button { padding: 4px 2px; border: 0; border-bottom: 1px solid var(--gx-oxblood); background: none; color: var(--gx-oxblood); font-family: var(--gx-serif); font-size: 13px; letter-spacing: .3em; cursor: pointer; }
</style>
