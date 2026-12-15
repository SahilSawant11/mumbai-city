F="$(cat blender/view.js)"; J="$(tr -d '\n' < blender/road.js)"
blender/shot.sh n1 "$F vw(18.9315,72.8215,14,18.9262,72.8205,45)" 25000 | cut -c1-600
blender/shot.sh n2 "$F vw(18.9362,72.8225,110,18.9389,72.8258,10)" 25000 | cut -c1-200
blender/shot.sh n5 "$J at(18.9395,72.8240,0,0,.12,4);for(let i=0;i<30;i++)crowd(.1,true);for(let i=0;i<60;i++)moveCars(.05)" 25000 | cut -c1-200
blender/shot.sh n6 "const q=L(18.9300,72.8330,120);hero.position.copy(q);setFly(true);walk.yaw=2.9;look.yaw=2.9+Math.PI;look.pitch=.3;look.dist=6;look.last=1e9;cam.position.set(q.x,124,q.z+5);for(let i=0;i<60;i++)stepWalk(1/60);clk.getDelta=()=>1e-5" 25000 | cut -c1-200
