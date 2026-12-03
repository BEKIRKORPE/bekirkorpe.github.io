#!/usr/bin/env python3
"""
Canlı TV — ek yedek adres arama robotu (kanal kontrolünden sonra, 8 saatte bir).

Bekir (3 Ara 2026): "Her kanalda 5-7 yedek adres olsun. Önce TEST etsin: bozuk adresi listeye koyarsak sağlam kanalı bozar."
- Her kanalın (tvg-id) açık listelerdeki (Free-TV/IPTV, iptv-org) aynı kanala ait adresleri toplanır.
- Listede zaten olan, imzalı/süreli (st, token, e, expires...) ve YouTube adresleri atlanır.
- Kalan her aday TEST edilir (kanal_kontrol.dene): sadece AÇIK olanlar eklenir. Yurt dışından (ABD) kapalı görünen
  adres yalnızca Türkiye'nin resmî sunucu ailesindense ("belirsiz") kabul edilir; başka yerde belirsiz adres EKLENMEZ.
- Eklenenler kanallar.m3u içinde "Robot ek yedekler" bölümüne yazılır; bölüm her çalışmada baştan kurulur,
  yani sonradan bozulan adres bir sonraki turda kendiliğinden listeden düşer.
- Türkiye kanallarında sadece resmî sunucu aileleri (kanal_kontrol.RESMI) kabul edilir; yabancı kanallarda açık listeler.
- Kanal başına en çok 7 adres (YouTube hariç). CNN Türk gibi gizli (#KAPALI|, #YEDEK|) satırlara dokunulmaz.
"""
import importlib.util
import os
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M3U = os.environ.get("YEDEK_M3U") or os.path.join(ROOT, "canlitv", "kanallar.m3u")
HEDEF = 7
BAS = "# --- Robot ek yedekler (yedek_ara.py yazar, elle düzenlemeyin) ---"
SON = "# --- Robot ek yedekler sonu ---"
DUNYA = "# --- Dünya: kapalı"
KAYNAK = ["https://raw.githubusercontent.com/Free-TV/IPTV/master/playlist.m3u8"]
IORG = "https://raw.githubusercontent.com/iptv-org/iptv/master/streams/{}.m3u"

spec = importlib.util.spec_from_file_location("k", os.path.join(ROOT, "scripts", "kanal_kontrol.py"))
k = importlib.util.module_from_spec(spec)
spec.loader.exec_module(k)


def norm(s):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"[ⓈⓉⒼ]", "", s.lower()))


def anahtar(u):
    p = urllib.parse.urlsplit(u)
    return (p.netloc.lower(), p.path)


def imzali(u):
    q = urllib.parse.parse_qs(urllib.parse.urlsplit(u).query)
    return any(x in q for x in ("st", "token", "e", "expires", "hdnts", "sig"))


def indir(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": k.UA})
        return urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "ignore")
    except Exception as e:
        print(f"  kaynak okunamadı: {url} ({e})", flush=True)
        return ""


def ayikla(metin):
    out, cur = [], None
    for l in metin.splitlines():
        l = l.strip()
        if l.startswith("#EXTINF"):
            if re.search(r"not 24/7", l, re.I):   # 3 Ara 2026: "7/24 değil" etiketli yayınlar eski kaydı döngüde oynatabiliyor (24 TV)
                cur = None
                continue
            tid = (re.search(r'tvg-id="([^"]*)"', l) or [None, ""])[1]
            c = (re.search(r'tvg-country="([^"]*)"', l) or [None, ""])[1].upper()[:2]
            cur = (tid.split("@")[0].lower(), norm(l.rsplit(",", 1)[-1]), c)
        elif l.startswith("http") and cur:
            out.append(cur + (l,))
    return out


def kendi_kanallar(metin):
    """Görünür kanallar: tvg-id → dict(ad, grup, ext, urls). Dünya bölümü, gizli ve #YEDEK satırları sayılmaz;
    robotun kendi bölümü de sayılmaz (her turda baştan kurulur)."""
    metin = re.sub(re.escape(BAS) + r".*?" + re.escape(SON) + r"\n?", "", metin, flags=re.S)
    chs, cur = {}, None
    for l in metin.splitlines():
        if l.startswith(DUNYA):
            break
        if l.startswith("#EXTINF"):
            if re.search(r"not 24/7", l, re.I):   # 3 Ara 2026: "7/24 değil" etiketli yayınlar eski kaydı döngüde oynatabiliyor (24 TV)
                cur = None
                continue
            tid = (re.search(r'tvg-id="([^"]*)"', l) or [None, ""])[1]
            ad = l.rsplit(",", 1)[-1].strip()
            g = (re.search(r'group-title="([^"]*)"', l) or [None, ""])[1]
            cur = tid or ad
            chs.setdefault(cur, dict(ad=ad, grup=g, urls=[]))
        elif l.startswith("#"):
            if l.startswith("#KAPALI|#EXTINF") or l.startswith("#YEDEK|#EXTINF"):
                cur = None
        elif l.strip() and cur:
            chs[cur]["urls"].append(l.strip())
    return chs


