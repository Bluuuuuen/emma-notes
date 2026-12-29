<script setup>
// One idiom a day, read from the idioms post itself so the two never differ.
import { computed, onMounted, ref } from 'vue'
import { RouteLink } from 'vuepress/client'
import source from '../../posts/idioms.md?raw'

const rows = source.split('\n')
  .map((line) => line.match(/^\|\s*([^|]*[A-Za-z][^|]*?)\s*\|\s*([^|]*[\u4e00-\u9fff][^|]*?)\s*\|/))
  .filter((m) => m && !/[\u4e00-\u9fff]/.test(m[1]))
  .map((m) => ({ en: m[1], zh: m[2] }))

// chosen by the visitor's own date, so only after the page is in their browser
const day = ref(null)
onMounted(() => {
  const now = new Date()
  day.value = Math.floor(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 864e5)
})
// 101 shares no factor with the length, so every entry has its day before one comes round again
const today = computed(() => (day.value === null || !rows.length ? null : rows[(day.value * 101) % rows.length]))
</script>

<template>
  <aside v-if="today" class="gx-daily">
    <h2>今日一语</h2>
    <p lang="en">{{ today.en }}</p>
    <p>{{ today.zh }}</p>
    <RouteLink to="/posts/idioms.html">全部习语 →</RouteLink>
  </aside>
</template>

<style>
.gx-daily { max-width: 620px; margin: 36px auto 8px; padding: 22px 24px; text-align: center; border-block: 1px solid var(--gx-rule); }
.gx-daily h2 { margin: 0 0 10px; border: 0; font: 500 12px var(--gx-serif); letter-spacing: .5em; color: var(--gx-sepia); }
.gx-daily p { margin: 4px 0; }
.gx-daily p[lang='en'] { font-family: var(--gx-latin), var(--gx-serif); font-style: italic; font-size: 24px; color: var(--gx-oxblood); }
.gx-daily a { display: inline-block; margin-top: 10px; font-size: 12px; letter-spacing: .2em; color: var(--gx-sepia); }
</style>
