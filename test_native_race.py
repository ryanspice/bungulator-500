"""Windows integration smoke test for the native GPUI renderer. Run with the regular host stopped."""
import asyncio, ctypes, os, sqlite3, time
from pathlib import Path
from ctypes.wintypes import POINT, RECT
from PIL import ImageGrab
import game
user=ctypes.windll.user32
user.SetProcessDPIAware()
async def main():
    game.db=sqlite3.connect(':memory:')
    game.db.execute('create table wins(id text primary key,name text,n integer)')
    game.setup_draws()
    game.race=r=game.Race()
    r.show['avatars']=True  # skinned balls on the grid and during the race
    for i,name in enumerate(game.DEMO_HANDLES):
        r.join('Demo',i,name)
    # Chat clouds and a donation shout-out for the lobby capture (kept alive across takes).
    game.chat(dict(event=dict(source='Twitch',type='ChatMessage'),data=dict(message=dict(message='go marbles 🐒🔥',user=dict(userId='9',displayName='Flo')))))
    game.chat(dict(event=dict(source='Kick',type='ChatMessage'),data=dict(text='banana time 🍌',user=dict(id='7',name='Kiko'))))
    game.chat(dict(event=dict(source='Twitch',type='Cheer'),data=dict(message=dict(bits=500,user=dict(displayName='CheerKing')))))
    for c in r.chatter: c['until']=time.time()+180
    for s in r.shouts: s['until']=time.time()+180
    app=game.web.Application()
    app.router.add_get('/live',game.stream)
    runner=game.web.AppRunner(app)
    await runner.setup()
    await game.web.TCPSite(runner,'127.0.0.1',8766).start()
    exe=Path(os.environ['LOCALAPPDATA'])/'OrbitDrop/target/debug/race.exe'
    proc=await asyncio.create_subprocess_exec(str(exe))
    task=asyncio.create_task(game.run())
    window=0
    try:
        for _ in range(80):
            await asyncio.sleep(.1)
            pid=ctypes.c_ulong()
            hwnd=user.FindWindowW(None,'Orbit Drop - Race Feed')
            user.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
            if pid.value==proc.pid and game.clients:
                window=hwnd
                break
        assert window,('native connection failed',proc.returncode,len(game.clients))
        await asyncio.sleep(.25)
        print("position",user.SetWindowPos(window,ctypes.c_void_p(-1),24,24,1120,650,0x10),user.IsWindowVisible(window))
        async def capture(name):
            await asyncio.sleep(1.4 if name=='winner' else .55)
            assert proc.returncode is None
            # GPUI presents through DirectComposition, so capture the topmost client area on screen.
            rect=RECT(); user.GetClientRect(window,ctypes.byref(rect))
            origin=POINT(); user.ClientToScreen(window,ctypes.byref(origin))
            img=ImageGrab.grab(bbox=(origin.x,origin.y,origin.x+rect.right,origin.y+rect.bottom),all_screens=True)
            print(name,img.size,len(img.getcolors(65536) or []))
            assert len(img.getcolors(256) or [])!=1
            img.save('.ai/evidence/native-'+name+'.png')
            img.thumbnail((560,350))
            img.save('.ai/evidence/native-'+name+'-small.png')
        await capture('lobby')
        r.phase='Racing'
        r.show['trackName']='Bungulator Bay'
        for mode in [1,5,6,3,2,4]:
            r.show['camera']=mode
            for _ in range(70): r.tick(1/60)
            await capture(str(mode))
            if mode==5:user.SetWindowPos(window,0,0,0,840,640,0x16)
        r.show['camera']=6
        front=max(r.players.values(),key=lambda row:row[3])
        front[3]+=16
        front[11]=r.time+.3
        await capture('boost')
        # Endless loop mode: crossing the finish wraps to the start and never triggers Winner.
        r.show['camera']=1
        r.show['loop']=True
        r.alert,r.alert_until='',0
        front=max(r.players.values(),key=lambda row:row[3])
        front[2:8]=[0,game.FINISH-0.3,0,0,17,0]
        for _ in range(24):
            r.tick(1/60)
            r.alert,r.alert_until='',0
        assert r.phase=='Racing' and max(row[13] for row in r.players.values())>=1
        await capture('loop')
        # Back to a normal heat for the winner screen.
        r.show['loop']=False
        r.show['camera']=0
        r.alert,r.alert_until='',0
        for _ in range(16000): r.tick(1/60)
        assert r.phase=='Winner',(r.phase,max(row[3] for row in r.players.values()))
        await capture('winner')
    finally:
        task.cancel()
        if window:user.PostMessageW(window,16,0,0)
        try:await asyncio.wait_for(proc.wait(),3)
        except asyncio.TimeoutError:
            proc.terminate()
            await proc.wait()
        await runner.cleanup()
if __name__=='__main__':asyncio.run(main())
