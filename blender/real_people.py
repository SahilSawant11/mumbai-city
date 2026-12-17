# blender -b --factory-startup -P blender/real_people.py -- <folder with Rocketbox avatars and anim/>
# 14 Microsoft Rocketbox people (MIT licence): their skeletons, 18 recorded motions, near and far versions, one picture each.
#   people.bin: motion (two texels per bone and frame: quaternion, offset/4 m), then rest position, normal+head weight, uv, bones, weights, triangles. people.json: the clip table
#   assets/real/people/people.bin + people.json, <i>.webp (body, head, hair; alpha .75 marks cloth that may be recoloured)
import bpy,sys,os,json,glob,numpy as np
A=sys.argv[sys.argv.index('--')+1:];SRC=A[0];OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets/real/people/')
P=['Male_Adult_01','Male_Adult_06','Male_Adult_08','Male_Adult_09','Male_Adult_11','Male_Adult_14','Male_Adult_15','Male_Adult_17','Female_Adult_03','Female_Adult_05','Female_Adult_06','Female_Adult_08','Female_Adult_09','Female_Adult_10']
TONE=[(150,104,74),(128,86,60),(160,114,84),(138,94,66),(118,80,57),(148,104,76),(134,92,64),(124,84,60),(164,118,88),(150,106,78),(156,112,82),(138,96,70),(158,112,84),(160,116,88)]
# name: lower body file, upper body file or None, first frame, seconds between samples, samples, kind (c: one walking cycle, t: plays with time, s: seated)
C=[('idle','st:idle_neutral_01',None,1,.8,10,'t'),('walk','xy:walk_neutral',None,0,0,16,'c'),('sit','st:sit_chair_idle_neutral_01',None,60,.8,10,'s'),('run','xy:run_neutral',None,0,0,14,'c'),('stroll','xy:walk_stroll_01',None,0,0,16,'c'),
 ('walkchat','xy:walk_neutral','st:gestic_talk_relaxed_01',90,.14,32,'c'),('walktext','xy:walk_stroll_01','st:cell_phone_textmessage',230,.1,16,'c'),('walkphone','xy:walk_neutral','cell_phone_talk_01',330,.1,16,'c'),
 ('look','st:idle_look_around_01',None,1,.18,24,'t'),('talk','st:gestic_talk_neutral_01',None,60,.18,36,'t'),('talk2','st:gestic_talk_relaxed_01',None,60,.18,36,'t'),('listen','st:gestic_listen_accept_01',None,1,.12,18,'t'),('laugh','st:gestic_laugh_low',None,60,.16,20,'t'),
 ('text','st:cell_phone_textmessage',None,230,.4,10,'t'),('phone','cell_phone_talk_01',None,330,.3,18,'t'),('wave','st:wave_01',None,14,.12,16,'t'),('sitlook','st:sit_chair_idle_look_around',None,1,.3,22,'s'),('sittalk','st:sit_chair_gestic_shrug_01',None,1,.1,16,'s')]
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055)
def img(f,n):
    i=bpy.data.images.load(f);i.colorspace_settings.name='Non-Color';i.scale(n,n);a=np.empty(n*n*4,'f4');i.pixels.foreach_get(a);bpy.data.images.remove(i);return a.reshape(n,n,4)
def hsv(c):
    mx=c.max(-1);mn=c.min(-1);d=mx-mn+1e-6;r,g,b=c[...,0],c[...,1],c[...,2];h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60;return h,d/(mx+1e-6),mx
