# Fetches the CC0 Poly Haven assets used by marine-real.html. python3 blender/real_fetch.py <folder for raw models>
import json,os,subprocess,sys,concurrent.futures as cf
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=ROOT+'/assets/real'; RAW=sys.argv[1]
TEX=dict(asphalt_02='road',asphalt_04='road2',rectangular_paving='prom',concrete_pavers_02='foot',painted_plaster_wall='plaster',grey_plaster_02='stain',dirty_concrete='conc',palm_tree_bark='palm',grass_ground='grass')
MODELS=['jacaranda_tree','tree_small_02','island_tree_02','covered_car']; SKY='qwantani_late_afternoon_puresky'
def get(u,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True); subprocess.run(['curl','-sSf','--retry','3','-A','asset-fetch/1.0','-o',p,u],check=True)
def files(a): return json.loads(subprocess.run(['curl','-sSf','-A','asset-fetch/1.0','https://api.polyhaven.com/files/'+a],capture_output=True,text=True,check=True).stdout)
jobs=[]
for a,n in TEX.items():
    f=files(a); r='2k' if n in('road','prom','plaster','conc','stain') else '1k'
    print(a,[k for k in f if k not in('blend','gltf','mtlx')])
    for k,s in(('Diffuse','d'),('nor_gl','n'),('Rough','r')): jobs.append((f[k][r if s!='r' else '1k']['jpg']['url'],f'{OUT}/{n}_{s}.jpg'))
f=files(SKY); jobs.append((f['hdri']['2k']['hdr']['url'],OUT+'/sky.hdr')); jobs.append((f['hdri']['4k']['hdr']['url'],RAW+'/sky4k.hdr'))
for m in MODELS:
    g=files(m)['gltf']['1k']['gltf']; jobs.append((g['url'],f'{RAW}/{m}/{m}.gltf')); jobs+=[(v['url'],f'{RAW}/{m}/{k}') for k,v in g['include'].items()]
list(cf.ThreadPoolExecutor(8).map(lambda j:get(*j),jobs))
