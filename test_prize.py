import asyncio, sqlite3, game
from types import SimpleNamespace
from aiohttp import web
game.db=sqlite3.connect(':memory:')
game.db.execute('create table wins(id text primary key,name text,n integer)')
game.setup_draws()
async def prize(value):
    async def body(): return dict(round=game.race.round,prize=value)
    req=SimpleNamespace(headers={'Origin':game.url},host=game.url[7:],match_info={'action':'giveaway'},can_read_body=True,json=body)
    try: return (await game.control(req)).status
    except web.HTTPException as e: return e.status
async def run():
    for fail in [True,False]:
        game.race=r=game.Race()
        for value in ['  ',None,123,'x'*81]: assert await prize(value)==400
        assert await prize(' Coffee ')==200
        assert await prize('Other')==409 and r.prize=='Coffee'
        r.join('Kick','1','Nova')
        r.phase='Racing'
        r.players['Kick/1'][3]=game.FINISH-.001
        if fail:
            game.db.execute("create trigger fault before insert on pending begin select raise(abort,'fault'); end")
            try: r.tick(.1)
            except sqlite3.IntegrityError: pass
            else: raise AssertionError()
            for table in ['wins','draws','pending']:
                assert not game.db.execute('select * from '+table).fetchall()
            game.db.execute('drop trigger fault')
        else:
            r.tick(.1)
            game.race=game.Race()
            game.recover()
            assert game.race.board==[['Nova · Kick',1]] and game.race.prize=='Coffee'
            assert game.race.winner=='Kick/1'
    print('PASS prize lock, rollback, recovered standings')
asyncio.run(run())
