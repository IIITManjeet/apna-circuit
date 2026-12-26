// Bablu and Lalach, drawn for the Apna Circuit film and reused as the app's face.
(()=>{
const W=1080,H=1080,K=document.getElementById('world'),c=K.getContext('2d');
const INK='#1c1026',TAU=Math.PI*2,sin=Math.sin,cos=Math.cos;
const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),lerp=(a,b,k)=>a+(b-a)*k,out=v=>1-(1-cl(v))**3,io=v=>{v=cl(v);return v*v*(3-2*v)};
const seg=(t,a,b)=>cl((t-a)/(b-a)),back=v=>{v=cl(v);return 1+2.7*(v-1)**3+1.7*(v-1)**2};
const rnd=n=>{const x=sin(n*127.1+11.7)*43758.5453;return x-Math.floor(x)};
const at=(x,y,s,r,f)=>{c.save();c.translate(x,y);c.rotate(r||0);Array.isArray(s)?c.scale(s[0],s[1]):c.scale(s,s);f();c.restore()};
const sh=(d,fill,lw=0,ink=INK)=>{const p=typeof d=='string'?new Path2D(d):d;if(fill){c.fillStyle=fill;c.fill(p)}if(lw){c.lineWidth=lw;c.strokeStyle=ink;c.stroke(p)}return p};
const inside=(p,f)=>{c.save();c.clip(p);f();c.restore()};
const ell=(x,y,a,b,fill,lw=0,ink=INK,r=0)=>{const p=new Path2D();p.ellipse(x,y,a,b,r,0,TAU);return sh(p,fill,lw,ink)};
const rect=(x,y,w,h,fill,lw=0,r=0)=>{const p=new Path2D();p.roundRect(x,y,w,h,r);return sh(p,fill,lw)};
const line=(d,w,col)=>{c.lineWidth=w;c.strokeStyle=col;c.stroke(new Path2D(d))};
const lin=(x0,y0,x1,y1,...s)=>{const g=c.createLinearGradient(x0,y0,x1,y1);s.forEach((q,i)=>g.addColorStop(i/(s.length-1),q));return g};
const rad=(x,y,r0,r1,...s)=>{const g=c.createRadialGradient(x,y,r0,x,y,r1);s.forEach((q,i)=>g.addColorStop(i/(s.length-1),q));return g};
const limb=(d,w,col,ink=8,sd)=>{line(d,w+ink*2,INK);line(d,w,col);if(sd){c.save();c.translate(w*.2,w*.12);c.globalAlpha=.35;line(d,w*.42,sd);c.restore()}};
c.lineCap=c.lineJoin='round';
// ---------- textures: halftone, paper grain, brush streaks
const mk=(w,h,f)=>{const q=document.createElement('canvas');q.width=w;q.height=h;f(q.getContext('2d'),w,h);return q};
const tone=(p,a=.22,col)=>inside(p,()=>{c.globalAlpha=a;c.fillStyle='rgba(0,0,0,0)';c.fillRect(-3000,-3000,6000,6000)});
let finish;
// ---------- lettering
function word(s,x,y,size,o={}){const{t=9,t0=0,fill=['#fff3cf','#ffc93c'],deep='#8e1230',font='Yatra',align='left',rot=-.03,ink=.13,d=.075,pop=.32}=o;
 if(t<t0)return;const k=pop?back((t-t0)/pop):1;c.save();c.translate(x,y);c.rotate(rot);c.scale(k,k);c.font=`${size}px ${font}`;c.textAlign=align;c.lineJoin='round';
 const n=Math.round(size*d);c.strokeStyle=INK;c.lineWidth=size*ink;c.strokeText(s,n,n);c.strokeText(s,0,0);
 c.fillStyle=deep;for(let i=n;i>0;i-=2)c.fillText(s,i,i);c.strokeStyle=INK;c.lineWidth=size*.035;c.strokeText(s,0,0);
 c.fillStyle=lin(0,-size*(font=='Rozha'?1:.75),0,size*.1,...fill);c.fillText(s,0,0);c.restore()}
// ---------- backdrops
function rays(x,y,a,b,n,rot,R=1700){c.fillStyle=a;c.fillRect(-400,-400,W+800,H+800);c.fillStyle=b;for(let i=0;i<n;i++){const p=rot+i*TAU/n;c.beginPath();c.moveTo(x,y);c.lineTo(x+cos(p)*R,y+sin(p)*R);c.lineTo(x+cos(p+Math.PI/n)*R,y+sin(p+Math.PI/n)*R);c.fill()}}
function garland(x0,y0,x1,y1,sag,n,sw=0){for(let i=0;i<=n;i++){const u=i/n,x=lerp(x0,x1,u)+sw*sin(u*3.1),y=lerp(y0,y1,u)+sag*4*u*(1-u),q=i%2;ell(x,y,17,16,q?'#ff9a1f':'#ffc928',4);for(let j=0;j<5;j++)ell(x+cos(j*1.26+i)*8,y+sin(j*1.26+i)*8,4.5,4.5,q?'#ffb545':'#ffe06a');ell(x,y,4,4,'#d85a10')}}
// ---------- RAJU
const SK={a:'#cf8449',d:'#8c3f3a',l:'#f0b070'};
const FACE='M-94,-62 C-99,8 -92,62 -62,100 C-42,126 -22,138 0,138 C22,138 42,126 62,100 C92,62 99,8 94,-62 C90,-135 -90,-135 -94,-62Z';
const HAIR='M-100,-8 C-108,-40 -124,-92 -108,-134 C-98,-168 -72,-172 -58,-180 C-30,-212 22,-214 46,-196 C86,-204 118,-172 116,-132 C126,-92 108,-44 100,-8 C96,-34 94,-56 84,-76 C58,-66 36,-82 20,-100 C2,-74 -34,-66 -56,-82 C-68,-66 -92,-52 -100,-8Z';
function eye(x,o,f){const op=o.open,w=31,h=20*op;c.save();c.translate(x,-14);
 const e=new Path2D(`M${-w},3 C${-w*.5},${-h*1.35} ${w*.5},${-h*1.35} ${w},1 C${w*.5},${h*.95} ${-w*.5},${h*.95} ${-w},3Z`);sh(e,'#fff4df');
 inside(e,()=>{const lx=o.lx*13,ly=o.ly*8;ell(lx,ly-1,14,14.5,'#4a2413');ell(lx,ly-1,14,14.5,rad(lx,ly+5,1,15,'#b0672a','#3a1a10'));ell(lx,ly-1,6.5*(o.pup||1),6.5*(o.pup||1),'#12060c');if(o.glint){c.save();c.beginPath();c.arc(lx,ly-1,14,0,TAU);c.clip();c.fillStyle=o.glint;c.globalAlpha=.9;c.fillRect(lx-9,ly-1,4,8);c.fillRect(lx-3,ly+2,4,9);c.fillRect(lx+3,ly+5,4,9);c.restore()}ell(lx+5,ly-7,4,4,'#fff');c.fillStyle='rgba(60,10,40,.28)';c.fillRect(-w,-30,w*2,30-h*.45)});
 line(`M${-w-2},4 C${-w*.5},${-h*1.4} ${w*.5},${-h*1.4} ${w+2},1`,6.5,INK);line(`M${-w*.7},${h*.62} C${-w*.3},${h*.95} ${w*.3},${h*.95} ${w*.75},${h*.55}`,2.2,'rgba(60,15,30,.7)');
 line(`M${-w*.85},${-h*1.05-9} C${-w*.4},${-h*1.4-10} ${w*.4},${-h*1.4-10} ${w*.85},${-h*1.05-9}`,2.4,'rgba(80,25,30,.55)');c.restore()}
function head(o={}){o={open:1,lx:0,ly:0,brow:0,up:0,mouth:'flat',sweat:0,blow:0,rim:'#ffd27a',cool:'#35a5a0',lw:6,...o};const L=o.lw;
 for(const s of[-1,1])at(s*97,2,[s,1],0,()=>{const p=sh('M-6,-26 C14,-40 28,-20 20,4 C16,24 6,36 -6,30Z',SK.a,L);line('M2,-14 C14,-20 16,-4 8,8',3,SK.d)});
 const f=sh(FACE,SK.a,L);inside(f,()=>{
  c.fillStyle=lin(-95,0,95,0,'rgba(255,196,120,.55)','rgba(255,190,110,0)','rgba(130,40,60,.35)');c.fillRect(-110,-150,220,300);
  sh('M100,-140 L100,150 L10,150 C44,128 62,92 56,52 C72,40 70,10 60,-2 C70,-40 62,-80 40,-100Z',`rgba(120,38,60,.55)`);
  c.fillStyle='rgba(0,0,0,0)';c.globalAlpha=.16;c.fill(new Path2D('M100,-140 L100,150 L-20,150 C24,128 42,92 36,52 C50,40 44,10 40,-2 C50,-40 42,-80 20,-100Z'));c.globalAlpha=1;
  sh('M-100,24 C-80,52 -62,56 -48,58 C-20,44 20,44 48,58 C62,56 80,52 100,24 L100,160 L-100,160Z','rgba(52,34,58,.26)');
  sh('M-78,30 C-66,18 -46,20 -38,34 C-50,46 -70,46 -78,30Z','rgba(240,110,70,.35)');
  sh('M-60,-86 C-30,-98 0,-94 16,-88 C-6,-76 -40,-72 -60,-86Z','rgba(255,225,160,.45)');
  c.lineWidth=10;c.strokeStyle=o.cool;c.globalAlpha=.75;c.stroke(new Path2D('M95,-50 C98,10 90,64 60,102 C44,124 24,134 6,136'));c.globalAlpha=1;
  c.lineWidth=9;c.strokeStyle=o.rim;c.globalAlpha=.8;c.stroke(new Path2D('M-95,-50 C-98,10 -90,64 -60,102'));c.globalAlpha=1});
 eye(-41,o);eye(41,o);
 for(const s of[-1,1])at(s*42,-52-o.up*9,[s,1],-o.brow*.42*s,()=>sh('M-36,10 C-26,-10 6,-18 40,-4 C44,0 42,4 38,4 C10,-2 -12,4 -30,16 C-38,18 -40,16 -36,10Z',INK));
 if(o.brow>.4){line('M-8,-52 C-5,-44 -5,-38 -9,-32',3.4,SK.d);line('M8,-52 C5,-44 5,-38 9,-32',3.4,SK.d)}
 sh('M4,-20 C10,6 24,22 24,36 C22,48 8,50 0,48Z','rgba(110,34,50,.5)');line('M-6,-14 C-8,8 -20,22 -20,34 C-20,42 -12,45 -7,42 M7,42 C14,47 23,42 21,32',3.8,'#5d2230');line('M-3,-8 C-3,8 -5,18 -5,30',5,'rgba(255,226,170,.7)');
 const m=o.mouth;
 if(m=='smile'){const p=sh('M-32,80 C-14,87 14,87 34,78 C26,106 -20,108 -32,80Z','#5a1020',4);inside(p,()=>{sh('M-34,76 L36,74 L32,90 C10,94 -14,94 -30,90Z','#fff6e4')})}
 else if(m=='open'){const p=sh('M-24,84 C-20,68 22,68 26,84 C30,122 -26,124 -24,84Z','#4a0c1c',4.5);inside(p,()=>{sh('M-24,70 L26,70 L24,83 L-22,83Z','#fff6e4');ell(2,118,20,12,'#d0455a')})}
 else if(m=='grit'){const p=sh('M-34,82 C-14,76 16,76 36,82 C36,100 20,104 0,104 C-20,104 -36,100 -34,82Z','#fff2dc',4.5);inside(p,()=>line('M-36,92 L38,92 M-18,76 L-18,106 M0,76 L0,106 M18,76 L18,106',2.6,'#8a5a50'))}
 else if(m=='sad'){line('M-25,94 C-12,82 14,82 27,95',6,'#5a1020')}
 else{line('M-27,86 C-10,90 12,89 30,83',6,'#5a1020');line('M-12,98 C-2,101 6,101 13,98',3,'rgba(90,20,40,.5)')}
 sh('M0,58 C-12,50 -34,58 -52,76 C-34,76 -14,78 0,70 C14,78 36,76 54,74 C36,56 12,50 0,58Z',INK);line('M-34,68 C-24,62 -16,60 -8,62',2.4,'rgba(120,140,190,.6)');
 at(o.blow*2,0,1,0,()=>{const h=sh(HAIR,'#1d1330',L);inside(h,()=>{for(const[d,w,k]of[['M-92,-60 C-104,-120 -70,-160 -30,-166',13,'#3f4f9a'],['M-60,-92 C-62,-140 -20,-176 30,-172',9,'#5a78c4'],['M10,-104 C20,-150 60,-172 96,-140',12,'#4a2a6e'],['M50,-84 C76,-110 100,-110 112,-80',8,o.cool],['M-30,-78 C-20,-110 -4,-130 20,-140',6,'#33407e']])line(d,w,k)});
  sh(`M10,-112 C-14,-106 -34,-94 ${-28+o.blow*6},-72 C-22,-64 -14,-70 -18,-78 C-18,-88 0,-98 24,-102Z`,'#1d1330',L*.6)});
 if(o.sweat)for(const[x,y,q]of[[-74,-34,0],[70,-20,.4],[-58,52,.7],[60,64,.2]]){const u=(o.sweat+q)%1;c.globalAlpha=1-u*.6;at(x,y+u*42,.8+u*.3,0,()=>{sh('M0,-13 C6,-3 9,2 9,7 A9,9 0 0 1 -9,7 C-9,2 -6,-3 0,-13Z','#bfeaf2',2.6);ell(-3,6,2.4,3.4,'#fff')});c.globalAlpha=1}}
function scarfPat(p,s=26){inside(p,()=>{c.strokeStyle='rgba(255,236,200,.75)';for(let i=-30;i<30;i++){c.lineWidth=i%3?2:6;c.beginPath();c.moveTo(i*s,-900);c.lineTo(i*s+120,900);c.stroke();c.beginPath();c.moveTo(-900,i*s);c.lineTo(900,i*s+90);c.stroke()}})}
function bust(o={}){const br=o.br||0;at(0,br*3,1,0,()=>{
 const b=sh('M-210,420 C-222,300 -214,214 -150,188 C-104,170 -72,166 -46,150 L46,150 C72,166 104,170 150,188 C214,214 222,300 210,420Z','#e9a21c',7);
 inside(b,()=>{sh('M60,140 C120,190 150,260 140,430 L240,430 L240,170Z','rgba(140,30,50,.5)');c.globalAlpha=.2;c.fillStyle='rgba(0,0,0,0)';c.fillRect(20,140,220,300);c.globalAlpha=1;for(const x of[-150,-100,-50,60,110,160])line(`M${x},170 C${x-6},250 ${x+4},330 ${x-4},430`,5,'rgba(190,60,20,.55)');line('M-205,400 C-216,300 -208,222 -150,196',12,'rgba(255,240,170,.8)')});
 sh('M-46,92 L-46,170 C-20,214 20,214 46,170 L46,92Z',SK.a,6);inside(new Path2D('M-46,92 L-46,170 C-20,214 20,214 46,170 L46,92Z'),()=>sh('M-60,92 C-20,150 30,150 60,92 L60,140 C30,176 -20,166 -60,130Z','rgba(100,25,50,.6)'));
 line('M2,206 L4,420',5,INK);for(const y of[260,330,400])ell(14,y,6,6,'#fff0c8',3);
 const s=sh('M-86,134 C-104,160 -98,196 -66,212 C-20,238 34,236 70,210 C100,192 104,160 86,134 C60,176 -56,180 -86,134Z','#c81f37',6);scarfPat(s);
 const e=sh('M40,214 C54,250 44,300 60,352 L112,338 C96,290 106,240 86,198Z','#c81f37',6);scarfPat(e);sh('M88,150 C108,170 96,200 66,212 C40,226 20,228 4,228 C40,212 74,190 88,150Z','rgba(70,0,40,.45)')});
 at(0,0,1,o.tilt||0,()=>head(o))}
// ---------- LALACH, his own shadow
function lalach(o={}){const g=o.glow??1,a='#2b0f4a',b='#4d1a72';c.save();
 const bd=sh('M-330,520 C-330,330 -250,200 -120,170 L-60,120 L60,120 L120,170 C250,200 330,330 330,520Z',a);const f=sh(FACE,a);
 sh('M-96,-120 C-150,-150 -168,-210 -146,-258 C-128,-206 -96,-190 -58,-176Z M96,-120 C150,-150 168,-210 146,-258 C128,-206 96,-190 58,-176Z',b);sh(HAIR,a);
 inside(f,()=>{sh('M-100,-140 L-100,150 L-20,150 C-52,110 -66,60 -56,10 C-70,-40 -50,-90 -30,-110Z',b)});
 line('M-104,-20 C-122,-90 -112,-160 -58,-182 C-30,-214 22,-214 46,-198',7,'#c23a8e');line('M-320,480 C-318,330 -246,212 -122,180',8,'#c23a8e');line('M-94,0 C-90,60 -66,104 -30,128',6,'#c23a8e');
 if(g>0){c.globalAlpha=g;c.shadowColor='#ff5a1f';c.shadowBlur=40;for(const s of[-1,1])at(s*42,-14,[s,1],0,()=>{const e=sh('M-34,14 C-20,-8 10,-26 38,-24 C34,4 6,24 -34,14Z','#ffd93b');inside(e,()=>{ell(4+o.lx*s*8,-3,6,20,'#7a0a20')})});
  const m=sh('M-66,74 C-34,92 34,92 66,74 C58,126 -58,126 -66,74Z','#ffe9b0');c.shadowBlur=0;inside(m,()=>{line('M-70,98 C-30,110 30,110 70,98 M-44,70 L-42,130 M-22,70 L-20,130 M0,70 L0,130 M22,70 L20,130 M44,70 L42,130',4,'#7a1240');c.fillStyle='#ffab1f';c.fillRect(23,70,19,33)});
  for(const s of[-1,1])at(0,0,[s,1],0,()=>{sh('M0,58 C22,42 52,56 80,64 C112,72 124,50 112,34 C104,24 92,32 98,42 C130,14 142,66 112,82 C74,96 28,84 0,68Z','#12061f',3,'#c23a8e')});
  for(const s of[-1,1])at(s*42,-56,[s,1],-.45*s,()=>sh('M-34,10 C-20,-10 14,-18 44,-14 C16,-2 -8,6 -30,18Z','#12061f'))}c.restore()}
function claw(x,y,s,r,cu){at(x,y,s,r,()=>{const A='#3a1460';sh('M-150,-1000 C-130,-600 -84,-200 -58,-20 L54,-20 C80,-200 110,-600 130,-1000Z',A,5,'#c23a8e');for(let i=0;i<4;i++){const X=-52+i*35,b=cu*(18+i*3);sh(`M${X-18},-34 C${X-26},40 ${X-22-b*.3},96 ${X-8-b},${152-Math.abs(i-1.4)*16} C${X+8-b*.2},104 ${X+20},50 ${X+19},-34Z`,A,5,'#c23a8e');if(i==1)rect(X-21,30,42,16,'#ffc928',4,5),ell(X,38,11,11,'#e0243f',4)}sh('M50,-60 C96,-30 108,20 84,66 C76,40 60,20 40,6Z',A,5,'#c23a8e')})}
// ---------- props
function kite(x,y,s,r,a,b){at(x,y,s,r,()=>{line('M0,60 C30,160 -40,240 20,400',2.5,'rgba(60,20,40,.6)');sh('M0,-70 L55,0 L0,64 L-55,0Z',a,5);sh('M0,-70 L55,0 L0,0Z',b);sh('M0,0 L-55,0 L0,64Z',b);line('M0,-70 L0,64 M-55,0 C-30,-34 30,-34 55,0',3,INK);sh('M0,64 L-16,92 L16,92Z',a,4)})}
function chai(x,y,s,t,r=0,steam=1){at(x,y,s,r,()=>{if(steam)for(let i=0;i<3;i++){c.globalAlpha=.55;const q=t*2+i*2;line(`M${-20+i*20},-60 C${-40+i*20+sin(q)*12},-100 ${10+i*20-sin(q)*14},-130 ${-20+i*20+sin(q+1)*12},-180`,9-i,'#fff1d6')}c.globalAlpha=1;
 const g=sh('M-42,-50 L42,-50 L32,56 L-32,56Z','rgba(255,240,215,.85)',6);inside(g,()=>{sh('M-50,-30 L50,-30 L40,60 L-40,60Z','#b5642a');sh('M10,-30 L50,-30 L40,60 L14,60Z','#7f3a1c');for(const x of[-22,-6,10,24])line(`M${x*1.2},-50 L${x},60`,3,'rgba(255,240,210,.5)');line('M-32,-44 L-25,50',5,'rgba(255,255,255,.8)')});ell(0,-31,38,6,'#d98a48')})}
function candle(x,y,h,up,k,w=30){const col=up?'#22a06b':'#e0243f';h*=k;line(`M${x},${y-h/2-22*k} L${x},${y+h/2+22*k}`,6,INK);rect(x-w/2,y-h/2,w,h,col,5,4);c.fillStyle='rgba(255,240,190,.5)';c.fillRect(x-w/2+5,y-h/2+5,5,Math.max(0,h-10))}
function laptop(x,y,s,glow){at(x,y,s,0,()=>{c.save();c.globalAlpha=.5;c.fillStyle=rad(0,-150,20,420,glow,'rgba(0,0,0,0)');c.fillRect(-450,-520,900,560);c.restore();const p=sh('M-170,-190 L170,-190 C178,-190 182,-184 183,-178 L196,0 L-196,0 L-183,-178 C-182,-184 -178,-190 -170,-190Z','#3b4c7a',7);inside(p,()=>{sh('M40,-200 L220,-200 L220,10 L90,10Z','rgba(20,10,60,.45)');line('M-172,-180 L-186,-6',8,'rgba(200,225,255,.6)')});
 ell(0,-95,34,34,'#ffc928',5);for(let i=0;i<8;i++)at(0,-95,1,i*TAU/8,()=>sh('M-6,-30 L6,-30 L0,-18Z','#c81f37'));ell(0,-95,11,11,'#c81f37',3);rect(-215,-4,430,22,'#26345a',6,8)})}
// ---------- the city
function house(x,y,w,h,col,i){rect(x,y,w,h,col,6);c.fillStyle='rgba(60,10,60,.28)';c.fillRect(x+w*.68,y,w*.32,h);rect(x-10,y-16,w+20,22,'#f6d9a0',5,3);const n=Math.max(1,Math.floor(w/85));for(let r=0;r<Math.floor(h/130);r++)for(let k=0;k<n;k++){const X=x+(k+.5)*w/n,Y=y+60+r*130;sh(`M${X-20},${Y+52} L${X-20},${Y} C${X-20},${Y-14} ${X-8},${Y-18} ${X},${Y-30} C${X+8},${Y-18} ${X+20},${Y-14} ${X+20},${Y} L${X+20},${Y+52}Z`,rnd(i*9+r*3+k)>.45?'#ffdf7a':'#3a2358',5);rect(X-27,Y+50,54,9,'#f6d9a0',4)}
 if(i%2)at(x+w*.3,y-16,1,0,()=>{line('M-22,0 L-22,-24 M22,0 L22,-24',6,INK);rect(-34,-74,68,52,'#2a7f8c',5,8);rect(-14,-86,28,13,'#1e5c70',4,3)});}
function dome(x,y,s,col){at(x,y,s,0,()=>{rect(-70,-50,140,400,col,6);sh('M-78,-50 C-110,-130 -40,-160 0,-220 C40,-160 110,-130 78,-50Z',col,6);sh('M20,-50 C60,-120 20,-170 0,-220 C40,-160 110,-130 78,-50Z','rgba(80,10,70,.35)');line('M0,-220 L0,-262',6,INK);ell(0,-262,9,9,'#ffc928',4);rect(-84,-58,168,18,'#f6d9a0',5,4)})}
function auto(x,y,s,t){at(x,y+sin(t*30)*2,s,0,()=>{const p=sh('M-150,0 L-150,-70 C-150,-150 -120,-176 -60,-178 L50,-178 C84,-176 100,-130 116,-92 C150,-86 164,-60 164,-20 L160,0Z','#1f9d62',7);inside(p,()=>{c.fillStyle='#ffc928';c.fillRect(-170,-190,360,74);c.fillStyle='rgba(20,20,60,.25)';c.fillRect(-170,-30,360,40)});sh('M-118,-124 L-46,-124 L-46,-66 L-124,-66Z','#33204e',5);sh('M-26,-124 L58,-124 L88,-66 L-26,-66Z','#9fe0e0',5);line('M-150,-44 L160,-44',5,'#ffe27a');ell(150,-52,12,14,'#fff3b0',5);
 for(const X of[-100,112]){ell(X,4,34,34,'#241733',6);ell(X,4,15,15,'#e8d8b8',5);at(X,4,1,t*14,()=>line('M-12,0 L12,0 M0,-12 L0,12',4,INK))}
 for(let i=0;i<9;i++)ell(-60+i*18,-176,9,9,i%2?'#ff9a1f':'#ffe06a',3)})}
function city(t){const z=1+t*.02+Math.pow(seg(t,2.35,3.4),3)*7.5;c.save();c.translate(540,lerp(675,742,io(seg(t,2.2,3.4))));c.scale(z,z);c.translate(-540,-742+(1-io(seg(t,0,3)))*0);
 rays(540,560,'#ff8a3c','#ffb03b',22,t*.06);c.fillStyle=lin(0,100,0,1100,'rgba(224,48,96,.75)','rgba(255,140,60,.1)','rgba(255,220,120,.3)');c.fillRect(-400,-400,W+800,H+800);
 ell(540,560,250,250,'#ffe27a',0);ell(540,560,215,215,'#fff0a8');
 for(let i=0;i<9;i++){const x=180+i*46+t*34,y=440+sin(i*2)*42;line(`M${x-14},${y+sin(t*9+i)*5} Q${x-6},${y-10} ${x},${y} Q${x+6},${y-10} ${x+14},${y+sin(t*9+i)*5}`,4,'#5a1a4a')}
 c.save();c.translate(-t*10,0);dome(130,800,1.15,'#c4487a');dome(930,770,1.4,'#b83a72');dome(745,850,.75,'#d5597c');c.restore();
 c.save();c.translate(-t*20,0);house(-60,880,210,500,'#e2603e',2);house(820,850,210,520,'#2e9a95',5);house(1010,920,220,450,'#e58a2a',3);house(160,930,170,420,'#8c3a86',7);c.restore();
 // Raju's building
 rect(330,560,420,900,'#f0b93a',8);c.fillStyle='rgba(170,40,50,.35)';c.fillRect(620,560,130,900);rect(306,536,468,34,'#c81f37',7,4);for(let i=0;i<12;i++)sh(`M${312+i*38},570 q19,34 38,0Z`,i%2?'#fff0c8':'#1f9d8f',4);
 const w=sh('M440,860 L440,700 C440,660 500,650 540,610 C580,650 640,660 640,700 L640,860Z','#1c6f70',9);inside(w,()=>{c.fillStyle=rad(540,800,10,170,'#ffe9a0','#1c6f70');c.fillRect(430,600,220,270);at(540,772,.36,0,()=>bust({mouth:'smile',br:sin(t*3)}))});sh('M440,860 L440,700 C440,660 500,650 540,610 C580,650 640,660 640,700 L640,860Z',null,10);rect(416,856,248,24,'#c81f37',7,4);
 for(const[x,cc]of[[450,'#1f9d62'],[500,'#c81f37'],[590,'#1f9d62'],[635,'#ff9a1f']])ell(x,850,16,13,cc,4);
 garland(330,590,750,590,60,22);rect(390,940,300,92,'#1d3a7a',7,8);c.font='58px Yatra';c.textAlign='center';c.fillStyle='#ffe27a';c.fillText('चाय स्टॉल',540,1006);
 line('M-100,700 C200,790 260,800 330,740 M750,720 C900,810 1000,800 1200,690',4,INK);
 c.fillStyle='#4a2350';c.fillRect(-400,1190,W+800,500);c.fillStyle='#63306a';c.fillRect(-400,1190,W+800,26);
 kite(200-t*12,300+sin(t*1.4)*18,1,.3+sin(t*2)*.1,'#e0243f','#ffc928');kite(880+t*14,250+sin(t*1.7+1)*20,.85,-.3+sin(t*2.3)*.1,'#1f9d8f','#fff0c8');
 auto(-200+t*420,1230,1.15,t);c.restore()}
// ---------- the room
function fan(t){at(540,-6,1,0,()=>{line('M0,0 L0,70',12,INK);for(let i=0;i<4;i++){const a=t*7+i*TAU/4;sh(`M0,76 L${cos(a)*330},${76+sin(a)*34-9} L${cos(a+.17)*330},${76+sin(a+.17)*34+9}Z`,'#8a4a2a',5)}ell(0,80,44,24,'#e9c06a',6)})}
function room(t,dark,red){c.fillStyle=lin(0,0,0,1100,'#1d8a86','#176468');c.fillRect(-300,-300,W+600,H+600);
 for(let y=0;y<9;y++)for(let x=0;x<9;x++)at(60+x*120+(y%2)*60,60+y*120,1,0,()=>{for(let i=0;i<4;i++)at(0,0,1,i*TAU/4,()=>sh('M0,-4 C9,-14 7,-24 0,-32 C-7,-24 -9,-14 0,-4Z','rgba(255,215,130,.17)'))});
 // window
 const w=sh('M50,760 L50,480 C50,430 120,420 165,370 C210,420 280,430 280,480 L280,760Z','#ff9b4a',10);inside(w,()=>{c.fillStyle=dark>.4?lin(0,380,0,760,'#3c1356','#a8264f'):lin(0,380,0,760,'#ff6a4a','#ffd470');c.fillRect(30,360,280,420);ell(200,540,44,44,dark>.4?'#ff5a3a':'#fff0a8');dome(110,740,.55,'#8c2f6a');house(170,690,130,120,'#5d2a68',4)});line('M165,372 L165,760 M50,590 L280,590',7,INK);rect(30,756,270,24,'#c26a2a',7,4);
 // picture: rising sun in frame
 rect(838,400,190,230,'#ffc928',8,6);rect(856,418,154,194,'#fbe7bd',5);inside(new Path2D('M856,418h154v194h-154Z'),()=>{for(let i=0;i<14;i++)at(933,590,1,i*TAU/14,()=>sh('M-12,0 L12,0 L0,-160Z','#ff9a1f'));ell(933,590,58,58,'#c81f37',5);c.fillStyle='#1f9d8f';c.fillRect(850,590,170,30)});garland(838,396,1028,396,52,9,sin(t*2)*3);
 // shelf
 rect(810,740,260,20,'#a8542a',6);for(const[x,h,q]of[[840,70,'#c81f37'],[866,86,'#ffc928'],[892,62,'#1f9d62'],[918,78,'#5a3fa0']])rect(x-12,740-h,24,h,q,5,2);sh('M970,740 L964,690 L1022,690 L1016,740Z','#d8dde6',5);
 if(dark>0){c.save();c.globalCompositeOperation='multiply';c.fillStyle=`rgba(62,24,110,${dark})`;c.fillRect(-300,-300,W+600,H+600);c.restore();c.fillStyle=rad(540,960,40,760,`rgba(255,40,50,${.5*red})`,'rgba(255,30,60,0)');c.fillRect(-300,-300,W+600,H+600)}}
function desk(t,glow,jolt=0){const p=rect(-60,1130,W+120,330,'#a5512a',8);inside(p,()=>{for(let i=0;i<8;i++)line(`M-60,${1160+i*30} C300,${1148+i*32} 700,${1176+i*28} 1200,${1156+i*32}`,4,'rgba(90,25,20,.45)');c.fillStyle='rgba(255,210,130,.5)';c.fillRect(-60,1130,1300,12)});
 laptop(540,1190,1.12,glow);chai(880,1150-jolt*26,1.15,t,jolt*.14*sin(t*50));at(170,1175,1,-.12,()=>{rect(-85,-16,170,34,'#c81f37',6,4);rect(-76,-42,160,28,'#fbe7bd',6,4);line('M-60,-30 L70,-30',3,'#8a5a50')});line('M255,1190 L330,1172',11,INK);line('M255,1190 L324,1173',6,'#ffc928')}
function arms(y,sy=0){for(const s of[-1,1]){const d=`M${540+s*188},${y+330} C${540+s*262},${y+420} ${540+s*262},${1150+sy} ${540+s*215},${1150+sy}`;limb(d,72,'#e9a21c',7,'#8a2030');at(540+s*212,1152+sy,[s,1],0,()=>{ell(0,0,42,31,SK.a,6);line('M-34,-8 L-46,14 M-20,-2 L-30,22 M-4,2 L-10,26',5,'#6b2a30')})}}
const CAND=[[60,-10,1],[52,-26,1],[40,-20,0],[70,-50,1],[56,-74,1],[44,-60,0],[64,-88,1],[50,-100,1],[60,-80,0],[150,-10,0],[46,24,1],[190,120,0],[40,190,1]];
function s_room(t){const l1=t>4.9,l2=t>6.5,j=Math.exp(-Math.max(0,l2?t-6.5:l1?t-4.9:9)*7)*(l1?1:0),bad=l2?1:l1?.5:0;const z=1.02+seg(t,3.4,8.4)*.1;
 c.save();c.translate(540+sin(t*70)*j*14,700);c.scale(z,z);c.translate(-540,-700);room(t,bad*.35,bad*.8);fan(t);
 // chart of paint, thrown on the wall
 for(let i=0;i<13;i++){const T=i<9?3.5+i*.13:i==9?4.9:i==10?5.6:i==11?6.5:7.3,k=back((t-T)/.25);if(t>T)candle(110+i*72,430+CAND[i][1]*.72,CAND[i][0],CAND[i][2],k,i==9||i==11?46:32)}
 const y=735+sin(t*2.4)*3+j*16;arms(y-105,sin(t*22)*(l1?0:4));at(540,y,1.32,sin(t*1.6)*.012,()=>bust(l2?{mouth:'open',brow:-.7,up:1.4,open:1.4,pup:.65,ly:.25,sweat:t*.8%1+.01,rim:'#ff6a5a',tilt:.02}:l1?{mouth:'sad',brow:-.5,up:.7,open:1.12,ly:.5,rim:'#ff8a6a',sweat:t>5.7?t*.7%1+.01:0}:{mouth:'smile',ly:.55,lx:sin(t*2)*.25,up:.4,open:(t%2.3)<.12?.12:.92,rim:'#9ff0b0'}));
 desk(t,l1?'rgba(255,50,50,.95)':'rgba(120,255,160,.9)',j);c.restore();
 if(l1&&!l2)word('Ek loss.',540,250,150,{t,t0:4.95,align:'center',fill:['#ffe9d0','#ff6a4a']});if(l2)word('Do loss.',540,260,190,{t,t0:6.55,align:'center',fill:['#fff0c0','#ff3b3b'],deep:'#4a0a30'});
 if(!l1)word('Subah 10:20',540,240,128,{t,t0:3.6,align:'center'})}
function s_shadow(t){const u=t-8.4,g=io(seg(t,8.6,10.6)),z=1.04+u*.02;c.save();c.translate(540+sin(t*1.3)*6,700);c.scale(z,z);c.translate(-540,-700);room(t,.86,1);
 c.save();c.globalAlpha=.94;at(540+sin(t*1.1)*14,lerp(860,470,g)+sin(t*2)*6,lerp(1.1,1.78,g),sin(t*.9)*.03,()=>lalach({glow:seg(t,9.7,10),lx:sin(t*2)}));c.restore();
 fan(t);const y=856+sin(t*2)*3;at(540,y,.98,0,()=>bust({mouth:t>10.9?'grit':'sad',brow:t>10.9?.5:-.6,up:.4,open:1.15,lx:sin(seg(t,9.6,10.6)*Math.PI)*-1.1,ly:t>10.8?.5:-.1,sweat:t*.8%1+.01,rim:'#ff5a4a',cool:'#a04ae0'}));
 const q=out(seg(t,10.6,11.4));claw(lerp(1180,792,q),lerp(860,1000,q),.92,lerp(.9,.42,q),.6+sin(t*5)*.4);claw(lerp(-100,288,q),lerp(860,1000,q),.92,lerp(-.9,-.42,q),.6+sin(t*5+1)*.4);
 desk(t,'rgba(255,40,50,1)');c.restore();
 word('“Bas ek aur…”',540,1262,122,{t,t0:10,align:'center',fill:['#ffe27a','#ff7a1f'],deep:'#5a0a4a',rot:-.02+sin(t*3)*.006})}
function s_zoom(t){const n=t<13.2?0:t<14?1:2,u=t-[12.4,13.2,14][n],pal=[['#ff9a1f','#ffc33b'],['#c21f7a','#e8429a'],['#c4122c','#f0382e']][n],S=[2.7,3.7,5][n]*(1+.16*out(u/.22))*(1+u*.02),q=Math.exp(-u*9);
 rays(540,600,pal[0],pal[1],34,t*.3);at(540+sin(t*90)*q*20,600+cos(t*80)*q*16+S*14,S,[-.03,.03,0][n],()=>head({open:1.25+n*.1,brow:.75+n*.1,mouth:'grit',lx:sin(t*26)*.06,ly:.1,pup:.8-n*.12,glint:'#ff3b3b',sweat:t*.7%1+.01,rim:pal[1],cool:['#c21f7a','#ffc33b','#ffc33b'][n],lw:4}));
 c.save();c.globalCompositeOperation='multiply';c.fillStyle=rad(540,600,240,900,'rgba(255,255,255,1)',pal[0]);c.fillRect(0,0,W,H);c.restore();
 for(let i=0;i<46;i++){const a=i*TAU/46+rnd(i+(t*12|0))*.1,r=690+rnd(i*3+(t*12|0))*170;c.fillStyle=INK;c.beginPath();c.moveTo(540+cos(a)*r,640+sin(a)*r);c.lineTo(540+cos(a-.022)*1300,640+sin(a-.022)*1300);c.lineTo(540+cos(a+.022)*1300,640+sin(a+.022)*1300);c.fill()}
 word(['Bas ek aur.','Bas ek aur!','BAS EK AUR!'][n],540,[1200,1215,1235][n],[130,150,146][n],{t,t0:[12.42,13.22,14.02][n],align:'center',pop:.18,fill:n==2?['#fff6d8','#ffd93b']:undefined});
 if(u<.07){c.fillStyle='rgba(255,250,225,.75)';c.fillRect(0,0,W,H)}}
// ---------- the bull called Market
function bull(o){const r=o.run,sk='#f3e3c6',sd='#b98a86';
 const leg=(x,y,p,col)=>{const a=o.sit?.9:sin(p)*.75,k=o.sit?-.5:Math.max(0,cos(p))*1.0;const x1=x+sin(a)*70,y1=y+cos(a)*70,x2=x1+sin(a-k)*64,y2=y1+cos(a-k)*64;limb(`M${x},${y} L${x1},${y1} L${x2},${y2}`,34,col,7);at(x2,y2+8,1,0,()=>sh('M-20,-6 L22,-6 L26,20 L-22,20Z','#3a2030',5))};
 leg(-120,80,r+2.2,sd);leg(110,80,r+5.2,sd);line(`M-196,-20 C-250,${-60+sin(r)*20} -262,20 -248,70`,20,INK);line(`M-196,-20 C-250,${-60+sin(r)*20} -262,20 -248,70`,9,sk);ell(-247,84,15,24,'#3a2030',4);
 const b=sh('M-205,10 C-215,-70 -150,-104 -60,-92 C-10,-86 20,-96 44,-140 C70,-172 128,-150 136,-96 C170,-70 180,-10 160,50 C140,104 80,116 0,112 C-90,122 -196,110 -205,10Z',sk,8);
 inside(b,()=>{sh('M-220,40 C-120,80 60,86 190,20 L190,140 L-220,140Z','rgba(150,70,90,.5)');c.globalAlpha=.2;c.fillStyle='rgba(0,0,0,0)';c.fillRect(-220,0,420,140);c.globalAlpha=1;
  const q=sh('M-130,-110 L20,-110 C30,-30 26,20 14,60 L-124,60 C-134,0 -138,-50 -130,-110Z','#c81f37',6);inside(q,()=>{c.fillStyle='#ffc928';c.fillRect(-140,36,180,12);for(let i=0;i<4;i++)for(let j=0;j<3;j++)ell(-108+i*36,-66+j*36,9,9,(i+j)%2?'#ffc928':'#1f9d8f',3)});for(let i=0;i<8;i++)ell(-118+i*18,66,7,10,'#ffc928',3)});
 leg(-160,84,r,sk);leg(140,70,r+3,sk);
 at(188,-70,1,(o.sit?.25:sin(r*2)*.05),()=>{sh('M-50,-20 C-70,50 -50,110 -14,120 C10,90 10,50 20,20Z',sk,7);for(let i=0;i<9;i++){const u=i/8;ell(lerp(-66,20,u),lerp(-20,64,u)+Math.sin(u*3.1)*46,14,13,i%2?'#ff9a1f':'#ffc928',4)}
  sh('M6,-62 C-24,-90 -34,-140 -4,-176 C-2,-136 16,-106 40,-86Z','#2a7fc4',6);line('M-16,-118 L6,-126 M-20,-140 L-2,-146',6,'#ffc928');sh('M50,-70 C60,-104 88,-130 122,-134 C100,-104 92,-84 84,-56Z','#2a7fc4',6);line('M74,-100 L90,-88',6,'#ffc928');
  sh('M-6,-46 C-44,-60 -62,-44 -70,-22 C-46,-14 -22,-18 -4,-24Z',sd,6);
  const h=sh('M-14,-60 C20,-92 78,-84 90,-46 C100,-10 118,20 126,44 C130,72 92,84 66,70 C30,60 -8,30 -20,-10 C-24,-30 -24,-46 -14,-60Z',sk,8);inside(h,()=>{sh('M60,20 C90,10 120,20 140,30 L130,90 L50,90Z','#e39a8c');sh('M-30,0 C10,40 40,60 70,80 L-30,90Z','rgba(150,70,90,.45)')});
  ell(106,46,6,8,'#5a2030',0,INK,.4);line('M78,62 C92,70 106,68 116,60',4,'#5a2030');line('M96,58 C98,74 116,76 116,58',5,'#ffc928');
  if(o.dizzy){at(48,-14,1,o.dizzy*5,()=>line('M0,0 C6,-6 12,2 4,8 C-8,14 -16,0 -8,-10 C2,-20 20,-12 20,4',5,INK))}else{ell(50,-14,15,o.scare?18:12,'#fff',4);ell(54,-12,6,7,INK);line(o.scare?'M30,-42 L64,-38':'M32,-32 L68,-26',7,INK)}})}
const cy=x=>x<560?760-(x+200)*.32+sin(x*.03)*16:x<700?530+(x-560)*2.2:838+(x-700)*2.4;
function s_bull(t){const u=t-15.4,hit=t>=17.7,v=t-17.7;c.save();if(hit){const q=Math.exp(-v*6);c.translate(sin(t*95)*q*26,cos(t*80)*q*30)}
 rays(540,1500,hit?'#f0304a':'#3fb8f0',hit?'#ff5a4a':'#66ccf7',30,t*.04,2400);c.fillStyle=lin(0,300,0,1350,'rgba(255,220,120,0)',hit?'rgba(160,0,60,.45)':'rgba(255,250,200,.6)');c.fillRect(-50,-50,W+100,H+100);
 c.save();for(let i=0;i<7;i++)tree(-10+i*190,1330+(i%2)*30,1.1,t+i);c.restore();
 let d='M-60,1500';for(let x=-60;x<=700;x+=14)d+=` L${x},${cy(x)+150}`;d+=' L800,1300 L800,1500Z';const m=sh(d,hit?'#b01848':'#5cc04a');tone(m,.16);let l='M-60,'+(cy(-60)+150);for(let x=-46;x<=700;x+=14)l+=` L${x},${cy(x)+150}`;l+=' L800,1230';line(l,26,INK);line(l,14,hit?'#ffb03a':'#b6f06a');
 const p=seg(t,15.4,16.9);if(t<16.9){const x=lerp(-220,560,p);at(x,cy(x)-20-Math.abs(sin(t*9))*16,.92,-.24,()=>bull({run:t*15}));for(let i=0;i<5;i++){const a=(t*3+i*.2)%1;c.globalAlpha=1-a;ell(x-190-a*150,cy(x-190)+110-a*50,18+a*40,14+a*30,'#ffe9bd');c.globalAlpha=1}}
 else if(!hit){const f=seg(t,16.9,17.7);at(lerp(560,740,f),lerp(cy(560)-20,985,f*f),.92,lerp(-.24,TAU*.98,f*f*.5+f*.5),()=>bull({run:t*24,scare:1}));if(t<17.25)word('!',930,500,220,{t,t0:16.92,rot:.12,pop:.1,fill:['#fff','#ff3b3b']})}
 if(t>17.55){const k=out((t-17.55)/.16),b=hit?Math.exp(-v*6)*sin(v*30)*26:0;for(const[w,q]of[[62,INK],[42,'#ff2f3a'],[10,'#ffc9a0']]){c.lineWidth=w;c.strokeStyle=q;c.beginPath();c.moveTo(-60,1140);c.quadraticCurveTo(540,1140+b*2,-60+k*1240,1140);c.stroke()}}
 if(hit){const b=Math.abs(sin(cl(v*2.4,0,1)*Math.PI))*60;at(740,985-b,.92,0,()=>bull({run:.2,sit:1,dizzy:v}));for(let i=0;i<5;i++){const a=v*4+i*TAU/5;at(905+cos(a)*110,800+sin(a)*30-b,.8+sin(a)*.2,a,()=>sh('M0,-26 L7,-8 L26,-8 L11,4 L17,24 L0,12 L-17,24 L-11,4 L-26,-8 L-7,-8Z','#ffd93b',5))}
  for(let i=0;i<14;i++){const a=v*1.4,x=740+(i-6.5)*40*(1+a*2.4);if(a<1){c.globalAlpha=1-a;ell(x,1110-Math.abs(i-6.5)*a*8,30+a*36,22+a*30,'#ffd9a8');c.globalAlpha=1}}}
 c.restore();word('Market gir jaye,',540,230,122,{t,t0:15.65,align:'center'});if(hit){word('toh CIRCUIT',540,405,168,{t,t0:17.72,align:'center',pop:.2,fill:['#fff6d8','#ffd93b'],deep:'#3a0630'});word('lagta hai!',540,560,140,{t,t0:18.05,align:'center',fill:['#fff6d8','#ffd93b'],deep:'#3a0630'})}}
// ---------- the fall
function faller(t,o={}){const f=k=>sin(t*8+k)*24*(o.calm?0:1);
 const tail=`M20,150 C${70+f(0)},60 ${120-f(1)},-120 ${90+f(2)},-330 L${150+f(2)},-350 C${200-f(1)},-130 ${150+f(0)},70 90,170Z`;if(!o.calm){const s=sh(tail,'#c81f37',7);scarfPat(s)}
 limb(`M-60,400 C-120,${450+f(1)} -170,${500+f(1)} ${-150+f(2)},600`,74,'#33457e',8,'#140a30');limb(`M60,400 C130,${430+f(3)} 200,${450-f(3)} ${240+f(1)},${530+f(2)}`,74,'#33457e',8,'#140a30');
 at(-150+f(2),618,1,.3,()=>{ell(-8,10,52,24,SK.a,7);line('M-54,22 L38,22',11,'#7a3a1c')});at(248+f(1),545+f(2),1,-.5,()=>{ell(8,10,52,24,SK.a,7)});
 limb(`M-150,220 C-260,${190+f(0)} -300,${70+f(0)} ${-330+f(1)},${-30+f(2)}`,62,'#e9a21c',8,'#8a2030');limb(`M150,220 C260,${180-f(0)} 320,${90+f(2)} ${340-f(1)},${-50+f(3)}`,62,'#e9a21c',8,'#8a2030');
 for(const[x,y,s]of[[-332+f(1),-52+f(2),-1],[342-f(1),-72+f(3),1]])at(x,y,[s,1],.2,()=>{for(let i=0;i<4;i++)limb(`M${-16+i*13},-10 L${-26+i*20},-56`,11,SK.a,5);limb('M-22,6 L-50,-14',11,SK.a,5);ell(0,4,32,30,SK.a,6);ell(0,6,24,20,SK.a)});
 sh('M-104,370 L104,370 L106,440 C60,462 -60,462 -106,440Z','#33457e',8);const b=sh('M-150,184 C-104,168 -72,166 -46,150 L46,150 C72,166 104,168 150,184 C172,250 118,320 118,420 C60,438 -60,438 -118,420 C-118,320 -172,250 -150,184Z','#e9a21c',8);inside(b,()=>{sh('M50,150 C90,240 60,340 70,430 L190,430 L190,160Z','rgba(140,30,50,.5)');for(const x of[-100,-50,50,100])line(`M${x*1.1},170 L${x*.8},430`,5,'rgba(190,60,20,.55)');line('M0,210 L0,420',5,INK);line('M-146,196 C-156,250 -120,330 -110,420',12,'rgba(255,240,170,.8)')});
 sh('M-46,92 L-46,170 C-20,204 20,204 46,170 L46,92Z',SK.a,6);const s=sh('M-86,134 C-104,160 -98,196 -66,212 C-20,238 34,236 70,210 C100,192 104,160 86,134 C60,176 -56,180 -86,134Z','#c81f37',6);scarfPat(s);
 head({mouth:'open',brow:-.8,up:1.6,open:1.45,pup:.6,ly:.5,blow:sin(t*14)*4,rim:'#ffb03b',cool:'#4ac0e0',...o.h})}
function cloud(x,y,s,col){at(x,y,s,0,()=>{sh('M-150,30 C-190,30 -196,-26 -146,-28 C-144,-76 -76,-88 -54,-54 C-30,-106 54,-100 62,-46 C108,-72 158,-34 142,2 C176,14 160,40 132,36 C40,46 -60,44 -150,30Z',col,0);line('M-120,2 C-100,-22 -70,-14 -66,6 M10,-20 C36,-50 74,-30 66,0',6,'rgba(255,200,220,.3)')})}
function sky(t,sp){rays(540,620,'#241052','#34176e',26,t*.12);c.fillStyle=lin(0,0,0,H,'rgba(20,6,60,.6)','rgba(220,40,110,.0)','rgba(255,90,60,.6)');c.fillRect(-60,-60,W+120,H+120);
 for(let i=0;i<60;i++){const y=(rnd(i)*1500-t*sp*(.2+rnd(i+.5)*.25))%1500;ell(rnd(i+.2)*W,(y+1500)%1500-60,2+rnd(i+.7)*3,2+rnd(i+.7)*3,'#ffe9b0')}
 for(let i=0;i<8;i++){const y=((rnd(i+40)*1700-t*sp*(.9+i*.07))%1700+1700)%1700-160;cloud(rnd(i+50)*W,y,.7+rnd(i+9)*.8,i%2?'#6a2a8c':'#8a3496')}}
function s_fall(t){sky(t,1100);for(let i=0;i<16;i++){const y=((rnd(i+80)*1600-t*2600)%1600+1600)%1600-150;line(`M${rnd(i+90)*W},${y} l0,150`,4,'rgba(255,225,170,.45)')}
 const F=(i,sp)=>((rnd(i+20)*1700-t*sp)%1700+1700)%1700-170;
 chai(150+sin(t*2)*20,900+sin(t*2.3)*60,1.25,t,t*2.2,0);at(925,820+sin(t*1.9)*60,.62,-t*1.5,()=>laptop(0,90,1,'rgba(255,60,60,.0)'));at(170,1180+sin(t*3)*30,1,t*3,()=>{ell(0,0,58,24,'#7a3a1c',7);line('M-6,-20 L20,0 L-6,20',9,'#ffc928')});
 for(let i=0;i<6;i++)at([90,980,300,830,60,1010][i],F(i,700+i*90),.9,t*(2+i*.3),()=>candle(0,0,80,i%3==0,1,34));
 at(545+sin(t*2.1)*26,800+sin(t*1.7)*30,.92,sin(t*1.8)*.22-.12,()=>faller(t));
 word('Aap gir jao,',540,205,140,{t,t0:20.35,align:'center'});word('toh kaun rokega?',540,1285,112,{t,t0:22.2,align:'center',fill:['#fff6d8','#ffd93b'],deep:'#7a0f4a'})}
// ---------- caught, then the poster
function s_catch(t){const v=t-25.05;sky(t,cl(1-v)*600);const hit=v>=0,b=hit?Math.exp(-v*3.2)*cos(v*13)*150*(v<.12?v/.12:1):0,y=hit?700+b:lerp(-700,700,seg(t,24.5,25.05)**1.6);
 for(const[w,q]of[[58,INK],[38,'#ff2f3a'],[9,'#ffc9a0']]){c.lineWidth=w;c.strokeStyle=q;c.beginPath();c.moveTo(-40,1070);c.bezierCurveTo(300,1070,320,1070+(hit?b*1.1+20:0),540,1070+(hit?b*1.1+20:0));c.bezierCurveTo(760,1070+(hit?b*1.1+20:0),780,1070,1120,1070);c.stroke()}
 at(540,y-60,.78,hit?0:.15,()=>faller(t+(hit?0:0),{h:hit?{mouth:'open',brow:-.6,up:1.5,open:1.4,ly:.9,pup:.7}:{}}));
 if(hit)for(let i=0;i<18;i++){const a=-Math.PI*(i+.5)/18,r=120+out(v*1.6)*620;c.globalAlpha=cl(1-v*1.2);at(540+cos(a)*r,1060+sin(a)*r*.75,1,a,()=>sh('M-34,0 L0,-9 L34,0 L0,9Z','#ffd93b',4));c.globalAlpha=1}}
function s_poster(t){const u=t-26.2,p=out(u/.8);rays(540,560,'#d9231f','#ff8a1f',32,t*.05);c.fillStyle=rad(540,540,60,760,'rgba(255,232,130,.95)','rgba(255,150,40,.25)','rgba(110,0,60,.75)');c.fillRect(0,0,W,H);
 c.save();at(770,lerp(620,455,p)+sin(t*1.2)*6,1.72,.05,()=>lalach({lx:sin(t*1.4)}));c.restore();
 c.save();c.globalAlpha=.95;dome(70,880,.95,'#8c1f5a');dome(250,930,.6,'#a82a5e');dome(1000,900,1,'#6a1a5a');c.restore();
 at(lerp(1300,880,p),800-Math.abs(sin(t*5))*8,[-.6,.6],.03,()=>bull({run:t*8}));
 at(lerp(200,365,p),lerp(760,590,p),1.36,0,()=>{at(0,0,1.0,0,()=>bust({mouth:'smile',brow:.35,up:.3,open:(t%2.7)<.12?.12:.95,lx:.3,ly:-.1,br:sin(t*2.2),rim:'#fff0a0',cool:'#d040c0',tilt:-.05}))});
 const pn=sh('M-40,905 C200,868 380,930 560,896 C760,862 900,920 1120,884 L1120,1400 L-40,1400Z','#241052',10);inside(pn,()=>{c.fillStyle=lin(0,880,0,1350,'#3a1670','#1a0a3a');c.fillRect(0,840,W,520);c.globalAlpha=.1;c.fillStyle='rgba(0,0,0,0)';c.fillRect(0,840,W,520);c.globalAlpha=1});
 const k=out((t-26.7)/.35);if(t>26.55)word('अपना सर्किट',540,1035,186,{t,t0:26.55,font:'Yatra',align:'center',rot:-.035,pop:.38,fill:['#fff6c8','#ffc928','#ff7a1f'],deep:'#a0122e',d:.09});
 if(t>26.9){const b=Math.exp(-(t-26.9)*4)*sin((t-26.9)*24)*14,e=out((t-26.9)/.35);for(const[w,q]of[[26,INK],[14,'#ff2f3a']]){c.lineWidth=w;c.strokeStyle=q;c.beginPath();c.moveTo(540-e*430,1094);c.quadraticCurveTo(540,1080+b,540+e*430,1064);c.stroke()}}
 const tx=(s,y,z,col,t0,f='Baloo')=>{const q=out((t-t0)/.4);if(t<t0)return;c.globalAlpha=q;c.font=`${z}px ${f}`;c.textAlign='center';c.fillStyle=col;c.fillText(s,540,y+(1-q)*16);c.globalAlpha=1};
 tx('APNA CIRCUIT',1156,66,'#fff3cf',27.3,'Yatra');tx('Limit pata hai. Rukna mushkil hai.',1214,44,'#ffc928',28);
 tx('Building for the Sarvam Year-End Hackathon',1274,38,'#fff3cf',29);tx('Jald aa raha hai',1322,34,'#ff9a7a',29.5);
 garland(-20,20,540,20,90,26,sin(t*2)*4);garland(540,20,1100,20,90,26,sin(t*2)*4);
 if(u<.3){c.fillStyle=`rgba(255,248,215,${1-u/.3})`;c.fillRect(0,0,W,H)}}
const CUTS=[[3.4,city],[8.4,s_room],[12.4,s_shadow],[15.4,s_zoom],[20,s_bull],[24.5,s_fall],[26.2,s_catch],[99,s_poster]];

// ---------- tapered painted limbs: every arm, finger, horn, leg and strand uses this
function crv(P,u){const n=P.length-1,x=cl(u)*n,i=Math.min(n-1,Math.floor(x)),f=x-i,a=P[Math.max(0,i-1)],b=P[i],d=P[i+1],e=P[Math.min(n,i+2)];return[0,1].map(k=>.5*(2*b[k]+(d[k]-a[k])*f+(2*a[k]-5*b[k]+4*d[k]-e[k])*f*f+(3*b[k]-a[k]-3*d[k]+e[k])*f*f*f))}
function wid(w,u){const x=cl(u)*(w.length-1),i=Math.min(w.length-2,Math.floor(x));return lerp(w[i],w[i+1],io(x-i))}
function tube(P,ws,a=-1,b=1,n=26,cap=1){const L=[],R=[];for(let i=0;i<=n;i++){const u=i/n,p=crv(P,u),q=crv(P,u+.012),z=crv(P,u-.012),dx=q[0]-z[0],dy=q[1]-z[1],m=Math.hypot(dx,dy)||1,w=wid(ws,u);L.push([p[0]-dy/m*w*b,p[1]+dx/m*w*b]);R.push([p[0]-dy/m*w*a,p[1]+dx/m*w*a])}
 const d=new Path2D();d.moveTo(...L[0]);L.forEach(p=>d.lineTo(...p));const e=L[n],g=R[n];if(cap){const t=[(e[0]+g[0])/2,(e[1]+g[1])/2],r=Math.hypot(e[0]-g[0],e[1]-g[1])/2,an=Math.atan2(e[1]-t[1],e[0]-t[0]);d.arc(t[0],t[1],r,an,an-Math.PI,true)}R.reverse().forEach(p=>d.lineTo(...p));d.closePath();return d}
function tp(P,ws,col,o={}){const p=tube(P,ws,-1,1,o.n||26,o.cap??1);if(o.ink!==0)sh(p,null,(o.ink||6)*1.75,o.ic||INK);sh(p,col);inside(p,()=>{if(o.sh){sh(tube(P,ws,o.flip?-1.2:.12,o.flip?-.12:1.2,26,0),o.sh);}if(o.hl)sh(tube(P,ws,o.flip?.55:-.82,o.flip?.82:-.55,26,0),o.hl);o.fn&&o.fn()});return p}
const lk=(x0,y0,cx,cy,x1,y1,w)=>`M${x0},${y0} Q${cx},${cy} ${x1},${y1} Q${cx+w},${cy+w} ${x0},${y0}Z`;
const SKN={a:'#d98f55',m:'#bd6f42',d:'#8f4636',l:'#eeb07a',h:'#fbd3a2'},SLV={a:'#ffb81c',d:'#e08a12',l:'#ffd45e'};
// ---------- hands: wrist at 0,0, fingers up
function hand(x,y,r,s,o={}){const S=o.skin||SKN,cu=o.curl||0,sp=o.spread??.13,k=o.long||1;at(x,y,s,r,()=>{
 const F=[[-23,-50,50],[-8,-57,59],[8,-56,55],[22,-48,43]];
 F.forEach(([bx,by,l],i)=>{const a=(i-1.4)*sp,L=l*k*(1-cu*.45),e=a+cu*(o.bend??.5);tp([[bx,by+12],[bx+sin(a)*L*.5,by-cos(a)*L*.5],[bx+sin(a)*L*.5+sin(e)*L*.5,by-cos(a)*L*.5-cos(e)*L*.5]],[10.5,9.5,o.claw?4:7],S.a,{ink:4.5,sh:S.m,ic:o.ic});
  const nx=bx+sin(a)*L*.5+sin(e)*L*.47,ny=by-cos(a)*L*.5-cos(e)*L*.47;if(o.claw)sh(`M${nx-6},${ny+6} Q${nx+sin(e)*10},${ny-34} ${nx+sin(e)*22},${ny-36} Q${nx+8},${ny-14} ${nx+6},${ny+6}Z`,'#e9d9b0',3.5);else if(!o.palm)ell(nx,ny,4.6,6,S.h,0,INK,e);if(o.ring===i){rect(bx+sin(a)*L*.3-13,by-cos(a)*L*.3-6,26,12,'#f2b92c',3.5,4);ell(bx+sin(a)*L*.3,by-cos(a)*L*.3,8,8,o.gem||'#d0223f',3)}});
 tp([[-16,-12],[-40,-30],[-50+cu*18,-62]],[15,11.5,o.claw?5:7.5],S.a,{ink:4.5,sh:S.m,flip:1,ic:o.ic});
 const p=sh('M-21,6 C-33,-14 -36,-40 -33,-54 C-24,-66 -12,-66 -8,-62 C0,-68 10,-66 14,-60 C24,-62 32,-54 32,-44 C32,-22 26,-8 21,6Z',S.a);inside(p,()=>{sh('M8,10 C20,-14 14,-40 24,-62 L44,-60 L40,10Z',S.m)});line('M-21,6 C-33,-14 -36,-40 -33,-50 M32,-44 C32,-22 26,-8 21,6',4.5,o.ic||INK);
 if(o.palm)line('M-24,-40 C-10,-28 10,-34 24,-44 M-18,-12 C-8,-22 -8,-36 -20,-44',2.6,S.d);else line('M-15,-52 l0,-7 M0,-56 l0,-7 M15,-53 l0,-6',2.6,S.d)})}
// sleeve to elbow, bare forearm, watch, hand
function armR(A,B,C2,hr,hs,o={}){const w=o.w||1;B=[lerp(B[0],(A[0]+C2[0])/2,.12),lerp(B[1],(A[1]+C2[1])/2,.12)];const m=[lerp(B[0],C2[0],.24),lerp(B[1],C2[1],.24)],a2=Math.atan2(C2[1]-B[1],C2[0]-B[0]);
 const sleeve=()=>tp([A,[lerp(A[0],B[0],.55)+(o.bx||0),lerp(A[1],B[1],.55)],B,m],[50*w,45*w,39*w,37*w],SLV.a,{sh:SLV.d,flip:o.flip,hl:SLV.l,ink:7});if(o.part==1){sleeve();return}
 tp([B,[lerp(B[0],C2[0],.55),lerp(B[1],C2[1],.55)],C2],[33*w,29*w,18*w],SKN.a,{sh:SKN.m,flip:o.flip,hl:SKN.l});hand(C2[0],C2[1],hr,hs,o);
 if(o.watch)at(lerp(B[0],C2[0],.9),lerp(B[1],C2[1],.9),w,a2+Math.PI/2,()=>{rect(-24,-8,48,16,'#5a2b1c',4,5);ell(0,0,14,14,'#f3e2b8',4);line('M0,0 L0,-8 M0,0 L6,2',2.5,INK)});
 if(!o.part)sleeve();else{const q=(u,W0)=>[[[lerp(A[0],B[0],u),lerp(A[1],B[1],u)],B,m],[W0*w,39*w,37*w]],[P1,w1]=q(.86,40),[P2,w2]=q(.7,42);sh(tube(P1,w1,-1,1,26,0),null,11);const z=tube(P2,w2,-1,1,26,0);sh(z,SLV.a);inside(z,()=>{sh(tube(P2,w2,o.flip?-1.2:.12,o.flip?-.12:1.2,26,0),SLV.d);sh(tube(P2,w2,o.flip?.55:-.82,o.flip?.82:-.55,26,0),SLV.l)})}at(m[0],m[1],w,a2,()=>{rect(-9,-40,20,80,SLV.l,5,6)});
 at(B[0],B[1],w,a2,()=>line('M-26,-20 C-12,-8 -10,8 -20,24 M-40,-10 C-30,-2 -30,6 -36,14',4,SLV.d))}
// ---------- RAJU, thirty-something
const FC='M-88,-74 C-92,-40 -92,-6 -86,26 C-82,56 -72,84 -52,108 C-38,126 -20,138 0,138 C20,138 38,126 52,108 C72,84 82,56 86,26 C92,-6 92,-40 88,-74 C82,-146 -82,-146 -88,-74Z';
const HR='M-92,14 C-100,-6 -106,-36 -102,-62 C-116,-92 -108,-132 -78,-150 C-64,-184 -16,-204 26,-192 C62,-200 98,-180 104,-146 C120,-122 116,-88 103,-62 C107,-36 100,-8 92,14 C87,0 86,-22 84,-42 C82,-62 76,-78 64,-90 C40,-82 18,-90 2,-106 C-16,-88 -42,-80 -62,-86 C-76,-74 -82,-60 -84,-42 C-86,-22 -87,0 -92,14Z';
function eye(x,o,sc=1){const w=27,h=13.5*o.open;c.save();c.translate(x,-10);c.scale(sc,1);
 sh('M-36,-2 C-24,-22 22,-24 36,-6 C30,16 -26,20 -36,-2Z','rgba(90,34,48,.5)');
 const e=new Path2D(`M${-w},3 C${-w*.55},${-h*1.35} ${w*.4},${-h*1.45} ${w},-2 C${w*.55},${h*.95} ${-w*.5},${h*1.05} ${-w},3Z`);sh(e,'#f4e6cf');
 inside(e,()=>{const lx=o.lx*11,ly=o.ly*5-1;ell(lx,ly,12.5,12.5,'#24100d');ell(lx,ly,10.6,10.6,rad(lx,ly+4,1,11,'#a5602b','#42200f'));ell(lx,ly,5.2*(o.pup||1),5.2*(o.pup||1),'#0b0408');if(o.glint){c.save();c.beginPath();c.arc(lx,ly,10.6,0,TAU);c.clip();c.fillStyle=o.glint;[[-8,-1,8],[-3,2,8],[2,5,7]].forEach(([a,b,q])=>c.fillRect(lx+a,ly+b-2,3.4,q));c.restore()}ell(lx+4,ly-5,3,3,'#fff');c.fillStyle='rgba(50,14,40,.42)';c.fillRect(-w,-40,w*2,40-h*.42);if(o.red)line(`M${-w},4 L${-w+12},2 M${w},0 L${w-11},3 M${w-2},2 L${w-9},7`,1.4,'#c2453f')});
 sh(`M${-w-3},5 C${-w*.6},${-h*1.5-3} ${w*.45},${-h*1.6-4} ${w+5},-3 C${w*.5},${-h*1.25+1} ${-w*.5},${-h*1.15+1} ${-w-3},5Z`,INK);
 line(`M${-w*.86},${-h*1.05-7} C${-w*.4},${-h*1.5-9} ${w*.4},${-h*1.5-10} ${w*.95},${-h*.9-6}`,2.6,SKN.d);line(`M${-w*.7},${h*.75+3} C${-w*.2},${h+6} ${w*.4},${h+5} ${w*.85},${h*.6+3}`,2.6,SKN.d);if(o.tired)line(`M${-w*.6},${h+11} C0,${h+17} ${w*.5},${h+14} ${w*.9},${h+7}`,2.4,'rgba(100,40,56,.7)');c.restore()}
function head(o={}){o={open:1,lx:0,ly:0,brow:0,up:0,mouth:'flat',sweat:0,blow:0,rim:'#ffd27a',cool:'#35a5a0',lw:6,turn:0,...o};const L=o.lw,T=o.turn,S=SKN;
 for(const s of[-1,1]){const v=1-s*T*.55;at(s*88-T*9,0,[s*v,1],0,()=>{sh('M-6,-30 C10,-44 24,-30 20,-4 C17,18 8,36 -6,32Z',s>0?S.m:S.a,L);line('M2,-20 C14,-26 15,-8 9,6 M3,-6 C8,-8 8,4 3,12',3,S.d)})}
 const f=sh(FC,S.a);inside(f,()=>{
  sh('M100,-150 L100,150 L-6,150 C24,134 40,112 42,88 C54,70 52,52 44,42 C62,30 70,12 60,-2 C68,-24 64,-52 48,-74 C40,-92 30,-104 20,-110Z',S.m);
  sh('M100,-150 L100,150 L30,150 C58,122 70,88 70,60 C80,30 80,-10 74,-40 C70,-70 60,-90 50,-104Z',S.d);
  sh('M-100,-140 L-68,-140 C-80,-90 -80,-30 -76,10 C-72,50 -58,86 -38,112 L-100,130Z',S.l);
  sh('M-70,30 C-56,20 -40,24 -32,36 C-42,56 -58,60 -66,54Z',S.l);sh('M-70,56 C-52,64 -42,80 -40,100 L-70,100Z','rgba(111,50,56,.35)');
  sh('M-58,-84 C-34,-100 -8,-100 6,-94 C-10,-76 -40,-70 -58,-84Z',S.l);
  // beard shadow
  sh('M-94,16 C-80,30 -74,58 -58,66 C-34,54 -16,56 0,58 C18,56 36,54 58,66 C74,58 80,30 94,16 L94,150 L-94,150Z','rgba(44,26,48,.42)');
  c.fillStyle='rgba(28,14,34,.55)';c.lineCap='round';for(let i=0;i<230;i++){const a=.12+rnd(i+3)*(Math.PI-.24),r=54+rnd(i+77)*36,x=cos(a)*r,y=52+sin(a)*r;if(Math.abs(x)<34&&y<108)continue;line(`M${x},${y} l${cos(a)*2-.6},${2.6}`,.95,'rgba(24,12,30,.6)')}
  c.globalAlpha=.13;c.fillStyle='rgba(0,0,0,0)';c.fill(new Path2D('M100,-140 L100,150 L10,150 C44,112 52,72 50,42 C66,20 66,-40 40,-90Z'));c.globalAlpha=1;
  c.save();c.globalAlpha=.85;line('M91,-50 C93,-6 88,30 84,44 C78,74 64,98 48,114',7,o.cool);line('M-91,-50 C-93,-6 -88,30 -84,44 C-78,74 -64,98 -50,112',6,o.rim);c.restore()});
 sh(f,null,L);
 c.save();c.translate(T*13,0);
 eye(-39+T*2,o,1+T*.1);eye(39-T*2,o,1-T*.14);
 for(const s of[-1,1])at(s*39,-38-o.up*8,[s*(1-s*T*.12),1],-o.brow*.36*s,()=>{sh('M-34,8 C-32,-6 -12,-15 12,-13 C28,-11 40,-4 45,4 C30,-2 14,-3 -4,0 C-18,3 -28,12 -34,8Z',INK);line('M-28,4 L-20,-7 M-18,1 L-8,-10 M-6,-1 L4,-11 M8,-2 L18,-10',2,'#4a3550')});
 if(o.brow>.3)line('M-7,-44 C-3,-36 -4,-28 -8,-22 M7,-44 C3,-36 4,-28 8,-22',3.4,S.d);if(Math.abs(o.up)>.9)line('M-40,-76 C-20,-82 -8,-78 0,-76 C10,-80 26,-82 40,-75 M-28,-90 C-10,-95 12,-94 28,-89',2.8,'rgba(111,50,56,.7)');
 // nose
 c.save();c.translate(T*8,0);sh('M4,-26 C8,-4 14,14 24,30 C28,42 18,50 4,50 C10,42 8,30 4,18 C0,4 2,-14 4,-26Z',S.d);sh('M-7,-22 C-3,-6 -4,14 -9,32 C-4,40 4,40 6,30 C3,12 2,-8 2,-24Z',S.l);ell(-2,31,7,5,S.h);line('M-22,30 C-27,40 -21,49 -12,45 C-6,52 6,52 12,46 C22,49 27,40 22,30',4,'#4b1f28');sh('M-16,44 C-12,39 -7,41 -5,46Z',INK);sh('M7,46 C10,41 15,40 18,44Z',INK);c.restore();
 line(`M${-27},44 C-38,54 -44,64 -46,76`,3,'rgba(90,36,46,.75)');line('M27,44 C38,54 44,64 46,76',3,'rgba(90,36,46,.75)');
 c.save();c.translate(T*4,0);const m=o.mouth;
 if(m=='smile'){const p=sh('M-33,79 C-14,85 14,85 36,75 C28,101 -18,104 -33,79Z','#42101c',4);inside(p,()=>sh('M-36,74 L38,70 L30,88 C10,92 -14,92 -28,88Z','#efe2cb'));line('M-16,106 C-4,110 8,110 20,104',3,S.d);line('M-38,74 C-42,78 -42,82 -39,86 M41,70 C45,74 45,80 42,83',3,S.d)}
 else if(m=='open'){const p=sh('M-23,84 C-18,72 20,72 25,84 C29,118 -25,120 -23,84Z','#360a16',4.5);inside(p,()=>{sh('M-24,70 L26,70 L22,83 L-20,83Z','#efe2cb');ell(2,117,18,11,'#a83a48')});line('M-12,126 C-2,129 8,129 16,125',3,S.d)}
 else if(m=='grit'){const p=sh('M-34,82 C-16,77 18,77 36,82 C34,100 18,104 0,104 C-18,104 -32,100 -34,82Z','#eadcc2',4.5);inside(p,()=>{sh('M-40,76 L40,76 L36,84 L-36,84Z','rgba(40,10,30,.5)');line('M-36,93 C-10,95 12,95 38,93',2.6,'#6a3f3c');line('M-22,78 L-21,104 M-11,78 L-11,105 M0,78 L0,105 M11,78 L11,105 M22,78 L21,104',1.8,'#8d6a5c')});line('M-40,78 C-46,86 -44,98 -38,104 M42,78 C48,86 46,98 40,104',3,S.d)}
 else if(m=='sad'){sh('M-25,92 C-12,82 14,82 27,93 C12,90 -10,90 -25,92Z','#5a1c28',3);line('M-13,102 C-4,99 8,99 15,102',3.4,S.d)}
 else{line('M-26,87 C-10,90 12,90 29,84',5,'#5a1c28');line('M-12,99 C-2,102 8,102 15,98',3.4,S.d)}
 sh('M0,57 C-10,50 -28,54 -40,66 C-46,72 -50,80 -55,83 C-40,86 -20,80 0,74 C20,80 40,85 55,81 C50,78 46,70 40,65 C28,53 10,50 0,57Z',o.hc||'#160b1f',o.hc?3:0);line('M-10,59 L-20,75 M-22,60 L-34,77 M10,59 L20,75 M22,60 L34,76 M0,60 L0,71',1.8,'#5a4a72');c.restore();c.restore();
 // hair
 at(o.blow*1.6-T*4,0,1,0,()=>{const h=sh(HR,o.hc||'#140c22',L);inside(h,()=>{if(o.hc)return;for(const[d,q]of[[lk(4,-108,-50,-186,-104,-100,30),'#2f2550'],[lk(0,-112,-30,-206,-92,-140,20),'#4a3f7c'],[lk(6,-112,16,-206,70,-184,26),'#2f2550'],[lk(10,-112,56,-190,106,-128,28),'#2f2550'],[lk(14,-108,70,-160,104,-92,18),'#4a3f7c'],[lk(-10,-104,-60,-150,-98,-60,14),'#2f2550'],[lk(-96,-60,-100,-30,-93,4,6),'#4a3f7c'],[lk(98,-60,100,-30,93,4,-6),'#2f2550']])sh(d,q)});
  const b=o.blow*5;for(const[P,w]of[[[[0,-104],[-26,-98],[-34+b,-72],[-26+b,-60]],[9,8,4,1]],[[[10,-106],[-4,-94],[-10+b,-78]],[7,5,1]],[[[-20,-186],[-2,-203],[20-b,-206]],[8,6,1]]])tp(P,w,'#140c22',{ink:2})});
 if(o.sweat)for(const[x,y,q]of[[-70,-56,0],[66,-44,.4],[-62,40,.7],[56,60,.2],[-20,-84,.55]]){const u=(o.sweat+q)%1;c.globalAlpha=1-u*.7;at(x,y+u*44,.62+u*.25,0,()=>{sh('M0,-15 C6,-4 9,2 9,7 A9,9 0 0 1 -9,7 C-9,2 -6,-4 0,-15Z','#cdeef0',2.2,'#3a5a78');ell(-3,6,2.2,4,'#fff')});c.globalAlpha=1}}
function checks(p,r=0){inside(p,()=>{c.save();c.rotate(r);for(let i=-26;i<26;i++){c.strokeStyle=i%3?'rgba(255,232,196,.35)':'rgba(255,232,196,.8)';c.lineWidth=i%3?2:4.5;c.beginPath();c.moveTo(i*19,-700);c.lineTo(i*19,900);c.moveTo(-700,i*19);c.lineTo(700,i*19);c.stroke()}c.restore()})}
function gamcha(ends=1){if(ends){const e=sh('M34,206 C50,248 40,306 52,372 L110,362 C98,306 106,250 90,196Z','#b41c33',6);checks(e,.06);inside(e,()=>sh('M84,190 C98,250 92,310 104,366 L130,360 L120,190Z','rgba(60,0,40,.5)'));for(let i=0;i<6;i++)line(`M${56+i*10},370 l${sin(i)*2},18`,4,'#b41c33')}
 const s=sh('M-70,128 C-96,142 -112,170 -98,192 C-60,222 -20,240 6,240 C40,238 84,216 100,190 C112,168 94,142 70,128 C52,168 -50,170 -70,128Z','#b41c33',6);checks(s,.35);inside(s,()=>{sh('M-108,196 C-60,214 0,214 104,160 L110,260 L-110,260Z','rgba(60,0,40,.42)')});line('M-88,166 C-50,204 20,212 84,170 M-60,152 C-30,186 30,190 66,150 M-30,226 C0,226 30,220 54,206',3.6,'rgba(50,0,34,.75)')}
function bust(o={}){const br=o.br||0;at(0,br*3,1,0,()=>{
 const d='M-206,470 C-214,330 -208,226 -156,196 C-118,178 -76,172 -44,152 L44,152 C76,172 118,178 156,196 C208,226 214,330 206,470Z',b=sh(d,SLV.a);
 inside(b,()=>{sh('M36,150 C96,220 118,320 104,480 L240,480 L240,170Z',SLV.d);sh('M-214,470 C-216,330 -206,232 -150,200 L-128,210 C-176,250 -184,340 -180,470Z',SLV.l);c.globalAlpha=.16;c.fillStyle='rgba(0,0,0,0)';c.fillRect(20,150,220,330);c.globalAlpha=1;
  line('M-128,240 C-100,290 -96,350 -110,420 M-70,300 C-60,340 -64,380 -76,420 M132,240 C104,290 108,350 122,420 M-150,300 C-140,330 -140,360 -148,390',4.5,'#8f4a1e');
  line('M-150,300 l66,0 l0,62 l-33,16 l-33,-16Z',4.5,'#8f4a1e');rect(-122,272,9,44,'#2a5fb0',3,3);rect(-124,268,13,12,'#dfe6f2',3,3)});sh(b,null,7);
 const n=sh('M-44,86 L-46,164 C-24,204 24,204 46,164 L44,86Z',SKN.a,6);inside(n,()=>{sh('M-60,96 C-20,160 40,150 60,84 L60,220 L10,220 C16,190 -10,166 -60,140Z',SKN.d);line('M-6,150 C-2,164 -2,176 -8,186 M12,150 C8,164 8,176 14,186',4,SKN.d)});
 line('M2,210 L4,470',5,INK);for(const y of[290,360,430]){ell(-10,y,6,6,'#f6e6c0',3);ell(-10,y,1.6,1.6,INK)}
 for(const s of[-1,1])at(0,0,[s,1],0,()=>sh('M44,150 C60,160 82,172 92,190 L60,236 C44,220 26,206 14,204Z',s>0?SLV.d:SLV.l,6));gamcha()});
 at(0,-22,1.24,o.tilt||0,()=>head(o))}
// ---------- LALACH
const LS={a:'#4a1c74',m:'#33104f',d:'#1d0833',l:'#8a3aa8',h:'#c55bc4'};
function lalach(o={}){const g=o.glow??1,rm='#e04a9c';
 const cp=sh('M-300,520 C-330,300 -300,60 -196,-96 C-186,20 -150,110 -70,176 L70,176 C150,110 186,20 196,-96 C300,60 330,300 300,520Z','#8c1240',7);inside(cp,()=>{for(let i=-7;i<8;i++)line(`M${i*16},190 C${i*36},120 ${i*40},20 ${i*44},-120`,5,'rgba(40,0,30,.55)');sh('M40,520 C200,300 260,100 200,-110 L340,-110 L340,520Z','rgba(30,0,40,.5)')});line('M-196,-92 C-298,64 -326,300 -298,520 M196,-92 C298,64 326,300 298,520',12,INK);line('M-196,-92 C-298,64 -326,300 -298,520 M196,-92 C298,64 326,300 298,520',6,'#f2b92c');
 const bd=sh('M-300,540 C-300,360 -230,226 -110,190 L-50,150 L50,150 L110,190 C230,226 300,360 300,540Z',LS.m,7);inside(bd,()=>{sh('M30,150 C130,240 180,380 150,560 L320,560 L320,150Z',LS.d);for(let i=0;i<13;i++){const u=i/12,x=lerp(-130,130,u),y=206+sin(u*Math.PI)*104;ell(x,y,13,13,i==6?'#d0223f':'#f2b92c',4)}});
 for(const s of[-1,1]){tp([[s*58,-128],[s*112,-168],[s*132,-226],[s*104,-284]],[25,20,13,2],'#c9a56a',{sh:'#6b3f3a',flip:s<0,ink:6});for(let i=0;i<4;i++){const p=crv([[s*58,-128],[s*112,-168],[s*132,-226],[s*104,-284]],.24+i*.15);ell(p[0],p[1],18-i*4,4,'rgba(80,40,40,.55)',0,INK,-s*(.9+i*.25))}}
 for(const s of[-1,1])at(s*84,-6,[s,1],0,()=>{sh('M-6,-26 C20,-44 48,-70 66,-78 C62,-40 40,10 -4,34Z',s>0?LS.m:LS.a,6);sh('M6,-18 C22,-32 38,-46 50,-54 C44,-28 28,0 8,14Z',LS.d);ell(14,36,12,14,null,6,'#f2b92c')});
 const F='M-86,-80 C-94,-40 -92,0 -80,34 C-72,70 -50,104 -28,132 C-14,152 14,152 28,132 C50,104 72,70 80,34 C92,0 94,-40 86,-80 C78,-150 -78,-150 -86,-80Z',f=sh(F,LS.a);
 inside(f,()=>{sh('M100,-150 L100,160 L0,160 C30,120 34,90 28,70 C52,50 60,30 48,10 C66,-20 56,-60 36,-90Z',LS.m);sh('M100,-150 L100,160 L36,160 C64,110 70,60 66,30 C80,-20 70,-70 54,-100Z',LS.d);sh('M-88,20 C-66,20 -44,34 -34,56 C-50,64 -62,80 -56,110 L-100,110Z',LS.m);sh('M-84,-6 C-64,4 -46,12 -32,30 C-52,34 -72,28 -84,16Z',LS.l);sh('M-60,-96 C-30,-112 0,-108 14,-100 C-6,-84 -38,-80 -60,-96Z',LS.l);
  sh('M-90,-40 C-50,-50 -20,-34 0,-24 C20,-34 50,-50 90,-40 C70,10 24,10 0,-4 C-24,10 -70,10 -90,-40Z',LS.d);line('M-90,-50 C-94,0 -76,60 -30,128',7,rm);line('M88,-50 C92,0 78,50 50,96',6,'#ff8a3c')});sh(f,null,7);
 sh('M5,-26 C10,0 26,16 26,36 C22,50 10,58 0,60 C6,40 4,10 5,-26Z',LS.d);sh('M-6,-24 C-2,0 -8,24 -10,40 C-4,50 4,50 6,40 C2,16 2,0 2,-24Z',LS.l);line('M-22,34 C-28,46 -18,52 -10,48 C-4,58 4,60 10,49 C20,52 28,46 22,34',4,INK);
 sh('M-90,-20 C-104,-70 -92,-140 -40,-160 C-10,-172 20,-172 44,-160 C94,-140 104,-70 90,-20 C84,-60 70,-92 44,-104 L0,-78 L-44,-104 C-70,-92 -84,-60 -90,-20Z','#0f0519',5);sh(lk(-10,-90,-60,-150,-88,-60,12),'#3b1c5c');sh(lk(10,-90,50,-160,86,-70,10),'#2a1244');
 if(g>0){c.save();c.globalAlpha=g;c.shadowColor='#ff5a1f';c.shadowBlur=34;for(const s of[-1,1])at(s*40,-18,[s,1],0,()=>{const e=sh('M-28,12 C-16,-4 8,-16 32,-16 C28,4 4,18 -28,12Z','#ffcf33');c.shadowBlur=0;inside(e,()=>{ell(4+o.lx*s*7,-1,8,14,'#e2571a');ell(4+o.lx*s*7,-1,3.4,13,'#26040c')});c.shadowBlur=34});c.shadowBlur=0;
  for(const s of[-1,1])at(s*40,-44,[s,1],-.42*s,()=>sh('M-34,12 C-26,-8 8,-22 50,-22 C30,-12 14,-2 -6,6 C-18,10 -28,18 -34,12Z','#0f0519'));line('M-6,-46 C-2,-38 -3,-30 -7,-24 M6,-46 C2,-38 3,-30 7,-24',4,LS.d);
  const m=sh('M-52,76 C-26,92 26,92 54,72 C46,118 -40,120 -52,76Z','#2a0414',5);inside(m,()=>{sh('M-56,70 L58,66 L48,94 C20,104 -20,104 -44,96Z','#efe0b4');sh('M12,70 L27,70 L26,102 L13,102Z','#f2b92c');line('M-40,74 L-37,104 M-26,78 L-25,104 M-12,80 L-12,106 M0,80 L0,106 M12,78 L12,106 M27,76 L26,104 M40,72 L37,102',2.4,'#7a4a4a')});line('M-58,66 C-66,74 -66,84 -60,92 M60,62 C68,70 68,80 62,88',4,LS.d);c.restore()}
 for(const s of[-1,1]){const P=[[0,64],[s*34,56],[s*72,74],[s*108,66],[s*116,36],[s*96,28],[s*94,44]];tp(P,[11,16,13,8,5,3.5,1.5],'#0f0519',{ink:4,ic:rm,n:44});tp(P,[8,13,10,5,3,2,1],'#0f0519',{ink:0,n:44})}
 sh('M-14,122 C-8,116 8,116 14,122 C14,150 8,176 -4,196 C-2,176 -12,150 -14,122Z','#0f0519',4,rm)}
const LH={a:'#8246ab',m:'#55257d',d:'#33104f',l:'#c55bc4',h:'#e9d9b0'};
function grip(t,q,y,front){for(const s of[-1,1]){const e=(1-q)*260,X=540,w=u=>X+s*(u+e);
 if(!front){tp([[w(300),y+176],[w(400),y+60],[X+s*250,y-10]],[50,62,66],'#3d1560',{sh:LS.d,flip:s>0,ink:6,ic:'#14061f'});tp([[w(300),y+178],[w(220),y+168],[w(150),y+176]],[34,46,44],LH.a,{sh:LH.m,flip:s<0});
  at(w(290),y+176,1,s*.12,()=>{rect(-15,-62,34,124,'#a5184c',6,4);line('M2,-52 L2,52',7,'#f2b92c')})}
 else for(let i=3;i>=0;i--){const x=w(110+i*31),d=sin(t*6+i*.8)*4,yy=y+160+[4,0,6,20][i],T=[x-s*16,yy+74+d-[8,0,2,12][i]];tp([[x+s*26,yy+14],[x+s*12,yy-8],[x-s*8,yy+8],[x-s*15,yy+42],T],[15,16,15,13,8],LH.a,{sh:LH.m,flip:s<0,ink:4,hl:LH.l});
  line(`M${x-s*18},${yy+18} l${s*16},-7`,3,LH.d);sh(`M${T[0]-8},${T[1]-6} Q${T[0]-s*2},${T[1]+26} ${T[0]-s*9},${T[1]+36} Q${T[0]+s*12},${T[1]+18} ${T[0]+8},${T[1]-6}Z`,LH.h,3.5);if(i==1){rect(x-s*8-17,yy+3,34,13,'#f2b92c',3.5,4);ell(x-s*8,yy+9,10,10,'#d0223f',3.5)}}}}
// ---------- props
function laptop(x,y,s,glow){at(x,y,s,0,()=>{c.save();c.globalAlpha=.5;c.fillStyle=rad(0,-150,20,420,glow,'rgba(0,0,0,0)');c.fillRect(-450,-520,900,560);c.restore();
 const p=sh('M-176,-206 C-176,-214 -170,-218 -162,-218 L162,-218 C170,-218 176,-214 176,-206 L190,0 L-190,0Z','#8d97ab',7);inside(p,()=>{sh('M60,-230 L230,-230 L230,10 L110,10Z','#5b6684');sh('M-190,-230 L-120,-230 L-150,10 L-210,10Z','#c3cbd8');line('M-178,-208 L178,-208',5,'#dfe5ee')});
 at(0,-112,1,0,()=>{sh('M-26,18 L-6,-10 L8,6 L28,-22',null,9,'#dfe5ee')});
 at(-112,-52,1,-.14,()=>{rect(-36,-22,72,44,'#f2b92c',4,6);c.font='22px Yatra';c.textAlign='center';c.fillStyle='#8c1240';c.fillText('चाय',0,8)});at(112,-160,1,.2,()=>{ell(0,0,24,24,'#d0223f',4);for(let i=0;i<8;i++)at(0,0,1,i*TAU/8,()=>sh('M-4,-20 L4,-20 L0,-9Z','#f6e6c0'))});at(116,-46,1,-.1,()=>sh('M0,-20 L6,-6 L21,-6 L9,3 L14,18 L0,9 L-14,18 L-9,3 L-21,-6 L-6,-6Z','#1f9d8f',4));
 rect(-206,-6,412,18,'#6c7690',6,8);rect(-206,6,412,12,'#454e68',5,6)})}
function mouseP(x,y){at(x,y,1,0,()=>{line('M0,-20 C10,-60 -60,-70 -110,-50',5,INK);sh('M-24,-16 C-24,-42 24,-42 24,-16 L24,14 C24,34 -24,34 -24,14Z','#3a4260',5)})}
function clock(x,y,t){at(x,y,1,0,()=>{ell(0,0,64,64,'#7a3a1c',7);ell(0,0,50,50,'#f8ecce',5);for(let i=0;i<12;i++)at(0,0,1,i*TAU/12,()=>rect(-2,-46,4,i%3?7:12,INK));line('M0,0 L-20,-15',7,INK);at(0,0,1,TAU*20.4/60,()=>line('M0,6 L0,-36',5,INK));at(0,0,1,Math.floor(t)*TAU/60,()=>line('M0,10 L0,-40',2.5,'#d0223f'));ell(0,0,5,5,'#d0223f',2)})}
function nimbu(x,y,t){at(x,y,1,sin(t*1.8)*.08,()=>{line('M0,-40 L0,128',4,INK);for(let i=0;i<6;i++)tp([[0,i*13+30],[i%2?20:-20,i*13+36],[i%2?34:-34,i*13+54]],[6,6,1],'#2c8f4a',{ink:4,sh:'#185a38'});ell(0,16,19,16,'#f4d02e',5);ell(-5,11,5,4,'#fff3a0');sh('M-8,112 L8,112 L10,130 L-10,130Z',INK)})}
function plant(x,y,t){at(x,y,1,0,()=>{for(let i=0;i<7;i++){const a=(i-3)*.36+sin(t+i)*.03;tp([[0,-40],[sin(a)*50,-40-cos(a)*60],[sin(a)*110,-40-cos(a)*92+Math.abs(a)*30]],[5,15,1],i%2?'#2c8f4a':'#1f7350',{ink:5,sh:'#124a3c'})}sh('M-38,-44 L38,-44 L28,20 L-28,20Z','#b5532c',6);sh('M10,-44 L38,-44 L28,20 L14,20Z','#7a2f28');rect(-44,-54,88,16,'#d06c3a',5,4)})}
function fan(t){at(540,-14,1,0,()=>{rect(-6,0,12,62,'#d8c9a0',5);for(let i=0;i<3;i++){const a=t*7+i*TAU/3,C=cos(a),S2=sin(a);const p=sh(`M${C*40-S2*4},${82+S2*5-8} L${C*350-S2*30},${82+S2*40-12} L${C*356+S2*30},${82+S2*40+10} L${C*40+S2*4},${82+S2*5+8}Z`,S2>0?'#e6d3a2':'#b99a68',5);inside(p,()=>line(`M${C*60},${84+S2*6} L${C*340},${86+S2*40}`,4,'rgba(120,70,40,.6)'))}sh('M-52,72 C-50,54 50,54 52,72 L44,96 C30,110 -30,110 -44,96Z','#f0e0b4',6);sh('M12,60 C40,60 52,66 52,72 L44,96 C36,104 26,106 14,107Z','#b99a68');line('M-46,84 L46,84',4,'#8c1240')})}
function room(t,dark,red){c.fillStyle=lin(0,0,0,1100,'#8fdcf2','#62c3e6');c.fillRect(-300,-300,W+600,H+600);
 for(let i=0;i<9;i++){sh(`M${-20+i*140},40 l${30+rnd(i)*40},8 l${-10-rnd(i+5)*20},${18+rnd(i+2)*20} l-40,-6Z`,'rgba(255,240,200,.05)')}
 c.fillStyle='#3f97cf';c.fillRect(-300,830,W+600,400);c.fillStyle='#f2b92c';c.fillRect(-300,822,W+600,9);for(let i=0;i<24;i++)sh(`M${i*50-20},831 q25,30 50,0Z`,'rgba(242,185,44,.55)');
 // window with view, bars and curtains
 const w=sh('M44,760 L44,470 C44,408 116,398 162,352 C208,398 280,408 280,470 L280,760Z','#ff9b4a',10);inside(w,()=>{c.fillStyle=dark>.4?lin(0,350,0,760,'#2c0f4a','#a8264f'):lin(0,350,0,760,'#3fb4f0','#d8f4ff');c.fillRect(20,340,290,430);ell(196,500,40,40,dark>.4?'#ff5a3a':'#ffe04a');ell(90,790,120,110,'#5cc04a',5);ell(250,800,130,100,'#7fd65a',5);tree(120,740,.55,t);c.fillStyle='rgba(20,10,40,.18)';c.fillRect(20,340,290,60)});for(const x of[90,126,162,198,234])line(`M${x},${x==162?356:400} L${x},760`,5,INK);line('M44,560 L280,560',6,INK);sh('M44,760 L44,470 C44,408 116,398 162,352 C208,398 280,408 280,470 L280,760Z',null,9,'#7a3a1c');rect(22,754,282,26,'#a3552a',7,4);
 line('M0,336 L330,336',14,INK);line('M0,336 L330,336',7,'#d8a43a');for(const s of[-1,1]){const x=162+s*150,q=sin(t*1.3+s)*5;const p=sh(`M${x-s*14},340 L${x-s*84},340 C${x-s*70},470 ${x-s*(40)+q},560 ${x-s*18},610 C${x-s*30+q},680 ${x-s*46+q},740 ${x-s*50+q},800 L${x+s*30},800 L${x+s*30},340Z`,'#ff8a3c',6);inside(p,()=>{for(let i=0;i<5;i++)line(`M${x-s*(72-i*20)},340 C${x-s*(58-i*16)},480 ${x-s*(30-i*8)},560 ${x-s*(14-i*6)},610 C${x-s*(26-i*12)},680 ${x-s*(38-i*16)},740 ${x-s*(42-i*18)},800`,5,i%2?'rgba(200,60,20,.5)':'rgba(255,230,150,.5)')});rect(x-30,600,52,16,'#f2b92c',4,6)}
 nimbu(762,560,t);at(352,676,.62,0,()=>clock(0,0,t));
 // frame, tube light, shelf
 rect(842,396,184,226,'#c98a2b',8,5);rect(860,414,148,190,'#fbe7bd',5);inside(new Path2D('M860,414h148v190h-148Z'),()=>{c.fillStyle=lin(0,414,0,604,'#ffc65a','#f0643a');c.fillRect(850,404,170,210);for(let i=0;i<18;i++)at(934,570,1,i*TAU/18,()=>sh('M-7,0 L7,0 L0,-170Z','rgba(255,240,180,.35)'));ell(934,560,44,44,'#c81f37',5);sh('M850,570 L890,530 L920,560 L960,516 L1020,574 L1020,610 L850,610Z','#5a2a68',5)});garland(840,392,1028,392,46,11,sin(t*2)*3);
 rect(798,742,290,20,'#8a4322',6);sh('M820,762 l0,30 l26,-30Z M1040,762 l0,30 l-26,-30Z','#5f2a1c',5);
 [[812,74,24,'#a5213c'],[838,92,22,'#d8951f'],[862,66,26,'#1f7350'],[890,84,20,'#4a3f7c']].forEach(([x,h,wd,q])=>{rect(x,742-h,wd,h,q,5,2);rect(x+3,742-h+12,wd-6,6,'#f6e6c0')});
 at(976,742,1,0,()=>{rect(-52,-66,104,64,'#7a3a1c',6,8);ell(-22,-34,19,19,'#d8c9a0',4);for(let i=0;i<4;i++)line(`M-34,${-44+i*7} L-10,${-44+i*7}`,2.4,INK);rect(8,-54,34,14,'#f8ecce',3,3);ell(16,-22,7,7,'#f2b92c',3);ell(35,-22,7,7,'#f2b92c',3);line('M38,-66 L62,-118',5,INK)});
 if(dark>0){c.save();c.globalCompositeOperation='multiply';c.fillStyle=`rgba(62,24,110,${dark})`;c.fillRect(-300,-300,W+600,H+600);c.restore();c.fillStyle=rad(540,960,40,760,`rgba(255,40,50,${.45*red})`,'rgba(255,30,60,0)');c.fillRect(-300,-300,W+600,H+600)}}
function desk(t,glow,jolt=0,front){const p=rect(-60,1130,W+120,330,'#8f4526',8);inside(p,()=>{c.fillStyle=lin(0,1130,0,1350,'#d98a48','#a85a30');c.fillRect(-60,1130,1300,330);for(let i=0;i<9;i++)line(`M-60,${1158+i*28} C250,${1144+i*30} 620,${1180+i*26} 1200,${1152+i*30}`,3.5,'rgba(70,20,20,.5)');for(const[x,y]of[[150,1290],[860,1300]]){ell(x,y,34,9,null,3.5,'rgba(70,20,20,.55)');ell(x,y,18,4,null,3,'rgba(70,20,20,.55)')}c.fillStyle='#f7c07a';c.fillRect(-60,1130,1300,9)});
 at(98,1140,.95,0,()=>plant(0,0,t));
 at(228,1232,1,-.1,()=>{sh('M-92,-30 L80,-36 L104,30 L-100,36Z','#f3e4bf',6);line('M-4,-32 L2,34',4,'#b99a68');line('M-78,-14 L-18,-16 M-80,2 L-16,0 M-82,18 L-16,16',3,'#6c7690');for(let i=0;i<5;i++)rect(20+i*14,-14+[0,6,-4,8,14][i],8,16,i>2?'#d0223f':'#1f9d62',2.5);line('M60,30 L118,-8',11,INK);line('M61,29 L116,-7',6,'#f2b92c')});
 laptop(540,1196,.93,glow);chai(968,1158-jolt*26,1.02,t,jolt*.14*sin(t*50));at(868,1238,1,0,()=>{ell(0,6,72,19,'#d9dee8',6);ell(0,2,48,11,'#b3bccb');for(const[x,y,r]of[[-18,-4,.1],[14,-8,-.2],[0,-16,.05]])at(x,y,1,r,()=>{rect(-26,-9,52,18,'#d9994a',4,5);line('M-14,0 l0,0 M0,0 l0,0 M14,0 l0,0',4,'#7a3a1c')})})}
const mixP=(a,b,k)=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k)];
function rajuArms(t,k,y,part){for(const s of[-1,1]){const X=540,A=[X+s*180,y+268],B=mixP([X+s*286,y+378],[X+s*338,y+118],k),C2=mixP(s>0?[X+250,1172]:[X-222,1178],[X+s*186,y-118],k);
 armR(A,B,C2,lerp(s>0?-.55:.45,-s*.95,k),[s*lerp(1,1.12,k),lerp(.82,1.12,k)],{watch:s<0,flip:s<0,part,curl:lerp(.35,.18,k),bend:s*.4,spread:lerp(.08,.17,k),w:1.05})}}
