"""Autoteste da garantia por construção da interface de comando (`rsl.interface`).

O parser real tem de aprovar. Em cópias do parser se injeta, um por vez, um componente sem
ação, um verbo fora da lista, um placeholder fora da lista e uma opção que recebe valor sem
placeholder declarado; cada um tem de reprovar, nomeando o que foge. Como contraprova, com a
conferência desligada (uma conferência que nada acusa) o mesmo caso falharia: a detecção não
aprova em silêncio. Nada é executado: o parser só é percorrido.
"""

import argparse
import contextlib
import io

from .. import __main__ as M
from .. import interface as I
from ..saida import Saida
from . import Grupo, conclusao, relatorio, seleciona


def _desligada(_ap):
    return []


def _copia():
    ap, _ = M._parser()
    topo = next(a for a in ap._actions if isinstance(a, argparse._SubParsersAction))
    return ap, topo


def _acao(topo, componente, acao):
    acoes = next(a for a in topo.choices[componente]._actions
                 if isinstance(a, argparse._SubParsersAction))
    return acoes.choices.get(acao) or acoes.add_parser(acao)


def _sem_acao():
    ap, topo = _copia()
    topo.add_parser("orfao")
    return ap, "`orfao`"


def _verbo():
    ap, topo = _copia()
    _acao(topo, "documentos", "conferir")
    return ap, "`documentos conferir`"


def _placeholder():
    ap, topo = _copia()
    _acao(topo, "busca", "gerar").add_argument("--outra", metavar="SIGLA")
    return ap, "(SIGLA)"


def _sem_placeholder():
    ap, topo = _copia()
    _acao(topo, "execucoes", "obter").add_argument("--data-registro")
    return ap, "`execucoes obter` `--data-registro`"


def casos(_ctx, g):
    ap, _ = M._parser()
    problemas = I.confere(ap)
    g.testa("o parser real segue as listas fechadas de ações e de placeholders",
            not problemas, "; ".join(problemas))

    # Opção oculta da ajuda não é conferida: `--evidencia` não declara placeholder.
    ap2, topo = _copia()
    _acao(topo, "sondagem", "executar").add_argument("--oculta", help=argparse.SUPPRESS)
    g.testa("opção oculta da ajuda não é conferida", not I.confere(ap2), "")

    for rotulo, injeta in (("componente sem ação", _sem_acao),
                           ("ação fora da lista (`conferir`)", _verbo),
                           ("placeholder fora da lista (`SIGLA`)", _placeholder),
                           ("opção com valor sem placeholder declarado", _sem_placeholder)):
        ap_inj, nome = injeta()
        achados = I.confere(ap_inj)
        g.testa(f"{rotulo}: a conferência de construção reprova, nomeando {nome}",
                any(nome in x for x in achados), "; ".join(achados) or "nada acusado")
        g.testa(f"{rotulo}: com a conferência desligada, o caso falharia",
                not any(nome in x for x in _desligada(ap_inj)), "")

    # Seções da ajuda do topo: o parser real tem cada componente numa seção só; um
    # componente novo fora das seções, ou repetido em duas, reprova.
    problemas = I.confere_secoes(ap, M.SECOES)
    g.testa("seções da ajuda do topo: cada componente em exatamente uma",
            not problemas, "; ".join(problemas))
    ajuda = ap.format_help()
    g.testa("a ajuda do topo mostra as seções, com as medidas da busca agrupadas",
            all(t in ajuda for t, _ in M.SECOES)
            and "Medidas da busca: cobertura, recuperacao, fidelidade, sensibilidade, "
                "indicadores" in ajuda, ajuda[-600:])
    ap_s, _ = _sem_acao()
    achados = I.confere_secoes(ap_s, M.SECOES)
    g.testa("componente fora das seções: reprova, nomeando `orfao`",
            any("`orfao`" in x for x in achados), "; ".join(achados) or "nada acusado")
    g.testa("componente fora das seções: com a conferência desligada, o caso falharia",
            not any("`orfao`" in x for x in _desligada(ap_s)), "")
    repetida = M.SECOES + (("Repetida", ("busca",)),)
    achados = I.confere_secoes(ap, repetida)
    g.testa("componente em duas seções: reprova, nomeando `busca`",
            any("`busca`" in x and "mais de uma" in x for x in achados),
            "; ".join(achados) or "nada acusado")

    # Opções de leitura do autoteste: chave de área, escopo reduzido e relato.
    ajuda = _acao(topo, "autoteste", "executar").format_help()
    g.testa("ajuda do autoteste mostra --detalhado, --grupo e --tempo, e a regra do PARCIAL",
            all(x in ajuda for x in ("--detalhado", "--grupo", "--tempo"))
            and "PARCIAL" in ajuda, ajuda[-600:])

    lista = [("grupo a", "area", None), ("grupo b", "outra", None)]
    escolhidos, fora = seleciona(lista, "area")
    g.testa("--grupo seleciona pela chave de área e conta os grupos fora",
            [n for n, _, _ in escolhidos] == ["grupo a"] and fora == 1,
            f"{escolhidos} fora={fora}")
    g.testa("--grupo ausente: todos os grupos, nenhum fora",
            seleciona(lista, None) == (lista, 0), "")
    g.testa("--grupo com chave inexistente: nenhum grupo, sinal de USO",
            seleciona(lista, "nada") == (None, 0), "")

    f = Grupo("grupo a", "area")
    f.testa("caso aprovado", True)
    cod, texto = conclusao([f])
    g.testa("sem --grupo e sem falha: OK, sem nota de escopo",
            cod == Saida.OK and "PARCIAL" not in texto, f"{cod.name} {texto[:120]}")
    cod, texto = conclusao([f], fora=1)
    g.testa("--grupo sem falha: PARCIAL com o número de grupos fora",
            cod == Saida.PARCIAL and "1 grupo(s) fora do escopo de --grupo" in texto,
            f"{cod.name} {texto[:200]}")
    f2 = Grupo("grupo a", "area")
    with contextlib.redirect_stdout(io.StringIO()):
        f2.falha("caso que falha")
    cod, texto = conclusao([f2], fora=1)
    g.testa("--grupo com falha: REPROVADO, não PARCIAL",
            cod == Saida.REPROVADO, f"{cod.name} {texto[:160]}")

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        f.ok("aprovado silencioso")
    g.testa("saída padrão: caso aprovado não imprime",
            buf.getvalue() == "" and "aprovado silencioso" in f.aprovados,
            f"imprimiu {buf.getvalue()!r}")
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        relatorio([f], detalhado=True)
    texto_detalhado = saida.getvalue()
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        relatorio([f], detalhado=False)
    texto_padrao = saida.getvalue()
    g.testa("--detalhado lista o aprovado; a saída padrão não",
            "[ok] aprovado silencioso" in texto_detalhado and "[ok]" not in texto_padrao,
            f"detalhado={texto_detalhado!r} padrão={texto_padrao!r}")
    f.segundos = 1.25
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        relatorio([f], tempo=True)
    texto_tempo = saida.getvalue()
    g.testa("--tempo relata o tempo por grupo e o total; a saída padrão não",
            "1.2s" in texto_tempo and "Tempo total: 1.2s" in texto_tempo
            and "Tempo total" not in texto_padrao, texto_tempo[-200:])
