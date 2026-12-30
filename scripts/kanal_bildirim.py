#!/usr/bin/env python3
"""
Canlı TV — kullanıcı bildirimi ile kanal kontrolü (her 10 dakikada bir çalışır, bkz. kanal_bildirim.yml).

Uygulama, bir kanal bütün adreslerini denedikten sonra açılmazsa istatistik sunucusuna (Supabase) "açılmadı"
yazar (her telefon bir kanalı 20 dk'da bir, yani aynı kişi tekrar tekrar sayılmaz). Bu betik farklı telefon sayısına bakar:
  - Popüler kanal (CNN Türk, Star, ATV...): son 30 dakikada >= 20 farklı telefon
  - Küçük kanal: son 24 saatte >= 5 farklı telefon
Eşik aşılınca kanal HEMEN denenir (kanal_kontrol.main(only=...)), kapalıysa yeni adres aranır, sonuç
"Kanal bildirimleri" konusuna @BEKIRKORPE ile yazılır (GitHub e-posta gönderir). Aynı kanal 6 saatte bir bildirilir.
Adres düzelmezse kanalın resmî YouTube canlı yayını aranır ve yedek olarak kendiliğinden eklenir (30.11.26).
Telefonlar Türkiye içindeki testtir; GitHub'daki 8 saatlik kontrol yurt dışından yapılır, ikisi birbirini tamamlar.
"""
import datetime
import json
import os
import re
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kanal_kontrol as KK  # noqa: E402
import ulke_dene as UD  # noqa: E402

SUPA = "https://njovzzztvxdmrqlfrcvo.supabase.co/rest/v1/rpc/ks_kanal_sorun_ozet"
ANON = os.environ.get("SUPABASE_ANON") or "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5qb3Z6enp0dnhkbXJxbGZyY3ZvIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODQwMjQ1ODUsImV4cCI6MjA5OTYwMDU4NX0.CyqsTEx_XjqmDkN9KzdHmQjmfuE45q9rUONIAniTPPE"
SUPA_ULKE = "https://njovzzztvxdmrqlfrcvo.supabase.co/rest/v1/rpc/ks_kanal_sorun_ulke_ozet"
APP = "com.korpesoft.canlitv"
ESIK_ULKE_KISI = 2      # aynı ülkeden, 3 günde en az bu kadar farklı kullanıcı
ESIK_ULKE_TOPLAM = 3    # ya da yurt dışının toplamından en az bu kadar kullanıcı
# Kullanıcıların çoğunun olduğu ülkeler (Avrupa + Azerbaycan/Türk dünyası). ABD vb. çok az kullanıcı olduğu için sayılmaz.
ONEMLI_ULKE = {"DE", "AZ", "RU", "BG", "FR", "AT", "BE", "CH", "GR", "NL", "GB", "IT", "ES", "SE", "DK", "NO", "PL", "RO",
               "TM", "UZ", "KZ", "GE", "CY", "MK", "XK", "RS", "BA", "AL", "UA", "IR"}
# Yalnız YouTube'dan açılan kanalların eski kimlikleri: listesini yenilememiş telefonlardan gelen bildirim sayılmaz,
# yoksa robot çalışmayan eski adresi yeniden ekler (29.12.26: KRT, Sözcü)
YALNIZ_YT = {"cnnturk.tr", "krt.tr", "sozcutv.tr"}
YT_YASAK = {"nowtv.tr"}  # YouTube yayını Türkiye'de kapalı; asla YouTube yedeği eklenmez
ESIK_POPULER_30DK = 20
ESIK_KUCUK_GUN = 5
TEKRAR_SAAT = 6
# Düzeltme denendikten 1 saat sonra bildirim hâlâ geliyorsa (son 60 dakikada ≥2 kişi) çözüm tutmamıştır: 6 saat beklemeden
# yeni adres aranır. Bir kanal için 24 saatte en çok TEKRAR_MAX deneme (liste şişmesin, e-posta yağmasın).
TEKRAR_BEKLE_DK = 60
TEKRAR_MAX = 6
SUPA_SAAT = "https://njovzzztvxdmrqlfrcvo.supabase.co/rest/v1/rpc/ks_kanal_sorun_saat"
ONBELLEK = os.path.join(KK.ROOT, "scripts", "bildirim_onbellek.json")
BASLIK = "Kanal bildirimleri"

