"""Acrescenta os blocos de <out>/<cap>.md à seção MODIFIED do delta da change (cria a seção,
ou o arquivo, se não existir)."""
import pathlib, re, sys
OUT = pathlib.Path(sys.argv[1]); D = pathlib.Path('openspec/changes/organizacao-por-entidades/specs')
for f in sorted(OUT.glob('*.md')):
    blocos = f.read_text().rstrip() + '\n'
    alvo = D / f.stem / 'spec.md'
    if not alvo.exists():
        alvo.parent.mkdir(exist_ok=True)
        alvo.write_text('## MODIFIED Requirements\n\n' + blocos); continue
    t = alvo.read_text()
    m = re.search(r'(?m)^## MODIFIED Requirements\n', t)
    if not m:
        alvo.write_text('## MODIFIED Requirements\n\n' + blocos + '\n' + t); continue
    prox = re.compile(r'(?m)^## ').search(t, m.end())
    fim = prox.start() if prox else len(t)
    alvo.write_text(t[:fim].rstrip() + '\n\n' + blocos + ('\n' + t[fim:] if prox else ''))
