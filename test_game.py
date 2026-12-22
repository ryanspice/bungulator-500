import game, asyncio, sqlite3
from playwright.async_api import async_playwright
game.db=sqlite3.connect(':memory:')
game.db.execute('create table wins(id text primary key,name text,n integer)')
async def test():
 async with async_playwright() as pw:
  b=await pw.chromium.launch(channel='msedge')
  app=game.web.Application()
  app.router.add_get('/',game.home)
  app.router.add_get('/live',game.stream)
  app.router.add_post('/{action}',game.control)
  runner=game.web.AppRunner(app)
  await runner.setup()
  await game.web.TCPSite(runner,'127.0.0.1',8766).start()
  game.setup_draws()
  for i in range(201):
   for src,types in game.events.items():
    for _ in range(2):
     game.chat(dict(event=dict(source=src,type=types[0]),data={'Twitch':dict(message=dict(message='!play',userId=str(i),displayName=str(i))),'YouTube':dict(message='!play',user=dict(id=str(i),name=str(i))),'Kick':dict(text='!play',user=dict(id=str(i),name=str(i)))}[src]))
  assert len(game.race.players)==603
  task=asyncio.create_task(game.run())
  pages=[]
  for suffix in ['','/?obs']:
   p=await b.new_page()
   p.on('pageerror',lambda e:print(e))
   await p.goto(game.url+suffix)
   pages.append(p)
  await pages[0].wait_for_function('!!giftState.show',timeout=4000)
  assert await pages[0].evaluate("giftState.show.trackName==='' && giftState.show.cards.length===6 && giftState.show.loop===false && giftState.show.avatars===false && giftState.show.chat===true")
  await pages[0].click('summary',timeout=4000)
  await pages[0].click('#desk .card >> nth=0')
  picked=await pages[0].evaluate("giftState.show.cards[0]")
  await pages[0].fill('#desk input[maxlength="28"]','Coffee Club',timeout=4000)
  await pages[0].fill('#desk input[maxlength="22"]','Bungulator Bay')
  await pages[0].select_option('#desk select:first-of-type >> nth=0',label='Lagoon')
  await pages[0].click('#avatars')
  await pages[0].click('#loop')
  await pages[0].click('#apply')
  await pages[1].wait_for_function("document.getElementById('sponsor').textContent.includes('Coffee Club')",timeout=4000)
  assert await pages[1].evaluate("giftState.show.trackName==='Bungulator Bay' && giftState.route.length>35")
  assert game.race.show['theme']=='Lagoon'
  await pages[0].wait_for_function("giftState.show.avatars===true && giftState.show.loop===true",timeout=4000)
  assert game.race.show['avatars'] and game.race.show['loop']
  assert await pages[1].evaluate("document.getElementById('trackNow')===null||document.getElementById('trackNow').textContent==='Bungulator Bay'")
  # Turn loop off again through the panel for the prize-flow checks below.
  await pages[0].click('#loop')
  await pages[0].click('#apply')
  await pages[0].wait_for_function("giftState.show.loop===false",timeout=4000)
  await pages[0].click('summary')
  await pages[0].click('#start' ,timeout=4000)
  await asyncio.sleep(1)
  assert game.race.phase=='Racing'
  for _ in range(12500): game.race.tick(1/60)
  for page in pages: await page.wait_for_selector('#result',timeout=8000)
  results=[await p.inner_text('#result') for p in pages]
  print(ascii(results),game.race.phase,game.Race().board,len(game.clients))
  assert results[0]==results[1] and results[0] and game.Race().board
  print('PASS 603')
  host=pages[0]
  await host.click('#next')
  await host.wait_for_selector('#giveaway',timeout=4000)
  await host.fill('#prize','Coffee')
  await host.click('#giveaway')
  await host.wait_for_selector('#draw',timeout=4000)
  for src,types in game.events.items():
   game.chat(dict(event=dict(source=src,type=types[0]),data=dict(text='!enter',user=dict(id='same',name='Ryan'))))
  assert len(game.race.players)==3
  await host.click('#draw',timeout=4000)
  await host.wait_for_selector('#redraw',timeout=4000)
  first=game.race.winner
  game.race=game.Race()
  game.recover()
  assert first==game.race.winner
  host.on('dialog',lambda d:asyncio.create_task(d.accept()))
  await host.click('#redraw')
  await host.wait_for_function("giftState.pick===2",timeout=4000)
  assert game.race.winner!=first
  def claim(key):
   src,uid=key.split('/')
   game.chat(dict(event=dict(source=src,type=game.events[src][0]),data=dict(text='!claim',user=dict(id=uid))))
  claim(first)
  assert not game.race.claimed
  claim(game.race.winner)
  await pages[1].wait_for_function("giftState.claimed",timeout=4000)
  assert not game.db.execute('select * from pending').fetchall()
  assert game.db.execute('select count(*) from draws').fetchone()[0]==3
  print('PASS giveaway')
  task.cancel()
  for page in pages: await page.close()
  await runner.cleanup()
  await b.close()
asyncio.run(test())

