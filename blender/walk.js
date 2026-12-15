     q.vertexShader=q.vertexShader.replace('#include <common>',`#include <common>
       #ifndef USE_UV2
       attribute vec2 uv2;
       #endif
       attribute vec2 aP;varying vec3 vBp;varying vec3 vKd;varying float vSd;
       vec3 rX(vec3 p,float py,float a){float c=cos(a),s=sin(a),y=p.y-py;return vec3(p.x,py+c*y+s*p.z,c*p.z-s*y);}`)
      .replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
       float wA=abs(uv.x),wL=abs(1.-uv.y),am=max(aP.y,0.),sA=uv.x<0.?-1.:1.,sL=(1.-uv.y)<0.?-1.:1.,ph=aP.x+(aP.y==0.?0.:0.);vec3 bp=position;
       float sit=step(aP.y,-.5),swA=sin(ph)*am*sA,swL=sin(ph)*am*sL,lf=max(0.,cos(ph)*sL)*am;
       float aE=((.22+.28*max(0.,-swA))*am+sit*.62)*smoothstep(1.13,1.03,bp.y)*wA,aS=(-swA*.42+.04*am+sit*.36)*wA;
       float aK=-(lf*.95+.10*am)*smoothstep(.54,.42,bp.y)*wL*wL,aH=(swL*.44+.04*am)*wL,aF=(.25*max(0.,swL)+.30*lf)*smoothstep(.15,.06,bp.y)*wL*wL;
       float sK=-sit*1.42*smoothstep(.55,.41,bp.y)*(1.-wA),sH=sit*1.45*smoothstep(1.0,.80,bp.y)*(1.-wA);
       objectNormal=rX(objectNormal,0.,aE+aS+aK+aH+aF+sK+sH);`)
      .replace('#include <begin_vertex>',`#include <begin_vertex>
       vBp=position;vKd=vec3(uv2.x,1.-uv2.y,0.);vSd=fract(instanceMatrix[3][3]+float(gl_InstanceID)*.6180340);
       {vec3 p=transformed;p=rX(p,.10,aF);p=rX(p,.47,aK+sK);p=rX(p,1.09,aE);p=rX(p,1.36,aS);p=rX(p,.89,aH+sH);transformed=p;}
       transformed.y+=sit*.07;transformed.x+=sin(ph)*am*.012*smoothstep(.6,1.4,position.y);`)
      .replace('#include <color_vertex>',`vColor.xyz=color.xyz;
       #ifdef USE_INSTANCING_COLOR
       vColor.xyz=mix(color.xyz,instanceColor.xyz,step(.8,uv2.x));
       #endif`);
     q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vBp,vKd;varying float vSd;\n'+NOISE).replace('#include <color_fragment>',`#include <color_fragment>
       {float nr=1.-smoothstep(9.,30.,length(vWs-cameraPosition)),y=vBp.y,a=atan(vBp.x,vBp.z),pt=floor(fract(vSd*7.31)*6.99),cl=step(.8,vKd.x),sh=cl*(1.-step(.95,vKd.x)),sk=step(.3,vKd.x)*(1.-step(.7,vKd.x));vec2 g=vec2(a*.155,y);vec3 c=diffuseColor.rgb,lt=mix(c,vec3(.95,.90,.80),.55),d=c;
        if(sh>.5){if(pt<2.)d=mix(c,lt,.75*step(.86,fract(g.x/.022)));else if(pt<3.)d=mix(c,c*.6,.5*(step(.62,fract(g.x/.034))+step(.62,fract(g.y/.034))));
          float fr=step(0.,vBp.z)*step(.78,y);d*=1.-.22*fr*(1.-smoothstep(.0015,.004,abs(abs(vBp.x)-.016)));d=mix(d,vec3(.80,.78,.74),fr*step(length(vec2(vBp.x,(fract(y/.085)-.5)*.085)),.0058));}
        else if(cl>.5){if(pt<1.)d=mix(c,lt,.7*step(.30,abs(fract(g.y/.052)-.5))*step(y,1.28)*step(1.0,y));else if(pt<2.){vec2 q2=(g-vec2(0.,1.22))/vec2(.052,.032);d=mix(c,lt,step(dot(q2,q2),1.)*step(0.,vBp.z)*step(.35,fract(y*60.)));}else if(pt<3.){vec2 k=fract(vec2(g.x,y)/.038)-.5;d=mix(c,lt,.8*step(length(k),.17));}}
        c=mix(c,d,nr);
        c*=mix(vec3(1.),mix(vec3(.93,.90,.88),vec3(1.34,1.34,1.32),fract(vSd*7.3)),sk);
        float ct=1.-sk,f1=vn(vec2(vBp.x*15.+y*11.+vSd*9.,y*24.-vBp.x*9.)),wv=vn(vec2(vBp.x*260.,y*260.+vBp.z*200.));
        c*=mix(1.,(.88+.18*f1)*(.95+.10*wv),ct*nr*cl);c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,.86)*mix(.36,.86,smoothstep(.25,.95,vKd.y));
        diffuseColor.rgb=c;}`)};
