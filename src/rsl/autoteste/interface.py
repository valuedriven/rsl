"""Autoteste da garantia por construção da interface de comando (`rsl.interface`).

A tabela real tem de aprovar. Em cópias da tabela se injeta, um por vez, um componente fora
da lista, uma ação fora da lista, um placeholder fora da lista, uma opção que recebe valor sem
placeholder, atributos sem exclusividade, a mesma opção com duas declarações e um comando que
grava sem `--gravar`; cada um tem de reprovar, nomeando o que foge. Como contraprova, com a
conferência desligada (uma conferência que nada acusa) o mesmo caso falharia: a detecção não
aprova em silêncio. O parser só é percorrido, e nada é executado.
"""

import argparse
import contextlib
import dataclasses
import io

from .. import __main__ as M
from .. import interface as I
from .. import tabela_de_comandos as T
from ..saida import Saida
from . import Grupo, conclusao, relatorio, seleciona


def _desligada(*_):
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


def _com_opcao(caminho, *opcoes, **mudancas):
    """Cópia da tabela com `opcoes` acrescentadas ao comando `caminho`."""
    comandos = []
    for c in T.COMANDOS:
        if c.caminho == caminho:
            c = dataclasses.replace(c, opcoes=c.opcoes + tuple(opcoes), **mudancas)
        comandos.append(c)
    return dict(T.COMPONENTES), tuple(comandos)


def _componente_fora():
    componentes = dict(T.COMPONENTES)
    componentes["orfao"] = T.Componente("orfao", "componente órfão", "projeto")
    comandos = tuple(T.COMANDOS) + (
        T.Comando("orfao", "mostrar", "componente órfão", "relatorio", "cmd_mostrar"),)
    return componentes, comandos, "`orfao`"


def _verbo():
    comandos = tuple(T.COMANDOS) + (
        T.Comando("documentos", "conferir", "conferir", "coerencia", "cmd_conferir"),)
    return dict(T.COMPONENTES), comandos, "`documentos conferir`"


def _placeholder():
    d = T.Declaracao("--outra", metavar="SIGLA")
    return (*_com_opcao("base gerar", T.Opcao(d)), "(SIGLA)")


def _sem_placeholder():
    d = T.Declaracao("--data-registro")
    return (*_com_opcao("execucoes obter", T.Opcao(d)),
            "`execucoes obter` `--data-registro`")


def _atributo_sem_exclusividade():
    a = T.Declaracao("--vista-a", acao="store_true")
    b = T.Declaracao("--vista-b", acao="store_true")
    return (*_com_opcao("projeto mostrar", T.Opcao(a, atributo=True),
                        T.Opcao(b, atributo=True)), "`projeto mostrar` `--vista-a`")


def _opcao_duas_declaracoes():
    d1 = T.Declaracao("--rotulo", metavar="TEXTO")
    d2 = T.Declaracao("--rotulo", metavar="ARQUIVO")
    comandos = []
    for c in T.COMANDOS:
        if c.caminho == "execucoes importar":
            c = dataclasses.replace(c, opcoes=c.opcoes + (T.Opcao(d1),))
        if c.caminho == "sondagem executar":
            c = dataclasses.replace(c, opcoes=c.opcoes + (T.Opcao(d2),))
        comandos.append(c)
    return dict(T.COMPONENTES), tuple(comandos), "`--rotulo`"


def _grava_sem_gravar():
    comandos = []
    for c in T.COMANDOS:
        if c.caminho == "termos padronizar":
            c = dataclasses.replace(
                c, opcoes=tuple(o for o in c.opcoes if not o.declaracao.grava), grava=True)
        comandos.append(c)
    return dict(T.COMPONENTES), tuple(comandos), "`termos padronizar`"


def _oculta():
    d = T.Declaracao("--oculta", oculta=True)
    return _com_opcao("sondagem executar", T.Opcao(d))


