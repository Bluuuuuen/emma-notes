<script setup>
// A painting hung whole on the wall, with a museum label under it. Never cropped.
// A painting with a `back` turns over on click and shows the picture behind it. A painting given words in
// its slot turns over to those instead; `note` then says so under it, and `more` is where they lead.
import { ref, useSlots } from 'vue'
import { RouteLink, withBase } from 'vuepress/client'
import { PAINTINGS } from './kinds.js'

const props = defineProps({ kind: { type: String, required: true }, note: String, more: Object })
const slots = useSlots()
const art = PAINTINGS[props.kind]
const turned = ref(false)
</script>

<template>
  <figure class="gx-plate">
    <button v-if="art.back || slots.default" type="button" class="gx-flip" :class="{ turned }" :aria-pressed="turned" :aria-label="turned && slots.default ? undefined : '翻转画作'" @click="turned = !turned">
      <span class="gx-leaf">
        <img :src="withBase(art.img)" :alt="`${art.artist}，${art.title}`" :aria-hidden="turned" />
        <span v-if="art.back" class="gx-verso"><img :src="withBase(art.back.img)" :alt="art.back.name" :aria-hidden="!turned" /></span>
        <span v-else class="gx-verso gx-verse" :aria-hidden="!turned"><slot /></span>
      </span>
    </button>
    <img v-else :src="withBase(art.img)" :alt="`${art.artist}，${art.title}`" />
    <figcaption>
      <template v-if="turned && art.back">{{ art.back.name }}</template>
      <RouteLink v-else-if="turned && more" class="gx-more" :to="more.link">{{ more.text }}</RouteLink>
      <template v-else>{{ art.artist }}<br /><i>{{ art.title }}</i>, {{ art.year }}<template v-if="note && slots.default"><br />{{ note }}</template></template>
    </figcaption>
  </figure>
</template>

<style>
.gx-flip { display: block; align-self: center; margin: 0; padding: 0; border: 0; background: none; cursor: pointer; perspective: 1400px; }
.gx-flip:focus-visible { outline: 1px solid var(--gx-gilt); outline-offset: 8px; }
.gx-leaf { display: block; position: relative; transform-style: preserve-3d; transition: transform .9s cubic-bezier(.3, .7, .2, 1); }
.gx-flip:hover .gx-leaf { transform: rotateY(9deg); }
.gx-flip.turned .gx-leaf { transform: rotateY(180deg); }
.gx-flip.turned:hover .gx-leaf { transform: rotateY(171deg); }
.gx-leaf > img { display: block; -webkit-backface-visibility: hidden; backface-visibility: hidden; }
.gx-verso { position: absolute; inset: 0; display: flex; justify-content: center; transform: rotateY(180deg); -webkit-backface-visibility: hidden; backface-visibility: hidden; }
.gx-flip .gx-verso img { width: auto; height: 100%; max-width: 100%; object-fit: contain; }
.gx-verse { flex-direction: column; align-items: center; gap: .9em; padding: 8%; text-align: center; background: var(--gx-paper); color: var(--gx-ink, #2b221a); box-shadow: inset 0 0 0 10px var(--gx-paper), inset 0 0 0 11px var(--gx-rule); font-family: var(--gx-serif); }
.gx-more { color: inherit; text-decoration: underline; text-underline-offset: 3px; }
@media (prefers-reduced-motion: reduce) { .gx-leaf { transition: none; } }
</style>
