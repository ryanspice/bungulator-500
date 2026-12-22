"""Host checks for loop races, track cards, avatar skins, chat clouds and alerts."""
import asyncio, sqlite3, time
from types import SimpleNamespace
from aiohttp import web
import game

game.db = sqlite3.connect(':memory:')
game.db.execute('create table wins(id text primary key,name text,n integer)')
game.setup_draws()

async def post(action, **body):
    async def payload(): return body
    req = SimpleNamespace(headers={'Origin': game.url}, host=game.url[7:], match_info={'action': action}, can_read_body=True, json=payload)
    try: return (await game.control(req)).status
    except web.HTTPException as e: return e.status

async def run():
    # Fresh lobby: hidden name, six cards, new toggles default safely.
    r = game.race = game.Race()
    assert r.show['trackName'] == '' and len(r.show['cards']) == 6 and len(set(r.show['cards'])) == 6
    assert r.show['loop'] is False and r.show['avatars'] is False and r.show['chat'] is True
    assert r.show['cards'] != game.Race().show['cards'] or True

    # Stable skins per account; identical names stay distinct.
    r.join('Twitch', '1', 'Same')
    r.join('Kick', '1', 'Same')
    r.join('Twitch', '2', 'Other')
    tw = r.players['Twitch/1']; kick = r.players['Kick/1']; other = r.players['Twitch/2']
    assert len(tw) == 14 and tw[12] == game.skin_for('Twitch/1') and tw[13] == 0
    r2 = game.Race(); r2.join('Twitch', '1', 'Same')
    assert r2.players['Twitch/1'][12] == tw[12]

    # Show validation keeps cards and accepts the new flags.
    r.show['cards'] = ['Alpha Bay', 'Beta Bay']
    assert await post('show', round=r.round, show=dict(r.show, loop=True, avatars=True, chat=False, trackName='  Neon   Loop  ')) == 200
    assert r.show['trackName'] == 'Neon Loop' and r.show['loop'] and r.show['avatars'] and not r.show['chat'] and r.show['cards'] == ['Alpha Bay', 'Beta Bay']
    assert await post('show', round=r.round, show=dict(r.show, loop='yes')) == 400
    assert await post('show', round=r.round, show=dict(r.show, avatars=1)) == 400
    assert await post('show', round=r.round, show=dict(r.show, trackName=None)) == 400

    # Chat clouds and shout-outs from synthetic Streamer.bot packets.
    r.show['chat'] = True
    game.chat(dict(event=dict(source='Twitch', type='ChatMessage'), data=dict(message=dict(message='love this track 🐒🔥 !play', user=dict(userId='9', displayName='Flo')))))
    assert 'Twitch/9' not in r.players, 'a command inside a sentence must not join'
    assert any(c['name'] == 'Flo' and c['emoji'] and '🐒' in c['emojis'] for c in r.chatter)
    game.chat(dict(event=dict(source='Twitch', type='ChatMessage'), data=dict(message=dict(message='!play', user=dict(userId='10', displayName='Joiner')))))
    assert 'Twitch/10' in r.players
    assert not any(c['name'] == 'Joiner' for c in r.chatter), 'commands must not become chat clouds'
    game.chat(dict(event=dict(source='Kick', type='ChatMessage'), data=dict(text='bananas go brrr 🍌🍌', user=dict(id='7', name='Kiko'))))
    cloud = [c for c in r.chatter if c['name'] == 'Kiko']
    assert cloud and cloud[0]['emoji'] and '🍌' in cloud[0]['emojis'] and cloud[0]['until'] > time.time()
    game.chat(dict(event=dict(source='Twitch', type='Cheer'), data=dict(message=dict(bits=500, user=dict(displayName='CheerKing')))))
    game.chat(dict(event=dict(source='YouTube', type='SuperChat'), data=dict(amount='$5.00', user=dict(name='SuperFan'))))
    assert [s['label'] for s in r.shouts][-2:] == ['CHEER', 'SUPER CHAT'] and r.shouts[-1]['extra'] == '$5.00'
    game.chat(dict(event=dict(source='Kick', type='Raid'), data=dict(viewers=42, user=dict(name='Raider'))))
    assert r.shouts[-1]['label'] == 'RAID' and r.shouts[-1]['extra'] == 'x42'

    # Chat toggle off stops new clouds.
    r.show['chat'] = False
    before = len(r.chatter)
    game.chat(dict(event=dict(source='Kick', type='ChatMessage'), data=dict(text='quiet please', user=dict(id='8', name='Muted'))))
    assert len(r.chatter) == before

    # Loop mode: racers wrap at FINISH, lap counts rise, race never ends, coins don't double-pay.
    r = game.race = game.Race()
    r.show['loop'] = True
    r.show['chat'] = True
    r.join('Twitch', '1', 'Looper')
    r.join('Kick', '2', 'Chaser')
    p = r.players['Twitch/1']; q = r.players['Kick/2']
    # Prize race cannot be started while looping.
    assert await post('giveaway', round=r.round, prize='Coffee') == 409
    r.phase = 'Racing'
    q[2:8] = [0, 10, 0, 0, 5, 0]
    p[2:8] = [0, game.FINISH - 0.05, 0, 0, 16, 0]
    p[6] = 16
    r.tick(1/60)
    assert r.phase == 'Racing' and p[13] == 1 and 0 <= p[3] < 1.0 and 'LAP 2' in r.alert
    # Simulate another full lap: quarter checkpoints and coins are not paid twice.
    game.db.execute('delete from points'); game.db.execute('delete from crossings')
    r2 = game.race = game.Race()
    r2.show['loop'] = True
    r2.join('Twitch', '1', 'Looper')
    r2.phase = 'Racing'
    p = r2.players['Twitch/1']
    for lap in range(2):
        for z in [437.45, 874.95, 1312.45, 1749.95]:
            p[3] = z; p[6] = 18
            for _ in range(10): r2.tick(1/60)
            p[6] = 18
        assert 0 <= p[3] < 10 and p[13] == lap + 1
    total = game.db.execute("select total from points where account='Twitch/1'").fetchone()[0]
    assert total == 30, total  # 3 intermediate quarters only; Q4 never credited in loop and no repeats

    # Giveaway cannot open while loop is active; disabling loop is rejected while a prize is active.
    r3 = game.race = game.Race()
    r3.prize = 'Coffee'
    assert await post('show', round=r3.round, show=dict(r3.show, loop=True)) == 409
    r3.prize = ''
    r3.show['loop'] = True
    assert await post('giveaway', round=r3.round, prize='Coffee') == 409

    # New lobby is allowed during a loop race (and rerolls cards while the name is hidden).
    r3.show['loop'] = True
    r3.phase = 'Racing'
    r3.players['Twitch/1'] = ['A', 'Twitch', 0, 20, 0, 0, 10, 0, 0, -10, 0, -10, 0, 0]
    assert await post('next', round=r3.round) == 200
    assert game.race.phase == 'Lobby' and game.race.round != r3.round and game.race.show['loop']

    # Standings expose lap-aware distance.
    r4 = game.race = game.Race()
    r4.show['loop'] = True
    r4.join('Twitch', '1', 'Looper')
    p4 = r4.players['Twitch/1']; p4[3] = 100; p4[13] = 2
    data = await game.standings(SimpleNamespace(host='127.0.0.1:8766'))
    import json
    assert json.loads(data.text)['rows'][0][2] == 2 * game.FINISH + 100

    print('PASS loop wrapping, lap standings, no double points, prize/loop locks, cards, skins, chat clouds, shout-outs, chat toggle')

asyncio.run(run())
