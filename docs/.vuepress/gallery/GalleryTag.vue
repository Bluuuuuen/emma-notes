<script setup>
import { useBlogCategory, useBlogType } from '@vuepress/plugin-blog/client'
import { RouteLink, useRoutePath } from 'vuepress/client'
import Cards from './Cards.vue'
import IndexShell from './IndexShell.vue'

const tags = useBlogCategory('tag')
const articles = useBlogType('article')
const route = useRoutePath()
</script>

<template>
  <IndexShell en="Tags" zh="标签">
    <nav class="gx-labels">
      <RouteLink v-for="({ items, path }, name) in tags.map" :key="name" :to="path" :class="{ on: route === path }">
        {{ name }}<sup>{{ items.length }}</sup>
      </RouteLink>
    </nav>
    <Cards :items="tags.currentItems ?? articles.items" />
  </IndexShell>
</template>
