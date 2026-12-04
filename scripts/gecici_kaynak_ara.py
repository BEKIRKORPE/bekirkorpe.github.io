import json, urllib.request, urllib.parse
d=json.load(open('canlitv/diziler.json')); KEY=d['apiKey']
f=json.load(open('canlitv/filmler.json'))
def api(p,**q):
    q['key']=KEY
    try: return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
    except Exception as e: print('HATA',p,q.get('q'),e); return {}
mevcut=set(); hnd=[]
for k in d['kanallar']:
    for y in k.get('youtube',[]):
        (mevcut.add(y) if y.startswith('UC') else hnd.append(y))
for k in f['kanallar']:
    y=k['src']; (mevcut.add(y) if y.startswith('UC') else hnd.append(y))
for h in hnd:
    if h.startswith('@'):
        r=api('channels',part='id',forHandle=h)
        for c in r.get('items',[]): mevcut.add(c['id'])
    elif h.startswith('user:'):
        r=api('channels',part='id',forUsername=h[5:])
        for c in r.get('items',[]): mevcut.add(c['id'])
print('MEVCUT',len(mevcut))
Q={'cizgi':['Rafadan Tayfa resmi','Pepee resmi kanal','Kukuli çizgi film','Niloya resmi','Elif ve Arkadaşları çizgi film','Maşa ile Koca Ayı Türkçe','Peppa Pig Türkçe resmi','Robocar Poli Türkçe','Pocoyo Türkçe','Larva Türkçe','Oddbods Türkçe','Bluey Türkçe','Şirinler Türkçe resmi','Miraculous Türkçe','Kral Şakir resmi','Bebefinn Türkçe','Leo ve Tig Türkçe','Tom ve Jerry Türkçe','Barbapapa Türkçe','çizgi film resmi kanal türkçe'],
   'film':['yerli film tek parça resmi kanal','türk filmi full hd resmi','komedi filmi tek parça yerli','BKM film','yeşilçam filmleri resmi kanal'],
   'spor':['Eredivisie official','Jupiler Pro League official','Trendyol Süper Lig resmi','Basketbol Süper Ligi resmi','Sultanlar Ligi resmi','EFL Championship official','Brasileirão official','Liga Profesional Argentina official','Austrian Bundesliga official','Super League Greece official','J.League official','MotoGP official','ATP Tour official','WTA official']}
for tur,qs in Q.items():
    ids=[]
    for q in qs:
        r=api('search',part='snippet',type='channel',q=q,maxResults=8,regionCode='TR')
        ids+= [i['snippet']['channelId'] for i in r.get('items',[])]
    ids=[i for i in dict.fromkeys(ids) if i not in mevcut]
    for i in range(0,len(ids),50):
        r=api('channels',part='snippet,statistics',id=','.join(ids[i:i+50]))
        for c in sorted(r.get('items',[]),key=lambda c:-int(c['statistics'].get('subscriberCount',0))):
            s=c['statistics']; n=int(s.get('subscriberCount',0))
            if n<50000: continue
            print('ADAY',tur,'|',c['id'],'|',c['snippet']['title'],'|',c['snippet'].get('customUrl'),'|',n,'|',s.get('videoCount'),'|',c['snippet'].get('country'),'|',c['snippet'].get('description','')[:160].replace('\n',' '))
