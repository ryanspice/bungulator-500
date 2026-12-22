from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
 b=pw.chromium.launch(channel="msedge")
 p=b.new_page()
 p.goto(Path("demo/index.html").resolve().as_uri())
 assert p.evaluate("""()=>{
 let orig=crypto.getRandomValues.bind(crypto), seq=[4294967295,17]
 crypto.getRandomValues=w=>{w[0]=seq.shift();return w}
 let result=randomIndex(24)
 crypto.getRandomValues=orig
 return result===17&&seq.length===0
 }""")
 for _ in range(24): p.click('#pick')
 assert p.evaluate("new Set(excluded.map(p=>p.n)).size===24 && $('pick').disabled")
 p.click('#go')
 p.click('#go')
 p.evaluate('start-=82000')
 p.wait_for_selector('#claim',timeout=3000)
 assert p.evaluate("winner.d>=3&&players.every(p=>p===winner||p.d<3)")
 print('PASS rejection, 24 unique picks, first crossing')
 b.close()
