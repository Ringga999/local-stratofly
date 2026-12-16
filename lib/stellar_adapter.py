import os, json, hashlib, time, base64, pathlib
from stellar_sdk import Server, Keypair, TransactionBuilder, Network, Asset
from lib import memory

_B = pathlib.Path(__file__).resolve().parent.parent
def _env():
    d = {}
    p = _B/".env"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1); d[k.strip()] = v.strip()
    return d

def _server():
    return Server(horizon_url=_env().get("HORIZON_URL", "https://horizon-testnet.stellar.org"))

def fingerprint(agent):
    rows = memory.list_entries(agent, 200)
    return hashlib.sha256(json.dumps(rows, sort_keys=True).encode("utf-8")).hexdigest()

def anchor(agent):
    if not agent: return {"ok": False, "error": "agent required (?agent=...)"}
    sec = _env().get("STELLAR_SECRET")
    if not sec: return {"ok": False, "error": "STELLAR_SECRET missing in .env"}
    try:
        root = fingerprint(agent)
        srv = _server(); kp = Keypair.from_secret(sec)
        acc = srv.load_account(kp.public_key)
        tx = (TransactionBuilder(source_account=acc, network_passphrase=Network.TESTNET_NETWORK_PASSPHRASE, base_fee=100)
              .append_payment_op(destination=kp.public_key, amount="0.00001", asset=Asset.native())
              .add_hash_memo(bytes.fromhex(root))
              .set_timeout(60).build())
        tx.sign(kp)
        resp = srv.submit_transaction(tx)
        txh = resp.get("hash") if isinstance(resp, dict) else resp.hash
        memory.set_kv("stellar:" + agent, json.dumps({"tx": txh, "root": root, "ts": time.time()}))
        memory.log_event(agent, "working", "stellar.anchor", "testnet", "root=" + root[:12], -1)
        return {"ok": True, "tx": txh, "root": root,
                "horizon": "https://horizon-testnet.stellar.org/transactions/" + txh}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def proof(agent):
    rec = memory.get_kv("stellar:" + agent)
    if not rec: return {"ok": False, "error": "no anchor yet for " + str(agent)}
    d = json.loads(rec)
    try:
        tx = _server().transactions().transaction(d["tx"]).call()
        mt = tx.get("memo_type"); memo = tx.get("memo")
        match = False
        if mt == "hash" and memo:
            match = base64.b64decode(memo).hex() == d["root"]
        return {"ok": True, "tx": d["tx"], "root": d["root"], "memo_type": mt, "match": match,
                "horizon": "https://horizon-testnet.stellar.org/transactions/" + d["tx"]}
    except Exception as e:
        return {"ok": False, "error": str(e)}
