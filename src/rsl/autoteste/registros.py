"""Autoteste da garantia por construção do dono do registro das execuções.

Fora de `busca/registro.py` (e de `autoteste/`), nenhum módulo de produção:
- monta o caminho do `execucoes.toml` (`arquivo_da_base(..., "execucoes")`);
- decide se uma execução é vazia lendo `registros_lidos` (comparação com zero, negação ou
  teste de tipo inteiro): o predicado é `registro.vazia`.

O caminho do cache das exportações (`temporarios.execucoes`) passou ao ponto único dos caches
(`cache.py`), com a garantia em `autoteste/cache.py`; aqui ele só é aceito no dono novo, para
que a varredura do registro não o acuse.

Prova de que reprova: um módulo sintético com cada proibição, injetado no conjunto conferido,
é acusado; o mesmo texto no dono e em `autoteste/` é permitido (o controle), e a leitura de
`registros_lidos` para contar não é achado.
"""

import ast
import pathlib

from ..adaptadores import I_EX
from ..saida import Saida
from . import ident
from .sintaxe import nos

RAIZ = pathlib.Path(__file__).resolve().parent.parent

DONO = "busca/registro.py"
DONO_DO_CACHE = "cache.py"
CAMINHO_DO_REGISTRO = "caminho do registro"
CAMINHO_DO_CACHE = "caminho do cache"
PREDICADO_DA_VAZIA = "predicado da vazia"


def _constante(no, valor=None):
    return isinstance(no, ast.Constant) and (valor is None or no.value == valor)


def _le_registros_lidos(no):
    """O nó lê `registros_lidos` (`x.get("registros_lidos"...)`, `x["registros_lidos"]`),
    com ou sem `int(...)` e `or 0` em volta."""
    if isinstance(no, ast.Call) and isinstance(no.func, ast.Name) and no.func.id == "int" \
            and len(no.args) == 1:
        return _le_registros_lidos(no.args[0])
    if isinstance(no, ast.BoolOp) and isinstance(no.op, ast.Or):
        return _le_registros_lidos(no.values[0])
    if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute) \
            and no.func.attr == "get" and no.args and _constante(no.args[0], "registros_lidos"):
        return True
    return isinstance(no, ast.Subscript) and _constante(no.slice, "registros_lidos")


def violacoes(fonte, caminho):
    """As proibições do cabeçalho deste módulo que o texto do módulo `caminho` (relativo ao pacote) faz,
    ordenadas. O dono e `autoteste/` não têm proibição."""
    if caminho == DONO or caminho.startswith("autoteste/"):
        return []
    achados = set()
    for no in nos(fonte):
        if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute) \
                and no.func.attr == "arquivo_da_base" \
                and any(_constante(a, "execucoes") for a in no.args):
            achados.add(CAMINHO_DO_REGISTRO)
        elif _constante(no, "temporarios.execucoes") and caminho != DONO_DO_CACHE:
            achados.add(CAMINHO_DO_CACHE)
        elif isinstance(no, ast.Compare) and any(
                _le_registros_lidos(x) for x in (no.left, *no.comparators)) \
                and any(_constante(x, 0) for x in (no.left, *no.comparators)):
            achados.add(PREDICADO_DA_VAZIA)
        elif isinstance(no, ast.UnaryOp) and isinstance(no.op, ast.Not) \
                and _le_registros_lidos(no.operand):
            achados.add(PREDICADO_DA_VAZIA)
        elif isinstance(no, ast.Call) and isinstance(no.func, ast.Name) \
                and no.func.id == "isinstance" and no.args and _le_registros_lidos(no.args[0]):
            achados.add(PREDICADO_DA_VAZIA)
    return sorted(achados)


def fora_do_dono(modulos):
    """`modulos`: {caminho relativo ao pacote: texto}. Devolve {caminho: violações}."""
    achados = {}
    for caminho, fonte in modulos.items():
        encontrados = violacoes(fonte, caminho)
        if encontrados:
            achados[caminho] = encontrados
    return achados


def _arvore():
    return {p.relative_to(RAIZ).as_posix(): p.read_text(encoding="utf-8")
            for p in sorted(RAIZ.rglob("*.py"))}


