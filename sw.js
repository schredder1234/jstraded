// Network-first service worker: the record must always be fresh, so the
// cache is only a fallback for offline opens (shows the last-seen page).
const CACHE = "jstraded-v1";
self.addEventListener("install", (e) => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(clients.claim()));
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  // Never cache account data (Supabase API): it's private and always live.
  if (new URL(e.request.url).hostname.endsWith(".supabase.co")) return;
  e.respondWith(
    fetch(e.request)
      .then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(e.request, copy));
        return res;
      })
      .catch(() => caches.match(e.request))
  );
});

// New-pick alerts (sent by notify_picks.py on Jose's Mac via Web Push).
self.addEventListener("push", (e) => {
  let d = {};
  try { d = e.data ? e.data.json() : {}; } catch (_) { d = { body: e.data && e.data.text() }; }
  e.waitUntil(self.registration.showNotification(d.title || "jstraded", {
    body: d.body || "New pick posted.",
    icon: "icon-192.png",
    badge: "icon-192.png",
    tag: "jstraded-picks",
    renotify: true,
    data: { url: d.url || "./" },
  }));
});
self.addEventListener("notificationclick", (e) => {
  e.notification.close();
  const url = new URL((e.notification.data && e.notification.data.url) || "./", self.registration.scope).href;
  e.waitUntil(clients.matchAll({ type: "window", includeUncontrolled: true }).then((list) => {
    for (const c of list) {
      if (c.url.startsWith(self.registration.scope) && "focus" in c) {
        return c.focus().then(() => ("navigate" in c ? c.navigate(url) : c));
      }
    }
    return clients.openWindow(url);
  }));
});
