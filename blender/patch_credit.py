# marine-drive.html: a quiet "made by @lauvcraft" link (Instagram, new tab) on the title screen and the pause menu, and a
# player-facing time of day button on the pause menu: Time: Moving (the default fast day everyone in a room shares) ->
# Dawn -> Day -> Dusk -> Night -> Moving. A picked time stops the clock at that hour, so it only changes your own sky.
# It drives the same clock as the admin slider (patch_day.py), so the sun, lamps, windows and night shadows follow, and it
# is remembered in localStorage (mdTime). Runs last in md.sh.
import os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_credit: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
IG='https://www.instagram.com/lauvcraft/'
R('<button id="gfx" type="button">','<button id="tday" type="button">Time: Moving</button><button id="gfx" type="button">')
R('<p id="fstip">','<p id="mby"><a href="%s" target="_blank" rel="noopener">made by @lauvcraft</a></p><p id="fstip">'%IG)
R("$('#tspd').value=TM.m;$('#tspd').addEventListener",
"""{const TD=[['Dawn',7.3],['Day',12.5],['Dusk',17.9],['Night',21.5]],tb=$('#tday'),
  nm=()=>{if(TM.m!=='s')return'Moving';let b=TD[0];for(const d of TD)if(Math.abs(d[1]-TM.h)<Math.abs(b[1]-TM.h))b=d;return b[0]},lab=()=>{tb.textContent='Time: '+nm()};
 lab();tb.addEventListener('click',()=>{const i=TM.m==='s'?TD.findIndex(d=>d[0]===nm()):-1;
  if(i===TD.length-1){TM.m='f';TM.off=0}else{TM.m='s';TM.h=TD[i+1][1]}$('#tspd').value=TM.m;tSave();dayTick(true);lab()});
 $('#tspd').addEventListener('change',lab);['#tod','#tod2'].forEach(q=>$(q).addEventListener('input',lab))}
$('#tspd').value=TM.m;$('#tspd').addEventListener""")
CSS="""<style>
#mby{margin:14px 0 0!important}#mby a,#lk-by a{color:rgba(243,236,224,.6);font:800 13px/1.3 var(--ft,Nunito,sans-serif);text-decoration:none;letter-spacing:.02em}
#mby a:hover,#mby a:focus-visible,#lk-by a:hover,#lk-by a:focus-visible{color:#ff8c2b;text-decoration:underline}
#lk-by{display:none;position:fixed;z-index:2;right:max(48px,env(safe-area-inset-right));top:calc(max(44px,env(safe-area-inset-top)) + 64px);margin:0;text-align:right}
body:not(.walking):not(.lk-loading) #lk-by{display:block}
@media (max-width:700px){#lk-by{right:24px}}
</style>
"""
R("</head>",CSS+"</head>")
R("</body>",'<p id="lk-by"><a href="%s" target="_blank" rel="noopener">made by @lauvcraft</a></p>\n</body>'%IG)
open(P,'w').write(s)
print('patch_credit ok',len(s))
