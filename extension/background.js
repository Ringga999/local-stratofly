// Relay read-only page context to engine; origin stays chrome-extension (CSRF guard intact).
chrome.runtime.onMessage.addListener(function (msg, sender, sendResponse) {
  if (msg && msg.type === "sf_context") {
    fetch("http://localhost:8765/api/social/context", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(msg.payload || {})
    }).then(function (r) { return r.json(); }).then(function (j) { sendResponse(j); })
      .catch(function () { sendResponse({ok: false, error: "engine offline"}); });
    return true;
  }
});
