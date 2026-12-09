import json, urllib.request, urllib.parse
D=json.load(open('canlitv/diziler.json')); F=json.load(open('canlitv/filmler.json')); KEY=D['apiKey']
def api(p,**q):
    q['key']=KEY
    try: return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
    except Exception as e: print('ERR',p,e); return {}
mevcut=set()
for k in D['kanallar']:
    for s in k.get('youtube',[]) or []: mevcut.add(s)
    for p in k.get('programlar',[]) or []:
        y=p.get('youtube'); [mevcut.add(z) for z in (y if isinstance(y,list) else [y]) if z]
for k in F['kanallar']: mevcut.add(k['src'])
mid=set(s for s in mevcut if s.startswith('UC'))
for s in mevcut:
    if s.startswith('@'):
        for x in api('channels',part='id',forHandle=s).get('items',[]): mid.add(x['id'])
    elif s.startswith('user:'):
        for x in api('channels',part='id',forUsername=s[5:]).get('items',[]): mid.add(x['id'])
seen=set(); yeni=[]
def goster(t,x):
    if x['id'] in seen: return
    seen.add(x['id']); s=int(x['statistics'].get('subscriberCount') or 0)
    v='VAR' if x['id'] in mid else 'YENI'
    print(t,x['id'],'|',x['snippet']['title'],'|',x['snippet'].get('customUrl'),'|',x['snippet'].get('country'),'|',s,'|',x['statistics'].get('videoCount'),'|',v,'|',x['snippet']['description'][:150].replace('\n',' '))
    if v=='YENI' and s>=100000: yeni.append(x['id'])
