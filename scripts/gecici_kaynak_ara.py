import json, urllib.request, urllib.parse
D=json.load(open('canlitv/diziler.json')); F=json.load(open('canlitv/filmler.json'))
KEY=D['apiKey']
def api(p,**q):
    q['key']=KEY
    try: return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
    except Exception as e: print('ERR',p,e); return {}
mevcut=set(); handles=[]
def ekle(s):
    if isinstance(s,str):
        if s.startswith('UC'): mevcut.add(s)
        elif s.startswith('@'): handles.append(s)
for k in D['kanallar']:
    yt=k.get('youtube',[]); yt=[yt] if isinstance(yt,str) else yt
    for s in yt: ekle(s)
    for p in k.get('programlar',[]):
        y=p.get('youtube'); y=[y] if isinstance(y,str) else (y or [])
        for s in y: ekle(s)
for k in F['kanallar']: ekle(k['src'])
for h in set(handles):
    r=api('channels',part='id',forHandle=h)
    for i in r.get('items',[]): mevcut.add(i['id'])
print('MEVCUT',len(mevcut))
Q={'cizgi':['Peppa Pig Türkçe','Maşa ile Koca Ayı resmi','Pocoyo Türkçe','Rafadan Tayfa','Pepee resmi','Kukuli','Niloya','Bluey official','Paw Patrol Türkçe','Tom and Jerry official','Shaun the Sheep official','Miraculous Türkçe','PJ Masks Türkçe','Robocar Poli Türkçe','Pororo Türkçe','Grizzy and the Lemmings official','Zig and Sharko official','Smurfs official','Akıllı Tavşan Momo','Leliko','Caillou Türkçe','Kral Şakir resmi'],
   'film':['yerli film full izle resmi kanal','Türk filmi tek parça resmi','komedi filmi full HD yerli'],
   'spor':['Eredivisie official','Belgian Pro League official','Super League Greece highlights','Brasileirão official','K League official','Basketbol Süper Ligi özet','Sultanlar Ligi özet','ATP Tour official']}
for tur,qs in Q.items():
    for q in qs:
        r=api('search',part='snippet',type='channel',q=q,maxResults=6,regionCode='TR')
        ids=[i['snippet']['channelId'] for i in r.get('items',[])]
        if not ids: continue
        c=api('channels',part='snippet,statistics',id=','.join(ids))
        for x in c.get('items',[]):
            s=x['snippet']; st=x['statistics']
            print('ADAY',tur,'|',q,'|',x['id'],'|',s['title'],'|',s.get('customUrl',''),'|',st.get('subscriberCount','?'),'|',st.get('videoCount'),'|',s.get('country',''),'|','VAR' if x['id'] in mevcut else 'YENI')
