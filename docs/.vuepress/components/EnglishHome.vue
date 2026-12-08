<script setup>
import { useBlogCategory } from '@vuepress/plugin-blog/client'
import { computed } from 'vue'
import { RouteLink } from 'vuepress/client'

// Posts are grouped by their `category`, in this order. A new category shows up under its own name.
const GROUPS = {
  '【Emma】英汉对译表': ['查词汇', '中英对照表。背单词时通读，写作或翻译时按 ⌘F / Ctrl+F 查词。'],
  '【Emma】Writing万花筒': ['练写作', '备忘录和常用文体的格式模板。动笔前找到对应格式，照着写。'],
  电影推荐: ['看剧学英语', '挑一部喜欢的剧，看推荐理由和经典台词，边看边积累。'],
  '【Emma】Worlde 小游戏': ['玩单词', '碎片时间猜一局 Wordle，顺便练拼写。'],
}

const category = useBlogCategory('category')
const groups = computed(() => {
  const map = category.value.map
  const known = Object.keys(GROUPS).filter((name) => map[name])
  const others = Object.keys(map).filter((name) => !GROUPS[name])
  return [...known, ...others].map((name, index) => {
    const [title, hint] = GROUPS[name] ?? [name, '']
    return { id: `group-${index + 1}`, title, hint, items: map[name].items }
  })
})
const short = (title) => title.split('|')[0].trim()
const plain = (excerpt) => (excerpt ?? '').replace(/<[^>]+>/g, '').trim()
</script>

<template>
  <div class="en-home">
    <nav class="en-nav" aria-label="分组导航">
      <a v-for="group in groups" :key="group.id" :href="`#${group.id}`">{{ group.title }}</a>
    </nav>
    <section v-for="group in groups" :key="group.id">
      <h2 :id="group.id">{{ group.title }}</h2>
      <p v-if="group.hint" class="en-hint">{{ group.hint }}</p>
      <div class="en-grid">
        <RouteLink v-for="item in group.items" :key="item.path" :to="item.path" class="en-card">
          <strong>{{ short(item.info.title) }}</strong>
          <span>{{ plain(item.info.excerpt) }}</span>
        </RouteLink>
      </div>
    </section>
  </div>
</template>

<style>
.en-home { --en-card: #fffefb; --en-line: #e2dfd3; --en-ink: #22302c; --en-mut: #68736d; --en-acc: #b44a30; }
[data-theme='dark'] .en-home { --en-card: #1f2422; --en-line: #39423e; --en-ink: #e4e7e2; --en-mut: #9aa59e; --en-acc: #e58a72; }
.en-nav { display: flex; flex-wrap: wrap; gap: .5rem; }
.en-home .en-nav a { padding: .25rem .8rem; border: 1px solid var(--en-line); border-radius: 6px; background: var(--en-card); color: var(--en-ink); font-size: .8125rem; font-weight: 500; text-decoration: none; }
.en-home .en-nav a:hover { border-color: var(--en-acc); color: var(--en-acc); }
.en-home h2 { font-size: 1.15rem; border-bottom: 2px solid var(--en-ink); }
.en-hint { color: var(--en-mut); margin: .6rem 0; }
.en-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .75rem; }
.en-home a.en-card { display: flex; flex-direction: column; padding: .8rem 1.1rem; border: 1px solid var(--en-line); border-radius: 10px; background: var(--en-card); color: var(--en-ink); text-decoration: none; }
.en-home a.en-card:hover { border-color: var(--en-acc); }
.en-card strong { line-height: 1.6; }
.en-card span { color: var(--en-mut); font-size: .8125rem; font-weight: 400; line-height: 1.6; margin-top: .2rem; }
@media (max-width: 600px) { .en-grid { grid-template-columns: minmax(0, 1fr); } }
</style>