function s_room(t){const l1=t>4.9,l2=t>6.5,j=Math.exp(-Math.max(0,l2?t-6.5:l1?t-4.9:9)*7)*(l1?1:0),bad=l2?1:l1?.5:0;const z=1.02+seg(t,3.4,8.4)*.08;
 c.save();c.translate(540+sin(t*70)*j*14,700);c.scale(z,z);c.translate(-540,-700);room(t,bad*.35,bad*.8);fan(t);
 for(let i=0;i<13;i++){const T=i<9?3.5+i*.13:i==9?4.9:i==10?5.6:i==11?6.5:7.3,k=back((t-T)/.25);if(t>T)candle(110+i*72,430+CAND[i][1]*.72,CAND[i][0],CAND[i][2],k,i==9||i==11?46:32)}
 const y=736+sin(t*2.4)*3+j*16,k=l2?back((t-6.62)/.45):0;rajuArms(t,k,y,1);at(540,y,1.24,sin(t*1.6)*.01,()=>bust(l2?{mouth:'open',brow:-.6,up:1.3,open:1.5,pup:.7,ly:.3,red:1,tired:1,sweat:t*.8%1+.01,rim:'#ff6a5a',tilt:.03,turn:sin(t*2)*.12}:l1?{mouth:'sad',brow:.25,up:.1,open:1.05,ly:.55,rim:'#ff8a6a',tired:1,turn:.22,tilt:-.03,sweat:t>5.7?t*.7%1+.01:0}:{mouth:'smile',ly:.45,lx:sin(t*2)*.25,up:.9,brow:-.25,open:(t%2.3)<.12?.12:.95,rim:'#9ff0b0',turn:.28,tilt:.03}));
 desk(t,l1?'rgba(255,50,50,.95)':'rgba(120,255,160,.9)',j);mouseP(796,1186);rajuArms(t,k,y,2);c.restore();
 if(l1&&!l2)word('Ek loss.',540,250,150,{t,t0:4.95,align:'center',fill:['#ffe9d0','#ff6a4a']});if(l2)word('Do loss.',540,260,180,{t,t0:6.55,align:'center',fill:['#fff0c0','#ff3b3b'],deep:'#4a0a30'});
 if(!l1)word('Subah 10:20',540,240,128,{t,t0:3.6,align:'center'})}
