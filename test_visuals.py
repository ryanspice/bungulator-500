"""Canvas-level checks for avatar skins, chat clouds, shout-outs, loop HUD and hidden titles."""
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='msedge')
    p = b.new_page()
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.goto(Path('demo/index.html').resolve().as_uri())
    p.wait_for_function("typeof coast==='function'")
    res = p.evaluate("""()=>{
      const low=document.createElement('canvas');low.width=405;low.height=300
      const g=low.getContext('2d',{willReadFrequently:true})
      function paint(args){g.clearRect(0,0,405,300);coast(low)(args)}
      function pixels(){return g.getImageData(0,0,405,300).data}
      function diff(a,b){let n=0;for(let i=0;i<a.length;i++)if(Math.abs(a[i]-b[i])>8)n++;return n}
      const base={s:200,pack:[{x:0,z:200,h:0,col:1,name:'Alice',boost:0,laps:0},{x:1,z:198,h:0,col:2,name:'Bob',boost:0,laps:0}],route:[[0,0],[2,1],[0,0]],trackName:'Test Bay',specials:{},alert:'',time:2,track:gates,finish:raceLength,ready:false,done:false,mode:1,effects:false}
      paint({...base,avatars:false}); const classic=pixels()
      paint({...base,pack:base.pack.map(p=>({...p,avatar:{skin:3,initial:p.name[0],src:'Twitch'}}))}); const avatar=pixels()
      const avatarDiff=diff(classic,avatar)
      paint({...base}); const before=pixels()
      const now=Date.now()/1000
      paint({...base,chat:[{name:'Flo',text:'hello 🐒',emoji:true,emojis:'🐒',until:now+5}],shouts:[{label:'CHEER',name:'King',extra:'x500',until:now+5}]}); const after=pixels()
      const overlayDiff=diff(before,after)
      paint({...base,chat:[{name:'Flo',text:'hello',emoji:false,emojis:'',until:now-1}],shouts:[{label:'CHEER',name:'King',extra:'x500',until:now-1}]}); const expired=pixels()
      const expiredDiff=diff(before,expired)
      paint({...base,loop:true,pack:base.pack.map(p=>({...p,laps:2}))}); const loopPx=pixels()
      const loopDiff=diff(before,loopPx)
      let threw=false;try{paint({...base,trackName:'',ready:true});paint({...base,trackName:'',ready:false})}catch(e){threw=String(e)}
      return [avatarDiff,overlayDiff,expiredDiff,loopDiff,threw]
    }""")
    print(res, errors)
    assert not errors and res[4] is False
    assert res[0] > 150, 'avatar skins do not change rendered marbles'
    assert res[1] > 150, 'chat/shout overlays do not draw'
    assert res[2] == 0, 'expired overlays still draw'
    assert res[3] > 20, 'loop HUD does not change'
    b.close()
    print('PASS avatar skins, chat clouds, shout-outs, expiry, loop HUD, empty title')
