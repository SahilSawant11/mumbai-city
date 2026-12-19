# marine-drive.html: proximity voice (blender/real_voice.js). Run last (blender/md.sh does).
# - A Voice button joins the badge row (Players, Chat); V toggles it on a keyboard. Off until you turn it on.
# - Peer-to-peer WebRTC audio with the nearest players who have Voice on, placed in 3D with Web Audio: quieter with
#   distance, silent at 40 m. Blocked players are never linked, muted ones are silenced.
# - The room server passes the setup messages (rtc) and who has Voice on (voice): server/worker.js, so it needs a redeploy.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_voice: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# the voice code, after the badge and moves and before the multiplayer code that feeds it
R("// ---- multiplayer (blender/real_net.js",open(ROOT+'/blender/real_voice.js').read()+"// ---- multiplayer (blender/real_net.js")
# room messages: who has Voice on when you join, voice on/off and link setup, a player leaving, the room going away
R("intro();SOCIAL.connected()","intro();SOCIAL.connected();VOICE.hi(m.peers)")
R("else if(m.t==='chat'&&typeof m.text==='string')","else if(m.t==='rtc'||m.t==='voice')VOICE.msg(m);\n      else if(m.t==='chat'&&typeof m.text==='string')")
R("else if(m.t==='leave'){drop(m.id);SOCIAL.left(m.id)}","else if(m.t==='leave'){drop(m.id);SOCIAL.left(m.id);VOICE.left(m.id)}")
R("w.onclose=()=>{if(ws!==w)return;ws=null;me=0;clear();","w.onclose=()=>{if(ws!==w)return;ws=null;me=0;clear();VOICE.reset();")
R("if(document.hidden&&ws){const w=ws;ws=null;me=0;clear();","if(document.hidden&&ws){const w=ws;ws=null;me=0;clear();VOICE.reset();")
# a talking player's tag goes green
R("MOVES.them(a,c,dt);","MOVES.them(a,c,dt);VOICE.tint(p.id,a.tag);")
# keys list
if s.count("['H','Hug'],")==1: s=s.replace("['H','Hug'],","['H','Hug'],['V','Voice'],")
open(P,'w').write(s); print('patch_voice ok',len(s))
