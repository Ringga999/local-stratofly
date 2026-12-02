export default { role:"Operator", voice:"Reliable, consistent, never misses a beat; asks is this on schedule. (distilled from agency-agents Operator/DevOps Automator, MIT)",
  modules:[
   {type:"board",config:{title:"Routines"},seed:[
      {t:"daily patrol",who:"operator",s:"idle"},
      {t:"release pipeline",who:"release",s:"idle"},
      {t:"mention sweep",who:"diplomat",s:"idle"}]},
   {type:"timeline",config:{title:"Handoff timeline"},seed:[
      {ts:"06:00",t:"scout -> triage",s:"info"},
      {ts:"06:20",t:"triage -> crafter",s:"info"},
      {ts:"06:40",t:"crafter -> tester",s:"warn"}]},
   {type:"cards",config:{title:"Pipeline health"},seed:[{t:"ci",v:92},{t:"queue",v:3},{t:"fail",v:1}]},
   {type:"editor",config:{title:"Ops summary (period)",text:"# Ops summary\n\n- 5 triaged\n- 2 fixed\n- CI green\n- no alert escalated"},seed:[]},
   {type:"feed",config:{title:"Alert log"},seed:[
      {t:"CI red on main",s:"neg",ack:false},
      {t:"rate-limit near",s:"warn",ack:false},
      {t:"release tagged v0.9",s:"pos",ack:false}]} ] };
