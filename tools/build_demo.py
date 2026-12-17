# tools/build_demo.py - bangun demo_out/ dari UI asli (rewrite path+rute, suntik shim/seed, stub ccd). Lokal & workflow.
import pathlib, shutil
B = pathlib.Path(__file__).resolve().parent.parent
import os
import time as _t
OUT = pathlib.Path(os.environ.get("SF_DEMO_OUT", str(pathlib.Path(os.environ.get("TEMP", "C:\\Temp"))/("stratofly_demo_%d" % int(_t.time())))))
if OUT.exists():
    shutil.rmtree(OUT, ignore_errors=True)
    if OUT.exists():
        print("ABORT: demo_out terkunci - tutup server http 8899 / tunggu OneDrive sync, lalu ulangi"); raise SystemExit(1)
(OUT/"static").mkdir(parents=True); (OUT/"demo").mkdir(parents=True)
INJ = '<script src="./demo/seed.js"></script><script src="./demo/shim.js"></script></head>'
REWRITE = [
 ('"/static/', '"./static/'), ("'/static/", "'./static/"),
 ("location.href='/'", "location.href='./index.html'"),
 ("location.href='/work'", "location.href='./work.html'"),
 ("location.href='/memory'", "location.href='./memory.html'"),
 ('location.href="/work?agent=', 'location.href="./work.html?agent='),
 ("location.href='/work?agent='", "location.href='./work.html?agent='"),
 ("window.open('/ccd','_blank','noopener')", "window.open('./ccd.html','_blank','noopener')"),
 ('data-src="/ccd"', 'data-src="./ccd.html"'),
]
def prep(name):
    t = (B/"lib"/name).read_text(encoding="utf-8")
    for old, new in REWRITE: t = t.replace(old, new)
    t = t.replace("</head>", INJ, 1)
    return t
(OUT/"index.html").write_text(prep("app.html"), encoding="utf-8")
(OUT/"work.html").write_text(prep("work.html"), encoding="utf-8")
(OUT/"memory.html").write_text(prep("memory.html"), encoding="utf-8")
(OUT/"ccd.html").write_text("""<!doctype html><html><head><meta charset="utf-8"><title>Stratofly - Concordium C1 (static demo)</title>
<style>body{background:#0b0e11;color:#dfe7ee;font:14px system-ui;padding:40px;max-width:800px;margin:auto}
.b{background:#7a1f1f;color:#fff;padding:8px 12px;font:12px monospace;text-align:center;margin-bottom:20px}
a{color:#9cf}</style></head><body>
<div class="b">STATIC DEMO - Concordium C1 console requires the LOCAL engine (wallet bridge unavailable here)</div>
<h2>Concordium C1 - honest stub</h2>
<p>The real C1 console (identity register, badge verify, checkpoint signing) runs only with the local engine and a browser wallet.
In this static demo we show the REAL on-chain proofs instead:</p>
<ul>
<li><a href="https://testnet.ccdscan.io/?dcount=1&dentity=transaction&dhash=db834f39" target="_blank" rel="noopener">Checkpoint TX db834f39 (token 1596)</a></li>
<li><a href="https://testnet.ccdscan.io/?dcount=1&dentity=transaction&dhash=1d5225cf" target="_blank" rel="noopener">Register TX 1d5225cf (token 1595)</a></li>
</ul>
<p>Run the real engine: see README "How to run" in the repository.</p>
<p><a href="./memory.html">&larr; back to Memory (demo)</a></p>
</body></html>""", encoding="utf-8")
shutil.copytree(B/"lib"/"static", OUT/"static", dirs_exist_ok=True)
shutil.copy2(B/"demo"/"seed.js", OUT/"demo"/"seed.js")
shutil.copy2(B/"demo"/"shim.js", OUT/"demo"/"shim.js")
print("BUILD demo_out OK:", sorted(p.name for p in OUT.iterdir()))
print("SERVE_DIR:", OUT)
