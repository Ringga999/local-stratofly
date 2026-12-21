import pathlib, subprocess, sys, tempfile
p = pathlib.Path(sys.argv[1]) / "work.html"
s = p.read_text(encoding="utf-8")
i = s.rfind("<script>")
j = s.find("</script>", i)
js = s[i+8:j]
f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
f.write(js); f.close()
r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
print("NODE_CHECK", r.returncode, (r.stderr or r.stdout)[:400])
sys.exit(r.returncode)
