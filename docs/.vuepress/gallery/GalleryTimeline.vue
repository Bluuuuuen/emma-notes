<script setup>
import { useBlogType } from '@vuepress/plugin-blog/client'
import { computed } from 'vue'
import { RouteLink } from 'vuepress/client'
import IndexShell from './IndexShell.vue'
import { day, plain, short } from './kinds.js'

const timeline = useBlogType('timeline')
const years = computed(() => {
  const map = new Map()
  timeline.value.items.forEach((item) => {
    const year = day(item.info.date).slice(0, 4)
    if (!map.has(year)) map.set(year, [])
    map.get(year).push(item)
  })
  return [...map]
})
</script>

<template>
  <IndexShell en="Timeline" zh="时间线">
    <section v-for="[year, items] in years" :key="year" class="gx-year">
      <h2>{{ year }}</h2>
      <ol>
        <li v-for="{ info, path } in items" :key="path">
          <time>{{ day(info.date).slice(5) }}</time>
          <RouteLink :to="path"><b>{{ short(info.title) }}</b><span>{{ plain(info.excerpt) }}</span></RouteLink>
        </li>
      </ol>
    </section>
  </IndexShell>
</template>
