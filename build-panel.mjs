import {compile} from 'svelte/compiler'
import {build} from 'esbuild'
import fs from 'node:fs'
const js=compile(fs.readFileSync('Broadcast.svelte','utf8'),{filename:'Broadcast.svelte',generate:'client'}).js.code
const mountCode=`
import {mount} from "svelte";
if(!obs) mount(Broadcast,{target:document.querySelector("#desk"),props:{
 initial:()=>({...giftState.show}),
 save:async show=>{
  const r=await fetch("/show",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({round:giftState.round,show})});
  return {ok:r.ok, message:r.ok?'':(r.status===409?'Lobby locked: entries pool or giveaway active':'Connection issue — try again')};
 },
 status:()=>({bridge:giftState.bridge||'Offline',phase:giftState.phase||'',players:giftState.players||0})
}})
`
let result=await build({stdin:{contents:js.replace('export default function','function')+mountCode,resolveDir:process.cwd()},bundle:true,minify:true,write:false,platform:'browser'})
let html=fs.readFileSync('index.html','utf8')
fs.writeFileSync('index.html',html.split('<!-- desk -->')[0]+'<!-- desk -->\n<script>'+result.outputFiles[0].text+'</script>\n')
