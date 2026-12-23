from bisect import bisect_left
import secrets, time, math
import asyncio, json, random, sqlite3, webbrowser, os, hashlib, base64, re

# Windows schedules timers in 15.6 ms quanta by default, which turns the 60 Hz
# feed loop into a stuttery 30 Hz one. Ask for 1 ms timer resolution.
if os.name == 'nt':
    try:
        import ctypes
        ctypes.windll.winmm.timeBeginPeriod(1)
    except Exception:
        pass
from pathlib import Path
from aiohttp import web, ClientSession, WSMsgType

os.chdir(Path(__file__).parent)
url = 'http://127.0.0.1:8766'
db = sqlite3.connect(':memory:' if os.getenv('ORBIT_EXHIBITION')=='1' else 'wins.db')
db.execute('create table if not exists wins(id text primary key,name text,n integer)')
bridge = 'Offline'
# Chat events feed the lobby and the on-screen chat clouds. The other subscribed
# events become edge-safe shout-outs (cheers, super chats, memberships, raids).
events = {
    'Twitch':['ChatMessage','Cheer','Subscription','GiftSub','GiftBomb','Raid'],
    'Kick':['ChatMessage','Subscription','GiftSubscription','Raid'],
    'YouTube':['Message','SuperChat','Membership','GiftMembership','Sponsor'],
}
chat_event = {'Twitch':'ChatMessage','Kick':'ChatMessage','YouTube':'Message'}
shout_name = {
    'Cheer':'CHEER','SuperChat':'SUPER CHAT','Subscription':'NEW SUB','GiftSub':'GIFTED SUB',
    'GiftBomb':'GIFT BOMB','GiftSubscription':'GIFTED SUB','Membership':'NEW MEMBER',
    'GiftMembership':'GIFTED MEMBER','Sponsor':'SPONSOR','Raid':'RAID',
}
THEMES = ('Sunset','Lagoon','Candy')
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B50\u2B55\u2764\uFE0F]')
TRACK_PLACES = 'Cove Bay Mile Ridge Circuit Harbour Plaza Canyon Speedway Reef Lagoon Point'.split()
TRACK_FLAVOUR = ['Coconut','Mango','Banana','Riptide','Neon','Coral','Palm','Lucky','Sugar','Turbo','Tiki','Sunset']

def new_cards():
    """Six fresh track-name cards for the streamer to choose from."""
    picks = []
    while len(picks) < 6:
        name = random.choice(TRACK_FLAVOUR) + ' ' + random.choice(TRACK_PLACES)
        if name not in picks:
            picks.append(name)
    random.shuffle(picks)
    return picks

def skin_for(key):
    """Stable per-account avatar skin even when the same display name repeats."""
    return int(hashlib.sha256(key.encode()).hexdigest()[:4], 16) % 30

def wipe_show(show):
    return dict(trackName=show.get('trackName',''),pool=show.get('pool','All'),theme=show.get('theme','Sunset'),
                sponsor=show.get('sponsor',''),camera=show.get('camera',0),effects=show.get('effects',True),
                loop=show.get('loop',False),avatars=show.get('avatars',False),chat=show.get('chat',True),
                cards=show.get('cards') or new_cards())

def setup_draws():
    db.execute("create table if not exists points(account text primary key, name text, total integer not null)")
    db.execute("create table if not exists crossings(round text, account text, quarter integer, primary key(round,account,quarter))")
    db.execute("create table if not exists draws(round text, stamp real, action text, account text, name text, prize text, entries integer)")
    db.execute("create table if not exists pending(payload text)")
setup_draws()

def forces(s,x,route=None):
    cross=.19*math.sin(s*.045)+.07*math.sin(s*.084)
    slope=.1596*math.cos(s*.057)+.1712*math.cos(s*.107+.4)+x*(.00855*math.cos(s*.045)+.00588*math.cos(s*.084))
    if route and s>15:
        t=(s-15)/48
        i=int(t)
        t-=i
        a,b=route[i:i+2]
        cross+=(a[0]+(b[0]-a[0])*t*t*(3-2*t))*.012
        slope+=(b[1]-a[1]+x*.012*(b[0]-a[0]))*6*t*(1-t)/48
    return -18*cross,-18*slope

