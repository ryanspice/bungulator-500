from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge')
 p=b.new_page(viewport=dict(width=1440,height=900))
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(Path('demo/index.html').resolve().as_uri())
 p.click('#go')
 values=p.evaluate("""async()=>{
 const frames=[],modes=new Set()
 const begin=performance.now()
 let prev=begin
 while(phase==='race'&&performance.now()-begin<90000){
  const now=await new Promise(requestAnimationFrame)
  frames.push(now-prev);prev=now
  modes.add(document.querySelector('output').innerText)
 }
 return [phase,frames.length,Math.round(prev-begin),[...modes]]
 }""")
 print(ascii(values),errors)
 assert not errors and values[0]=='won'
 p.screenshot(path='.ai/evidence/coast-winner.png')
 p.click('#go')
 for expected in ['CHASE','AERIAL','SWEEP','FINISH','GRANDSTAND','OVERHEAD','AUTO']:
  p.click('#cam')
  assert expected in p.inner_text('#cam')
 b.close()
