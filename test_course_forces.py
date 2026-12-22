import game, math, asyncio, sqlite3
from types import SimpleNamespace
game.db=sqlite3.connect(':memory:')
game.db.execute('create table wins(id text primary key,name text,n integer)')
game.setup_draws()
def step(z,x=0,v=14):
    r=game.Race()
    r.route=[]
    r.phase='Racing'
    r.track=[0]*len(r.track)
    r.players={'u':['u','Demo',x,z,0,0,v,0,12,-10]}
    r.tick(1/60)
    return r.players['u']
assert step(0)[6]<step(40)[6]
assert step(30)[5]<0 and step(90)[5]>0
assert step(39.95)[6]>19 and step(79.95)[6]<9
assert step(19.95)[9]>0 and step(19.95)[7]==7
game.race=game.Race()
async def select(pool):
    async def body():return dict(round=game.race.round,show=dict(game.race.show,pool=pool))
    return await game.control(SimpleNamespace(headers={'Origin':game.url},host=game.url[7:],match_info={'action':'show'},can_read_body=True,json=body))
asyncio.run(select('Twitch'))
for name,types in game.events.items():
    game.chat(dict(event=dict(source=name,type=types[0]),data=dict(message='!play',user=dict(id='1',name='Kai'))))
assert list(game.race.players)==['Twitch/1']
try:asyncio.run(select('All'))
except game.web.HTTPConflict:pass
else:raise AssertionError
print('PASS downhill, uphill, opposite banks, boost, brake, bumper, pool lock')
