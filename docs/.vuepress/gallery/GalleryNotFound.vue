<script setup>
import ParentLayout from '@vuepress/theme-default/layouts/Layout.vue'
import { onMounted } from 'vue'
import { RouteLink, withBase } from 'vuepress/client'
import { ownArt } from './page-art.js'

const lost = ownArt('404')

onMounted(() => { document.documentElement.dataset.gx = '404' })
</script>

<template>
  <ParentLayout>
    <template #page>
      <main class="vp-page gx gx-lost">
        <img :src="withBase(lost.img)" :alt="`${lost.artist}，${lost.title}`" />
        <h1>这一页像肥皂泡一样飘走了</h1>
        <RouteLink class="gx-button" to="/">回到首页</RouteLink>
      </main>
    </template>
  </ParentLayout>
</template>
