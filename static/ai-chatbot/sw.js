const CACHE_NAME = 'urban-cart-ai-chatbot-v2';
const CORE_ASSETS = [
    '/',
    '/static/css/ai-chatbot.css',
    '/static/js/ai-chatbot.js',
    '/static/ai-chatbot/manifest.webmanifest',
    '/static/ai-chatbot/icon.svg'
];

self.addEventListener('install', (event) => {
    event.waitUntil(caches.open(CACHE_NAME).then((cache) => cache.addAll(CORE_ASSETS)));
    self.skipWaiting();
});

self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((keys) => Promise.all(keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key))))
    );
    self.clients.claim();
});

self.addEventListener('fetch', (event) => {
    if (event.request.method !== 'GET') return;
    event.respondWith(
        caches.match(event.request).then((cached) => cached || fetch(event.request).then((response) => {
            const copy = response.clone();
            const path = new URL(event.request.url).pathname;
            if (path === '/' || path.startsWith('/static/')) {
                caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
            }
            return response;
        }).catch(() => cached))
    );
});
