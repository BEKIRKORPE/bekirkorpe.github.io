import json, urllib.request, urllib.parse
D=json.load(open('canlitv/diziler.json')); KEY=D['apiKey']
def api(p,**q):
    q['key']=KEY
    try: return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
    except Exception as e: print('ERR',p,e); return {}
C=['UCEjjDxRBjrbZ65gABYBfROQ','UCH6vXjt-BA7QHl0KnfL-7RQ','UCfxtt5mgO7fAu3Rv_6xMb7Q','UCURSfY00AASuqKxT-V2Gi1g','UCtQvrl_0E7ozHb_c8Fy4oWA','UCNejE03PzpBBfX9NNEVRLCQ',
 'UCj_mFUb-47d9QNiJ5556LjQ','UC4yQCVlLhTmOqX5kUkAGr0g','UC0fXNmjDoC7ckPyT6qM8Urw','UCOlSkLGHRG-Xg_S4Tit9sWw','UCWjVfZ3VnyUwBEOkuOlaU3g','UCaXP8Tb2QIjk2q3VHyLjD1Q','UC3OUMU3s7Oy6Ta0wnpZFBWw','UCbxK6jzYms1iMkU9Kwvl0sA']
for x in api('channels',part='snippet,statistics,contentDetails,brandingSettings',id=','.join(C)).get('items',[]):
    print('CH',x['id'],'|',x['snippet']['title'],'|',x['statistics'].get('subscriberCount'),'|',x['snippet'].get('defaultLanguage'),'|',x['snippet'].get('country'))
    up=x['contentDetails']['relatedPlaylists']['uploads']
    vids=[i['contentDetails']['videoId'] for i in api('playlistItems',part='contentDetails',playlistId=up,maxResults=8).get('items',[])]
    if vids:
        for v in api('videos',part='snippet,contentDetails,status',id=','.join(vids)).get('items',[]):
            print('  VID',v['contentDetails']['duration'],'|',v['contentDetails'].get('licensedContent'),'|',v['status'].get('embeddable'),'|',v['snippet'].get('defaultAudioLanguage'),'|',v['snippet']['publishedAt'][:10],'|',v['snippet']['title'][:80])
    print('  PL',' ; '.join(i['snippet']['title'][:40] for i in api('playlists',part='snippet',channelId=x['id'],maxResults=10).get('items',[])))
