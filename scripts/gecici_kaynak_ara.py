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
        r=api('search',part='snippet',q=q,type='channel',maxResults=50,regionCode=region,relevanceLanguage=lang)
        cid=[i['id']['channelId'] for i in r.get('items',[]) if i['id']['channelId'] not in ids and i['id']['channelId'] not in seen]
        seen|=set(cid)
        if cid:
            for x in api('channels',part='snippet,statistics',id=','.join(cid[:50])).get('items',[]):
                s=int(x['statistics'].get('subscriberCount') or 0)
                if s>=esik: print(etiket,x['id'],'|',x['snippet']['title'],'|',x['snippet'].get('customUrl'),'|',s,'|',x['statistics'].get('videoCount'),'|',x['snippet']['description'][:140].replace('\n',' '))
ara('CZ',['çizgi film resmi kanal Türkçe','official cartoon Türkçe','Türkçe çizgi film tüm bölümler resmi','çocuk animasyon dizisi resmi YouTube kanalı','Cartoon Network Türkiye','Disney Junior Türkiye','Nickelodeon Türkiye','Minika Çocuk','Kukuli','Rafadan Tayfa','Pepee','Maşa ile Koca Ayı','Bluey Türkçe','PAW Patrol Türkçe','Peppa Pig Türkçe','Pocoyo Türkçe','Barbie Türkçe','Miraculous Türkçe','Oddbods Türkçe','Larva Türkçe'],100000)
ara('FL',['Türk filmi full izle resmi kanal','yerli film full HD resmi','yapım şirketi film kanalı','Türk sineması tek parça','komedi filmi full izle yerli','aile filmi yerli full'],100000)
ara('SP',['maç özetleri resmi','official highlights league','Süper Lig özet','TFF 1. Lig maç özetleri','Eredivisie highlights official','MotoGP official','UFC official','Wimbledon official','Roland Garros official','Diamond League athletics','World Rugby','EHF handball','Champions Hockey'],500000,region='US',lang='en')
