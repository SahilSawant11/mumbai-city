# Map fixes for Nariman Point, Churchgate and Marine Drive: buildings the first import missed (OpenStreetMap multipolygons, blender/src/osm-south.json),
# corrected heights, and Brabourne's stands and Vidhan Bhavan taken out as plain blocks (modelled in south.py).
# python3 blender/south_map.py: blender/old/city-core.before-south.json -> data/city-core.json. New buildings go at the end: other files name buildings by number.
import json,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C=json.load(open(ROOT+'/blender/old/city-core.before-south.json')); B=C['b']; N0=len(B)
H={2788615:33,2788616:38,2788617:22,5273449:38,5273450:21,5273451:30,5273452:24,5273453:29,5317353:21,5317354:22,5317356:24,5317357:22,5317358:22,5317359:22,5337804:24,5337805:22,5337806:26,353351951:36,358470261:22,511774450:11,358470326:17,207413371:24,356173955:24}
ID={}
def ins(x,z,q):
    r=False
    for i in range(len(q)):
        a,b=q[i],q[i-1]
        if (a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0]: r=not r
    return r
cen=lambda b:(sum(b[2::2])/(len(b)//2-1),sum(b[3::2])/(len(b)//2-1))
new=json.load(open(ROOT+'/blender/src/osm-south.json')); gone=0
def over(q,b):                              # share of q's ground already built on by b
    x=[p[0] for p in q]; z=[p[1] for p in q]; e=list(zip(b[2::2],b[3::2])); n=m=0
    if max(b[2::2])<min(x) or min(b[2::2])>max(x) or max(b[3::2])<min(z) or min(b[3::2])>max(z): return 0
    for i in range(24):
        for j in range(24):
            X=min(x)+(max(x)-min(x))*(i+.5)/24; Z=min(z)+(max(z)-min(z))*(j+.5)/24
            if ins(X,Z,q): n+=1; m+=ins(X,Z,e)
    return m/max(1,n)
had=[]
for i,nm,q in new:
    k=max(range(N0),key=lambda k:over(q,B[k]) if B[k][0]>1 else 0)
    if over(q,B[k])>.35: ID[i]=k; had.append((i,k)); continue
    for k in range(N0):                      # invented fillers standing on a real plot go
        if B[k][1]==4 and ins(*cen(B[k]),q): x,z=cen(B[k]); B[k]=[0,0]+[round(x,1),round(z,1)]*3; gone+=1
    ID[i]=len(B); B.append([H[i],0]+[v for p in q for v in p])
for x in (0,641,643,3): cx,cz=cen(B[x]); B[x]=[0,0]+[round(cx,1),round(cz,1)]*3       # Brabourne's stands, the club pavilion, Vidhan Bhavan
# invented blocks: none inside Vidhan Bhavan's compound; the ministers' bungalows around Mahatma Gandhi Garden are low, not flats
real=json.load(open(ROOT+'/blender/src/osm-real-ids.json'))
for k in range(N0):
    if B[k][0]<1: continue
    x,z=cen(B[k])
    if k in real:
        if (x-462)**2+(z-4850)**2<60**2: B[k][0]=7
        continue
    if (x-462)**2+(z-4850)**2<78**2: B[k]=[0,0]+[round(x,1),round(z,1)]*3; gone+=1
    elif 385<x<690 and 4560<z<4800: B[k][0]=7.5+k%3
B[389][0]=30                                                                            # Mantralaya, seven storeys and a service floor
# [building, facade style, palette, storeys] for real_south.js: drawn as towers with window depth, like the rest of Nariman Point
C['npx']=[[690,'band',0,14],[694,'grid',2,11],[695,'fins',0,13],[700,'band',2,13],[701,'grid',0,8],[5068,'grid',0,16],[1070,'band',0,17],[3914,'glass',4,17],[3144,'band',2,13],
 [5999,'fins',4,20],[1042,'grid',0,16],[5986,'band',2,16],[5987,'band',2,16],[5988,'band',2,16],[389,'band',0,7],[1053,'grid',2,12],[953,'band',1,7],
 [ID[2788616],'grid',0,9],[ID[2788615],'band',5,8],[ID[5273449],'glass',4,9],[ID[353351951],'grid',5,8],[ID[5273451],'band',2,7],[ID[5273453],'band',0,7],[1117,'band',2,5]]
C['mdx']=[[ID[5317354],'B',4],[ID[5317353],'A',3]]                                      # two more Art Deco blocks on the front: Shanti Kuteer, Ganga Vihar
# Coastal Road ramps at the Princess Street end: from the tunnel mouth up to the street
C['ramp']=[[6.3,138,2609.5,173,2663,186,2688,225,2762,262,2841],[4.8,222,2683,254.5,2742,279,2791,295,2822]]                # half width, then the line, tunnel mouth first
for l in C['roads']['motorway']:
    if abs(l[0]-216)<2 and abs(l[1]-2668)<2: l[:4]=[222,2683,254.5,2742,279,2791]
    if abs(l[-2]-105)<2 and abs(l[-1]-2559)<2: l[-2:]=[138,2609.5]
for k,l in reversed(list(enumerate(C['roads']['motorway']))):      # the link from Marine Drive would cross the ramp's wall
    if len(l)==4 and abs(l[0]-212)<2 and abs(l[1]-2700.3)<2: C['roads']['motorway'].pop(k); C['ow']['motorway'].pop(k)
C['metro']=[[558,4453,'A2','चर्चगेट मेट्रो','Churchgate Metro'],[699,4241,'B2','चर्चगेट मेट्रो','Churchgate Metro'],[763,4238,'B1','चर्चगेट मेट्रो','Churchgate Metro'],[595,4350,'A4','चर्चगेट मेट्रो','Churchgate Metro'],[560,4985,'A1','विधान भवन','Vidhan Bhavan']]
json.dump(C,open(ROOT+'/data/city-core.json','w'),separators=(',',':')); print('already there',had,'added',len(new)-len(had),'removed fillers',gone,'total',len(B))
