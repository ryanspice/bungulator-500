"""Check generated course physics and per-account, non-exclusive coin pickups."""
import os
os.environ['ORBIT_EXHIBITION']='1'
import game

r=game.Race()
other=game.Race()
assert r.route!=other.route
for z in (-12,0,12,15):
 assert game.forces(z,3,r.route)==game.forces(z,3,other.route)
assert game.forces(39,2,[[0,0],[12,5]])!=game.forces(39,2,[[0,0],[-12,-5]])
coins=[z for z,item in r.specials.items() if item[0]=='coin']
assert len(coins)==18
for src in ('Twitch','Kick','YouTube','Demo'):
 r.join(src,123,src)
r.phase='Racing'
for z in [coins[0],coins[0],coins[1]]:
 lane=r.specials[z][1]
 for p in r.players.values():
  p[2:8]=[lane if p[1]!='YouTube' else (4 if lane<=0 else -4),z-.05,0,0,14,0]
 r.tick(1/60)
assert dict(game.db.execute('select account,total from points'))=={'Twitch/123':2,'Kick/123':2}
assert len(r.leaders())==2
print('PASS shared start, changing hills, 18 coins, duplicate pickup, miss, demo exclusion and independent accounts')
