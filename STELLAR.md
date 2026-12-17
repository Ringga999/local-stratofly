# Stratofly - Stellar Full Orbit submission

> Honest disclosure: this repository contains both pre-window substrate (engine, connector, memory) and work done within the 14-29 Dec 2026 window (Stellar adapter, tab, payments, README, video). Only the in-window work is scored per rules section 4.3.

## What this submission does
Agent memory anchored to Stellar testnet with tamper-evident checkpoints, plus an agent wallet with human-set spending limits. Local-first: engine works without chain; chain is the bonus proof.

## How to run

1. Prerequisites
   - Python 3.11+ with stellar-sdk:  pip install stellar-sdk requests
   - Optional Rust + Soroban CLI 30.0.1 for the bonus anchor contract
2. Clone and install

        git clone https://github.com/Ringga999/local-stratofly
        cd local-stratofly
        python -m venv venv
        venv\Scripts\activate
        pip install -r requirements.txt

3. Environment
   - .env contains STELLAR_PUBLIC_KEY, STELLAR_SECRET, HORIZON_URL, STELLAR_NETWORK_PASSPHRASE
   - .env is gitignored; template may be added as .env.example
4. Run

        python main.py serve

   Dashboard at http://localhost:8765/ ; Memory page shows anchored roots and tx proofs.
5. Live demo (simulated, disclosed)
   https://ringga999.github.io/local-stratofly/ - static demo with honesty banner; real proofs via explorer links.

## On-chain references (testnet)
- Stellar account: GDZDVLSG4RHBFIY7FQZ3YFHPYJEASAB5EGJ6WFHELGQEEOBIVJSTHNEZ
- Checkpoint TX: 9443004109e349e64aeec3365911bab1cd2b0efc7d8b290063d5893d966dd40f (root 17ad3c8c..., match:true, verified Horizon)
- Contract ID (Soroban anchor, S1): (populated when S1 lands)
- Concordium references (separate chain): TX db834f39 / 1d5225cf on token 1595/1596

## Honest disclosure
- Engine, connector, memory engine = substrate (built before 14 Dec)
- Stellar adapter (lib/stellar_adapter.py), Memory Stellar tab, agent wallet policy, README/AGENTS/video = in-window (14-29 Dec)
- In-window commits are tagged [Sesi 1]
- Simulated data in static demo is declared; writes disabled in demo
- Smart account kits not yet audited (per Stellar docs) - we use plain account + engine-side policy

## Video
(2-3 min, produced before deadline)