def main():
    metin = open(M3U, encoding="utf-8").read()
    chs = kendi_kanallar(metin)
    # gizli kanalları atla (id'si #KAPALI|/#YEDEK| ile görünen kanal aynı id'yle görünür de olabilir; gizli olanın görünür satırı yoktur)
    ulkeler = {"tr"} | {i.split("@")[0].rsplit(".", 1)[-1].lower() for i in chs if "." in i and len(i.split("@")[0].rsplit(".", 1)[-1]) == 2}
    havuz = []
    for u in KAYNAK:
        havuz += ayikla(indir(u))
    for cc in sorted(ulkeler):
        havuz += ayikla(indir(IORG.format(cc)))
    byid, byname = {}, {}
    for tid, n, c, u in havuz:
        if tid:
            byid.setdefault(tid, []).append(u)
        byname.setdefault(n, []).append((c, u))

    aday = {}
    for tid, d in chs.items():
        root = tid.split("@")[0].lower()
        ctry = root.rsplit(".", 1)[-1].upper()[:2] if "." in root else ""
        mevcut = {anahtar(u) for u in d["urls"]}
        sahip = len([u for u in d["urls"] if "youtube.com" not in u])
        if sahip >= HEDEF:
            continue
        c = list(byid.get(root, []))
        if len(norm(d["ad"])) >= 4:
            c += [u for cc, u in byname.get(norm(d["ad"]), []) if not ctry or not cc or cc == ctry]
        yeni = []
        for u in dict.fromkeys(c):
            if anahtar(u) in mevcut or imzali(u) or "youtube.com" in u:
                continue
            # Türkiye kanallarında proje kuralı (kanal_kontrol.py): yeni adres SADECE resmî yayın sunucu ailelerinden gelir
            if ctry == "TR" and not k.RESMI.search(urllib.parse.urlsplit(u).netloc):
                continue
            yeni.append(u)
            mevcut.add(anahtar(u))
        if yeni:
            aday[tid] = yeni
    urls = sorted({u for v in aday.values() for u in v})
    print(f"{len(aday)} kanal için {len(urls)} aday adres deneniyor", flush=True)
    with ThreadPoolExecutor(24) as ex:
        sonuc = dict(zip(urls, ex.map(lambda u: k.dene(u), urls)))

    satir, eklenen = [], 0
    for tid, yeni in aday.items():
        d = chs[tid]
        sahip = len([u for u in d["urls"] if "youtube.com" not in u])
        tr = tid.split("@")[0].lower().endswith(".tr")
        iyi = []
        for u in yeni:
            durum = sonuc[u][0]
            netloc = urllib.parse.urlsplit(u).netloc
            if durum == "ok" or (durum == "belirsiz" and tr and k.RESMI.search(netloc)):
                iyi.append(u)
        iyi = iyi[:max(0, HEDEF - sahip)]
        for u in iyi:
            satir += [f'#EXTINF:-1 tvg-id="{tid}" group-title="{d["grup"]}",{d["ad"]}', u]
            eklenen += 1
        print(f"  {d['ad']}: {sahip} adres var, {len(yeni)} aday denendi, {len(iyi)} sağlam eklendi", flush=True)

    metin = re.sub(re.escape(BAS) + r".*?" + re.escape(SON) + r"\n?", "", metin, flags=re.S)
    blok = (BAS + "\n" + "\n".join(satir) + "\n" + SON + "\n") if satir else ""
    i = metin.find(DUNYA)
    if i >= 0:
        yeni_metin = metin[:i].rstrip("\n") + "\n" + blok + metin[i:]
    else:
        yeni_metin = metin.rstrip("\n") + "\n" + blok
    if yeni_metin != metin or True:
        open(M3U, "w", encoding="utf-8").write(yeni_metin)
    print(f"Toplam {eklenen} sağlam yedek adres yazıldı", flush=True)


if __name__ == "__main__":
    main()
