<script setup>
// A painting hung whole on the wall, with a museum label under it. Never cropped.
// A painting with a `back` turns over on click and shows the picture behind it.
import { ref } from 'vue'
import { withBase } from 'vuepress/client'
import { PAINTINGS } from './kinds.js'

const props = defineProps({ kind: { type: String, required: true } })
const art = PAINTINGS[props.kind]
const turned = ref(false)
</script>

<template>
  <figure class="gx-plate">
    <button v-if="art.back" type="button" class="gx-flip" :class="{ turned }" :aria-pressed="turned" aria-label="翻转画作" @click="turned = !turned">
      <span class="gx-leaf">
        <img :src="withBase(art.img)" :alt="`${art.artist}，${art.title}`" :aria-hidden="turned" />
        <span class="gx-dogear" aria-hidden="true"></span>
        <span class="gx-verso"><img :src="withBase(art.back.img)" :alt="art.back.name" :aria-hidden="!turned" /></span>
      </span>
    </button>
    <img v-else :src="withBase(art.img)" :alt="`${art.artist}，${art.title}`" />
    <figcaption>
      <template v-if="turned">{{ art.back.name }}</template>
      <template v-else>{{ art.artist }}<br /><i>{{ art.title }}</i>, {{ art.year }}</template>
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
/* a turned-up corner says the painting has another side; it is all a phone visitor gets */
.gx-dogear { position: absolute; right: 0; bottom: 0; width: 30px; height: 30px; background: linear-gradient(135deg, #efe4c8 0 42%, #cbb98f 50%, var(--gx-wall) 50.5%); filter: drop-shadow(-2px -2px 3px rgba(0, 0, 0, .35)); -webkit-backface-visibility: hidden; backface-visibility: hidden; transition: width .3s, height .3s; }
.gx-flip:hover .gx-dogear { width: 40px; height: 40px; }
@media (prefers-reduced-motion: reduce) { .gx-leaf { transition: none; } }
</style>
