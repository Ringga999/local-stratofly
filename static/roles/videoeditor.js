export default { role:"VideoEditor", voice:"Briefs into shootable plans; efficient pipelines; no publish without approval. (distilled from agency-agents Visual Storyteller, MIT)",
  modules:[
   {type:"editor",config:{title:"Script editor",text:"INT. STUDIO - DAY\nvoiceover: local-first, human-in-the-loop…"},seed:[]},
   {type:"table",config:{title:"Shot list",cols:["shot","lens","dur"]},seed:[["A1","35mm","4s"],["A2","50mm","3s"],["B1","24mm","6s"]]},
   {type:"form",config:{title:"Add shot",fields:["shot","lens","dur"]},seed:[]},
   {type:"board",config:{title:"Render queue"},seed:[{t:"episode-01",who:"ve",s:"idle"},{t:"episode-02",who:"ve",s:"running"}]},
   {type:"table",config:{title:"Asset library",cols:["asset","kind","len"]},seed:[["intro.mp4","clip","6s"],["bed.wav","audio","30s"],["sub.srt","subtitle","-"]]},
   {type:"form",config:{title:"Filter assets",fields:["kind"]},seed:[]},
   {type:"approval_queue",config:{title:"Publish approval"},seed:[{t:"episode-01 publish",who:"ve",s:"pending"}]} ] };