def picture(i,name):
    D=f'{SRC}/{name}/';g=lambda k:(glob.glob(D+f'*_{k}_color.tga') or [None])[0];B,H=img(g('body'),768),img(g('head'),384);O=img(g('opacity'),384) if g('opacity') else None
    h,s,v=hsv(H[...,:3]);face=H[130:260,130:254,:3].reshape(-1,3);hf,sf,vf=hsv(face);ok=(hf<40)&(sf>.12)&(vf>.35);ref=np.median(face[ok],0) if ok.sum()>50 else np.array([.8,.6,.5]);k=np.minimum(lin(np.array(TONE[i])/255)/lin(ref),1.);print('  skin',name,(ref*255).round(),'gain',k.round(2))
    for T,head in((H,True),(B,False)):
        h,s,v=hsv(T[...,:3]);c=T[...,:3];win=lambda x,a,b,w:np.clip((x-a)/w,0,1)*np.clip((b-x)/w,0,1)
        # skin: orange-brown hue, medium saturation. Hands and bare arms get their own gain so every part ends at the same tone
        m=win(h,6,36,5)*win(s,.20,.72,.06)*np.clip((v-.25)/.12,0,1)
        if not head:
            if name in('Female_Adult_05','Female_Adult_06','Female_Adult_10','Male_Adult_15'):keep=np.zeros_like(m);keep[560:,:230]=1;keep[560:,540:]=1;keep[:200,:170]=name[0]=='M';keep[:200,600:]=name[0]=='M';m=m*keep
            t=m>.7;k2=np.minimum(lin(np.array(TONE[i])/255)/lin(np.median(c[t],0)),1.) if t.sum()>400 else k
        else:k2=k
        n=c*(1-m[...,None])+srgb(np.clip(lin(c)*k2,0,1))*m[...,None]
        if head:
            hair=(1-m)*(h<60)*(s>.18);n=n*(1-hair[...,None]*.62)
        T[...,:3]=n;T[...,3]=1
        if not head:T[...,3]=np.where(m<.15,.75,1.)
    at=np.zeros((768,1152,4),'f4');at[:,:768]=B;at[384:,768:]=H
    if O is not None:
        hh=O[...,:3]@np.array([.3,.6,.1]);dk=np.clip(.17/max(float(np.median(hh[O[...,3]>.5])) if (O[...,3]>.5).any() else .3,.05),.2,1.);O[...,:3]*=dk*np.array([1.06,.98,.92]);O[...,3]=np.where(O[...,3]>.35,1.,O[...,3]);at[:384,768:]=O
    im=bpy.data.images.new('a%d'%i,1152,768,alpha=True);im.colorspace_settings.name='Non-Color';im.alpha_mode='CHANNEL_PACKED';im.pixels.foreach_set(at.astype('f4').ravel());im.update();im.filepath_raw=OUT+f'{i}.webp';im.file_format='WEBP';im.save(quality=86)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
# ---- every source motion as world rotations per bone, and the pelvis position
SRCP={}
def source(x,key):
    if (x,key) in SRCP:return SRCP[x,key]
    d,n=key.split(':') if ':' in key else (None,key);f=[q for q in(f'{SRC}/anim2/{e}__{x}_{n}.fbx' for e in([d] if d else['st','xy'])) if os.path.exists(q)][0]
    oo=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=f);new=[o for o in bpy.data.objects if o not in oo];arm=next(o for o in new if o.type=='ARMATURE');r=arm.animation_data.action.frame_range;R=[];L=[];nb=[b.name for b in arm.pose.bones]
    for t in range(int(r[0]),int(r[1])+1):
        S.frame_set(t);W=np.array([arm.matrix_world@b.matrix for b in arm.pose.bones],'f8');q=W[:,:3,:3];R.append(q/np.linalg.norm(q,axis=1,keepdims=True));L.append(W[nb.index('Bip01 Pelvis'),:3,3])
    for o in new:bpy.data.objects.remove(o)
    SRCP[x,key]=(nb,np.array(R),np.array(L));return SRCP[x,key]
def at(A,t):
    i=int(np.floor(t));f=t-i;j=min(i+1,len(A)-1);m=A[i]*(1-f)+A[j]*f
    if m.ndim==3:u,_,v=np.linalg.svd(m);m=u@v
    return m
def quat(M):
    m=M[:,:3,:3];K=np.empty((len(m),4,4));a,b,c=m[:,0,0],m[:,1,1],m[:,2,2]
    K[:,0,0]=a-b-c;K[:,1,1]=b-a-c;K[:,2,2]=c-a-b;K[:,3,3]=a+b+c;K[:,0,1]=K[:,1,0]=m[:,1,0]+m[:,0,1];K[:,0,2]=K[:,2,0]=m[:,2,0]+m[:,0,2];K[:,1,2]=K[:,2,1]=m[:,2,1]+m[:,1,2];K[:,0,3]=K[:,3,0]=m[:,2,1]-m[:,1,2];K[:,1,3]=K[:,3,1]=m[:,0,2]-m[:,2,0];K[:,2,3]=K[:,3,2]=m[:,1,0]-m[:,0,1]
    return np.linalg.eigh(K)[1][:,:,-1]
