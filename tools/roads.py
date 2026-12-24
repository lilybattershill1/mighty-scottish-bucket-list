# Fetches Scottish roads from OpenStreetMap (Overpass) and turns them into simplified SVG paths for the map.
import json, math, time, urllib.request, urllib.parse
S, TX, TY = 4709.242151760191, 649.3150684931506, 6121.824687601507
pj = lambda lat, lon: (TX + S*lon*math.pi/180, TY - S*math.log(math.tan(math.pi/4 + lat*math.pi/360)))
Q = '[out:json][timeout:600];area["ISO3166-2"="GB-SCT"]->.s;way["highway"~"^(trunk|primary|secondary|tertiary)$"](area.s);out tags geom;'
for a in range(4):
    try:
        req = urllib.request.Request('https://overpass-api.de/api/interpreter', data=urllib.parse.urlencode({'data': Q}).encode(), headers={'User-Agent': 'bucket-list-map'})
        data = json.load(urllib.request.urlopen(req, timeout=900)); break
    except Exception as e:
        print('retry', e); time.sleep(30)
pts = [pj(la, lo) for la, lo in json.load(open('tools/points.json'))]
NEAR = 12/0.75  # ~12 km in map units
def near(xy):
    return any((xy[0]-p[0])**2 + (xy[1]-p[1])**2 < NEAR*NEAR for p in pts)
def dp(p, tol):
    if len(p) < 3: return p
    a, b = p[0], p[-1]; dx, dy = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dy) or 1e-9
    i, m = 0, 0
    for k in range(1, len(p)-1):
        d = abs(dy*(p[k][0]-a[0]) - dx*(p[k][1]-a[1]))/L
        if d > m: i, m = k, d
    return dp(p[:i+1], tol)[:-1] + dp(p[i:], tol) if m > tol else [a, b]
out = {'maj': [], 'sec': [], 'ter': []}
for w in data['elements']:
    hw = w.get('tags', {}).get('highway'); g = w.get('geometry')
    if not g: continue
    p = [pj(n['lat'], n['lon']) for n in g]
    cls = 'maj' if hw in ('trunk', 'primary') else 'sec' if hw == 'secondary' else 'ter'
    if cls == 'ter' and not any(near(q) for q in p[::max(1, len(p)//4)] + [p[-1]]): continue
    p = dp(p, 0.15)
    if len(p) < 2: continue
    out[cls].append('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in p))
res = {k: ''.join(v) for k, v in out.items()}
res['source'] = 'OpenStreetMap contributors (ODbL), via Overpass'
json.dump(res, open('roads_osm.json', 'w'))
print({k: (len(out[k]), len(res[k])) for k in out})
