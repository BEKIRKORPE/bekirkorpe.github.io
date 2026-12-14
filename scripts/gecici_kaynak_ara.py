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
ara('CZ',['Niloya','Elif ve Arkadaşları','Kral Şakir','Akıllı Tavşan Momo','Keloğlan Masalları','Leo Tamirci','Caillou Türkçe','Şirinler Türkçe','Tom ve Jerry Türkçe','Hey Duggee Türkçe','Grizzy ve Lemmings','Zig ve Sharko','Mansur Bey Çiftliği','Cocomelon Türkçe','Little Angel Türkçe','Bebefinn Türkçe','Pinkfong Türkçe','Tayo Türkçe','Maşa ile Koca Ayı','Om Nom Türkçe','Konuşan Tom Türkçe','Kuzucuk Shaun Türkçe','Pepee','Rafadan Tayfa','Kukuli','Paw Patrol Türkçe','Peppa Pig Türkçe','Pocoyo Türkçe','Oddbods Türkçe','Larva Türkçe'],100000)
ara('CZ',['Booba Türkçe','Kedicikler Türkçe','Pororo Türkçe','Süper Kanatlar Türkçe','Mucize Uğur Böceği ile Kara Kedi','Barbie Türkçe','LEGO Türkçe','Thomas ve Arkadaşları Türkçe','Cartoon Network Türkiye','Disney Türkiye','Nickelodeon Türkiye','Minika Çocuk','Baby Shark Türkçe','Lucas ve Arkadaşları','Dünya Masalları Türkçe','Masal Dinle resmi','Ben ve Fil','Kare Kafa Bob Türkçe','Scooby Doo Türkçe','Looney Tunes Türkçe','Pembe Panter Türkçe','Woody Woodpecker Türkçe','Garfield Türkçe','Ninjago Türkçe','Transformers Türkçe','Sonic Türkçe','Pokemon Türkçe resmi','Beyblade Türkçe','Winx Türkçe','Mickey Mouse Türkçe'],100000)
ara('FL',['Türk filmleri full HD resmi','yerli film tek parça resmi kanal','BKM film','Böcek Yapım film','Pana Film','Mars Production film','Bir Film','Plato Film','TME Films','komedi filmi full izle yerli','Kemal Sunal filmleri resmi','Şener Şen filmleri','Yeşilçam Sinema','Türk Sineması arşiv','Kanal D film','tabii film'],100000)
ara('SP',['Süper Lig özet resmi','TFF 1. Lig özetleri','Trendyol 1.Lig','Eredivisie official','Swiss Super League','Super League Greece','Brasileirao official','Danish Superliga','Allsvenskan','Eliteserien','Austrian Bundesliga','Czech First League','Ukrainian Premier League','Russian Premier League','A-League','EHF Champions League','Premier Padel','World Snooker Tour','PDC Darts','Formula E','UFC','Wimbledon','Roland-Garros','US Open Tennis','Olympics','IndyCar','NASCAR','WRC rally','BWF badminton','World Aquatics'],500000,region='US',lang='en')
