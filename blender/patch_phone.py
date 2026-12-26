# marine-drive.html: a triangle budget for phones, and the sea's crest lines (round 4). Runs last in md.sh. Phones only
# (the light build); computers are unchanged.
# Sahil's second Android (Adreno 618, 26 Dec): 8 to 18 fps, 3 to 5.7 million triangles a frame. The city was built in Node
# with three.js to count what each thing draws from a phone at street level (Nariman Point, Churchgate, the promenade):
# 3.5 to 4.2 million triangles in the picture alone, before the two shadow passes. The biggest were trees (rain trees of
# 4,100 triangles each out to 230 m, 14,900 each out to 70 m and 99,000 each inside 24 m; round tree tops), parked cars and
# scooters far away at 5,000 to 6,000 triangles each, and the promenade pigeons at full detail.
# 1. Trees: detailed rain and gulmohar trees out to 140 m (was 230), the closer, denser ones out to 45 m (was 70), and never
#    the 99,000-triangle closest ones. Further trees are the round tops, as before; those switch to their 80-triangle shape
#    from 200 m (was 320), and on phones the round tops are the 80-triangle shape everywhere (was 180); detailed trees stand
#    in for them close up anyway. Median hedges out to 80 m (was 130), leafy close up to 18 m (was 26).
#    Map squares of small repeated things (window boxes, AC units, slabs) are 600 m on phones (was 1,200), so more of them
#    fall out of view.
# 2. Parked cars, scooters, bikes, carts and benches far away: shown out to just over half the distance, at most half as many.
# 3. Pigeons and crows on the promenade use their light shape unless one is within about 11 m (was 33 m).
# 4. Sea crests: on phones the swell's light and dark sides were strong and the comic look's flat colour bands turned the
#    crests into hard dark lines. On phones the swell shading is softer and fades out sooner, and on every device the sea gets
#    a third of the colour banding (the halftone and the rest of the comic look stay).
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_phone: expected %d, found %d: %r'%(n,c,a[:100]))
    s=s.replace(a,b)
# 1
R("R=c.y<250?230*230:0,H2=c.y<60?70*70:0,H3=c.y<40?24*24:0","R=c.y<250?(LITE?140*140:230*230):0,H2=c.y<60?(LITE?45*45:70*70):0,H3=c.y<40&&!LITE?24*24:0")
R("return g},g=mk(2);g.userData.far={g:mk(1),d:LITE?320:480}","return g},g=mk(LITE?1:2);g.userData.far={g:mk(1),d:LITE?200:480}")
R("if(d<130*130)A.push([d,h])","if(d<(LITE?80*80:130*130))A.push([d,h])")
R("const m=d<26*26&&n<220?0:1;","const m=d<(LITE?18*18:26*26)&&n<220?0:1;")
R("const k=cut(o,t>1000?180:t>100?700:1200,g.userData.far)","const k=cut(o,t>1000?180:t>100?700:(LITE?600:1200),g.userData.far)")
# 2
R("stream(PROPS[k+'Far'],It[k],RAD[k],CAP[k],vm)","stream(PROPS[k+'Far'],It[k],LITE?RAD[k]*.55:RAD[k],LITE?Math.ceil(CAP[k]*.5):CAP[k],vm)")
R("stream(PROPS[k+'Far'],A,320,60,vehMat(k))","stream(PROPS[k+'Far'],A,LITE?175:320,LITE?30:60,vehMat(k))")
R("stream(PROPS[k+'Far'],pk[i],190,90,vehMat(k))","stream(PROPS[k+'Far'],pk[i],LITE?105:190,LITE?45:90,vehMat(k))")
# 3
R("b.m.geometry=d>(b.m.geometry===b.f?1100:1300)?b.f:b.n","b.m.geometry=d>(b.m.geometry===b.f?(LITE?100:1100):(LITE?130:1300))?b.f:b.n")
# 4
R("N=normalize(N+vec3(-SW.y,0.,-SW.z)*2.4*(1.-smoothstep(250.,1100.,dist)));",
  "N=normalize(N+vec3(-SW.y,0.,-SW.z)*${LITE?'1.3':'2.4'}*(1.-smoothstep(${LITE?'120.,600.':'250.,1100.'},dist)));")
R("float b4=l*4.,lq=(floor(b4)+smoothstep(.35,.65,fract(b4)))/4.;c=mix(c,hu*max(lq,.04),.34);",
  "float b4=l*4.,lq=(floor(b4)+smoothstep(.35,.65,fract(b4)))/4.;c=mix(c,hu*max(lq,.04),.34*(1.-.67*step(1.5,texture2D(tS,uw).a)));")
open(P,'w').write(s);print('patch_phone ok',len(s))
