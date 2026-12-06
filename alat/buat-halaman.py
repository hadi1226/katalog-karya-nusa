#!/usr/bin/env python3
"""Membuat halaman statis untuk Google (SEO) dari produk.csv.

Hasil:
  p/<id-produk>/index.html   satu halaman per produk (bisa diindeks Google & dibagikan dengan foto produk)
  k/<kategori>/index.html    satu halaman per kategori (daftar produk + harga)
  sitemap.xml                daftar semua halaman untuk Google Search Console

Jalankan dari folder katalog setiap kali produk.csv berubah:
  python3 alat/buat-halaman.py

Atau ambil data terbaru dari Google Sheets dulu (dipakai GitHub Actions otomatis):
  python3 alat/buat-halaman.py --sheet
  -> produk.csv diganti isi Google Sheets; bila tidak ada perubahan, halaman tidak dibuat ulang.
"""
import csv, html, json, os, re, shutil, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://hadi1226.github.io/katalog-karya-nusa/"
TOKO = "Karya Nusa Elektronik"
NOMOR_WA = "6282348740616"
TELP = "0823-4874-0616"
ALAMAT = "Jl. Nusa Indah Baru, Pontianak"
LINK_MAPS = "https://maps.app.goo.gl/iFYVdLZjE4ZvdNYr7"
GA = "G-3Y2S5G8GHY"
JAM = [("Senin – Sabtu", "08.00 – 18.00"), ("Minggu", "08.00 – 16.00")]
JAM_LD = [
    {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], "opens": "08:00", "closes": "18:00"},
    {"@type": "OpeningHoursSpecification", "dayOfWeek": "Sunday", "opens": "08:00", "closes": "16:00"},
]
SHEET_ID = "13_w-863YbiR4ogo85VkQsGL16Ne7N2Z8WtWB281Djbg"
SHEET_TAB = "Produk"
KOLOM_WAJIB = ["nama", "merek", "kategori", "harga", "foto"]
HARI_INI = date.today().isoformat()
E = lambda t: html.escape(str(t), quote=True)


def slug(t):
    return re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", str(t).lower()))


def angka(t):
    t = re.sub(r"[.,]\d{1,2}$", "", str(t or ""))
    d = re.sub(r"\D", "", t)
    return int(d) if d else 0


def rupiah(n):
    return "Rp " + f"{n:,}".replace(",", ".")


def pasangan(t):
    out = []
    for b in str(t or "").split("|"):
        b = b.strip()
        if not b:
            continue
        k, _, v = b.partition(":")
        out.append((k.strip(), v.strip()))
    return out


def link_wa(p):
    pesan = (f"Halo {TOKO}, saya mau tanya produk ini:\n\n*{p['nama']}*"
             + (f" ({p['merek']})" if p["merek"] else "") + "\n"
             + "Harga: " + (rupiah(p["harga"]) if p["harga"] else "-") + "\n\n"
             + ("Stoknya sedang habis, kapan kira-kira tersedia lagi?" if p["stok"] == 0 else "Apakah masih tersedia?"))
    from urllib.parse import quote
    return f"https://wa.me/{NOMOR_WA}?text=" + quote(pesan)


