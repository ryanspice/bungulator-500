import asyncio, json
from unittest.mock import patch
from types import SimpleNamespace
import game

def near(kind,x,u=0):
 r=game.Race()
 r.phase='Racing'
 r.specials={72:[kind,0,1]}
 r.players={'a':['LurkLord','Demo',x,71.95,0,u,16,0,42,-10,0]}
 r.tick(1/60)
 return r,r.players['a']
r,p=near('banana',0)
assert p[6]<6 and 'SLIP' in r.alert
assert near('banana',3)[1][6]>14
assert near('jump',0)[1][7]==10
r,p=near('jump',1.6,3)
assert p[10]>1
for _ in range(40):r.tick(1/60)
assert abs(p[2])>6
for _ in range(60):r.tick(1/60)
assert abs(p[2])<=5.6 and p[3]>72 and p[10]==0
for prize in ['', 'Coffee']:
 r,p=near('banana',4)
 r.players['b']=['GG_Boba','Demo',1,8,0,0,16,0,41,-10,0]
 r.prize=prize
 r.time=5.99
 with patch('game.random.random',return_value=0):r.tick(1/60)
 assert (p[6]<6)==(not prize)
game.race=r
data=json.loads(asyncio.run(game.standings(SimpleNamespace(host='127.0.0.1:8766'))).text)
assert data['rows'][0][0]=='LurkLord' and data['count']==2
print('PASS slip, avoidance, jump, ejection, recovery, wind, prize exemption and standings')
