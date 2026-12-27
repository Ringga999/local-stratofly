// Read-only capture + ranked identity hints: login-link (sidebar profile) vs other visible names; never cookies; actions only after popup Approve.
(function () {
  var url = window.location.href;
  if (url.indexOf("instagram.com") === -1) return;
  function ident() {
    var login = null, others = [];
    try {
      var prof = document.querySelectorAll('a[aria-label*="Profile" i], a[aria-label*="Profil" i]');
      for (var p = 0; p < prof.length && !login; p++) {
        var hm = (prof[p].getAttribute("href") || "").match(/^\/([A-Za-z0-9._]{1,30})\/$/);
        if (hm) login = hm[1];
      }
      if (!login) {
        var nav = document.querySelectorAll('nav a[href^="/"], div[role="navigation"] a[href^="/"]');
        if (nav.length) {
          var lm = (nav[nav.length - 1].getAttribute("href") || "").match(/^\/([A-Za-z0-9._]{1,30})\/$/);
          if (lm) login = lm[1];
        }
      }
      var m, re = /"username":"([A-Za-z0-9._]{1,30})"/g, html = document.documentElement.innerHTML || "", guard = 0;
      while ((m = re.exec(html)) && guard < 40) {
        if (m[1] !== login && others.indexOf(m[1]) === -1) others.push(m[1]);
        guard++;
      }
    } catch (e) {}
    return {login: login, others: others.slice(0, 5)};
  }
  function report() {
    try { chrome.runtime.sendMessage({type: "sf_context", payload: {platform: "instagram", url: url, title: document.title, candidates: (function () { var i = ident(); return (i.login ? [i.login] : []).concat(i.others); })()}}); } catch (e) {}
  }
  report();
  chrome.runtime.onMessage.addListener(function (msg, sender, sendResponse) {
    if (!msg) return;
    if (msg.type === "sf_ident") { sendResponse({ok: true, ident: ident()}); return; }
    if (msg.type !== "sf_act") return;
    try {
      if (msg.kind === "like") {
        var btns = document.querySelectorAll("button"); var hit = null;
        for (var i = 0; i < btns.length; i++) {
          var al = (btns[i].getAttribute("aria-label") || "").toLowerCase();
          if (al.indexOf("like") === 0 || al.indexOf("suka") === 0) { hit = btns[i]; break; }
        }
        if (hit) { hit.click(); sendResponse({ok: true, note: "like clicked on page"}); }
        else sendResponse({ok: false, note: "like button not found on this page"});
      } else sendResponse({ok: false, note: "kind not executable yet"});
    } catch (e) { sendResponse({ok: false, note: String(e)}); }
    return true;
  });
})();
