"""Puts the data, D3 and fonts into template.html to give one self-contained, offline index.html."""
import base64
from pathlib import Path
R=Path(__file__).parent; V=R/'vendor'
fonts=''.join("@font-face{font-family:%s;font-weight:%s;src:url(data:font/woff2;base64,%s) format('woff2')}"%(n,w,base64.b64encode((V/f).read_bytes()).decode())
  for n,w,f in (('Spectral',500,'spectral-latin-500-normal.woff2'),('Inter',400,'inter-latin-400-normal.woff2'),('Inter',600,'inter-latin-600-normal.woff2')))
h=(R/'template.html').read_text()
for k,v in (('/*FONTS*/',fonts),('/*D3*/',(V/'d3.min.js').read_text()),('/*DATA*/',(R/'data/data.json').read_text())): h=h.replace(k,v)
(R/'index.html').write_text(h)
