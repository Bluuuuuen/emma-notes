// Which posts this browser has read to the end. The English page lights up the painting with it.
const KEY = 'emma-read'

export const postKey = (path) => decodeURI(path)

export function readPosts() {
  try {
    return new Set(JSON.parse(localStorage.getItem(KEY)) ?? [])
  } catch {
    return new Set()
  }
}

// A post counts as read once the end of its text has been on screen for a moment.
export function watchReading(router) {
  let timer = 0
  const atEnd = () => {
    const text = document.querySelector('.vp-page [vp-content]')
    return text && text.getBoundingClientRect().bottom <= innerHeight + 40
  }
  const check = () => {
    const path = postKey(router.currentRoute.value.path)
    if (timer || !path.includes('/posts/') || !atEnd()) return
    timer = setTimeout(() => {
      timer = 0
      if (postKey(router.currentRoute.value.path) !== path || !atEnd()) return
      try {
        localStorage.setItem(KEY, JSON.stringify([...readPosts().add(path)]))
      } catch {}
    }, 4000)
  }
  addEventListener('scroll', check, { passive: true })
  router.afterEach((to, from) => {
    // scrolling rewrites the #anchor; only a different page restarts the clock
    if (to.path === from.path) return
    clearTimeout(timer)
    timer = 0
    setTimeout(check, 800)
  })
  setTimeout(check, 800)
}
