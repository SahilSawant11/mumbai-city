# Nariman Point's five towers, rebuilt from photographs with real window depth.
# blender -b --factory-startup -P landmarks_np.py   -> writes models/np-towers.json (merged by patch_core.py)
import os,sys
H0=os.path.dirname(os.path.abspath(__file__)); sys.argv=['x','--','/dev/null','/dev/null']
src=open(H0+'/landmarks.py').read()
a=src.index('# CSMT:'); b=src.index('DK=[lin(h)'); c=src.index('# Air India, 105 m')
exec(compile(src[:a],'lm0','exec')); exec(compile(src[b:c],'lm1','exec'))
GD=[lin(h) for h in (0x16222e,0x1c2936,0x111b26,0x22303f)]           # dark glass
CUR=lin(0xb9ab93)                                                    # drawn curtain
def pane(p=.16): return CUR if random.random()<p else random.choice(GD)
def quad(e,u0,u1,z0,z1,d,c): add([e.P(u0,z0,d),e.P(u1,z0,d),e.P(u1,z1,d),e.P(u0,z1,d)],[(0,1,2,3)],c)
def wallhole(e,u0,u1,z0,z1,y0,y1,cut,c,dep,gl):
    """solid strip u0..u1 with a row of openings [(a,b)] between y0..y1, glass set back by dep"""
    quad(e,u0,u1,z0,y0,0,c); quad(e,u0,u1,y1,z1,0,c); u=u0
    for p,q in cut:
        quad(e,u,p,y0,y1,0,c); u=q; quad(e,p,q,y0,y1,-dep,gl())
        for V in (((p,y0),(q,y0)),((p,y1),(q,y1)),((p,y0),(p,y1)),((q,y0),(q,y1))): add([e.P(*V[0],0),e.P(*V[1],0),e.P(*V[1],-dep),e.P(*V[0],-dep)],[(0,1,2,3)],tuple(k*.82 for k in c))
    quad(e,u,u1,y0,y1,0,c)
def top(S,z,c=None): add([(*v,z) for v in S.q],[(0,1,2,3)],c or lin(0x8f8a86))
# ---- Air India, 1974: white slab, rows of small square openings, open loggia under a thin flying roof. The airline's sign came down in 2026: only its mast is left
at=(224,4558); WHT,OFFW=lin(0xe9e7e1),lin(0xd5d3cd); podium(3916,at,11,lin(0xc9c4ba),lin(0xdad6cc),lambda:pane(.3)); S=Slab(ax(.85,.52),64,19)
for i in (0,2):
    e=S.E[i]; n=19; z0=10; fh=(95-13)/n; quad(e,0,e.L,z0,13,0,WHT); m=42; a=2.6; w=(e.L-2*a)/m
    for f in range(n):
        z=13+f*fh; wallhole(e,0,e.L,z,z+fh,z+fh*.40,z+fh*.64,[(a+k*w+w*.16,a+(k+1)*w-w*.16) for k in range(m)],WHT,.45,lambda:pane(.10))
    quad(e,0,e.L,95,96.2,0,WHT)
for i in (1,3):
    e=S.E[i]; quad(e,0,3.2,10,96.2,0,WHT); quad(e,e.L-3.2,e.L,10,96.2,0,WHT)
    for u in (3.2,e.L-3.2): add([e.P(u,10,0),e.P(u,96.2,0),e.P(u,96.2,-1.6),e.P(u,10,-1.6)],[(0,1,2,3)],OFFW)
    for f in range(23):
        z=10+f*86.2/23; h=86.2/23; quad(e,3.2,e.L-3.2,z,z+h*.30,-1.45,lin(0x5b6673)); 
        for k in range(8): u=3.2+k*(e.L-6.4)/8; quad(e,u+.05,u+(e.L-6.4)/8-.05,z+h*.30,z+h,-1.6,pane(.08))
top(S,96.2); S.box(0,0,96.2,102.0,52,10.5,lin(0x4c5358))
for u in range(60):
    for v in (-5.35,5.35): S.box(-25.6+u*51.2/59,v,96.2,102,.16,.25,lin(0xa9a598))
for k in range(17):
    for v in (-8.9,8.9): S.box(-31.2+k*62.4/16,v,96.2,102.2,.34,.5,WHT)
