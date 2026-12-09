import json, urllib.request, urllib.parse
D=json.load(open('canlitv/diziler.json')); KEY=D['apiKey']
def api(p,**q):
    q['key']=KEY
    try: return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
    except Exception as e: print('ERR',p,e); return {}
cz=[k for k in D['kanallar'] if k.get('tur')=='cizgi'][0]['youtube']
ids=[]
for s in cz:
    if s.startswith('@'):
        ids+= [x['id'] for x in api('channels',part='id',forHandle=s).get('items',[])]
    else: ids.append(s)
for i in range(0,len(ids),50):
    for x in api('channels',part='snippet,statistics',id=','.join(ids[i:i+50])).get('items',[]):
        print('MEVCUTCZ',x['id'],'|',x['snippet']['title'],'|',x['statistics'].get('subscriberCount'))
for q in ['WildBrain Türkçe','Moonbug Kids Türkçe','çizgi film Türkçe resmi kanal tam bölümler','Türkçe dublaj çizgi dizi resmi']:
    r=api('search',part='snippet',q=q,type='channel',maxResults=50,regionCode='TR',relevanceLanguage='tr')
    cid=[i['id']['channelId'] for i in r.get('items',[])]
    if cid:
        for x in api('channels',part='snippet,statistics',id=','.join(cid)).get('items',[]):
            s=int(x['statistics'].get('subscriberCount') or 0)
            if s>=100000 and x['id'] not in ids: print('ARA',x['id'],'|',x['snippet']['title'],'|',s,'|',x['snippet']['description'][:100].replace('\n',' '))
for cid in ['UCpj7_59c8EFPJolL2uAUhcg','UCGtZEUJXdNbMqzan_VbA_3w','UCWX5DN2HLloiU40CSeq5bIw','UCelvnTO5rwqDG5D4PLj-Gdw','UC2FPgoGMzJdDvsQqF8Bsiww','UCF2PZvbvfUq3rahxOwCJ7hg','UCmw7e_6j2TSWCKeaZALjyuA','UCE7DCT5ikgv55I_cxXN1gmA','UC8pYaQzbBBXg9GIOHRvTmDQ','UCeTKJSW1NTAkf27nNmjWt5A','UCeQf8mZkzUswAL42uQs84iA','UCzU8-lZlRfkV3nj0RzAZdrQ','UCfMo0xj-sbdzHuzxvKdu1hw','UCNa8NxMgSm7m4Ii9d4QGk1Q']:
    for x in api('channels',part='snippet,statistics,status',id=cid).get('items',[]): print('DESC',cid,'|',x['snippet']['title'],'|',x['statistics'].get('subscriberCount'),'|',x['status'].get('madeForKids'),'|',x['snippet']['description'][:350].replace('\n',' '))
    r=api('playlistItems',part='contentDetails',playlistId='UU'+cid[2:],maxResults=10)
    vids=[i['contentDetails']['videoId'] for i in r.get('items',[])]
    if vids:
        for x in api('videos',part='snippet,contentDetails,status',id=','.join(vids)).get('items',[]):
            print('VID',cid,'|',x['contentDetails']['duration'],'|',x['contentDetails'].get('licensedContent'),'|',x['status'].get('embeddable'),'|',x['snippet']['publishedAt'][:10],'|',x['snippet'].get('defaultAudioLanguage'),'|',x['snippet']['title'][:80])
    r=api('playlists',part='snippet,contentDetails',channelId=cid,maxResults=25)
    print('PL',cid,'|',' ; '.join(i['snippet']['title'][:35]+'('+str(i['contentDetails']['itemCount'])+')' for i in r.get('items',[])))
