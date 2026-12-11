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
for cid in ['UCURSfY00AASuqKxT-V2Gi1g','UCCm7h1oHcifE3QZNjLp_hxA','UCtyrguuhuxJdpWr3Mdt8KRw','UCMSwYsZcJvVMzn-6fDtZN3Q','UCIEhUdiFWMRWgB8eupBprqQ','UCISjo5ustdMBVKEuwMvT4Hw','UCr5K057x3mHroPHsNk9OiwA','UCXTRFt1vLvZpahQtiKJjLaQ','UCJk-aQ7NZtqYtpcqKDt_vZg','UCqn7r-so0mBLaJTtTms9dAQ','UC5G6kTnHXDz0WIBC2VGBOqg','UC-DuRqsBQOEk_5o1q4Ze-Fg','UCRvCwDp_1DwOlOpnlJf9iYw','UC5lTEvtwu6SR3LMSmU9VZ2Q']:
    for x in api('channels',part='snippet,statistics,status',id=cid).get('items',[]): print('DESC',cid,'|',x['snippet']['title'],'|',x['statistics'].get('subscriberCount'),'|',x['status'].get('madeForKids'),'|',x['snippet']['description'][:500].replace('\n',' '))
    r=api('playlistItems',part='contentDetails',playlistId='UU'+cid[2:],maxResults=12)
    vids=[i['contentDetails']['videoId'] for i in r.get('items',[])]
    if vids:
        for x in api('videos',part='snippet,contentDetails,status',id=','.join(vids)).get('items',[]):
            print('VID',cid,'|',x['contentDetails']['duration'],'|',x['contentDetails'].get('licensedContent'),'|',x['status'].get('embeddable'),'|',x['snippet']['publishedAt'][:10],'|',x['snippet']['title'][:80])
    r=api('playlists',part='snippet,contentDetails',channelId=cid,maxResults=25)
    print('PL',cid,'|',' ; '.join(i['snippet']['title'][:35]+'('+str(i['contentDetails']['itemCount'])+')' for i in r.get('items',[])))
