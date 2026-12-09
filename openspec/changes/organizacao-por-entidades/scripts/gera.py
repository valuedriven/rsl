"""Uso (uma vez, da raiz): gera.py . <out>; ajustes.py <out>; junta.py <out>. junta.py não é
idempotente: rodá-lo de novo duplica os blocos.

Gera blocos MODIFIED (8.1): requisitos das specs principais que citam caminho literal ou
chave antiga, transformados pelo mapeamento antigo -> novo. Escreve em <saida>/<cap>.md, para
revisão antes de entrar nos deltas."""
import re, pathlib, sys
RAIZ = pathlib.Path(sys.argv[1]); SAIDA = pathlib.Path(sys.argv[2]); SAIDA.mkdir(exist_ok=True)
PAT = re.compile(r'\[(dados|documentos|documentos\.protocolo|analise)\]|(?<![\w/])(docs|data|tmp|buscas|analise)/')
# Mapeamento: chaves (de MUDOU em src/rsl/config.py) e decisões do pesquisador (2026-12-09).
CHAVES = [
    (r'\[documentos\.protocolo\] busca', '[protocolo] busca'),
    (r'\[documentos\.protocolo\] analise', '[protocolo] analise'),
    (r'\[documentos\] informacoes_gerais', '[protocolo] geral'),
    (r'\[documentos\] guia', '[protocolo] guia'),
    (r'\[documentos\] sementes', '[protocolo] sementes'),
    (r'\[documentos\] avaliacao', '[gestao] avaliacao'),
    (r'\[documentos\] buscas', '[execucao] buscas'),
    (r'\[documentos\] plano', '[gestao.plano]'),
    (r'\[documentos\] procedimento\b(?!_)', '[protocolo] guia'),
    (r'\[dados\] registro', '[execucao] registro'),
    (r'\[dados\]\s+temporarios', '[temporarios] pasta'),
    (r'\[dados\] execucoes', '[temporarios] execucoes'),
    (r'\[dados\] zotero', '[temporarios] zotero'),
    (r'\[dados\]\s+metadados', '[temporarios] metadados'),
    (r'\[dados\]\s+restauracao', '[temporarios] restauracao'),
    (r'\[dados\] flexoes', '[protocolo] termos'),
    (r'\[analise\]\s+sensibilidade', '[execucao] sensibilidade'),
    (r'\[analise\] pasta', '[execucao] pasta'),
]
CAMINHOS = [
    (r'`data/consulta_bases\.json`', 'o arquivo de `[execucao] registro`'),
    (r'`docs/avaliacao\.toml`', 'o arquivo de `[gestao] avaliacao`'),
    (r'`data/pendencias\.json`', 'o arquivo de `[gestao] pendencias`'),
    (r'`data/historico\.md`', 'o arquivo de `[gestao] decisoes`'),
    (r'`tmp/indicadores_busca\.md`', 'a saída de `[saidas] indicadores`'),
    (r'`tmp/(candidatos|perda|anatomia_consultas|anatomia|leitura_sensibilidade)_scopus\.(csv|md)`',
     r'a saída de `[saidas] \1` da Scopus'),
    (r'`tmp/fidelidade_wos_eb2\.csv`', 'a saída de `[saidas] fidelidade` da WoS e da EB2'),
    (r'`analise/sensibilidade_(scopus|wos)\.toml`', lambda m: 'o arquivo de `[execucao] sensibilidade` da ' + {'scopus':'Scopus','wos':'WoS'}[m.group(1)]),
    (r'`buscas/\{sigla\}/?`', '`[execucao] buscas`'),
    (r'`buscas/<sigla>/([A-Za-z_.]+)`', r'o `\1` da pasta da base (`[execucao] buscas`)'),
    (r'`buscas/([a-z]+)/`', r'a pasta `\1` de `[execucao] buscas`'),
    (r'`buscas/([a-z]+)/([A-Za-z_.]+)`', r'o `\2` da pasta `\1` de `[execucao] buscas`'),
]
def blocos(texto):
    for p in re.split(r'(?m)^(?=### Requirement: )', texto):
        m = re.match(r'### Requirement: (.*)', p)
        if m:
            yield m.group(1).strip(), p.rstrip() + '\n'
def transforma(b):
    for a, n in CHAVES:
        b = re.sub(a.replace(' ', r'\s+'), n, b)
    for a, n in CAMINHOS:
        b = re.sub(a, n, b)
    # contrações que a troca de caminho por "o arquivo de ..." produz
    for a, n in ((r'\bem o (arquivo|`)', r'no \1'), (r'\bde o (arquivo|`)', r'do \1')):
        b = re.sub(a, n, b)
    return b
delta_raiz = RAIZ / 'openspec/changes/organizacao-por-entidades/specs'
n = 0
for f in sorted((RAIZ / 'openspec/specs').glob('*/spec.md')):
    cap = f.parent.name
    d = delta_raiz / cap / 'spec.md'
    dt = d.read_text() if d.exists() else ''
    saida = []
    for nome, b in blocos(f.read_text()):
        if PAT.search(b) and f'### Requirement: {nome}\n' not in dt:
            saida.append(transforma(b)); n += 1
    if saida:
        (SAIDA / f'{cap}.md').write_text('\n'.join(saida))
print(n, 'requisitos')