PROIBICOES = (
    ('cfg.arquivo_da_base(sigla, "execucoes")\n', CAMINHO_DO_REGISTRO),
    ('cfg.raiz / cfg.arquivo_da_base(x["sigla"], "execucoes")\n', CAMINHO_DO_REGISTRO),
    ('cfg.caminho("temporarios.execucoes") / sigla\n', CAMINHO_DO_CACHE),
    ('cfg.valor("temporarios.execucoes")\n', CAMINHO_DO_CACHE),
    ('c.get("registros_lidos") == 0\n', PREDICADO_DA_VAZIA),
    ('0 == c["registros_lidos"]\n', PREDICADO_DA_VAZIA),
    ('int(c.get("registros_lidos") or 0) == 0\n', PREDICADO_DA_VAZIA),
    ('not c.get("registros_lidos")\n', PREDICADO_DA_VAZIA),
    ('isinstance(c.get("registros_lidos"), int)\n', PREDICADO_DA_VAZIA),
)


def casos(ctx, g):
    """O pacote real aprova; cada proibição num módulo sintético reprova; o mesmo texto no
    dono e em `autoteste/` passa, e a contagem de `registros_lidos` não é achado."""
    arvore = _arvore()
    g.testa("o dono do registro e o ponto único dos caches existem na árvore conferida, e a "
            "árvore tem módulos", DONO in arvore and DONO_DO_CACHE in arvore and len(arvore) > 50,
            f"{len(arvore)}")
    real = fora_do_dono(arvore)
    g.testa("nenhum módulo fora de `busca/registro.py` monta o caminho do registro, nem decide "
            "a execução vazia; o do cache só em `cache.py`", not real, f"{real}")
    for fonte, esperado in PROIBICOES:
        achado = fora_do_dono({**arvore, "sintetico.py": fonte})
        g.testa(f"módulo sintético com `{fonte.strip()}`: a conferência reprova, nomeando-o",
                achado.get("sintetico.py") == [esperado], f"{achado}")
        dentro = fora_do_dono({DONO: fonte, "autoteste/sintetico.py": fonte})
        g.testa(f"o mesmo `{fonte.strip()}` no dono e em `autoteste/` é permitido (o controle)",
                not dentro, f"{dentro}")
    g.testa("o caminho do cache em `cache.py` é permitido (o dono do ponto único)",
            not fora_do_dono({"cache.py": 'cfg.caminho("temporarios.execucoes") / sigla\n'}),
            "reprovou no dono novo")
    controle = fora_do_dono({
        "sintetico.py": ('total += int(c.get("registros_lidos") or 0)\n'
                         'c.get("registros_lidos") != c.get("retorno")\n'
                         'cfg.arquivo_da_base(sigla, "procedimento")\n'
                         'cfg.caminho("temporarios.zotero")\n')})
    g.testa("contar `registros_lidos` e montar outros caminhos não são achado (o controle)",
            not controle, f"{controle}")

    # Expressão registrada declarada no protocolo: execução de expressão ausente reprova, em
    # qualquer estado; sem a guarda, o registro com expressão retirada passaria.
    import copy                                                      # noqa: PLC0415
    from ..busca.registro import problemas_registro                  # noqa: PLC0415
    from .busca import entrada_do_registro                           # noqa: PLC0415
    d = ctx.protocolo()
    bases, geral = d["bases"], d["expressao_geral"]
    bd, sigla = bases[0]["id"], bases[0]["sigla"]
    declarada = {bd: {"execucoes": [
        entrada_do_registro(ident(I_EX, 1), "2026-01-01T10:00", "ativa", expressao=geral,
                            ctx=ctx, sigla=sigla)]}}
    g.testa("registro com expressão declarada: nenhum problema por expressão",
            not [x for x in problemas_registro(ctx, declarada, bases) if "ausente do protocolo" in x],
            str(problemas_registro(ctx, declarada, bases)[:2]))
    for estado in ("ativa", "vencido", "expurgada"):
        retirada = copy.deepcopy(declarada)
        retirada[bd]["execucoes"][0].update(expressao="XX0", estado=estado)
        probs = problemas_registro(ctx, retirada, bases)
        achado = [x for x in probs if "ausente do protocolo" in x]
        g.testa(f"execução `{estado}` de expressão ausente do protocolo reprova com DADOS, "
                "nomeando a base, a execução e a expressão",
                len(achado) == 1 and sigla in achado[0] and ident(I_EX, 1) in achado[0]
                and "XX0" in achado[0] and achado[0].codigo == Saida.DADOS, str(achado))
