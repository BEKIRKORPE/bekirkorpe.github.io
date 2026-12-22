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
for k in F['kanallar']: mevcut.add(k['src'])
mid=set(s for s in mevcut if s.startswith('UC'))
for s in list(mevcut):
    if s.startswith('@'):
        for x in api('channels',part='id',forHandle=s).get('items',[]): mid.add(x['id'])
    if s.startswith('user:'):
        for x in api('channels',part='id',forUsername=s[5:]).get('items',[]): mid.add(x['id'])
seen=set()
def son(x):
    up=x.get('contentDetails',{}).get('relatedPlaylists',{}).get('uploads')
    if not up: return ''
    r=api('playlistItems',part='snippet',playlistId=up,maxResults=6)
    return ' || '.join(i['snippet']['title'][:60]+' ['+i['snippet']['publishedAt'][:10]+']' for i in r.get('items',[]))
def goster(etiket,x,detay=True):
    if x['id'] in seen: return
    seen.add(x['id'])
    yeni='VAR' if x['id'] in mid else 'YENI'
    abone=int(x['statistics'].get('subscriberCount') or 0)
    print(etiket,x['id'],'|',x['snippet']['title'],'|',x['snippet'].get('customUrl'),'|',x['snippet'].get('country'),'|',abone,'|',x['statistics'].get('videoCount'),'|',yeni,'|',x['snippet']['description'][:160].replace('\n',' '))
    if detay and yeni=='YENI' and abone>=50000: print('   SON:',son(x))
H=['@ThomasandFriends','@ThomasveArkadaslari','@ThomasFriendsTurkce','@Ben10','@Ben10Turkce','@Morphle','@MorphleTurkce','@booba_cartoon','@BoobaTurkce','@Barbie','@BabyShark','@BabySharkTurkce','@Shrek','@PocoyoTurkiye','@PocoyoTurkce','@PocoyoEnglish','@MashaveKocaAyi','@MashaKocaAyiTurkce','@OddbodsTurkiye','@LarvaTUBA','@LarvaTurkce','@TayoTurkiye','@PororoTurkce','@RobocarPoliTurkce','@RobocarPOLI','@SuperWingsTurkce','@SuperWings','@BrickHeadz','@CatboyandGekko','@Miraculous','@MiraculousTurkce','@ZigandSharkoTurkce','@ZigSharkoTR','@GrizzyandtheLemmings','@GrizzyLemmingsTurkce','@Oggy','@OggyTurkce','@OggyandtheCockroaches','@MrBeanTurkce','@MrBeanCartoonWorld','@ShaunTheSheepTurkce','@Aardman','@PeppaPigTurkiye','@PeppaPigOfficial','@BlueyOfficialChannel','@PJMasksTurkce','@PJMasksTurkiye','@PawPatrolOfficial','@PAWPatrolTurkce','@TheSmurfsTurkce','@SmurfsOfficial','@Sirinler','@Caillou','@CaillouTurkce','@Kukuli','@KukuliResmi','@PepeeResmi','@NiloyaResmi','@RafadanTayfaResmi','@TRTCocukResmi','@MinikaCocuk','@MinikaGO','@CartoonitoTurkiye','@DisneyJuniorTR','@DisneyTurkiye','@NickelodeonTurkiye','@TeamUmizoomi','@Masha','@MashaandTheBear','@SpidermanTurkce','@TransformersTurkce','@Transformers','@MyLittlePonyTurkce','@MyLittlePony','@Hotwheels','@Tobot','@TobotTurkce','@HeyToonz','@Kidzone','@Lunki','@Pinkfong',
'@Sinegraf','@yer6film','@recepivedik','@AYYAPIM','@TimsProductions','@TIMSBProductions','@OGMPictures','@Medyapim','@AkFilm','@FilmMarka','@CinemaPinema','@TaffPictures','@BSHFilm','@MinikaFilm','@CemYilmazOfficial','@CMYLMZ','@HababamSinifi','@ErtemEgilmez','@ArzuFilmResmi','@UzakIhtimal','@KaraSevdaResmi',
'@ATPTour','@RolandGarros','@WorldSnookerTour','@OfficialPDC','@IndyCar','@WorldAthletics','@UFC','@DFB','@BWF','@WTTglobal','@IIHF','@SailGP','@Wimbledon','@FIBA3x3','@MotoGP','@WorldAquatics','@Eredivisie','@EredivisieOfficial','@OfficialEredivisie','@SuperLeagueGreeceOfficial','@AllsvenskanOfficial','@ScottishCup','@CarabaoCup','@EFL','@DFBPokalOfficial','@CopaDelRey','@RFEF','@SwissFootballLeague','@AustrianBundesligaOfficial','@3Liga','@EuroLeagueWomen','@TheOpen','@PGATour','@DPWorldTour','@UCIOfficial','@TourDeFrance','@NASCAR','@WWE','@ESPNFC']
for i in range(0,len(H),1):
    h=H[i]
    for x in api('channels',part='snippet,statistics,contentDetails',forHandle=h).get('items',[]): goster('H '+h,x)
for q,t in [('çizgi film türkçe dublaj resmi kanal','CZS'),('çizgi film türkçe resmi youtube kanalı','CZS'),('çocuk çizgi filmi tüm bölümler türkçe','CZS'),('official turkish cartoon channel','CZS'),('yerli film tek parça resmi kanal','FLS'),('komedi filmi full izle resmi','FLS'),('yeşilçam filmleri resmi kanal','FLS'),('maç özeti resmi kanal','SPS'),('official highlights channel league','SPS'),('basketbol maç özeti resmi','SPS')]:
    r=api('search',part='snippet',q=q,type='channel',maxResults=30,regionCode='TR',relevanceLanguage='en' if 'official' in q else 'tr')
    cid=[i['id']['channelId'] for i in r.get('items',[])]
    if cid:
        for x in api('channels',part='snippet,statistics,contentDetails',id=','.join(cid)).get('items',[]):
            if int(x['statistics'].get('subscriberCount') or 0)>=100000: goster(t,x)
