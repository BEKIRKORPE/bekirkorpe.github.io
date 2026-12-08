import json, urllib.request, urllib.parse
D=json.load(open('canlitv/diziler.json'))
F=json.load(open('canlitv/filmler.json'))
KEY=D['apiKey']
def api(p,**q):
    q['key']=KEY
    try: return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
    except Exception as e: print('ERR',p,e); return {}
for cid in ['UCEjjDxRBjrbZ65gABYBfROQ','UCEWV7PCuyfXobZWIN1r0yhQ','UCQ-aQK4lA3N1qQrwDWRC9qw','UC4GzPPNfIM9YWIJgMYv2JYw','UCS0XOpwgLKOOr60foLaIlFg','UCDVYQ4Zhbm3S2dlz7P1GBDg','UCs3Gqvp1tO-nK-XNzFlopsg','UCi9gZnvjkEq_iDPnQv9zlNQ']:
    c=api('channels',part='snippet,brandingSettings,statistics',id=cid)
    for x in c.get('items',[]): print('DESC',cid,'|',x['snippet']['title'],'|',x['snippet'].get('publishedAt'),'|',x['snippet']['description'][:400].replace('\n',' '))
    r=api('playlistItems',part='contentDetails',playlistId='UU'+cid[2:],maxResults=8)
    vids=[i['contentDetails']['videoId'] for i in r.get('items',[])]
    if vids:
        for x in api('videos',part='snippet,contentDetails,status',id=','.join(vids)).get('items',[]):
            print('VID',cid,'|',x['contentDetails']['duration'],'|',x['contentDetails'].get('licensedContent'),'|',x['status'].get('embeddable'),'|',x['snippet']['publishedAt'][:10],'|',x['snippet']['title'][:90])
    r=api('playlists',part='snippet',channelId=cid,maxResults=10)
    print('PL',cid,'|',' ; '.join(i['snippet']['title'][:40] for i in r.get('items',[])))