DEMO_HANDLES='SnackMageTV NotYourMod Vibe_Raider ToastedGG PixelPanic SirLagALot CtrlAltPog WaffleRush KoiOnAir CrateGoblin MangoAFK ClutchKiwi RaidRaccoon MoonLoot SaltPilot RespawnRay GigaNoodle TurboTaco ChatGremlin CapnCrit AimlessAce GG_Boba LurkLord ZestyFPS'.split()
FINISH=1750
BUMPER_INTERVAL=40

class Race:
    prize = ''
    winner = ''
    claimed = False
    method = ''

    def leaders(self):
        pool=self.show['pool']
        return db.execute("select name,total from points where ?='All' or account like ? order by total desc,name limit 5",(pool,pool+'/%')).fetchall()

    def score(self,key,quarter):
        p=self.players[key]
        if p[1]=='Demo': return
        if db.execute('insert or ignore into crossings values(?,?,?)',(self.round,key,quarter)).rowcount:
            db.execute('insert into points values(?,?,?) on conflict(account) do update set total=total+excluded.total,name=excluded.name',(key,p[0]+' · '+p[1],1 if quarter<0 else 10))

    def credit_win(self,key):
        self.score(key,4)
        self.points=self.leaders()
        p=self.players[key]
        if p[1]!='Demo':
            db.execute('insert into wins values(?,?,1) on conflict(id) do update set n=n+1,name=excluded.name',(key,p[0]+' · '+p[1]))
        self.board=db.execute('select name,n from wins order by n desc,name limit 5').fetchall()

    def record(self, action):
        with db:
            if action=='Race': self.credit_win(self.winner)
            db.execute('insert into draws values(?,?,?,?,?,?,?)',
                       (self.round,time.time(),action,self.winner,self.players[self.winner][0],self.prize,len(self.players)))
            db.execute('delete from pending')
            if not self.claimed:
                db.execute('insert into pending values(?)',(json.dumps({k:v for k,v in vars(self).items() if k!='splits'}),))

    def select(self,key,method):
        self.winner=key
        self.champion=self.players[key]
        self.phase='Winner'
        self.method=method
        self.excluded.append(key)
        self.record(method)

    def draw(self):
        pool=[k for k in self.players if k not in self.excluded]
        if pool and not self.claimed:
            self.select(secrets.choice(pool),'Redraw' if self.winner else 'Random draw')

    def claim(self,key):
        if self.winner and key==self.winner and not self.claimed:
            self.claimed=True
            self.record('Claimed')

    def __init__(self):
        self.round=secrets.token_hex(8)
        self.excluded=[]
        self.route=[[0,0]]+[[random.randint(-12,12),random.randint(-5,5)] for _ in range(FINISH//48+9)]
        # The track name stays hidden until the streamer picks a card or types one.
        self.show=dict(trackName='',pool='All',theme='Sunset',sponsor='',camera=0,effects=True,loop=False,avatars=False,chat=True,cards=new_cards())
        self.chatter=[]
        self.shouts=[]
        self.points=self.leaders()
        self.specials={z:['coin',random.choice([-4,-2,0,2,4]),0] for z in range(48,FINISH-12,96)}
        for i,pos in enumerate(range(72,FINISH-50,240)):
            self.specials[pos]=['banana',random.choice([-4,-2,0,2,4]),(-1)**i]
            if pos+96<FINISH-45 and random.random()<.4:
                self.specials[pos+96]=['jump',random.choice([-3,0,3]),1]
        self.alert=''
        self.alert_until=0
        self.players = {}
        self.phase = 'Lobby'
        self.track = [random.uniform(-4,4) for _ in range(FINISH//BUMPER_INTERVAL+1)]
        self.time = 0
        # Wall-clock time of the winning crossing, used for the 5 s victory orbit before the podium.
        self.finished_at = 0.
        self.splits=[(0.,0.)]
        self.board = db.execute('select name,n from wins order by n desc,name limit 5').fetchall()

    def join(self,source,uid,name):
        if self.phase != 'Lobby' or not name: return
        key = source+'/'+str(uid or name)
        if key in self.players: return
        # Last two fields: avatar skin (stable per account) and completed laps.
        self.players[key] = [str(name)[:32],source,random.uniform(-5,5),0.,0.,random.uniform(-5,5),0.,0.,random.randrange(360),-10,0,-10,skin_for(key),0]

    def gap(self,distance):
        # Elapsed time since the front of the race passed this position.
        i=bisect_left(self.splits,distance,key=lambda sample:sample[0])
        if i==0:return self.time
        if i==len(self.splits):return 0.
        a,t=self.splits[i-1]
        b,end=self.splits[i]
        return round(max(0.,self.time-t-(end-t)*(distance-a)/(b-a)),2)

    def tick(self,dt):
        if self.phase != 'Racing': return
        self.time += dt
        arrivals = []
        crossed=[]
        # Check only at marked intervals. No leader penalty in prize races.
        if not self.prize and len(self.players)>1 and int(self.time/6)!=int((self.time-dt)/6):
            import heapq
            a,b=heapq.nlargest(2,self.players.values(),key=lambda p:p[3])
            if a[3]-b[3]>25 and random.random()<.4:
                a[6]*=.24
                self.alert,self.alert_until='HEADWIND  /  '+a[0],self.time+1.6
        for key,p in self.players.items():
            name,src,x,y,z,u,v,w,h = p[:9]
            if len(p)<14: p.extend([0]*(14-len(p)))
            if p[10]>self.time:
                t=1-(p[10]-self.time)/1.35
                p[2]=math.copysign(4+6*math.sin(t*math.pi),x)
                p[4]=max(-2,4*math.sin(2*math.pi*t))
                continue
            if p[10]:
                x,z,u,v,w,p[10]=math.copysign(4,x),0,0,6,0,0
            side,grade=forces(y,x,self.route) if z<=.02 else (0,0)
            v += (12+grade-.65*v)*dt
            u += (side+1.6*self.track[int(y/BUMPER_INTERVAL)]-.55*u)*dt
            x += u*dt
            if abs(x)>5.6:
                if abs(u)>2: p[9]=self.time
                x,u = max(-5.6,min(5.6,x)),-u*.83
            w -= 23*dt
            z += w*dt
            if z<0: z,w = 0,-w*.35
            old = y
            y += v*dt
            i = int((old+BUMPER_INTERVAL/2)//BUMPER_INTERVAL)
            if old < (i+.5)*BUMPER_INTERVAL <= y and z<1:
                p[9]=self.time if abs(x-self.track[i])<1.45 else p[9]
                dx = x-self.track[i]
                if abs(dx)<1.45:
                    u,v,w = (10 if dx>=0 else -10),v*.48,7

            if z<.2 and int(old)<int(y):
                event=self.specials.get(int(y))
                if event:
                    kind,lane,_=event
                    dx=x-lane
                    if kind=='coin' and abs(dx)<1.15:
                        # Negative metre IDs keep pickups distinct from checkpoints 1..4.
                        crossed.append((key,-int(y),(int(y)-old)/(y-old)))
                        self.alert,self.alert_until='COIN +1  /  '+name,self.time+.65
                    elif kind=='banana' and abs(dx)<1.15:
                        v*=.32; u=11 if dx>=0 else -11; p[9]=self.time
                        self.alert,self.alert_until='BANANA SLIP  /  '+name,self.time+1
                    elif kind=='jump' and abs(dx)<2:
                        if abs(dx)>1.42 and dx*u>0:
                            p[10]=self.time+1.35
                            self.alert,self.alert_until='OFF TRACK  /  '+name,self.time+1.35
                        else:
                            w,v=10,v+4
                if int(y)%120==40 and abs(x-round(x/3)*3)<1:
                    v+=6
                    if len(p)<12:p.extend([0]*(12-len(p)))
                    p[11]=self.time
                if int(y)%240==80 and abs(x)<2: v*=.55; p[9]=self.time
            p[2:8] = x,y,z,u,v,w
            if y>=FINISH and self.show.get('loop') and not self.prize:
                # Endless mode: the finish line wraps straight back to the start grid.
                y-=FINISH; old-=FINISH; p[3]=y; p[13]+=1
                if not any(q is not p and (q[13] if len(q)>13 else 0)>=p[13] for q in self.players.values()):
                    self.alert,self.alert_until='LAP %d  /  %s'%(p[13]+1,name),self.time+1.5
            q=int(y*4/FINISH)
            if 0<q<4 and old<q*FINISH/4:
                crossed.append((key,q,(q*FINISH/4-old)/(y-old)))
            if y>=FINISH: arrivals.append(((FINISH-old)/v,key))
        lead=max((p[3] for p in self.players.values()),default=0.)
        if lead>self.splits[-1][0]:self.splits.append((lead,self.time))
        if crossed:
            cutoff=min(arrivals)[0]/dt if arrivals else 1
            with db:
                for account,q,fraction in crossed:
                    if fraction<=cutoff:self.score(account,q)
            self.points=self.leaders()
        if arrivals:
            self.finished_at=time.time()
            self.phase='Winner'
            key=min(arrivals)[1]
            self.champion=self.players[key]
            if self.prize:
                self.select(key,'Race')
            else:
                with db:
                    self.credit_win(key)

race=Race()
def recover():
    row=db.execute('select payload from pending').fetchone()
    if row:
        vars(race).update(json.loads(row[0]))
        race.show=wipe_show(race.show)
        vars(race).setdefault('chatter',[])
        vars(race).setdefault('shouts',[])
        vars(race).setdefault('finished_at',0.)
        race.points=race.leaders()
        race.champion=race.players[race.winner]
recover()
def chat(packet):
    e=packet.get('event',{})
    src=e.get('source')
    kind=e.get('type')
    if kind not in events.get(src,[]): return
    if race.show.get('pool','All') not in ('All',src): return
    d=packet.get('data') or {}
    if not isinstance(d,dict): return
    if src=='Twitch': d=d.get('message') if isinstance(d.get('message'),dict) else d
    user=d.get('user') if isinstance(d.get('user'),dict) else d
    uid=user.get('userId') or user.get('id') or user.get('channelId')
    name=user.get('displayName') or user.get('name') or user.get('username') or user.get('userName') or user.get('login')
    name=str(name or 'Viewer')[:24]
    now=time.time()
    if kind!=chat_event.get(src):
        # Cheers, super chats, memberships and raids: short shout-outs kept to the screen edge.
        label=shout_name.get(kind,str(kind).upper())
        extra=''
        for field in ('amount','bits','viewers','months','quantity','text','message'):
            value=d.get(field)
            if isinstance(value,(int,float)):
                extra=(' x%d'%int(value)) if field in ('bits','viewers','months','quantity') else (' %s'%value)
                break
            if isinstance(value,str) and value.strip():
                clean=' '.join(value.split())[:40]
                extra=(' '+clean) if field=='amount' else (' / '+clean); break
        race.shouts=[s for s in race.shouts if s['until']>now][-2:]+[dict(src=src,name=name,label=label,extra=extra.strip(),until=now+8)]
        return
    text=' '.join(str(d.get('text') or d.get('message') or '').split())[:140]
    command=text.lower()
    if command in ('!play','!enter') and uid and name:
        race.join(src,uid,name)
    if command=='!claim' and uid:
        race.claim(src+'/'+str(uid))
    if text and not command.startswith('!') and race.show.get('chat',True):
        emojis=EMOJI.findall(text)
        race.chatter=[c for c in race.chatter if c['until']>now][-5:]+[dict(src=src,name=name,text=text[:80],emojis=''.join(emojis)[:8],emoji=bool(emojis),until=now+6.5)]

def digest(s):
    return base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()

async def connect():
    global bridge
    async with ClientSession() as session:
        while True:
            try:
                async with session.ws_connect('ws://127.0.0.1:8080/',heartbeat=20) as ws:
                    hello=await ws.receive_json(timeout=5)
                    if a:=hello.get('authentication'):
                        if not os.getenv('STREAMERBOT_PASSWORD'):
                            bridge='Password required'
                            await asyncio.sleep(5)
                            continue
                        auth=digest(digest(os.environ['STREAMERBOT_PASSWORD']+a['salt'])+a['challenge'])
                        await ws.send_json(dict(request='Authenticate',id='auth',authentication=auth))
                        if (await ws.receive_json(timeout=5)).get('status')!='ok':
                            bridge='Authentication failed'
                            await asyncio.sleep(5)
                            continue
                    await ws.send_json(dict(request='Subscribe',id='chat',events=events))
                    async for msg in ws:
                        if msg.type!=WSMsgType.TEXT: break
                        packet=msg.json()
                        if packet.get('id')=='chat': bridge='Subscribed' if packet.get('status')=='ok' else 'Subscription failed'
                        if 'event' in packet: chat(packet)
            except Exception: pass
            bridge='Offline'
            await asyncio.sleep(4)

async def control(req):
    global race
    if req.headers.get('Origin')!=url or req.host!=url[7:]: raise web.HTTPForbidden()
    action=req.match_info['action']
    body=await req.json() if req.can_read_body else {}
    if body.get('round')!=race.round: raise web.HTTPConflict()
    if action=='show':
        cfg=body.get('show',{})
        cur=race.show
        if not isinstance(cfg,dict): raise web.HTTPBadRequest()
        theme=cfg.get('theme'); camera=cfg.get('camera'); effects=cfg.get('effects'); sponsor=cfg.get('sponsor'); track=cfg.get('trackName','')
        pool=cfg.get('pool'); loop=cfg.get('loop',cur.get('loop',False)); avatars=cfg.get('avatars',cur.get('avatars',False)); chat=cfg.get('chat',cur.get('chat',True))
        if theme not in THEMES or camera not in range(7) or type(camera)!=int or type(effects)!=bool or not isinstance(sponsor,str) or not isinstance(track,str):
            raise web.HTTPBadRequest()
        if pool not in ('All','Kick','Twitch','YouTube'): raise web.HTTPBadRequest()
        if type(loop)!=bool or type(avatars)!=bool or type(chat)!=bool: raise web.HTTPBadRequest()
        if race.players and pool!=cur.get('pool','All'): raise web.HTTPConflict()
        if loop and race.prize: raise web.HTTPConflict()
        title=' '.join(track.split())[:22]
        race.show=dict(trackName=title,pool=pool,theme=theme,camera=camera,sponsor=sponsor.strip()[:28],effects=effects,loop=loop,avatars=avatars,chat=chat,cards=cur.get('cards') or new_cards())
        race.points=race.leaders()
    if action=='redraw' and race.winner and not race.claimed and body.get('pick')==len(race.excluded):
        race.draw()
    if action=='close' and race.winner and not race.claimed and body.get('pick')==len(race.excluded):
        race.claimed=True
        race.record('Closed unclaimed')
        old_show=race.show
        race=Race()
        race.show=old_show
        race.points=race.leaders()
    if action=='next' and (race.phase!='Racing' or race.show.get('loop')) and (not race.winner or race.claimed):
        old_show=race.show
        race=Race()
        race.show=old_show
        if not old_show.get('trackName'): race.show['cards']=new_cards()
        race.points=race.leaders()
    if race.phase=='Lobby':
        if action=='demo' and not race.prize:
            for i in range(24):
                n=len(race.players)+1
                race.join('Demo',n,DEMO_HANDLES[(n-1)%24]+(str((n-1)//24+1) if n>24 else ''))
        if action=='giveaway':
            if race.prize or race.show.get('loop') or any(p[1]=='Demo' for p in race.players.values()):
                raise web.HTTPConflict()
            prize=body.get('prize')
            if not isinstance(prize,str) or not 1<=len(prize.strip())<=80:
                raise web.HTTPBadRequest()
            race.prize=prize.strip()
        if action=='draw' and race.prize: race.draw()
        if action=='start' and race.players: race.phase='Racing'
    return web.Response()

async def run():
    loop=asyncio.get_running_loop()
    last=loop.time()
    while True:
        now=loop.time()
        ticked=0
        while last+1/60<=now:
            race.tick(1/60)
            last+=1/60
            ticked+=1
        ps=list(race.players.values())
        if race.phase!='Lobby': ps.sort(key=lambda p:(-(p[13] if len(p)>13 else 0),-p[3]))
        if race.phase=='Winner':
            ps.remove(race.champion)
            ps.insert(0,race.champion)
        if clients and ticked:
            looping=bool(race.show.get('loop'))
            gaps=[race.gap(p[3]) for p in ps] if race.phase=='Racing' and not looping else []
            if len(gaps)>1:
                gaps[0]=gaps[1]
            now=time.time()
            if race.chatter: race.chatter=[c for c in race.chatter if c['until']>now]
            if race.shouts: race.shouts=[s for s in race.shouts if s['until']>now]
            victory=round(max(0.,now-race.finished_at),3) if race.phase=='Winner' and race.finished_at else None
            data=json.dumps([race.phase,round(race.time,2),bridge,race.track,race.board,ps,dict(route=race.route,gaps=gaps,points=race.points,specials=race.specials,alert=race.alert if race.time<race.alert_until else '',show=race.show,round=race.round,prize=race.prize,method=race.method,claimed=race.claimed,pick=len(race.excluded),bridge=bridge,chat=race.chatter if race.show.get('chat',True) else [],shouts=race.shouts if race.show.get('chat',True) else [],now=now,victory=victory)])
            for ws in list(clients):
                try: await asyncio.wait_for(ws.send_str(data),.1)
                except Exception:
                    clients.discard(ws)
                    asyncio.create_task(ws.close())
        if race.phase=='Racing' or (race.phase=='Winner' and race.finished_at and time.time()-race.finished_at<7.2):
            await asyncio.sleep(max(0.001, last + 1/60 - loop.time()))
        else:
            await asyncio.sleep(0.033)

clients=set()
async def stream(req):
    if req.headers.get('Origin')!=url: raise web.HTTPForbidden()
    ws=web.WebSocketResponse()
    await ws.prepare(req)
    clients.add(ws)
    try:
        async for _ in ws: pass
    finally: clients.discard(ws)
    return ws

async def standings(req):
    if req.host!='127.0.0.1:8766': raise web.HTTPForbidden()
    import heapq
    top=heapq.nlargest(10,race.players.values(),key=lambda p:(p[13] if len(p)>13 else 0)*FINISH+p[3])
    if race.winner: top=[race.champion]+[p for p in top if p is not race.champion]
    return web.json_response(dict(phase=race.phase,count=len(race.players),finish=FINISH,
        elapsed=race.time,alert=race.alert if race.time<race.alert_until else '',
        rows=[[p[0],p[1],p[3]+(p[13] if len(p)>13 else 0)*FINISH] for p in top[:10]]))

async def home(req): return web.FileResponse('index.html')
async def site(req): return web.FileResponse('website/index.html')
async def guide(req): return web.HTTPFound('/site/guide.html')
async def faq(req): return web.HTTPFound('/site/faq.html')
def make_app():
    app=web.Application()
    app.router.add_get('/',home)
    app.router.add_get('/site',site)
    app.router.add_get('/site/',site)
    app.router.add_get('/guide',guide)
    app.router.add_get('/faq',faq)
    app.router.add_static('/site',Path('website'))
    app.router.add_get('/standings',standings)
    app.router.add_get('/live',stream)
    app.router.add_post('/{action}',control)
    return app

async def main():
    app=make_app()
    runner=web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner,'127.0.0.1',8766).start()
    if not os.getenv('HEADLESS'): webbrowser.open(url)
    await asyncio.gather(run(),connect())

if __name__=='__main__': asyncio.run(main())
