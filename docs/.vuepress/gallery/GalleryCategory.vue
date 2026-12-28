<script setup>
import { useBlogCategory } from '@vuepress/plugin-blog/client'
import { computed } from 'vue'
import Cards from './Cards.vue'
import IndexShell from './IndexShell.vue'
import { CATEGORY_KIND, KIND_NAME } from './kinds.js'

const categories = useBlogCategory('category')

// the sections go by the names used on the English page, in the same order
const ORDER = ['words', 'write', 'shows', 'play']
const label = (name) => KIND_NAME[CATEGORY_KIND[name]]?.zh ?? name
const entries = computed(() =>
  Object.entries(categories.value.map ?? {}).sort(
    ([a], [b]) => ORDER.indexOf(CATEGORY_KIND[a]) - ORDER.indexOf(CATEGORY_KIND[b]),
  ),
)

</script>

<template>
  <IndexShell en="Categories" zh="分类">
    <Cards v-if="categories.currentItems" :items="categories.currentItems" />
    <template v-else>
      <section v-for="[name, group] in entries" :key="name" class="gx-group">
        <h2 class="gx-heading"><span>{{ label(name) }}</span></h2>
        <Cards :items="group.items" />
      </section>
    </template>
  </IndexShell>
</template>
