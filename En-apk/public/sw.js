const CACHE = 'enlax-shell-v2';
const STATIC = ['/', '/icon.svg', '/icon-192.png', '/icon-512.png', '/manifest.webmanifest', '/images/learning-hero.png', '/fonts/vazirmatn-regular.ttf', '/fonts/vazirmatn-bold.ttf', '/fonts/jakarta.ttf', '/fonts/jakarta-bold.ttf'];
self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    await cache.addAll(STATIC);
    const page = await cache.match('/');
    if (page) {
      const html = await page.text();
      const files = [...new Set([...html.matchAll(/(?:src|href)="([^"\s]*\/_next\/static\/[^"\s]+)"/g)].map((m) => m[1].replaceAll('&amp;', '&')))];
      await Promise.allSettled(files.map((url) => cache.add(url)));
    }
    await self.skipWaiting();
  })());
});
self.addEventListener('activate', (event) => event.waitUntil((async () => { const keys = await caches.keys(); await Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))); await self.clients.claim(); })()));
self.addEventListener('fetch', (event) => {
  const request = event.request; const url = new URL(request.url);
  if (request.method !== 'GET' || url.origin !== self.location.origin || url.pathname.startsWith('/api/') || url.searchParams.has('_rsc')) return;
  if (request.mode === 'navigate') {
    event.respondWith(fetch(request).then(async (res) => { if (res.ok) { const cache = await caches.open(CACHE); await cache.put('/', res.clone()); } return res; }).catch(async () => (await caches.match('/')) || Response.error()));
    return;
  }
  if (url.pathname.startsWith('/_next/static/') || url.pathname.startsWith('/fonts/') || url.pathname.startsWith('/images/') || url.pathname.startsWith('/icon')) {
    event.respondWith(caches.match(request).then((cached) => cached || fetch(request).then(async (res) => { if (res.ok) { const cache = await caches.open(CACHE); await cache.put(request, res.clone()); } return res; })));
  }
});