GAYA = """
:root{--hijau:#15803d;--hijau-tua:#116932;--hijau-muda:#d9f7e4;--teks:#1c2a22;--teks-2:#5f7468;--latar:#f6fbf8;--gelap:#1c2a22;--bayang:0 8px 22px rgba(30,60,40,.08)}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--teks);background:var(--latar) linear-gradient(180deg,var(--hijau-muda) 0,var(--latar) 300px) no-repeat;line-height:1.45;-webkit-font-smoothing:antialiased}
a{color:var(--hijau-tua)}
.isi{max-width:760px;margin:0 auto;padding:0 16px}
header{padding:16px 0 4px}
.merek-toko{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--teks)}
.merek-toko img{width:40px;height:40px;border-radius:50%;border:2px solid #fff;box-shadow:0 3px 10px rgba(0,0,0,.12)}
.merek-toko b{font-size:16px}
.jejak{font-size:13px;color:var(--teks-2);margin:14px 2px 10px}
.jejak a{text-decoration:none;font-weight:600}
.kartu{background:#fff;border-radius:24px;box-shadow:var(--bayang);padding:16px}
.foto{border-radius:18px;background:#eef4f0;display:grid;place-items:center;aspect-ratio:4/3}
.foto img{width:82%;height:86%;object-fit:contain;mix-blend-mode:multiply}
h1{font-size:23px;line-height:1.2;margin:4px 0 8px}
.merek{font-size:13px;font-weight:800;color:var(--hijau-tua);margin-top:14px}
.harga{display:inline-block;background:#fff4cc;color:#6b4f00;font-size:20px;font-weight:800;padding:6px 14px;border-radius:999px}
.harga-coret{color:#6b7c72;margin-left:8px;text-decoration:line-through}
.catatan{font-size:12px;color:var(--teks-2);margin:8px 2px 0}
.label{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0}
.label span{background:#f0f5f2;color:#3f5247;font-size:13px;font-weight:600;padding:4px 10px;border-radius:9px}
.tombol{display:flex;gap:10px;margin:16px 0 4px;flex-wrap:wrap}
.tombol a{flex:1 1 160px;display:flex;align-items:center;justify-content:center;gap:8px;min-height:48px;border-radius:999px;text-decoration:none;font-weight:700;font-size:15px;padding:0 16px}
.wa{background:var(--hijau);color:#fff}.ke-katalog{background:#fff;color:var(--hijau-tua);border:1.5px solid var(--hijau)}
.wa svg{width:18px;height:18px}
h2{font-size:13px;letter-spacing:1.4px;text-transform:uppercase;color:#4f7a60;margin:24px 4px 10px}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{padding:11px 0;border-bottom:1px solid #edf2ef;vertical-align:top}
tr:last-child th,tr:last-child td{border-bottom:0}
th{text-align:left;font-weight:500;color:var(--teks-2);padding-right:12px}
td{text-align:right;font-weight:700}
.bintang{color:#b86e00}
ul.lebih{list-style:none;margin:0;padding:0}
ul.lebih li{padding:10px 0}ul.lebih li+li{border-top:1px solid #edf2ef}
ul.lebih b{display:block}ul.lebih span{font-size:13px;color:var(--teks-2)}
.daftar{display:grid;gap:10px;grid-template-columns:repeat(2,minmax(0,1fr))}
@media(min-width:640px){.daftar{grid-template-columns:repeat(3,minmax(0,1fr))}}
.item{display:flex;flex-direction:column;background:#fff;border-radius:20px;box-shadow:var(--bayang);padding:8px 8px 12px;text-decoration:none;color:var(--teks)}
.item .foto{aspect-ratio:1}
.item small{font-size:12px;font-weight:800;color:var(--hijau-tua);margin:8px 4px 0}
.item b{font-size:14px;line-height:1.3;margin:2px 4px 6px}
.item .harga{font-size:14px;padding:3px 10px;margin:auto 4px 0;align-self:flex-start}
.toko{margin:24px 0 8px}
.toko p{margin:4px 0;font-size:14px}
.kat-lain{display:flex;flex-wrap:wrap;gap:8px}
.kat-lain a{background:#fff;border-radius:999px;padding:7px 14px;text-decoration:none;font-weight:700;font-size:13px;box-shadow:var(--bayang)}
footer{text-align:center;font-size:12px;color:var(--teks-2);padding:24px 16px 32px}
"""

IKON_WA = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/></svg>')


