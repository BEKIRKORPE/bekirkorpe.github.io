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
Q={'cizgi':['Pinkfong Türkçe','Bebek Köpekbalığı Türkçe','Super Wings Türkçe','Booba Türkçe','Zig ve Sharko Türkçe','Grizzy ve Lemmingler','Kid-E-Cats Türkçe','Leo ve Tig Türkçe','Larva TUBA','Şirinler resmi','Miraculous Türkçe','Pokemon Türkçe resmi','Thomas ve Arkadaşları Türkçe','Little Baby Bum Türkçe','LEGO Türkçe','Barbie Türkçe','Mr Bean Animated official','Shaun the Sheep official','Kuzucuk Shaun','Akıllı Tavşan Momo','Keloğlan Masalları','Aslan çizgi film','Pırıl çizgi film','Kaptan Pengu','Bizim Köy çizgi film','Trotro Türkçe','Dinozor Tren Türkçe','Masha and the Bear official','Moonbug Kids Türkçe','Toon Türkçe resmi'],
 'film':['BKM film izle','Mars Production film','Türk filmi tek parça HD resmi','yerli komedi filmi full','Türk aile filmi resmi kanal','netd film','Tims film','dram filmi Türk full'],
 'spor':['Süper Lig maç özetleri','Eredivisie official','Saudi Pro League','Scottish Professional Football League','CONMEBOL Libertadores','Belgian Pro League','EHF handball','ATP Tour','WTA official','MotoGP official','FIFA official','Trendyol 1. Lig resmi','Sultanlar Ligi','Basketbol Süper Ligi resmi']}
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
