<script setup>
import { useBlogType } from '@vuepress/plugin-blog/client'
import Cards from './Cards.vue'
import IndexShell from './IndexShell.vue'

const articles = useBlogType('article')
</script>

<template>
  <IndexShell en="Articles" zh="全部文章">
    <Cards :items="articles.items" />
  </IndexShell>
</template>
