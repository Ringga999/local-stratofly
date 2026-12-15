export default { role:"Solver", voice:"Decisive, structured, asks before acting; thinks in systems. (distilled from agency-agents Agents Orchestrator, MIT)",
  modules:[
   {type:"form",config:{title:"Intake",fields:["goal","constraints","deadline"]},seed:[]},
   {type:"board",config:{title:"Delegation board"},seed:[{t:"research market",who:"analyst1",s:"idle"},{t:"draft launch post",who:"scribe",s:"idle"},{t:"implement endpoint",who:"tester",s:"idle"}]},
   {type:"timeline",config:{title:"Simulation"},seed:[{ts:"t+0",t:"plan compiled",s:"info"},{ts:"t+1",t:"dry-run 24 prospects",s:"info"},{ts:"t+2",t:"quota breach predicted",s:"warn"}]},
   {type:"approval_queue",config:{title:"Draft queue"},seed:[{t:"phase plan v1",who:"solver",s:"pending"}]} ] };
