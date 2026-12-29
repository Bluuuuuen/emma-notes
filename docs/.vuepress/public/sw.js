// Without a network, a page that cannot be fetched is answered with offline.html. Nothing else is cached,
// so a visitor who is online always gets the published site. Change the name below when offline.html changes.
const CACHE = 'offline-1'

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.add(new Request('/offline.html', { cache: 'reload' }))).then(() => self.skipWaiting()))
})
self.addEventListener('activate', (event) => {
  event.waitUntil(caches.keys().then((names) => Promise.all(names.filter((name) => name !== CACHE).map((name) => caches.delete(name)))).then(() => self.clients.claim()))
})
self.addEventListener('fetch', (event) => {
  if (event.request.mode !== 'navigate') return
  // the lesson pages carry no script of ours, so they are counted here (see countVisits in client.js)
  const { hostname, pathname } = new URL(event.request.url)
  if (hostname === 'emmanotes.fyi' && pathname.startsWith('/learn/')) {
    event.waitUntil(fetch('https://feedback.emmanotes.fyi/visit', { method: 'POST', mode: 'no-cors', body: pathname }).catch(() => {}))
  }
  event.respondWith(fetch(event.request).catch(() => caches.match('/offline.html').then((page) => page || Response.error())))
})
