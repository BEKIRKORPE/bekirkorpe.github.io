"""Canli TV: YouTube canli yayin yedeklerinin video kimligini gunceller.

kanallar.m3u'daki "youtube.com/embed/live_stream?channel=UC...&v=..." satirlari icin kanalin su anki
canli yayinlari bulunur; Turkiye'de acik, baska uygulamada oynatilabilen ve en uzun suredir yayinda olan
(7/24 ana yayin) secilir, &v= degeri ona yazilir. Sadece &v= tasiyan satirlara dokunulur.
Uygulama &v= varsa o videoyu acar; yoksa eskisi gibi live_stream (kanalin sectigi yayin).
"""
import json, re, urllib.request, urllib.parse

M3U = "canlitv/kanallar.m3u"
K = json.load(open("canlitv/diziler.json", encoding="utf-8"))["apiKey"]


def api(ep, **p):
    p["key"] = K
    u = "https://www.googleapis.com/youtube/v3/" + ep + "?" + urllib.parse.urlencode(p)
    try:
        return json.load(urllib.request.urlopen(u, timeout=20))
    except Exception as e:
        print("HATA", ep, e)
        return None


def en_iyi(cid):
    r = api("search", part="id", channelId=cid, eventType="live", type="video", maxResults=10, regionCode="TR")
    if r is None:
        return None
    ids = [it["id"]["videoId"] for it in r.get("items", [])]
    if not ids:
        return None
    v = api("videos", part="snippet,status,contentDetails,liveStreamingDetails", id=",".join(ids)) or {}
    aday = []
    for it in v.get("items", []):
        rr = it["contentDetails"].get("regionRestriction", {})
        if "TR" in rr.get("blocked", []) or ("allowed" in rr and "TR" not in rr["allowed"]):
            continue
        if not it["status"].get("embeddable", True):
            continue
        bas = it.get("liveStreamingDetails", {}).get("actualStartTime", "9999")
        baslik = it["snippet"].get("title", "")
        ana = 0 if re.search(r"canl[ıi] yay[ıi]n|7/24|24/7", baslik, re.I) else 1
        aday.append((ana, bas, it["id"], baslik))
    if not aday:
        return None
    aday.sort()
    print("SECILDI", cid, aday[0])
    return aday[0][2]


def main():
    s = open(M3U, encoding="utf-8").read()
    yeni = s
    for m in set(re.findall(r"youtube\.com/embed/live_stream\?channel=(UC[A-Za-z0-9_-]{22})&v=([A-Za-z0-9_-]{11})", s)):
        cid, eski = m
        vid = en_iyi(cid)
        if vid and vid != eski:
            yeni = yeni.replace("channel=%s&v=%s" % (cid, eski), "channel=%s&v=%s" % (cid, vid))
            print("GUNCELLENDI", cid, eski, "->", vid)
    if yeni != s:
        open(M3U, "w", encoding="utf-8").write(yeni)


main()
