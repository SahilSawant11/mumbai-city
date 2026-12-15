R("const details=[],PROPS={};","let skyCars=null,T_W=null;const details=[],PROPS={};")
R("  const LMI={};for(const k in (C.lm||{}))",J('future_row.js')+"  const LMI={};for(const k in (C.lm||{}))")
R("  // Mumbai locals: rakes run along",J('future_build.js')+"  // Mumbai locals: rakes run along")
R("models/vehicles.gltf.json?v=9","models/vehicles-future.gltf.json?v=1")
R("moveCars(dt);if(peds)","moveCars(dt);if(skyCars)skyCars(dt);if(peds)")
# glowing hover pads and light bars on vehicles
R("vec3(1.,.12,.06)*tl*(.10+.8*uNight);}","vec3(1.,.12,.06)*tl*(.35+.8*uNight)+vec3(.15,.95,.88)*(1.-vWh)*step(.85,k.g)*step(.80,k.b)*step(k.r,.72)*(.75+.4*uNight);}")
# hero: thin teal lines down the legs, across the shoulders and round the soles
R("hB+=boot*gn*.0005;\n     diffuseColor.rgb=c;}`)","hB+=boot*gn*.0005;\n     hG=max(legs2*step(abs(b.z+.005),.006)*step(.10,abs(b.x)),max(tee*step(abs(b.y-1.365-.10*abs(b.x)),.005),boot*step(abs(b.y-.028),.006)));diffuseColor.rgb=c;}`)")
R("uniform vec3 uZen;float hB,hK;","uniform vec3 uZen;float hB,hK,hG;")
R("reflectedLight.indirectDiffuse+=diffuseColor.rgb*uZen*.12+","reflectedLight.indirectDiffuse+=vec3(.10,1.35,1.2)*hG*2.2+diffuseColor.rgb*uZen*.12+")
R("vec3(1.,.82,.62)*a*a*uK","mix(vec3(.10,.85,.80),vec3(.7,1.,.95),a)*a*a*uK*1.7")
R("w=.035*(1-i/TN)","w=.06*(1-i/TN)")
R("<title>Mumbai at dusk</title>","<title>Mumbai 2090</title>")
R("Mumbai at dusk</h1><p>Roam the real streets, on foot or in the air","Mumbai 2090</h1><p>Roam a golden future city, on foot or in the air")
R("An explorable 3D model of South Mumbai at dusk","An explorable, imagined Mumbai in 2090")
R("ig.instanceCount=N;","ig.instanceCount=20;")
R("vec3(.07,.05,.09)","vec3(.05,.06,.06)");R("vec3(.05,.035,.06)","vec3(.03,.04,.045)")
# drive lamps: white wishbones
R("new THREE.CylinderGeometry(.09,.17,11.5,7).translate(0,5.75,0),new THREE.BoxGeometry(4.8,.10,.10).translate(0,11.4,0),new THREE.BoxGeometry(.9,.14,.30).translate(2.5,11.42,0),new THREE.BoxGeometry(.9,.14,.30).translate(-2.5,11.42,0)].map(g=>{const m=new THREE.InstancedMesh(g,lm(0x8c8f94),twin.length)",
"new THREE.CylinderGeometry(.11,.22,8.6,9).translate(0,4.3,0),...[1,-1].map(e=>new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(new THREE.Vector3(0,8.5,0),new THREE.Vector3(e*.35,11.7,0),new THREE.Vector3(e*2.9,11.55,0)),14,.085,6)),...[1,-1].map(e=>new THREE.CylinderGeometry(.42,.42,.07,18).translate(e*2.6,11.48,0))].map((g,gi)=>{const m=new THREE.InstancedMesh(g,gi>2?new THREE.MeshBasicMaterial({color:0xffd9a0}):lm(0xf4f1ea),twin.length)")
R("HemisphereLight(0x8d93dc,0x6a4658","HemisphereLight(0xa6c8de,0x9a8468")
R("L(18.9372,72.8231,24),L(18.9265,72.8196,36),[18.9410,72.8238],[18.9300,72.8225]]","L(18.9395,72.8203,64),L(18.9365,72.8262,80),[18.94205,72.82341],[18.9340,72.82475],0,0,1]")
# promenade: pale stone laid in long waves, with small lights set in the joints after dark. Roads: no cracks
R("  float wz=vn(vW.xz*.075+5.)*.62","""  float dots=0.;if(k>6.8&&u<.02&&abs(v)<.001){c=vec3(.255,.25,.268)*(.93+.14*vn(vW.xz*.13));pool=0.;}if(k>6.8&&u>.02&&w>5.){float y=v*w*.5,s=(y+1.25*sin(u*.21)+.35*sin(u*.47))/2.9,a=fwidth(s)*1.2+.012,f=abs(fract(s)-.5),wv=smoothstep(.25-a,.25+a,f),dd=length(vW-cameraPosition),nr=1.-smoothstep(22.,80.,dd);
    c=mix(vec3(.50,.585,.60),vec3(.79,.765,.715),mix(.62,wv,1.-smoothstep(.25,.9,a)));c*=.95+.09*vn(vW.xz*.35)+.05*(vn(vW.xz*9.)-.5)*nr;vec2 j=vec2(u,y)/vec2(1.8,.9);j.x+=.5*mod(floor(j.y),2.);c*=.97+.06*hs(floor(j));vec2 e=abs(fract(j)-.5),wj=fwidth(j);c*=1.-.22*nr*max(smoothstep(.492-wj.x,.5,e.x),smoothstep(.488-wj.y,.5,e.y));
    vec2 q=vec2(fract(u/6.)-.5,abs(abs(y)-w*.5+.9));dots=smoothstep(.13,.07,length(vec2(q.x*6.,q.y)));c=mix(c,vec3(.95,.90,.78),dots);}
  float wz=vn(vW.xz*.075+5.)*.62""")
R("c*=1.-.28*nr*smoothstep(.006,.001,abs(vn(vW.xz*.8+3.*vn(vW.xz*.5))-.5))*step(.62,vn(vW.xz*.11));","")
R("+vec3(1.,.62,.3)*pool*uNight*.45;","+vec3(1.,.62,.3)*pool*uNight*.45+vec3(1.1,.75,.36)*dots*(.15+uNight);")
R("ptsMat(52,0,.8)","ptsMat(40,0,.34)")
R("amb:0x1c2038","amb:0x1a2c40")
R("shops and some heights are made up.","the 2090 towers, transport and posters are imagined.")
