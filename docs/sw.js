// Outage Ahead: keep the page usable with no internet after one visit.
// Own files: network first (fresh data), cache as fallback. Other hosts (map, fonts): cache first.
const CACHE = "outage-ahead-v1";
const CORE = ["./", "index.html", "data.js",
  "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js",
  "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css"];
const TAGS = ["alameda", "contracosta", "kern", "marin", "monterey", "nevada", "placer", "plumas", "sacramento",
  "sanfrancisco", "sanjoaquin", "sanmateo", "santaclara", "santacruz", "solano", "sonoma"];
self.addEventListener("install", e => e.waitUntil(caches.open(CACHE)
  .then(c => c.addAll(CORE.concat(TAGS.map(t => `checklists/${t}.html`)))).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(caches.keys()
  .then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  const host = new URL(e.request.url).hostname, own = host === location.hostname;
  // map tiles are not stored (too many); only this site, the map library and the fonts are
  if (!own && !/cdnjs\.cloudflare\.com|fonts\.(googleapis|gstatic)\.com/.test(host)) return;
  e.respondWith(own
    ? fetch(e.request).then(r => { const c = r.clone(); caches.open(CACHE).then(k => k.put(e.request, c)); return r; })
        .catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || caches.match("index.html")))
    : caches.match(e.request).then(hit => hit || fetch(e.request).then(r => {
        const c = r.clone(); caches.open(CACHE).then(k => k.put(e.request, c)); return r; })));
});
