<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { withBase } from 'vuepress/client'
// Written by scripts/import-japanese.py from the reader index.
import course from '../japanese-units.json'

// One upright print per unit: Utagawa Hiroshige, The Met, public domain (CC0).
// Compressed copies are in public/art, named by the museum's image id.
// [image id, horizontal focus %, title of the print, word in the picture, reading, meaning]
const PRINTS = [
  ['DP121524', 62, '両国花火', '花火', 'はなび', '焰火'],
  ['DP121472', 60, '神田紺屋町', '布', 'ぬの', '布'],
  ['DP121510', 38, '浅草田圃酉の町詣', '猫', 'ねこ', '猫'],
  ['DP130156', 50, '大はしあたけの夕立', '雨', 'あめ', '雨'],
  ['DP121555', 38, '王子装束ゑの木 大晦日の狐火', '狐', 'きつね', '狐狸'],
  ['DP121473', 68, 'よし原日本堤', '雁', 'かり', '大雁'],
]
const KAN = '一二三四五六七八九十'

const units = course.units.map((unit, i) => {
  const [image, focus, print, word, reading, meaning] = PRINTS[i % PRINTS.length]
  return {
    ...unit,
    number: KAN[i] ?? i + 1,
    short: unit.title.replace(/^小李(的|在日本)/, ''),
    image: withBase(`/art/${image}.jpg`),
    focus, print, word, reading, meaning,
  }
})
const page = (name, n) => withBase(`/learn/${course.course}/${name}-${String(n).padStart(2, '0')}.html`)

const chosen = ref(-1)
const current = computed(() => units[chosen.value])

// The open unit is kept in the address, so coming back from a lesson reopens it.
function show(i) {
  chosen.value = i
  const { pathname, search } = location
  history.replaceState(history.state, '', pathname + search + (i < 0 ? '' : `#unit-${i + 1}`))
}
function say(text) {
  if (!window.speechSynthesis) return
  speechSynthesis.cancel()
  const speech = new SpeechSynthesisUtterance(text)
  speech.lang = 'ja-JP'
  speech.rate = 0.85
  speechSynthesis.speak(speech)
}
const onKey = (event) => { if (event.key === 'Escape' && current.value) show(-1) }

