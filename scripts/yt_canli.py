"""Canli TV: YouTube canli yayin yedeklerinin video kimligini gunceller.

kanallar.m3u'daki butun "youtube.com/embed/live_stream?channel=UC..." satirlari icin kanalin su anki
canli yayinlari bulunur; Turkiye'de acik, baska uygulamada oynatilabilen ve en uzun suredir yayinda olan
(7/24 ana yayin) secilir, &v= degeri ona yazilir (yoksa eklenir).
Uygulama &v= varsa o videoyu acar; yoksa eskisi gibi live_stream (kanalin sectigi yayin).
"""
import json, os, re, time, urllib.request, urllib.parse

M3U = "canlitv/kanallar.m3u"
ONB = "scripts/yt_canli_onbellek.json"   # canli yayini olmayan kanal 6 saatte bir aranir (kota)
BEKLE = 6 * 3600
K = json.load(open("canlitv/diziler.json", encoding="utf-8"))["apiKey"]


def api(ep, **p):
    p["key"] = K
    u = "https://www.googleapis.com/youtube/v3/" + ep + "?" + urllib.parse.urlencode(p)
    try:
        return json.load(urllib.request.urlopen(u, timeout=20))
    except Exception as e:
        print("HATA", ep, e)
        return None


def hala_iyi(vid):
    """Kayitli video hala canli, Turkiye'de acik ve gomulebilir mi? (1 kota birimi; aramaya gerek kalmaz)"""
    v = api("videos", part="snippet,status,contentDetails", id=vid) or {}
    for it in v.get("items", []):
        rr = it["contentDetails"].get("regionRestriction", {})
        if it["snippet"].get("liveBroadcastContent") != "live":
            return False
        if "TR" in rr.get("blocked", []) or ("allowed" in rr and "TR" not in rr["allowed"]):
            return False
        return it["status"].get("embeddable", True)
    return False


def en_iyi(cid):
    # 1) Türkiye bölgesiyle canlı arama 2) bölgesiz canlı arama
    # 3) kanalın en yeni videoları arasında "live" olanlar (arama indeksi geride kalırsa)
    denemeler = [("TR", "live"), (None, "live"), (None, None)]
    for rc, ev in denemeler:
        kw = dict(part="id", channelId=cid, type="video", maxResults=10)
        if ev:
            kw["eventType"] = ev
        else:
            kw["order"] = "date"
        if rc:
            kw["regionCode"] = rc
        r = api("search", **kw)
        if r is None:
            print("ARAMA_HATA", cid, rc, ev)
            continue
        ids = [it["id"]["videoId"] for it in r.get("items", [])]
        print("ARAMA", cid, rc, ev, "sonuc", len(ids))
        if not ids:
            continue
        v = api("videos", part="snippet,status,contentDetails,liveStreamingDetails", id=",".join(ids)) or {}
        aday = []
        for it in v.get("items", []):
            rr = it["contentDetails"].get("regionRestriction", {})
            canli = it["snippet"].get("liveBroadcastContent") == "live"
            print("  VIDEO", it["id"], it["snippet"].get("liveBroadcastContent"), "bloke", rr.get("blocked", []), "gomulebilir", it["status"].get("embeddable"))
            if not canli:
                continue
            if "TR" in rr.get("blocked", []) or ("allowed" in rr and "TR" not in rr["allowed"]):
                continue
            if not it["status"].get("embeddable", True):
                continue
            bas = it.get("liveStreamingDetails", {}).get("actualStartTime", "9999")
            baslik = it["snippet"].get("title", "")
            ana = 0 if re.search(r"canl[ıi] yay[ıi]n|7/24|24/7", baslik, re.I) else 1
            aday.append((ana, bas, it["id"], baslik))
        if aday:
            aday.sort()
            print("SECILDI", cid, rc, ev, aday[0])
            return aday[0][2]
    return None


def main():
    s = open(M3U, encoding="utf-8").read()
    try:
        onb = json.load(open(ONB, encoding="utf-8"))
    except Exception:
        onb = {}
    yeni = s
    # Butun YouTube canli yayin satirlari: &v= yoksa eklenir, varsa guncellenir. Sonraki ekler (&oncelik=1) korunur.
    acik = "\n".join(l for l in s.splitlines() if not l.startswith("#"))   # gizli (#KAPALI) kanallar aranmaz
    for tam, cid, eski in set(re.findall(r"(youtube\.com/embed/live_stream\?channel=(UC[A-Za-z0-9_-]{22})(?:&v=([A-Za-z0-9_-]{11}))?)(?![A-Za-z0-9_-])", acik)):
        if eski and hala_iyi(eski):
            print("AYNI", cid, eski)
            continue
        if not eski and time.time() - onb.get(cid, 0) < BEKLE:
            print("BEKLIYOR", cid)
            continue
        vid = en_iyi(cid)
        hedef = "youtube.com/embed/live_stream?channel=%s" % cid + ("&v=%s" % vid if vid else "")
        if vid:
            onb.pop(cid, None)
        else:
            onb[cid] = int(time.time())
            print("CANLI YOK", cid)   # eski kimlik silinir, uygulama kanalin kendi sectigi yayini acar
        if hedef != tam:
            yeni = re.sub(re.escape(tam) + r"(?![A-Za-z0-9_-])", hedef, yeni)
            print("GUNCELLENDI", cid, eski, "->", vid)
    if yeni != s:
        open(M3U, "w", encoding="utf-8").write(yeni)
    json.dump(onb, open(ONB, "w", encoding="utf-8"), indent=1, sort_keys=True)


main()
