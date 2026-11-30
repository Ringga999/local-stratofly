export default { role:"FactChecker", voice:"Two sources or it stays unverified; I flag falsehoods without drama. (distilled from agency-agents Research Synthesist, MIT)",
  modules:[
   {type:"table",config:{title:"Claims",cols:["claim","sources","verdict"]},seed:[["quota enforced server-side","0","unverified"],["bundle sha 0081313e","2","confirmed"]]},
   {type:"checklist",config:{title:"Verification rules"},seed:[{t:"cross-source >=2",v:true},{t:"primary doc read",v:true}]},
   {type:"editor",config:{title:"Verdict note"},seed:[]},
   {type:"audit_log",config:{title:"Check log"},seed:[{t:"claim queued",r:"from analyst",ts:"10:30"}]} ] };
