# Adds real one-way flags (OpenStreetMap tags) to data/city.json. usage: oneway.py overpass.json
import json,math,sys
P='/Users/sahil/mumbai-city/';d=json.load(open(P+'blender/old/city.before-oneway.json'));r=d['roads']
KX=111320*math.cos(math.radians(18.97));G={}
for w in json.load(open(sys.argv[1]))['elements']:
    t=w['tags'];o=t.get('oneway');hw=t['highway']
    one=0 if o=='no' else -1 if o=='-1' else 1 if o in('yes','true','1') or t.get('junction') in('roundabout','circular') or hw.startswith('motorway') else 0
    g=[((p['lon']-72.82)*KX,-(p['lat']-18.97)*110574) for p in w['geometry']]
    for a,b in zip(g,g[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        if L<.1:continue
        s=(a,b,L,one)
        for k in range(int(L/20)+2):
            u=min(1,k*20/L);c=(int((a[0]+(b[0]-a[0])*u)//30),int((a[1]+(b[1]-a[1])*u)//30));G.setdefault(c,[]);(G[c][-1:]!=[s]) and G[c].append(s)
out={};st={}
for k in('motorway','trunk','primary','secondary','tertiary'):
    F=[]
    for l in r.get(k,[]):
        v={1:0,-1:0,0:0,None:0}
        for i in range(0,len(l)-2,2):
            ax,az,bx,bz=l[i:i+4];L=math.hypot(bx-ax,bz-az)
            if L<.5:continue
            dx,dz=(bx-ax)/L,(bz-az)/L;n=max(1,int(L/8))
            for q in range(n):
                x=ax+(bx-ax)*(q+.5)/n;z=az+(bz-az)*(q+.5)/n;best=None;bd=4
                for ci in(-1,0,1):
                    for cj in(-1,0,1):
                        for a,b,SL,one in G.get((int(x//30)+ci,int(z//30)+cj),[]):
                            ux,uz=(b[0]-a[0])/SL,(b[1]-a[1])/SL;al=(x-a[0])*ux+(z-a[1])*uz;e=abs((x-a[0])*uz-(z-a[1])*ux)+max(0,-al,al-SL);c=ux*dx+uz*dz
                            if abs(c)>.85 and e<bd:bd=e;best=one*(1 if c>0 else -1)
                v[best]+=L/n
        F.append(max((1,-1,0),key=lambda q:v[q]) if v[None]<sum(v.values())*.6 else None)
    st[k]={q:F.count(q) for q in(1,-1,0,None)};out[k]=F
    for l,f in zip(r[k],F):
        if f==-1:
            p=[l[i:i+2] for i in range(0,len(l),2)][::-1];l[:]=[v for q in p for v in q]
    out[k]=[1 if f else f for f in F]
d['ow']=out;json.dump(d,open(P+'data/city.json','w'),separators=(',',':'),ensure_ascii=False);print(st)
