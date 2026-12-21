<p align="center">
  <img src="lib/static/brand/logo.png" alt="Stratofly logo" width="240">
</p>

# Stratofly — local-first multi-agent orchestration (early-stage)

One crew, every free API. Python stdlib server + vanilla JS UI. No frameworks, no build step.
**Status:** early-stage build for hackathon submit (9 Dec 2026). Full release planned Jan 2027.

## Surfaces
| URL | What |
|---|---|
| `/` | Control room: live crew, telemetry, activity, add agent, command crew, memory teaser, Concordium verify |
| `/work` | Workbench: 101 role workspaces (gate modules, Chat, Guide, Packs, Flow, Roles gallery, Voice tab, Audit, Settings), growth ledger + reconcile dryrun |
| `/memory` | Sepolia/local memory: mode & signer, checkpoints, Merkle verify, Etherscan proofs |
| `/ccd` | Concordium identity: register/pin/verify (user-signed only) |

## Quickstart
1. `python -m venv venv && venv\Scripts\activate && pip install -r requirements.txt`
2. `python main.py serve` → http://localhost:8765
3. Paste NVIDIA NIM key (ONBOARD) → Create agent → Open Workbench.

## Guardrails (non-negotiable)
- Draft-first, human final authority; seeds labeled SIMULATED; humans execute.
- Kill-switch server-persisted per agent; dryrun refuses while killed (403).
- Undo on destructive (chat clear/delete-selected, agent remove archive+restore).
- Audit mirrored to SQLite; no on-chain write without explicit human action.
- Free-tier caps enforced server-side (field-named 400s, 500-row cap, 8KB POST cap).

## Verify
`python lib/smoke.py` (health, roles catalog 101, static configs 200, quota 400, POST cap 413).

## Platform notes

- **Voice download (WAV):** requires a Windows host (server-side System.Speech synthesizer). The live OS preview in the Voice tab works on all platforms via browser `speechSynthesis`.
- **On-chain memory anchoring:** optional. `mode=local` is the default; `mode=hybrid` performs user-signed Concordium transactions only, never automatic writes.
