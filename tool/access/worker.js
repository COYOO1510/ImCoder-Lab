importScripts('_access/core.js')
const base = new URL(self.registration.scope)
const mime = {
  css:'text/css', js:'text/javascript', mjs:'text/javascript', json:'application/json', html:'text/html; charset=utf-8',
  svg:'image/svg+xml', png:'image/png', jpg:'image/jpeg', jpeg:'image/jpeg',
  webp:'image/webp', gif:'image/gif', avif:'image/avif', ico:'image/x-icon',
  woff:'font/woff', woff2:'font/woff2', ttf:'font/ttf', otf:'font/otf', eot:'application/vnd.ms-fontobject',
  pdf:'application/pdf', txt:'text/plain', xml:'application/xml', mp4:'video/mp4'
}
self.addEventListener('install', () => self.skipWaiting())
self.addEventListener('activate', event => event.waitUntil(self.clients.claim()))

// The worker can be stopped at any time. Request a key from this specific tab.
async function resource(clientId, path) {
  const client = await self.clients.get(clientId)
  if (!client) return Response.error()
  const channel = new MessageChannel()
  const key = await new Promise(resolve => {
    const timeout = setTimeout(() => resolve(null), 5000)
    channel.port1.onmessage = e => {
      clearTimeout(timeout)
      resolve(e.data)
    }
    client.postMessage('reader-key', [channel.port2])
  })
  channel.port1.close()
  if (!key) return new Response(null, {status:403})
  try {
    const bytes = await readEncrypted(base, path, key)
    const type = mime[path.split('.').pop().toLowerCase()] || 'application/octet-stream'
    return new Response(bytes, {headers:{'Content-Type':type, 'Cache-Control':'no-store', 'X-Content-Type-Options':'nosniff'}})
  } catch {
    return new Response(null, {status:404})
  }
}

self.addEventListener('fetch', event => {
  const url = new URL(event.request.url)
  if (event.request.method !== 'GET' || !event.clientId || event.request.mode === 'navigate' ||
      url.origin !== base.origin || !url.pathname.startsWith(base.pathname)) return
  const name = decodeURIComponent(url.pathname.slice(base.pathname.length))
  if (!name || name.startsWith('_access/') || name === 'reader-worker.js') return
  event.respondWith(resource(event.clientId, name))
})
