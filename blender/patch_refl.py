# marine-drive.html: steady street lamp reflections on the wet road. Runs last (blender/md.sh).
# The wet-road reflection used to start each pixel's ray at a slightly different distance (a fixed screen
# dither) and blur what it found with 8 spread-out sharp taps. A bright lamp became 8 hot dots in a spiral,
# the dither drew diagonal stripes, and both stayed put on the screen while the city moved: flicker and
# geometric patterns. Now:
# - every ray starts at the same distance, so neighbouring pixels agree and nothing crawls
# - what the ray finds is read 3 px tall and capped, so a lamp's hot pixels can't spike
# - the lamp's glow comes from the already blurred bloom picture, stretched downwards into a soft streak
# - rays that slip past a thin lamp head still pick up the glow they passed through
# - further than ~40 m the sharp part gives way to the soft glow, where pixels are too small to hold it
# Cost: 7 lookups per hit instead of 8 (phones: 4 instead of 3), plus a bloom lookup on every 2nd ray step
# (every 4th on phones) from the small bloom picture, which is cheap to read.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_refl: expected %d, found %d: %r'%(n,c,a[:110]))
    s=s.replace(a,b)
R("float t=.35*(1.+.42*fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.0671,.00584)))));for(int i=0;i<16;i++){vec4 q=uPV*vec4(P+Rr*t,1.);if(q.w<=0.)break;vec2 uv=q.xy/q.w*.5+.5;if(uv.x<0.||uv.x>1.||uv.y<0.||uv.y>1.)break;",
  "float t=.35,hit=0.,pn=0.;vec3 pg=vec3(0.);for(int i=0;i<16;i++){vec4 q=uPV*vec4(P+Rr*t,1.);if(q.w<=0.)break;vec2 uv=q.xy/q.w*.5+.5;if(uv.x<0.||uv.x>1.||uv.y<0.||uv.y>1.)break;if(mod(float(i),uLt>.5?4.:2.)<.5){pg+=texture2D(tB,uv).rgb;pn+=1.;}")
R("{vec3 sc=vec3(0.);float br=clamp(uFoc/d*.016*(1.+t*.35),1.2,12.);for(int k=0;k<8;k++){if(uLq>.5&&k>2)break;float o=sqrt((float(k)+.5)/8.),an2=float(k)*2.39996;sc+=min(texture2D(tS,uv+uPx*br*o*vec2(cos(an2)*1.5,sin(an2)*3.4)).rgb,3.);}rc=mix(sc/(uLq>.5?3.:8.),rc,smoothstep(.85,1.,uv.y));}break;}t*=1.42;}",
  "{vec2 dy=vec2(0.,uPx.y);vec3 sc=min(texture2D(tS,uv).rgb,1.6);if(uLq<.5)sc=sc*.5+(min(texture2D(tS,uv+dy*1.5).rgb,1.6)+min(texture2D(tS,uv-dy*1.5).rgb,1.6))*.25;"
  "float sl=clamp(uFoc/d*.05*(1.+t*.3),2.,24.);vec3 gw=texture2D(tB,uv).rgb*.4+(texture2D(tB,uv+dy*sl).rgb+texture2D(tB,uv-dy*sl).rgb)*.3;if(uLq<.5)gw+=texture2D(tB2,uv).rgb*.5;"
  "sc=sc*(1.-.6*smoothstep(40.,160.,d))+gw*1.5;rc=mix(sc,rc,smoothstep(.85,1.,uv.y));hit=1.;}break;}t*=1.42;}if(hit<.5&&pn>0.)rc+=pg/pn*1.2;")
open(P,'w').write(s)
print('patch_refl ok',len(s))
