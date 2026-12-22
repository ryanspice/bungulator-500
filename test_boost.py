from pathlib import Path
from playwright.sync_api import sync_playwright
import game
r=game.Race()
r.join('Demo',1,'Boost')
r.phase='Racing'
p=next(iter(r.players.values()))
p[2:8]=[0,39.98,0,0,17,0]
r.tick(1/60)
assert p[11]==r.time and p[6]>22
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge')
 page=b.new_page()
 page.goto(Path('demo/index.html').resolve().as_uri())
 page.evaluate("""()=>{
 const low=document.createElement('canvas');low.width=405;low.height=300;low.getContext('2d',{willReadFrequently:true});const paint=(args)=>{low.width=405;coast(low)(args)};const race={s:42,pack:[{x:0,z:42,h:0,col:1,boost:2,name:'Boost'}],mode:6,track:gates,finish:raceLength,time:2.2}
 paint({...race,effects:false})
 const pixels=()=>low.getContext('2d').getImageData(0,0,405,300).data;const baseline=pixels();const differs=()=>pixels().reduce((sum,v,i)=>sum+(Math.abs(v-baseline[i])>5),0)
 paint(race)
 const diff=differs()
 const shot=low.toDataURL()
 paint({...race,pack:[{...race.pack[0],boost:0}]})
 window.delta=[diff,differs()]
 document.getElementById('meanut').style.display='none'
 const img=new Image();img.src=shot;document.body.append(img);img.id='boostProof'
 }""")
 page.locator('#boostProof').screenshot(path='.ai/evidence/ghost.png')
 shown,expired=page.evaluate('delta')
 assert shown>60 and expired==0,(shown,expired)
 b.close()
print('PASS speed pad trigger, ghost visibility, effects off and expiry')



