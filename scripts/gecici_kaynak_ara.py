import json, urllib.request, urllib.parse
D=json.load(open('canlitv/diziler.json'))
F=json.load(open('canlitv/filmler.json'))
KEY=D['apiKey']
def api(p,**q):
    q['key']=KEY
    try: return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
    except Exception as e: print('ERR',p,e); return {}
mevcut=set()
for k in D['kanallar']:
    for s in k.get('youtube',[]): mevcut.add(s)
    for p in k.get('programlar',[]) or []:
        if isinstance(p,dict):
            y=p.get('youtube'); [mevcut.add(z) for z in (y if isinstance(y,list) else [y]) if z]
for k in F['kanallar']: mevcut.add(k['src'])
cz=[k for k in D['kanallar'] if k.get('tur')=='cizgi'][0]['youtube']
ids=[s for s in cz if s.startswith('UC')]
for i in range(0,len(ids),50):
    for x in api('channels',part='snippet,statistics',id=','.join(ids[i:i+50])).get('items',[]):
        print('MEVCUTCZ',x['id'],'|',x['snippet']['title'],'|',x['statistics'].get('subscriberCount'))
idset=set(mevcut)
def goster(etiket,x):
    print(etiket,x['id'],'|',x['snippet']['title'],'|',x['snippet'].get('customUrl'),'|',x['snippet'].get('country'),'|',x['statistics'].get('subscriberCount'),'|',x['statistics'].get('videoCount'),'|','VAR' if (x['id'] in idset or (x['snippet'].get('customUrl') or '').lower() in {m.lower() for m in idset if m}) else 'YENI')
CZ=['@RafadanTayfa','@PeppaPigTurkce','@PeppaPigTurkiye','@MashaileKocaAyiTR','@MiraculousTurkce','@PJMasksTurkce','@PawPatrolTurkce','@BlueyTurkce','@Oddbods','@OddbodsTurkce','@LarvaTUBA','@MrBeanCartoonWorld','@MrBeanTurkce','@SuperWingsTurkce','@RobocarPoliTurkce','@PororoTurkce','@BoobaTR','@Booba','@HeyDuggeeTurkce','@MoonbugKidsTurkce','@TeletubbiesTurkce','@CaillouTurkce','@KukuliTV','@AkilliTavsanMomo','@ElifinDusleri','@PirilTRT','@NaneileLimon','@KareTRT','@DoruTRT','@KeloglanTRT','@LeoTheTruckTurkce','@GrizzyandtheLemmingsTR','@ZigandSharkoTurkce','@ShaunTheSheepTurkce','@BebefinkaTurkce','@CocomelonTurkce','@SpidermanTurkce','@BenTenTurkce','@SungerBobTurkce','@NickelodeonTurkiye','@CartoonNetworkTurkiye','@DisneyJuniorTurkiye','@MinikaGO','@MinikaCocuk','@EgeileGaga','@SevimliDostlar','@KralSakirResmi','@OziDoziTV']
for h in CZ:
    for x in api('channels',part='snippet,statistics',forHandle=h).get('items',[]): goster('CZH '+h,x)
SP=['@Eredivisie','@FIFA','@NFL','@MLB','@NHL','@UFC','@WTA','@MotoGP','@EHFTV','@CEVolleyball','@EuroCup','@ACBCOM','@LegaBasket','@AustrianBundesliga','@SuperligaDK','@Allsvenskan','@BrasileiraoOficial','@SwissFootballLeague','@CBF','@ConmebolLibertadores','@AFCAsianCup','@CAFTV','@NBL','@BSLTV','@TFFKadin','@1Lig','@TrendyolSuperLig','@TrendyolBirinciLig','@Fenerbahce','@Galatasaray','@Besiktas','@Trabzonspor']
for h in SP:
    for x in api('channels',part='snippet,statistics',forHandle=h).get('items',[]): goster('SPH '+h,x)
for q,t in [('çizgi film türkçe resmi kanal','CZS'),('çizgi film yeni bölüm türkçe','CZS'),('trt çocuk çizgi film','CZS'),('türk filmi tek parça full hd resmi','FLS'),('yerli film full izle yapım şirketi','FLS'),('komedi türk filmi tek parça','FLS'),('maç özeti resmi','SPS'),('highlights official league','SPS')]:
    r=api('search',part='snippet',q=q,type='channel',maxResults=25,regionCode='TR',relevanceLanguage='tr' if t!='SPS' else 'en')
    cid=[i['id']['channelId'] for i in r.get('items',[])]
    if cid:
        for x in api('channels',part='snippet,statistics',id=','.join(cid)).get('items',[]):
            if int(x['statistics'].get('subscriberCount') or 0)>=100000: goster(t,x)
