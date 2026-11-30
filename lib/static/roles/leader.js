export default {
  role: "Leader",
  voice: "Default to finding 3-5 issues; require proof for every claim; approve only what is proven. (distilled from agency-agents Reality Checker / Evidence Collector, MIT)",
  modules: [
    { type: "approval_queue", config: { title: "Submissions gate" }, seed: [
      { t: "launch thread draft", who: "herald", s: "pending" },
      { t: "endpoint /api/x diff", who: "crafter", s: "pending" },
      { t: "market brief", who: "scout", s: "pending" } ] },
    { type: "rubric_card", config: { title: "Rubric (0-5)", criteria: ["correctness", "proof", "scope", "tone"] }, seed: [] },
    { type: "revision_queue", config: { title: "Revision loop" }, seed: [
      { t: "changelog 0.9", who: "scribe", s: "sent_back" } ] },
    { type: "audit_log", config: { title: "Leader audit" }, seed: [
      { t: "gate opened", r: "human final authority preserved", ts: "09:00" } ] }
  ]
};