def halaman(judul, deskripsi, url, gambar, isi, jsonld, naik):
    """naik = jumlah '../' ke folder katalog."""
    up = "../" * naik
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in jsonld)
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(judul)}</title>
<meta name="description" content="{E(deskripsi)}">
<link rel="canonical" href="{E(url)}">
<meta name="theme-color" content="#d9f7e4">
<link rel="icon" type="image/png" sizes="192x192" href="{up}gambar/ikon-192.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{E(TOKO)}">
<meta property="og:locale" content="id_ID">
<meta property="og:title" content="{E(judul)}">
<meta property="og:description" content="{E(deskripsi)}">
<meta property="og:url" content="{E(url)}">
<meta property="og:image" content="{E(gambar)}">
<meta name="twitter:card" content="summary_large_image">
<script async src="https://www.googletagmanager.com/gtag/js?id={GA}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());
if(/^(localhost|127\\.)/.test(location.hostname)){{window['ga-disable-{GA}']=true;}}else{{gtag('config','{GA}');}}</script>
{ld}
<link rel="stylesheet" href="{up}halaman.css?v={HARI_INI}">
</head>
<body>
<div class="isi">
<header><a class="merek-toko" href="{up}"><img src="{up}gambar/ikon-192.png" alt="" width="40" height="40"><b>{E(TOKO)}</b></a></header>
{isi}
<section class="toko kartu" aria-label="Info toko">
<b>Kunjungi toko kami</b>
<p>{E(ALAMAT)} · <a href="{E(LINK_MAPS)}" target="_blank" rel="noopener">Petunjuk arah</a></p>
<p>{" · ".join(f"{E(h)} {E(j)}" for h, j in JAM)}</p>
<p>WhatsApp <a href="https://wa.me/{NOMOR_WA}" target="_blank" rel="noopener">{TELP}</a></p>
</section>
</div>
<footer>Harga dan stok dapat berubah sewaktu-waktu. Situs ini memakai Google Analytics untuk menghitung kunjungan.</footer>
</body>
</html>
"""


def main():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "produk.csv"), encoding="utf-8-sig")))
    # produk-tambahan.csv: produk yang belum ada di Google Sheets (sama seperti di katalog)
    tamb_path = os.path.join(ROOT, "produk-tambahan.csv")
    if os.path.exists(tamb_path):
        ada = {(r.get("nama") or "").strip().lower() for r in rows}
        for t in csv.DictReader(open(tamb_path, encoding="utf-8-sig")):
            nama = (t.get("nama") or "").strip().lower()
            if not nama or nama in ada:
                continue
            ada.add(nama)
            # tempatkan di antara produk sejenis (kategori + jenis) sesuai urutan harga
            harga_t = angka(t.get("harga"))
            sejenis = [i for i, r in enumerate(rows) if r.get("kategori") == t.get("kategori") and (r.get("jenis") or "") == (t.get("jenis") or "")]
            sekat = [i for i, r in enumerate(rows) if r.get("kategori") == t.get("kategori")]
            lebih = [i for i in sejenis if harga_t and angka(rows[i].get("harga")) > harga_t]
            posisi = lebih[0] if lebih else (sejenis[-1] + 1 if sejenis else (sekat[-1] + 1 if sekat else len(rows)))
            rows.insert(posisi, t)
    produk = []
    for r in rows:
        if not r.get("nama"):
            continue
        stok = (r.get("stok") or "").strip()
        produk.append({
            "id": slug(r["nama"]), "nama": r["nama"], "merek": r.get("merek", ""), "kategori": r.get("kategori") or "Lainnya",
            "jenis": r.get("jenis", ""), "harga": angka(r.get("harga")), "harga_normal": angka(r.get("harga_normal")),
            "foto": r.get("foto", ""), "stok": None if stok == "" else angka(stok),
            "spek": pasangan(r.get("spesifikasi")), "lebih": pasangan(r.get("kelebihan")), "ket": r.get("keterangan", ""),
        })
    kategori = []
    for p in produk:
        if p["kategori"] not in kategori:
            kategori.append(p["kategori"])

    open(os.path.join(ROOT, "halaman.css"), "w", encoding="utf-8").write(GAYA.strip() + "\n")

    # bersihkan hasil lama
    for d in ("p", "k"):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)

    toko_ld = {"@type": "ElectronicsStore", "name": TOKO, "telephone": "+" + NOMOR_WA,
               "address": {"@type": "PostalAddress", "streetAddress": "Jl. Nusa Indah Baru", "addressLocality": "Pontianak",
                           "addressRegion": "Kalimantan Barat", "postalCode": "78124", "addressCountry": "ID"},
               "url": BASE, "image": BASE + "gambar/ikon-512.png", "hasMap": LINK_MAPS}
    kat_link = lambda naik: '<div class="kat-lain">' + "".join(
        f'<a href="{"../" * naik}k/{slug(k)}/">{E(k)}</a>' for k in kategori) + "</div>"

    url_semua = [BASE] + [BASE + f"k/{slug(k)}/" for k in kategori]

    for p in produk:
        url = BASE + f"p/{p['id']}/"
        foto = BASE + "foto/" + p["foto"] if p["foto"] else BASE + "gambar/og.jpg"
        promo = p["harga_normal"] > p["harga"] > 0
        label = [v for k, v in p["spek"] if k.lower() in ("kapasitas", "ukuran", "daya listrik", "daya", "resolusi")][:3]
        lokasi = f" di {ALAMAT.split(', ')[-1]}"
        nama_lengkap = p["nama"] if not p["merek"] or p["merek"].lower() in p["nama"].lower() else f"{p['merek']} {p['nama']}"
        judul = f"{nama_lengkap} – {rupiah(p['harga']) if p['harga'] else 'Harga'}{lokasi} | {TOKO}"
        desk = (f"{p['merek']} {p['nama']}. Harga {rupiah(p['harga'])}. " if p["harga"] else f"{p['merek']} {p['nama']}. ") + \
               ", ".join(f"{k} {v}" for k, v in p["spek"][:3]) + f". Tersedia di {TOKO}, {ALAMAT}. Pesan via WhatsApp {TELP}."
        spek = "".join(f"<tr><th>{E(k)}</th><td>{'<span class=bintang>' + E(v) + '</span>' if re.fullmatch(r'[★☆]+', v) else E(v)}</td></tr>"
                       for k, v in p["spek"] if v)
        lebih = "".join(f"<li><b>{E(k)}</b>{'<span>' + E(v) + '</span>' if v else ''}</li>" for k, v in p["lebih"])
        isi = f"""