def casos(_ctx, g):
    problemas = I.confere()
    g.testa("a tabela real segue as listas fechadas de componentes, ações e placeholders",
            not problemas, "; ".join(problemas))

    # Opção oculta da ajuda não é conferida: `--evidencia` não declara placeholder.
    g.testa("opção oculta da ajuda não é conferida", not I.confere(*_oculta()), "")

    for rotulo, injeta in (("componente fora da lista", _componente_fora),
                           ("ação fora da lista (`conferir`)", _verbo),
                           ("placeholder fora da lista (`SIGLA`)", _placeholder),
                           ("opção com valor sem placeholder declarado", _sem_placeholder),
                           ("atributo sem exclusividade", _atributo_sem_exclusividade),
                           ("mesma opção com duas declarações", _opcao_duas_declaracoes),
                           ("comando que grava sem `--gravar`", _grava_sem_gravar)):
        componentes, comandos, nome = injeta()
        achados = I.confere(componentes, comandos)
        g.testa(f"{rotulo}: a conferência de construção reprova, nomeando {nome}",
                any(nome in x for x in achados), "; ".join(achados) or "nada acusado")
        g.testa(f"{rotulo}: com a conferência desligada, o caso falharia",
                not any(nome in x for x in _desligada(componentes, comandos)), "")

    # Nomes de comando gravados em arquivo: a tabela é a fonte; um comando retirado reprova.
    from ..avaliacao import esquema as AE                            # noqa: PLC0415
    from ..avaliacao import registro as R                            # noqa: PLC0415
    caminhos = {c.caminho for c in T.COMANDOS}
    g.testa("nomes de comando em arquivo: os da tabela são aceitos",
            not I.confere_comandos_de_arquivo(caminhos, AE.COMANDOS_DE_REGENERACAO,
                                              R.COMANDOS), "")
    regeneracao = AE.COMANDOS_DE_REGENERACAO + ("base gerar antigo",)
    achados = I.confere_comandos_de_arquivo(caminhos, regeneracao)
    g.testa("aresta de regeneração com comando fora da tabela: reprova",
            any("base gerar antigo" in x for x in achados), "; ".join(achados))
    g.testa("aresta de regeneração fora da tabela: com a conferência desligada, falharia",
            not _desligada(), "")
    mapa = {**R.COMANDOS, "x": "comando retirado"}
    achados = I.confere_comandos_de_arquivo(caminhos, mapa=mapa)
    g.testa("mapa de verificações com comando fora da tabela: reprova",
            any("comando retirado" in x for x in achados), "; ".join(achados))
    g.testa("mapa de verificações fora da tabela: com a conferência desligada, falharia",
            not _desligada(), "")

    # Seções da ajuda do topo: o parser real tem cada componente numa seção só; um
    # componente novo fora das seções, ou repetido em duas, reprova.
    ap, topo = _copia()
    problemas = I.confere_secoes(ap, T.secoes())
    g.testa("seções da ajuda do topo: cada componente em exatamente uma",
            not problemas, "; ".join(problemas))
    ajuda = ap.format_help()
    g.testa("a ajuda do topo mostra as seções, com os componentes agrupados pela entidade",
            all(t in ajuda for t, _ in T.secoes())
            and "Execução: dados, recuperacao" in ajuda, ajuda[-600:])
    ap_s, _ = _sem_acao()
    achados = I.confere_secoes(ap_s, T.secoes())
    g.testa("componente fora das seções: reprova, nomeando `orfao`",
            any("`orfao`" in x for x in achados), "; ".join(achados) or "nada acusado")
    g.testa("componente fora das seções: com a conferência desligada, o caso falharia",
            not any("`orfao`" in x for x in _desligada(ap_s)), "")
    repetida = T.secoes() + (("Repetida", ("base",)),)
    achados = I.confere_secoes(ap, repetida)
    g.testa("componente em duas seções: reprova, nomeando `base`",
            any("`base`" in x and "mais de uma" in x for x in achados),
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
