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
for cid in ['UCYl1npQdrhH71DJvcEi3XLQ','UC4GzPPNfIM9YWIJgMYv2JYw','UCfxtt5mgO7fAu3Rv_6xMb7Q','UCq3XnfxI0EhByG2VHMuYZ4w','UCaXP8Tb2QIjk2q3VHyLjD1Q','UCrANpKieoptxzHn4BwS35Jg','UC-wym_LQCcF_wENbh6x18MQ','UCF3K1Jf8hjFW8qliei8fQ3A','UCQk7fWv15ChjMJLCRVmtApw','UC6PZm2HZT3uOL1Z9F203K4g','UCE28rwYoaV7jvU6GVzdu_GQ','UCqFMzb-4AUf6WAIbl132QKA','UC8pYaQzbBBXg9GIOHRvTmDQ']:
    for x in api('channels',part='snippet,statistics,status',id=cid).get('items',[]): print('DESC',cid,'|',x['snippet']['title'],'|',x['statistics'].get('subscriberCount'),'|',x['status'].get('madeForKids'),'|',x['snippet']['description'][:400].replace('\n',' '))
    r=api('playlistItems',part='contentDetails',playlistId='UU'+cid[2:],maxResults=10)
    vids=[i['contentDetails']['videoId'] for i in r.get('items',[])]
    if vids:
        for x in api('videos',part='snippet,contentDetails,status',id=','.join(vids)).get('items',[]):
            print('VID',cid,'|',x['contentDetails']['duration'],'|',x['contentDetails'].get('licensedContent'),'|',x['status'].get('embeddable'),'|',x['snippet']['publishedAt'][:10],'|',x['snippet']['title'][:80])
    r=api('playlists',part='snippet,contentDetails',channelId=cid,maxResults=25)
    print('PL',cid,'|',' ; '.join(i['snippet']['title'][:35]+'('+str(i['contentDetails']['itemCount'])+')' for i in r.get('items',[])))
