import json, urllib.request, urllib.parse, re
D=json.load(open('canlitv/diziler.json'))
KEY=D['apiKey']
def api(p,**q):
    q['key']=KEY
    try: return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
    except Exception as e: print('ERR',p,e); return {}
def dk(s):
    m=re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?',s); return int(m.group(1) or 0)*60+int(m.group(2) or 0)
for c in ['UC2FPgoGMzJdDvsQqF8Bsiww','UCISjo5ustdMBVKEuwMvT4Hw','UCoCjuyM2NePdBRIp2plim4w','UCTyT2qgNMTKZ_Pmtg8nsMYA','UC0HEpIOGwR1FAFvfPJX3yhg','UCEqDENJw9VoS_6R5l0mQYzg','UC-DuRqsBQOEk_5o1q4Ze-Fg','UC5G6kTnHXDz0WIBC2VGBOqg','UCF3K1Jf8hjFW8qliei8fQ3A']:
    ch=api('channels',part='snippet,contentDetails,brandingSettings',id=c)['items'][0]
    print('==',c,ch['snippet']['title'],'|',ch['snippet']['description'][:400].replace('\n',' '))
    up=ch['contentDetails']['relatedPlaylists']['uploads']
    vids=[i['contentDetails']['videoId'] for i in api('playlistItems',part='contentDetails',playlistId=up,maxResults=50).get('items',[])]
    v=api('videos',part='snippet,contentDetails',id=','.join(vids)).get('items',[])
    uz=[x for x in v if dk(x['contentDetails']['duration'])>=60]
    print('  son50: 60dk+ =',len(uz),' 20dk+ =',sum(1 for x in v if dk(x['contentDetails']['duration'])>=20))
    for x in v[:6]+uz[:6]: print('   ',dk(x['contentDetails']['duration']),'dk |',x['snippet']['publishedAt'][:10],'|',x['snippet']['title'][:90])
    r=api('search',part='snippet',channelId=c,type='video',videoDuration='long',order='viewCount',maxResults=8)
    for i in r.get('items',[]): print('   UZUN |',i['snippet']['publishedAt'][:10],'|',i['snippet']['title'][:90])
