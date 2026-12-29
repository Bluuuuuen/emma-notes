// Which design a page gets, and the painting that hangs on it.
// All paintings: The Metropolitan Museum of Art, Open Access (CC0). `about` is Emma's own photograph.
export const PAINTINGS = {
  home: { img: '/gallery/home.webp', artist: 'Johannes Vermeer', title: 'Young Woman with a Water Pitcher', year: 'c. 1662' },
  about: { img: '/gallery/about.webp', artist: 'Auguste Renoir', title: 'A Young Girl with Daisies', year: '1889', back: { img: '/gallery/me.webp', name: 'Emma' } },
  guide: { img: '/gallery/guide.webp', artist: 'Camille Corot', title: 'A Woman Reading', year: '1869–70' },
  words: { img: '/gallery/words.webp', artist: '朝鲜 · 佚名', title: '册架图屏风 Books and Scholars’ Possessions', year: '20 世纪初' },
  write: { img: '/gallery/write.webp', artist: 'Master of the Female Half-Lengths', title: 'Mary Magdalen Writing a Letter', year: 'c. 1525–50' },
  shows: { img: '/gallery/shows.webp', artist: 'Edgar Degas', title: 'The Rehearsal of the Ballet Onstage', year: 'c. 1874' },
  play: { img: '/gallery/play.webp', artist: 'Jean Siméon Chardin', title: 'Soap Bubbles', year: 'c. 1733–34' },
  index: { img: '/gallery/index.webp', artist: 'Camille Corot', title: 'Ville-d’Avray', year: '1870' },
}

// Posts keep their sections through `category`, as on the English page.
export const CATEGORY_KIND = {
  '【Emma】英汉对译表': 'words',
  '【Emma】Writing万花筒': 'write',
  电影推荐: 'shows',
  '【Emma】Worlde 小游戏': 'play',
}
export const KIND_NAME = {
  words: { en: 'Words', zh: '查词汇', hash: '#words' },
  write: { en: 'Writing', zh: '练写作', hash: '#writing' },
  shows: { en: 'Shows', zh: '看剧学英语', hash: '#shows' },
  play: { en: 'Play', zh: '小游戏', hash: '#play' },
  about: { en: 'About', zh: '关于' },
  guide: { en: 'Method', zh: '学习方法' },
}

// a detail of its own for each post that shares a painting with others
const POST_ART = {
  idioms: 'p-idioms',
  '语法词词典用词汇编': 'p-grammar',
  'BEC 商务英语': 'p-bec',
  'Cantonese-English': 'p-cantonese',
  memo: 'p-memo',
  'pratical-writing-formats': 'p-formats',
}
export const detailOf = (path, kind) => POST_ART[decodeURIComponent(path).replace(/^.*\/|\.html$/g, '')] ?? `v-${kind}`

export const categoryOf = (frontmatter) => [].concat(frontmatter?.category ?? [])[0] ?? ''

export function kindOf(path, frontmatter) {
  const p = decodeURIComponent(path)
  if (frontmatter.home) return 'home'
  if (p === '/english/') return 'english'
  if (p === '/japanese/') return 'japanese'
  if (p === '/about.html') return 'about'
  if (p === '/get-started.html') return 'guide'
  if (p.startsWith('/posts/')) return CATEGORY_KIND[categoryOf(frontmatter)] ?? 'words'
  return 'page'
}

export const short = (title) => title.split('|')[0].trim()
export const plain = (excerpt) => (excerpt ?? '').replace(/<[^>]+>/g, '').trim()
export const day = (date) => (date ? new Date(date).toISOString().slice(0, 10) : '')
