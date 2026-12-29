<script setup>
import ParentLayout from '@vuepress/theme-default/layouts/Layout.vue'
import { onMounted } from 'vue'
import { RouteLink, withBase } from 'vuepress/client'

onMounted(() => { document.documentElement.dataset.gx = '404' })
</script>

<template>
  <ParentLayout>
    <template #page>
      <main class="vp-page gx gx-lost">
        <img :src="withBase('/gallery/soap-bubbles.webp')" alt="Thomas Couture，Soap Bubbles" />
        <h1>本页像肥皂泡一样飘走啦</h1>
        <RouteLink class="gx-button" to="/">回到首页</RouteLink>
      </main>
    </template>
  </ParentLayout>
</template>
