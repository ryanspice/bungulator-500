import asyncio,game,os
from pathlib import Path
async def main():
 app=game.web.Application()
 app.router.add_get('/standings',game.standings)
 game.setup_draws()
 game.race=game.Race()
 for i,name in enumerate(game.DEMO_HANDLES):game.race.join('Demo',i,name)
 game.race.phase='Racing'
 for _ in range(200):game.race.tick(1/60)
 runner=game.web.AppRunner(app)
 await runner.setup()
 await game.web.TCPSite(runner,'127.0.0.1',8766).start()
 try:
  proc=await asyncio.create_subprocess_exec(str(Path(os.environ['LOCALAPPDATA'])/'OrbitDrop/target/debug/orbit-tower.exe'),'--smoke')
  try: assert await asyncio.wait_for(proc.wait(),15)==0
  except asyncio.TimeoutError:
   proc.terminate()
   raise
 finally:await runner.cleanup()
asyncio.run(main())