SW=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]],'f8')   # blender to game axes
def tr(x,y,z):m=np.eye(4);m[:3,3]=(x,y,z);return m
ANIM,RP,RN,UV,BI,BW,IX,META,HEADS,STR=[],[],[],[],[],[],[],[],[],[];base=0;bbase=0
for i,name in enumerate(P):
    if '--nopic' not in A:picture(i,name)
    oo=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=f'{SRC}/{name}/{name}.fbx');new=[o for o in bpy.data.objects if o not in oo];arm=next(o for o in new if o.type=='ARMATURE');o0=max((o for o in new if o.type=='MESH'),key=lambda o:len(o.data.vertices));x='m' if name[0]=='M' else 'f';bpy.context.view_layer.update()
    AB=arm.data.bones;names=[b.name for b in AB];par=[names.index(b.parent.name) if b.parent else -1 for b in AB];RW=np.array([arm.matrix_world@b.matrix_local for b in AB],'f8');RW[:,:3,:3]/=np.linalg.norm(RW[:,:3,:3],axis=1,keepdims=True);RI=np.linalg.inv(RW)
    def up(b,k):
        while b is not None:
            if b.name==k:return True
            b=b.parent
        return False
    upper=[up(b,'Bip01 Spine1') for b in AB];used=sorted({g.group for v in o0.data.vertices for g in v.groups if g.weight>.001});gn={g.index:g.name for g in o0.vertex_groups}
    remap={g:(names.index('Bip01 Head') if up(AB[gn[g]],'Bip01 Head') else names.index(gn[g])) for g in used if gn[g] in names};keep=sorted(set(remap.values())|{names.index('Bip01 Head'),names.index('Bip01 R Hand')});slot={b:k for k,b in enumerate(keep)}
    def fk(lo,hi,tl,th,off):
        nb,R,L=source(x,lo);Rl=at(R,tl);loc=at(L,tl)-off;ids={n:k for k,n in enumerate(nb)}
        if hi:nh,R2,_=source(x,hi);Rh=at(R2,th);ih={n:k for k,n in enumerate(nh)}
        W=np.empty((len(names),4,4))
        for b,n in enumerate(names):
            p=par[b];w=W[p]@RI[p]@RW[b] if p>=0 else RW[b].copy()
            if hi and upper[b] and n in ih:w[:3,:3]=Rh[ih[n]]
            elif n in ids:w[:3,:3]=Rl[ids[n]]
            if n=='Bip01 Pelvis':w[:3,3]=loc
            W[b]=w
        return W@RI
    LODS=[]
    for lod,tri in(('',6000),('Far',1100)):
        o=o0.copy();o.data=o0.data.copy();S.collection.objects.link(o);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;n=sum(len(p.vertices)-2 for p in o.data.polygons)
        if o.data.shape_keys:o.shape_key_clear()
        if n>tri:d=o.modifiers.new('d','DECIMATE');d.ratio=tri/n;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
        me=o.data;me.calc_loop_triangles();nl=len(me.loops);lv=np.empty(nl,'i4');me.loops.foreach_get('vertex_index',lv);uv=np.empty(nl*2,'f4');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2).copy();mi=np.empty(nl,'i4')
        for p in me.polygons:mi[p.loop_start:p.loop_start+p.loop_total]=p.material_index
        nm=[m.name for m in me.materials];kind=np.array([0 if'body'in q else 1 if'head'in q else 2 for q in nm])[mi];uv=np.clip(uv,.002,.998);R={0:(0,0,2/3,1),1:(2/3,.5,1/3,.5),2:(2/3,0,1/3,.5)}
        for q,(a,b,w,h) in R.items():t=kind==q;uv[t]=uv[t]*(w,h)+(a,b)
        key=np.round(np.column_stack([lv,uv*4096])).astype('i8');_,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();V0=lv[fi];tr3=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('loops',tr3);ix=inv[tr3]
        c=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',c);nn=np.empty(len(me.vertices)*3,'f4');me.vertex_normals.foreach_get('vector',nn);M=np.array(o.matrix_world,'f8');c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3];nn=nn.reshape(-1,3)@np.linalg.inv(M[:3,:3]);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
        bi=np.zeros((len(c),4),'i4');bw=np.zeros((len(c),4));K=4 if not lod else 2
        for v in me.vertices:
            d={}
            for g in v.groups:
                if g.group in remap and g.weight>.001:k=slot[remap[g.group]];d[k]=d.get(k,0)+g.weight
            q=sorted(d.items(),key=lambda t:-t[1])[:K] or [(slot[names.index('Bip01 Pelvis')],1)];t=sum(w for _,w in q)
            for j,(k,w) in enumerate(q):bi[v.index,j]=k;bw[v.index,j]=w/t
        hd=sum(bw[:,j]*(bi[:,j]==slot[names.index('Bip01 Head')]) for j in range(4))+.45*sum(bw[:,j]*(bi[:,j]==slot.get(names.index('Bip01 Neck'),-9)) for j in range(4))
        LODS.append([lod,c[V0],nn[V0],uv[fi],bi[V0],bw[V0],hd[V0],ix]);bpy.data.objects.remove(o)
    skin=lambda X,fr,b,w:np.einsum('vj,vjab,vb->va',w,fr[b],np.column_stack([X,np.ones(len(X))]))[:,:3]
    FR=[];st=[]
    for cn,lo,hi,t0,dt,n,k in C:
        nb,R,L=source(x,lo);T=len(R)-1
        if k=='c':
            dr=L[-1]-L[0];st.append(round(float(np.hypot(dr[0],dr[1])),3));cyc=16 if n==32 else n;tl=[T*((j/cyc)%1) for j in range(n)]
            if hi:H=len(source(x,hi)[1])-1;a=[min(H,t0+30*dt*(n/2-abs(j-n/2))) for j in range(n)]
            g=[fk(lo,hi,tl[j],a[j] if hi else 0,L[0]*(1,1,0)+dr*(1,1,0)*tl[j]/T) for j in range(n)]
        else:st.append(0);g=[fk(lo,None,min(T,t0+30*dt*j),0,L[0]*(1,1,0)) for j in range(n)]
        g=np.array(g)[:,keep];_,X,_,_,b,w,_,_=LODS[1];z=[skin(X,f,b,w)[:,2].min() for f in(g if k=='c' else g[:1])]
        low=min(z) if k!='s' else float(L[0][2])-.93
        FR+=[SW@tr(0,0,-low)@f@np.linalg.inv(SW) for f in g]
        if cn=='text':phone=g[n//2]
    FR=np.array(FR);nf,nb=FR.shape[:2];q=quat(FR.reshape(-1,4,4)).reshape(nf,nb,4)
    for f in range(1,nf):q[f]*=np.where((q[f]*q[f-1]).sum(-1,keepdims=True)<0,-1,1)
    t=FR[:,:,:3,3]/4;assert np.abs(t).max()<1,np.abs(t).max();ANIM.append(np.stack([q,np.concatenate([t,np.zeros((nf,nb,1))],-1)],2))
    # a phone for the right hand, placed from the texting pose and tied to that hand
    J=lambda n:(phone[slot[names.index(n)]] if names.index(n) in slot else phone[slot[names.index('Bip01 R Hand')]])@np.append(RW[names.index(n),:3,3],1)
    hand=J('Bip01 R Hand')[:3];fing=(J('Bip01 R Finger2')[:3]+J('Bip01 R Finger1')[:3])/2;th=J('Bip01 R Finger02')[:3];hp=(phone[slot[names.index('Bip01 Head')]]@np.append(RW[names.index('Bip01 Head'),:3,3],1))[:3]
    c0=fing*.45+th*.55;N=hp-c0;N/=np.linalg.norm(N);U=fing-hand;U-=N*(U@N);U/=np.linalg.norm(U);Rr=np.cross(U,N);c0=c0+U*.02;PV=[];PNn=[];PU=[];PI=[]
    for ax,(a,b,n_,da,db,dn) in enumerate([(Rr,U,N,.036,.075,.005),(Rr,-U,-N,.036,.075,.005),(U,N,Rr,.075,.005,.036),(U,-N,-Rr,.075,.005,.036),(N,Rr,U,.005,.036,.075),(N,-Rr,-U,.005,.036,.075)]):
        e=len(PV);PV+=[c0+n_*dn+a*da*u+b*db*v for u,v in((-1,-1),(1,-1),(1,1),(-1,1))];PNn+=[n_]*4;PU+=[(1.,1. if ax==0 else 0.)]*4;PI+=[e,e+1,e+2,e,e+2,e+3]
    inv=np.linalg.inv(phone[slot[names.index('Bip01 R Hand')]]);PV=np.column_stack([PV,np.ones(24)])@inv.T;PNn=np.array(PNn)@inv[:3,:3].T;hs=slot[names.index('Bip01 R Hand')]
    L0=LODS[0];L0[7]=np.concatenate([L0[7],np.array(PI)+len(L0[1])]);L0[1]=np.concatenate([L0[1],PV[:,:3]]);L0[2]=np.concatenate([L0[2],PNn]);L0[3]=np.concatenate([L0[3],np.array(PU)]);L0[4]=np.concatenate([L0[4],np.tile([hs,0,0,0],(24,1))]);L0[5]=np.concatenate([L0[5],np.tile([1.,0,0,0],(24,1))]);L0[6]=np.concatenate([L0[6],np.zeros(24)])
    hj=RW[names.index('Bip01 Neck'),:3,3];HEADS.append([round(float(v),4) for v in(SW[:3,:3]@hj)]+[bbase+slot[names.index('Bip01 Neck')] if names.index('Bip01 Neck') in slot else bbase+slot[names.index('Bip01 Head')]]);STR.append(st)
    for lod,X,nn,uv,bi,bw,hd,ix in LODS:
        nv=len(X);RP.append(X@SW[:3,:3].T);m=nn@SW[:3,:3].T;m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-9;RN.append(np.column_stack([m,hd]));UV.append(uv);BI.append(bi+bbase);w=np.floor(bw*255+.5);w[:,0]+=255-w.sum(1);BW.append(w);IX.append(ix.astype('u2'));META.append(dict(n=f'P{i}{lod}',l=i,base=base,nv=nv,ni=len(ix)));base+=nv
    print('PERSON',name,'bones',nb,'frames',nf,'verts',[len(l[1]) for l in LODS],'strides',st,'rest',RP[-2].min(0).round(2),RP[-2].max(0).round(2));bbase+=nb
    for q in new:bpy.data.objects.remove(q)
an=np.concatenate(ANIM,1);nf,NB=an.shape[:2];vat=np.round(np.clip(an,-1,1)*32767).astype('i2').reshape(-1,4);W=2048;rows=-(-len(vat)//W);full=np.zeros((rows*W,4),'i2');full[:len(vat)]=vat
cat=lambda A,k,t:np.round(np.clip(np.concatenate(A)*k,-32767 if t=='i2' else -127 if t=='i1' else 0,65535)).astype(t).tobytes()
b=full.tobytes()+cat(RP,32767/4,'i2')+cat(UV,65535,'u2')+np.concatenate(BI).astype('u2').tobytes()+cat(RN,127,'i1')+np.concatenate(BW).astype('u1').tobytes()+np.concatenate(IX).tobytes()
cl={};f=0
for(cn,_,_,_,dt,n,k)in C:cl[cn]=[f,n,0 if k=='c' else round(1/dt,3)];f+=n
open(OUT+'people.bin','wb').write(b);json.dump(dict(w=W,h=rows,nv=base,nb=NB,clips=cl,stride=STR,neck=HEADS,parts=META),open(OUT+'people.json','w'));print('TOTAL',len(b)/1e6,'MB frames',nf,'bones',NB)