for v in (-4.5,0,4.5): S.box(-31.2,v,96.2,102.2,.4,.4,WHT); S.box(31.2,v,96.2,102.2,.4,.4,WHT)
S.box(0,0,96.2,97.1,63.6,18.8,WHT); S.box(0,0,102.2,102.9,69,24,lin(0xc9c0ad)); S.box(0,0,102.9,103.2,68.2,23.2,lin(0x9b968c))
S.box(13,0,103.2,107.6,1.9,1.9,lin(0xd6c08f)); S.box(13,0,107.6,108,2.4,2.4,lin(0xb9a67c))
for k in range(3): rod((*S.P(-22+k*2.6,3),103.2),(*S.P(-22+k*2.6,3),108.5+k),.07,lin(0xa5a8aa))
emit('AirIndia',at,[[64,19,S.rz,103],[78,52,S.rz,11]])
# ---- Express Towers: grey stone-chip concrete frame, balcony rails as long rectangles, pale yellow soffits, dark glazing
at=(228,4634); GR,GR2,YL=lin(0x84868a),lin(0x66696e),lin(0xcdb98a); podium(3146,at,9,lin(0x6f7176),lin(0x8c8e92),lambda:pane(.1)); S=Slab(ax(.97,-.22),56,22); nf=25; fh=(103-9)/nf
for i in (0,2):
    e=S.E[i]; nb=7; w=e.L/nb; quad(e,0,e.L,9,103,-1.5,GR2)
    for f in range(nf):
        z=9+f*fh
        for k in range(int(e.L/1.25)): u=k*1.25; quad(e,u+.05,min(e.L,u+1.2),z+.55,z+fh-.45,-1.42,pane(.14))
        e.box(0,e.L,z-.02,z+.18,-1.5,.02,YL); e.box(0,e.L,z+.18,z+.42,-.2,.06,GR)
        for b_ in range(nb):
            for p,q in ((.04,.24),(.26,.74),(.76,.96)):
                u0,u1=(b_+p)*w,(b_+q)*w; e.box(u0,u1,z+1.12,z+1.26,-.05,.1,GR); e.box(u0,u1,z+.42,z+.52,-.05,.1,GR); e.box(u0,u0+.14,z+.5,z+1.14,-.05,.1,GR); e.box(u1-.14,u1,z+.5,z+1.14,-.05,.1,GR)
    for k in range(nb+1): u=min(e.L-.45,max(0,k*w-.22)); e.box(u,u+.45,9,104,-1.5,.45,GR)
for i in (1,3):
    e=S.E[i]; quad(e,0,e.L,9,104,0,GR); 
    for k in range(1,4): e.box(e.L*k/4-.08,e.L*k/4+.08,9,104,0,.1,GR2)
    for f in range(nf): z=9+f*fh; quad(e,e.L*.42,e.L*.58,z+.9,z+fh-.6,.03,pane(.1))
top(S,104); S.box(0,0,103,105,56.3,22.3,GR); S.box(-8,0,105,109,22,12,GR2); S.box(14,3,105,107.6,9,8,GR2); emit('Express',at,[[56,22,S.rz,105]])
# ---- Trident, 1973, 35 storeys: deep cream egg-crate on the long sides, narrow blank ends with two window strips, saw-tooth crown
at=(106,4684); CR,CR2=lin(0xd9d2ba),lin(0xe8e2cd); podium(4735,at,10,lin(0xd2c9b2),CR2,lambda:pane(.35)); S=Slab(ax(.62,-.78),62,21); z0,z1=13,105.5; nf=32; fh=(z1-z0)/nf
for i in (0,2):
    e=S.E[i]; quad(e,0,e.L,10,118,-1.7,CR); nb=18; w=e.L/nb; quad(e,0,e.L,10,z0,0,CR)
    for f in range(nf+1):
        z=z0+f*fh; e.box(0,e.L,z-.38,z+.32,-1.7,.12,CR2)
        if f<nf:
            for k in range(nb): quad(e,k*w+.2,(k+1)*w-.2,z+.32,z+1.02,-1.6,CR); quad(e,k*w+.25,(k+.5)*w-.04,z+1.02,z+fh-.40,-1.55,pane(.22)); quad(e,(k+.5)*w+.04,(k+1)*w-.25,z+1.02,z+fh-.40,-1.55,pane(.22))
    for k in range(nb+1): u=min(e.L-.42,max(0,k*w-.21)); e.box(u,u+.42,z0,z1,-1.7,-.04,CR2)
    e.box(0,e.L,z1,z1+2.6,-1.7,.12,CR); 
    for k in range(int(e.L/1.6)): quad(e,k*1.6+.1,k*1.6+1.5,z1+.5,z1+2.1,.15,pane(0))
    e.box(0,e.L,z1+2.6,z1+3.4,-1.7,.5,CR2); quad(e,0,e.L,z1+3.4,117,-.5,lin(0xb9b29c))
    for k in range(int(e.L/.5)): quad(e,k*.5+.12,k*.5+.22,z1+3.6,116.6,-.46,lin(0x8f8975))
    for k in range(31):     # raking fins
        u=.25+k*(e.L-.5)/30; V=[e.P(u+s,z,d) for s in (-.17,.17) for z,d in ((z1+3.4,-.5),(z1+3.4,.55),(118.4,1.35),(118.4,-.5))]; faces(V,[(0,1,2,3),(4,5,6,7),(1,2,6,5),(2,3,7,6)],CR2)
