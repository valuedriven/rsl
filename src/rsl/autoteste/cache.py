"""Autoteste da garantia do ponto único de acesso aos caches locais de `[temporarios]`.

Fora de `cache.py` (e de `autoteste/`), nenhum módulo monta o caminho do instantâneo das
sementes (`temporarios.zotero`), da cópia de cada execução (`temporarios.execucoes`) ou das
respostas de metadados (`temporarios.metadados`): o caminho sai do `cache.py`, que o resolve
de `[temporarios]`, e a leitura e a gravação ficam nos módulos de integração.

Prova de que reprova: cada forma num módulo sintético é acusada, nomeando o arquivo e a
linha; o mesmo texto em `cache.py` e em `autoteste/` é permitido (o controle), e a chamada às
funções do `cache.py` não é achado.
"""

import ast
import pathlib

from .sintaxe import nos

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DONO = "cache.py"
PASTA = "autoteste"
CHAVES = ("temporarios.zotero", "temporarios.execucoes", "temporarios.metadados")
MOTIVO = "caminho de `[temporarios]` fora do `cache.py`"


def violacoes(fonte, caminho):
    """Os acessos aos caminhos dos caches que o texto do módulo `caminho` (relativo ao
    pacote) faz, nomeando arquivo e linha. O `cache.py` e `autoteste/` não têm proibição."""
    if caminho == DONO or caminho.startswith(PASTA + "/"):
        return []
    achados = set()
    for no in nos(fonte):
        if isinstance(no, ast.Constant) and isinstance(no.value, str) \
                and no.value in CHAVES:
            achados.add(f"{caminho}:{no.lineno}: {MOTIVO}: `{no.value}`")
    return sorted(achados, key=lambda x: (int(x.split(":")[1]), x))


def fora_do_cache(modulos):
    """`modulos`: {caminho relativo ao pacote: texto}. {caminho: violações} dos que reprovam."""
    achados = {}
    for caminho, fonte in modulos.items():
        encontrados = violacoes(fonte, caminho)
        if encontrados:
            achados[caminho] = encontrados
    return achados


def _arvore():
    return {p.relative_to(RAIZ).as_posix(): p.read_text(encoding="utf-8")
            for p in sorted(RAIZ.rglob("*.py"))}


SINTETICO = "sintetico.py"

PROIBICOES = (
    ('cfg.caminho("temporarios.zotero")\n', "temporarios.zotero"),
    ('cfg.valor("temporarios.execucoes")\n', "temporarios.execucoes"),
    ('ctx.config.caminho("temporarios.metadados")\n', "temporarios.metadados"),
    ('destino = cfg.caminho("temporarios.execucoes") / sigla / f"{ident}.ris"\n',
     "temporarios.execucoes"),
)

CONTROLES = (
    'cache.caminho_das_sementes(cfg)\n',
    'cache.caminho_da_execucao(cfg, sigla, ident)\n',
    'cache.pasta_dos_metadados(cfg)\n',
    'cache.caminho_da_resposta(cfg, "openalex", doi)\n',
    'cache.modo(cfg)\n',
    'cfg.caminho("temporarios.pasta")\n',
    'cfg.caminho("temporarios.restauracao")\n',
)


def casos(_ctx, g):
    """O pacote real aprova; cada proibição num módulo sintético reprova, nomeando arquivo e
    linha; o mesmo texto em `cache.py` e em `autoteste/` e a chamada ao `cache.py` passam."""
    arvore = _arvore()
    g.testa("o ponto único `cache.py` existe na árvore conferida e a árvore tem módulos",
            DONO in arvore and len(arvore) > 50, f"{len(arvore)}")
    real = fora_do_cache(arvore)
    g.testa("nenhum módulo fora de `cache.py` monta o caminho de `[temporarios] zotero`, "
            "`[temporarios] execucoes` ou `[temporarios] metadados`", not real, f"{real}")
    for fonte, chave in PROIBICOES:
        achado = fora_do_cache({SINTETICO: fonte})
        violacoes_do_modulo = achado.get(SINTETICO) or []
        g.testa(f"módulo sintético com `{fonte.strip()}`: a conferência reprova, nomeando "
                f"o arquivo e a linha de `{chave}`",
                len(violacoes_do_modulo) == 1
                and violacoes_do_modulo[0].startswith(SINTETICO + ":")
                and violacoes_do_modulo[0].split(":")[1].isdigit()
                and f"`{chave}`" in violacoes_do_modulo[0],
                f"{violacoes_do_modulo}")
        dentro = fora_do_cache({DONO: fonte, "autoteste/sintetico.py": fonte})
        g.testa(f"o mesmo `{fonte.strip()}` no `cache.py` e em `autoteste/` é permitido "
                f"(o controle)", not dentro, f"{dentro}")
    for fonte in CONTROLES:
        achado = fora_do_cache({SINTETICO: fonte})
        g.testa(f"controle `{fonte.strip()}` passa", not achado, f"{achado}")
