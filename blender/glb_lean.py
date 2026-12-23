# Smaller downloads with no change to the page's loaders. Two jobs, plain Python:
#   python3 blender/glb_lean.py split          assets/real/cars/cars.glb -> base.glb (traffic bodies, wheels, eye points), <car>.glb (detailed body
#                                              and steering wheel, fetched when you get in) and cockpit.glb. Run after cars_build.py.
#   python3 blender/glb_lean.py round f.glb..  rewrite in place with float noise rounded off (positions 0.25 mm, normals 1/512, uv 1/8192),
#                                              so gzip packs them far better. md_dist.sh does this on its own copies.
import sys,os,json,struct,array
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SZ={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16};STEP={'POSITION':4096.,'NORMAL':512.,'TEXCOORD_0':8192.}
def read(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),bytearray(b[28+n:])
def write(f,j,b):
    while len(b)%4:b.append(0)
    j['buffers']=[{'byteLength':len(b)}];t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
    open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(t)+len(b))+struct.pack('<II',len(t),0x4E4F534A)+t+struct.pack('<II',len(b),0x004E4942)+bytes(b))
def lean(j,b):
    done=set()
    for m in j['meshes']:
        for p in m['primitives']:
            for k,i in p['attributes'].items():
                a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
                if k not in STEP or a['componentType']!=5126 or i in done or v.get('byteStride'):continue
                done.add(i);o=v.get('byteOffset',0)+a.get('byteOffset',0);e=o+a['count']*SZ[a['type']]*4;q=STEP[k];x=array.array('f',bytes(b[o:e]))
                b[o:e]=array.array('f',[round(c*q)/q for c in x]).tobytes()
                if 'min' in a:
                    n=SZ[a['type']];y=array.array('f',bytes(b[o:e]));a['min']=[min(y[c::n]) for c in range(n)];a['max']=[max(y[c::n]) for c in range(n)]
def pick(j,b,keep):
    N=[n for n in j['nodes'] if keep(n.get('name',''))];o={'asset':j['asset'],'scene':0,'scenes':[{'nodes':list(range(len(N)))}],'nodes':[],'meshes':[],'accessors':[],'bufferViews':[]};B=bytearray();mm={};am={}
    def acc(i):
        if i in am:return am[i]
        a=dict(j['accessors'][i]);v=dict(j['bufferViews'][a['bufferView']]);s=v.get('byteOffset',0);d=b[s:s+v['byteLength']]
        while len(B)%4:B.append(0)
        v['byteOffset']=len(B);v['buffer']=0;B.extend(d);o['bufferViews'].append(v);a['bufferView']=len(o['bufferViews'])-1;o['accessors'].append(a);am[i]=len(o['accessors'])-1;return am[i]
    for n in N:
        n=dict(n);assert 'children' not in n
        if 'mesh' in n:
            if n['mesh'] not in mm:
                m=j['meshes'][n['mesh']];P=[]
                for p in m['primitives']:
                    q={'attributes':{k:acc(i) for k,i in p['attributes'].items()}}
                    if 'indices' in p:q['indices']=acc(p['indices'])
                    P.append(q)
                o['meshes'].append({'name':m.get('name',''),'primitives':P});mm[n['mesh']]=len(o['meshes'])-1
            n['mesh']=mm[n['mesh']]
        o['nodes'].append(n)
    return o,B
if __name__=='__main__':
    if sys.argv[1]=='split':
        D=ROOT+'/assets/real/cars/';j,b=read(D+'cars.glb');K=['Vayu','Shahi','Sahyadri'];hi=lambda n:n=='Cockpit' or n.endswith('_hi') or n.endswith('_steer')
        for f,k in [('base',lambda n:not hi(n)),('cockpit',lambda n:n=='Cockpit')]+[(c,lambda n,c=c:n in(c+'_hi',c+'_steer')) for c in K]:
            q,B=pick(j,b,k);lean(q,B);write(D+f+'.glb',q,B);print(f,len(B),[n['name'] for n in q['nodes']])
    else:
        for f in sys.argv[2:]:
            j,b=read(f);lean(j,b);write(f,j,b);print('lean',f,len(b))