function s_shadow(t){const u=t-8.4,g=io(seg(t,8.6,10.6)),z=1.04+u*.02;c.save();c.translate(540+sin(t*1.3)*6,700);c.scale(z,z);c.translate(-540,-700);room(t,.84,1);
 at(540+sin(t*1.1)*12,lerp(900,400,g)+sin(t*2)*6,lerp(1.0,1.62,g),sin(t*.9)*.025,()=>{c.globalAlpha=lerp(.5,1,g);lalach({glow:seg(t,9.5,9.8),lx:sin(t*2)});c.globalAlpha=1});
 fan(t);const y=806+sin(t*2)*3,m=t>10.9,AR=p=>{for(const s of[-1,1])armR([540+s*132,1010],[540+s*226,1130],s>0?[786,1186]:[318,1190],s*-.5,[s*.95,.78],{part:p,flip:s<0,curl:.4,bend:s*.4,watch:s<0,w:.82})};const G=out(seg(t,10.5,11.1));AR(1);if(t>10.5)grip(t,G,y,0);at(540,y+26,.85,m?-.03:0,()=>bust({mouth:m?'grit':'sad',brow:m?.6:-.5,up:m?0:.5,open:1.15,red:1,tired:1,turn:m?.1:sin(seg(t,9.5,10.6)*Math.PI)*-.45,lx:m?0:sin(seg(t,9.5,10.6)*Math.PI)*-.9,ly:m?.5:0,sweat:t*.8%1+.01,rim:'#ff5a4a',cool:'#a04ae0'}));
 if(t>10.5)grip(t,G,y,1);desk(t,'rgba(255,40,50,1)');mouseP(796,1186);AR(2);c.restore();
 word('“Bas ek aur…”',540,1300,118,{t,t0:10,align:'center',fill:['#ffe27a','#ff7a1f'],deep:'#5a0a4a',rot:-.02+sin(t*3)*.006})}
