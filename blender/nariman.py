# Nariman Point: compounds, lawns, car parks from OpenStreetMap. usage: nariman.py npm.json  (reads old/city.before-nariman.json)
import json,math,sys
R0='/Users/sahil/mumbai-city/';d=json.load(open(R0+'blender/old/city.before-nariman.json'));r=json.load(open(sys.argv[1]))
K=111320*math.cos(math.radians(18.97));N={e['id']:(round((e['lon']-72.82)*K,1),round(-(e['lat']-18.97)*110574,1)) for e in r['elements'] if e['type']=='node'}
W,G,P,A=[],[],[],[]
for e in r['elements']:
    t=e.get('tags',{})
    if e['type']!='way' or e['nodes'][0]!=e['nodes'][-1]:continue
    p=[N[n] for n in e['nodes'][:-1]];f=[v for q in p for v in q];x=[q[0] for q in p];z=[q[1] for q in p]
    if max(x)>400 or min(z)<4440:continue
    if t.get('amenity')=='arts_centre':A=f
    elif t.get('barrier')=='wall' and t.get('landuse')=='commercial':W.append(f)
    elif t.get('leisure') in('garden','park') or t.get('landuse')=='grass':G.append(f)
    elif t.get('amenity')=='parking' and t.get('building') is None:P.append(f)
d['np']={'w':W,'g':G,'p':P,'a':A};json.dump(d,open(R0+'data/city.json','w'),separators=(',',':'));print(len(W),len(G),len(P),len(A))
