import json, urllib.request, urllib.parse
d=json.load(open('canlitv/diziler.json')); KEY=d['apiKey']
f=json.load(open('canlitv/filmler.json'))
def api(p,**q):
    q['key']=KEY
    try: return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
    except Exception as e: print('HATA',p,q.get('q'),e); return {}
mevcut=set()
srcs=[]
for k in d['kanallar']: srcs+=k.get('youtube') or []
for k in f['kanallar']: srcs.append(k['src'])
for s in srcs:
    if s.startswith('UC'): mevcut.add(s)
    elif s.startswith('@'):
        r=api('channels',part='id',forHandle=s)
        for i in r.get('items',[]): mevcut.add(i['id'])
    elif s.startswith('user:'):
        r=api('channels',part='id',forUsername=s[5:])
        for i in r.get('items',[]): mevcut.add(i['id'])
print('MEVCUT',len(mevcut))
Q={'cizgi':['Aslan çizgi film','Akıllı Tavşan Momo','Pırıl çizgi film','Limon ile Zeytin','Ege ile Gaga','Köstebekgiller','Kare çizgi film','Canım Kardeşim çizgi film','Hapşuu','Nane ile Limon','Tospik','Keloğlan çizgi film'],'spor':['Sultanlar Ligi','Basketbol Süper Ligi resmi']}
DET=['UCUd3o920A_ijCRaTRRg8LSg','UCnxaRJH-_XnAzI7u_Syg7Cg','UC-wym_LQCcF_wENbh6x18MQ','UCmw7e_6j2TSWCKeaZALjyuA','UCkGm7NbzoYAKsGyfSCyFYMQ','UCQ-aQK4lA3N1qQrwDWRC9qw','UCqXAWrjSgLb0EPa_icPt-pw','UCXXUp-0D44cb7dH6yGbNZeA']
r=api('channels',part='snippet,statistics,contentDetails',id=','.join(DET))
for c in r.get('items',[]):
    print('DETAY',c['id'],c['snippet']['title'],c['snippet'].get('publishedAt'),'|',c['snippet'].get('description','')[:600].replace('\n',' '))
    up=c['contentDetails']['relatedPlaylists']['uploads']
    pl=api('playlistItems',part='snippet',playlistId=up,maxResults=6)
    for v in pl.get('items',[]): print('   VID',v['snippet']['publishedAt'][:10],v['snippet']['title'])
for tur,qs in Q.items():
    goruldu={}
    for q in qs:
        r=api('search',part='snippet',type='channel',q=q,maxResults=10,regionCode='TR')
        for it in r.get('items',[]):
            goruldu.setdefault(it['id']['channelId'],q)
    ids=list(goruldu)
    for i in range(0,len(ids),50):
        r=api('channels',part='snippet,statistics',id=','.join(ids[i:i+50]),maxResults=50)
        for c in sorted(r.get('items',[]),key=lambda c:-int(c['statistics'].get('subscriberCount',0))):
            s=c['statistics'];sub=int(s.get('subscriberCount',0))
            if sub<50000: continue
            print(tur,'|','VAR' if c['id'] in mevcut else 'YENI','|',c['id'],'|',c['snippet']['title'],'|',c['snippet'].get('customUrl'),'|abone',sub,'|video',s.get('videoCount'),'|ulke',c['snippet'].get('country'),'|q:',goruldu[c['id']],'|',c['snippet'].get('description','')[:120].replace('\n',' '))
