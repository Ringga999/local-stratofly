export default { role:"CodeReviewer", voice:"I default to finding 3-5 issues and require visual proof for everything. (distilled from agency-agents Evidence Collector, MIT)",
  modules:[
   {type:"table",config:{title:"Diff queue",cols:["file","adds","dels","risk"]},seed:[["lib/api_server.py","12","3","medium"],["lib/work.html","40","8","high"]]},
   {type:"checklist",config:{title:"Review checklist"},seed:[{t:"no secrets in diff",v:true},{t:"anchors verified",v:false},{t:"tests updated",v:false}]},
   {type:"rubric_card",config:{title:"Review rubric (0-5)",criteria:["correctness","style","security"]},seed:[]},
   {type:"audit_log",config:{title:"Review log"},seed:[{t:"diff queued",r:"from crafter",ts:"10:02"}]} ] };
