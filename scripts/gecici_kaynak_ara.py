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
Q={'cizgi':['Akıllı Tavşan Momo','Canim Kardeşim çizgi film','Keloğlan çizgi film resmi','Nasreddin Hoca çizgi film resmi','İbi çizgi film','Aslan çizgi film TRT','Kardeşim Ozi','Pırıl çizgi film','Paw Patrol Türkçe','Cocomelon Türkçe','Baby Shark Türkçe Pinkfong','Super Wings Türkçe','Booba Türkçe','Kid-E-Cats Türkçe','Mr Bean Animated official','Tayo Türkçe','Grizzy ve Lemmingler','Simon Türkçe çizgi film','Ben ve Holly Türkçe','Masha and the Bear official'],
   'film':['yerli komedi filmi resmi youtube kanalı','türk sineması tek parça film resmi','Yeşilçam filmleri HD resmi','aile filmi yerli tek parça','dram filmi yerli tek parça resmi'],
   'spor':['TFF 1. Lig resmi','Eredivisie official','Jupiler Pro League official','Brasileirão official','Super League Greece official','J.League official','Ekstraklasa official','Austrian Bundesliga official','Swiss Super League official','Danish Superliga official']}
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