# Popüler kanallar: uygulamadaki sabit ulusal liste + CNN Türk (ad, boşluksuz/küçük harf/Türkçe harfsiz)
POPULER = {"trt1", "trthaber", "trtspor", "trtcocuk", "trtbelgesel", "atv", "kanald", "showtv", "startv", "star", "tv8",
           "nowtv", "now", "kanal7", "beyaztv", "ahaber", "aspor", "teve2", "tv85", "halktv", "haberturk", "haberturktv",
           "ntv", "haberglobal", "tv100", "360tv", "cnnturk", "cnnturk.tr"}


def sade(s):
    s = (s or "").lower()
    for a, b in (("ç", "c"), ("ğ", "g"), ("ı", "i"), ("ö", "o"), ("ş", "s"), ("ü", "u")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]", "", s)


def populer_mi(kanal, ad):
    k = sade(kanal.split(".")[0])
    return k in POPULER or sade(ad) in POPULER


def tetikler(satirlar, simdi=None):
    """satirlar: ks_kanal_sorun_ozet çıktısı → eşiği aşan kanallar (saf mantık, test edilebilir)."""
    out = []
    for r in satirlar:
        pop = populer_mi(r["kanal"], r.get("ad") or "")
        if pop and r["son30"] >= ESIK_POPULER_30DK:
            out.append(dict(r, tur="popüler", neden=f"son 30 dakikada {r['son30']} farklı kullanıcı (eşik {ESIK_POPULER_30DK})"))
        elif not pop and r["son24"] >= ESIK_KUCUK_GUN:
            out.append(dict(r, tur="küçük", neden=f"son 24 saatte {r['son24']} farklı kullanıcı (eşik {ESIK_KUCUK_GUN})"))
    return out


def ulke_tetikler(satirlar):
    """satirlar: ks_kanal_sorun_ulke_ozet çıktısı (kanal, ad, ulke, kisi24, kisi3g) → yurt dışında açılmadığı bildirilen
    kanallar. Aynı ülkeden ESIK_ULKE_KISI kişi ya da toplam ESIK_ULKE_TOPLAM kişi (saf mantık, test edilebilir)."""
    gruplar = {}
    for r in satirlar:
        if r["ulke"] not in ONEMLI_ULKE:
            continue
        g = gruplar.setdefault(r["kanal"], {"kanal": r["kanal"], "ad": r.get("ad") or "", "ulkeler": {}})
        g["ulkeler"][r["ulke"]] = max(r["kisi3g"], g["ulkeler"].get(r["ulke"], 0))
    out = []
    for g in gruplar.values():
        toplam = sum(g["ulkeler"].values())
        en_cok = max(g["ulkeler"].values())
        if en_cok >= ESIK_ULKE_KISI or toplam >= ESIK_ULKE_TOPLAM:
            g["toplam"] = toplam
            g["ulke_metin"] = ", ".join(f"{u} {n}" for u, n in sorted(g["ulkeler"].items(), key=lambda x: -x[1]))
            out.append(g)
    return out


def tekrar_gerekli(kanal, onb, saatlik, simdi):
    """Düzeltme sonrası 1 saat geçti ve son 60 dakikada hâlâ ≥2 kişi bildiriyor mu? (saf mantık, test edilebilir)"""
    son = onb.get(kanal)
    if not son or kanal not in saatlik:
        return False
    if (simdi - datetime.datetime.fromisoformat(son)).total_seconds() < TEKRAR_BEKLE_DK * 60:
        return False
    sayac = onb.get("_deneme", {}).get(kanal)
    if sayac and (simdi - datetime.datetime.fromisoformat(sayac[1])).total_seconds() < 86400 and sayac[0] >= TEKRAR_MAX:
        return False
    return True


