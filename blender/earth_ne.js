// Cuts Natural Earth 1:10m land (npm world-atlas land-10m.json) to the land around Mumbai for blender/earth_tex.py
// usage: node ne.js <land-10m.json> <topojson-client.js> <out.json> latMin latMax lonMin lonMax
const [,,src,lib,out,a,b,c,d]=process.argv;const fs=require('fs');const tc=require(lib);
const t=JSON.parse(fs.readFileSync(src,'utf8'));const g=tc.feature(t,t.objects.land);
const B=[+a,+b,+c,+d],polys=[];
for(const f of g.features){const G=f.geometry;const P=G.type==='Polygon'?[G.coordinates]:G.coordinates;
  for(const p of P){const r=p[0];let hit=false;for(const[x,y]of r)if(y>B[0]-1&&y<B[1]+1&&x>B[2]-1&&x<B[3]+1){hit=true;break}if(hit)polys.push(p)}}
fs.writeFileSync(out,JSON.stringify(polys));console.log(polys.length,'polygons')
