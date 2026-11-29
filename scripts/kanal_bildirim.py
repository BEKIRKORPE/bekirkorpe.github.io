#!/usr/bin/env python3
"""
Canlı TV — kullanıcı bildirimi ile kanal kontrolü (her 10 dakikada bir çalışır, bkz. kanal_bildirim.yml).

Uygulama, bir kanal bütün adreslerini denedikten sonra açılmazsa istatistik sunucusuna (Supabase) "açılmadı"
yazar (her telefon bir kanalı 20 dk'da bir, yani aynı kişi tekrar tekrar sayılmaz). Bu betik farklı telefon sayısına bakar:
  - Popüler kanal (CNN Türk, Star, ATV...): son 30 dakikada >= 20 farklı telefon
  - Küçük kanal: son 24 saatte >= 5 farklı telefon
Eşik aşılınca kanal HEMEN denenir (kanal_kontrol.main(only=...)), kapalıysa yeni adres aranır, sonuç
"Kanal bildirimleri" konusuna @BEKIRKORPE ile yazılır (GitHub e-posta gönderir). Aynı kanal 6 saatte bir bildirilir.
Telefonlar Türkiye içindeki testtir; GitHub'daki 8 saatlik kontrol yurt dışından yapılır, ikisi birbirini tamamlar.
"""
import datetime
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kanal_kontrol as KK  # noqa: E402

SUPA = "https://njovzzztvxdmrqlfrcvo.supabase.co/rest/v1/rpc/ks_kanal_sorun_ozet"
ANON = os.environ.get("SUPABASE_ANON") or "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5qb3Z6enp0dnhkbXJxbGZyY3ZvIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODQwMjQ1ODUsImV4cCI6MjA5OTYwMDU4NX0.CyqsTEx_XjqmDkN9KzdHmQjmfuE45q9rUONIAniTPPE"
APP = "com.korpesoft.canlitv"
ESIK_POPULER_30DK = 20
ESIK_KUCUK_GUN = 5
TEKRAR_SAAT = 6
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
    yeni = []
    for t in tetikler(satirlar):
        son = onb.get(t["kanal"])
        if son and (simdi - datetime.datetime.fromisoformat(son)).total_seconds() < TEKRAR_SAAT * 3600:
            continue
        yeni.append(t)
    if not yeni:
        print("Eşiği aşan yeni kanal yok.", flush=True)
        return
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
        govde += f"\n- **{t['ad'] or t['kanal']}** ({t['tur']}) — {t['neden']}. Türkiye {t['son24']-t['yd24']}, yurt dışı {t['yd24']} (24 saat)\n"
        if o is None:
            govde += "  - Robot: bu kanalın sunucudan denenecek doğrudan adresi yok (YouTube/yedek). Kanalı elle kontrol et.\n"
        elif o["durum"] == "yenilendi":
            govde += f"  - Robot: eski adres kapalıydı, **yeni adres bulundu ve listeye eklendi**: {o['yeni']}\n"
        elif o["durum"] == "acik":
            govde += "  - Robot: yurt dışından kanal **açılıyor**; sorun Türkiye'ye özel olabilir (yurt dışına açık, içeride kapalı/token). Telefonda dene.\n"
        elif o["durum"] == "belirsiz":
            govde += "  - Robot: yurt dışından denenemedi (Türkiye'ye özel adres). Kullanıcılar açamıyorsa adres değişmiş olabilir; Claude'a yeni adres bulmasını söyle.\n"
        else:
            govde += "  - Robot: **bütün adresler kapalı**, resmî sunucuda yeni adres bulunamadı. Claude'a söyle, yeni adres bulunsun.\n"
        onb[t["kanal"]] = simdi.isoformat(timespec="seconds")
    govde += f"\n_Kontrol: {simdi:%Y-%m-%d %H:%M} UTC_"
    e_posta(govde)
    json.dump(onb, open(ONBELLEK, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    main()
