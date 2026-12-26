# marine-drive.html: phones draw full detail only right beside you, and do less busywork each frame (round 5). Runs last in
# md.sh. Phones only (the light build); computers are unchanged.
# Sahil's Adreno 618 after PR 74 (26 Dec): 27 fps, frame 37 ms, script 16 ms, 217 draws, 2.46 million triangles. Frame rate
# has followed the triangle count on both test phones, so triangles are still the main cost. Counted in Node with three.js
# from a phone on the promenade: the picture plus the close-up shadow map (drawn every other frame on phones, 1.35 million
# triangles each time). In both, the heaviest things were full-detail versions of nearby things shown far out: Marine Drive
# building fronts (37,000 to 48,000 triangles each, out to 95 to 105 m), traffic and parked cars (12,000 to 14,000 each, out
# to 34 to 45 m), scooters, promenade palms (6,700 each, out to 70 m) and rain trees (14,900 each, out to 45 m).
# Script time: the blowing leaves, paper and footballs took about 40% of it, mostly looking up the ground height under
# each leaf two or three times a step.
# 1. Full detail only close by: building fronts within 55 to 62 m (was 95 to 105), traffic within 20 m (was 38), parked cars
#    and Marine Drive cars within 18 to 22 m (was 34 to 45), scooters, bikes, carts and benches within 15 m (was 26), stalls
#    and other props within 28 m (was 48), promenade palms within 30 m (was 70), denser trees within 22 m (was 45). Past
#    that the lighter versions that were already used further out.
# 2. Loose things in the wind: 120 leaves and papers (was 340), 10 footballs (was 26), 200 dust specks (was 420). A leaf
#    looks up the ground again only once it has moved 25 cm; a pigeon once it has walked 30 cm.
# 3. Promenade hedges close up: about half the triangles (a coarser leafy box and 400 leaf tufts instead of 900 per
#    6 m length), and the plain far hedge from 40 m (was 70).
# 4. Small repeated boxes spread over the whole city (AC units, window boxes, slabs, 40,000 to 100,000 triangles a batch)
#    were drawn whole in every pass, the close-up shadow map included. On phones they are cut into map squares too, so
#    squares out of view or too far to be a pixel are skipped.
# 5. Tetrapods below the promenade: the plain version from 60 m (was 90), with four-sided legs instead of six. They were
#    meant to cast no shadows (their parts are marked so) but were still drawn into both shadow maps; on phones now not.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_weak: expected %d, found %d: %r'%(n,c,a[:100]))
    s=s.replace(a,b)
# 1
R("const n=!!b.N&&d<(b.N.visible?105:95)","const n=!!b.N&&d<(b.N.visible?(LITE?62:105):(LITE?55:95))")
R("if(!b.N&&d<170&&!one)","if(!b.N&&d<(LITE?120:170)&&!one)")
R("hi=d2<38*38&&vH[k.ty]<VHC","hi=d2<(LITE?400:1444)&&vH[k.ty]<VHC")
R("near[near.length-1].min2=45*45;stream(PROPS[k],A,45,16,vehMat(k))","near[near.length-1].min2=LITE?484:2025;stream(PROPS[k],A,LITE?22:45,16,vehMat(k))")
R("near[near.length-1].min2=34*34;stream(PROPS[k],pk[i],34,16,vehMat(k))","near[near.length-1].min2=LITE?324:1156;stream(PROPS[k],pk[i],LITE?18:34,16,vehMat(k))")
R("nr=vm?26:48;","nr=LITE?(vm?15:28):(vm?26:48);")
R("near[near.length-1].min2=70*70;stream(PROPS.PalmNear,MDpalm,70,26,treeM())","near[near.length-1].min2=LITE?900:4900;stream(PROPS.PalmNear,MDpalm,LITE?30:70,26,treeM())")
R("H2=c.y<60?(LITE?45*45:70*70):0","H2=c.y<60?(LITE?22*22:70*70):0")
# 2
R("const G9=9.81,NL=340,NB=26,","const G9=9.81,NL=LITE?120:340,NB=LITE?10:26,")
R("const DN=420,","const DN=LITE?200:420,")
R("const gL=(l,x,z)=>{if(l.gx!==x||l.gz!==z){l.g=gAt(x,z);l.gx=x;l.gz=z}return l.g};",
  "const gL=LITE?(l,x,z)=>{if(!(Math.abs(l.gx-x)<=.25&&Math.abs(l.gz-z)<=.25)){l.g=gAt(x,z);l.gx=x;l.gz=z}return l.g}:(l,x,z)=>{if(l.gx!==x||l.gz!==z){l.g=gAt(x,z);l.gx=x;l.gz=z}return l.g};")
R("o.position.set(b.x,hgt(b.x,b.z)+.555,b.z)",
  "o.position.set(b.x,(LITE?(Math.abs(b.hx-b.x)<=.3&&Math.abs(b.hz-b.z)<=.3?b.hy:(b.hx=b.x,b.hz=b.z,b.hy=hgt(b.x,b.z))):hgt(b.x,b.z))+.555,b.z)")
# 3
R("gh=new THREE.BoxGeometry(1,.8,6.1,8,5,40)","gh=new THREE.BoxGeometry(1,.8,6.1,LITE?5:8,LITE?3:5,LITE?24:40)")
R("for(let t=0;t<900;t++){const f=(rr()*ix.length/3|0)*3","for(let t=0;t<(LITE?400:900);t++){const f=(rr()*ix.length/3|0)*3")
R("gh.userData.far={g:f,d:LITE?70:110}","gh.userData.far={g:f,d:LITE?40:110}")
# 4
R("if(t*o.count<1e5&&!g.userData.far)continue;","if(t*o.count<(LITE?4e4:1e5)&&!g.userData.far)continue;")
# 5
R("GF=tg(6,[[.48,0,.55],[.31,1.1,1]])","GF=tg(LITE?4:6,[[.48,0,.55],[.31,1.1,1]])")
R("L.addLevel(mN,0);L.addLevel(mF,LITE?90:120);scene.add(L)","L.addLevel(mN,0);L.addLevel(mF,LITE?60:120);if(LITE)L.userData.noCast=true;scene.add(L)")
open(P,'w').write(s);print('patch_weak ok',len(s))
