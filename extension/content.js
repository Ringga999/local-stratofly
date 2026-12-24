// Read-only context capture; relayed via service worker; no writes to page; cookie stays in browser.
(function () {
  var url = window.location.href;
  if (url.indexOf("instagram.com") === -1) return;
  try {
    chrome.runtime.sendMessage({type: "sf_context", payload: {platform: "instagram", url: url, title: document.title}});
  } catch (e) {}
})();
