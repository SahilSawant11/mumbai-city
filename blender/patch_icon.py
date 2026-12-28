# marine-drive.html: the browser-tab icon (an orange sparkle on navy, assets/icon) and link previews for Reddit, Discord, X and chat apps.
# The preview picture comes from the marine-drive-omega address, which stays on whatever new address the game gets. Run last (blender/md.sh does).
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
A='<title>Afterglow</title>'
if s.count(A)!=1: raise SystemExit('patch_icon: expected the title once')
U='https://marine-drive-omega.vercel.app'
D='A free multiplayer game in your browser: roam South Mumbai at dusk, Marine Drive to Nariman Point. No download.'
s=s.replace(A,A+'\n<link rel="icon" href="assets/icon/icon.svg" type="image/svg+xml"><link rel="icon" href="assets/icon/icon-32.png" sizes="32x32" type="image/png">'
  '<link rel="apple-touch-icon" href="assets/icon/apple-touch-icon.png"><meta name="theme-color" content="#0f1626">\n'
  '<meta name="description" content="'+D+'"><meta property="og:type" content="website"><meta property="og:site_name" content="Afterglow">'
  '<meta property="og:title" content="Afterglow"><meta property="og:description" content="'+D+'">'
  '<meta property="og:image" content="'+U+'/assets/look/s0.jpg"><meta property="og:image:width" content="900"><meta property="og:image:height" content="562">'
  '<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="Afterglow"><meta name="twitter:description" content="'+D+'"><meta name="twitter:image" content="'+U+'/assets/look/s0.jpg">')
open(P,'w').write(s); print('patch_icon ok',len(s))
