# Stratofly - AGENTS.md (machine-readable run instructions)

## Repository
https://github.com/Ringga999/local-stratofly

## One-command start

    python main.py serve

## Environment variables (in .env, gitignored)
- STELLAR_PUBLIC_KEY=GDZDVLSG4RHBFIY7FQZ3YFHPYJEASAB5EGJ6WFHELGQEEOBIVJSTHNEZ
- STELLAR_SECRET=<redacted in repo>
- HORIZON_URL=https://horizon-testnet.stellar.org
- STELLAR_NETWORK_PASSPHRASE=Test SDF Network ; September 2015

## What runs where
- Python engine + SQLite on localhost:8765
- Stellar testnet for on-chain anchors and payments (see STELLAR.md)

## Static demo (simulated, disclosed)
https://ringga999.github.io/local-stratofly/
