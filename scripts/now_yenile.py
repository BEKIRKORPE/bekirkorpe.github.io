#!/usr/bin/env python3
"""NOW kanalı (12.12.26): NOW artık süreli (imzalı) yayın adresi kullanıyor; adres birkaç saatte bir değişiyor.
Bu betik nowtv.com.tr canlı yayın sayfasındaki güncel resmî adresleri okur ve kanallar.m3u'daki NOW satırlarını yeniler."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kanal_kontrol as KK

P = os.path.join(KK.ROOT, "canlitv", "kanallar.m3u")

def main():
    bul = [u for u in KK.siteden("NOW") if "nowtv" in u and "480p" not in u]
    if not bul:
        bul = [u for u in KK.tarayici_ile("NOW") if "nowtv" in u and "480p" not in u]
    if not bul:
        print("NOW: sayfada adres bulunamadı, liste değişmedi"); return
    # imzasız (app=) hali de eklenir: TV8 gibi süresiz çalışıyorsa süre dolunca da açılır
    yalin = [re.sub(r"&(st|e)=[^&]*", "", u) for u in bul if "daioncdn" in u and "app=" in u]
    adresler = list(dict.fromkeys(bul + yalin))
    s = open(P, encoding="utf-8").read().split("\n")
    out, i, yazildi = [], 0, False
    while i < len(s):
        l = s[i]
        if l.startswith("#EXTINF") and 'tvg-id="NOWTV.tr"' in l and i + 1 < len(s) and not s[i+1].startswith("https://www.youtube"):
            if not yazildi:
                for u in adresler:
                    out += [l, u]
                yazildi = True
            i += 2; continue
        out.append(l); i += 1
    if out != s:
        open(P, "w", encoding="utf-8").write("\n".join(out)); print("NOW güncellendi:", adresler)
    else:
        print("NOW: değişiklik yok")

if __name__ == "__main__":
    main()
