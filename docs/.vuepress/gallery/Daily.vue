<script setup>
// One idiom a day, read from the idioms post itself so the two never differ.
import { computed, onMounted, ref } from 'vue'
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
  <template v-if="today">
    <span class="gx-daily-head">今日一语</span>
    <span class="gx-daily-en" lang="en">{{ today.en }}</span>
    <span class="gx-daily-zh">{{ today.zh }}</span>
  </template>
</template>

<style>
.gx-daily-head { font-size: 13px; letter-spacing: .5em; text-indent: .5em; opacity: .7; }
.gx-daily-en { font-family: var(--gx-latin), var(--gx-serif); font-style: italic; font-size: clamp(24px, 3.2vw, 40px); line-height: 1.35; color: var(--gx-oxblood); }
.gx-daily-zh { font-size: clamp(16px, 1.6vw, 20px); }
</style>
