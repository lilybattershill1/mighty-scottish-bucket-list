# Looks up road driving times (OSRM, OpenStreetMap) from each starting point to each trip location.
import json,time,urllib.request
H=json.load(open('tools/homes.json')); P=json.load(open('tools/points.json'))
out={'source':'OSRM router.project-osrm.org (OpenStreetMap)','made':time.strftime('%Y-%m-%d'),'points':P,'minutes':{}}
for name,la,lo in H:
    mins=[]
    for i in range(0,len(P),90):
        c=P[i:i+90]
        url='https://router.project-osrm.org/table/v1/driving/'+';'.join([f'{lo},{la}']+[f'{p[1]},{p[0]}' for p in c])+'?sources=0'
        for a in range(4):
            try:
                d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'bucket-list-drive-times'}),timeout=60))
                if d.get('code')=='Ok':break
            except Exception as e: print('retry',name,i,e)
            time.sleep(5)
        mins+= [None if x is None else round(x/60) for x in d['durations'][0][1:]]
        time.sleep(1.5)
    out['minutes'][name]=mins; print(name,len(mins),mins[:5])
json.dump(out,open('drive_times.json','w'))
