import game, sqlite3, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'scores.db'
    def load():
        game.db=sqlite3.connect(path)
        game.setup_draws()
        game.db.execute('create table if not exists wins(id text primary key,name text,n integer)')
    load()
    for i in range(2):
        r=game.Race()
        for src in ('Kick','Twitch','Demo'):
            r.join(src,'42','SameName')
        r.phase='Racing'
        for q in range(1,5):
            for j,row in enumerate(r.players.values()):
                row[3]=q*game.FINISH/4-.01-(j if q==4 else 0)
                row[6]=14
            r.tick(1/60)
            with game.db:r.score('Kick/42',q)
            assert game.db.execute("select total from points where account='Kick/42'").fetchone()[0]==i*40+q*10
        game.db.close()
        load()
        assert dict(game.db.execute('select account,total from points'))=={'Kick/42':40*(i+1),'Twitch/42':30*(i+1)}
    r=game.Race()
    r.show['pool']='Twitch'
    assert r.leaders()==[('SameName · Twitch',60)]
    game.db.close()
print('PASS 4 checkpoints, duplicate suppression, two rounds, disk reopen, demo exclusion, platform isolation')
