// Lets a saved tour open with no signal. The page (index.html) does the saving; this file only answers from what is saved.
// One website can hold several tours, so each tour's store is named after its own address.
const STORE = "audio-tour:" + self.registration.scope;
const SLOW = 4000; // milliseconds to wait for a weak signal before opening the saved page

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (event) => event.waitUntil(self.clients.claim()));

self.addEventListener("fetch", (event) => {
  const { request } = event;
  const scope = self.registration.scope;
  if (request.method !== "GET" || !request.url.startsWith(scope)) return;
  const path = request.url.slice(scope.length).split(/[?#]/)[0];
  if (request.mode === "navigate" && (path === "" || path === "index.html")) event.respondWith(page(request));
  else if (path.startsWith("audio/")) event.respondWith(clip(request, scope + path));
});

// The newest page when there is signal, the saved one when there isn't.
async function page(request) {
  const store = await caches.open(STORE);
  const saved = await store.match(self.registration.scope);
  if (!saved) return fetch(request);
  const online = fetch(request).then((reply) => (reply.status >= 400 ? saved : reply), () => saved);
  return Promise.race([online, new Promise((done) => setTimeout(done, SLOW, saved))]);
}

// Sound files never change under the same name, so a saved one is always right.
async function clip(request, url) {
  const store = await caches.open(STORE);
  const saved = await store.match(url);
  if (!saved) return fetch(request);
  const range = /^bytes=(\d+)-(\d*)$/.exec(request.headers.get("Range") || "");
  if (!range) return saved;
  // Safari asks for sound in pieces and doesn't play it from a full reply, so cut the piece it wants.
  const sound = await saved.blob();
  const start = Number(range[1]);
  const end = Math.min(range[2] ? Number(range[2]) : sound.size - 1, sound.size - 1);
  if (start > end) return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${sound.size}` } });
  return new Response(sound.slice(start, end + 1), {
    status: 206,
    headers: {
      "Content-Type": "audio/mpeg",
      "Content-Length": String(end - start + 1),
      "Content-Range": `bytes ${start}-${end}/${sound.size}`,
      "Accept-Ranges": "bytes",
    },
  });
}
