window.SF_DEMO_SEED = {
 state: {ok:true, simulated:true, agents:[
  {id:"scout", role:"Engineering", division:"Engineering", state:"idle"},
  {id:"triage", role:"Engineering", division:"Engineering", state:"idle"},
  {id:"tester", role:"Engineering", division:"Engineering", state:"idle"},
  {id:"GrowthOperator", role:"General", division:"General", state:"idle"},
  {id:"VisualizationDesigner", role:"General", division:"General", state:"idle"},
  {id:"SocialMedia", role:"General", division:"General", state:"idle"},
  {id:"Communicator", role:"General", division:"General", state:"idle"},
  {id:"APIDesigner", role:"General", division:"General", state:"idle"},
  {id:"Analyst", role:"General", division:"General", state:"idle"}]},
 activity: {schema:2, simulated:true, events:[
  {ts:1797000000, agent:"connector", state:"working", action:"read", target:"hackernews", bubble:"ok 2 (SIMULATED)", report_id:-1},
  {ts:1796999000, agent:"system", state:"audit", action:"memory.forget", target:"rows", bubble:"count=2", report_id:-1},
  {ts:1796998000, agent:"scout", state:"idle", action:"patrol", target:"repo", bubble:"simulated", report_id:-1}]},
 settings: {ok:true, simulated:true, settings:{}},
 "env-status": {ok:true, simulated:true, providers:[]},
 "free-apis": {ok:true, simulated:true, apis:[]},
 plugins: {ok:true, simulated:true, plugins:[{id:"demo-pack", name:"Demo pack", category:"demo", enabled:false}]},
 "memory/status": {ok:true, simulated:true, mode:"local", roots:{}, agents:["scout","SocialMedia"]},
 "ccd/status": {ok:true, simulated:true, genesis:"testnet", sessionOk:false, tokens:[{id:1595},{id:1596}]},
 "connectors/status": {ok:true, simulated:true, connectors:[
  {id:"hackernews", auth:"public", live_read:true, note:"SIMULATED in static demo"},
  {id:"mastodon", auth:"public", live_read:true, note:"SIMULATED in static demo"},
  {id:"rss", auth:"public", live_read:true, note:"SIMULATED in static demo"},
  {id:"github", auth:"anon-or-token", live_read:true, note:"SIMULATED in static demo"},
  {id:"reddit", auth:"public", live_read:false, note:"blocked-network (honest)"},
  {id:"telegram", auth:"token", live_read:false, note:"needs token"},
  {id:"instagram", auth:"token", live_read:false, note:"needs token"},
  {id:"x", auth:"token", live_read:false, note:"scraping rejected forever"},
  {id:"linkedin", auth:"token", live_read:false, note:"scraping rejected forever"}]},
 "connectors/read": {ok:true, simulated:true, platform:"hackernews", items:[
  {title:"[STATIC DEMO] simulated item 1 - run local engine for live reads", url:"https://github.com/Ringga999/local-stratofly", source:"demo"},
  {title:"[STATIC DEMO] simulated item 2 - on-chain proofs remain real (see links)", url:"https://github.com/Ringga999/local-stratofly", source:"demo"}]},
 proofs: {ok:true, simulated:true, links:[
  {label:"Concordium checkpoint TX db834f39 (token 1596)", url:"https://testnet.ccdscan.io/?dcount=1&dentity=transaction&dhash=db834f39"},
  {label:"Concordium register TX 1d5225cf (token 1595)", url:"https://testnet.ccdscan.io/?dcount=1&dentity=transaction&dhash=1d5225cf"},
  {label:"Stellar horizon testnet (live public read)", url:"https://horizon-testnet.stellar.org"}]}
};