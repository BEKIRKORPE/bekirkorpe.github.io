#!/usr/bin/env python3
"""
Canlı TV — bir yayın adresini istenen ülkeden dener (29.12.26, Bekir: "sanki o ülkedeymişiz gibi").

GitHub'ın sunucuları Türkiye dışında olduğu için robotun kendi denemesi yanıltabiliyor. Burada ücretsiz Globalping
(jsDelivr) kullanılır: adres, o ülkedeki gönüllü bilgisayarlardan açılır. Önce liste, sonra listenin içindeki yayın denenir
(KRT'deki gibi "cevap veriyor ama içi boş" adresler böyle yakalanır).

Sonuç: acik | kapali | engelli (o ülkeye kapalı, 401/403/451) | belirsiz (denenemedi; karar için kullanılmaz)
Önce ev interneti noktaları kullanılır; o ülkede yoksa veri merkezinden denenir ve "kapalı ülke" kararı verilmez (belirsiz).
Hak: üyeliksiz saatte 250 deneme. 22 Şubat 2027'den sonra ücretsiz üyelik şart: GitHub > Settings > Secrets > GLOBALPING_TOKEN.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.globalping.io/v1/measurements"
NOKTA = 3              # ülke başına kaç bilgisayardan denenir
HAK = [90]             # bir çalışmada en çok bu kadar deneme (nokta sayısı kadar düşer)
iz = []                # sınama çıktısı: hangi adres ne cevap verdi (kısa)
_evsiz = set()         # ev interneti noktası olmayan ülkeler
_dur = [""]            # servis "hak doldu / üyelik gerekli" derse o çalışmada bir daha sorulmaz


def _istek(url, veri=None):
    h = {"Content-Type": "application/json", "User-Agent": "korpesoft-canlitv-robot (github.com/bekirkorpe)"}
    tok = os.environ.get("GLOBALPING_TOKEN")
    if tok:
        h["Authorization"] = "Bearer " + tok
    r = urllib.request.Request(url, data=json.dumps(veri).encode() if veri else None, headers=h)
    with urllib.request.urlopen(r, timeout=30) as c:
        return json.load(c)


def _olc(url, ulke, basliklar, istek, yontem="GET"):
    """→ [(kod, gövde, yönlendirme, ev interneti mi)] ya da neden (str). Önce ev interneti noktaları, o ülkede yoksa hepsi."""
    if _dur[0]:
        return _dur[0]
    if HAK[0] < NOKTA:
        return "bu çalışmanın deneme hakkı bitti"
    p = urllib.parse.urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        return "adres denenemez"
    rq = {"method": yontem, "path": p.path or "/"}
    if p.query:
        rq["query"] = p.query
    if basliklar:
        rq["headers"] = basliklar
    sec = {"request": rq, "protocol": p.scheme.upper()}
    if p.port:
        sec["port"] = p.port
    HAK[0] -= NOKTA
    try:
        veri = {"type": "http", "target": p.hostname, "limit": NOKTA, "measurementOptions": sec,
                "locations": [{"country": ulke, "tags": ["eyeball-network"]}]}
        try:
            if ulke in _evsiz:
                veri["locations"] = [{"country": ulke}]
            m = istek(API, veri)
        except urllib.error.HTTPError as e:
            if e.code != 422 or ulke in _evsiz:
                raise
            _evsiz.add(ulke)
            veri["locations"] = [{"country": ulke}]
            m = istek(API, veri)
        son = time.time() + 20
        while True:
            time.sleep(1.5)
            s = istek(API + "/" + m["id"])
            if s.get("status") != "in-progress":
                break
            if time.time() > son:
                return "deneme zaman aşımına uğradı"
    except urllib.error.HTTPError as e:
        if e.code == 422:
            return "bu ülkede deneme noktası yok"
        if e.code == 429:
            _dur[0] = "saatlik deneme hakkı dolu"
        elif e.code == 401:
            _dur[0] = "Globalping üyelik anahtarı gerekiyor (GLOBALPING_TOKEN)"
        return _dur[0] or f"servis hatası {e.code}"
    except Exception as e:
        return "servise ulaşılamadı: " + str(e)[:60]
    out = []
    for r in s.get("results", []):
        t = r.get("result", {})
        ev = "eyeball-network" in (r.get("probe", {}).get("tags") or [])
        if t.get("status") == "finished":
            y = next((v for k, v in (t.get("headers") or {}).items() if k.lower() == "location"), None)
            out.append((t.get("statusCode") or 0, t.get("rawBody") or "", y[0] if isinstance(y, list) and y else y, ev))
        elif t.get("status") == "failed":
            out.append((0, "", None, ev))      # bağlanamadı
        # "offline": bilgisayar o an kapalı → sayılmaz
        bas = t.get("headers") or {}
        iz.append(f"{yontem} {t.get('statusCode')} {bas.get('content-type') or bas.get('Content-Type')} {bas.get('content-length') or bas.get('Content-Length')} {url[:160]} | {(t.get('rawBody') or t.get('rawOutput') or '')[:350]}")
    return out or "deneme noktaları cevap vermedi"


def _adim(url, ulke, basliklar, istek):
    """Bir adres; yönlendirmeleri (en çok 3) izler. → (durum, neden, gövde, son adres)"""
    for _ in range(4):
        s = _olc(url, ulke, basliklar, istek)
        if isinstance(s, str):
            return "belirsiz", s, "", url
        iyi = next((g for k, g, y, _ in s if 200 <= k < 300 and "#EXTM3U" in g[:2000]), None)
        if iyi is not None:
            return "acik", "", iyi, url
        yon = next((y for k, g, y, _ in s if k in (301, 302, 303, 307, 308) and y), None)
        if not yon:
            break
        url = urllib.parse.urljoin(url, yon)
    kodlar = [k for k, _, _, _ in s]
    if any(k in (429, 500, 502, 503, 504) for k in kodlar):
        return "belirsiz", "sunucu yoğun", "", url
    if any(k in (401, 403, 451) for k in kodlar):
        if any(k in (401, 403, 451) and ev for k, _, _, ev in s):
            return "engelli", "", "", url
        return "belirsiz", "veri merkezinden denendi, yayın bunu engelliyor; evden açılabilir", "", url
    if any(200 <= k < 300 for k in kodlar):
        return "kapali", "yayın yerine başka bir sayfa geliyor", "", url
    return "kapali", "sunucuya bağlanılamıyor" if not any(kodlar) else f"adres yok ({max(kodlar)})", "", url


def dene(url, ulke, referer=None, istek=_istek):
    """→ (durum, neden)"""
    b = {"Referer": referer} if referer else {}
    d, n, g, son = _adim(url, ulke, b, istek)
    if d != "acik":
        return d, n
    satir = [x.strip() for x in g.splitlines()]
    ic = next((x for x in satir if x and not x.startswith("#")), None)
    if ic is None:
        return ("belirsiz", "liste kısaltıldı") if len(g) >= 9900 else ("kapali", "listenin içi boş")
    if any(x.startswith("#EXTINF") for x in satir) and ".m3u8" not in ic:
        return _parca(son, g, ulke, b, istek)                     # doğrudan yayın parçaları
    d, n, g, son = _adim(urllib.parse.urljoin(son, ic), ulke, b, istek)
    if d == "acik":
        return _parca(son, g, ulke, b, istek)
    return (d, n) if d != "kapali" else (d, "liste geliyor ama içindeki yayın açılmıyor")


def _parca(url, g, ulke, b, istek, yeniden=True):
    """Yayının son görüntü parçası gerçekten geliyor mu? (Euro Star: listeler geliyordu ama görüntü gelmiyordu)"""
    p = [x.strip() for x in g.splitlines() if x.strip() and not x.strip().startswith("#")]
    if not p:
        return "kapali", "yayın boş"
    if "#EXT-X-ENDLIST" in g:
        return "kapali", "canlı yayın değil, bitmiş kayıt"
    # gövde 10.000 karakterde kesilmiş olabilir: son satır yarım kalmasın
    u = urllib.parse.urljoin(url, p[-2] if len(g) >= 9900 and len(p) > 1 else p[-1])
    s = _olc(u, ulke, b, istek, "HEAD")
    if isinstance(s, str):
        return "belirsiz", "liste geliyor, görüntü denenemedi: " + s
    k = [x[0] for x in s]
    if any(200 <= x < 400 for x in k):
        return "acik", ""
    if any(x in (400, 405, 501) for x in k):   # sunucu HEAD sorgusunu tanımıyor
        return "acik", "görüntü ayrıca doğrulanamadı"
    if yeniden:   # canlı yayında parça birkaç saniyede değişir: listeyi bir kez daha alıp yeni parçayı dene
        d, _, g2, _ = _adim(url, ulke, b, istek)
        if d == "acik":
            return _parca(url, g2, ulke, b, istek, False)
    return "kapali", f"liste geliyor ama görüntü gelmiyor ({max(k) or 'bağlantı yok'})"


METIN = {"acik": "✅ açılıyor", "kapali": "❌ açılmıyor", "engelli": "🚫 bu ülkeye kapalı", "belirsiz": "❔ denenemedi"}


def metin(durum, neden):
    return METIN[durum] + (f" ({neden})" if neden else "")


DENEME = [("TR", "https://tv8-live.daioncdn.net/tv8/tv8.m3u8"), ("TR", "https://tv8.daioncdn.net/tv8/tv8.m3u8?app=7ddc255a-ef47-4e81-ab14-c0e5f2949788&ce=3"),
          ("DE", "https://tv8-live.daioncdn.net/tv8/tv8.m3u8"),
          ("AZ", "https://tv8-live.daioncdn.net/tv8/tv8.m3u8"),
          ("AZ", "https://operativmm.az/tvs/space/stream8/index.m3u8"), ("AZ", "https://az.tvstream.az/hls/stream8/stream.m3u8"),
          ("RU", "https://rferl-ingest.akamaized.net/hls/live/2121657/tvmc05/master.m3u8"),
          ("BG", "http://85.11.189.178:8080/bTV/index.m3u8"),
          ("TR", "https://raw.githubusercontent.com/yaskar661-lgtm/stream/refs/heads/main/filbox/krthd.m3u8"),
          ("TR", "https://parsa-tv.ya267961.workers.dev/Euro-Star"), ("TR", "https://dogusdyg-eurostar.lg.mncdn.com/dogusdyg_eurostar/live/playlist.m3u8"),
          ("DE", "https://dogusdyg-eurostar.lg.mncdn.com/dogusdyg_eurostar/live/playlist.m3u8"),
          ("TR", "https://tv-trtbelgesel.medya.trt.com.tr/master.m3u8"),
          ("DE", "https://tv-trtbelgesel.medya.trt.com.tr/master.m3u8")]

if __name__ == "__main__":   # python3 scripts/ulke_dene.py DE https://... | adres verilmezse sonucu bilinen adreslerle kendini sınar
    HAK[0] = 200
    son = []
    for ul, u in [(sys.argv[1], x) for x in sys.argv[2:]] or DENEME:
        iz.clear()
        d, n = dene(u, ul, "https://tvstream.az/" if "tvstream.az" in u else None)
        son.append(dict(ulke=ul, adres=u, durum=d, neden=n, ev=ul not in _evsiz, iz=iz[:9] if d != "engelli" else []))
        print(ul, metin(d, n), u, flush=True)
    json.dump(dict(zaman=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), sonuc=son),
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ulke_deneme_sonuc.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
