# Adds Bandra West (OpenStreetMap) to data/city.json: buildings (bb), roads, parks. usage: bandra.py osm.json
import json,math,sys
P='/Users/sahil/mumbai-city/';d=json.load(open(P+'blender/old/city.before-bandra.json'));E=json.load(open(sys.argv[1]))['elements']
KX=111320*math.cos(math.radians(18.97));X=lambda p:(round((p['lon']-72.82)*KX,1),round(-(p['lat']-18.97)*110574,1))
C2=[-700,-11430,2950,3790];x0,z0,x1,z1=C2[0],C2[1],C2[0]+C2[2],C2[1]+C2[3]
def area(q):return sum(q[i][0]*q[(i+1)%len(q)][1]-q[(i+1)%len(q)][0]*q[i][1] for i in range(len(q)))/2
def inside(q,x,z):
    r=False;n=len(q);j=n-1
    for i in range(n):
        if (q[i][1]>z)!=(q[j][1]>z) and x<(q[j][0]-q[i][0])*(z-q[i][1])/(q[j][1]-q[i][1])+q[i][0]:r=not r
        j=i
    return r
def simp(q,t):
    if len(q)<3:return q
    a,b=q[0],q[-1];L=math.hypot(b[0]-a[0],b[1]-a[1]);m=0;k=0
    for i in range(1,len(q)-1):
        e=abs((q[i][0]-a[0])*(b[1]-a[1])-(q[i][1]-a[1])*(b[0]-a[0]))/L if L>.01 else math.hypot(q[i][0]-a[0],q[i][1]-a[1])
        if e>m:m=e;k=i
    return [a,b] if m<=t else simp(q[:k+1],t)[:-1]+simp(q[k:],t)
old=[[tuple(b[i:i+2]) for i in range(2,len(b)-1,2)] for b in d['b'] if b[3]<-7400]
bb=[];lm={};sd=77;hs=0
def rr():
    global sd;sd=sd*16807%2147483647;return sd/2147483647
for e in E:
    t=e.get('tags',{});nm=t.get('name','')
    if 'building' not in t:continue
    g=e.get('geometry') or next((m['geometry'] for m in e.get('members',[]) if m.get('role')=='outer' and m.get('geometry')),None)
    if not g:continue
    q=[X(p) for p in g]
    if q[0]!=q[-1]:continue
    q=simp(q[:len(q)//2+1],.5)[:-1]+simp(q[len(q)//2:],.5)[:-1];A=abs(area(q)) if len(q)>2 else 0
    cx=sum(p[0] for p in q)/max(1,len(q));cz=sum(p[1] for p in q)/max(1,len(q))
    if A<22 or not(x0+5<cx<x1-5 and z0+5<cz<z1-5) or any(inside(o,cx,cz) for o in old):continue
    if 2125<cx<2175 and -9440<cz<-9375:continue  # platform roofs: the game builds its own platforms
    k=t.get('building');h=None
    try:h=float(t['height'].split()[0])
    except Exception:
        try:h=float(t['building:levels'])*3.3+1
        except Exception:pass
    if h:hs+=1
    elif k in('house','bungalow','detached','hut','shed','garage','roof','kiosk','church','chapel','temple','mosque'):h=6.5+rr()*3
    elif A<90:h=4+rr()*4
    elif A<180:h=7+rr()*9
    elif A<900:h=13+rr()*13 if rr()<.86 else 30+rr()*22
    else:h=12+rr()*12
    if t.get('building')=='train_station' and 2000<cx<2300 and cz>-9600:nm='Bandra Station';h=9
    if nm in('Mount Mary Church','Bandra Fort','Bandra Station'):lm[nm]=len(bb);print(nm,q)
    bb.append([round(h,1),0]+[v for p in q for v in p])
# Taj Lands End: only its plot is mapped, so the tower and podium shapes and heights are estimates
def slab(h,cx,cz,w,dp,a):
    c,q=math.cos(a),math.sin(a);bb.append([h,1]+[round(v,1) for u,v2 in((-1,-1),(1,-1),(1,1),(-1,1)) for v in(cx+u*w/2*c-v2*dp/2*q,cz+u*w/2*q+v2*dp/2*c)])
slab(11,-58,-8136,112,52,.1);slab(76,-62,-8138,78,22,.1)
d['bb']=bb;d['blm']=lm
R={'primary':'primary','primary_link':'primary','trunk':'primary','secondary':'secondary','secondary_link':'secondary','tertiary':'tertiary','tertiary_link':'tertiary','residential':'tertiary','living_street':'tertiary','unclassified':'tertiary'}
n={}
for e in E:
    t=e.get('tags',{});k='tertiary' if t.get('name')=='Byramji Jeejeebhoy Road' else R.get(t.get('highway'))
    if not k or not e.get('geometry') or t.get('bridge') or t.get('tunnel'):continue
    o=t.get('oneway');one=1 if o in('yes','1') or t.get('junction') in('roundabout','circular') else -1 if o=='-1' else 0
    q=[X(p) for p in e['geometry']];q=q[::-1] if one<0 else q;run=[]
    for p in q+[None]:
        if p and x0<p[0]<x1 and z0<p[1]<z1:run.append(p);continue
        if len(run)>1:
            s=simp(run,.6)
            if sum(math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(s,s[1:]))>12:
                d['roads'][k].append([round(v) for p2 in s for v in p2]);d['ow'][k].append(1 if one else 0);n[k]=n.get(k,0)+1
        run=[]
for e in E:
    t=e.get('tags',{});k='pitch' if t.get('leisure') in('pitch','playground') else 'green' if t.get('leisure') in('park','garden') or t.get('natural')=='wood' else 'water' if t.get('natural')=='water' else None
    if k and e.get('geometry'):
        q=[X(p) for p in e['geometry']]
        if q[0]==q[-1] and abs(area(q))>150 and all(x0<p[0]<x1 and z0<p[1]<z1 for p in q):
            c=[sum(p[i] for p in q)/len(q) for i in(0,1)]
            if not any(inside([tuple(f[i:i+2]) for i in range(0,len(f),2)],*c) for f in d['areas'][k]):d['areas'][k].append([v for p in q for v in p]);n[k]=n.get(k,0)+1
# public stairways, and the station building and platforms
d['steps']=[[round(v,1) for p in e['geometry'] for v in X(p)] for e in E if e.get('tags',{}).get('highway')=='steps' and len(e.get('geometry',[]))>1 and not e['tags'].get('bridge') and all(x0<X(p)[0]<1700 and z0<X(p)[1]<z1 for p in e['geometry'])]
d['meta']['core2']=C2
json.dump(d,open(P+'data/city.json','w'),separators=(',',':'),ensure_ascii=False)
print('buildings',len(bb),'real heights',hs,n)
for e in E:
    t=e.get('tags',{})
    if e['type']=='way' and t.get('name') in('Bandstand Promenade',"Land's End Promenade",'Bandstand','Carter Rd Promenade','Bandra Fort','Bandra Fort Amphitheatre','Mount Mary Church Steps','Taj Lands End','Byramji Jeejeebhoy Road','BWSL Promenade'):print(t['name'],t.get('highway') or t.get('leisure') or t.get('amenity') or t.get('historic') or '',[(round(a),round(b)) for a,b in map(X,e['geometry'])][:30])
