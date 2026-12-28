<script setup>
// A painting hung whole on the wall, with a museum label under it. Never cropped or moved.
import { withBase } from 'vuepress/client'
import { PAINTINGS } from './kinds.js'

const props = defineProps({ kind: { type: String, required: true } })
const art = PAINTINGS[props.kind]
</script>

<template>
  <figure class="gx-plate">
    <img :src="withBase(art.img)" :alt="`${art.artist}，${art.title}`" />
    <figcaption>{{ art.artist }}<br /><i>{{ art.title }}</i>, {{ art.year }}</figcaption>
  </figure>
</template>
