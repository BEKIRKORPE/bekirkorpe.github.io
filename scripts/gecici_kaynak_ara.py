import json, urllib.request, urllib.parse
D=json.load(open('canlitv/diziler.json'))
F=json.load(open('canlitv/filmler.json'))
KEY=D['apiKey']
def api(p,**q):
    q['key']=KEY
    try: return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
    except Exception as e: print('ERR',p,e); return {}
for cid in ['UC7X7rbhyBzvWsJYePspiksg','UCdkGZTdbcprBc0qen0iMMiQ','UCeypW_oXmG1zoY45Mnif9tg','UCCm7h1oHcifE3QZNjLp_hxA','UCfxtt5mgO7fAu3Rv_6xMb7Q','UCXWpX5SXvY1pH0o9iGTn1aA','UC-wym_LQCcF_wENbh6x18MQ','UCXXUp-0D44cb7dH6yGbNZeA','UCpcTrCXblq78GZrTUTLWeBw','UC8XRC858pOERvclUDb_d7rg','UCaBIVVpHjq6j3tSyxwTE-8Q','UC8pYaQzbBBXg9GIOHRvTmDQ']:
    c=api('channels',part='snippet,brandingSettings,status',id=cid)
    for x in c.get('items',[]): print('DESC',cid,'|',x['snippet']['title'],'|',x['snippet'].get('publishedAt'),'|',x['snippet']['description'][:300].replace('\n',' '))
    r=api('playlistItems',part='contentDetails',playlistId='UU'+cid[2:],maxResults=8)
    vids=[i['contentDetails']['videoId'] for i in r.get('items',[])]
    if vids:
        for x in api('videos',part='snippet,contentDetails,status',id=','.join(vids)).get('items',[]):
            print('VID',cid,'|',x['contentDetails']['duration'],'|',x['contentDetails'].get('licensedContent'),'|',x['status'].get('embeddable'),'|',x['snippet']['title'][:90])
    r=api('playlists',part='snippet',channelId=cid,maxResults=10)
    print('PL',cid,'|',' ; '.join(i['snippet']['title'][:40] for i in r.get('items',[])))
