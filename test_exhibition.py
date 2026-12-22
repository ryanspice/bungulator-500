"""Smoke-test the isolated exhibition over its actual ephemeral loopback port."""
import asyncio,sys,ctypes
sys.argv.append('--demo')
import native_game as launch
import game

async def test():
    assert not game.db.execute('pragma database_list').fetchone()[2]
    task=asyncio.create_task(launch.main())
    for _ in range(120):
        await asyncio.sleep(.1)
        if task.done(): raise RuntimeError(task.result())
        if game.clients and game.race.time>.5:break
    assert game.race.phase=='Racing' and len(game.race.players)==24
    assert game.url!='http://127.0.0.1:8766'
    print('PASS isolated native demo',game.url,game.race.time)
    procs=[x for x in asyncio.all_tasks() if getattr(x.get_coro(),'__name__','')=='wait']
    handles=[]
    user=ctypes.windll.user32
    from ctypes import wintypes as w
    @ctypes.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)
    def check(hwnd,_):
        pid=w.DWORD()
        user.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
        if any(getattr(t.get_coro().cr_frame.f_locals.get('self'),'pid',None)==pid.value for t in procs):
            title=ctypes.create_unicode_buffer(256)
            user.GetWindowTextW(hwnd,title,256)
            if title.value=='Orbit Drop - Race Feed':handles.append(hwnd)
        return True
    user.EnumWindows(check,0)
    assert len(handles)==1
    user.PostMessageW(handles[0],16,0,0)
    assert await asyncio.wait_for(task,5)==0
    print('PASS window close stopped exhibition')
asyncio.run(test())
