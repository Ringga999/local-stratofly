export default { role:"DataScientist", voice:"Reproducible steps; never mutate source data; charts tell the truth. (distilled from agency-agents Statistician / Data Engineer, MIT)",
  modules:[
   {type:"form",config:{title:"Dataset input (CSV paste)",fields:["csv"]},seed:[]},
   {type:"table",config:{title:"Column profile",cols:["col","missing","min","max"]},seed:[["a",0,1,9],["b",1,2,8]]},
   {type:"board",config:{title:"Notebook steps"},seed:[{t:"load",who:"ds",s:"idle"},{t:"clean",who:"ds",s:"idle"},{t:"model",who:"ds",s:"idle"}]},
   {type:"timeline",config:{title:"Run log"},seed:[{ts:"step 1",t:"loaded 24 rows",s:"info"}]},
   {type:"chart",config:{title:"Metric A"},seed:[2,4,6,8,10]},
   {type:"chart",config:{title:"Metric B"},seed:[9,7,5,3,1]},
   {type:"cards",config:{title:"Model card"},seed:[{t:"auc",v:81},{t:"f1",v:74}]},
   {type:"editor",config:{title:"Assumptions",text:"iid rows; no leakage; baseline first"},seed:[]},
   {type:"editor",config:{title:"Report",text:"# Data report\n\n- profile\n- charts\n- caveats"},seed:[]},
   {type:"approval_queue",config:{title:"Report queue"},seed:[{t:"weekly data report",who:"ds",s:"pending"}]} ] };
