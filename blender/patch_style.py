# marine-drive.html: outfits and the store (blender/real_fit.js, blender/real_store.js). Run last (blender/md.sh does).
# - AFTERGLOW (blender/real_afterglow.js), WINGS (blender/real_wings.js) and FIT go in front of heroSkin; every hero skin material (yours and each other player's copy) gets the outfit shader and its own uniforms.
# - Other players: the outfit they wear comes with their profile (server/worker.js passes "o" along), and their avatar puts it on.
#   Their wings come the same way ("w").
# - "Store" in the pause menu; standby (the idle wallpaper) waits while the store is open.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_style: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
R("const heroSkin=n=>{",open(ROOT+'/blender/real_afterglow.js').read()+open(ROOT+'/blender/real_wings.js').read()+open(ROOT+'/blender/real_fit.js').read()+"self.FIT=FIT;\nconst heroSkin=n=>{")
# the game's main script is one block (blender/patch_hud.py), so the store's own script reaches what it needs through self.MDX
R("const exitWalk=","self.MDX={HA,walk,look,cam,cv,hero,world:()=>world,sun:()=>U.uSun.value};\nconst exitWalk=")
# the camera looks at what the store is showing: you, or the car
R("ctl.target.set(p.x,p.y+1.6-MOVES.low(),p.z);","ctl.target.set(p.x,p.y+1.6-MOVES.low(),p.z);if(self.STORE&&STORE.at)ctl.target.copy(STORE.at);")
# a plain function so "this" is the material it compiles for (also each player's copy)
R("m.onBeforeCompile=q=>{shStd(q);q.uniforms.uZen=U.uZen;q.uniforms.uNight=U.uNight;",
  "m.onBeforeCompile=function(q){Object.assign(q.uniforms,FIT.u(this));q.fragmentShader=FIT.glsl(q.fragmentShader);shStd(q);q.uniforms.uZen=U.uZen;q.uniforms.uNight=U.uNight;")
# ---- other players (blender/real_net.js)
R("const av={root,pv,sc,mixer,acts,mats,meshes,hand,tag:t,bub:bb,rope:r};p.av=av;","sc.userData.acts=acts;FIT.dress(mats,p.o,sc,p.w);const av={root,pv,sc,mixer,acts,mats,meshes,hand,tag:t,bub:bb,rope:r};p.av=av;")
# the creator's key (blender/real_store.js keeps it in this browser) goes first, so the room knows them before the outfit arrives
R("tx({t:'profile',s:SOCIAL.me.share?SOCIAL.me.s:{}})","{const ck=self.STORE&&STORE.key();if(ck)tx({t:'creator',key:ck})}tx({t:'profile',s:SOCIAL.me.share?SOCIAL.me.s:{},o:FIT.mine?FIT.mine():'',w:FIT.wings?FIT.wings():''})")
R("else if(m.t==='authed'&&!m.ok)","else if(m.t==='creator'&&m.ok){if(self.STORE)STORE.crown()}\n      else if(m.t==='authed'&&!m.ok)")
R("const connect=()=>{","const dress=(p,o,w)=>{if(!p)return;p.o=str(o,20);p.w=str(w,20);if(p.av)FIT.dress(p.av.mats,p.o,p.av.sc,p.w)};\n  const connect=()=>{")
R("forEach(q=>add(q.id,str(q.name,16),q.v,q.s))","forEach(q=>dress(add(q.id,str(q.name,16),q.v,q.s),q.o,q.w))")
R("else if(m.t==='join')add(m.id,str(m.name,16),m.v,m.s);","else if(m.t==='join')dress(add(m.id,str(m.name,16),m.v,m.s),m.o,m.w);")
R("else if(m.t==='profile'){const p=P.get(m.id);if(p)p.s=m.s&&typeof m.s==='object'?m.s:{}}","else if(m.t==='profile'){const p=P.get(m.id);if(p){p.s=m.s&&typeof m.s==='object'?m.s:{};dress(p,m.o,m.w)}}")
# ---- the menu button and the store itself
R('<button id="prof" type="button">Profile</button>','<button id="store" type="button">Store</button><button id="prof" type="button">Profile</button>')
R("B.classList.contains('tut')||B.classList.contains('paused')||","B.classList.contains('tut')||B.classList.contains('shop')||B.classList.contains('paused')||")
R('</body>','<script>\n'+open(ROOT+'/blender/real_store.js').read()+'</script>\n</body>')
open(P,'w').write(s)
print('patch_style ok',len(s))
