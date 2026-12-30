// Sustituye al del módulo pwa (que cargaba Workbox desde un CDN): imágenes del sitio,
// primero de la red y, sin conexión, la última copia guardada.
const CACHE = 'ownfonts-images-1';

self.addEventListener('install', () => self.skipWaiting());

// Borra las copias de versiones anteriores, incluida la de Workbox
self.addEventListener('activate', event => {
  event.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', event => {
  const { request } = event;
  if (request.method !== 'GET' || request.destination !== 'image') return;
  if (new URL(request.url).origin !== self.location.origin) return;
  event.respondWith(fetch(request).then(response => {
    if (response.status === 200) {
      const copy = response.clone();
      event.waitUntil(caches.open(CACHE).then(cache => cache.put(request, copy)));
    }
    return response;
  }).catch(async error => {
    const saved = await caches.match(request);
    if (saved) return saved;
    throw error;
  }));
});