// ---------- bull
function bull(o){const r=o.run,sk='#ead9bc',sd='#a87f7c',dk='#6e4650';
 const leg=(x,y,p,far)=>{const a=o.sit?(x>0?1.15:.9):sin(p)*.7,k=o.sit?(x>0?.2:-1.2):x>0?Math.max(0,cos(p))*1.3:-Math.max(0,-cos(p))*.9-.25,x1=x+sin(a)*62,y1=y+cos(a)*62,x2=x1+sin(a-k)*70,y2=y1+cos(a-k)*70;tp([[x,y-34],[x+sin(a)*22,y+cos(a)*18],[x1,y1],[lerp(x1,x2,.5),lerp(y1,y2,.5)],[x2,y2]],[40,30,17,12,14],far?sd:sk,{sh:far?dk:sd,ink:6});at(x2,y2,1,-(a-k)*.4,()=>{sh('M-16,-4 L16,-4 L22,20 L-20,20Z','#2c1a26',5);line('M2,0 L2,19',3,'#7a5a60')})};
 leg(-122,70,r+2.2,1);leg(104,70,r+5.2,1);tp([[-196,-30],[-238,-30+sin(r)*16],[-248,40],[-240,86]],[9,8,6,5],sk,{ink:5});tp([[-240,80],[-250,104],[-238,130]],[8,15,1],'#2c1a26',{ink:4});
 const b=sh('M-206,-4 C-212,-64 -166,-92 -96,-84 C-40,-78 0,-80 34,-100 C46,-150 92,-172 118,-140 C132,-120 138,-104 160,-84 C190,-46 186,14 164,52 C140,92 96,104 40,98 C0,94 -60,88 -110,100 C-170,108 -200,60 -206,-4Z',sk,7);
 inside(b,()=>{sh('M-220,30 C-160,66 -110,56 -60,48 C0,52 60,74 120,50 C160,30 176,-10 178,-60 L220,-60 L220,140 L-220,140Z',sd);sh('M70,-140 C100,-150 120,-120 130,-96 C110,-100 90,-104 76,-100Z','#fff3da');line('M96,-70 C76,-30 76,20 100,60 M-150,-60 C-176,-20 -170,30 -140,60',5,sd);c.globalAlpha=.15;c.fillStyle='rgba(0,0,0,0)';c.fillRect(-220,0,420,140);c.globalAlpha=1});
 const q=sh('M-128,-90 C-80,-84 -30,-84 26,-100 C40,-40 38,14 22,54 C-24,66 -80,66 -122,56 C-136,0 -138,-44 -128,-90Z','#a5213c',6);inside(q,()=>{sh('M-10,-110 L60,-110 L60,80 L-20,80Z','rgba(50,0,30,.35)');line('M-134,34 C-80,46 -20,44 34,32',14,'#f2b92c');line('M-134,34 C-80,46 -20,44 34,32',4,'#8c1240');for(let i=0;i<4;i++)for(let j=0;j<3;j++)at(-104+i*36,-62+j*30-(i>2?6:0),1,TAU/8,()=>{rect(-9,-9,18,18,(i+j)%2?'#f2b92c':'#1f9d8f',3);rect(-4,-4,8,8,'#f8f3e0')})});for(let i=0;i<9;i++)tp([[-116+i*17,60],[-116+i*17+sin(r+i)*3,76]],[5,7],'#f2b92c',{ink:3.5});
 leg(-158,62,r,0);leg(132,56,r+3,0);
 at(180,-66,1.2,(o.sit?.22:sin(r*2)*.05),()=>{const n=sh('M-60,-34 C-70,20 -66,84 -30,124 C-14,128 -6,112 -2,96 C8,60 18,40 30,20Z',sk,6);inside(n,()=>{sh('M-30,130 C-14,90 -8,50 20,10 L50,10 L20,140Z',sd);line('M-46,20 C-40,60 -36,84 -24,110 M-30,20 C-24,50 -20,70 -14,90',4,sd)});
  for(let i=0;i<10;i++){const u=i/9,x=lerp(-68,26,u),y=lerp(-16,54,u)+sin(u*3.1)*44;ell(x,y,13,12,i%2?'#e8871e':'#f2b92c',4);ell(x,y,5,5,i%2?'#f2b92c':'#e8871e')}
  tp([[10,-64],[-14,-96],[-10,-140],[18,-172]],[15,13,8,1.5],'#3a6f9e',{sh:'#1f4066',ink:5,flip:1});tp([[50,-70],[70,-98],[76,-136],[56,-166]],[14,12,8,1.5],'#4a86b8',{sh:'#1f4066',ink:5});line('M-22,-112 L2,-116 M62,-116 L84,-114',7,'#f2b92c');ell(18,-172,6,6,'#f2b92c',3);ell(56,-166,6,6,'#f2b92c',3);
  tp([[-6,-40],[-40,-46],[-72,-28]],[9,17,3],sd,{sh:dk,ink:5});
  const h=sh('M-10,-60 C10,-82 52,-84 70,-60 C82,-40 86,-16 98,6 C112,22 126,34 124,52 C120,72 94,78 74,70 C52,64 34,44 12,26 C-10,8 -22,-36 -10,-60Z',sk,7);inside(h,()=>{sh('M-30,-20 C10,10 40,30 60,80 L-30,90Z',sd);sh('M84,22 C100,12 120,24 134,36 L124,90 L66,80 C70,56 74,36 84,22Z','#c98a80');line('M20,-30 C40,-10 60,10 80,20',4,sd);sh('M30,-72 C44,-60 56,-40 62,-18 C70,-40 66,-62 54,-76Z','#fff3da')});
  ell(108,40,6,4.5,'#3a1a24',0,INK,.7);line('M76,60 C90,66 106,64 118,56',4,'#4b1f28');line('M104,48 C100,66 118,72 122,54',4.5,'#f2b92c');
  if(o.dizzy){at(40,-26,1,o.dizzy*5,()=>line('M0,0 C5,-5 10,2 3,7 C-7,12 -14,0 -7,-9 C2,-18 18,-10 18,4',4.5,INK))}else{const w=o.scare?21:18;ell(40,-26,w*.9,w,'#fff',5);ell(o.scare?41:46,-24,o.scare?6:9,o.scare?7:10.5,'#160a10');ell(o.scare?43:49,-28,3,3,'#fff');if(!o.scare)line('M20,-50 L60,-42',7,INK)}})}