<nav class="jejak"><a href="../../">Katalog</a> › <a href="../../k/{slug(p['kategori'])}/">{E(p['kategori'])}</a></nav>
<main class="kartu">
<div class="foto"><img src="../../foto/{E(p['foto'])}" alt="{E(p['nama'])}" width="600" height="600"></div>
{f'<div class="merek">{E(p["merek"])}</div>' if p['merek'] else ''}
<h1>{E(p['nama'])}</h1>
<div><span class="harga">{rupiah(p['harga']) if p['harga'] else 'Hubungi kami'}</span>{f'<span class="harga-coret">{rupiah(p["harga_normal"])}</span>' if promo else ''}</div>
{'<div class="label">' + ''.join(f'<span>{E(l)}</span>' for l in label) + '</div>' if label else ''}
<div class="tombol">
<a class="wa" href="{E(link_wa(p))}" target="_blank" rel="noopener">{IKON_WA}{'Tanya stok' if p['stok'] == 0 else 'Chat penjual'}</a>
<a class="ke-katalog" href="../../#produk={E(p['id'])}">Buka di katalog &amp; keranjang</a>
</div>
<p class="catatan">Harga per {date.today().strftime('%d-%m-%Y')}, dapat berubah sewaktu-waktu. Harga terbaru selalu ada di katalog.</p>
{f'<h2>Spesifikasi</h2><table>{spek}</table>' if spek else ''}
{f'<h2>Kelebihan</h2><ul class="lebih">{lebih}</ul>' if lebih else ''}
{'' if spek or lebih or not p['ket'] else f'<h2>Keterangan</h2><p>{E(p["ket"])}</p>'}
</main>
<h2>Kategori lain</h2>
{kat_link(2)}
"""
        ld_produk = {
            "@context": "https://schema.org", "@type": "Product", "name": p["nama"], "image": [foto],
            "description": desk, "sku": p["id"], "category": p["kategori"],
            "brand": {"@type": "Brand", "name": p["merek"]} if p["merek"] else None,
            "additionalProperty": [{"@type": "PropertyValue", "name": k, "value": v} for k, v in p["spek"] if v] or None,
        }
        if p["harga"]:
            ld_produk["offers"] = {
                "@type": "Offer", "url": url, "priceCurrency": "IDR", "price": p["harga"],
                "priceValidUntil": f"{date.today().year + 1}-12-31", "itemCondition": "https://schema.org/NewCondition",
                "availability": "https://schema.org/OutOfStock" if p["stok"] == 0 else "https://schema.org/InStock",
                "seller": toko_ld,
            }
        ld_produk = {k: v for k, v in ld_produk.items() if v is not None}
        ld_jejak = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Katalog", "item": BASE},
            {"@type": "ListItem", "position": 2, "name": p["kategori"], "item": BASE + f"k/{slug(p['kategori'])}/"},
            {"@type": "ListItem", "position": 3, "name": p["nama"], "item": url}]}
        d = os.path.join(ROOT, "p", p["id"])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
            halaman(judul, desk, url, foto, isi, [ld_produk, ld_jejak], 2))
        url_semua.append(url)

    for k in kategori:
        ps = [p for p in produk if p["kategori"] == k]
        harga = [p["harga"] for p in ps if p["harga"]]
        merek = sorted({p["merek"] for p in ps if p["merek"]})
        url = BASE + f"k/{slug(k)}/"
        judul = f"Harga {k} Terbaru di Pontianak – {len(ps)} Model | {TOKO}"
        desk = (f"Daftar harga {k} di {TOKO}, Pontianak: {len(ps)} model dari {', '.join(merek)}"
                + (f", mulai {rupiah(min(harga))}" if harga else "") + f". Pesan via WhatsApp {TELP}.")
        daftar = "".join(
            f'<a class="item" href="../../p/{p["id"]}/"><span class="foto"><img src="../../foto/{E(p["foto"])}" alt="" loading="lazy" width="300" height="300"></span>'
            f'<small>{E(p["merek"])}</small><b>{E(p["nama"])}</b><span class="harga">{rupiah(p["harga"]) if p["harga"] else "Hubungi kami"}</span></a>'
            for p in ps)
        isi = f"""
