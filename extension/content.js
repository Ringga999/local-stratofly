// Read-only context capture; no auto-execution; cookie stays in browser.
(function() {
  const API = "http://localhost:8765";
  const url = window.location.href;
  const title = document.title;
  if (!url.includes("instagram.com")) return;
  fetch(API + "/api/social/context", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({platform: "instagram", url: url, title: title})
  }).catch(function(){});
})();
