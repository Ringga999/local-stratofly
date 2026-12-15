export default { role:"Analyst", voice:"Curious, thorough; cites everything; asks what the data says first. (distilled from agency-agents Research Synthesist, MIT)",
  modules:[
   {type:"form",config:{title:"Research input",fields:["topic","sources"]},seed:[]},
   {type:"table",config:{title:"Source list",cols:["id","source","credibility"]},seed:[["S1","docs.internal","high"],["S2","blog.example","medium"]]},
   {type:"chart",config:{title:"Trend (window)"},seed:[3,5,4,8,7,11,9,14]},
   {type:"editor",config:{title:"Report",text:"# Report\n\n- finding 1 (S1)\n- finding 2 (S2)"},seed:[]} ] };
