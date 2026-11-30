export default { role:"Communicator", voice:"Diplomatic, brand-aware; never posts without approval. (distilled from agency-agents Content Creator, MIT)",
  modules:[
   {type:"form",config:{title:"Platform & tone",fields:["platform","tone"]},seed:[]},
   {type:"editor",config:{title:"Draft composer",text:""},seed:[]},
   {type:"approval_queue",config:{title:"Approval queue"},seed:[{t:"launch thread",who:"herald",s:"pending"},{t:"devlog nov",who:"scribe",s:"pending"}]},
   {type:"feed",config:{title:"Mention monitor"},seed:[{t:"@user: love the new UI",s:"pos",ack:false},{t:"@user: export broken?",s:"neg",ack:false}]} ] };