CZ=['@Pepee','@PepeeResmi','@Niloya','@NiloyaResmi','@KralSakir','@Kukuli','@Leliko','@LelikoTV','@PocoyoTurkce','@PocoyoTurkiye','@BlueyOfficialChannel','@PeppaPigOfficial','@shaunthesheep','@Oggy','@OggyTurkce','@TayoTurkce','@TayoTheLittleBus','@PinkfongTurkce','@BabySharkTurkce','@Pokemon','@PokemonTurkiye','@ThomasAndFriends','@BingBunny','@HeyDuggeeOfficial','@Teletubbies','@SuperWings','@MightyExpress','@LooneyTunes','@TomandJerry','@WBKids','@Miraculous','@LEGO','@GeronimoStilton','@Smurfs','@TheSmurfs','@Barbapapa','@MolangOfficial','@Molang','@Simsala','@SimsalaGrimm','@TheOctonauts','@Octonauts','@Gigantosaurus','@MoleSmurf','@Kikoriki','@KikorikiTurkce','@Smeshariki','@Fixiki','@FixikiTurkce','@Masha','@MashaandTheBear','@MashaTurkce','@BabyRivaTurkce','@CanimKardesimResmi','@Kehribar','@TRTCocukResmi','@MinikaTV','@AkilliTavsan','@Ruhi','@Asiye','@KaragozHacivat','@ZumbaTurkce','@SpongeBob','@NickJrTurkiye','@BarbieTurkiye','@Barbie','@HotWheels','@ThomasTurkce','@PawPatrol','@PJMasks','@BlippiTurkce','@Lilliputs','@Bubu','@Kitoons','@TOTOYKIDS','@KidsTVTurkce']
SP=['@Eredivisie','@MotoGP','@EHF','@CONMEBOL','@Brasileirao','@ChampionsLeague','@EuropaLeague','@UEFAConference','@NHL','@MLB','@Wimbledon','@rolandgarros','@AustralianOpen','@usopen','@WorldAthletics','@BWF','@BWFTV','@ITTFWorld','@WTT','@PDC','@SnookerTV','@WorldSnooker','@WRC','@IndyCar','@NASCAR','@WorldSBK','@DTM','@FIBAEuroBasket','@FIVB','@NBAbasketball','@SuperLigEsport','@ProLeagueBelgium','@LigaNOS','@ToyotaThailandLeague','@ALeague','@IndianSuperLeague','@CopaAmerica','@DFB','@FAcup','@EmiratesFACup','@CarabaoCup','@CoppaItaliaFrecciarossa','@SerieBKT','@Ligue2BKT','@2Bundesliga','@AEKBCOfficial','@UEFAWomens','@BarclaysWSL','@NWSL','@WNBA','@ULEB','@BBL','@ACB','@LegaBasketSerieA','@BSL','@TurkishAirlinesEuroLeague','@GreekSuperLeagueTV','@SuperLeagueGreeceOfficial','@UPL','@AustrianFootballBundesliga','@SwissSuperLeagueOfficial','@SuperligaDanska','@HNLtv','@CzechFortunaLiga','@ChinaSuperLeague','@SaudiLeague','@QSL','@UAEProLeague','@EgyptianLeague','@PSL','@CAFTVOfficial','@AFC_Official','@ConcacafTV','@Concacaf']
FL=['@BKMfilm','@TMCFilm','@AyYapim','@OGMPictures','@MinTFilm','@CinemaPinema','@MarsEntertainment','@BirFilmResmi','@DuckFilm','@BeyazFilm','@NumaraFilm','@AyFilm','@KameraFilm','@CJENMTurkey','@FilmPop','@TurkSinemasi','@YesilcamFilmleri','@SinemaTurk','@AbdurrahmanKeskiner','@KemalFilm','@SezerFilm','@FerdiTayfurFilm','@OrhanGencebayFilm','@AcarFilm','@UzunFilm','@ElfFilm','@AkunFilm','@ErksoyFilm','@SaranFilm','@AnkaFilm','@TurkuazFilm','@MineFilm','@FilmMuzesi','@MoviesMax','@SonyPicturesClassics','@Lionsgate','@LionsgateMovies','@MGM','@Shout','@ShoutFactory','@CrackleTV','@Tubi','@TubiFilms','@PlutoTV','@MovieCentral','@HallmarkMovies','@GreatAmericanFamily','@BreakingGlass','@FilmIsNow','@Maverick','@ScreenMedia','@Gravitas','@GravitasVentures','@Vertical','@SabanFilms','@ParamountMovies','@WarnerBrosEntertainment','@UniversalPictures']
for grp,L in (('CZH',CZ),('SPH',SP),('FLH',FL)):
    for h in L:
        for x in api('channels',part='snippet,statistics',forHandle=h).get('items',[]): goster(grp+' '+h,x)
for q,t,lang in [('çocuk animasyon resmi kanal türkçe dublaj','CZS','tr'),('çizgi film bütün bölümler resmi','CZS','tr'),('official cartoon channel full episodes','CZS','en'),('kids animated series official channel','CZS','en'),('türk filmleri resmi kanal yapım','FLS','tr'),('eski türk filmi yapımcı resmi','FLS','tr'),('full movies free official','FLS','en'),('resmi maç özetleri lig','SPS','tr'),('official league highlights channel','SPS','en')]:
    for pg in range(2):
        r=api('search',part='snippet',q=q,type='channel',maxResults=50,regionCode='TR',relevanceLanguage=lang,**({'pageToken':tok} if pg else {}))
        tok=r.get('nextPageToken')
        cid=[i['id']['channelId'] for i in r.get('items',[])]
        if cid:
            for x in api('channels',part='snippet,statistics',id=','.join(cid)).get('items',[]):
                if int(x['statistics'].get('subscriberCount') or 0)>=100000: goster(t,x)
        if not tok: break
print('==== YENI ADAY DETAY', len(yeni))
for cid in yeni:
    r=api('playlistItems',part='snippet',playlistId='UU'+cid[2:],maxResults=6)
    print('VID',cid,'|',' ; '.join(i['snippet']['publishedAt'][:10]+' '+i['snippet']['title'][:60] for i in r.get('items',[])))
