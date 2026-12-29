<script setup>
// The default layout (navbar, sidebar drawer) with our own page inside it.
import VPPage from '@theme/VPPage.vue'
import ParentLayout from '@vuepress/theme-default/layouts/Layout.vue'
import { computed, watchEffect } from 'vue'
import { usePageData, usePageFrontmatter } from 'vuepress/client'
import GalleryArticle from './GalleryArticle.vue'
import GalleryHome from './GalleryHome.vue'
import Rights from './Rights.vue'
import { kindOf } from './kinds.js'

const page = usePageData()
const frontmatter = usePageFrontmatter()
const kind = computed(() => kindOf(page.value.path, frontmatter.value))
const plainPage = computed(() => kind.value === 'english' || kind.value === 'japanese')

watchEffect(() => {
  if (typeof document !== 'undefined') document.documentElement.dataset.gx = kind.value
})
</script>

<template>
  <ParentLayout>
    <template #page>
      <GalleryHome v-if="kind === 'home'" />
      <VPPage v-else-if="plainPage" :key="page.path" />
      <GalleryArticle v-else :key="page.path" :kind="kind" />
      <Rights v-if="!plainPage" />
    </template>
  </ParentLayout>
</template>