// ---------- the real three-wheeler
function auto(x,y,s,t){at(x,y+sin(t*30)*1.6,s,0,()=>{const wh=(X,r)=>{ell(X,14,r,r,'#20142a',6);ell(X,14,r*.55,r*.55,'#cfc4ae',4);at(X,14,1,t*14,()=>{for(let i=0;i<5;i++)at(0,0,1,i*TAU/5,()=>rect(-2,-r*.5,4,r*.36,INK))})};
 sh('M-150,44 C-60,54 80,54 170,44 L150,52 L-140,52Z','rgba(20,0,30,.35)');wh(-98,31);wh(132,27);
 sh('M-140,-176 L78,-176 L112,-78 L112,-10 L-140,-10Z','#2a1830',5);
 rect(-128,-86,92,60,'#7a2f28',5,8);rect(-134,-134,26,70,'#8c3a30',5,8);
 at(36,-100,.36,0,()=>{sh('M-90,230 C-96,160 -60,140 0,140 C60,140 96,160 90,230Z','#b08a4a',10);head({turn:.8,mouth:'smile',lx:.6,lw:9,hc:'#8f8c98'});sh('M-104,-84 C-112,-190 108,-196 108,-90 L150,-76 C120,-66 30,-84 -104,-84Z','#8a6a35',9)});tp([[50,-46],[76,-44],[96,-62]],[9,8,6],'#b08a4a',{ink:4});line('M88,-70 L108,-58',7,INK);
 line('M-32,-170 L-30,-12 M74,-176 L112,-78',12,INK);line('M-32,-170 L-30,-12 M74,-176 L112,-78',5,'#d8c9a0');sh('M80,-168 L112,-80 L100,-80 L72,-164Z','rgba(190,240,240,.5)');
 const b=sh('M-160,-66 L-36,-60 L-28,-14 L64,-14 L84,-74 C112,-84 138,-70 150,-44 C158,-24 160,-4 156,6 L-156,10 C-166,-14 -166,-44 -160,-66Z','#1f8a58',6);inside(b,()=>{sh('M-170,-20 L170,-20 L170,20 L-170,20Z','#12573f');line('M-160,-44 L-36,-40 M84,-52 L152,-40',6,'#f2b92c');sh('M100,-76 C120,-76 134,-62 142,-46 L120,-50Z','#5cc48c')});sh(b,null,6);
 sh('M100,8 C104,-26 158,-26 164,8 L152,8 C148,-10 116,-10 112,8Z','#f2b92c',5);sh('M-138,10 C-134,-28 -62,-28 -58,10Z','#12573f',5);
 const r=sh('M-164,-62 C-172,-130 -164,-182 -120,-194 C-60,-204 30,-202 74,-190 C90,-184 92,-172 84,-164 L-20,-164 C-60,-162 -112,-160 -118,-60Z','#f0b429',6);inside(r,()=>{sh('M-170,-60 C-172,-120 -160,-150 -130,-166 L90,-166 L90,-150 L-110,-150 L-110,-50Z','#b06a1e');line('M-100,-200 C-108,-180 -112,-170 -114,-160 M-30,-204 L-30,-160 M34,-204 L36,-160',4,'#b06a1e');line('M-140,-176 C-90,-192 0,-194 70,-184',5,'#ffe08a')});
 ell(150,-44,11,13,'#fff3b0',5);ell(-160,-34,6,10,'#d0223f',4);rect(-120,-6,44,14,'#f8ecce',3,2);garland(-112,-192,70,-190,10,11,0)})}
