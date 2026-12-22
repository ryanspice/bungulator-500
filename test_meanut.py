from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge')
    page=browser.new_page()
    page.goto(Path('demo/index.html').resolve().as_uri())
    page.wait_for_function("typeof reactMeanut==='function'")
    states=page.evaluate("""()=>{
      const frames=new Set()
      for(const [mood,poses] of Object.entries(meanutArt.poses)){
        if(poses.length!==(mood==='win'?24:8))throw Error(mood)
        for(const pose of poses)frames.add(pose.join(''))
      }
      const orig=performance.now.bind(performance)
      let now=0;performance.now=()=>now
      const pack=[{name:'Test',z:50,h:0},{name:'Next',z:49,h:0}]
      const far=[{name:'Test',z:50,h:0},{name:'Next',z:40,h:0}]
      const results=[]
      function check(p,open,won,event=''){reactMeanut(p,open,won,event);results.push(expression)}
      check(pack,true,false);cheerUntil=0;check(pack,false,false)
      check(pack,false,false,'BANANA SLIP')
      check(pack,false,true)
      const idle=[]
      for(now of [0,3700,7300,10900,14500]){check(far,true,false);idle.push(expression)}
      now=3700;check(far,false,false)
      now=2000;check(pack,false,false);pack[0].name='New leader';far[0].name='New leader';check(pack,false,false);now=2700;check(far,false,false)
      performance.now=orig
      return [results,idle,frames.size,Object.keys(meanutArt.poses)]
    }""")
    print(states)
    assert states[0]==['dance','race','shock','win','dance','wave','cheer','stretch','dance','wave','race','jump','dance']
    assert states[1]==['dance','wave','cheer','stretch','dance']
    assert states[2]==79 and states[3]==['dance','race','shock','jump','wave','cheer','stretch','win']
    browser.close()
    print('PASS Meanut poses, reactions, idle action cycle')
