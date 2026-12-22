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
import json
import sys
import types

from .. import __main__ as M
from .. import interface as I
from .. import saida as S
from .. import tabela_de_comandos as T
from ..erros import Reprovado
from ..saida import ACAO_NAO_DECLARADA, bloco_acoes, le_bloco_acoes, reprova
from ..saida import Saida
from ..dominio.expressoes import I_EB
from . import ident
from . import Grupo, _acoes_das_falhas, conclusao, executa_grupos, relatorio, seleciona


def _desligada(*_):
    return []


def _excecao_da_largura(linha, w):
    if len(linha) <= w:
        return True
    conteudo = linha.strip()
    for marca in ("- ", "→ "):
        if conteudo.startswith(marca):
            conteudo = conteudo[len(marca):].strip()
            break
    return not any(c.isspace() for c in conteudo)


def confere_largura(texto, largura_=None):
    """[achado] das linhas de `texto` acima da largura, fora a palavra indivisível.

    Cada achado nomeia a linha: número, tamanho e texto."""
    from ..saida import largura                                    # noqa: PLC0415
    w = largura() if largura_ is None else largura_
    return [f"linha {n} ({len(linha)} > {w}): {linha}"
            for n, linha in enumerate(texto.splitlines(), 1)
            if not _excecao_da_largura(linha, w)]


class _ExecutaFicticia:
    """Comando fictício para provar o ponto único de saída, sem contexto real."""

    def __init__(self, funcao):
        self.funcao = funcao

    def contexto_de(self, _a):
        return False

    def __call__(self, _ctx, a):
        return self.funcao(a)


def _parser_ficticio(funcao, verbo="ficticio"):
    ap = argparse.ArgumentParser(prog="python3 -m rsl")
    sub = ap.add_subparsers()
    p = sub.add_parser("ficticio")
    p.add_argument("--json", action="store_true")
    p.set_defaults(executa=_ExecutaFicticia(funcao),
                   _comando=types.SimpleNamespace(verbo=verbo))
    return ap, {}


def _roda_ficticio(funcao, argv=("ficticio",), verbo="ficticio"):
    """(código, stdout, stderr) de `main` com um comando fictício."""
    original = M._parser
    M._parser = lambda: _parser_ficticio(funcao, verbo)
    saida, erro = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
            codigo = M.main(list(argv))
    finally:
        M._parser = original
    return Saida(codigo), saida.getvalue(), erro.getvalue()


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
    return (*_com_opcao("buscas gerar", T.Opcao(d)), "(SIGLA)")


def _sem_placeholder():
    d = T.Declaracao("--data-registro")
    return (*_com_opcao("buscas obter", T.Opcao(d)),
            "`buscas obter` `--data-registro`")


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
        if c.caminho == "buscas importar":
            c = dataclasses.replace(c, opcoes=c.opcoes + (T.Opcao(d1),))
        if c.caminho == "buscas sondar":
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


def _fontes_do_pacote():
    """As fontes `.py` do pacote, como `{caminho relativo: texto}`, para a conferência
    estática da árvore sintática."""
    import pathlib                                               # noqa: PLC0415
    raiz = pathlib.Path(I.__file__).resolve().parent
    return {str(p.relative_to(raiz)): p.read_text() for p in sorted(raiz.rglob("*.py"))}


def _acoes_declaradas(ctx):
    """As ações que as tabelas do projeto declaram: orientações de achados, ações por
    métrica e situação, orientação da validação agregada e a ação da rubrica."""
    import types                                                 # noqa: PLC0415
    from .. import achados as AC                                 # noqa: PLC0415
    from ..avaliacao import agregada as AG                       # noqa: PLC0415
    from ..avaliacao import comandos as C                        # noqa: PLC0415
    from ..avaliacao import registro as R                        # noqa: PLC0415
    acoes = []
    for fn in AC.ORIENTACAO.values():
        for siglas in ([], ["wos"]):
            acoes.append(fn(siglas, ctx.config))
    medida = types.SimpleNamespace(
        valor=0.5, limiar=0.8, defasagens=(("wos", ident(I_EB, 4), "texto antigo"),),
        direcao="maior_melhor", estado="defasado")
    for situacoes in R.ACOES_MEDIDA.values():
        for fn in situacoes.values():
            acoes.append(fn(medida))
    acoes.extend(AG.ORIENTACAO.values())
    acoes.append(C._acao_rubrica(ctx))
    return acoes


