# Marine Drive corrections from OpenStreetMap: storeys, sea wall line, tunnels, shoreline mask. fix_md.py osm_dir
import json,sys,math,zlib,struct
O=sys.argv[1]; R='/Users/sahil/mumbai-city/'
c=json.load(open(R+'blender/old/city.before-md.json')); K=111320*math.cos(math.radians(18.97))
P=lambda e:[((q['lon']-72.82)*K,-(q['lat']-18.97)*110574) for q in e['geometry']]
E=json.load(open(O+'/md.json'))['elements']; B=c['b']; cen=[(sum(b[2::2])/((len(b)-2)/2),sum(b[3::2])/((len(b)-2)/2)) for b in B]
name={}; n=0
for e in E:
    t=e.get('tags',{})
    if 'building' not in t or not e.get('geometry'): continue
    g=P(e)[:-1]; x=sum(a for a,_ in g)/len(g); z=sum(b for _,b in g)/len(g); i=min(range(len(B)),key=lambda i:(cen[i][0]-x)**2+(cen[i][1]-z)**2)
    if math.hypot(cen[i][0]-x,cen[i][1]-z)>6: continue
    if t.get('name'): name.setdefault(t['name'],i)
    try: lv=float(t.get('building:levels','0').split(';')[0])
    except: lv=0
    if t.get('height'):
        try: B[i][0]=float(t['height'].split()[0]); n+=1; continue
        except: pass
    if lv>=1: B[i][0]=round(lv*(3.7 if lv>9 else 3.5)+1.4,1); n+=1
print('heights set',n)
for b in B:
    if b[0]>330: b[0]=160  # implausible tag, no such tower here
c['hide']=[name[k] for k in ('Air-India Building','Express Towers','Trident, Nariman-Point','The Oberoi','NCPA apartments','The Ambassador','Soona Mahal')]
for i in c['hide']: B[i][1]=0
for k,h in (('Tata Theatre',19),('Jamshed Bhabha Theatre',24),('Maharashtra Vidhan Bhavan',34),('LIC',18),('InterContinental Marine Drive, Mumbai',29)):
    if k in name: B[name[k]][0]=h
# tunnels
def dens(l,s=6):
    o=[]
    for (a,b),(d,e) in zip(l,l[1:]):
        m=max(1,int(math.hypot(d-a,e-b)/s)); o+=[(a+(d-a)*k/m,b+(e-b)*k/m) for k in range(m)]
    return o+[l[-1]]
tp=set()
HAND=False
try:
    for e in json.load(open(O+'/tun.json'))['elements']:
        for x,z in dens(P(e)): tp.add((round(x/8),round(z/8)))
except ValueError: HAND=True
print('tunnel by hand',HAND,len(tp))
def under(x,z): return (-2350<x<345 and 1250<z<2990) if HAND else any((round(x/8)+i,round(z/8)+j) in tp for i in(-1,0,1) for j in(-1,0,1))
cut=0
for k in ('motorway','trunk','primary'):
    out=[]
    for l in c['roads'][k]:
        cur=[]
        for i in range(0,len(l)-2,2):
            mx,mz=(l[i]+l[i+2])/2,(l[i+1]+l[i+3])/2
            if k!='primary' and under(mx,mz):
                cut+=1
                if len(cur)>3: out.append(cur)
                cur=[]; continue
            if not cur: cur=[l[i],l[i+1]]
            cur+=[l[i+2],l[i+3]]
        if len(cur)>3: out.append(cur)
    c['roads'][k]=out
print('tunnel segments removed',cut)
# sea wall
def left(z):
    xs=[]
    for l in c['roads']['primary']:
        for i in range(0,len(l)-2,2):
            if (l[i+1]-z)*(l[i+3]-z)<=0 and l[i+1]!=l[i+3]:
                x=l[i]+(l[i+2]-l[i])*(z-l[i+1])/(l[i+3]-l[i+1])
                if 300<x<480: xs.append(x)
    return min(xs) if xs else None
W=[(-204,4928),(-35,4728),(-8,4698),(91,4574),(168,4458),(229,4346),(260,4281),(298,4191),(334,4096),(360,4002)]
for z in range(3950,3150,-50):
    x=left(z)
    if x: W.append((x-25,z))
fw=next(P(e) for e in E if e.get('tags',{}).get('name')=='Marine Lines Promenade')[::-1]
for i,(x,z) in enumerate(fw):
    a,b=fw[max(0,i-1)],fw[min(len(fw)-1,i+1)]; dx,dz=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dz)
    W.append((x-5*(-dz/L)*1,z-5*(dx/L)*1) if i else (x-5,z))
D=dens(W,4)
for _ in range(40): D=[D[0]]+[((a[0]+2*b[0]+d[0])/4,(a[1]+2*b[1]+d[1])/4) for a,b,d in zip(D,D[1:],D[2:])]+[D[-1]]
D=dens(D[::1],4)[::1]; S=[D[0]]
for q in D[1:]:
    if math.hypot(q[0]-S[-1][0],q[1]-S[-1][1])>=5.9: S.append(q)
c['wall']=[round(v,2) for q in S for v in q]
# shoreline mask
d=open(R+'blender/old/land.before-md.png','rb').read(); p=8; idat=b''
while p<len(d):
    n,t=struct.unpack('>I4s',d[p:p+8])
    if t==b'IHDR': w,h=struct.unpack('>II',d[p+8:p+16])
    if t==b'IDAT': idat+=d[p+8:p+8+n]
    p+=12+n
raw=zlib.decompress(idat); pr=bytearray(w); M=[]
for j in range(h):
    f=raw[j*(w+1)]; r=bytearray(raw[j*(w+1)+1:(j+1)*(w+1)])
    for i in range(w):
        a=r[i-1] if i else 0; b=pr[i]; e=pr[i-1] if i else 0
        if f==1: r[i]=(r[i]+a)&255
        elif f==2: r[i]=(r[i]+b)&255
        elif f==3: r[i]=(r[i]+(a+b)//2)&255
        elif f==4:
            q=a+b-e; pa,pb,pc=abs(q-a),abs(q-b),abs(q-e); r[i]=(r[i]+(a if pa<=pb and pa<=pc else b if pb<=pc else e))&255
    M.append(r); pr=r
m=c['meta']; g=m['g']; ch=0
def put(x,z,v):
    global ch
    i,j=int((x-m['x0'])//g),int((z-m['z0'])//g)
    if M[j][i]!=v: M[j][i]=v; ch+=1
Q=dens(S,2); todo=[]
for i in range(len(Q)):
    a,b=Q[max(0,i-3)],Q[min(len(Q)-1,i+3)]; dx,dz=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dz); nx,nz=dz/L,-dx/L  # going north, sea is on the left (west)
    nx,nz=(nx,nz) if nx<0 else (-nx,-nz)
    for t in range(4,60,2): todo.append((Q[i][0]+nx*t,Q[i][1]+nz*t,0))
    for t in range(-40,3,2): todo.append((Q[i][0]+nx*t,Q[i][1]+nz*t,255))
for q in sorted(todo,key=lambda q:q[2]): put(*q)
out=b''.join(b'\0'+bytes(r) for r in M); ck=lambda t,b:struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
open(R+'data/land.png','wb').write(b'\x89PNG\r\n\x1a\n'+ck(b'IHDR',struct.pack('>IIBBBBB',w,h,8,0,0,0,0))+ck(b'IDAT',zlib.compress(out,9))+ck(b'IEND',b''))
json.dump(c,open(R+'data/city.json','w'),separators=(',',':')); print('wall points',len(S),'mask px',ch,'hide',c['hide'],'ends',S[0],S[-1])
