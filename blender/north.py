# Extends the map 1.5 km north (land mask, main roads) and adds real ground heights for Bandra.
# Run after bandra.py. usage: north.py coast_roads.json elevation_grid.json
import json,math,sys,zlib,struct
P='/Users/sahil/mumbai-city/';d=json.load(open(P+'data/city.json'));N=json.load(open(sys.argv[1]));G=json.load(open(sys.argv[2]))
KX=111320*math.cos(math.radians(18.97));X=lambda p:((p['lon']-72.82)*KX,-(p['lat']-18.97)*110574);M=d['meta'];GW,GH,g=M['gw'],M['gh'],M['g']
b=open(P+'blender/old/land.before-hills.png','rb').read();i=8;z=b''
while i<len(b):
    n,t=struct.unpack('>I4s',b[i:i+8]);z+=b[i+8:i+8+n] if t==b'IDAT' else b'';i+=12+n
r=zlib.decompress(z);p=bytearray(GW);R=[]
for y in range(GH):
    f=r[y*(GW+1)];L=bytearray(r[y*(GW+1)+1:(y+1)*(GW+1)])
    for x in range(GW):
        a=L[x-1] if x else 0;u=p[x];q=p[x-1] if x else 0
        if f==1:L[x]=L[x]+a&255
        elif f==2:L[x]=L[x]+u&255
        elif f==3:L[x]=L[x]+(a+u)//2&255
        elif f==4:
            e=a+u-q;pa,pb,pc=abs(e-a),abs(e-u),abs(e-q);L[x]=L[x]+(a if pa<=pb and pa<=pc else u if pb<=pc else q)&255
    R.append(L);p=L
K=300;z0=M['z0']-K*g;C=[[X(q) for q in e['geometry']] for e in N if e['tags'].get('natural')=='coastline']
W=[[X(q) for q in e['geometry']] for e in N if e['tags'].get('natural')=='water' and e.get('geometry')]+[[X(q) for q in m['geometry']] for e in N if e['tags'].get('natural')=='water' for m in e.get('members',[]) if m.get('role')=='outer' and m.get('geometry')]
def cross(lines,zz):
    o=[]
    for l in lines:
        for a,c in zip(l,l[1:]):
            if (a[1]>zz)!=(c[1]>zz):o.append(a[0]+(c[0]-a[0])*(zz-a[1])/(c[1]-a[1]))
    return sorted(o)
new=[]
for j in range(K+1):
    zz=z0+(j+.5)*g;c=cross(C,zz);w=cross([l for l in W if l[0]==l[-1]],zz);L=bytearray(GW)
    for i in range(GW):
        x=M['x0']+(i+.5)*g;land=sum(q<x for q in c)%2
        if land and sum(q<x for q in w)%2:land=0
        L[i]=255 if land else 0
    new.append(L)
chk=new.pop();print('seam mismatch px',sum((a>127)!=(c>127) for a,c in zip(chk,R[0])),'of',GW)
R=new+R;raw=b''.join(b'\0'+bytes(l) for l in R);ck=lambda t,q:struct.pack('>I',len(q))+t+q+struct.pack('>I',zlib.crc32(t+q))
open(P+'data/land.png','wb').write(b'\x89PNG\r\n\x1a\n'+ck(b'IHDR',struct.pack('>IIBBBBB',GW,len(R),8,0,0,0,0))+ck(b'IDAT',zlib.compress(raw,9))+ck(b'IEND',b''))
zold=M['z0'];M['z0']=round(z0,1);M['gh']=len(R)
land=lambda x,z:(lambda i,j:0<=i<GW and 0<=j<len(R) and R[j][i]>127)(int((x-M['x0'])//g),int((z-z0)//g))
c2=M['core2'];RC={'motorway':'motorway','trunk':'trunk','primary':'primary','secondary':'secondary','tertiary':'tertiary'};n=0
for e in N:
    k=RC.get(e['tags'].get('highway','').replace('_link',''))
    if not k or e['tags'].get('tunnel'):continue
    o=e['tags'].get('oneway');run=[]
    for q in [X(p) for p in e['geometry']]+[None]:
        if q and zold>q[1]>z0+12 and M['x0']<q[0]<M['x1'] and (q[0]>c2[0]+c2[2]-2 or k in('motorway','trunk')):run.append(q);continue
        if len(run)>1:d['roads'][k].append([round(v) for q2 in (run if o!='-1' else run[::-1]) for v in q2]);d['ow'][k].append(1 if o in('yes','1','-1') or k=='motorway' else 0);n+=1
        run=[]
# --- ground heights: the source is a surface model, so roofs are filtered out before smoothing
S,X0,Z0=40,-800,-11400;H,Wd=len(G),len(G[0]);at=lambda A,j,i:A[max(0,min(H-1,j))][max(0,min(Wd-1,i))]
A=[[sorted(at(G,j+a,i+b) for a in(-1,0,1) for b in(-1,0,1))[1] for i in range(Wd)] for j in range(H)]
def blur(A):return [[sum(at(A,j+a,i+b)*w for a,b,w in((0,0,4),(0,1,2),(0,-1,2),(1,0,2),(-1,0,2),(1,1,1),(1,-1,1),(-1,1,1),(-1,-1,1)))/16 for i in range(Wd)] for j in range(H)]
A=blur(A);ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(max(0,min(1,(v-a)/(b-a))))
PR=[[(336,-9314),(252,-9281),(205,-9182),(168,-9030),(147,-8896),(84,-8794),(3,-8619),(-30,-8532),(-53,-8445),(-110,-8245)],[(218,-10039),(205,-10108),(266,-10363),(324,-10529),(291,-10698),(258,-10825),(293,-10999),(204,-11213),(150,-11430)]]
def ds(x,z):
    m=1e9
    for l in PR:
        for (a,b_),(c,e) in zip(l,l[1:]):
            t=max(0,min(1,((x-a)*(c-a)+(z-b_)*(e-b_))/((c-a)**2+(e-b_)**2)));m=min(m,math.hypot(x-a-t*(c-a),z-b_-t*(e-b_)))
    return m
for j in range(H):
    for i in range(Wd):
        x,z_=X0+i*S,Z0+j*S;v=A[j][i];v=max(0,v-4)*ss(9,17,v)*ss(22,95,ds(x,z_))*(1-ss(1300,1600,x))*(1-ss(-8330,-8240,z_))
        near=min([math.hypot(a*20,c*20) for a in range(-4,5) for c in range(-4,5) if not land(x+a*20,z_+c*20)] or [99]);A[j][i]=v*ss(10,80,near)
A=blur(A)
for nm,cx,cz,r0,r1 in(('church',278,-8466,48,100),):
    q=[A[j][i] for j in range(H) for i in range(Wd) if math.hypot(X0+i*S-cx,Z0+j*S-cz)<r0];h=sum(q)/len(q);print(nm,'ground',round(h,1),'from',round(min(q),1),round(max(q),1))
    for j in range(H):
        for i in range(Wd):t=1-ss(r0+20,r1+20,math.hypot(X0+i*S-cx,Z0+j*S-cz));A[j][i]+=(h-A[j][i])*t
print('highest',round(max(max(l) for l in A),1));d['dem']={'x':X0,'z':Z0,'s':S,'w':Wd,'h':H,'v':[round(v*10) for l in A for v in l]}
json.dump(d,open(P+'data/city.json','w'),separators=(',',':'),ensure_ascii=False);print('roads added',n)
for j in range(0,H,4):print(Z0+j*S,' '.join('%2d'%A[j][i] for i in range(14,60,2)))
