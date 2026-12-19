# marine-drive.html: with the comic look on, the menus, buttons and messages look like comic panels too. Run after patch_day.py (blender/md.sh does).
# Everything sits under body.comic (the pause menu's Comic look switch, or ?comic), so the normal look is unchanged.
# Panels get square corners, black ink borders and hard shadows with no blur; headings, the place name and the clock are yellow caption
# boxes; chat lines are speech bubbles with tails. Halftone dots are a CSS gradient on a few still panels (no pictures, no blur, no
# backdrop filter, no animation, only a small press offset on buttons). Lettering: Bangers for titles and buttons, Comic Neue Bold for
# text (both SIL Open Font License, from Google Fonts; a font file downloads only once comic text is on screen). Marathi stays in Mukta.
# Gamer tags and speech bubbles over players are redrawn on their canvases in blender/real_net.js.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_comicui: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

R('family=Mukta:wght@500;700;800&display=swap','family=Mukta:wght@500;700;800&family=Bangers&family=Comic+Neue:wght@700&display=swap')
# the edge-of-the-map message gets an id so the comic style can reach it
R("const edgeEl=document.createElement('div');","const edgeEl=document.createElement('div');edgeEl.id='edge';")
# tell the gamer tags and speech bubbles to redraw when the switch changes
R("document.body.classList.toggle('comic',on);","document.body.classList.toggle('comic',on);dispatchEvent(new Event('mdcomic'));")

