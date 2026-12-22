"""Local GPUI launcher. Exhibition uses a separate port and in-memory state."""
import asyncio
import os
import random
from pathlib import Path
import sys

EXHIBITION = '--demo' in sys.argv
if EXHIBITION:
    os.environ['ORBIT_EXHIBITION'] = '1'
import game

async def exhibition():
    while True:
        game.race = race = game.Race()
        # Arcade exhibition has no streamer dashboard, so roll a track card and show off avatar balls.
        race.show['trackName'] = random.choice(race.show['cards'])
        race.show['avatars'] = True
        race.show['chat'] = False
        for i,name in enumerate(game.DEMO_HANDLES):
            race.join('Demo',i,name)
        while not game.clients:
            await asyncio.sleep(.1)
        await asyncio.sleep(3)
        race.phase='Racing'
        while race.phase=='Racing':
            await asyncio.sleep(.2)
        await asyncio.sleep(6)

async def main():
    exe=Path(os.environ['LOCALAPPDATA'])/'OrbitDrop/target/debug/race.exe'
    env=os.environ.copy()
    env.pop('ORBIT_LOCAL_PORT',None)
    args=['--fullscreen'] if '--fullscreen' in sys.argv else []
    if '--feed' in sys.argv:
        return await (await asyncio.create_subprocess_exec(str(exe),*args,env=env)).wait()
    if EXHIBITION:
        app=game.web.Application()
        app.router.add_get('/live',game.stream)
    else:
        app=game.make_app()
    runner=game.web.AppRunner(app)
    await runner.setup()
    await game.web.TCPSite(runner,'127.0.0.1',0 if EXHIBITION else 8766).start()
    if EXHIBITION:
        port=runner.addresses[0][1]
        game.url=f'http://127.0.0.1:{port}'
        env['ORBIT_LOCAL_PORT']=str(port)
    proc=await asyncio.create_subprocess_exec(str(exe),*args,env=env)
    try:
        if EXHIBITION:
            tasks=[asyncio.create_task(c) for c in (game.run(),exhibition(),proc.wait())]
            done,pending=await asyncio.wait(tasks,return_when=asyncio.FIRST_COMPLETED)
            for task in pending: task.cancel()
            for task in done: task.result()
            return proc.returncode
        print('Host controls at',game.url,'- close this console to stop the host.')
        if not os.getenv('HEADLESS'): game.webbrowser.open(game.url)
        await asyncio.gather(game.run(),game.connect())
    finally:
        if proc.returncode is None:
            proc.terminate()
            await proc.wait()
        await runner.cleanup()

if __name__=='__main__':
    try: sys.exit(asyncio.run(main()))
    except KeyboardInterrupt: pass
