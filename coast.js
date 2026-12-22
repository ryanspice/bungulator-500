// Copper Coast • original software-projected 3D stage. Coordinates: across, up, forward.
// The host sends [lateral, elevation] knots every 48 m after the launch straight.
function courseOffset(route,s){
 const t=Math.max(0,(s-15)/48),i=Math.floor(t),v=t-i
 const a=route[i],b=route[i+1]
 if(!b)return [0,0,0,0]
 const u=v*v*(3-2*v),d=6*v*(1-v)/48
 return [a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,(b[0]-a[0])*d,(b[1]-a[1])*d]
}
function coast(canvas){
 const c=canvas.getContext('2d'),{sin,cos,atan2,hypot,floor,round,abs,min,max,PI}=Math
 const rect=(x,y,w,h,col)=>{c.fillStyle=col;c.fillRect(round(x),round(y),round(w),round(h))}
 const poly=(v,col)=>{c.fillStyle=col;c.beginPath();for(let p of v)c.lineTo(round(p[0]),round(p[1]));c.closePath();c.fill()}
 const ink='#160e32',cream='#fff1b5',gold='#ffbe38',pink='#ff4064',mint='#65ffdf'
 function text(str,x,y,size,col=cream){
  c.font='900 '+size+'px monospace';c.textAlign='center'
  c.fillStyle=ink;c.fillText(str,round(x)+1,round(y)+2)
  c.fillStyle=col;c.fillText(str,round(x),round(y))
 }
 function disk(x,y,r,col){
  r=max(1,round(r))
  for(let j=-r;j<=r;j++){let w=round(Math.sqrt(r*r-j*j));rect(x-w,y+j,w*2+1,1,col)}
 }
 let route=[]
 const hill=s=>2.8*sin(s*.057)+1.6*sin(s*.107+.4)+courseOffset(route,s)[1]
 const bend=s=>10*sin(s*.045)+3*sin(s*.084)+courseOffset(route,s)[0]
 const bank=s=>.19*sin(s*.045)+.07*sin(s*.084)+.012*courseOffset(route,s)[0]
 const world=(s,x=0,h=0)=>[bend(s)+x,hill(s)+bank(s)*x+h,s]
 const palettes=[['#532698','#9561fc','#edbcff'],['#8d1745','#ff3657','#ffaf76'],['#075852','#00dc94','#c0ff8f'],['#89401c','#ff9934','#ffff81'],['#17369e','#299afa','#a3faff']]
 function orb(x,y,r,k,spin,avatar){
  let [shade,mid,lit]=palettes[k%5];r=max(2,round(r))
  if(avatar){
   // Avatar mode: each account gets a persistent skinned marble with platform ring and initial.
   const ring={Twitch:'#a970ff',Kick:'#53fc18',YouTube:'#ff4d4d'}[avatar.src]||mint
   disk(x,y,r+1,ink);disk(x,y,r,ring);disk(x,y,r*.82,shade);disk(x,y,r*.7,mid);disk(x-r*.2,y-r*.3,r*.33,lit)
   const p=((avatar.skin%6)+6)%6
   if(p===0)for(let j=-1;j<=1;j++)rect(x-r*.62,y+j*r*.34-r*.08,r*1.24,r*.16,lit)
   else if(p===1){rect(x-r*.66,y-r*.66,r*.62,r*.62,lit);rect(x+r*.04,y+r*.04,r*.62,r*.62,lit)}
   else if(p===2){rect(x-r*.12,y-r*.58,r*.24,r*.24,cream);rect(x-r*.58,y-r*.1,r*.22,r*.22,cream);rect(x+r*.36,y-r*.1,r*.22,r*.22,cream);rect(x-r*.12,y+r*.36,r*.24,r*.24,cream)}
   else if(p===3){rect(x-r*.5,y-r*.2,r*.24,r*.24,lit);rect(x-r*.26,y+r*.04,r*.24,r*.24,lit);rect(x-r*.02,y-r*.2,r*.24,r*.24,lit)}
   else if(p===4){poly([[x,y-r*.8],[x+r*.8,y],[x,y+r*.8],[x-r*.8,y]],lit);disk(x,y,r*.32,shade)}
   else{disk(x-r*.3,y-r*.28,r*.2,cream);disk(x+r*.3,y-r*.28,r*.2,cream);disk(x,y+r*.34,r*.2,cream)}
   const ch=String(avatar.initial||'').toUpperCase().slice(0,1)
   if(ch&&r>=5){
    const fs=round(r*1.02);c.font='900 '+fs+'px monospace';c.textAlign='center'
    c.fillStyle=ink;c.fillText(ch,x+1,round(y+fs*.36)+1);c.fillStyle=cream;c.fillText(ch,x,round(y+fs*.36))
   }
   return
  }
  disk(x,y,r+1,ink);disk(x,y,r,shade);disk(x-r*.12,y-r*.2,r*.8,mid)
  disk(x-r*.25,y-r*.36,r*.51,lit)
  if(r>4){
   rect(x-r*.5,y-r*.61,r*.44,r*.26,'white')
   rect(x+r*.41,y+r*.25,r*.19,r*.19,lit)
   let a=spin%(PI*2)
   if(cos(a)>0)rect(x+r*.13,y+r*.63*sin(a),r*.24,r*.22,cream)
  }
 }
 let projected=[]
 function palm(x,y,h,k){
  const pieces=[]
  const part=(...args)=>pieces.push(args)
  h=min(270,h)
  for(let i=0;i<12;i++)part(x+h*.09*sin(i*.19)-h*.035,y-h*i/12,h*.078,h*.095,i%2?'#692451':'#351539')
  x+=h*.08;y-=h*.9
  for(let dir of [-1,1])for(let l=0;l<3;l++){
   for(let i=0;i<10;i++){
    let t=i/10,u=x+dir*h*(.63-.15*l)*t,v=y+h*((.67-l*.26)*t*t-.47*t-l*.09)
    part(u-h*.045,v,h*.105,h*(.06+.09*sin(t*PI)),['#16163a','#075065','#148675'][l])
    if(l===2)part(u-h*.045,v,h*.09,h*.028,mint)
   }
  }
  const blocked=projected.some(([a,b,depth])=>{
   const r=.55*depth+2
   return k>depth&&abs(x-a)<h+r&&abs(y-b)<1.3*h+r&&pieces.some(([l,t,w,h])=>
    hypot(max(l-a,0,a-l-w),max(t-b,0,b-t-h))<r)
  })
  const opacity=c.globalAlpha
  if(blocked)c.globalAlpha*=.18
  for(const piece of pieces)rect(...piece)
  c.globalAlpha=opacity
 }
 function render({s,pack,route:knots=[],trackName="",champ,time,finish,track,ready,done,mode=0,effects=true,sponsor="",specials={},alert="",loop=false,chat=[],shouts=[]}){
  route=knots
  let W=canvas.width,H=canvas.height,unit=min(W/380,H/240),f=min(W*.87,H*1.12)
  let left=loop?300:finish-s,cut=ready?0:mode||((left<25)?4:[1,5,3,6][floor(time/3.65)%4])
  if(done)cut=4
  const gateTitle=(trackName||'BUNGULATOR 500')||'BUNGULATOR 500'
  if(done&&pack.length){
   const x=W/2-H*.12
   for(let i=0;i<6;i++)rect(0,i*H/9,W,H/9+1,['#150d30','#281448','#391859','#612166','#912959','#f05162'][i])
   for(let side of [-1,1])poly([[W/2+side*H*.33,0],[W/2-H*.12,H*.55],[W/2+H*.12,H*.55]],'#ff79aa44')
   for(let i=0;i<65;i++)rect((i*79%997)*W/997,((i*47+time*30)%157)*H/300,2*unit,4*unit,[mint,gold,cream,pink][i%4])
   rect(0,H*.52,W,H*.48,ink)
   for(let j=0;j<2;j++)for(let i=0;i<W/(8*unit);i++)rect(i*8*unit,H*.52+j*8*unit,8*unit+1,8*unit+1,(i+j)%2?ink:cream)
   for(let [y,w,col] of [[.49,.14,gold],[.51,.14,'#ff7937'],[.53,.12,'#772645'],[.59,.16,gold]])rect(x-w*H,H*y,2*w*H,H*(.61-y),col)
   text('1',x,H*.585,round(H*.06),cream)
   orb(x,H*.36,H*.13,champ??pack[0].col,0)
   for(let i=-2;i<=2;i++){
    const a=x+i*6*unit
    rect(a-3*unit,H*.195,6*unit+1,6*unit,gold)
    if(i%2===0){rect(a-2*unit,H*.195-6*unit,4*unit,7*unit,gold);disk(a,H*.195-7*unit,2*unit,cream)}
   }
   return
  }
  let lead=pack[0]?.x||0
  const sweep=mode?0:cos(PI*(time%3.65)/3.65)
  const neon=max(0,min(1,(s/finish-.25)*14,(.72-s/finish)*14))
  let [back,lateral,height,look,focus]=[
   [21,8,7.8,2,0],[15,1.4,5.6,3,0],[22,-8+3*sweep,15,2,0],[13+4*sweep,11,7+2*sweep,1,0],[16,-6,6,5,lead*.35],[30+6*sweep,-25,16,1,0],[4,1,26,1,0]
  ][cut]
  const cam=world(s-back,lateral),target=world(s+look,focus)
  cam[1]=hill(s)*.74+hill(s-back)*.26+height
  // Aim through the pack to keep the bend in sight without snapping on lead changes.
  target[0]=bend(s)*.6+target[0]*.4
  if(cut===5){
   // Trackside camera stays planted while the target passes.
   const post=3.65*Math.floor(time/3.65)+1.825
   const anchor=s+(post-time)*(finish===1750?15:40)
   cam[0]=bend(anchor)-38;cam[1]=hill(anchor)+22;cam[2]=anchor-26
  }
  let yaw=atan2(target[0]-cam[0],target[2]-cam[2]),pitch=atan2(target[1]-cam[1],hypot(target[0]-cam[0],target[2]-cam[2]))
  let cy=cos(yaw),sy=sin(yaw),cp=cos(pitch),sp=sin(pitch)
  function project(z,x,h=0){
   let p=world(z,x,h),a=p[0]-cam[0],b=p[1]-cam[1],d=z-cam[2],depth=a*sy+d*cy
   let k=f/max(.3,depth*cp+b*sp)
   return [W/2+(a*cy-d*sy)*k,H*.48-(b*cp-depth*sp)*k,k]
  }
  let sun=W*(.57-.23*yaw)
  const sky=['#25103e','#412060','#6c2873','#a33875','#d6406a','#ff6150','#ff8b3e','#ffb449','#ffdc75']
  for(let i=0;i<sky.length;i++)rect(0,H*.42*i/9,W,H*.42/9+2,sky[i])
  if(neon>0){
   c.globalAlpha=neon
   for(let i=0;i<9;i++)rect(0,H*.42*i/9,W,H*.42/9+2,['#0f0b37','#19144f','#23186a','#302693','#373194','#3955bc','#457ad5','#54c5ee','#69e1f5'][i])
   c.globalAlpha=1
  }
  for(let i=0;i<38;i++)rect(((i*79-yaw*110)%W+W)%W,i*i%(H*.18),i%3+1,1,cream)
  let radius=H*.136
  for(let i=-floor(radius);i<radius;i++){
   let w=Math.sqrt(radius*radius-i*i)
   if(i<0||i%5>0)rect(sun-w,H*.21+i,2*w,1,neon>.5?'#b4ffff':i<0?'#fff5aa':'#ffca56')
  }
  for(let layer=0;layer<3;layer++){
   for(let x=0;x<W;x+=3){
    let u=x/unit+yaw*(65+layer*56)+layer*94
    let y=H*(.27+.047*layer-.052*abs(sin(u*.023))-.037*sin(u*.046)-.014*sin(u*.18))
    rect(x,y,3,H*.45-y,['#d24b58','#873461','#402158'][layer])
   }
  }
  for(let i=-2;i<W/8+3;i++){
   let x=i*8-(yaw*115)%8,h=H*(.03+.11*abs(sin(i*14.32)))
   rect(x,H*.4-h,7,h+2,ink)
   for(let j=3;j<h;j+=5)rect(x+2,H*.4-h+j,3,1,j%3?pink:gold)
  }
  rect(0,H*.4,W,H,neon>.5?'#16266b':'#392567')
  for(let i=0;i<90;i++){
   let y=H*(.4+.6*i*i/8100)
   rect(0,y,W,1,i%3?'#5b3985':'#956098')
   rect(sun+sin(i*43)*i-i*.44,y,5+i,1,neon>.5?mint:i%2?'#ff8672':'#ffba5c')
  }
  // Both ends matter when the elevated camera looks back through the pack.
  const wide=cut===2||cut===5||cut===6
  const reach=wide?300:200
  const far=floor(s)+reach
  const near=floor(s)-(wide?reach:40)
  const reverse=cy<0
  const step=reverse?1:-1
  const startZ=reverse?near:far
  const endZ=reverse?far:near
  // Interleave billboards with road segments by camera-space scale.
  projected=pack.map(p=>{
   const [x,y,k]=project(p.z,p.x)
   return [x,y-k*(.52+p.h),k]
  }).filter(([x,y,k])=>k>.8&&k<f/1.2&&x>=-k&&x<W+k&&y>=-k&&y<H+k)
  const props=[]
  function queue(k,paint){props.push({k,paint})}
  function flush(k){
   while(props.length&&props[props.length-1].k<=k)props.pop().paint()
   c.globalAlpha=1
  }
  for(let z=startZ;reverse?z<=endZ:z>=endZ;z+=step){
   if(z<=0||z%18&&z%32)continue
   // Starting grid: clip distant track-level buildings and palm bases that crowd the horizon.
   if(ready&&z-s>105)continue
   const fade=min(1,(reach-abs(z-s)+1)/30)
   for(let side of [-1,1]){
    if(z>=32&&z%32===0){
     let [u,v,k]=project(z,side*14)
     let h=k*(8+5*abs(sin(z))),w=5*k
     if(u>-w&&u<W+w&&k<95)queue(k,()=>{
      c.globalAlpha=fade
      if((z/32+round(courseOffset(route,z)[1]))%3===0){
       for(let j=0;j<5;j++)rect(u-w*(1.6-j*.17),v-j*k*.32,w*(3.2-j*.34),k*.6,['#0c4960','#008789','#18c298','#ffaf53','#ffe490'][j])
       palm(u,v-k,9*k,k)
      }else{
       rect(u-w/2,v-h,w,h+2*k,ink);rect(u-w*.5,v-h,w*.24,h,'#65367a')
       rect(u-w*.51,v-h,w*1.02,k*.26,pink)
       for(let j=1;j<9;j++)for(let m=0;m<4;m++)rect(u+w*(m*.17-.21),v-h+j*h*.1,k*.48,k*.4,(m+j)%3?gold:mint)
      }
     })
    }
    if(z!==0&&z%18===0){
     let [u,v,k]=project(z,side*8.8)
     if(k<65&&u>-190&&u<W+190)queue(k,()=>{c.globalAlpha=fade;palm(u,v,k*(side===1?8:9),k)})
    }
   }
  }
  c.globalAlpha=1
  // Launch the peel while the leaders approach. Keep its landing lane visible.
  for(const key in specials){
   const z=+key,[kind,lane,side]=specials[key]
   if(kind!=='banana'||z<s-12||z>s+68)continue
   const [x,y,k]=project(z,side*7.5)
   if(k>64||x<-90||x>W+90)continue
   const a=min(27,k*1.45),u=x+side*-a*.34,v=y-k*3.65
   queue(k,()=>{
   c.globalAlpha=1
   palm(x,y,k*5,k)
   // Pixel-art marshal in a team headband.
   const trim=z%480===72?pink:mint
   disk(u,v+a*.4,a*.58,'#68264a')
   for(const d of [-1,1]){
    disk(u+d*a*.61,v,a*.29,ink)
    disk(u+d*a*.61,v,a*.19,'#ff9a55')
   }
   disk(u,v,a*.68,'#541838');disk(u,v+a*.08,a*.51,'#ffb465')
   rect(u-a*.67,v-a*.57,a*1.34,a*.25,trim)
   for(const d of [-1,1])rect(u+d*a*.22-a*.07,v-a*.12,a*.14,a*.24,ink)
   if(trim===mint){
    rect(u-a*.47,v-a*.16,a*.94,a*.22,ink)
    rect(u-a*.38,v-a*.16,a*.22,a*.08,mint)
    rect(u+a*.12,v-a*.16,a*.22,a*.08,mint)
   }else{
    disk(u+a*.23,v-a*.05,a*.18,ink)
    rect(u-a*.9,v-a*.64,a*.28,a*.2,pink)
   }
   rect(u-a*.19,v+a*.26,a*.39,a*.1,ink)
   const q=max(0,min(1,(s-z+39)/27))
   const [bx,by]=project(z,lane)
   const px=u+(bx-u)*q,py=v+(by-v)*q-4*q*(1-q)*k*3
   if(q<1)peel(px,py,max(3,k*.53))
   })
  }
  function peel(x,y,r){
   for(let j=-3;j<=3;j++){
    const u=x+r*j/3,v=y-r*j*j*.105
    disk(u,v,r*.32,ink);disk(u,v,r*.22,gold)
   }
   rect(x-r,y-r*1.22,r*.3,r*.5,cream)
  }
  for(let z=startZ;reverse?z<=endZ:z>=endZ;z+=step){
   if(Math.abs(z-s)>115)continue
   for(const x of [-6.5,6.5]){
    const wall=[project(z,x),project(z+1,x),project(z+1,x,-3),project(z,x,-3)]
    if(wall.every(p=>p[2]<f))poly(wall,z%4?'#433157':'#865485')
   }
  }
  props.sort((a,b)=>b.k-a.k)
  const racers=new Map()
  for(let p of pack){
   let z=floor(p.z)
   if(z<near||z>far)continue
   if(!racers.has(z))racers.set(z,[])
   racers.get(z).push(p)
   // Draw afterimages with their own road segment so nearer asphalt cannot erase them.
   if(effects&&!ready&&time-p.boost<.55){
    for(let j=1;j<=2;j++){
     const back=p.z-j*.87,bin=floor(back)
     if(!racers.has(bin))racers.set(bin,[])
     racers.get(bin).unshift({...p,z:back,x:p.x-(p.u||0)*j*.05,ghost:j})
    }
   }
  }
  for(let z=startZ;reverse?z<=endZ:z>=endZ;z+=step){
   const middle=project(z,0)
   if(middle[2]>f/1.2||middle[0]<-9*middle[2]||middle[0]>W+9*middle[2])continue
   let A=project(z,-6),B=project(z,6),C=project(z+1,6),D=project(z+1,-6)
   if(min(A[1],B[1],C[1],D[1])>H+120)continue
   flush(middle[2])
   const distance=abs(z-s)
   if(distance>115&&!racers.has(z)){
    // A continuous distant ribbon prevents a hard edge without subpixel props.
    c.globalAlpha=min(1,max(0,(reach-distance)/30))
    poly([A,B,C,D],z%12<6?'#67517d':'#604d78')
    poly([A,project(z,-5.2),project(z+1,-5.2),D],cream)
    poly([B,project(z,5.2),project(z+1,5.2),C],pink)
    c.globalAlpha=1
    continue
   }
   function strip(x,w,col,h=0){
    poly([project(z,x,h),project(z,x+w,h),project(z+1,x+w,h),project(z+1,x,h)],col)
   }
   for(let side of [-1,1]){

    if(z>finish*.33&&z<finish*.66&&z%24===0&&z>s-6){
     const a=project(z,side*6.4),b=project(z,side*6.4,4.5),d=project(z,side*3.6,7)
     for(const [width,col] of [[.57,ink],[.22,side>0?mint:'#ff62da']]){
      c.lineWidth=max(1,width*a[2]);c.strokeStyle=col;c.beginPath()
      c.moveTo(a[0],a[1]);c.lineTo(b[0],b[1]);c.lineTo(d[0],d[1]);c.stroke()
     }
    }
   }
   poly([A,B,C,D],z%4<2?'#463c62':'#51466b')
   for(let side of [-1,1]){
    strip(side===1?5.5:-6.5,1,z%4<2?'#ff4654':'#ffe6bb')
    strip(side===1?5.34:-5.5,.16,gold)
    strip(side===1?6.35:-6.52,.17,mint,.25)
    if(z%4===0)strip(side*2,.11,'#cab9bd')
    if(z%16===0){
     let [x,y,k]=project(z,side*6.3)
     rect(x-k*.1,y-k*.87,.22*k,.95*k,ink);rect(x-k*.15,y-k*.9,.32*k,.34*k,gold)
    }
   }
   if([1,2,3].some(q=>Math.round(q*finish/4)===z)){
    for(let j=0;j<16;j++)strip(-5.5+j*.6875,.69,j%2?mint:cream)
   }
   if(z===finish||z===finish+1||z===0||z===1){
    for(let i=0;i<16;i++)strip(-5.5+i*.6875,.69,(i+z)%2?cream:ink)
   }
   if(z>0&&z<finish&&z%120===40){
    for(let x of [-3,0,3])poly([[x-1,0],[x,.9],[x+1,0],[x,.45]].map(([a,b])=>project(z+b,a)),mint)
   }
   if(z>0&&z<finish&&z%240===80){
    strip(-2,4,'#923065')
    for(let j=0;j<8;j++)strip(-2+j*.5,.28,pink)
   }
   if(specials[z]){
    const [kind,lane]=specials[z]
    if(kind==='coin'){
     const [x,y,k]=project(z,lane,.8),r=max(1,k*.49)
     disk(x,y,r+1,ink);disk(x,y,r,gold);disk(x,y,r*.7,'#cc5c19');disk(x,y,r*.53,gold)
     rect(x-r*.2,y-r*.45,r*.33,r*.9,cream)
    }else if(kind==='banana'&&s>=z-12){
     let [x,y,k]=project(z,lane)
     if(k<100)peel(x,y-k*.15,max(3,k*.82))
    }else if(kind==='jump'){
     for(const [dx,width,color] of [[-2,4,ink],[-1.95,.52,pink],[1.43,.52,pink],[-1.4,2.8,mint]]){
      poly([project(z,lane+dx,1),project(z,lane+dx+width,1),project(z-2,lane+dx+width),project(z-2,lane+dx)],color)
     }
    }
   }
   if(track&&z%40===20&&z<finish&&z>0){
    let [x,y,k]=project(z,track[(z-20)/40])
    k=min(100,k)
    rect(x-k,y-k*.85,k*2,k,ink);rect(x-k*.92,y-k*.8,k*1.84,k*.84,pink)
    rect(x-k,y-k*.7,k*2,k*.24,gold);rect(x-k*.7,y-k*.9,k*1.4,k*.2,cream)
   }
   if((z===finish||z===12||z>30&&z%300===0&&finish-z>38)&&z>s-1){
    let [l,y,k]=project(z,-6),[r,v]=project(z,6)
    let top=min(y,v)-k*4.7
    for(let [x,b] of [[l,y],[r,v]]){
     rect(x-k*.24,top,k*.48,b-top,ink);rect(x-k*.12,top,k*.24,b-top,pink)
    }
    rect(l,top-k*1.4,r-l,k*1.57,ink);rect(l,top-k*1.4,r-l,k*.15,gold)
    if(k>=3)text(z===finish?'FINISH':z===12?gateTitle.toUpperCase():sponsor?sponsor.slice(0,15):'>>>  BOOST  >>>',(l+r)/2,top-k*.19,max(3,floor(k*min(1.12,18/gateTitle.length))),mint)
   }
   for(let p of racers.get(z)||[]){
    let [x,y,k]=project(p.z,p.x),r=min(66,.52*k)
    if(x<-r||x>W+r||y>H+100)continue
    if(p.ghost){
     c.globalAlpha=.74-p.ghost*.18
     orb(x,y-r-k*p.h,r*(1-p.ghost*.22),p.col,p.z*2)
     c.globalAlpha=1
     continue
    }
    rect(x-r,y-r*.23,2*r,r*.5,'#130c30bb')
    orb(x,y-r-k*p.h,r,p.col,p.z*2,p.avatar)
    if(effects&&p.hit>=0&&time-p.hit<.36){
     let q=(time-p.hit)/.36
     for(let j=0;j<11;j++){
      let a=j*2.4,d=r*(1+q*2.6)
      rect(x+cos(a)*d,y-r+sin(a)*d-r*p.h,3,3,j%2?gold:cream)
     }
    }
   }
  }
  flush(Infinity)
  if(!done&&!ready&&pack.length){
   const used=[]
   const balls=pack.map(p=>{
    let [x,y,k]=project(p.z,p.x)
    return [x,y-k*(.52+p.h),.52*k+3]
   }).filter(b=>b[2]<f/2+3)
   const visible=[]
   pack.forEach((p,i)=>{
    const [x,b,k]=project(p.z,p.x),y=b-k*(.52+p.h)
    if(k<f/1.2&&x>=-k&&x<W+k&&y>=-k&&y<H+k)visible.push(i)
   })
   const panoramic=cut===2||cut===5
   const seed=floor(time/3.65)*7919+(track[0]||0)*997
   const priority=i=>Array.from(pack[i].name||String(i)).reduce((v,ch)=>Math.imul(v^ch.charCodeAt(0),16777619)>>>0,floor(seed*997))
   const focus=panoramic?visible.reduce((best,i)=>best==null||priority(i)<priority(best)?i:best,undefined):visible[0]
   const start=floor(time/1.35)%max(1,pack.length-7)
   const board=panoramic?[0,...pack.slice(start+1,start+8).map((_,i)=>start+i+1)]:visible.slice(0,3)
   if(focus!=null&&!board.includes(focus))board.push(focus)
   const bx=W-135*unit
   board.forEach((i,j)=>{
    const gap=pack[i===0?1:i]?.gap||0,top=(5+j*13)*unit
    rect(bx,top,134*unit,13*unit,'#130c32e8')
    const name=(pack[i].name||'').slice(0,11).padEnd(11)
    text((i+1)+' '+name+' '+(i?'-':'+')+gap.toFixed(2)+'s',bx+66*unit,top+9*unit,round(9*unit),i===focus?gold:i===0?mint:cream)
   })
   for(const i of panoramic?(focus==null?[]:[focus]):visible.slice(0,3)){
    let p=pack[i],[x,y,k]=project(p.z,p.x)
    if(x<0||x>W||y>H+20)continue
    const col=i===focus?gold:mint
    y-=k*(.52+p.h)
    const rank='P'+(i+1)
    const named=p.name&&(panoramic||visible.length<=3||[1,6].includes(cut))
    const font=round(10*unit)
    c.font='900 '+font+'px monospace'
    tags: for(const tag of named?[rank+' '+p.name.slice(0,12),rank]:[rank]){
     const width=c.measureText(tag).width+8
     const gap=k*.52+16*unit,dh=15*unit
     for(let [dx,dy] of [[1,.6],[-1,.6],[0,-1],[1,-.65],[-1,-.65],[0,1]]){
      const left=x+dx*(gap+width/2)-width/2,cy=y+dy*(gap+dh/2)
      if(left+width>bx&&cy<(16+board.length*13)*unit)continue
      if(left<3||left+width>W-3||cy<15*unit||cy>H-36*unit||cy<100*unit&&left<62*unit)continue
      if(used.some(([a,b,v])=>left<b+3&&left+width>a-3&&abs(v-cy)<dh+2))continue
      if(balls.some(([a,b,r])=>hypot(max(left-a,0,a-left-width),max(abs(b-cy)-dh/2,0))<r))continue
      const ax=x+dx*gap,len=hypot(ax-x,cy-y)
      for(let j=0;j<len-k*.52-4;j++){
       const u=ax+(x-ax)*j/len,v=cy+(y-cy)*j/len
       if(balls.some(([a,b,r])=>hypot(a-u,b-v)<r))break
       rect(u,v,1,1,col)
      }
      used.push([left,left+width,cy])
      rect(left,cy-dh/2,width,dh,ink)
      text(tag,left+width/2,cy+font*.34,font,col)
      break tags
     }
    }
   }
  }
  if(!done&&!ready){
   let size=round(unit*(ready?min(12,200/(trackName||'GRID READY').length):12))
   rect(W/2-75*unit,H-26*unit,150*unit,24*unit,'#130c32dd')
   text(ready?(trackName||'GRID READY').toUpperCase():loop?('LOOP  /  LAP '+((pack[0]&&pack[0].laps||0)+1)):('CAM 0'+cut+' / '+['GRID','CHASE','AERIAL','SWEEP','FINISH','GRANDSTAND','OVERHEAD'][cut]),W/2,H-13*unit,size,cream)
   if(!ready&&!loop){rect(W*.2,H-7*unit,W*.6,3*unit,ink);rect(W*.2,H-7*unit,W*.6*min(1,s/finish),3*unit,gold)}
   for(let j=1;j<=3;j++)rect(W*(.2+.15*j),H-9*unit,2,7*unit,cream)
  }
  // Viewer chat clouds and donation shout-outs hug the free screen edges.
  const nowSec=Date.now()/1000
  {
   const font=round(8.4*unit),lineH=14.5*unit
   let li=0,ri=0
   for(let i=0;i<(chat||[]).length;i++){
    const m=chat[i];if(!m||m.until-nowSec<=0)continue
    const leftSide=i%2===0,maxW=118*unit
    c.font='900 '+font+'px monospace';c.textAlign='left'
    let label=(m.emoji&&m.emojis?m.emojis+' ':'')+(m.name||'viewer')+': '+(m.text||'')
    while(label.length>6&&c.measureText(label).width>maxW-10*unit)label=label.slice(0,-1)
    const w=c.measureText(label).width+10*unit
    const x=leftSide?5*unit:W-w-5*unit,y=leftSide?H*.265+li*15*unit:H-54*unit-ri*15*unit
    if(y<0||y+lineH>H)continue
    c.globalAlpha=min(1,(m.until-nowSec)/.7)
    rect(x,y,w,lineH,'#130c32e8');rect(x,y,w*1.4,1.5,m.emoji?'#ff62da':mint)
    c.fillStyle=cream;c.fillText(label,x+5*unit,y+10.4*unit)
    c.globalAlpha=1
    if(leftSide)li++;else ri++
   }
   const shoutFont=round(9.5*unit)
   ;(shouts||[]).slice(-2).forEach((s,idx)=>{
    if(!s||s.until-nowSec<=0)return
    c.font='900 '+shoutFont+'px monospace'
    let label='★ '+(s.label||'ALERT')+'  ·  '+(s.name||'Viewer')+(s.extra?'  '+s.extra:'')
    const tw=c.measureText(label).width+16*unit,w=min(W-16*unit,tw),x=(W-w)/2,y=H-50*unit-idx*17*unit
    while(c.measureText(label).width>w-12*unit)label=label.slice(0,-1)
    c.globalAlpha=min(1,(s.until-nowSec)/.9)
    rect(x,y,w,16*unit,'#2a1240f2');rect(x,y,w,2*unit,gold);rect(x,y+14*unit,w,2*unit,pink)
    c.fillStyle=gold;c.textAlign='center';c.fillText(label,W/2,y+11.6*unit)
    c.globalAlpha=1
   })
  }
 }
 return render
}