CSS=r"""
body.comic{--fh:Bangers,Mukta,system-ui,sans-serif;--ft:'Comic Neue',Mukta,system-ui,sans-serif;--dots:radial-gradient(circle,rgba(23,19,31,.2) 1.1px,transparent 1.6px) 0 0/7px 7px;--hard:5px 5px 0 var(--ink);font-family:var(--ft);font-weight:700}
body.comic button,body.comic select,body.comic label,body.comic output,body.comic h1,body.comic h2,body.comic h3,body.comic #here span,body.comic #alt{font-family:var(--fh);font-weight:400;letter-spacing:.04em}
body.comic [lang=mr]{font-family:Mukta,system-ui,sans-serif;font-weight:800;letter-spacing:0}
body.comic .line button,body.comic #hud .board p,body.comic dd{font-family:var(--ft);font-weight:700;letter-spacing:0}
body.comic .board,body.comic .sheet,body.comic #menu,body.comic #ask,body.comic .nt-chat,body.comic .nt-card{border-radius:0;border:3px solid var(--ink);box-shadow:var(--hard)}
body.comic .board,body.comic #ask{background:var(--dots),var(--board)}
body.comic #hud .board{transform:rotate(-1.2deg)}
body.comic #here{transform:rotate(-1deg)}body.comic #here span{font-size:19px}
body.comic .go{border-radius:0;border:3px solid var(--ink);box-shadow:4px 4px 0 var(--ink);font-family:var(--fh);font-weight:400;font-size:25px;letter-spacing:.06em}
body.comic .go:active,body.comic #menu:active,body.comic #jump:active,body.comic #swing:active,body.comic #down:active,body.comic .nt-btn:active,body.comic .nt-bar button:active,body.comic .sheet footer button:active{transform:translate(3px,3px);box-shadow:1px 1px 0 var(--ink)}
body.comic #bar{border-top:4px solid var(--ink)}
body.comic #msg{inset:auto;left:50%;top:50%;transform:translate(-50%,-50%) rotate(-1.5deg);max-width:calc(100% - 32px);padding:12px 22px 9px;text-align:center;background:var(--dots),var(--board);color:var(--ink);border:3px solid var(--ink);box-shadow:var(--hard);font:400 24px/1.15 var(--fh);letter-spacing:.04em}
body.comic #menu{background:var(--board);padding:0 16px;font-size:21px}
body.comic #ask{font-size:21px}
body.comic #alt{text-shadow:2px 2px 0 var(--ink),-1px -1px 0 var(--ink),1px -1px 0 var(--ink),-1px 1px 0 var(--ink)}body.comic #alt b{font-weight:400;font-size:48px}
body.comic #hint{background:var(--paper);color:var(--ink);border:3px solid var(--ink);box-shadow:4px 4px 0 var(--ink);padding:10px 14px;text-shadow:none}
body.comic .lab{font-family:var(--fh);font-weight:400;font-size:17px;letter-spacing:.04em;text-shadow:2px 2px 0 var(--ink),-1px -1px 0 var(--ink),1px -1px 0 var(--ink),-1px 1px 0 var(--ink)}
body.comic #edge{background:var(--paper);color:var(--ink);border:3px solid var(--ink);box-shadow:4px 4px 0 var(--ink);padding:8px 14px 5px;font:400 22px/1.15 var(--fh)!important;letter-spacing:.04em;text-shadow:none!important}
body.comic kbd{font:400 16px/1 var(--fh);letter-spacing:.04em;border-radius:0;border:2px solid var(--ink);box-shadow:2px 2px 0 var(--ink);padding:5px 6px 3px}
body.comic .keys kbd,body.comic #ask kbd{background:var(--board);color:var(--ink);box-shadow:2px 2px 0 var(--ink)}
body.comic #pause{background:rgba(36,14,66,.55)}
@media(pointer:fine){body.comic #pause{background:radial-gradient(circle,rgba(10,4,20,.45) 1.5px,transparent 2px) 0 0/9px 9px,rgba(36,14,66,.55)}}
body.comic .sheet{padding:10px;display:grid;gap:10px}
body.comic .sheet header,body.comic .trip,body.comic .sheet footer,body.comic .keys section{border:3px solid var(--ink)}
body.comic .sheet header{background:var(--dots),var(--board)}
body.comic h2{font-size:44px;transform:rotate(-1.5deg)}body.comic h3{font-size:24px}
body.comic .keys{gap:10px;padding:0}body.comic .keys section{padding:16px 18px}
body.comic .trip{background:var(--paper)}
body.comic .sheet footer button{text-decoration:none;border:3px solid var(--ink);box-shadow:3px 3px 0 var(--ink);padding:0 14px;background:var(--paper);font-size:19px}
body.comic input[type=range]{border:2px solid var(--ink);height:14px;border-radius:0}
body.comic input[type=range]::-webkit-slider-thumb{background:var(--board);border:4px solid var(--ink)}body.comic input[type=range]::-moz-range-thumb{background:var(--board);border:4px solid var(--ink)}
body.comic select{border:3px solid var(--ink);border-radius:0;box-shadow:3px 3px 0 var(--ink);font-size:18px}
body.comic #comic{accent-color:var(--red);width:22px;height:22px}
body.comic #joy{background:radial-gradient(circle,rgba(255,255,255,.6) 1.5px,transparent 2px) 0 0/8px 8px,rgba(23,19,31,.22);border:4px solid var(--ink);box-shadow:inset 0 0 0 3px #fff}
body.comic #knob{box-shadow:3px 3px 0 var(--ink)}
body.comic #jump,body.comic #swing,body.comic #down{font-size:24px;letter-spacing:.05em;box-shadow:4px 4px 0 var(--ink)}
body.comic #swing{background:var(--dots),var(--board)}
body.comic .nt-bar button{border-radius:0;border:2px solid var(--ink);background:var(--paper);color:var(--ink);box-shadow:3px 3px 0 var(--ink);font:400 16px var(--fh);letter-spacing:.05em}
body.comic .nt-feed{gap:12px}
body.comic .nt-feed div{position:relative;border-radius:18px;border:2px solid var(--ink);background:var(--paper);color:var(--ink);font:700 15px var(--ft);padding:5px 14px}
body.comic .nt-feed div::after{content:'';position:absolute;left:20px;bottom:-8px;width:12px;height:12px;background:var(--paper);border:solid var(--ink);border-width:0 2px 2px 0;transform:rotate(45deg)}
body.comic .nt-chat,body.comic .nt-card{font-family:var(--ft);font-weight:700}
body.comic .nt-head{background:var(--dots),var(--board);font-size:22px;letter-spacing:.05em;font-family:var(--fh);font-weight:400}
body.comic .nt-top{background:var(--dots),var(--board);border-bottom-width:3px}body.comic .nt-top h3{font-size:28px;font-weight:400}
body.comic .nt-card input[type=text],body.comic .nt-form input{border-radius:0;border-width:3px;font-family:var(--ft);font-weight:700}
body.comic .nt-btn,body.comic .nt-list button{border-radius:0;border-width:3px;box-shadow:3px 3px 0 var(--ink)}
body.comic .nt-btn{font:400 17px var(--fh);letter-spacing:.05em}body.comic .nt-list button{font-family:var(--ft);font-weight:700}
"""
R('</style></head>',CSS.strip()+'\n</style></head>')
open(P,'w').write(s); print('patch_comicui ok',len(s))