const HO=house;
function house(x,y,w,h,col,i){rect(x,y,w,h,col,6);c.save();c.beginPath();c.rect(x,y,w,h);c.clip();c.fillStyle='rgba(60,10,60,.3)';c.fillRect(x+w*.7,y,w*.3,h);for(let k=0;k<5;k++){const X=x+rnd(i+k)*w,Y=y+40+rnd(i*3+k)*h*.8;sh(`M${X},${Y} l34,4 l-6,18 l-30,-4Z`,'rgba(150,60,50,.45)');line(`M${X+4},${Y+9} l24,3`,2,'rgba(80,20,30,.4)')}c.restore();rect(x-12,y-18,w+24,24,'#ecd0a0',5,3);for(let k=0;k<w/22;k++)rect(x-6+k*22,y-6,10,10,'#c99a62');
 const n=Math.max(1,Math.floor(w/90));for(let r=0;r<Math.floor(h/140);r++)for(let k=0;k<n;k++){const X=x+(k+.5)*w/n,Y=y+66+r*140,lit=rnd(i*9+r*3+k)>.45;rect(X-26,Y-14,52,74,lit?'#ffd76a':'#2c1a44',5,2);if(lit)line(`M${X},${Y-14} L${X},${Y+60} M${X-26},${Y+20} L${X+26},${Y+20}`,3.5,INK);for(const s of[-1,1])sh(`M${X+s*26},${Y-14} l${s*15},6 l0,66 l${s*-15},2Z`,'#1f7a74',4);sh(`M${X-36},${Y-18} L${X+36},${Y-18} L${X+30},${Y-32} L${X-30},${Y-32}Z`,'#b5532c',4);rect(X-38,Y+58,76,9,'#ecd0a0',4);for(let q=0;q<7;q++)line(`M${X-34+q*11},${Y+44} L${X-34+q*11},${Y+58}`,2.6,INK);line(`M${X-36},${Y+44} L${X+36},${Y+44}`,4,INK)}
 if(i%2)at(x+w*.3,y-18,1,0,()=>{line('M-24,0 L-22,-26 M24,0 L22,-26',6,INK);const p=rect(-36,-84,72,60,'#23232f',5,9);inside(p,()=>{for(let q=0;q<4;q++)line(`M-36,${-74+q*14} L36,${-74+q*14}`,3,'#4c4c62')});rect(-14,-96,28,13,'#23232f',4,3)});else at(x+w*.6,y-18,1,0,()=>{line('M0,0 L0,-46',5,INK);sh('M-26,-70 C-30,-44 -6,-30 20,-38Z','#cfd4de',5);line('M-6,-52 L-26,-34',4,INK)})}
