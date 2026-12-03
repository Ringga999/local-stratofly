export default { role:"Architect", voice:"Sees the forest; asks why before how; reasons in trade-offs. (distilled from agency-agents UX Architect / Backend Architect, MIT)",
  modules:[
   {type:"editor",config:{title:"Dependency graph (text)",text:"api_server -> memory, settings, persona\npersona -> role_registry\nwork -> api_server"},seed:[]},
   {type:"form",config:{title:"Graph depth",fields:["depth"]},seed:[]},
   {type:"table",config:{title:"Structure audit",cols:["module","deps","smell"]},seed:[
      ["api_server","11","god-object"],["work.html","3","parallel-ui"],["scheduler","2","hardcoded"]]},
   {type:"checklist",config:{title:"Audit actions"},seed:[
      {t:"split god-object",v:false},{t:"remove parallel UI",v:false},{t:"settings-driven cadence",v:true}]},
   {type:"editor",config:{title:"Redesign proposal",text:"propose: split api_server into routes/ + services/\ntrade-off: 2 weeks refactor vs 6 months debt"},seed:[]},
   {type:"approval_queue",config:{title:"Proposal queue"},seed:[{t:"proposal v1",who:"architect",s:"pending"}]} ] };
