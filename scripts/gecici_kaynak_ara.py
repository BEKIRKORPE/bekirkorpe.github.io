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
        y=p.get('youtube'); [mevcut.add(z) for z in (y if isinstance(y,list) else [y]) if z]
for k in F['kanallar']: mevcut.add(k['src'])
# mevcut handle -> id cozumle
mid=set(s for s in mevcut if s.startswith('UC'))
for s in list(mevcut):
    if s.startswith('@'):
        for x in api('channels',part='id',forHandle=s).get('items',[]): mid.add(x['id'])
ids=sorted(s for s in mid)
for i in range(0,len(ids),50):
    for x in api('channels',part='snippet,statistics',id=','.join(ids[i:i+50])).get('items',[]):
        print('MEVCUT',x['id'],'|',x['snippet']['title'],'|',x['statistics'].get('subscriberCount'))
seen=set()
def goster(etiket,x):
    if x['id'] in seen: return
    seen.add(x['id'])
    print(etiket,x['id'],'|',x['snippet']['title'],'|',x['snippet'].get('customUrl'),'|',x['snippet'].get('country'),'|',x['statistics'].get('subscriberCount'),'|',x['statistics'].get('videoCount'),'|','VAR' if x['id'] in mid else 'YENI','|',x['snippet']['description'][:120].replace('\n',' '))
H=['@Niloya','@NiloyaTV','@Pepee','@PepeeTV','@RafadanTayfa','@RafadanTayfaResmi','@KralSakir','@KralSakirOfficial','@Kukuli','@KukuliResmi','@AslanCizgiFilm','@ElifinDusleri','@AkilliTavsanMomo','@CanimKardesim','@Keloglan','@Dorothy','@MashaTR','@MashaandTheBearTR','@MashaileKocaAyi','@PeppaPigTurkiyeResmi','@PawPatrolTR','@PJMasksTR','@MiraculousTR','@LarvaTR','@OddbodsTR','@BabyBusTurkce','@BabyBusTR','@SuperJojoTurkce','@LittleBabyBumTurkce','@CocomelonTR','@KiraKiraTV','@TRTCocukCizgiFilm','@SeviliKardeslerResmi','@HeidiTurkce','@MiniMiniTV','@LeoandTigTR','@GrizzyTR','@ZigSharkoTR','@BarbapapaTR','@SmurfsTR','@Sirinler','@TomandJerryTR','@WBKidsTurkiye','@PinkPantherTR','@TurboFast','@Simsekler',
 '@BKMFilm','@BKM','@TMCFilm','@AyYapim','@PlatoFilm','@BirFilm','@FilmPop','@MarsDagitim','@CJENMTurkiye','@BSPFilm','@DijitalFilmArsivi','@YesilcamFilm','@SinemaTV','@KameraArkasi','@TurkFilmleri','@ErtemEgilmez','@SinemasalFilm','@NuriBilgeCeylan',
 '@Eredivisie','@NFL','@MotoGP','@EHFTV','@AllsvenskanTV','@SuperligaDK','@CBF','@Brasileirao','@SwissSuperLeague','@ProLeague','@AEKFC','@TFFKadinFutbol','@EuroCupBasketball','@ACB','@LBA','@BasketbolSuperLigi','@SultanlarLigi','@EFVoleybol','@ConcacafTV','@AFC','@CAF','@WorldRugby','@UCI','@HandballBundesliga','@Bundesliga2','@2Bundesliga','@ScottishCup','@FAcup','@CarabaoCup','@CoppaItalia','@DFBPokal','@CopadelRey','@KNVB','@GreekSuperLeague','@SuperLeagueGreece','@AustrianBundesliga','@SerieB','@LaLigaHypermotion','@Ligue2','@PrimeiraLiga','@Eliteserien']
for h in H:
    for x in api('channels',part='snippet,statistics',forHandle=h).get('items',[]): goster('H '+h,x)
for q,t in [('çizgi film resmi kanal','CZS'),('çizgi film türkçe tüm bölümler','CZS'),('çocuk çizgi film yeni bölüm','CZS'),('animasyon dizisi resmi türkçe','CZS'),('yerli film tek parça','FLS'),('türk filmi full hd resmi kanal','FLS'),('film yapım şirketi türk filmleri','FLS'),('yeşilçam filmleri resmi','FLS'),('maç özeti','SPS'),('extended highlights official','SPS'),('geniş özet','SPS')]:
    r=api('search',part='snippet',q=q,type='channel',maxResults=30,regionCode='TR',relevanceLanguage='en' if t=='SPS' and 'official' in q else 'tr')
    cid=[i['id']['channelId'] for i in r.get('items',[])]
    if cid:
        for x in api('channels',part='snippet,statistics',id=','.join(cid)).get('items',[]):
            if int(x['statistics'].get('subscriberCount') or 0)>=100000: goster(t,x)