function stall(t){// at the foot of Raju's building
 rect(362,1060,356,140,'#6b2e20',7);for(let i=0;i<9;i++)line(`M${372+i*42},1062 L${372+i*42},1198`,3,'rgba(30,0,20,.5)');rect(348,1048,384,20,'#c98a2b',6,3);
 at(470,1004,.4,0,()=>{sh('M-110,150 C-110,130 -60,120 0,120 C60,120 110,130 110,150 L120,260 L-120,260Z','#e9e2cf',9);head({turn:.35,mouth:'smile',lw:9,ly:.4,hc:'#6e6a78'})});
 at(590,1048,1,0,()=>{for(let i=0;i<3;i++){c.globalAlpha=.5;line(`M${-10+i*12},-76 C${-26+i*12+sin(t*3+i)*8},-100 ${6+i*12},-116 ${-8+i*12},-140`,6,'#fff1d6');c.globalAlpha=1}sh('M-40,0 L-34,-48 C-24,-64 24,-64 34,-48 L40,0Z','#9aa4b8',6);sh('M6,-60 C24,-60 34,-52 34,-48 L40,0 L14,0Z','#5b6684');tp([[36,-20],[60,-30],[66,-52]],[9,7,5],'#9aa4b8',{ink:5});line('M-30,-54 C-20,-92 20,-92 30,-54',6,INK);ell(0,-64,7,7,INK)});for(let i=0;i<4;i++)at(668+(i%2)*26-(i>1?0:0),1048-(i>1?26:0),.34,0,()=>chai(0,-56,1,t,0,0))
 for(let i=0;i<9;i++){const p=sh(`M${340+i*44.5},938 L${384.5+i*44.5},938 L${388+i*45.5-6},984 q-23,18 -46,0Z`,i%2?'#f3e4bf':'#c81f37',5)}}
const cityOld=city;
function city(t){const z=1+t*.02+Math.pow(seg(t,2.35,3.4),3)*7.5;c.save();c.translate(540,lerp(675,742,io(seg(t,2.2,3.4))));c.scale(z,z);c.translate(-540,-742);
 rays(540,560,'#4cc3f2','#6fd2f7',22,t*.06);c.fillStyle=lin(0,0,0,900,'rgba(20,120,220,.45)','rgba(120,220,255,0)','rgba(255,250,200,.55)');c.fillRect(-400,-400,W+800,H+800);
 ell(540,560,262,262,'rgba(255,240,140,.55)');ell(540,560,222,222,'#ffdf3d');
 for(const[x,y,s]of[[190,470,.9],[900,390,1.1],[60,360,.7]])at(x+t*8,y,s,0,()=>{sh('M-120,14 C-150,14 -140,-22 -104,-18 C-92,-50 -40,-52 -26,-28 C0,-50 50,-40 54,-12 C90,-18 110,14 80,16Z','#ffffff')});
 for(let i=0;i<9;i++){const x=180+i*46+t*34,y=440+sin(i*2)*42,f=sin(t*9+i)*7;sh(`M${x-18},${y-f} Q${x-8},${y-9} ${x},${y+2} Q${x+8},${y-9} ${x+18},${y-f} Q${x+7},${y-2} ${x},${y+7} Q${x-7},${y-2} ${x-18},${y-f}Z`,'#4a1642')}
 c.save();c.translate(-t*10,0);hills(t);dome(940,800,1.0,'#ff8fb0');c.restore();tree(70,905,1.25,t);tree(1010,900,1.35,t+2);tree(250,960,.9,t+4);
 c.save();c.translate(-t*20,0);house(-60,900,210,500,'#ff7f5c',2);house(820,880,210,520,'#58c9a9',5);house(1010,940,220,450,'#ffc44d',3);house(160,950,170,420,'#b98af0',7);c.restore();
 const X0=330;rect(X0,560,420,660,'#ffd35a',8);c.save();c.beginPath();c.rect(X0,560,420,660);c.clip();c.fillStyle='rgba(160,60,40,.42)';c.fillRect(630,560,120,660);for(let k=0;k<7;k++)sh(`M${340+rnd(k)*380},${640+rnd(k+4)*260} l40,5 l-8,20 l-36,-6Z`,'rgba(170,70,40,.35)');c.restore();
 rect(300,528,480,40,'#a5213c',7,4);line('M308,540 L772,540',5,'#e0607a');for(let i=0;i<12;i++)sh(`M${312+i*38},570 q19,36 38,0Z`,i%2?'#f3e4bf':'#1f8a80',4);
 for(const x of[362,718]){rect(x-13,600,26,330,'#f3d89a',5,3);rect(x-19,592,38,16,'#a5213c',5,3)}
 const wd='M440,856 L440,700 C440,656 500,646 540,606 C580,646 640,656 640,700 L640,856Z',w=sh(wd,'#1c6f70',9);inside(w,()=>{c.fillStyle=rad(540,790,10,170,'#fff2b8','#62c3e6');c.fillRect(430,600,220,270);at(540,776,.36,0,()=>bust({mouth:'smile',br:sin(t*3),turn:.2,lw:7,up:.9,brow:-.25}))});sh(wd,null,13,INK);sh(wd,null,6,'#c98a2b');for(const s of[-1,1])sh(`M${540+s*106},692 l${s*46},14 l0,152 l${s*-46},-4Z`,'#1f7a74',6);rect(408,852,264,24,'#a5213c',7,4);for(const[x,q]of[[440,'#2c8f4a'],[484,'#1f7350'],[600,'#2c8f4a'],[644,'#1f7350']]){for(let i=0;i<5;i++)tp([[x,850],[x+(i-2)*7,836],[x+(i-2)*13,828+Math.abs(i-2)*6]],[3,6,1],q,{ink:3});ell(x+4,828,6,6,'#d0223f',3)}
 garland(330,590,750,590,60,24);stall(t);rect(398,888,284,60,'#1d3a7a',6,6);rect(406,896,268,44,'#24478f',0,4);c.font='40px Yatra';c.textAlign='center';c.fillStyle='#ffe27a';c.fillText('चाय स्टॉल',540,932);
 line('M-100,700 C200,790 260,800 330,740 M750,720 C900,810 1000,800 1200,690 M-100,724 C200,820 260,824 330,764',3.5,INK);
 c.fillStyle='#e8b878';c.fillRect(-400,1200,W+800,500);c.fillStyle='#5cc04a';c.fillRect(-400,1186,W+800,26);c.fillStyle='#c98f52';c.fillRect(-400,1212,W+800,8);for(let i=0;i<40;i++)sh(`M${i*34-120},1192 l6,-15 l5,15 l6,-11 l4,11Z`,'#48a83c');for(let i=0;i<9;i++)rect(i*170-t*0-60,1290,90,8,'rgba(255,245,210,.7)',0,3);
 at(64,1200,1,0,()=>{line('M0,0 L0,-330 C0,-380 60,-384 84,-360',16,INK);line('M0,0 L0,-330 C0,-380 60,-384 84,-360',8,'#3f7a72');sh('M60,-362 L112,-362 L98,-330 L74,-330Z','#f2b92c',5)});
 kite(200-t*12,300+sin(t*1.4)*18,1,.3+sin(t*2)*.1,'#c81f37','#f2b92c');kite(880+t*14,250+sin(t*1.7+1)*20,.85,-.3+sin(t*2.3)*.1,'#1f8a80','#f3e4bf');
 auto(-200+t*420,1232,1.12,t);c.restore()}
// ---------- the fall, full figure
function foot(x,y,r,s,ch){at(x,y,s,r,()=>{const p=sh('M-20,-26 C-22,-4 -30,14 -26,24 C0,30 40,30 64,22 C70,10 56,2 40,-2 C24,-8 20,-18 18,-28Z',SKN.a,6);inside(p,()=>sh('M-30,12 C10,18 40,16 70,12 L70,40 L-30,40Z',SKN.m));line('M46,4 l4,8 M54,6 l4,7 M38,2 l3,8',2.6,SKN.d);if(ch){sh('M-32,22 C0,32 44,32 72,22 L72,32 C40,42 0,42 -32,32Z','#7a3a1c',5);sh('M8,-6 C22,-14 40,-8 44,20 L22,26 C20,12 14,4 8,-6Z','#a3552a',5)}})}
function faller(t,o={}){const f=k=>sin(t*8+k)*22,J='#2f4270',Jd='#1a2448';
 const T=[[20,170],[90+f(0),40],[120-f(1),-150],[88+f(2),-330]],p=tube(T,[24,34,32,40]);sh(p,'#b41c33');checks(p,.2);inside(p,()=>sh(tube(T,[24,34,32,40],.1,1.2,26,0),'rgba(60,0,40,.45)'));sh(p,null,6);
 const lg=(P,w,flip)=>tp(P,w,J,{sh:Jd,flip,hl:'#5a74a8',ink:7,fn:()=>{const k=crv(P,.5);line(`M${k[0]-34},${k[1]-10} q30,14 60,-4 M${k[0]-30},${k[1]+12} q28,8 54,-8`,4,Jd)}});
 foot(-128+f(2),688,.55,[-1,1],0);foot(236+f(1),606+f(2),-.35,1,1);lg([[-46,400],[-110,480+f(1)*.6],[-150,560+f(1)*.6],[-122+f(2),670]],[54,46,38,30],1);lg([[46,400],[120,450+f(3)*.5],[196,488-f(3)*.4],[228+f(1),582+f(2)]],[54,46,38,30]);
 armR([-126,232],[-270,170+f(0)*.6],[-300+f(1),20+f(2)],-.15,[1.12,1.12],{palm:1,spread:.24,w:.94,flip:1,watch:1});armR([126,232],[278,186-f(0)*.6],[318-f(1),36+f(3)],.2,[-1.12,1.12],{palm:1,spread:.24,w:.94});
 const b=sh('M-160,196 C-118,178 -76,172 -44,152 L44,152 C76,172 118,178 160,196 C158,262 122,300 116,352 C118,388 128,420 '+(134+f(1)*.4)+','+(448+f(2)*.4)+' C80,470 40,452 0,464 C-40,476 -90,456 '+(-134+f(3)*.4)+',446 C-126,410 -116,390 -116,352 C-122,300 -158,262 -160,196Z',SLV.a);
 inside(b,()=>{sh('M30,150 C90,230 70,340 84,480 L190,480 L190,160Z',SLV.d);sh('M-164,196 L-136,190 C-134,262 -98,300 -92,352 C-92,390 -104,420 -110,450 L-150,460Z',SLV.l);line('M-96,250 C-60,280 -50,320 -70,360 M96,250 C64,290 60,330 80,370 M-90,390 C-60,400 -40,396 -20,384 M90,400 C60,408 40,402 24,390',4.5,'#8f4a1e');c.globalAlpha=.14;c.fillStyle='rgba(0,0,0,0)';c.fillRect(20,150,180,330);c.globalAlpha=1});sh(b,null,7);line('M2,210 C6,300 -2,380 2,460',5,INK);for(const y of[280,340,400])ell(-10,y,6,6,'#f6e6c0',3);
 const n=sh('M-44,86 L-46,164 C-24,204 24,204 46,164 L44,86Z',SKN.a,6);inside(n,()=>sh('M-60,96 C-20,160 40,150 60,84 L60,220 L-20,220Z',SKN.d));gamcha(0);
 at(0,-40,1.46,0,()=>head({mouth:'open',brow:-.7,up:1.4,open:1.5,pup:.65,ly:.4,blow:sin(t*14)*2.5,turn:.3,...o.h}))}
// ---------- closing poster
function s_poster(t){const u=t-26.2,p=out(u/.8);rays(540,560,'#ff9a1f','#ffc21f',32,t*.05);c.fillStyle=rad(560,520,60,760,'rgba(255,250,190,.95)','rgba(255,190,40,.2)','rgba(235,60,50,.6)');c.fillRect(0,0,W,H);
 c.save();c.globalAlpha=.95;tree(60,900,1.3,t);tree(1030,900,1.2,t+1);c.restore();
 at(742,lerp(640,440,p)+sin(t*1.2)*6,1.62,.04,()=>lalach({lx:-.5+sin(t*1.4)*.3}));
 at(lerp(1300,905,p),822-Math.abs(sin(t*5))*7,[-.56,.56],.02,()=>bull({run:t*8}));
 at(lerp(160,340,p),lerp(790,600,p),1.28,-.015,()=>bust({mouth:'flat',brow:.35,up:.1,open:(t%2.7)<.12?.12:.98,lx:.35,ly:-.1,turn:.42,br:sin(t*2.2),rim:'#ffe08a',cool:'#d040c0',tilt:-.03}));
 const pn=sh('M-40,905 C200,868 380,930 560,896 C760,862 900,920 1120,884 L1120,1400 L-40,1400Z','#241052',10);inside(pn,()=>{c.fillStyle=lin(0,880,0,1350,'#3a1670','#1a0a3a');c.fillRect(0,840,W,520);c.globalAlpha=.1;c.fillStyle='rgba(0,0,0,0)';c.fillRect(0,840,W,520);c.globalAlpha=1});
 if(t>26.55)word('अपना सर्किट',540,1035,186,{t,t0:26.55,font:'Yatra',align:'center',rot:-.035,pop:.38,fill:['#fff6c8','#ffc928','#ff7a1f'],deep:'#a0122e',d:.09});
 if(t>26.9){const b=Math.exp(-(t-26.9)*4)*sin((t-26.9)*24)*14,e=out((t-26.9)/.35);for(const[w,q]of[[26,INK],[14,'#ff2f3a']]){c.lineWidth=w;c.strokeStyle=q;c.beginPath();c.moveTo(540-e*430,1094);c.quadraticCurveTo(540,1080+b,540+e*430,1064);c.stroke()}}
 const tx=(s,y,z,col,t0,f='Baloo')=>{const q=out((t-t0)/.4);if(t<t0)return;c.globalAlpha=q;c.font=`${z}px ${f}`;c.textAlign='center';c.fillStyle=col;c.fillText(s,540,y+(1-q)*16);c.globalAlpha=1};
 tx('APNA CIRCUIT',1156,66,'#fff3cf',27.3,'Yatra');tx('Limit pata hai. Rukna mushkil hai.',1214,44,'#ffc928',28);tx('Building for the Sarvam Year-End Hackathon',1274,38,'#fff3cf',29);tx('Jald aa raha hai',1322,34,'#ff9a7a',29.5);
 garland(-20,20,540,20,90,26,sin(t*2)*4);garland(540,20,1100,20,90,26,sin(t*2)*4);
 if(u<.3){c.fillStyle=`rgba(255,248,215,${1-u/.3})`;c.fillRect(0,0,W,H)}}
[city,s_room,s_shadow,s_zoom,s_bull,s_fall,s_catch,s_poster].forEach((f,i)=>CUTS[i][1]=f);

