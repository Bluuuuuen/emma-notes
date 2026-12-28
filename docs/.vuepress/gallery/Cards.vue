<script setup>
// Catalogue cards: a detail of the painting of each post's section, or a show's poster.
import { RouteLink, withBase } from 'vuepress/client'
import { CATEGORY_KIND, KIND_NAME, day, detailOf, plain, short } from './kinds.js'

defineProps({ items: { type: Array, required: true } })
const kind = (info) => CATEGORY_KIND[[].concat(info.category ?? [])[0]] ?? 'words'
const picture = (info, path) => {
  const cover = [].concat(info.cover ?? [])[0]
  return cover ? withBase('/' + String(cover).replace(/^\/?(emma-notes\/)?/, '')) : withBase(`/gallery/${detailOf(path, kind(info))}.jpg`)
}
</script>

<template>
  <div class="gx-cards">
    <RouteLink v-for="{ info, path } in items" :key="path" :to="path" class="gx-card">
      <img :src="picture(info, path)" alt="" />
      <b>{{ short(info.title) }}</b>
      <em>{{ KIND_NAME[kind(info)].zh }}<template v-if="info.date"> · {{ day(info.date) }}</template></em>
      <span>{{ plain(info.excerpt) }}</span>
    </RouteLink>
    <p v-if="!items.length" class="gx-empty">这一格还空着。</p>
  </div>
</template>
