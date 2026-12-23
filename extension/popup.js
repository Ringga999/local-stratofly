const API = "http://localhost:8765";
async function st() {
  const s = document.getElementById("status"), ctx = document.getElementById("ctx");
  try {
    const r = await fetch(API + "/api/social/accounts"); const j = await r.json();
    const acc = (j.accounts || []).find(a => a.mode === "extension");
    if (acc && acc.status === "paired") { s.innerHTML = '<span class="chip">paired</span> ' + acc.handle + ' · ' + acc.platform; }
    else if (acc) { s.textContent = "registered (" + acc.status + ") — tap Connect"; }
    else { s.textContent = "no account yet — add once on dashboard (Connector v2 card)"; }
    const tabs = await chrome.tabs.query({active: true, currentWindow: true});
    const u = (tabs[0] && tabs[0].url) || "";
    ctx.textContent = u.includes("instagram.com") ? ("page: " + (tabs[0].title || u).slice(0, 60)) : "open instagram.com to capture context";
  } catch (e) { s.textContent = "engine offline (localhost:8765)"; }
}
document.getElementById("connect").addEventListener("click", async function () {
  try {
    const r = await fetch(API + "/api/social/pair/self", {method: "POST", headers: {"Content-Type": "application/json"}, body: "{}"});
    const j = await r.json();
    if (!j.ok) { alert(j.error || "connect failed"); }
  } catch (e) { alert("engine offline"); }
  st();
});
st();
