# Marine Lines, kept real. Reuses the dense block builder with Mumbai heights, paint and roofs. Writes marine-lines.html
R0='/Users/sahil/mumbai-city/';src=open(R0+'blender/patch_block.py').read()
row=open(R0+'blender/block_row.js').read();bld=open(R0+'blender/block_build.js').read()
def sub(t,a,b,c=1):
    assert t.count(a)==c,(t.count(a),a[:90]);return t.replace(a,b)
# area: everything inland of the Western line, Princess Street down to Dhobi Talao
E="(z=>{const A=[[1900,-60],[2150,60],[2400,262],[2600,375],[2800,490],[2950,585],[3080,660],[3260,725]];for(let i=1;i<A.length;i++)if(z<A[i][0])return A[i-1][1]+(A[i][1]-A[i-1][1])*(z-A[i-1][0])/(A[i][0]-A[i-1][0]);return 725})"
row=sub(row,"BR=[440,1960,1330,2800]","BE="+E+",BR=[300,1960,1330,3230]")
row=sub(row,"dbIn=(x,z)=>x>BR[0]&&","dbIn=(x,z)=>x>BE(z)+6&&x>BR[0]&&")
row=sub(row,"   const SG=[];","   for(let z=BR[1];z<BR[3];z++)for(let x=BR[0];x<BE(z)+9;x++)dbSet(x,z,9);\n   const SG=[];")
# heights: four to six floors nearly everywhere, the odd newer block, a rare tower on a big plot
i=row.index("if(A>125&&A<1500");j=row.index("},\n    tiers=",i)
row=row[:i]+"if(A>260&&A<1500&&r<.012+Math.max(0,c-.6)*.05)return 17+(rr()*12|0);if(A>110&&r<.05+c*.10)return 7+rr()*4|0;return 3+rr()*3.4|0"+row[j:]
i=row.index("tiers=F=>");j=row.index(";\n",i);row=row[:i]+"tiers=F=>[[1,F]]"+row[j:]
# paint: limewash creams, ochres and weathered pastels
i=bld.index("const TINT=[")+len("const TINT=[");j=bld.index("]",i)
bld=bld[:i]+"0xf2e6cc,0xead9b4,0xf0e4d2,0xe6cfa0,0xdcc9a8,0xf3ead8,0xe9d3bd,0xd9b98c,0xc9d3c0,0xbfd0cf,0xe3c3b0,0xd8cdb8,0xe8c98e,0xc99a78"+bld[j:]
bld=sub(bld,"const crown=F>=26&&q.length===8?k%4:9;","const crown=9;")
bld=sub(bld,"rk=pk([0,0,1,1,7,7,0,4])","rk=F<=5?pk([2,2,2,4,0,1,3]):pk([0,0,1,7,4])")
i=bld.index("   // skybridges between roofs");j=bld.index("   // lanes: worn paving");bld=bld[:i]+bld[j:]
bld=sub(bld,"if(rr()<.5){for(const e of[-1,1])box(b.x+bx*w*.5*e","if(false){for(const e of[-1,1])box(b.x+bx*w*.5*e")
bld=sub(bld,"if(F>8&&bl>6&&rr()<.4)","if(F>8&&bl>6&&rr()<.06)")
bld=sub(bld,".29+.36*uNight",".13+.45*uNight")
# pale walls need a gentler sun than the old red and blue ones
bld=sub(bld,"warm=vec3(1.85,.94,.42)","warm=vec3(1.22,.76,.43)")
src=src.replace("J('block_row.js')","ROW").replace("J('block_build.js')","BLD").replace("R0+'block.html'","R0+'marine-lines.html'")
src=sub(src,"if(cx>440&&cx<1330&&cz>1960&&cz<2800||","if(cx>"+E+"(cz)+6&&cx>300&&cx<1330&&cz>1960&&cz<3230||")
src=sub(src,"['Girgaon','गिरगाव',L(18.9506,72.8302,120),L(18.9484,72.8262,62),[SPA,SPO],[SFA,SFO]","['Marine Lines','मरीन लाईन्स',L(18.9412,72.8205,70),L(18.9455,72.8262,15),[18.9436,72.8228],[18.9452,72.8250]")
exec(src,{'ROW':row,'BLD':bld,'__name__':'x'})
