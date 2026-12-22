"""Embed the shared 3D renderer in both standalone views after editing coast.js."""
from pathlib import Path
root=Path(__file__).resolve().parent
engine=(root/'coast.js').read_text(encoding='utf8')
engine+='\nconst meanutArt='+(root/'meanut.json').read_text()+';\n'+(root/'meanut.js').read_text(encoding='utf8')
for name in ('index.html','demo/index.html'):
    page=root/name
    source=page.read_text(encoding='utf8')
    before,rest=source.split('// BEGIN COAST\n')
    _,after=rest.split('// END COAST\n')
    page.write_text(before+'// BEGIN COAST\n'+engine+'// END COAST\n'+after,encoding='utf8')
