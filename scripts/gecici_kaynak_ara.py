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
mid=set(s for s in mevcut if s.startswith('UC'))
for s in list(mevcut):
    if s.startswith('@'):
        for x in api('channels',part='id',forHandle=s).get('items',[]): mid.add(x['id'])
    if s.startswith('user:'):
        for x in api('channels',part='id',forUsername=s[5:]).get('items',[]): mid.add(x['id'])
ids=sorted(mid)
for i in range(0,len(ids),50):
    for x in api('channels',part='snippet,statistics',id=','.join(ids[i:i+50])).get('items',[]):
        print('MEVCUT',x['id'],'|',x['snippet']['title'],'|',x['statistics'].get('subscriberCount'))
seen=set()
def goster(etiket,x):
    if x['id'] in seen: return
    seen.add(x['id'])
    print(etiket,x['id'],'|',x['snippet']['title'],'|',x['snippet'].get('customUrl'),'|',x['snippet'].get('country'),'|',x['statistics'].get('subscriberCount'),'|',x['statistics'].get('videoCount'),'|','VAR' if x['id'] in mid else 'YENI','|',x['snippet']['description'][:140].replace('\n',' '))
H=['@Bluey','@BlueyTurkiye','@PeppaPig','@PeppaPigTurkce','@Cocomelon','@CoComelonTurkce','@Pocoyo','@PocoyoTurkce','@Oddbods','@OddbodsTurkce','@Larva','@MiraculousTR','@MiraculousLadybug','@PJMasks','@PJMasksTurkce','@PawPatrol','@PawPatrolTurkce','@MrBeanCartoon','@MrBean','@ShaunTheSheep','@TimmyTime','@Grizzy','@ZigSharko','@ZigandSharko','@LeoandTig','@LeoveTig','@WBKids','@LooneyTunes','@TomandJerry','@ThePinkPanther','@Barbapapa','@TheSmurfs','@ThomasandFriends','@BenandHolly','@HeyDuggee','@Kikoriki','@SmurfsTR','@Niloya','@NiloyaTV','@Pepee','@RafadanTayfa','@KralSakir','@Kukuli','@KukuliTV','@ElifinDusleri','@MaysaveBulut','@AkilliTavsanMomo','@Keloglan','@BabyShark','@SuperSimpleSongs','@Blippi','@TheOctonauts','@Octonauts','@Trolls','@Shrek','@DreamWorksTV','@Gigantosaurus','@Masha','@Tayo','@TayoTurkce','@Hellocarbot','@Robocar','@Pororo','@Bebefinn','@MorphleTV','@Morphle','@Ninjago','@LEGO','@Moonbug','@BarbieTR','@Barbie','@Ben10','@CartoonNetworkTR','@Kral Şakir','@AslanTV',
 '@BKMFilm','@TMCFilm','@AyYapim','@PlatoFilm','@MarsDagitim','@BirFilm','@CJENMTurkiye','@NetdFilm','@NetDFilm','@BoyutFilm','@OzenFilm','@ErlerFilm','@YesilcamFilmleri','@TurkFilmArsivi','@KenanDoruk','@KemalFilm','@SinemaTV','@FilmIzle',
 '@Eredivisie','@Allsvenskan','@SuperLeagueGreece','@EuroCup','@EuroCupBasketball','@ACB','@LegaBasket','@SwissSuperLeague','@SerieBKT','@Ligue2','@CoppaItalia','@DFB','@DFBPokal','@UCI','@OfficialPDC','@WorldSnookerTour','@FIAFormulaE','@WRC','@IndyCar','@WorldAthletics','@IHF','@UFC','@BBL','@easyCredit_BBL','@ATPTour','@RolandGarros','@USOpen','@NBL','@AustrianBundesliga','@Bundesliga2','@SuperligDK','@Superliga','@CBF','@Brasileirao','@Eliteserien','@ChampionsHockeyLeague','@IIHF','@BWF','@ITTFWorld','@WTTglobal','@SailGP','@Euro2028']
for h in H:
    for x in api('channels',part='snippet,statistics',forHandle=h.replace(' ','')).get('items',[]): goster('H '+h,x)
for q,t in [('çizgi film resmi kanal','CZS'),('çizgi film türkçe tüm bölümler','CZS'),('çizgi film türkçe resmi','CZS'),('official cartoon channel full episodes','CZS'),('yerli film tek parça','FLS'),('türk filmi full hd resmi kanal','FLS'),('film yapım şirketi resmi','FLS'),('maç özeti geniş özet','SPS'),('official league highlights','SPS'),('extended highlights official channel','SPS')]:
    r=api('search',part='snippet',q=q,type='channel',maxResults=30,regionCode='TR',relevanceLanguage='en' if 'official' in q else 'tr')
    cid=[i['id']['channelId'] for i in r.get('items',[])]
    if cid:
        for x in api('channels',part='snippet,statistics',id=','.join(cid)).get('items',[]):
            if int(x['statistics'].get('subscriberCount') or 0)>=100000: goster(t,x)
