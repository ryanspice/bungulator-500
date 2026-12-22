<script>
 let { initial, save, status } = $props()
 const blank = () => ({trackName:'',pool:'All',theme:'Sunset',sponsor:'',camera:0,effects:true,loop:false,avatars:false,chat:true,cards:[]})
 let cfg = $state(blank())
 let note = $state('')
 let ok = $state(true)
 let dirty = $state(false)
 let live = $state({bridge:'Offline',phase:'Lobby',players:0})
 $effect(() => {
  if (!status) return
  const tick = () => { live = status() }
  tick()
  const id = setInterval(tick, 800)
  return () => clearInterval(id)
 })
 function openPanel(event){
  if(!event.currentTarget.parentElement.open){
   cfg = {...blank(), ...initial()}
   cfg.cards = [...(cfg.cards || [])]
   note = ''
   dirty = false
  }
 }
 function pick(name){
  cfg.trackName = cfg.trackName === name ? '' : name
  dirty = true
 }
 function apply(){
  save($state.snapshot(cfg)).then(res => {
   ok = !!res.ok
   note = res.ok ? 'On air ✓' : (res.message || 'Check pool lock or connection')
   if (res.ok) dirty = false
  })
 }
 const online = $derived(live.bridge === 'Subscribed')
 const palette = {Sunset:'#ff7a3c', Lagoon:'#16c9b0', Candy:'#ff5fc8'}
</script>
<details>
 <summary onclick={openPanel}>Broadcast settings</summary>
 <div class="desk-head">
  <span class="pill" class:ok={online} class:warn={!online}>Streamer.bot · {live.bridge || 'Offline'}</span>
  <span class="pill">{live.phase || 'Lobby'} · {live.players || 0} racers</span>
 </div>
 {#if !online}
 <div class="quick-connect">
  <b>Quick connect</b>
  <ol>
   <li>Open Streamer.bot → <em>Servers → WebSocket Server</em>.</li>
   <li>Start it on <code>127.0.0.1:8080</code> (auth off, or set <code>STREAMERBOT_PASSWORD</code>).</li>
   <li>Connect the Twitch, Kick and YouTube accounts you want in this lobby.</li>
  </ol>
  <p>This card reconnects by itself every 4 seconds. Full walkthrough in the <a href="/guide" target="_blank" rel="noopener">how-to guide</a>.</p>
 </div>
 {/if}
 <div class="desk-section">
  <h4>Track name</h4>
  <p class="hint">Pick a card or type your own. Leave it blank to keep the name hidden on stream.</p>
  <div class="cards" role="group" aria-label="Track name cards">
   {#each cfg.cards || [] as name (name)}
    <button type="button" class="card" class:selected={cfg.trackName === name} aria-pressed={cfg.trackName === name} onclick={() => pick(name)}>{name}</button>
   {/each}
  </div>
  <label>Custom name <input maxlength="22" bind:value={cfg.trackName} oninput={() => dirty = true} placeholder="Type your own track name"/></label>
 </div>
 <div class="desk-section">
  <h4>Look &amp; feel</h4>
  <label>Palette <select bind:value={cfg.theme} onchange={() => dirty = true}><option>Sunset</option><option>Lagoon</option><option>Candy</option></select></label>
  <div class="swatches" aria-hidden="true">
   {#each Object.entries(palette) as [name, col] (name)}
    <button type="button" class="swatch" class:selected={cfg.theme === name} style={`--sw:${col}`} onclick={() => { cfg.theme = name; dirty = true }}>{name}</button>
   {/each}
  </div>
  <label>Camera <select bind:value={cfg.camera} onchange={() => dirty = true}>
   {#each ['Director','Chase','Aerial','Sweep','Finish','Grandstand','Overhead'] as name, i (name)}
    <option value={i}>{name}</option>
   {/each}
  </select></label>
  <label class="toggle"><input type="checkbox" bind:checked={cfg.effects} onchange={() => dirty = true}/> Impact sparks &amp; speed trails</label>
 </div>
 <div class="desk-section">
  <h4>Show modes</h4>
  <label class="toggle"><input id="loop" type="checkbox" bind:checked={cfg.loop} onchange={() => dirty = true}/> Endless loop race
   <small>Finish line wraps straight back to the start. No winner screen; turn off for giveaways.</small></label>
  <label class="toggle"><input id="avatars" type="checkbox" bind:checked={cfg.avatars} onchange={() => dirty = true}/> Avatar mode / skinned balls
   <small>Each account gets a persistent pattern, initial and platform ring.</small></label>
  <label class="toggle"><input id="chat" type="checkbox" bind:checked={cfg.chat} onchange={() => dirty = true}/> Chat clouds &amp; donation shout-outs
   <small>Chat bubbles and cheers/memberships hug the free screen edges.</small></label>
 </div>
 <div class="desk-section">
  <h4>Lobby &amp; sponsor</h4>
  <label>Entries <select bind:value={cfg.pool} onchange={() => dirty = true}><option value="All">All three platforms</option><option value="Twitch">Twitch only</option><option value="YouTube">YouTube only</option><option value="Kick">Kick only</option></select></label>
  <small>Set before the first entry; it locks once someone joins.</small>
  <label>Sponsor <input maxlength="28" bind:value={cfg.sponsor} oninput={() => dirty = true} placeholder="Display name (optional)"/></label>
 </div>
 <div class="desk-apply">
  <button id="apply" type="button" onclick={apply}>Apply to stream</button>
  <output class:ok={ok} class:bad={!ok}>{dirty && !note ? 'Unsaved changes' : note}</output>
 </div>
</details>