for i in (1,3):
    e=S.E[i]; L=e.L; quad(e,0,L,10,118,0,CR)
    for a_,b_ in ((1.0,3.5),(11.6,14.6)):
        for f in range(nf): z=z0+f*fh; quad(e,a_,b_,z+.75,z+fh-.5,.05,pane(.12)); e.box(a_-.1,b_+.1,z+.6,z+.75,0,.16,CR2)
    for k in range(9): u=L*k/8; e.box(max(0,u-.07),min(L,u+.07),10,109,0,.12,tuple(q*.86 for q in CR))
    e.box(0,L,108.6,109.4,0,.3,CR2)
    for a_,b_ in ((1.2,5.6),(L-5.6,L-1.2)):
        for k in range(9): e.box(a_,b_,110.4+k*.7,110.7+k*.7,0,.12,lin(0xa49d88))
    e.box(L*.40,L*.60,111,115.6,0,.18,lin(0x2c4f86))
top(S,117); S.box(0,0,117,120.5,34,12,CR); S.box(0,0,120.5,121,35,13,CR2); emit('Trident',at,[[62,21,S.rz,118]])
# ---- The Oberoi: lower white slab with long ribbon windows between deep sills (height from photographs)
at=(50,4752); podium(4734,at,10,lin(0xcfc9bd),lin(0xe4dfd4),lambda:pane(.35)); S=Slab(ax(.62,-.78),58,22); z0=12; nf=12; fh=(51-z0)/nf
for i in range(4):
    e=S.E[i]; quad(e,0,e.L,10,53,-1.0,WHT); n=round(e.L/2.2); w=e.L/n
    for f in range(nf):
        z=z0+f*fh; e.box(0,e.L,z-.35,z+1.0,-1,.1,WHT); e.box(0,e.L,z+.92,z+1.06,-.1,.25,OFFW)
        for k in range(n): quad(e,k*w+.05,(k+1)*w-.05,z+1.0,z+fh-.35,-.9,pane(.2))
        for k in range(0,n+1,3): u=min(e.L-.3,max(0,k*w-.15)); e.box(u,u+.3,z+1,z+fh-.35,-1,-.2,OFFW)
    e.box(0,e.L,z0+nf*fh-.35,53,-1,.2,WHT)
    for u in (0,e.L-1.1): e.box(u,u+1.1,10,53,-1,.15,WHT)
top(S,52.4); S.box(6,0,52.4,57,22,11,OFFW); S.box(-16,3,52.4,55,8,7,OFFW); emit('Oberoi',at,[[58,22,S.rz,53]])
# ---- NCPA apartments, 23 storeys: earth-brown piers rising past dark, deeply shaded balconies, plain brown crown
at=(-30,4838); BR,BR2,OC=lin(0x7b5743),lin(0x54402f),lin(0x946a48); RAIL=lin(0xb9a78f); PX=ax(.65,-.76)
for u,v,w,h in ((-17,4,26,77),(13,-4,32,80)):
    c=Slab(PX,1,1).P(u,v); S=Slab(PX,w,25,*c); z0=5; nf=21; fh=(h-8-z0)/nf
    for i in (0,2):
        e=S.E[i]; quad(e,0,e.L,0,h,-1.9,BR2); nb=3; bw=e.L/nb
        for f in range(nf):
            z=z0+f*fh; e.box(0,e.L,z-.12,z+.16,-1.9,.05,RAIL); e.box(0,e.L,z+.16,z+.85,-.12,0,BR2); e.box(0,e.L,z+.92,z+1.05,-.1,.08,RAIL)
            for k in range(round(e.L/1.5)): q=e.L/round(e.L/1.5); quad(e,k*q+.06,(k+1)*q-.06,z+.2,z+fh-.2,-1.82,pane(.12))
        for k in range(nb+1): q=min(e.L-2.1,max(0,k*bw-1.05)); e.box(q,q+2.1,0,h,-1.9,.9,BR)
        for k in range(nb): q=(k+.5)*bw; e.box(q-.2,q+.2,0,h-8,-1.9,.12,BR)
        e.box(0,e.L,h-8,h,-1.9,1.1,OC); [e.box(e.L*k/8-.06,e.L*k/8+.06,h-8,h,1.1,1.16,BR) for k in range(1,8)]
    for i in (1,3):
        e=S.E[i]; quad(e,0,e.L,0,h,0,BR); e.box(e.L*.62,e.L*.98,0,h-3,0,1.5,BR); quad(e,e.L*.28,e.L*.50,0,h-8,.03,BR2)
        for f in range(nf): z=z0+f*fh; quad(e,e.L*.30,e.L*.48,z+.9,z+fh-.35,.07,pane(.12)); e.box(e.L*.27,e.L*.51,z-.1,z+.75,0,.7,RAIL if f%1 else OC)
        e.box(0,e.L,h-8,h,0,.45,OC)
    top(S,h); S.box(0,0,h,h+3.5,12,10,BR2)
emit('NCPA',at,[[58,30,PX,80]])
p=src.index('import numpy as np, base64'); q=src.index('gr=lambda a,b,h'); exec(compile(src[p:q],'pk','exec')); json.dump(J,open(H0+'/../models/np-towers.json','w'),separators=(',',':'))
