import json, urllib.request, urllib.parse
D=json.load(open('canlitv/diziler.json'))
KEY=D['apiKey']
def api(p,**q):
    q['key']=KEY
    try: return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(q),timeout=30))
    except Exception as e: print('ERR',p,e); return {}
cz=[k for k in D['kanallar'] if k.get('tur')=='cizgi'][0]['youtube']
ids=[s for s in cz if s.startswith('UC')]
for i in range(0,len(ids),50):
    for x in api('channels',part='snippet,statistics',id=','.join(ids[i:i+50])).get('items',[]):
        print('MEVCUTCZ',x['id'],'|',x['snippet']['title'],'|',x['statistics'].get('subscriberCount'))
for h in ['@shaunthesheep','@zigandsharko','@grizzy','@pinkpanther','@looneytunes','@tomandjerry','@thesmurfs','@pepee','@niloya','@kukuli','@leliko','@masha','@mashaandthebear','@MashaBearTR','@pocoyoturkce','@PeppaPigTurkce','@Kral_Sakir','@cocomelon','@pinkfong','@TheSmurfsTurkce','@robocarpoli','@TayoTurkce','@BabyBusTR','@Talkingtom','@wolfoo']:
    r=api('channels',part='snippet,statistics',forHandle=h)
    for x in r.get('items',[]):
        print('HANDLE',h,x['id'],'|',x['snippet']['title'],'|',x['snippet'].get('country'),'|',x['statistics'].get('subscriberCount'),'|','VAR' if x['id'] in ids else 'YENI')
for cid in ['UCVzLLZkDuFGAE2BGdBuBNBg','UCY2jUnU118sVkdj2xafiJ0g','UCeY4C8Sbx8B4bIyREPSvORQ','UCak5ZEX4BjijJcf7fdppuIQ','UCbcxFkd6B9xUU54InHv4Tig','UCZYeLruZnUvYvO6QRTiy88Q','UCQ-aQK4lA3N1qQrwDWRC9qw','UC2FPgoGMzJdDvsQqF8Bsiww','UCmw7e_6j2TSWCKeaZALjyuA','UCeIoluxO9RLE2LDA25G4KrA']:
    c=api('channels',part='snippet',id=cid)
    for x in c.get('items',[]): print('DESC',cid,'|',x['snippet']['description'][:250].replace('\n',' '))
    r=api('playlistItems',part='contentDetails',playlistId='UU'+cid[2:],maxResults=8)
    vids=[i['contentDetails']['videoId'] for i in r.get('items',[])]
    if vids:
        for x in api('videos',part='snippet,contentDetails',id=','.join(vids)).get('items',[]):
            print('VID',cid,'|',x['contentDetails']['duration'],'|',x['snippet']['title'][:90])
