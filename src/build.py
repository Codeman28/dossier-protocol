"""Inline the bank screenshot into the template -> one self-contained HTML file."""
import base64, pathlib, sys
here = pathlib.Path(__file__).parent
img = base64.b64encode((here / "vcb-home.webp").read_bytes()).decode()
enc = lambda f: "data:image/webp;base64," + base64.b64encode((here / f).read_bytes()).decode()
html = (here / "template.html").read_text(encoding="utf-8").replace("__BG_EXIM__", enc("exim-home.webp")).replace("__BG_TP__", enc("tp-home.webp")).replace("__BG__", "data:image/webp;base64," + img)
out = here.parent / "Dossier-demo-v2.html"
out.write_text(html, encoding="utf-8")
print(out, len(html))
