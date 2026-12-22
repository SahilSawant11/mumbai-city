# marine-drive.html: luxury-style cars in traffic and parked, and a car showroom in the pause menu. Run last (blender/md.sh does).
# - The cars come from Blender (blender/cars_build.py -> assets/real/cars/cars.glb: bodies with real wheel wells, lamps, wheels with
#   brakes, and a full cabin for the driver's-seat view), fetched once the city is up; until then the code-made ones are used.
# - blender/real_lux.js makes three cars in code, our own designs with made-up names and no real badges or logos:
#   Vayu GT (low sports coupe), Shahi Grand (tall luxury saloon), Sahyadri X4 (boxy 4x4). Near and far versions, about
#   8,500 and 670 triangles, drawn with the same paint-and-glass shader as the downloaded cars, from a 16-pixel palette.
# - They join the traffic as about 1 car in 16 (the everyday Mumbai cars stay), and take some of the parking spots in
#   front of the Marine Drive buildings and at Nariman Point.
# - blender/real_carshop.js: Car showroom in the pause menu. Free cars in a choice of colours are parked next to you;
#   premium ones say Coming soon. MD_CARS.mine() gives the spawned car (body plus separate wheels) to driving code.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_cars: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# the car maker, before the vehicles load
R("const vehLoad=G=>",open(ROOT+'/blender/real_lux.js').read()+"const vehLoad=G=>")
# three more traffic kinds: size boxes for the far stand-ins, counters
R("[1.82,.7,4.6,1.4,.5,1.8],[1.75,.7,4.75,1.4,.55,2.2]],VK=['Car','Taxi','Bus','Sedan','Suv','Coupe','Lux'],VM=[],VH=[],VCAP=140,VHC=36,vN=[0,0,0,0,0,0,0],vH=[0,0,0,0,0,0,0]",
  "[1.82,.7,4.6,1.4,.5,1.8],[1.75,.7,4.75,1.4,.55,2.2],[1.88,.72,4.52,1.3,.45,1.9],[1.98,1.0,5.6,1.6,.55,2.3],[1.94,1.18,4.62,1.75,.72,3.0]],VK=['Car','Taxi','Bus','Sedan','Suv','Coupe','Lux','Vayu','Shahi','Sahyadri'],VM=[],VH=[],VCAP=140,VHC=36,vN=[0,0,0,0,0,0,0,0,0,0],vH=[0,0,0,0,0,0,0,0,0,0]")
# their shapes and material, made when the downloaded cars arrive
R("const vehLoad=G=>{G.scene.children.slice().forEach(o=>{if(o.geometry)PROPS[o.name]=toDisplay(o.geometry)});",
  "const vehLoad=G=>{G.scene.children.slice().forEach(o=>{if(o.geometry)PROPS[o.name]=toDisplay(o.geometry)});LUX.keys.forEach(k=>{PROPS[k]=LUX.geo(k);PROPS[k+'Far']=LUX.geo(k,1);RVM[k]=LUX.mat(vehMat('Car'))});setTimeout(LUX.load,2500);")
# about 1 car in 16 is one of them; the rarer Coupe and Lux stay
R("ty=r<.04?2:r<.32?1:r<.56?0:r<.80?3:r<.94?4:r<.965?5:6","ty=r<.04?2:r<.32?1:r<.54?0:r<.76?3:r<.90?4:r<.925?5:r<.94?6:r<.965?7:r<.98?8:9")
# showroom colours for them
R("cars.forEach((k,i)=>{k.col=CP[rnd()*CP.length|0];",
  "const LXC=[[0xc8141e,0xf2c200,0xe9e8e4,0x15161a,0x8f9298,0xe0662a,0x2a63b8],[0x15161a,0x1b2436,0xe9e8e4,0x5a1a24,0x8f9298,0x23382c],[0x4a5a48,0x15161a,0xe9e8e4,0x8a6a42,0x7d8a94]];cars.forEach((k,i)=>{k.col=CP[rnd()*CP.length|0];if(k.ty>6){const L=LXC[k.ty-7];k.col=L[i%L.length]}")
# parked: some of the fancy spots in front of the buildings get one of the new cars
R("const PM2=carMat();['Coupe','Lux'].forEach((k,i)=>{const A=MDcar.filter(t=>t.k===k).map((t,j)=>({...t,s:1,c:[[0xb3161d,0xe8e6e1,0x101114,0xd89a1c,0x1c3f7a],[0x0f1013,0xe9e8e4,0x1b2436,0x8f9298]][i][j%(i?4:5)]}));",
  "const PM2=carMat(),PKC={Coupe:[0xb3161d,0xe8e6e1,0x101114,0xd89a1c,0x1c3f7a],Lux:[0x0f1013,0xe9e8e4,0x1b2436,0x8f9298],Vayu:[0xc8141e,0xe9e8e4,0xf2c200,0x15161a,0x2a63b8],Shahi:[0x15161a,0xe9e8e4,0x1b2436,0x5a1a24],Sahyadri:[0x15161a,0x4a5a48,0xe9e8e4,0x8a6a42]};MDcar.forEach((t,i)=>{const q=(i*7+3)%10;if(q<2)t.k='Vayu';else if(q<4)t.k='Shahi';else if(q<5)t.k='Sahyadri'});['Coupe','Lux','Vayu','Shahi','Sahyadri'].forEach((k,i)=>{const A=MDcar.filter(t=>t.k===k).map((t,j)=>({...t,s:1,c:PKC[k][j%PKC[k].length]}));")
# the showroom: parked-car boxes reachable from outside the world build, a button in the pause menu, the panel
R("world={WL,ceilAt,objTop,","world={OB,WL,ceilAt,objTop,")
R('<button id="leave">','<button id="carsBtn" type="button">Car showroom</button><button id="leave">')
R("const exitWalk=()=>{",open(ROOT+'/blender/real_carshop.js').read()+"const exitWalk=()=>{")
# with driving in the game (blender/patch_drive.py): names, top speeds and pull for the three new kinds
D1="const NAMES=['car','taxi','bus','sedan','SUV','coupe','car'],"
if s.count(D1)==1:
    R(D1,"const NAMES=['car','taxi','bus','sedan','SUV','coupe','car','sports car','saloon','4x4'],")
    R("HD=[[31,8.5],[31,8.5],[19,3.6],[37,9.5],[34,8.5],[47,12.5],[45,11.5]];","HD=[[31,8.5],[31,8.5],[19,3.6],[37,9.5],[34,8.5],[47,12.5],[45,11.5],[56,14],[44,10],[38,10]];")
# the inside view of a car (blender/real_drive.js) needs the camera's near plane right up close while you're in the driver's seat
R("{const n=walk.on&&cam.position.y<14?.4:2;","{const n=self.DRIVE&&DRIVE.pov?.06:walk.on&&cam.position.y<14?.4:2;")
open(P,'w').write(s)
print('patch_cars: ok')
