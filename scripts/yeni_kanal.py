#!/usr/bin/env python3
"""
Canlı TV — yeni Türkiye kanallarını otomatik ekler (her gün bir kez, bkz. yeni_kanal.yml).

- Herkese açık iptv-org Türkiye listesindeki kanalları okur.
- Sadece .tr kanalları alınır. Yurt dışına kapalı ([Geo-blocked]) ve 7/24 olmayan ([Not 24/7]) girişler,
  lisanslı çocuk / film / spor / belgesel gibi kanallar ATLANIR.
- Her aday adres gerçekten açılıp yayın listesi (#EXTM3U) mi diye kanal_kontrol.dene() ile denenir.
  Açılan kanal canlitv/kanallar.m3u'ya eklenir (Türkiye kanalları bölümüne, "Yeni" grubunda).
- Bir çalıştırmada en fazla MAX_EKLE kanal eklenir. Denenip açılmayanlar 7 gün sonra tekrar denenir.
- Eklenen her kanal için "Yeni kanallar" konusuna yorum yazılır → GitHub e-posta gönderir.

Not: Bu kanallar resmî sunucudan değil, herkese açık listeden gelir. Telif/uygunluk kararı Bekir'e aittir;
yanlış bir kanal çıkarsa canlitv/kanallar.m3u'dan silinmesi yeterli.
"""
import datetime
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kanal_kontrol as K  # noqa: E402

MAX_EKLE = 3
YENIDEN_DENE_GUN = 7
ONBELLEK = os.path.join(K.ROOT, "scripts", "yeni_kanal_onbellek.json")
DRY = "--dry" in sys.argv

# Lisanslı / ana akım eğlence ve spor kanalları: otomatik eklenmez
HARIC = re.compile(
    r"cartoon|disney|nickelodeon|nick jr|\bfx\b|cine|sinema|film|movie|bein|spor|sport|eurosport|"
    r"tlc|discovery|national geo|\bmtv\b|comedy|kids|çocuk|cocuk|baby|boomerang|minika|tiji|amc|hbo|netflix|tabii",
    re.I,
)


def aday_listesi():
    """iptv-org Türkiye listesinden (ad, tvg-id, url) adaylarını döndürür."""
    body = urllib.request.urlopen(
        urllib.request.Request(K.IPTV_ORG, headers={"User-Agent": K.UA}), timeout=30
    ).read().decode("utf-8", "ignore")
    adaylar, ext = [], None
    for l in body.splitlines():
        if l.startswith("#EXTINF"):
            ext = l
        elif l.strip() and not l.startswith("#") and ext:
            m = re.search(r'tvg-id="([^"]+)"', ext)
            ad = ext.rsplit(",", 1)[-1].strip()
            tid = m.group(1).split("@")[0] if m else ""
            if tid.lower().endswith(".tr") and "[Geo-blocked]" not in ad and "[Not 24/7]" not in ad \
                    and not HARIC.search(ad):
                adaylar.append((re.sub(r"\s*\(.*?\)\s*", " ", ad).strip(), tid, l.strip()))
            ext = None
    return adaylar


def anahtar(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def main():
    satirlar, kayit = K.oku_m3u()
    mevcut_ad = {anahtar(k["ad"]) for k in kayit}
    mevcut_url = {k["url"] for k in kayit}
    mevcut_ad |= {anahtar(re.search(r',(.*)$', s).group(1)) for s in satirlar if s.startswith("#EXTINF") and "," in s}

    try:
        ON = json.load(open(ONBELLEK, encoding="utf-8"))
    except Exception:
        ON = {}
    bugun = datetime.date.today()

    eklenen = []
    for ad, tid, url in aday_listesi():
        if len(eklenen) >= MAX_EKLE:
            break
        if anahtar(ad) in mevcut_ad or url in mevcut_url:
            continue
        son = ON.get(url)
        if son and (bugun - datetime.date.fromisoformat(son)).days < YENIDEN_DENE_GUN:
            continue
        durum, neden = K.dene(url)
        if durum != "ok":
            ON[url] = bugun.isoformat()
            continue
        eklenen.append((ad, tid, url))
        mevcut_ad.add(anahtar(ad))
        mevcut_url.add(url)

    print("eklenecek:", [e[0] for e in eklenen], flush=True)
    if DRY:
        return
    json.dump(ON, open(ONBELLEK, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not eklenen:
        return

    yeni_satirlar = []
    for ad, tid, url in eklenen:
        yeni_satirlar += [f'#EXTINF:-1 tvg-id="{tid}" group-title="Yeni",{ad}', url]
    # Dünya bölümü marker'ından önce ekle (oku_m3u orada durur)
    idx = next((i for i, s in enumerate(satirlar) if s.startswith("# --- Dünya: kapalı")), len(satirlar))
    satirlar = satirlar[:idx] + ["# ---- Yeni (otomatik) ----"] + yeni_satirlar + satirlar[idx:]
    open(K.M3U, "w", encoding="utf-8").write("\n".join(satirlar) + "\n")
    bildir(eklenen)


def bildir(eklenen):
    tok, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not tok or not repo:
        return
    api = f"https://api.github.com/repos/{repo}/issues"
    hdr = {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json", "User-Agent": "yeni-kanal"}

    def istek(url, veri=None, yontem=None):
        yontem = yontem or ("POST" if veri is not None else "GET")
        req = urllib.request.Request(
            url, data=json.dumps(veri).encode() if veri is not None else None,
            headers=dict(hdr, **({"Content-Type": "application/json"} if veri is not None else {})), method=yontem)
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)

    metin = "@BEKIRKORPE 📺 Yeni kanal(lar) Canlı TV'ye otomatik eklendi (açılıp yayın listesi olduğu doğrulandı):\n\n" + \
        "\n".join(f"- **{ad}** — {url}" for ad, _, url in eklenen) + \
        "\n\nİstemezseniz `canlitv/kanallar.m3u` dosyasından satırını silin. " + \
        f"_{datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC_"
    try:
        acik = [i for i in istek(api + "?state=open&per_page=50") if i.get("title") == "Yeni kanallar"]
        if acik:
            istek(acik[0]["url"] + "/comments", {"body": metin}, "POST")
        else:
            istek(api, {"title": "Yeni kanallar", "body": "Otomatik eklenen yeni kanallar burada bildirilir."})
            acik = [i for i in istek(api + "?state=open&per_page=50") if i.get("title") == "Yeni kanallar"]
            istek(acik[0]["url"] + "/comments", {"body": metin}, "POST")
    except Exception as e:
        print("GitHub bildirimi gönderilemedi:", e, flush=True)


if __name__ == "__main__":
    main()
