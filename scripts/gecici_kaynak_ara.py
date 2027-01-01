import json, urllib.request, urllib.parse
D=json.load(open('canlitv/diziler.json'))
F=json.load(open('canlitv/filmler.json'))
KEY=D['apiKey']
def api(p,**q):
    q['key']=KEY
    try: return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
    except Exception as e: print('ERR',p,e); return {}
# mevcut kimlikler
mev=set(); hand=[]
def ekle(s):
    if not s: return
    if s.startswith('UC'): mev.add(s)
    else: hand.append(s)
for k in D['kanallar']:
    for s in k.get('youtube',[]): ekle(s)
    for p in k.get('programlar',[]) or []:
        for s in (p.get('youtube') if isinstance(p.get('youtube'),list) else [p.get('youtube')]): ekle(s)
for k in F['kanallar']: ekle(k.get('src'))
for h in hand:
    if h.startswith('@'): r=api('channels',part='id',forHandle=h[1:])
    elif h.startswith('user:'): r=api('channels',part='id',forUsername=h[5:])
    else: continue
    for x in r.get('items',[]): mev.add(x['id'])
print('MEVCUT',len(mev))
S={
 'cizgi':['çizgi film resmi kanal','Türkçe çizgi film official','kids cartoons official channel','cartoon network türkiye','disney junior türkiye','minika çocuk','Peppa Pig Türkçe','Maşa ile Koca Ayı','Bluey Türkçe','PAW Patrol Türkçe','Bing Türkçe','Cocomelon Türkçe','Miraculous Türkçe','Leo ve Tig','Kikoriki Türkçe','Pokemon Türkçe','Tom ve Jerry Türkçe','Pepee','Kukuli','Barbie Türkçe','LEGO Türkçe','Sonic Türkçe','Pororo Türkçe','Super Wings Türkçe','Lucas ve Arkadaşları','Dinozor Tren','Shaun the Sheep official','Tayo Türkçe','Hey Duggee','Pocoyo Türkçe'],
 'film':['yerli film full izle resmi','Türk filmi full hd resmi kanal','yeşilçam filmleri resmi kanal','komedi filmi yerli full','türk filmleri tek parça'],
 'spor':['maç özetleri resmi kanal','Eredivisie official','Brasileirão oficial','Danish Superliga','Allsvenskan','Eliteserien official','Swiss Super League','Austrian Bundesliga official','Super League Greece','Basketbol Süper Ligi','Sultanlar Ligi','PGA TOUR','ICC cricket','Six Nations Rugby','IndyCar','NASCAR','World Aquatics','Dakar Rally','Champions Hockey League','Bundesliga 2 official'],
}
for grup,qs in S.items():
    gor={}
    for q in qs:
        r=api('search',part='snippet',q=q,type='channel',maxResults=8,regionCode='TR')
        for i in r.get('items',[]):
            cid=i['snippet']['channelId']
            if cid in mev or cid in gor: continue
            gor[cid]=q
    ids=list(gor)
    for n in range(0,len(ids),50):
        c=api('channels',part='snippet,statistics',id=','.join(ids[n:n+50]))
        for x in c.get('items',[]):
            st=x['statistics']; sub=int(st.get('subscriberCount',0) or 0)
            if sub<100000: continue
            sn=x['snippet']
            print('ADAY',grup,'|',x['id'],'|',sn['title'],'|',sn.get('customUrl'),'|',sub,'|',st.get('videoCount'),'|',sn.get('country'),'|q=',gor[x['id']],'|',sn['description'][:160].replace('\n',' '))