def saatlik_al():
    req = urllib.request.Request(SUPA_SAAT, data=json.dumps({"p_app": APP}).encode(), method="POST",
                                 headers={"apikey": ANON, "Authorization": "Bearer " + ANON, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return {x["kanal"]: x for x in json.load(r)}


# 30.12.26: ülkede bilerek gizlenmiş kanallar (ks_kanal_ulke_gizli) bildirim listesinden çıkarılır
SUPA_GIZLI = "https://njovzzztvxdmrqlfrcvo.supabase.co/rest/v1/rpc/ks_kanal_ulke_gizli"


def ulke_gizli_kanallar(ulke):
    req = urllib.request.Request(SUPA_GIZLI, data=json.dumps({"p_app": APP, "p_ulke": ulke}).encode(), method="POST",
                                 headers={"apikey": ANON, "Authorization": "Bearer " + ANON, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        metin = json.load(r) or ""
    return {x.strip().lower().split("@")[0].split(".")[0] for x in metin.split("\n") if x.strip()}


def gizli_ulke_cikar(satirlar):
    cache, out = {}, []
    for r in satirlar:
        u = r.get("ulke") or ""
        if u not in cache:
            try:
                cache[u] = ulke_gizli_kanallar(u)
            except Exception as e:
                cache[u] = set()
                print("Ülke gizli listesi okunamadı:", u, e, flush=True)
        if r["kanal"].lower().split("@")[0].split(".")[0] not in cache[u]:
            out.append(r)
    return out


def ulke_ozet_al():
    req = urllib.request.Request(SUPA_ULKE, data=json.dumps({"p_app": APP}).encode(), method="POST",
                                 headers={"apikey": ANON, "Authorization": "Bearer " + ANON, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def ozet_al():
    req = urllib.request.Request(SUPA, data=json.dumps({"p_app": APP}).encode(), method="POST",
                                 headers={"apikey": ANON, "Authorization": "Bearer " + ANON, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def github(url, veri=None, yontem=None):
    tok = os.environ.get("GITHUB_TOKEN")
    hdr = {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json", "User-Agent": "kanal-bildirim"}
    if veri is not None:
        hdr["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=json.dumps(veri).encode() if veri is not None else None, headers=hdr,
                                 method=yontem or ("POST" if veri is not None else "GET"))
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def e_posta(metin):
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not os.environ.get("GITHUB_TOKEN") or not repo:
        print(metin, flush=True)
        return
    api = f"https://api.github.com/repos/{repo}/issues"
    acik = [i for i in github(api + "?state=open&per_page=50") if i.get("title") == BASLIK]
    if acik:
        github(acik[0]["url"] + "/comments", {"body": metin})
    else:
        github(api, {"title": BASLIK, "body": metin})


# --- 30.11.26 (Bekir: "kullanıcılar dokunup şikâyet çoğalırsa hemen yeni adres bulunup güncellensin") ---
# Kanalın kendi adresi düzelmediyse resmî YouTube canlı yayını aranır ve yedek olarak listeye kendiliğinden eklenir
# (uygulama adresler açılmazsa YouTube'dan açar; güncelleme gerekmez). Sadece hak sahibi hesap: hesap adı kanal adıyla
# eşleşmeli, en az 100 bin abone, yayın Türkiye'de açık ve uygulamada oynatılabilir olmalı. Emin değilse eklemez.
YT_MIN_ABONE = 100000


def yt_api(ep, **p):
    try:
        p["key"] = json.load(open(os.path.join(KK.ROOT, "canlitv", "diziler.json"), encoding="utf-8"))["apiKey"]
        u = "https://www.googleapis.com/youtube/v3/" + ep + "?" + urllib.parse.urlencode(p)
        return json.load(urllib.request.urlopen(u, timeout=20))
    except Exception as e:
        print("YouTube hatası:", ep, e, flush=True)
        return {}


def youtube_yedek(tid, ad):
    """Kanala resmî YouTube canlı yayınını yedek ekler. Dönüş: eklenen hesap adı ya da None."""
    satirlar = open(KK.M3U, encoding="utf-8").read().split("\n")
    bit = next((i for i, l in enumerate(satirlar) if l.startswith("# --- Dünya: kapalı")), len(satirlar))
    tidk = (tid or "").lower().split("@")[0]
    idx = []
    for i in range(bit):
        l = satirlar[i]
        if not l.startswith("#EXTINF"):
            continue
        t = (re.search(r'tvg-id="([^"]*)"', l) or [None, ""])[1].lower().split("@")[0]
        if (tidk and t == tidk) or (not tidk and sade(l.rsplit(",", 1)[-1]) == sade(ad)):
            idx.append(i)
    if not idx:
        return None
    if any(i + 1 < len(satirlar) and "youtube.com/" in satirlar[i + 1] for i in idx):
        return None   # zaten YouTube yedeği var (yt_canli.py güncel tutar)
    kanal_ad = satirlar[idx[0]].rsplit(",", 1)[-1].strip()
    r = yt_api("search", part="snippet", q=kanal_ad + " canlı yayın", type="video", eventType="live", regionCode="TR", maxResults=5)
    its = r.get("items", [])
    if not its:
        return None
    hes = {c["id"]: c for c in yt_api("channels", part="snippet,statistics", id=",".join({i["snippet"]["channelId"] for i in its})).get("items", [])}
    vid = {v["id"]: v for v in yt_api("videos", part="status,contentDetails", id=",".join(i["id"]["videoId"] for i in its)).get("items", [])}
    for it in its:
        c = hes.get(it["snippet"]["channelId"])
        v = vid.get(it["id"]["videoId"])
        if not c or not v:
            continue
        ha, ka = sade(c["snippet"]["title"]), sade(kanal_ad)
        if not ka or not (ha == ka or ha == ka + "tv" or ka == ha + "tv" or ha.startswith(ka) and len(ha) - len(ka) <= 3):
            continue
        if int(c["statistics"].get("subscriberCount", 0)) < YT_MIN_ABONE:
            continue
        rr = v["contentDetails"].get("regionRestriction", {})
        if "TR" in rr.get("blocked", []) or ("allowed" in rr and "TR" not in rr["allowed"]) or not v["status"].get("embeddable", True):
            continue
        ilk = satirlar[idx[0]]
        tid_attr = (re.search(r'tvg-id="([^"]*)"', ilk) or [None, ""])[1]
        grp = (re.search(r'group-title="([^"]*)"', ilk) or [None, ""])[1]
        ext = ("#KAPALI|" if ilk.startswith("#KAPALI|") else "") + "#EXTINF:-1 " + (f'tvg-id="{tid_attr}" ' if tid_attr else "") + f'group-title="{grp}",{kanal_ad}'
        satirlar[idx[-1] + 2:idx[-1] + 2] = [ext.replace("#KAPALI|", ""), f"https://www.youtube.com/embed/live_stream?channel={c['id']}&v={it['id']['videoId']}"]
        open(KK.M3U, "w", encoding="utf-8").write("\n".join(satirlar))
        print("YouTube yedeği eklendi:", kanal_ad, c["snippet"]["title"], flush=True)
        return f"{c['snippet']['title']} ({int(c['statistics'].get('subscriberCount', 0)):,} abone)".replace(",", ".")
    return None


# --- 2.12.26 (Bekir: "robot yurt dışından açık görüyor ama Türkiye'de açılmıyor; güncelleme yapmadan çözülsün") ---
# Türkiye'deki telefonlar eşik kadar bildirirse ama robot (yurt dışından) kanalı "açık" görürse robotun testine güvenilmez:
# kanalın yeni olası adresleri (iptv-org + aynı sunucu ailesindeki tahminler) denenir, çalışanlar kanalın ALTINA yedek
# olarak eklenir. Uygulama ilk adres açılmazsa sıradakini dener; böylece Türkiye'de açılan adres bulunursa kanal güncellemesiz düzelir.
TR_YEDEK_MAX = 2
TR_ADRES_TAVAN = 4   # bir kanalda en çok bu kadar adres varsa yenisi eklenmez


def tr_sorunlu_mu(t):
    """Eşik Türkiye'den gelen telefonlarla aşıldı mı? (saf mantık, test edilebilir)"""
    pop = populer_mi(t["kanal"], t.get("ad") or "")
    return (pop and t.get("tr30", 0) >= ESIK_POPULER_30DK) or (not pop and t.get("tr24", 0) >= ESIK_KUCUK_GUN)


def tr_yedek_adres(tid, ad, dene=None, iptv=None, tahmin=None, sil=(), basa=False, kotu=()):
    """Kanala çalışan yedek adresler ekler (en çok TR_YEDEK_MAX). Dönüş: eklenen adreslerin listesi.
    sil: robotun daha önce eklediği ama işe yaramayan adresler → listeden silinir (orijinal adreslere dokunulmaz).
    basa: True ise yeni adresler kanalın birinci sırasına konur (robot bunu KULLANMAZ: orijinal adres hep ilk sırada kalır).
    kotu: daha önce işe yaramadığı anlaşılan adresler, bir daha aday olmaz."""
    dene = dene or KK.dene
    satirlar = open(KK.M3U, encoding="utf-8").read().split("\n")
    bit = next((i for i, l in enumerate(satirlar) if l.startswith("# --- Dünya: kapalı")), len(satirlar))
    tidk = (tid or "").lower().split("@")[0]
    idx, mevcut = [], set()
    for i in range(bit):
        l = satirlar[i]
        if l.startswith("#KAPALI|"):
            l = l[len("#KAPALI|"):]
        if l.startswith("#EXTINF"):
            t = (re.search(r'tvg-id="([^"]*)"', l) or [None, ""])[1].lower().split("@")[0]
            if (tidk and t == tidk) or (not tidk and sade(l.rsplit(",", 1)[-1]) == sade(ad)):
                idx.append(i)
                if i + 1 < len(satirlar):
                    mevcut.add(satirlar[i + 1].replace("#KAPALI|", "").strip())
    sil = set(sil)
    kotu = set(kotu) | sil
    if sil:
        # silinecek (robotun eklediği, tutmayan) adresleri çıkar; kanalda en az bir adres kalmalı
        kalan = mevcut - sil
        if kalan and idx:
            for i in sorted(idx, reverse=True):
                if i + 1 < len(satirlar) and satirlar[i + 1].replace("#KAPALI|", "").strip() in sil:
                    del satirlar[i:i + 2]
            mevcut = kalan
            idx = []
            for i in range(min(bit, len(satirlar))):
                l = satirlar[i].replace("#KAPALI|", "", 1) if satirlar[i].startswith("#KAPALI|") else satirlar[i]
                if l.startswith("#EXTINF"):
                    t = (re.search(r'tvg-id="([^"]*)"', l) or [None, ""])[1].lower().split("@")[0]
                    if (tidk and t == tidk) or (not tidk and sade(l.rsplit(",", 1)[-1]) == sade(ad)):
                        idx.append(i)
        else:
            sil = set()
    if not idx or len(mevcut) >= TR_ADRES_TAVAN:
        if sil:
            open(KK.M3U, "w", encoding="utf-8").write("\n".join(satirlar))
        return []   # kanalın zaten yeterince adresi var; liste şişmesin
    adaylar = []
    for u in (iptv() if iptv else KK.iptv_org()).get(tidk, []):
        adaylar.append(u)
    for u in list(mevcut):
        if "youtube.com/" not in u:
            adaylar.extend((tahmin or KK.tahminler)(u))
    yeni = []
    for u in adaylar:
        if u in mevcut or u in kotu or u in yeni or len(yeni) >= TR_YEDEK_MAX:
            continue
        try:
            durum = dene(u)[0]
        except Exception:
            continue
        if durum == "ok":
            yeni.append(u)
    if not yeni:
        if sil:
            open(KK.M3U, "w", encoding="utf-8").write("\n".join(satirlar))
        return []
    ilk = satirlar[idx[0]].replace("#KAPALI|", "")
    ekle = []
    for u in yeni:
        ekle += [ilk, u]
    if basa:
        satirlar[idx[0]:idx[0]] = ekle
    else:
        satirlar[idx[-1] + 2:idx[-1] + 2] = ekle
    open(KK.M3U, "w", encoding="utf-8").write("\n".join(satirlar))
    print("Türkiye için yedek adres eklendi:", ad, yeni, flush=True)
    return yeni


# --- 29.12.26 (Bekir: "sanki o ülkedeymişiz gibi denesin"): bildirimin geldiği ülkeden gerçek deneme (ulke_dene.py) ---
DUNYA = "https://iptv-org.github.io/iptv/index.country.m3u"   # uygulamanın dünya listesi (kendi listemizde olmayan kanallar)
_dunya = []


def dunya_listesi():
    if not _dunya:
        try:
            q = urllib.request.Request(DUNYA, headers={"User-Agent": KK.UA})
            _dunya.append(urllib.request.urlopen(q, timeout=60).read().decode("utf-8", "ignore"))
        except Exception as e:
            print("Dünya listesi okunamadı:", e, flush=True)
            _dunya.append("")
    return _dunya[0]


def gizli_kanallar(metin):
    """Bilerek kapatılan (yalnız gizleme satırı olan, görünür satırı olmayan) kanalların kimlikleri."""
    def kimlik(on):
        return {m.lower().split("@")[0] for m in re.findall(r'^' + re.escape(on) + r'#EXTINF[^\n]*?tvg-id="([^"]+)"', metin, re.M)}
    adresli = {m.lower().split("@")[0] for m in
               re.findall(r'^#KAPALI\|#EXTINF[^\n]*?tvg-id="([^"]+)"[^\n]*\n(?:#KAPALI\|)?https?://', metin, re.M)}
    return kimlik("#KAPALI|") - kimlik("") - adresli


def kanal_adresleri(tid, liste=None, dunya=None):
    """Kanalın denenecek adresleri [(adres, referer)]: önce kendi listemiz, orada yoksa dünya listesi. YouTube hariç."""
    tid = (tid or "").lower().split("@")[0]
    for kaynak in (lambda: liste if liste is not None else open(KK.M3U, encoding="utf-8").read(), dunya or dunya_listesi):
        out, ref, bizim = [], None, False
        for l in kaynak().split("\n"):
            l = l.strip()
            if l.startswith("#EXTINF"):
                bizim = (re.search(r'tvg-id="([^"]*)"', l) or [None, ""])[1].lower().split("@")[0] == tid
                ref = (re.search(r'http-referrer="([^"]*)"', l) or [None, None])[1]
            elif bizim and l.startswith("http"):
                if "youtube.com/" not in l and l not in [x[0] for x in out]:
                    out.append((l, ref))
                bizim = False
        if out:
            return out[:4]
    return []


def deneme_ulkeleri(t):
    """Bildirimlerin geldiği ülkeler (en çok 2, çoktan aza). Türkiye'den bildirim varsa Türkiye de denenir."""
    out = [u for u, _ in re.findall(r"([A-Z]{2}) (\d+)", t.get("ulke_metin") or "")]
    return (["TR"] + out if tr_sorunlu_mu(t) else out or ["TR"])[:2]


def ulkeden_dene(t, dene=None, adresler=None):
    """→ (e-posta satırları, {ülke: {adres: durum}})"""
    dene = dene or UD.dene
    satir, sonuc = "", {}
    ad = adresler if adresler is not None else kanal_adresleri(t["kanal"])
    for u in deneme_ulkeleri(t) if ad else []:
        r = [(a,) + tuple(dene(a, u, ref)) for a, ref in ad]
        sonuc[u] = {a: d for a, d, _ in r}
        satir += f"  - 🌍 **{u}** ülkesinden deneme: " + "; ".join(f"{i}. adres {UD.metin(d, n)}" for i, (a, d, n) in enumerate(r, 1)) + "\n"
        ds = [d for _, d, _ in r]
        if "acik" in ds and ds[0] in ("kapali", "engelli"):
            satir += "    - Öndeki adres açılmıyor, arkadaki açılıyor: kanal geç açılır. Claude'a söyle, sırası düzeltilsin.\n"
        elif all(d == "engelli" for d in ds):
            satir += "    - Yayıncı bu ülkeyi kapatmış; adres değiştirmek çözmez.\n"
    return satir, sonuc


def ulkeli_dene(ulke, dene=None, ulkeden=None):
    """Yedek aday denemesi: adres bildirimin geldiği ülkeden denenir; denenemezse eskisi gibi robotun kendi sonucu geçer."""
    def f(u):
        d, n = (ulkeden or UD.dene)(u, ulke)
        return ("ok", n) if d == "acik" else ("kapali", n) if d in ("kapali", "engelli") else (dene or KK.dene)(u)
    return f


def main():
    try:
        satirlar = ozet_al()
    except Exception as e:
        print("Sunucudan okunamadı:", e, flush=True)
        return
    simdi = datetime.datetime.utcnow()
    try:
        onb = json.load(open(ONBELLEK, encoding="utf-8"))
    except Exception:
        onb = {}
    try:
        ulkeler = {g["kanal"]: g for g in ulke_tetikler(gizli_ulke_cikar(ulke_ozet_al()))}
    except Exception as e:
        ulkeler = {}
        print("Ülke bildirimleri okunamadı:", e, flush=True)
    yeni = []
    ana = tetikler(satirlar)
    ana_idler = {t["kanal"] for t in ana}
    for k, g in ulkeler.items():
        if k not in ana_idler:
            ana.append({"kanal": k, "ad": g["ad"], "son30": 0, "son24": 0, "tr30": 0, "tr24": 0, "yd30": 0,
                        "yd24": g["toplam"], "tur": "yurt dışı",
                        "neden": f"son 3 günde yurt dışından {g['toplam']} farklı kullanıcı ({g['ulke_metin']})"})
    try:
        saatlik = saatlik_al()
    except Exception as e:
        saatlik = {}
        print("Saatlik bildirimler okunamadı:", e, flush=True)
    for k, x in saatlik.items():   # eşik altında kalsa bile: düzeltilen kanalda hâlâ bildirim varsa yeniden dene
        if k not in {t["kanal"] for t in ana} and tekrar_gerekli(k, onb, saatlik, simdi):
            ana.append({"kanal": k, "ad": x.get("ad") or "", "son30": 0, "son24": x["kisi"], "tr30": 0, "tr24": x["kisi"],
                        "yd30": 0, "yd24": 0, "tur": "tekrar",
                        "neden": f"düzeltmeden 1 saat sonra son 60 dakikada hâlâ {x['kisi']} kişi açamıyor"})
    atla = YALNIZ_YT | gizli_kanallar(open(KK.M3U, encoding="utf-8").read())   # bilerek kapatılanlar için bildirim yapılmaz
    ana = [t for t in ana if t["kanal"].lower().split("@")[0] not in atla]
    for t in ana:
        if t["kanal"] in ulkeler:
            t["ulke_metin"] = ulkeler[t["kanal"]]["ulke_metin"]
        son = onb.get(t["kanal"])
        if son and (simdi - datetime.datetime.fromisoformat(son)).total_seconds() < TEKRAR_SAAT * 3600 \
                and not tekrar_gerekli(t["kanal"], onb, saatlik, simdi):
            continue
        yeni.append(t)
    if not yeni:
        print("Eşiği aşan yeni kanal yok.", flush=True)
        return
    # 30.12.26 (Bekir): yurt dışı deneme hakkı saatlik sınırlı; en çok yurt dışı bildirimi olan kanal önce denensin
    # 30.12.26: talep sırası (14 günlük deneme sayısı, scripts/talep_sirasi.json); listede olmayanlar sona
    try:
        talep = json.load(open(os.path.join(KK.ROOT, "scripts", "talep_sirasi.json"), encoding="utf-8")).get("sira", {})
    except Exception:
        talep = {}
    yeni.sort(key=lambda t: (-talep.get(t["kanal"].lower().split("@")[0].split(".")[0], 0),
                             -t.get("yd24", 0), -t.get("son24", 0)))
    print("Eşik aşıldı:", [t["kanal"] for t in yeni], flush=True)
    sonuc = {}
    try:
        for o in KK.main(only={t["kanal"].lower() for t in yeni}) or []:
            sonuc[o["id"]] = o
    except Exception as e:
        print("Kanal denemesi başarısız:", e, flush=True)
    govde = "@BEKIRKORPE 📢 Kullanıcılar bu kanallar için \"açılmıyor\" dedi:\n"
    for t in yeni:
        o = sonuc.get(t["kanal"].lower())
        govde += f"\n- **{t['ad'] or t['kanal']}** ({t['tur']}) — {t['neden']}. Türkiye {t['son24']-t['yd24'] if t['tur'] != 'yurt dışı' else 0}, yurt dışı {t['yd24']} (24 saat/3 gün)\n"
        if t.get("ulke_metin"):
            govde += f"  - Ülkelere göre (3 gün, farklı kullanıcı): {t['ulke_metin']}\n"
        ulk = {}
        try:
            # 30.12.26: yurt dışında son 24 saatte ilk adresi açılmış kanal yeniden denenmez (kota tasarrufu)
            acik_son = onb.setdefault("_yd_acik", {}).get(t["kanal"])
            if t["tur"] == "yurt dışı" and acik_son and (simdi - datetime.datetime.fromisoformat(acik_son)).total_seconds() < 86400:
                ek_satir, ulk = "  - Robot: bu kanal yurt dışında son 24 saatte açıldığı için ülke denemesi atlandı.\n", {"atlandi": {"": "acik"}}
            else:
                ek_satir, ulk = ulkeden_dene(t)
                if any(v and next(iter(v.values())) == "acik" for v in ulk.values()):
                    onb["_yd_acik"][t["kanal"]] = simdi.isoformat(timespec="seconds")
            govde += ek_satir
        except Exception as e:
            print("Ülkeden deneme yapılamadı:", t["kanal"], e, flush=True)
        if o is None and not ulk:
            govde += "  - Robot: bu kanalın sunucudan denenecek doğrudan adresi yok (YouTube/yedek). Kanalı elle kontrol et.\n"
        elif o is None:
            pass   # kendi listemizde olmayan (dünya listesinden gelen) kanal: ülkeden deneme sonucu yukarıda
        elif o["durum"] == "yenilendi":
            govde += f"  - Robot: eski adres kapalıydı, **yeni adres bulundu ve listeye eklendi**: {o['yeni']}\n"
        elif o["durum"] in ("acik", "belirsiz") and any(d != "belirsiz" for v in ulk.values() for d in v.values()):
            pass   # ülkeden gerçek deneme sonucu var; robotun yurt dışından tahmini yazılmaz
        elif o["durum"] == "acik":
            govde += "  - Robot: yurt dışından kanal **açılıyor**; sorun Türkiye'ye özel olabilir (yurt dışına açık, içeride kapalı/token). Telefonda dene.\n"
        elif o["durum"] == "belirsiz":
            govde += "  - Robot: yurt dışından denenemedi (Türkiye'ye özel adres). Kullanıcılar açamıyorsa adres değişmiş olabilir; Claude'a yeni adres bulmasını söyle.\n"
        else:
            govde += "  - Robot: **bütün adresler kapalı**, resmî sunucuda yeni adres bulunamadı. Claude'a söyle, yeni adres bulunsun.\n"
        # 30.12.26: yurt dışı bildirimli kanalın ilk adresi o ülkede zaten açılıyorsa yedek araması (deneme hakkı) yapılmaz
        yd_acik = t["tur"] == "yurt dışı" and any(v and next(iter(v.values())) == "acik" for v in ulk.values())
        if (o is None or o["durum"] != "yenilendi") and not yd_acik and (tr_sorunlu_mu(t) or t["tur"] in ("tekrar", "yurt dışı")):
            tekrar = t["tur"] == "tekrar" or tekrar_gerekli(t["kanal"], onb, saatlik, simdi)
            onceki = onb.setdefault("_eklenen", {}).get(t["kanal"], [])
            try:
                ek = tr_yedek_adres(t["kanal"], t["ad"] or "", dene=ulkeli_dene(deneme_ulkeleri(t)[0]), sil=onceki if tekrar else (),
                                    basa=(o is not None and o["durum"] not in ("yenilendi", "acik", "belirsiz")),
                                    kotu=onb.setdefault("_kotu", {}).get(t["kanal"], []))
                if tekrar and onceki:
                    onb["_kotu"][t["kanal"]] = sorted(set(onb["_kotu"].get(t["kanal"], [])) | set(onceki))[-20:]
                    govde += f"  - Robot: önceki bildirimden sonra eklenen ve işe yaramayan {len(onceki)} adres **silindi**.\n"
                if ek:
                    onb["_eklenen"][t["kanal"]] = ek if tekrar else list(onceki) + ek
            except Exception as e:
                ek = []
                print("Türkiye yedek adresi aranamadı:", e, flush=True)
            if ek:
                govde += "  - Robot: Türkiye'den bildirim geldiği için **yedek adres(ler) eklendi** (uygulama ilk adres açılmazsa bunları dener; kanal robotun testinde de kapalıysa yeni adresler **birinci sıraya** konur, açılıyorsa orijinal adres birinci kalır): " + ", ".join(ek) + "\n"
            elif o is not None and o["durum"] == "acik":
                govde += "  - Robot: yurt dışından açık görünüyor, Türkiye'den bildirim çok; **yeni yedek adres bulunamadı**. Claude'a söyle, elle bakılsın.\n"
        if (o is None or o["durum"] != "yenilendi") and t["kanal"].lower() not in YT_YASAK:
            try:
                yt = youtube_yedek(t["kanal"], t["ad"] or "")
            except Exception as e:
                yt = None
                print("YouTube yedeği aranamadı:", e, flush=True)
            if yt:
                govde += f"  - Robot: kanalın **resmî YouTube canlı yayını yedek olarak eklendi**: {yt}. Adresler açılmazsa uygulama YouTube'dan açar.\n"
        onb[t["kanal"]] = simdi.isoformat(timespec="seconds")
        sy = onb.setdefault("_deneme", {}).get(t["kanal"])
        if sy and (simdi - datetime.datetime.fromisoformat(sy[1])).total_seconds() < 86400:
            onb["_deneme"][t["kanal"]] = [sy[0] + 1, sy[1]]
        else:
            onb["_deneme"][t["kanal"]] = [1, simdi.isoformat(timespec="seconds")]
    govde += f"\n_Kontrol: {simdi:%Y-%m-%d %H:%M} UTC_"
    e_posta(govde)
    json.dump(onb, open(ONBELLEK, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    main()
