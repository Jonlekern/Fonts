// Garde la page et ses deux paquets dans l'appareil : Kern-Lab marche sans réseau.
const GARDE_MANGER = "kern-lab-8ce31f9da9", GARDE = ["./", "LICENCES.txt", "kern-lab.webmanifest", "icone.svg", "icone-180.png", "icone-192.png", "icone-512.png", "moteur-32ce85300f.bin", "outil-66f81a3c93.bin"];
self.addEventListener("install", (e) => e.waitUntil(caches.open(GARDE_MANGER).then((c) => c.addAll(GARDE)).then(() => self.skipWaiting())));
self.addEventListener("activate", (e) => e.waitUntil(caches.keys()
  .then((noms) => Promise.all(noms.filter((n) => n.startsWith("kern-lab-") && n !== GARDE_MANGER).map((n) => caches.delete(n))))
  .then(() => self.clients.claim())));
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || !u.href.startsWith(self.registration.scope)) return;
  // La page : la plus récente d'abord, celle qu'on a gardée si le réseau manque. Le reste ne change jamais de contenu.
  const garde = () => caches.match(e.request, { ignoreSearch: true }).then((r) => r || (e.request.mode === "navigate" ? caches.match("./") : undefined));
  if (e.request.mode === "navigate") return e.respondWith(fetch(e.request).catch(() => garde().then((r) => r || Response.error())));
  e.respondWith(garde().then((r) => r || fetch(e.request)));
});
