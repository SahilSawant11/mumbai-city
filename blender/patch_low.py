# marine-drive.html: weak laptop graphics (Intel HD / UHD) and nights (round 6). Runs last in md.sh.
# Sahil's friend's Windows laptop (27 Dec): Intel UHD Graphics 630 on Direct3D 11, 11 fps, frame 88 ms, script 19 ms,
# 1152x648 at scale 0.60 (the floor of its tier), glow off, low fx on, 445 draws, 3.58 million triangles, at night with the
# camera among tree leaves. Script is a fifth of the frame, so the graphics chip is the limit, and with leaves filling the
# screen the cost is mostly per pixel: every leaf layer is shaded, and every shaded pixel reads the shadow maps 25 times.
# 1. Intel HD and UHD graphics (not UHD 7xx, Iris or Arc) start on Low instead of Medium. They are the older built-in chips;
#    the game already learnt this on a second visit, now it starts there.
# 2. When the picture is still too slow at the bottom of a tier, resolution goes lower before it stops: 42% on Low (was
#    50%) and 50% on Medium (was 60%). Phones and higher tiers keep their floors.
# 3. Night: the sun's shadow maps are not redrawn after dusk (uNight >= .85), but every pixel kept reading the old ones. Now
#    they are switched off for the night and come back at the next dusk. The sun is too dim then for its shadows to show.
#    All devices.
# 4. Light build: close-up shadow edges read 9 points of the shadow map (was 16).
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_low: expected %d, found %d: %r'%(n,c,a[:100]))
    s=s.replace(a,b)
# 1
R(r"else if(/Intel/i.test(g))t=/Arc.*A\d{3}/i.test(g)?3:/Iris.*Xe|Arc|Intel\(R\) Graphics\b/i.test(g)?2:1;",
  r"else if(/Intel/i.test(g))t=/Arc.*A\d{3}/i.test(g)?3:/Iris.*Xe|Arc|Intel\(R\) Graphics\b/i.test(g)?2:/\bU?HD Graphics\b(?! 7\d\d)/i.test(g)?0:1;")
# 2
R("const FL=TOUCH?.75:[.5,.6,.7,.8][QT]","const FL=TOUCH?.75:[.42,.5,.7,.8][QT]")
# 3
R("if(U.uNight.value<.85)shadowPass();",
  "if(U.uNight.value<.85){if(post.nt){post.nt=0;sunMoved=true}shadowPass()}else if(!post.nt){post.nt=1;U.uSM.value.makeTranslation(1e6,1e6,0);U.uSM2.value.makeTranslation(1e6,1e6,0)}")
# 4
R("for(int i=0;i<4;i++)for(int j=0;j<4;j++){float wx=i==0?1.-f.x:i==3?f.x:1.,wy=j==0?1.-f.y:j==3?f.y:1.;ns+=",
  "for(int i=0;i<${LITE?3:4};i++)for(int j=0;j<${LITE?3:4};j++){float wx=i==0?1.-f.x:i==${LITE?2:3}?f.x:1.,wy=j==0?1.-f.y:j==${LITE?2:3}?f.y:1.;ns+=")
R("ns/=9.;if(eg<.86)return ns;}","ns/=${LITE?4:9}.;if(eg<.86)return ns;}")
open(P,'w').write(s);print('patch_low ok',len(s))