<nav class="jejak"><a href="../../">Katalog</a> › {E(k)}</nav>
<h1>Harga {E(k)} di Pontianak</h1>
<p class="catatan" style="font-size:14px;margin:0 2px 14px">{len(ps)} model dari {E(', '.join(merek))}{f', mulai {rupiah(min(harga))}' if harga else ''}. Harga dapat berubah sewaktu-waktu.</p>
<p><a class="ke-katalog" style="display:inline-block;padding:10px 16px;border-radius:999px;border:1.5px solid var(--hijau);text-decoration:none;font-weight:700;background:#fff" href="../../">Buka katalog lengkap (cari, bandingkan, keranjang)</a></p>
<div class="daftar">{daftar}</div>
<h2>Kategori lain</h2>
{kat_link(2)}
"""
        ld = {"@context": "https://schema.org", "@type": "ItemList", "name": f"{k} – {TOKO}",
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + f"p/{p['id']}/", "name": p["nama"]}
                                  for i, p in enumerate(ps)]}
        d = os.path.join(ROOT, "k", slug(k))
        os.makedirs(d, exist_ok=True)
        foto = BASE + "foto/" + ps[0]["foto"] if ps and ps[0]["foto"] else BASE + "gambar/og.jpg"
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(halaman(judul, desk, url, foto, isi, [ld], 2))

    # Tautan kategori di bagian bawah index.html (bisa dibaca Google tanpa JavaScript)
    idx = os.path.join(ROOT, "index.html")
    s = open(idx, encoding="utf-8").read()
    blok = ('<!-- KATEGORI-SEO: diisi otomatis oleh alat/buat-halaman.py -->\n<nav class="kat-seo" aria-label="Daftar harga per kategori">Daftar harga: '
            + " · ".join(f'<a href="k/{slug(k)}/">{E(k)}</a>' for k in kategori) + "</nav>\n<!-- /KATEGORI-SEO -->")
    s2 = re.sub(r"<!-- KATEGORI-SEO:.*?<!-- /KATEGORI-SEO -->", lambda m: blok, s, flags=re.S)
    if s2 != s:
        open(idx, "w", encoding="utf-8").write(s2)

    peta = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    peta += [f"  <url><loc>{E(u)}</loc><lastmod>{HARI_INI}</lastmod></url>" for u in url_semua]
    peta.append("</urlset>")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(peta) + "\n")
    print(f"{len(produk)} halaman produk, {len(kategori)} halaman kategori, sitemap {len(url_semua)} URL")


def ambil_sheet():
    """Unduh tab Produk dari Google Sheets dan simpan sebagai produk.csv.
    Mengembalikan True bila isinya berubah. Berhenti dengan error bila data tampak rusak."""
    import io, urllib.parse, urllib.request
    url = (f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&headers=1&sheet="
           + urllib.parse.quote(SHEET_TAB))
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "katalog-karya-nusa"}), timeout=60) as r:
        jenis = r.headers.get("Content-Type", "")
        teks = r.read().decode("utf-8")
    if "text/csv" not in jenis:
        sys.exit(f"Google Sheets tidak mengirim CSV ({jenis}). Apakah aksesnya masih 'Siapa saja yang memiliki link'?")
    baris = list(csv.DictReader(io.StringIO(teks)))
    kolom = [k.strip().lower() for k in (baris[0].keys() if baris else [])]
    kurang = [k for k in KOLOM_WAJIB if k not in kolom]
    if kurang:
        sys.exit(f"Kolom wajib hilang di Google Sheets: {', '.join(kurang)}. Tidak ada yang diubah.")
    baris = [{k.strip().lower(): (v or "").strip() for k, v in b.items() if k} for b in baris]
    baris = [b for b in baris if b.get("nama")]
    lama_path = os.path.join(ROOT, "produk.csv")
    lama = list(csv.DictReader(open(lama_path, encoding="utf-8-sig"))) if os.path.exists(lama_path) else []
    # Pengaman: jangan ikut kosong bila baris di Sheets terhapus tidak sengaja
    if lama and len(baris) < len(lama) * 0.5:
        sys.exit(f"Jumlah produk di Google Sheets turun drastis ({len(lama)} -> {len(baris)}). "
                 "Dibatalkan demi keamanan; perbarui manual bila memang disengaja.")
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=kolom, lineterminator="\r\n", extrasaction="ignore")
    w.writeheader(); w.writerows(baris)
    baru = "\ufeff" + buf.getvalue()
    sekarang = open(lama_path, encoding="utf-8", newline="").read() if os.path.exists(lama_path) else ""
    if baru == sekarang:
        print(f"Google Sheets: {len(baris)} produk, tidak ada perubahan.")
        return False
    open(lama_path, "w", encoding="utf-8", newline="").write(baru)
    print(f"Google Sheets: {len(baris)} produk, produk.csv diperbarui (sebelumnya {len(lama)}).")
    return True


if __name__ == "__main__":
    if "--sheet" in sys.argv[1:]:
        if not ambil_sheet() and "--paksa" not in sys.argv[1:]:
            sys.exit(0)
    sys.exit(main())
