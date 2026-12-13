import json, urllib.request, urllib.parse
D=json.load(open('canlitv/diziler.json')); KEY=D['apiKey']
F=json.load(open('canlitv/filmler.json'))
def api(p,**q):
    q['key']=KEY
    try: return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
    except Exception as e: print('ERR',p,e); return {}
src=[]
for k in D['kanallar']:
    y=k.get('youtube') or []
    src+= y if isinstance(y,list) else [y]
    for p in k.get('programlar',[]) or []:
        y=p.get('youtube') or []; src+= y if isinstance(y,list) else [y]
src+=[k['src'] for k in F['kanallar']]
ids=set()
for s in src:
    if not isinstance(s,str): continue
    if s.startswith('@'):
        ids|= {x['id'] for x in api('channels',part='id',forHandle=s).get('items',[])}
    elif s.startswith('user:'):
        ids|= {x['id'] for x in api('channels',part='id',forUsername=s[5:]).get('items',[])}
    else: ids.add(s)
print('MEVCUT',len(ids))
def ara(etiket,qs,esik,region='TR',lang='tr'):
    seen=set()
    for q in qs:
        r=api('search',part='snippet',q=q,type='channel',maxResults=25,regionCode=region,relevanceLanguage=lang)
        cid=[i['id']['channelId'] for i in r.get('items',[]) if i['id']['channelId'] not in ids and i['id']['channelId'] not in seen]
        seen|=set(cid)
        if cid:
            for x in api('channels',part='snippet,statistics,status',id=','.join(cid[:50])).get('items',[]):
                s=int(x['statistics'].get('subscriberCount') or 0)
                if s>=esik: print(etiket,'['+q+']',x['id'],'|',x['snippet']['title'],'|',x['snippet'].get('customUrl'),'|',s,'|',x['statistics'].get('videoCount'),'|',x['snippet'].get('country'),'|',x['snippet']['description'][:160].replace('\n',' '))
ara('CZ',['Niloya resmi','Elif ve Arkadaşları','Kral Şakir resmi','Akıllı Tavşan Momo','Keloğlan çizgi film resmi','Leo Tamirci Türkçe','Caillou Türkçe','Şirinler Türkçe resmi','Tom ve Jerry Türkçe','Hey Duggee Türkçe','Supa Strikas Türkçe','Kardeşim Ozi','Mia ve Ben','Pırıl çizgi film','Grizzy ve Lemmings Türkçe','Zig ve Sharko Türkçe','Mansur Bey Çiftliği','Sevimli Dostlar','Cocomelon Türkçe','Little Angel Türkçe','Bebefinn Türkçe','Pinkfong Türkçe','Tayo Türkçe','Masha Türkçe','Shaun the Sheep official','Mr Bean Cartoon official','Om Nom Türkçe','Talking Tom Türkçe','Kuzucuk Shaun'],100000)
ara('CZ',['Rafadan Tayfa resmi','Pepee resmi','Maysa ve Bulut','Aslan çizgi film TRT','Kukuli resmi','Bizim Köy çizgi film','Doru çizgi film','Peppa Pig Türkçe resmi','Paw Patrol Türkçe','Bluey Türkçe','Pocoyo Türkçe','Oddbods Türkçe','Larva Türkçe','Booba Türkçe','Kid-E-Cats Türkçe','Leo and Tig Türkçe','Pororo Türkçe','Super Wings Türkçe','Miraculous Türkçe resmi','Barbie Türkçe','LEGO Türkçe','Thomas ve Arkadaşları Türkçe','Peter Rabbit Türkçe','Masha and the Bear official','Simple Samosa','Kuzucuk resmi','Smurfs official','Moonbug Kids Türkçe','Rosie çizgi film','Galaksi Ailesi'],100000)
ara('FL',['Türk filmi resmi YouTube kanalı','Yeşilçam filmleri resmi','Ezel Akay film','Most Production film','Dijital Film yerli','Cem Yılmaz film resmi','Recep İvedik resmi','Kanal 7 film','Beyaz Perde Türk filmi','Türk komedi filmi tek parça'],100000)
ara('SP',['Eredivisie','Swiss Super League','Super League Greece official','Brasileirao','Liga Profesional Argentina','CONMEBOL','AFC official','CAF Football','EHF handball','Euroleague Women','Premier Padel','World Snooker Tour','PDC Darts','MotoGP','Formula E','UFC','Wimbledon','Roland Garros','US Open Tennis','Olympics'],500000,region='US',lang='en')
