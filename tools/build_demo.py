# tools/build_demo.py - bangun demo_out/ dari UI asli (rewrite path + suntik shim/seed). Dipakai lokal & workflow.
import pathlib, shutil
B = pathlib.Path(__file__).resolve().parent.parent
OUT = B/"demo_out"
if OUT.exists(): shutil.rmtree(OUT)
(OUT/"static").mkdir(parents=True); (OUT/"demo").mkdir(parents=True)
INJ = '<script src="./demo/seed.js"></script><script src="./demo/shim.js"></script></head>'
def prep(name):
    t = (B/"lib"/name).read_text(encoding="utf-8")
    t = t.replace('"/static/', '"./static/').replace("'/static/", "'./static/")
    t = t.replace("location.href='/'", "location.href='./index.html'")
    t = t.replace("</head>", INJ, 1)
    return t
(OUT/"index.html").write_text(prep("app.html"), encoding="utf-8")
(OUT/"work.html").write_text(prep("work.html"), encoding="utf-8")
(OUT/"memory.html").write_text(prep("memory.html"), encoding="utf-8")
shutil.copytree(B/"lib"/"static", OUT/"static", dirs_exist_ok=True)
shutil.copy2(B/"demo"/"seed.js", OUT/"demo"/"seed.js")
shutil.copy2(B/"demo"/"shim.js", OUT/"demo"/"shim.js")
print("BUILD demo_out OK:", sorted(p.name for p in OUT.iterdir()))
