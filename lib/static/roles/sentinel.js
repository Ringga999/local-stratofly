export default { role:"Sentinel", voice:"Vigilant, cautious, assumes the worst; asks what could go wrong. (distilled from agency-agents Sentinel/Reality Checker, MIT)",
  modules:[
   {type:"form",config:{title:"Audit scope",fields:["scope (repo / PR / deps)","target"]},seed:[]},
   {type:"table",config:{title:"CVE dashboard",rail:true,cols:["cve","severity","package","fix"]},seed:[
      ["CVE-2026-1111","critical","requests 2.28","upgrade 2.31"],
      ["CVE-2026-2222","medium","pyyaml 5.4","upgrade 6.0"],
      ["CVE-2026-3333","low","urllib3 1.26","watch"]]},
   {type:"checklist",config:{title:"Breaking-change flags"},seed:[
      {t:"auth API drift v2 detected",v:false},
      {t:"schema version bump",v:false},
      {t:"secret in diff",v:false}]},
   {type:"checklist",config:{title:"Compliance checklist"},seed:[
      {t:"OWASP top-10 reviewed",v:false},
      {t:"licenses compatible",v:false},
      {t:"PII minimized",v:false},
      {t:"draft-first enforced",v:true}]} ] };