def casos(ctx, g):
    # Bloco AÇÕES CORRETIVAS: ida e volta, inclusive com ação longa, e sem repetição.
    acoes = ["corrigir a chave `[protocolo] termos` e rodar "
             "`python3 -m rsl termos validar --gravar`",
             "conferir a edição de `protocolo/termos.toml` e repetir o comando",
             "corrigir " + "a configuração da base " * 12 + "e repetir"]
    texto = "\n".join(bloco_acoes(acoes + [acoes[0]]))
    lidas = le_bloco_acoes(texto + "\nCódigo de saída: 1 REPROVADO")
    g.testa("bloco AÇÕES CORRETIVAS: formatar e ler devolve as mesmas ações, inclusive as "
            "longas", lidas == acoes
            and max(len(x) for x in texto.splitlines()) <= S.largura(),
            f"{lidas!r} vs {acoes!r}")
    g.testa("bloco AÇÕES CORRETIVAS: ação repetida sai uma vez só",
            texto.count("conferir a edição") == 1, texto)
    g.testa("bloco AÇÕES CORRETIVAS: texto sem o bloco lê lista vazia",
            le_bloco_acoes("saída qualquer\nCódigo de saída: 1 REPROVADO") == [], "")

    # Ação corretiva em toda reprovação, por retorno, por exceção e sem ação declarada.
    acao = "python3 -m rsl ficticio --gravar"
    cod, out, _err = _roda_ficticio(lambda _a: reprova(f"corrigir `x`; rodar `{acao}`"))
    linhas = out.splitlines()
    g.testa("ação corretiva em toda reprovação: o bloco sai antes da linha do código",
            cod == Saida.REPROVADO and linhas[-1] == "Código de saída: 1 REPROVADO"
            and "AÇÕES CORRETIVAS" in linhas and acao in out
            and linhas.index("AÇÕES CORRETIVAS") < len(linhas) - 1, out)
    cod, out, _err = _roda_ficticio(
        lambda _a: (_ for _ in ()).throw(
            Reprovado("condição não satisfeita", acao=f"rodar `{acao}`")))
    g.testa("ação corretiva por exceção: mensagem, bloco e linha do código, nessa ordem",
            cod == Saida.REPROVADO and "condição não satisfeita" in out
            and out.index("condição não satisfeita") < out.index("AÇÕES CORRETIVAS")
            < out.index("Código de saída: 1 REPROVADO")
            and acao in out, out)
    cod, out, _err = _roda_ficticio(
        lambda _a: reprova("mesma ação", "mesma ação", "outra ação"))
    g.testa("ação corretiva repetida em vários problemas sai uma vez só",
            cod == Saida.REPROVADO and out.count("mesma ação") == 1
            and "outra ação" in out, out)
    cod, out, _err = _roda_ficticio(lambda _a: Saida.REPROVADO)
    g.testa("reprovação sem ação declarada: o bloco avisa que é defeito do script",
            cod == Saida.REPROVADO and "AÇÕES CORRETIVAS" in out
            and " ".join(ACAO_NAO_DECLARADA.split()) in " ".join(out.split()), out)
    cod, out, _err = _roda_ficticio(lambda _a: Saida.OK)
    g.testa("comando aprovado: a saída não traz o bloco",
            cod == Saida.OK and "AÇÕES CORRETIVAS" not in out, out)

    # Largura: o fluxo quebra a linha longa na largura em uso; a conferência de largura
    # acusa a escrita que escapa do fluxo, nomeando a linha.
    frase = " ".join(f"palavra{n:02d}" for n in range(1, 16))
    cod, out, _err = _roda_ficticio(lambda _a: (print(frase), Saida.OK)[1])
    linhas = out.splitlines()
    g.testa("largura 80: linha de mais de 120 caracteres sai quebrada, sem perder texto e "
            "com continuação recuada",
            cod == Saida.OK and len(frase) > 120 and len(linhas) > 1
            and confere_largura(out, 80) == []
            and " ".join(x.strip() for x in linhas) == frase
            and all(x.startswith("  ") for x in linhas[1:]),
            f"{[len(x) for x in linhas]} {out!r}")

    def _contorna(_a):
        S.bruto(sys.stdout).write(frase + "\n")
        return Saida.OK

    cod, out, _err = _roda_ficticio(_contorna)
    achados = confere_largura(out, 80)
    g.testa("escrita que contorna o fluxo: a conferência de largura a acusa, nomeando a "
            "linha",
            cod == Saida.OK and len(achados) == 1
            and "linha 1" in achados[0] and frase in achados[0]
            and len(out.splitlines()[0]) > 80,
            f"{out!r} {achados!r}")

    # Ações corretivas em JSON: campo `acoes` e nenhum bloco fora do documento.
    def _json_excecao(_a):
        raise Reprovado("falha em JSON", acao="corrigir `config.toml` e repetir")

    cod, out, err = _roda_ficticio(_json_excecao, ["ficticio", "--json"], verbo="mostrar")
    try:
        doc = json.loads(out)
    except ValueError:
        doc = None
    g.testa("ações corretivas em JSON (erro): documento válido, `acoes` com a ação, sem bloco "
            "textual no stdout",
            cod == Saida.REPROVADO and doc is not None
            and doc.get("acoes") == ["corrigir `config.toml` e repetir"]
            and "AÇÕES CORRETIVAS" not in out and "Código de saída" in err,
            f"stdout={out!r} stderr={err!r}")

    def _json_reprovado(_a):
        from ..saida import imprime_json                              # noqa: PLC0415
        codigo = reprova("ajustar a chave e rodar `python3 -m rsl protocolo gerar --gravar`")
        imprime_json({"resultado": "reprovado", "codigo": int(codigo)})
        return codigo

    cod, out, err = _roda_ficticio(_json_reprovado, ["ficticio", "--json"], verbo="mostrar")
    try:
        doc = json.loads(out)
    except ValueError:
        doc = None
    g.testa("ações corretivas em JSON (reprovação): `acoes` acompanha o documento e o bloco "
            "não sai no stdout",
            cod == Saida.REPROVADO and doc is not None
            and doc.get("acoes") == ["ajustar a chave e rodar "
                                     "`python3 -m rsl protocolo gerar --gravar`"]
            and "AÇÕES CORRETIVAS" not in out and "Código de saída" in err,
            f"stdout={out!r} stderr={err!r}")

    problemas = I.confere()
    g.testa("a tabela real segue as listas fechadas de componentes, ações e placeholders",
            not problemas, "; ".join(problemas))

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
    g.testa("nomes de comando em arquivo: caminho da tabela seguido de opção declarada "
            "(`projeto gerar --catalogo`, `projeto gerar --plano`) é aceito",
            not I.confere_comandos_de_arquivo(
                caminhos, AE.COMANDOS_DE_REGENERACAO + ("projeto gerar --catalogo",
                                                        "projeto gerar --plano"),
                {**R.COMANDOS, "catalogo_atual": "projeto gerar --catalogo"}), "")
    achados = I.confere_comandos_de_arquivo(
        caminhos, AE.COMANDOS_DE_REGENERACAO + ("projeto gerar --nao-declarada",))
    g.testa("opção não declarada no comando de regeneração: reprova",
            any("--nao-declarada" in x for x in achados), "; ".join(achados))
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
    mapa = {**R.COMANDOS, "x": "projeto gerar --nao-declarada"}
    achados = I.confere_comandos_de_arquivo(caminhos, mapa=mapa)
    g.testa("mapa de verificações com opção não declarada: reprova",
            any("--nao-declarada" in x and "`x`" in x for x in achados), "; ".join(achados))
    g.testa("mapa de verificações fora da tabela: com a conferência desligada, falharia",
            not _desligada(), "")

    # Decisão 3: `return Saida.REPROVADO` ou atribuição a `codigo` fora de `reprova`
    # reprova na árvore sintática; `saida.reprova` é o ponto único permitido.
    fontes = _fontes_do_pacote()
    achados_ret = I.confere_retorno_reprovado(fontes)
    g.testa("retorno literal de REPROVADO fora de `reprova` não ocorre no pacote",
            not achados_ret, "; ".join(achados_ret))
    injetado = {"x.py": "def f():\n    return Saida.REPROVADO\n"}
    achados_ret = I.confere_retorno_reprovado(injetado)
    g.testa("retorno `Saida.REPROVADO` fora de `reprova` reprova, nomeando arquivo e linha",
            any("x.py:2" in x and "Saida.REPROVADO" in x and "`reprova" in x
                for x in achados_ret), "; ".join(achados_ret))
    g.testa("retorno `Saida.REPROVADO` injetado: com a conferência desligada, o caso falharia",
            not any("Saida.REPROVADO" in x for x in _desligada()), "")
    injetado_att = {"x.py": "def f():\n    codigo = Saida.REPROVADO\n    return codigo\n"}
    achados_ret = I.confere_retorno_reprovado(injetado_att)
    g.testa("atribuição `Saida.REPROVADO` a `codigo` fora de `reprova` reprova",
            any("x.py:2" in x and "atribui" in x and "codigo" in x
                for x in achados_ret), "; ".join(achados_ret))
    g.testa("atribuição a `codigo` injetada: com a conferência desligada, o caso falharia",
            not any("codigo" in x for x in _desligada()), "")
    g.testa("retorno dentro de `reprova` e aliases fora dele são permitidos",
            I.confere_retorno_reprovado(
                {"saida.py": "def reprova(*a):\n    return Saida.REPROVADO\n"}) == []
            and I.confere_retorno_reprovado(
                {"x.py": "def f():\n    REP = Saida.REPROVADO\n    return REP\n"}) == [],
            "")

    # Toda ação cita comando da tabela com as opções que ele declara.
    acoes_reais = _acoes_declaradas(ctx)
    g.testa("ações declaradas citam só comandos da tabela, com opções declaradas",
            len(acoes_reais) > 10 and not I.confere_comandos_de_acao(acoes_reais),
            "; ".join(I.confere_comandos_de_acao(acoes_reais)))
    fora_cmd = ["corrigir a chave e rodar `python3 -m rsl base inexistente --gravar`"]
    achados_cmd = I.confere_comandos_de_acao(fora_cmd)
    g.testa("comando citado em ação fora da tabela reprova, nomeando comando e ação",
            any("base inexistente" in x and "fora da tabela" in x for x in achados_cmd),
            "; ".join(achados_cmd))
    g.testa("comando fora da tabela injetado: com a conferência desligada, o caso falharia",
            not any("base inexistente" in x for x in _desligada()), "")
    fora_opcao = ["corrigir e rodar `python3 -m rsl buscas validar --nao-declarada`"]
    achados_op = I.confere_comandos_de_acao(fora_opcao)
    g.testa("opção não declarada em comando citado em ação reprova, nomeando-a",
            any("--nao-declarada" in x and "buscas validar" in x for x in achados_op),
            "; ".join(achados_op))
    g.testa("opção fora da tabela injetada: com a conferência desligada, o caso falharia",
            not any("--nao-declarada" in x for x in _desligada()), "")
    g.testa("ação que é o próprio comando (sem crase) também é conferida",
            I.confere_comandos_de_acao(["python3 -m rsl buscas gerar --gravar"]) == []
            and any("--nao-declarada" in x for x in I.confere_comandos_de_acao(
                ["python3 -m rsl buscas validar --nao-declarada"])), "")

    # Seções da ajuda do topo: o parser real tem cada componente numa seção só; um
    # componente novo fora das seções, ou repetido em duas, reprova.
    ap, topo = _copia()
    problemas = I.confere_secoes(ap, T.secoes())
    g.testa("seções da ajuda do topo: cada componente em exatamente uma",
            not problemas, "; ".join(problemas))
    ajuda = ap.format_help()
    g.testa("a ajuda do topo mostra as seções, com os componentes agrupados pela entidade",
            all(t in ajuda for t, _ in T.secoes())
            and "Execução: buscas, indicadores, corpus" in ajuda, ajuda[-600:])
    ap_s, _ = _sem_acao()
    achados = I.confere_secoes(ap_s, T.secoes())
    g.testa("componente fora das seções: reprova, nomeando `orfao`",
            any("`orfao`" in x for x in achados), "; ".join(achados) or "nada acusado")
    g.testa("componente fora das seções: com a conferência desligada, o caso falharia",
            not any("`orfao`" in x for x in _desligada(ap_s)), "")
    repetida = T.secoes() + (("Repetida", ("buscas",)),)
    achados = I.confere_secoes(ap, repetida)
    g.testa("componente em duas seções: reprova, nomeando `buscas`",
            any("`buscas`" in x and "mais de uma" in x for x in achados),
            "; ".join(achados) or "nada acusado")

    # Opções de leitura do autoteste: chave de área, escopo reduzido e relato.
    ajuda = _acao(topo, "projeto", "validar").format_help()
    g.testa("ajuda do autoteste mostra --verbose, --detalhado, --grupo e --tempo, e a regra do "
            "PARCIAL",
            all(x in ajuda for x in ("--verbose", "--detalhado", "--grupo", "--tempo"))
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
    g.testa("--grupo com falha: REPROVADO, não PARCIAL, e indica o grupo a repetir com "
            "--grupo CHAVE --detalhado",
            cod == Saida.REPROVADO
            and "`python3 -m rsl projeto validar --autoteste --grupo area --detalhado`"
            in texto and "grupo a" in texto,
            f"{cod.name} {texto[:300]}")
    sem_chave = Grupo("grupo sem chave")
    with contextlib.redirect_stdout(io.StringIO()):
        sem_chave.falha("caso sem chave")
    cod_sem_chave, texto_sem_chave = conclusao([sem_chave])
    g.testa("falha em grupo sem chave é listada à parte, sem comando de --grupo",
            cod_sem_chave == Saida.REPROVADO
            and "Grupo(s) com falha: grupo sem chave" in texto_sem_chave
            and "--grupo" not in texto_sem_chave,
            f"{cod_sem_chave.name} {texto_sem_chave[:200]}")
    acoes_do_autoteste = _acoes_das_falhas([f2, sem_chave])
    g.testa("ações do autoteste reprovado apontam o grupo da chave e o grupo sem chave",
            any("--grupo area --detalhado" in x for x in acoes_do_autoteste)
            and any("--autoteste --detalhado" in x and "--grupo" not in x
                    for x in acoes_do_autoteste),
            f"{acoes_do_autoteste}")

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
    # Modo padrão enxuto, `--verbose` e `--detalhado` (relato por grupo).
    def relata(*grupos, **opcoes):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            relatorio(list(grupos), **opcoes)
        return saida.getvalue()

    ruim = Grupo("grupo ruim", "outra")
    with contextlib.redirect_stdout(io.StringIO()):
        ruim.falha("caso que falhou")
        ruim.nao_executa("sem dado", quantos=2)
    padrao_f = relata(f, ruim)
    verboso = relata(f, ruim, verbose=True)
    g.testa("modo padrão: uma linha por grupo, com nome e resultado, sem contagem, sem "
            "aprovado e sem caso não executado",
            "grupo a" in padrao_f and "OK" in padrao_f and "grupo ruim" in padrao_f
            and "executado(s)" not in padrao_f and "Resumo por grupo" not in padrao_f
            and "aprovado silencioso" not in padrao_f and "NÃO executado" not in padrao_f,
            padrao_f)
    linhas = padrao_f.splitlines()
    k = next((i for i, x in enumerate(linhas) if "grupo ruim" in x), -1)
    g.testa("modo padrão: a falha aparece sob o grupo dela, e só sob ele",
            k >= 0 and "caso que falhou" in "\n".join(linhas[k + 1:k + 2])
            and "caso que falhou" not in "\n".join(linhas[:k]), padrao_f)
    g.testa("--verbose: resumo com a contagem de cada grupo e os não executados, sem aprovado",
            "Resumo por grupo" in verboso and "executado(s)" in verboso
            and "2 NÃO executado(s)" in verboso and "aprovado silencioso" not in verboso,
            verboso)
    g.testa("--detalhado implica --verbose: resumo com contagem e o aprovado listado",
            "Resumo por grupo" in texto_detalhado and "executado(s)" in texto_detalhado
            and relata(f, detalhado=True) == relata(f, verbose=True, detalhado=True)
            and "[ok] aprovado silencioso" in relata(f, verbose=True, detalhado=True),
            texto_detalhado)
    # Saída de ponta a ponta de `executa_grupos`: a saída do grupo só vai à tela com verbose.
    def com_ruido(_c, grp):
        print("ruído do grupo")
        grp.testa("caso", True)

    for verb in (False, True):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            executa_grupos(None, [("ruidoso", "x", com_ruido)], verb)
        g.testa(f"saída do grupo {'aparece' if verb else 'não aparece'} "
                f"{'com' if verb else 'sem'} --verbose",
                ("ruído do grupo" in saida.getvalue()) == verb, saida.getvalue())
    f.segundos = 1.25
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        relatorio([f], tempo=True)
    texto_tempo = saida.getvalue()
    g.testa("--tempo relata o tempo por grupo e o total; a saída padrão não",
            "1.2s" in texto_tempo and "Tempo total: 1.2s" in texto_tempo
            and "Tempo total" not in texto_padrao, texto_tempo[-200:])