onMounted(() => {
  const i = Number(location.hash.match(/^#unit-(\d+)$/)?.[1]) - 1
  if (units[i]) chosen.value = i
  addEventListener('keydown', onKey)
})
onBeforeUnmount(() => removeEventListener('keydown', onKey))
</script>

<template>
  <div class="ja-wrap">
  <div class="ja-home" :class="{ open: current }">
    <button
      v-for="(unit, i) in units"
      :key="i"
      type="button"
      class="ja-col"
      :aria-expanded="chosen === i"
      @click="show(i)"
    >
      <img :src="unit.image" :alt="unit.print" :style="{ objectPosition: `${unit.focus}% 50%` }" />
      <span><small>第{{ unit.number }}単元</small>{{ unit.short }}</span>
    </button>

    <aside class="ja-sheet" :aria-label="current?.title">
      <template v-if="current">
        <button type="button" class="ja-close" aria-label="关闭" @click="show(-1)">×</button>
        <h2>第{{ current.number }}単元　{{ current.short }}</h2>
        <p class="ja-print">
          歌川広重「<span lang="ja">{{ current.print }}</span>」<br />
          画中词：<span lang="ja">{{ current.word }}（{{ current.reading }}）</span>{{ current.meaning }}
          <button type="button" @click="say(current.reading)">聞く</button>
        </p>
        <ol>
          <li v-for="lesson in current.lessons" :key="lesson.n">
            <em>第 {{ lesson.n }} 课</em>
            <strong lang="ja">{{ lesson.title }}</strong>
            <a class="ja-read" :href="page('lesson', lesson.n)">▶ 听读</a>
            <a :href="page('translate', lesson.n)">翻译练习</a>
          </li>
        </ol>
      </template>
    </aside>
  </div>

  <!-- beside the prints where the margin has room, a seal under them where it has not -->
  <a class="ja-review" :href="withBase('/learn/ja/beginner/review/index.html')" aria-label="总复习">
    <i></i><b lang="ja">総復習</b><em>→</em>
  </a>
  </div>
</template>

<style>
.ja-page { --content-width: 1120px; }
.ja-home { --cn: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', serif; --min: 'Hiragino Mincho ProN', 'Yu Mincho', 'Noto Serif JP', serif; position: relative; display: flex; gap: 3px; height: 600px; margin-top: 1.5rem; overflow: hidden; background: #10151f; font-family: var(--cn); transition: padding .8s cubic-bezier(.22, .8, .2, 1); }
.ja-home [lang='ja'] { font-family: var(--min); }
.ja-home button { padding: 0; border: 0; background: none; color: inherit; font: inherit; cursor: pointer; }
.ja-home .ja-col { position: relative; flex: 1; min-width: 0; height: 100%; overflow: hidden; transition: flex .8s cubic-bezier(.22, .8, .2, 1); }
/* the theme zooms any clicked content image; here the click belongs to the unit */
.ja-col img { pointer-events: none; position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; filter: saturate(.7) brightness(.8); transform: scale(1.04); transition: filter .8s, transform 1.4s cubic-bezier(.22, .8, .2, 1); }
.ja-home .ja-col:hover, .ja-home .ja-col:focus-visible { flex: 2.4; }
.ja-col:hover img, .ja-col:focus-visible img, .ja-col[aria-expanded='true'] img { filter: none; transform: none; }
.ja-col span { position: absolute; left: 12px; bottom: 16px; writing-mode: vertical-rl; padding: 14px 7px; border-top: 5px solid #a8392f; background: #f3ead6; color: #26221b; font-size: 19px; font-weight: 500; line-height: 1.4; letter-spacing: .22em; }
.ja-col small { display: block; font-size: 12px; color: #a8392f; }
.ja-col[aria-expanded='true'] span { background: #a8392f; color: #f8f1e0; }
.ja-col[aria-expanded='true'] small { color: #f3d9b8; }
.ja-home.open { padding-right: 360px; }
.ja-home.open .ja-col { flex: 1; }
.ja-home.open .ja-col[aria-expanded='true'] { flex: 3.6; }
.ja-page [vp-content] > div > p { font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', serif; font-size: .875rem; }
.ja-sheet { position: absolute; top: 0; bottom: 0; right: 0; width: 360px; box-sizing: border-box; overflow-y: auto; padding: 24px 28px; background: #f6f0df; color: #24211b; transform: translateX(101%); visibility: hidden; transition: transform .8s cubic-bezier(.22, .8, .2, 1), visibility 0s .8s; }
.ja-home.open .ja-sheet { transform: none; visibility: visible; transition: transform .8s cubic-bezier(.22, .8, .2, 1); }
.ja-home .ja-close { position: absolute; right: 14px; top: 8px; font-size: 22px; color: #9a927f; }
.ja-home .ja-sheet h2 { margin: 0; padding: 0; border: 0; font-size: 22px; font-weight: 600; line-height: 1.6; }
.ja-home .ja-print { margin: 4px 0 12px; font-size: 13px; line-height: 1.9; color: #6f6656; }
.ja-home .ja-print button { margin-left: 8px; border-bottom: 1px solid #a8392f; color: #a8392f; }
.ja-home ol { list-style: none; margin: 0; padding: 0; border-top: 2px solid #24211b; }
.ja-home li { margin: 0; padding: 9px 0 11px; border-bottom: 1px solid #c9bfa6; line-height: 1.7; }
.ja-home li em { font-style: normal; font-size: 12px; letter-spacing: .12em; color: #a8392f; }
.ja-home li strong { display: block; margin-bottom: 3px; font-size: 16px; font-weight: 500; }
.ja-home li a { display: inline-block; margin-right: 8px; padding: 0 12px; border: 1px solid #bcb196; color: #24211b; font-size: 12.5px; font-weight: 400; text-decoration: none !important; }
.ja-home li a.ja-read { background: #24211b; border-color: #24211b; color: #f3ecda; }
.ja-home li a:hover { border-color: #a8392f; }
.ja-wrap { position: relative; }
.ja-page [vp-content] a.ja-review { position: absolute; top: 0; left: calc(100% + 28px); display: flex; flex-direction: column; align-items: center; gap: 12px; color: var(--vp-c-text); font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', serif; text-decoration: none; }
.ja-review i { width: 1px; height: 70px; background: #8d7f62; transition: height .5s cubic-bezier(.22, .8, .2, 1); }
.ja-review b { writing-mode: vertical-rl; font-size: 19px; font-weight: 600; letter-spacing: .5em; transition: color .3s; }
.ja-review em { font-style: normal; font-size: 16px; color: #a8392f; }
.ja-review:hover i, .ja-review:focus-visible i { height: 92px; }
.ja-review:hover b, .ja-review:focus-visible b { color: #a8392f; }
@media (max-width: 1229px) {
  .ja-page [vp-content] a.ja-review { position: static; justify-content: center; width: 52px; height: 52px; margin: 14px 2px 0 auto; border-radius: 5px; background: #a3362c; color: #f4ead5; box-shadow: inset 0 0 0 2px #a3362c, inset 0 0 0 3px #eaddc2, 0 1px 2px rgb(0 0 0 / .3); transform: rotate(-2deg); }
  .ja-review i, .ja-review em { display: none; }
  /* a seal carries the last two characters */
  .ja-review b { font-size: 0; }
  .ja-review b::after { content: '復習'; font-size: 19px; font-weight: 700; line-height: 1.2; letter-spacing: .06em; }
  .ja-review:hover b, .ja-review:focus-visible b { color: inherit; }
}
@media (max-width: 860px) {
  .ja-home, .ja-home.open { flex-wrap: wrap; height: auto; padding: 0; gap: 2px; }
  .ja-home .ja-col, .ja-home.open .ja-col, .ja-home .ja-col:hover, .ja-home.open .ja-col[aria-expanded='true'] { flex: 1; height: 360px; }
  .ja-col span { left: 50%; transform: translateX(-50%); bottom: 10px; padding: 10px 3px; font-size: 14px; }
  .ja-col small { display: none; }
  .ja-sheet { position: relative; display: none; flex-basis: 100%; width: auto; transform: none; }
  .ja-home.open .ja-sheet { display: block; }
}
@media (prefers-reduced-motion: reduce) { .ja-home, .ja-home * { transition: none !important; } }
</style>
