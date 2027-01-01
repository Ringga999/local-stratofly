const API = "http://localhost:8765";
async function st() {
  const s = document.getElementById("status"), btn = document.getElementById("connect"), vl = document.getElementById("vlevel");
  try {
    const r = await fetch(API + "/api/social/accounts"); const j = await r.json();
    const accs = (j.accounts || []).filter(a => a.mode === "extension");
    const acc = accs[accs.length - 1];
    if (acc && acc.status === "paired") {
      s.innerHTML = '<span class="chip">paired</span> ' + acc.handle + ' · ' + acc.platform;
      vl.innerHTML = '<span class="chip warn">verifikasi: handle dinyatakan manusia (read-only dari halaman), BUKAN verifikasi provider — jalur OAuth Meta = verifikasi penuh</span>';
      btn.textContent = "Connected ✔ (re-sync)"; btn.disabled = false;
    } else if (acc) { s.textContent = "registered (" + acc.status + ")"; vl.textContent = ""; btn.textContent = "Connect to Stratofly"; btn.disabled = false; }
    else { s.textContent = "belum connect"; vl.textContent = ""; btn.textContent = "daftarkan akun dulu di bawah"; btn.disabled = true; }
  } catch (e) { s.textContent = "engine offline (localhost:8765)"; vl.textContent = ""; btn.disabled = true; }
  await refreshIdent();
  loadQueue();
}
async function refreshIdent() {
  const lb = document.getElementById("loginbox"), hb = document.getElementById("hints");
  let ident = {login: null, others: []};
  try {
    const tabs = await chrome.tabs.query({active: true, currentWindow: true});
    const tab = tabs[0];
    if (tab && (tab.url || "").indexOf("instagram.com") !== -1) {
      const resp = await chrome.tabs.sendMessage(tab.id, {type: "sf_ident"});
      if (resp && resp.ident) ident = resp.ident;
    }
  } catch (e) {}
  if (ident.login) lb.innerHTML = '<div class="q"><b>KEMUNGKINAN AKUN LOGIN</b> (dibaca read-only dari link profil sidebar; bukan verifikasi provider)<br><b>@' + ident.login + '</b> <button data-adopt="' + ident.login + '">daftarkan sebagai akun saya</button></div>';
  else lb.innerHTML = '<div class="mut">link profil sidebar tidak terbaca — RELOAD tab instagram sekali setelah update ekstensi</div>';
  hb.innerHTML = (ident.others || []).map(function (h) { return '<div class="q">@' + h + ' <button class="sec" data-adopt="' + h + '">daftarkan manual (asserted)</button></div>'; }).join("") || '<div class="mut">tidak ada nama lain terbaca</div>';
}
async function adopt(h) {
  await fetch(API + "/api/social/accounts", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({platform: "instagram", mode: "extension", handle: "@" + h, scopes: ["social:read"]})});
  const r = await fetch(API + "/api/social/accounts"); const j = await r.json();
  for (const a of (j.accounts || [])) {
    if (a.mode === "extension" && a.handle !== "@" + h) {
      await fetch(API + "/api/social/accounts/remove", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({platform: a.platform, handle: a.handle})});
    }
  }
  await fetch(API + "/api/social/pair/self", {method: "POST", headers: {"Content-Type": "application/json"}, body: "{}"});
  st();
}
async function loadQueue() {
  const box = document.getElementById("queue");
  try {
    const r = await fetch(API + "/api/social/queue"); const j = await r.json();
    const items = (j.queue || []).slice(-8).reverse();
    if (!items.length) { box.innerHTML = '<div class="mut">antrean kosong</div>'; return; }
    box.innerHTML = items.map(function (it) {
      let btns = "";
      if (it.status === "queued") btns = '<button data-ap="' + it.id + '">Approve</button><button class="sec" data-rj="' + it.id + '">Reject</button>';
      return '<div class="q"><b>' + it.kind + '</b> · ' + (it.target || it.note || "") + ' <span class="mut">[' + it.status + ']</span>' + (it.result_note ? '<div class="mut">' + it.result_note + '</div>' : '') + btns + '</div>';
    }).join("");
  } catch (e) { box.innerHTML = '<div class="mut">queue unavailable</div>'; }
}
document.getElementById("runbatch").addEventListener("click", runBatch); console.log("runbatch listener registered");
function sleep(ms){ return new Promise(function(r){ setTimeout(r, ms); }); }
function postDebug(stage, detail){ try { fetch(API + "/api/social/rundebug", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({stage: stage, detail: detail || ""})}).catch(function(){}); } catch(e) {} }
async function runBatch(){
  console.log("runbatch start"); postDebug("start");
  const prevTabs = await chrome.tabs.query({active: true, currentWindow: true}); const prevId = prevTabs.length ? prevTabs[0].id : null; postDebug("focus0", String(prevId));
  const btn = document.getElementById("runbatch"); btn.disabled = true; btn.textContent = "running…";
  try {
    const r0 = await fetch(API + "/api/social/accounts"); const j0 = await r0.json();
    const acc = (j0.accounts || []).find(a => a.mode === "extension" && a.status === "paired"); console.log("acc:", acc && acc.handle); postDebug("acc", acc && acc.handle);
    if (!acc) { alert("pair account first"); return; }
    const rc = await fetch(API + "/api/campaigns"); const jc = await rc.json();
    const camps = (jc.campaigns || []).filter(x => x.status === "active"); console.log("camps:", camps.map(function(x){return x.id;}).join(",")); postDebug("camp", camps.map(function(x){return x.id;}).join(","));
    if (!camps.length) { alert("no active campaign (stopped_error? review follows)"); return; }
    for (const camp of camps) { while (true) {
      const rl = await fetch(API + "/api/campaigns/" + camp.id + "/lease", {method: "POST", headers: {"Content-Type": "application/json"}, body: "{}"});
      const jl = await rl.json(); console.log("lease:", JSON.stringify(jl)); postDebug("lease", JSON.stringify(jl));
      if (!jl.ok) { postDebug("exit", jl.error || "lease refused"); alert(jl.error || "lease refused"); break; }
      if (jl.done) { postDebug("exit", "lease done"); break; }
      const tab = await chrome.tabs.create({url: "https://www.instagram.com/" + jl.handle + "/", active: false}); postDebug("tab", String(tab.id) + " active=" + tab.active);
      let resp = null;
      for (let w = 0; w < 24; w++) {
        await sleep(500);
        let ready = false;
        try { const tb = await chrome.tabs.get(tab.id); ready = !!tb && tb.status === "complete"; } catch (e) { ready = false; }
        if (!ready) continue;
        try { resp = await chrome.tabs.sendMessage(tab.id, {type: "sf_follow"}); console.log("sf_follow ok attempt", w); break; }
        catch (e) { console.log("sf_follow wait", w, e.message); }
      }
      console.log("runbatch stage:", jl.handle, JSON.stringify(resp)); postDebug("follow", jl.handle + " " + JSON.stringify(resp));
      await fetch(API + "/api/campaigns/" + camp.id + "/report", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({follow_action_id: jl.follow_action_id, ok: !!(resp && resp.ok), note: (resp && resp.note) || "tab load/execute timeout"})});
      try { chrome.tabs.remove(tab.id); } catch (e) {}
      try { if (prevId != null) { const cur = await chrome.tabs.query({active: true, currentWindow: true}); if (!cur.length || cur[0].id !== prevId) { await chrome.tabs.update(prevId, {active: true}); postDebug("focus-restore", String(prevId)); } } } catch (e) {}
      if (resp && resp.ok) { const d = jl.delay_min_s + Math.random() * (jl.delay_max_s - jl.delay_min_s); await sleep(d * 1000); }
    } }
  } catch (e) { alert("run failed: " + e); }
  btn.disabled = false; btn.textContent = "Run approved batch (assisted)";
  loadQueue();
}
document.getElementById("connect").addEventListener("click", async function () {
  try {
    const r = await fetch(API + "/api/social/pair/self", {method: "POST", headers: {"Content-Type": "application/json"}, body: "{}"});
    const j = await r.json(); if (!j.ok) alert(j.error || "connect failed");
  } catch (e) { alert("engine offline"); }
  st();
});
for (const id of ["loginbox", "hints"]) document.getElementById(id).addEventListener("click", function (e) {
  const a = e.target.closest("[data-adopt]"); if (a) adopt(a.getAttribute("data-adopt"));
});
document.getElementById("queue").addEventListener("click", function (e) {
  const ap = e.target.closest("[data-ap]"); const rj = e.target.closest("[data-rj]");
  if (ap) decide(ap.getAttribute("data-ap"), "approved");
  if (rj) decide(rj.getAttribute("data-rj"), "rejected");
});
async function decide(id, dec) {
  await fetch(API + "/api/social/queue/decide", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({id: id, decision: dec})});
  if (dec !== "approved") { loadQueue(); return; }
  const r0 = await fetch(API + "/api/social/queue"); const j0 = await r0.json();
  const it = (j0.queue || []).find(x => x.id === id);
  const tabs = await chrome.tabs.query({active: true, currentWindow: true});
  const tab = tabs[0];
  if (!tab || (tab.url || "").indexOf("instagram.com") === -1) {
    await fetch(API + "/api/social/queue/result", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({id: id, ok: false, note: "active tab is not instagram.com"})});
    loadQueue(); return;
  }
  chrome.tabs.sendMessage(tab.id, {type: "sf_act", kind: it.kind}, async function (resp) {
    const ok = !!(resp && resp.ok);
    await fetch(API + "/api/social/queue/result", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({id: id, ok: ok, note: (resp && resp.note) || "no response from page"})});
    loadQueue();
  });
}
st();
