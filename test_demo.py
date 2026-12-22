from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge')
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport=dict(width=w,height=h))
  p.on('pageerror',lambda e: print(e))
  p.goto(Path('demo/index.html').resolve().as_uri())
  f=f'.ai/evidence/{w}.png'
  p.screenshot(path=f,full_page=True)
  im=Image.open(f);im.thumbnail((500,390));im.save(f+'.small.png')
  p.click('#pick')
  p.click('#pick')
  p.click('#claim')
  assert 'CLAIMED' in p.inner_text('output')
  p.click('#go')
  p.click('#go')
  p.evaluate('start-=82000')
  p.wait_for_selector('#claim',timeout=3000)
  print(w,p.inner_text('output'))
 b.close()
