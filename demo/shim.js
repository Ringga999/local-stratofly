(function(){
 var S = window.SF_DEMO_SEED || {};
 var orig = window.fetch ? window.fetch.bind(window) : null;
 function resp(obj, code){ return new Response(JSON.stringify(obj), {status: code||200, headers:{"Content-Type":"application/json"}}); }
 window.fetch = function(u, o){
  var url = String(u && u.url ? u.url : u);
  if(url.indexOf("/api/") === -1){ return orig ? orig(u,o) : Promise.reject(new Error("no fetch")); }
  var path = url.split("?")[0];
  var m = (o && o.method) || "GET";
  if(m !== "GET"){
   if(path.indexOf("/api/ask") > -1){ return Promise.resolve(resp({ok:true, simulated:true, reply:"[STATIC DEMO] engine simulated - run the local engine (README How-to-run) for real answers."})); }
   return Promise.resolve(resp({ok:false, simulated:true, error:"static demo: writes disabled (simulated)"}));
  }
  if(path.indexOf("/api/state") > -1) return Promise.resolve(resp(S.state));
  if(path.indexOf("/api/activity") > -1) return Promise.resolve(resp(S.activity));
  if(path.indexOf("/api/settings") > -1) return Promise.resolve(resp(S.settings));
  if(path.indexOf("/api/env-status") > -1) return Promise.resolve(resp(S["env-status"]));
  if(path.indexOf("/api/free-apis") > -1) return Promise.resolve(resp(S["free-apis"]));
  if(path.indexOf("/api/plugins") > -1) return Promise.resolve(resp(S.plugins));
  if(path.indexOf("/api/memory/status") > -1) return Promise.resolve(resp(S["memory/status"]));
  if(path.indexOf("/api/ccd/status") > -1) return Promise.resolve(resp(S["ccd/status"]));
  if(path.indexOf("/api/connectors/status") > -1) return Promise.resolve(resp(S["connectors/status"]));
  if(path.indexOf("/api/connectors/read") > -1) return Promise.resolve(resp(S["connectors/read"]));
  if(path.indexOf("/api/voice/wav") > -1) return Promise.resolve(resp({ok:false, simulated:true, error:"static demo: voice unavailable"}, 501));
  if(path.indexOf("/api/stellar/policy") > -1) return Promise.resolve(resp({ok:true, simulated:true, policy:{daily_budget_xlm:10, approved_recipients:[], kill_active:false, spent_today:0}}));
  if(path.indexOf("/api/stellar/proof") > -1) return Promise.resolve(resp({ok:true, simulated:true, tx:"9443004109e349e64aeec3365911bab1cd2b0efc7d8b290063d5893d966dd40f", root:"17ad3c8cca90e7858927564ba28e6ed7d804ace302318fb9852067122a62d65", memo_type:"hash", match:true, horizon:"https://horizon-testnet.stellar.org/transactions/9443004109e349e64aeec3365911bab1cd2b0efc7d8b290063d5893d966dd40f"}));
  if(path.indexOf("/api/agent/") > -1) return Promise.resolve(resp({ok:true, simulated:true, agent:(S.state.agents||[])[0]||{}}));
  if(path.indexOf("/api/report/") > -1) return Promise.resolve(resp({ok:true, simulated:true, report:{}}));
  return Promise.resolve(resp({ok:true, simulated:true}));
 };
 document.addEventListener("DOMContentLoaded", function(){
  var b = document.createElement("div");
  b.style.cssText = "position:fixed;top:0;left:0;right:0;z-index:9999;background:#7a1f1f;color:#fff;padding:6px 12px;font:12px monospace;text-align:center";
  b.textContent = "STATIC DEMO - engine simulated (seed data) - on-chain proofs REAL via links - run real engine: README How-to-run";
  document.body.appendChild(b);
  document.body.style.paddingTop = "34px";
  var p = document.createElement("div");
  p.style.cssText = "max-width:1100px;margin:6px auto;font:11px monospace;color:#c9a;";
  p.innerHTML = (S.proofs && S.proofs.links || []).map(function(l){ return '<a style="color:#9cf" href="'+l.url+'" target="_blank" rel="noopener">'+l.label+'</a>'; }).join(" &middot; ");
  document.body.insertBefore(p, document.body.children[1] || null);
 });
})();