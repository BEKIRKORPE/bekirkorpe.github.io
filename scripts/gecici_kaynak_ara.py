import json, urllib.request, urllib.parse
d=json.load(open('canlitv/diziler.json')); KEY=d['apiKey']
f=json.load(open('canlitv/filmler.json'))
def api(p,**q):
    q['key']=KEY
    try: return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
    except Exception as e: print('HATA',p,q.get('q'),e); return {}
C={'robocarpolitv':'UCQ-aQK4lA3N1qQrwDWRC9qw','saran':'UCUd3o920A_ijCRaTRRg8LSg','sugarworkz':'UCXg94u0KA8tZKsB4pZif1Bw','spfl':'UCakRszbIjjGYtFrDPeg5Ieg','ligamx':'UCq8BPLXtFeiSFOvmJrknWGg','ehf':'UC5F7T3y7PF_1A3JvHfgm5rQ','gormiti':'UC16edy3furljwD9--NLhllg'}
for h in ['@eredivisie','@EredivisieOfficial','@jupilerproleague','@proleague']:
    r=api('channels',part='snippet,statistics',forHandle=h)
    for c in r.get('items',[]): print('HANDLE',h,c['id'],c['snippet']['title'],c['statistics'].get('subscriberCount'),c['snippet'].get('country'))
for ad,cid in C.items():
    r=api('channels',part='snippet,brandingSettings',id=cid)
    for c in r.get('items',[]): print('KANAL',ad,'|',c['snippet'].get('description','')[:400].replace('\n',' '))
    r=api('playlists',part='snippet,contentDetails',channelId=cid,maxResults=25)
    for l in r.get('items',[]): print('  LISTE',ad,'|',l['snippet']['title'],'|',l['contentDetails']['itemCount'])
    up='UU'+cid[2:]
    r=api('playlistItems',part='contentDetails',playlistId=up,maxResults=15)
    ids=[i['contentDetails']['videoId'] for i in r.get('items',[])]
    if ids:
        r=api('videos',part='snippet,contentDetails',id=','.join(ids))
        for v in r.get('items',[]): print('  VIDEO',ad,'|',v['snippet']['title'][:90],'|',v['contentDetails']['duration'],'|',v['snippet'].get('defaultAudioLanguage'))
