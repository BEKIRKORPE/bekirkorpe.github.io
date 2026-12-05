import json, urllib.request, urllib.parse
KEY=json.load(open('canlitv/diziler.json'))['apiKey']
def api(p,**q):
    q['key']=KEY
    return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
for cid in ['UCISjo5ustdMBVKEuwMvT4Hw','UCGvaybuq8ysbSmU8lQMYx2w','UCkAGrHCLFmlK3H2kd6isipg','UCH6vXjt-BA7QHl0KnfL-7RQ','UCmQp6ZaAejJKKkXc_Y_lh1A','UCdQmcmHM_sbhDvgKvzizOaQ','UCm--Y_S6mPZZ5wLbUQ8eATA']:
    up='UU'+cid[2:]
    r=api('playlistItems',part='contentDetails',playlistId=up,maxResults=15)
    ids=[i['contentDetails']['videoId'] for i in r.get('items',[])]
    v=api('videos',part='snippet,contentDetails',id=','.join(ids))
    for x in v['items']: print('VID',cid,'|',x['contentDetails']['duration'],'|',x['snippet']['title'][:90])
