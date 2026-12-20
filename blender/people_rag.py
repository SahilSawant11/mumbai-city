# Ragdoll joints for the crowd (blender/real_rag.js): where each person's joints sit in their rest pose, found the same way
# as for the fight motions (blender/people_fight.py: where two neighbouring bones always agree). Writes blender/real_rag.json,
# which blender/patch_moves.py puts into the page.   python3 blender/people_rag.py
import json,os,sys
sys.argv=[sys.argv[0]];here=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,here)
import people_fight as F
# the joints the ragdoll uses, by the bone whose joint it is: neck, shoulders, elbows, wrists, hips, knees, ankles
JB=[5,7,8,9,26,27,28,44,45,46,48,49,50]
out=[]
for P in range(F.NB//52):
  j,_=F.skeleton_cache[P];out.append([[round(float(v),4) for v in j[b]] for b in JB])
open(os.path.join(here,'real_rag.json'),'w').write(json.dumps({'bones':JB,'joints':out}))
print('real_rag.json',len(out),'people; first:',out[0])
