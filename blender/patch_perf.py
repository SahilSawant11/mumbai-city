p='index.html';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:100]);s=s.replace(a,b)
R("new THREE.CylinderGeometry(.18,.28,1,6).translate(0,.5,0)","new THREE.CylinderGeometry(.18,.28,1,4,1,true).translate(0,.5,0)")
R("canM=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1,1)","canM=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1,0)")
R("[trunkM,canM].forEach(m=>{m.frustumCulled=false;","[trunkM,canM].forEach(m=>{m.frustumCulled=false;m.userData.noCast=true;")
R("new THREE.CylinderGeometry(.78,.78,1.45,8).translate","new THREE.CylinderGeometry(.78,.78,1.45,6).translate")
R("[fm,tm].forEach(m=>{m.frustumCulled=false;","[fm,tm].forEach(m=>{m.frustumCulled=false;m.userData.noCast=true;")
# streamed items live in 80 m buckets, so only the neighbourhood is scanned
R("near.push({m,items,R2:Rr*Rr,","const gr=new Map();items.forEach(t=>{const k=Math.floor(t.x/80)*4096+Math.floor(t.z/80);let A=gr.get(k);if(!A)gr.set(k,A=[]);A.push(t)});near.push({m,items,gr,R:Rr,R2:Rr*Rr,")
R("if(S.hi?c.y<S.hi+60:!hi)for(const t of S.items){","if(S.hi?c.y<S.hi+60:!hi)for(let gx=Math.floor((nx0-S.R)/80);gx<=Math.floor((nx0+S.R)/80);gx++)for(let gz=Math.floor((nz0-S.R)/80);gz<=Math.floor((nz0+S.R)/80);gz++)for(const t of S.gr.get(gx*4096+gz)||[]){")
open(p,'w').write(s)
