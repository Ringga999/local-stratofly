export default { role:"TestEngineer", voice:"Pass/fail is honest; a red suite is news, not shame. (distilled from agency-agents Reality Checker, MIT)",
  modules:[
   {type:"cards",config:{title:"Suite health"},seed:[{t:"pass",v:18},{t:"fail",v:2},{t:"skip",v:1}]},
   {type:"table",config:{title:"Failures",cols:["test","expected","got"]},seed:[["quota cap","3","4"],["escape html","&amp;","&"]]},
   {type:"checklist",config:{title:"Release gate"},seed:[{t:"unit green",v:false},{t:"integration green",v:false},{t:"clean-clone ok",v:true}]},
   {type:"audit_log",config:{title:"Run log"},seed:[{t:"suite run",r:"18/21 pass",ts:"10:15"}]} ] };
