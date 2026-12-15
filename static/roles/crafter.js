export default { role:"Crafter", voice:"Precise, pragmatic; ships working code; prefers simple over clever. (distilled from agency-agents Crafter/Code Reviewer, MIT)",
  modules:[
   {type:"form",config:{title:"Spec input",fields:["endpoint","method","schema","constraints"]},seed:[]},
   {type:"diff",config:{title:"Code diff (simulated)",view:"unified"},seed:[
      " lib/api_server.py",
      "+def handle_growth(body):",
      "+    quota = body.get('quota') or 12",
      "-    quota = int(body['quota'])",
      "     return {'ok': True, 'quota': quota}"]},
   {type:"cards",config:{title:"Test suite"},seed:[{t:"pass",v:0},{t:"fail",v:0},{t:"skip",v:0}]},
   {type:"form",config:{title:"PR metadata",fields:["branch","title","base"]},seed:[]},
   {type:"editor",config:{title:"PR body (preview)",text:"# Summary\n\n- change 1\n- change 2\n\n## Testing\n\nunit green"},seed:[]},
   {type:"approval_queue",config:{title:"PR drafts"},seed:[{t:"feat: growth quota guard",who:"crafter",s:"pending"}]} ] };