// ---------- clean Indian TV cartoon look, own characters
const F3='M-97,-52 C-104,-6 -103,38 -86,74 C-68,110 -34,130 0,130 C34,130 68,110 86,74 C103,38 104,-6 97,-52 C90,-140 -90,-140 -97,-52Z';
const H3='M-103,6 C-114,-28 -120,-68 -106,-98 C-116,-148 -66,-186 -18,-176 C16,-214 92,-208 104,-164 C132,-132 124,-66 103,6 C100,-16 98,-38 92,-58 C78,-62 66,-74 58,-92 C30,-72 -10,-72 -34,-94 C-48,-70 -74,-60 -92,-56 C-98,-38 -100,-16 -103,6Z';
eye=function(x,o,sc=1,sd=1){const w=29,op=cl(o.open,0,1.45),h=27*Math.min(op,1.22);c.save();c.translate(x,-12);c.scale(sc,1);
 if(op<.3){line(`M${-w},0 C${-w*.4},12 ${w*.4},12 ${w},0`,6.5,INK);c.restore();return}
 const e=ell(0,0,w,h,'#fff');inside(e,()=>{const lx=o.lx*12,ly=o.ly*9,p=(o.pup||1);ell(lx,ly,16*Math.max(p,.72),17.5*Math.max(p,.72),'#5b2c14');ell(lx,ly,11*p,12.5*p,'#160a10');if(o.glint){c.save();c.beginPath();c.ellipse(lx,ly,15,16.5,0,0,TAU);c.clip();c.fillStyle=o.glint;[[-10,-3,9],[-3,2,9],[4,7,8]].forEach(([a,b,q])=>c.fillRect(lx+a,ly+b,5,q));c.restore()}ell(lx+5,ly-7,5.2,5.2,'#fff');ell(lx-5,ly+6,2.4,2.4,'#fff');
  const lid=(o.tired&&op<1.3?.18:.03)+Math.max(0,o.brow)*.2,sl=Math.max(0,o.brow)*11;sh(`M-40,-60 L40,-60 L40,${-h+h*2*lid-(sd>0?1:-1)*sl} L-40,${-h+h*2*lid+(sd>0?1:-1)*sl}Z`,SKN.m);line(`M-40,${-h+h*2*lid+(sd>0?1:-1)*sl} L40,${-h+h*2*lid-(sd>0?1:-1)*sl}`,5,INK)});
 sh(e,null,5);if(o.tired)line(`M${-w*.7},${h+8} C-6,${h+15} 8,${h+15} ${w*.7},${h+8}`,3,SKN.d);c.restore()};
head=function(o={}){o={open:1,lx:0,ly:0,brow:0,up:0,mouth:'flat',sweat:0,blow:0,lw:7,turn:0,...o};const L=o.lw,T=o.turn,S=SKN,hc=o.hc||'#1b1230';
 for(const s of[-1,1]){const v=1-s*T*.5;at(s*97-T*8,6,[s*v,1],0,()=>{sh('M-8,-24 C12,-38 28,-22 24,2 C21,22 8,32 -8,26Z',s>0?S.m:S.a,L);line('M3,-10 C13,-14 14,2 7,10',3.6,S.d)})}
 const f=sh(F3,S.a);inside(f,()=>{sh('M110,-150 L110,150 L10,150 C54,122 78,82 80,34 C82,-10 78,-52 62,-90Z',S.m);sh('M-70,-70 C-50,-88 -20,-90 -6,-84 C-20,-70 -50,-62 -70,-70Z',S.l);for(const s of[-1,1])ell(s*64+T*8,42,17,11,'rgba(240,96,70,.32)')});sh(f,null,L);
 c.save();c.translate(T*15,0);eye(-39,o,1+T*.08,-1);eye(39,o,1-T*.12,1);
 for(const s of[-1,1])at(s*40,-54-o.up*11,[s,1],-o.brow*.42*s,()=>sh('M-34,9 C-36,-4 -14,-15 10,-14 C28,-13 40,-4 42,3 C41,9 34,8 28,4 C10,-1 -8,2 -22,12 C-28,16 -33,14 -34,9Z',hc,o.hc?3:0));
 if(o.brow>.45)line('M-6,-52 L-9,-38 M6,-52 L9,-38',4,S.d);if(o.up>1)line('M-32,-86 C-12,-92 12,-92 32,-86',3.4,S.d);
 const m=o.mouth;c.save();c.translate(T*3,4);
 if(m=='smile'){const p=sh('M-38,76 C-14,84 14,84 38,76 C36,110 -36,110 -38,76Z','#7a1626',5);inside(p,()=>{sh('M-42,70 L42,70 L36,90 C12,95 -12,95 -36,90Z','#fff');ell(0,110,20,9,'#f0606a')})}
 else if(m=='open'){const p=sh('M-25,86 C-24,66 24,66 25,86 C30,126 -30,126 -25,86Z','#7a1626',5);inside(p,()=>{sh('M-28,66 L28,66 L24,82 L-24,82Z','#fff');ell(0,120,18,12,'#f0606a')})}
 else if(m=='grit'){const p=sh('M-38,80 C-16,75 16,75 38,80 C40,104 18,108 0,108 C-18,108 -40,104 -38,80Z','#fff',5);inside(p,()=>line('M-40,92 L40,92 M-20,72 L-20,112 M0,72 L0,112 M20,72 L20,112',3,'#a9897c'))}
 else if(m=='sad')line('M-22,100 C-10,86 12,86 24,100',6.5,'#7a1626');else line('M-20,90 C-6,96 10,96 24,87',6.5,'#7a1626');
 sh('M0,48 C-14,40 -34,44 -46,58 C-52,65 -61,64 -66,56 C-68,76 -50,85 -32,80 C-18,78 -8,72 0,67 C8,72 18,78 32,80 C50,85 68,76 66,56 C61,64 52,65 46,58 C34,44 14,40 0,48Z',hc,o.hc?4:0);if(!o.hc)line('M-40,62 C-30,54 -20,53 -12,56',4,'#5b4a96');c.restore();
 c.save();c.translate(T*9,0);const n=sh('M-9,2 C-12,14 -24,20 -22,34 C-19,46 -6,43 0,48 C6,43 19,46 22,34 C24,20 12,14 9,2Z',S.a);inside(n,()=>sh('M6,0 C10,20 12,30 4,50 L30,50 L30,0Z',S.m));line('M-12,14 C-24,20 -24,38 -13,41 C-6,42 -4,46 0,47 C4,46 6,42 13,41 C24,38 24,20 12,14',4.6,INK);ell(-5,24,5,7,S.h);c.restore();c.restore();
 at(o.blow*1.8-T*4,0,1,0,()=>{const h=sh(H3,hc);inside(h,()=>{if(o.hc)return;sh('M-8,-90 C-30,-140 -70,-160 -100,-128 C-84,-176 -20,-176 -8,-90Z','#3b2f78');sh('M10,-92 C6,-150 50,-192 96,-160 C60,-160 34,-134 10,-92Z','#3b2f78');sh('M34,-84 C44,-118 80,-138 112,-116 C84,-112 62,-100 50,-78Z','#3b2f78');sh('M-84,-134 C-72,-156 -50,-164 -36,-160 C-52,-150 -66,-142 -74,-126Z','#7a70c8')});sh(h,null,L);
  tp([[-20,-174],[-10,-200],[14-o.blow*4,-214]],[11,8,1.5],hc,{ink:3})});
 if(o.sweat)for(const[x,y,q]of[[-84,-50,0],[84,-40,.45],[-88,40,.7]]){const u=(o.sweat+q)%1;c.globalAlpha=1-u*.6;at(x,y+u*44,.95+u*.3,0,()=>{sh('M0,-15 C6,-4 10,2 10,7 A10,10 0 0 1 -10,7 C-10,2 -6,-4 0,-15Z','#8fe0ff',3);ell(-3,6,2.6,4.4,'#fff')});c.globalAlpha=1}};
// ---------- bright world
function hills(t){sh('M-500,1000 C-300,700 -60,700 120,860 C300,690 520,740 640,880 C800,700 1050,720 1500,1000 L1500,1400 L-500,1400Z','#8be06a',6);sh('M-500,1060 C-200,860 60,880 240,980 C460,860 760,870 900,970 C1100,880 1300,900 1600,1060 L1600,1400 L-500,1400Z','#5cc04a',6)}
function tree(x,y,s,t){at(x,y,s,0,()=>{tp([[0,60],[4,0],[-4,-70]],[17,13,11],'#a5623a',{sh:'#7a4028',ink:5});at(0,-70,1,sin(t*1.3)*.02,()=>{const p=sh('M-86,10 C-120,-10 -112,-66 -72,-68 C-70,-118 -6,-134 18,-98 C62,-116 104,-76 84,-40 C118,-14 92,34 54,24 C30,44 -20,44 -38,24 C-56,34 -80,28 -86,10Z','#3fae4a',6);inside(p,()=>{sh('M-90,20 C-40,-4 30,14 96,-40 L110,60 L-100,60Z','#2c8c40');ell(-34,-66,24,14,'#7fd65a',0,INK,-.4)});for(const[a,b]of[[-48,-14],[20,-54],[48,-8],[-8,8]])ell(a,b,8,9,'#ff9a2f',3)})})}
sky=function(t,sp){rays(540,620,'#3fb4f0','#62c8f7',26,t*.12);c.fillStyle=lin(0,0,0,H,'rgba(10,90,210,.5)','rgba(120,220,255,0)','rgba(255,252,220,.65)');c.fillRect(-60,-60,W+120,H+120);
 for(let i=0;i<9;i++){const y=((rnd(i+40)*1700-t*sp*(.9+i*.07))%1700+1700)%1700-160;cloud(rnd(i+50)*W,y,.7+rnd(i+9)*.8,i%2?'#ffffff':'#e6f7ff')}};

const HS='#d3172e';
// A telephone receiver held to one ear, with the hand on it.
function receiver(x,y,s){at(x,y,[s,1],0,()=>{line('M6,62 C40,120 -6,150 30,230 C60,300 10,330 40,400',9,INK);line('M6,62 C40,120 -6,150 30,230 C60,300 10,330 40,400',4,HS);
 tp([[4,-66],[34,-30],[36,24],[2,62]],[20,15,15,20],HS,{sh:'#8c0f22',ink:6});ell(-6,-66,24,17,HS,6,INK,.5);ell(-8,64,24,17,HS,6,INK,-.5)});
 armR([x+s*62,y+330],[x+s*150,y+250],[x+s*74,y+76],s*-.62,[s*.86,.86],{curl:.75,bend:-s*.9,flip:s<0,w:.86})}
function sunny(t){rays(540,560,'#4cc3f2','#74d5f8',22,t*.05,1700);ell(540,470,330,330,'rgba(255,240,140,.5)');ell(540,470,276,276,'#ffdf3d');
 for(const[x,y,s]of[[150,210,.8],[930,150,1],[1010,420,.6]])cloud(x+Math.sin(t*.12+x)*22,y,s,'#fff');c.save();c.translate(0,60);hills(t);c.restore();tree(80,960,1.7,t);tree(1010,950,1.8,t+2)}
function wall(t,k){const mix=(a,b)=>{const p=q=>[1,3,5].map(i=>parseInt(q.slice(i,i+2),16)),u=p(a),v=p(b);return`rgb(${u.map((x,i)=>Math.round(lerp(x,v[i],k)))})`};
 c.fillStyle=mix('#8fdcf2','#4a1a6e');c.fillRect(-60,-60,W+120,H+120);c.fillStyle=mix('#3f97cf','#2c0f4a');c.fillRect(-60,800,W+120,400);c.fillStyle=mix('#ffc928','#8c1240');c.fillRect(-60,792,W+120,10);
 rect(56,150,250,330,mix('#ffffff','#7a3a5c'),9,8);rect(76,170,210,290,mix('#4cc3f2','#8c1a3a'),6);inside(new Path2D('M76,170h210v290h-210Z'),()=>{ell(220,260,38,38,mix('#ffdf3d','#ff5a3a'));ell(110,480,130,100,mix('#5cc04a','#3a1450'),5);ell(290,490,120,90,mix('#8be06a','#4a1a5e'),5)});line('M181,170 L181,460 M76,315 L286,315',8,mix('#ffffff','#7a3a5c'));
 at(960,200,.9,0,()=>clock(0,0,t));at(800,190,.9,0,()=>nimbu(0,0,t))}
function sceneMorning(t){sunny(t);at(540,560+sin(t*1.6)*5,1.75,sin(t*.8)*.015,()=>bust({mouth:'smile',brow:-.2,up:.8,open:(t%3.1)<.13?.12:.96,lx:sin(t*.7)*.25,turn:.12+sin(t*.5)*.1}));at(890,960,1.7,0,()=>chai(0,0,1,t))}
// k is how much of today's limit is used, 0 to 1.
function sceneDay(t,k){wall(t,k*.75);if(k>.02){c.save();c.globalAlpha=Math.min(1,.35+k*.75);at(lerp(640,770,k),lerp(700,330,k),lerp(.8,1.55,k),sin(t*.9)*.02,()=>lalach({glow:cl(k*1.6-.3),lx:sin(t*1.3)}));c.restore()}
 const e=k<.02?{mouth:'smile',brow:-.15,up:.5,open:.95,lx:sin(t*.9)*.2,ly:.5}:k<.99?{mouth:'sad',brow:-.35,up:.6,open:1.1,ly:.35,lx:-.2,tired:1,sweat:t*.6%1+.01}:{mouth:'grit',brow:.5,open:1.15,ly:.4,tired:1,sweat:t*.8%1+.01};
 if((t%3.4)<.13)e.open=.12;at(430,560+sin(t*2)*4,1.36,sin(t*1.3)*.012,()=>bust({...e,turn:.14}));const p=rect(-60,960,W+120,200,'#d98a48',8);inside(p,()=>{c.fillStyle='#f7c07a';c.fillRect(-60,960,W+120,12);line('M-60,1010 C300,1000 700,1030 1200,1006',5,'rgba(70,20,20,.4)')});laptop(430,1050,.92,'rgba(0,0,0,0)');chai(860,985,1.35,t)}
function sceneClose(t){wall(t,.8);at(540,250,1.7,sin(t*.9)*.02,()=>lalach({glow:1,lx:sin(t*1.3)}));const y=690+sin(t*3)*4;for(const s of[-1,1])armR([540+s*225,y+330],[540+s*400,y+150],[540+s*222,y-150],-s*.95,[s*1.35,1.35],{part:1,flip:s<0,w:1.25});
 at(540,y,1.5,.02,()=>bust({mouth:'open',brow:-.6,up:1.3,open:1.45,pup:.75,ly:.2,tired:1,sweat:t*.8%1+.01}));for(const s of[-1,1])armR([540+s*225,y+330],[540+s*400,y+150],[540+s*222,y-150],-s*.95,[s*1.35,1.35],{part:2,flip:s<0,w:1.25,curl:.18,spread:.17,watch:s<0});
 rect(-60,1000,W+120,160,'#d98a48',8)}
// Two Bablus on one line: this morning's, and now's.
function sceneCall(t,live){const half=new Path2D('M-20,-20 L600,-20 L480,1100 L-20,1100Z');
 c.save();c.clip(half);sunny(t);at(268,560+sin(t*1.5)*5,1.32,-.03,()=>bust({mouth:live?'smile':'flat',brow:-.1,up:.4,open:(t%3)<.12?.12:.95,lx:.5,turn:.45}));receiver(268-176,520+sin(t*1.5)*5,-1);c.restore();
 c.save();c.clip(new Path2D('M600,-20 L1100,-20 L1100,1100 L480,1100Z'));rays(820,560,'#8c1240','#a81c4e',24,-t*.06);const sh2=live?0:sin(t*60)*(t%1.5<.8?5:0);at(1010,360,1.35,.05,()=>lalach({glow:1,lx:-1}));at(815+sh2,590,1.32,.03,()=>bust({mouth:live?'sad':'open',brow:-.5,up:.9,open:1.2,lx:-.5,turn:-.45,tired:1,sweat:t*.7%1+.01}));receiver(815+176+sh2,550,1);c.restore();
 line('M600,-20 L480,1100',26,INK);line('M600,-20 L480,1100',12,'#ffc928')}
function sceneNight(t){c.fillStyle='#17204f';c.fillRect(-60,-60,W+120,H+120);rays(810,230,'#17204f','#1d2860',20,t*.02);ell(810,230,120,120,'#fff3c4');ell(856,200,104,104,'#1a2456');for(let i=0;i<46;i++){c.globalAlpha=.4+.6*Math.abs(sin(t*.8+i*1.7));ell(rnd(i)*W,rnd(i+.3)*620,2+rnd(i+.7)*3.4,2+rnd(i+.7)*3.4,'#ffe9a8')}c.globalAlpha=1;
 c.save();c.translate(0,140);sh('M-500,1000 C-300,760 -60,740 160,860 C380,740 620,760 760,880 C940,760 1200,780 1500,1000 L1500,1400 L-500,1400Z','#22357a',6);c.restore();
 // Lalach, small and cross, stuck below the line
 at(845,905+sin(t*2)*3,.62,.03,()=>lalach({glow:.9,lx:-.8}));rect(560,1000,560,120,'#17204f',0);line('M590,770 L590,1080 M680,770 L680,1080 M770,770 L770,1080 M860,770 L860,1080 M950,770 L950,1080 M1040,770 L1040,1080',19,INK);line('M590,770 L590,1080 M680,770 L680,1080 M770,770 L770,1080 M860,770 L860,1080 M950,770 L950,1080 M1040,770 L1040,1080',9,'#ff4a5e');line('M560,770 L1090,770',26,INK);line('M560,770 L1090,770',14,'#ff4a5e');
 at(330,650+sin(t*1.1)*7,1.5,.05+sin(t*1.1)*.01,()=>bust({mouth:'smile',brow:-.1,up:.2,open:.1,turn:.1}));at(130,1000,1.5,0,()=>chai(0,0,1,t))}

let mode='morning',used=0,k=0,was='',mix=0;const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const SC={morning:sceneMorning,day:t=>sceneDay(t,k),closing:sceneClose,ring:t=>sceneCall(t,false),call:t=>sceneCall(t,true),locked:sceneNight};
const px=innerWidth<900?800:1080;K.width=K.height=px;
function paint(t){c.setTransform(px/1080,0,0,px/1080,0,0);c.globalAlpha=1;c.lineCap=c.lineJoin='round';c.save();SC[mode](t);c.restore();if(mix>0){c.fillStyle=`rgba(255,250,230,${mix})`;c.fillRect(0,0,W,H)}}
let last=0,dirty=true;function loop(ms){requestAnimationFrame(loop);if(document.hidden||ms-last<(still?500:48))return;const dt=Math.min(.2,(ms-last)/1000);last=ms;k+=(used-k)*(still?1:Math.min(1,dt*2.4));mix=Math.max(0,mix-dt*3.2);if(!still||dirty||Math.abs(used-k)>.01){paint(still?1.4:ms/1000);dirty=false}}
window.world={set(m,u){if(m!==mode){mode=m;mix=still?0:.85;dirty=true}if(u!==used){used=u;dirty=true}}};document.documentElement.classList.add('has-world');requestAnimationFrame(loop);dispatchEvent(new Event('world'));

})();
