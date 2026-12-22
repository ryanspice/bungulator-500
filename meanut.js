const meanutCanvas=document.getElementById('meanut')
const sprite=meanutCanvas.getContext('2d')
const inks=meanutArt.palette.map(col=>'#'+col.toString(16).padStart(6,'0'))
let winStart=0
let lastLeader='',cheerUntil=0,expression='dance',lastFrame=''
// Idle actions Meanut cycles through between reactions.
const idleMoods=['dance','wave','cheer','stretch']
function idleMood(now){return idleMoods[Math.floor(now/3600)%idleMoods.length]}
function reactMeanut(pack,open,won,event){
 const a=pack[0],b=pack[1],now=performance.now()
 if(a&&a.name!==lastLeader){
  lastLeader=a.name
  cheerUntil=now+620
 }
 if(won&&expression!=='win')winStart=now
 expression=won?'win':open||!a?idleMood(now):event?'shock':a.h>.8||now<cheerUntil?'jump':b&&a.z-b.z<4?'race':idleMood(now)
 meanutCanvas.classList.toggle("celebrate",won)
 paintMeanut()
}
function paintMeanut(){
 const now=performance.now()
 const i=matchMedia('(prefers-reduced-motion: reduce)').matches?0:Math.floor(expression==='win'?(now-winStart)/100:now/140)%meanutArt.poses[expression].length
 if(lastFrame===expression+i)return
 lastFrame=expression+i
 sprite.clearRect(0,0,44,76)
 meanutArt.poses[expression][i].forEach((row,y)=>{
  for(let x=0;x<44;x++){
   const color=parseInt(row[x],16)
   if(color){sprite.fillStyle=inks[color];sprite.fillRect(x,y,1,1)}
  }
 })
}
setInterval(paintMeanut,70)
