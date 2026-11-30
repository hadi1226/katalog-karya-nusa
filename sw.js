// Service worker katalog: membuat katalog bisa diinstal dan tetap terbuka saat sinyal lemah.
// Halaman dan produk.csv selalu diambil terbaru dari internet dulu (agar harga selalu baru);
// salinan tersimpan hanya dipakai bila sedang offline. Foto disimpan supaya cepat dibuka.
var CACHE = "katalog-v1";
var INTI = ["./", "index.html", "produk.csv", "manifest.webmanifest", "gambar/wallpaper.jpg", "gambar/ikon-192.png"];

self.addEventListener("install", function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(INTI); }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener("activate", function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener("fetch", function (e) {
  var req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;
  var gambar = req.destination === "image";
  if (gambar) {
    // Foto: pakai simpanan dulu, ambil dari internet bila belum ada
    e.respondWith(caches.match(req).then(function (r) {
      return r || fetch(req).then(function (res) {
        if (res.ok) { var salin = res.clone(); caches.open(CACHE).then(function (c) { c.put(req, salin); }); }
        return res;
      });
    }));
  } else {
    // Halaman & data: internet dulu, simpanan bila offline
    e.respondWith(fetch(req).then(function (res) {
      if (res.ok) { var salin = res.clone(); caches.open(CACHE).then(function (c) { c.put(req, salin); }); }
      return res;
    }).catch(function () {
      return caches.match(req, { ignoreSearch: true }).then(function (r) { return r || caches.match("./"); });
    }));
  }
});
