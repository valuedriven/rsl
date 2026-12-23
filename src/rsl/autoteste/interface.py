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
from ..erros import ConfiguracaoInvalida, FonteExterna, Reprovado
from ..saida import (ACAO_NAO_DECLARADA, RESUMO_NAO_DECLARADO, TITULO_ACOES,
                     TITULO_RESUMO, bloco_acoes, le_bloco_acoes, linha_final, reprova)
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


def _norm(texto):
    return " ".join(str(texto).split())


def confere_resumo(comando, texto, ligada=True):
    """[achado] do comando cuja saída não declara o RESUMO (ausente ou linha de defeito),
    nomeando o comando. `ligada=False` é a conferência desligada."""
    if not ligada:
        return []
    linhas = texto.splitlines()
    problemas = []
    if not any(x.strip() == TITULO_RESUMO for x in linhas):
        problemas.append(f"`{comando}`: bloco RESUMO ausente")
    if _norm(RESUMO_NAO_DECLARADO) in _norm(texto):
        problemas.append(f"`{comando}`: {RESUMO_NAO_DECLARADO}")
    return problemas


def confere_acao(comando, codigo, texto, ligada=True):
    """[achado] do comando que termina com código diferente de OK sem bloco de ações ou com
    a linha de ação não declarada, nomeando o comando."""
    if not ligada:
        return []
    codigo = Saida(codigo)
    if codigo == Saida.OK:
        return ([f"`{comando}`: bloco {TITULO_ACOES} em código OK"]
                if any(x.strip() == TITULO_ACOES for x in texto.splitlines()) else [])
    problemas = []
    if not any(x.strip() == TITULO_ACOES for x in texto.splitlines()):
        problemas.append(f"`{comando}`: bloco {TITULO_ACOES} ausente em {codigo.name}")
    if _norm(ACAO_NAO_DECLARADA) in _norm(texto):
        problemas.append(f"`{comando}`: {ACAO_NAO_DECLARADA}")
    return problemas


def confere_ordem_fecho(comando, codigo, texto, ligada=True):
    """[achado] do fecho fora da ordem RESUMO, ações, código, ou com linha depois do código,
    nomeando o comando."""
    if not ligada:
        return []
    linhas = texto.splitlines()
    problemas = []
    if codigo == Saida.OK:
        if not any(x.strip() == TITULO_RESUMO for x in linhas):
            problemas.append(f"`{comando}`: bloco RESUMO ausente em código OK")
        if any(x.startswith("Código de saída:") for x in linhas):
            problemas.append(f"`{comando}`: linha do código em saída OK")
        return problemas
    indices = {}
    for rotulo, procurado in (("resumo", TITULO_RESUMO), ("acoes", TITULO_ACOES),
                              ("codigo", linha_final(codigo))):
        i = next((k for k, x in enumerate(linhas) if x.strip() == procurado), None)
        if i is None:
            problemas.append(f"`{comando}`: falta `{procurado}` no fecho")
        else:
            indices[rotulo] = i
    if len(indices) == 3:
        if not indices["resumo"] < indices["acoes"] < indices["codigo"]:
            problemas.append(f"`{comando}`: fora da ordem RESUMO, ações, código")
        if indices["codigo"] != len(linhas) - 1:
            problemas.append(f"`{comando}`: há linha depois do código de saída")
    return problemas


def confere_json_resumo(comando, texto, ligada=True):
    """[achado] do documento JSON sem `resumo` válido, com a linha de defeito do resumo ou
    com `acoes`, nomeando o comando."""
    if not ligada:
        return []
    try:
        doc = json.loads(texto)
    except ValueError:
        return [f"`{comando}`: stdout não é JSON válido"]
    if not isinstance(doc, dict):
        return [f"`{comando}`: documento JSON não é objeto"]
    problemas = []
    resumo = doc.get("resumo")
    if not isinstance(resumo, list) or not resumo:
        problemas.append(f"`{comando}`: documento JSON sem campo `resumo`")
    elif any(_norm(RESUMO_NAO_DECLARADO) in _norm(x) for x in resumo):
        problemas.append(f"`{comando}`: {RESUMO_NAO_DECLARADO}")
    if "acoes" in doc:
        problemas.append(f"`{comando}`: ações corretivas não entram no JSON")
    return problemas


def confere_saida(comando, codigo, stdout, stderr="", json_=False, largura_=None):
    """[achado] das conferências de apresentação sobre a saída real de `comando`.

    Na forma textual, a largura se confere no stdout e no stderr e o fecho no stdout; com
    `--json`, o stdout é o documento (sem quebra) e o fecho textual vai ao stderr. Cada achado
    nomeia o comando, e os de largura nomeiam a linha."""
    achados = []
    canais = [stderr] if json_ else [stdout, stderr]
    for canal in canais:
        if canal:
            achados += [f"`{comando}`: {x}"
                        for x in confere_largura(canal, largura_)]
    texto_fecho = stderr if json_ else stdout
    achados += confere_resumo(comando, texto_fecho)
    achados += confere_acao(comando, codigo, texto_fecho)
    achados += confere_ordem_fecho(comando, codigo, texto_fecho)
    if json_:
        achados += confere_json_resumo(comando, stdout)
    return achados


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
    p.add_argument("--verbose", action="store_true")
    p.add_argument("--detalhado", action="store_true")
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


def _sem_verbose():
    """Cópia da tabela com `--verbose` retirado de um comando, para provar a montagem."""
    comandos = tuple(
        dataclasses.replace(c, opcoes=tuple(o for o in c.opcoes if o.nome != "--verbose"))
        if c.caminho == "buscas validar" else c
        for c in T.COMANDOS)
    return comandos, "`buscas validar`"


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
    corpo = linhas[:linhas.index(TITULO_RESUMO)] if TITULO_RESUMO in linhas else linhas
    g.testa("largura 80: linha de mais de 120 caracteres sai quebrada, sem perder texto e "
            "com continuação recuada",
            cod == Saida.OK and len(frase) > 120 and len(corpo) > 1
            and confere_largura(out, 80) == []
            and " ".join(x.strip() for x in corpo) == frase
            and all(x.startswith("  ") for x in corpo[1:]),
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

    # Fecho único: RESUMO declarado (sem ele, defeito do script), ação em todo código
    # diferente de OK, ordem RESUMO-ações-código e `resumo` no documento JSON.
    cod, out, _err = _roda_ficticio(lambda _a: Saida.OK)
    achados = confere_resumo("ficticio", out)
    g.testa("comando injetado sem resumo declarado: a conferência acusa, nomeando o "
            "comando",
            cod == Saida.OK and len(achados) == 1 and "`ficticio`" in achados[0]
            and _norm(RESUMO_NAO_DECLARADO) in achados[0], f"{achados!r} {out!r}")
    g.testa("comando sem resumo declarado: com a conferência desligada, o caso falharia",
            confere_resumo("ficticio", out, ligada=False) == [], "")

    def _com_resumo(_a):
        S.registra_resumo("conferido: 1 item, nenhuma alteração")
        return Saida.OK

    cod, out, _err = _roda_ficticio(_com_resumo)
    g.testa("comando com resumo declarado: o bloco RESUMO traz a linha, sem defeito",
            cod == Saida.OK and confere_resumo("ficticio", out) == []
            and "conferido: 1 item, nenhuma alteração" in out
            and TITULO_RESUMO in out.splitlines(), out)

    cod, out, _err = _roda_ficticio(lambda _a: Saida.DADOS)
    achados = confere_acao("ficticio", cod, out)
    g.testa("comando que termina DADOS sem ação: a conferência acusa, nomeando o comando",
            cod == Saida.DADOS and any("`ficticio`" in x
                                       and _norm(ACAO_NAO_DECLARADA) in x for x in achados),
            f"{achados!r} {out!r}")
    g.testa("comando DADOS sem ação: com a conferência desligada, o caso falharia",
            confere_acao("ficticio", cod, out, ligada=False) == [], "")

    cod, out, _err = _roda_ficticio(lambda _a: reprova("corrigir `x` e repetir"))
    achados = confere_ordem_fecho("ficticio", cod, out)
    g.testa("fecho em código diferente de OK: ordem RESUMO, ações, código, sem nada depois "
            "da linha do código",
            cod == Saida.REPROVADO and not achados
            and out.index(TITULO_RESUMO) < out.index(TITULO_ACOES)
            < out.index(linha_final(Saida.REPROVADO))
            and out.splitlines()[-1] == linha_final(Saida.REPROVADO),
            f"{achados!r} {out!r}")
    fora_de_ordem = "\n".join([linha_final(Saida.REPROVADO), TITULO_ACOES, "  - corrigir",
                               TITULO_RESUMO, "  - conferido"])
    achados = confere_ordem_fecho("ficticio", Saida.REPROVADO, fora_de_ordem)
    g.testa("fecho fora da ordem RESUMO, ações, código: a conferência acusa, nomeando o "
            "comando",
            any("`ficticio`" in x and "ordem" in x for x in achados), f"{achados!r}")
    g.testa("fecho fora de ordem injetado: com a conferência desligada, o caso falharia",
            confere_ordem_fecho("ficticio", Saida.REPROVADO, fora_de_ordem,
                                ligada=False) == [], "")

    # JSON: `resumo` dentro do documento; ações e blocos textuais fora do stdout.
    def _json_com_resumo(_a):
        S.registra_resumo("conferido: 2 itens")
        S.imprime_json({"ok": True})
        return Saida.OK

    cod, out, _err = _roda_ficticio(_json_com_resumo, ["ficticio", "--json"],
                                    verbo="mostrar")
    try:
        doc = json.loads(out)
    except ValueError:
        doc = None
    achados = confere_json_resumo("ficticio", out)
    g.testa("JSON com `resumo`: documento válido traz as linhas do RESUMO, sem bloco textual "
            "no stdout",
            cod == Saida.OK and doc is not None
            and doc.get("resumo") == ["conferido: 2 itens"]
            and "acoes" not in doc and TITULO_RESUMO not in out and not achados,
            f"{achados!r} stdout={out!r}")

    def _json_sem_resumo(_a):
        S.imprime_json({"ok": True})
        return Saida.OK

    cod, out, _err = _roda_ficticio(_json_sem_resumo, ["ficticio", "--json"],
                                    verbo="mostrar")
    achados = confere_json_resumo("ficticio", out)
    g.testa("comando injetado que emite JSON sem resumo: a conferência acusa, nomeando o "
            "comando",
            cod == Saida.OK and achados and any("`ficticio`" in x
                                                and _norm(RESUMO_NAO_DECLARADO) in x
                                                for x in achados),
            f"{achados!r} stdout={out!r}")
    g.testa("JSON sem resumo injetado: com a conferência desligada, o caso falharia",
            confere_json_resumo("ficticio", out, ligada=False) == [], "")

    # Ações corretivas em JSON: fora do documento (só na forma textual); o documento traz
    # `resumo` e o fecho textual vai para o stderr.
    def _json_excecao(_a):
        S.registra_resumo("erro de teste em JSON")
        raise Reprovado("falha em JSON", acao="corrigir `config.toml` e repetir")

    cod, out, err = _roda_ficticio(_json_excecao, ["ficticio", "--json"], verbo="mostrar")
    try:
        doc = json.loads(out)
    except ValueError:
        doc = None
    g.testa("erro em JSON: documento válido com `resumo` e sem `acoes`, e o bloco textual "
            "só no stderr",
            cod == Saida.REPROVADO and doc is not None
            and doc.get("resumo") == ["erro de teste em JSON"]
            and "acoes" not in doc
            and TITULO_ACOES not in out and TITULO_ACOES in err
            and "Código de saída" in err,
            f"stdout={out!r} stderr={err!r}")

    def _json_reprovado(_a):
        S.registra_resumo("reprovação em JSON")
        codigo = reprova("ajustar a chave e rodar `python3 -m rsl protocolo gerar --gravar`")
        S.imprime_json({"resultado": "reprovado", "codigo": int(codigo)})
        return codigo

    cod, out, err = _roda_ficticio(_json_reprovado, ["ficticio", "--json"], verbo="mostrar")
    try:
        doc = json.loads(out)
    except ValueError:
        doc = None
    g.testa("reprovação em JSON: documento traz `resumo` e não traz `acoes`; o bloco textual "
            "só sai no stderr",
            cod == Saida.REPROVADO and doc is not None
            and doc.get("resumo") == ["reprovação em JSON"]
            and "acoes" not in doc
            and TITULO_ACOES not in out and TITULO_ACOES in err
            and "Código de saída" in err,
            f"stdout={out!r} stderr={err!r}")

    # Ações das exceções tipadas e do erro de uso.
    def _config_invalida(_a):
        raise ConfiguracaoInvalida("config.toml: chave desconhecida em `[protocolo]`: "
                                   "['x']")

    cod, out, _err = _roda_ficticio(_config_invalida)
    acoes_lidas = le_bloco_acoes(out)
    g.testa("ConfiguracaoInvalida declara ação com a chave e o arquivo, no bloco",
            cod == Saida.CONFIGURACAO and any(
                "config.toml" in a and "[protocolo]" in a and "x" in a
                for a in acoes_lidas), f"{acoes_lidas!r} {out!r}")
    cmd_copia = next(c for c in T.COMANDOS if c.caminho == "buscas importar")
    cmd_sem_copia = next(c for c in T.COMANDOS if c.caminho == "sementes sincronizar")
    acao_copia = FonteExterna("Zotero fechado").acao_corretiva(cmd_copia)
    acao_sem = FonteExterna("Zotero fechado").acao_corretiva(cmd_sem_copia)
    g.testa("FonteExterna declara abrir o Zotero ou repetir com `--copia`, e a execução é "
            "do pesquisador",
            "abrir o Zotero" in acao_copia and "com `--copia`" in acao_copia
            and "execução é do pesquisador" in acao_copia, acao_copia)
    g.testa("FonteExterna em comando sem `--copia` não sugere `--copia`",
            "abrir o Zotero" in acao_sem and "execução é do pesquisador" in acao_sem
            and "--copia" not in acao_sem, acao_sem)
    saida, erro = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
        cod = M.main(["indicadores", "medir"])
    texto = saida.getvalue()
    g.testa("erro de uso: fecho com RESUMO, ação de consultar a ajuda do comando e linha "
            "USO",
            cod == int(Saida.USO)
            and TITULO_RESUMO in texto.splitlines()
            and "python3 -m rsl indicadores medir -h" in _norm(texto)
            and TITULO_ACOES in texto.splitlines()
            and texto.splitlines()[-1] == linha_final(Saida.USO),
            f"cod={cod} {texto[-400:]!r}")

    # Modo enxuto e `--verbose` em todo comando: a montagem acrescenta `--verbose` a todo
    # comando, aceito com qualquer atributo; a cópia da tabela com comando sem `--verbose`
    # reprova a montagem. `detalhe` só imprime no modo verboso, e o modo é empilhável.
    ap, topo = _copia()
    sem_verbose = []
    for c in T.COMANDOS:
        parser_c = _acao(topo, c.componente, c.verbo)
        if "--verbose" not in parser_c._option_string_actions:
            sem_verbose.append(c.caminho)
    g.testa("todo comando da tabela aceita `--verbose`, provado pela montagem",
            not sem_verbose, ", ".join(sem_verbose))

    def _verbose_recusado():
        problemas_ = []
        for c in T.COMANDOS:
            atributos = [o for o in c.opcoes if o.atributo] or [None]
            for at in atributos:
                campos = {"verbose": True}
                if at is not None:
                    campos[T._destino(at)] = True
                if T.valida_atributos(argparse.Namespace(**campos), c):
                    problemas_.append(f"{c.caminho} ({at.nome if at else 'sem atributo'})")
        return problemas_

    recusados = _verbose_recusado()
    g.testa("`--verbose` aceito com qualquer atributo em todo comando",
            not recusados, ", ".join(recusados))
    aceito_tudo = True
    try:
        ns_tudo = ap.parse_args(["projeto", "validar", "--tudo", "--sem-autoteste", "--verbose"])
    except SystemExit:
        aceito_tudo = False
        ns_tudo = None
    g.testa("`projeto validar --tudo --sem-autoteste --verbose` é aceito, e não USO",
            aceito_tudo and ns_tudo is not None and ns_tudo.verbose is True, "")

    comandos_sv, nome_sv = _sem_verbose()
    erro_montagem = ""
    try:
        T.monta(M._Parser, "", "", "", comandos=comandos_sv)
    except ValueError as e:
        erro_montagem = str(e)
    g.testa("cópia da tabela com comando sem `--verbose`: a montagem reprova, nomeando o "
            "comando",
            nome_sv in erro_montagem, erro_montagem or "montagem aceitou o comando")

    def _detalhe_ficticio(_a):
        S.registra_resumo("conferido: modo de saída")
        S.detalhe("medida só no verboso")
        return Saida.OK

    cod, out, _err = _roda_ficticio(_detalhe_ficticio)
    g.testa("modo enxuto: `detalhe` não imprime a linha de medida",
            cod == Saida.OK and "medida só no verboso" not in out, out)
    cod, out, _err = _roda_ficticio(_detalhe_ficticio, ["ficticio", "--verbose"])
    g.testa("modo verboso: `--verbose` imprime a linha de `detalhe`",
            cod == Saida.OK and "medida só no verboso" in out, out)
    cod, out, _err = _roda_ficticio(_detalhe_ficticio, ["ficticio", "--detalhado"])
    g.testa("`--detalhado` implica `--verbose` no modo de saída",
            cod == Saida.OK and "medida só no verboso" in out, out)

    with S.em_verboso(False):
        base = S.verboso()
        with S.em_verboso(True):
            neto = S.verboso()
            with S.em_verboso(False):
                bisneto = S.verboso()
            volta = S.verboso()
        fim = S.verboso()
    g.testa("modo verboso empilhável: a chamada aninhada troca o modo e devolve o de fora",
            base is False and neto is True and bisneto is False and volta is True
            and fim is False, f"{base} {neto} {bisneto} {volta} {fim}")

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
    # Saídas reais de subcomandos da tabela, herméticas (configuração em temporários, sem
    # rede e sem gravar no projeto): as conferências de apresentação passam nelas, e um
    # defeito real injetado em um comando da tabela é acusado nomeando comando e linha.
    import os                                                      # noqa: PLC0415
    import pathlib                                                 # noqa: PLC0415
    import tempfile                                                # noqa: PLC0415
    from ..arquivos import documento                               # noqa: PLC0415
    from .. import relatorio as REL                                # noqa: PLC0415
    with tempfile.TemporaryDirectory() as tmp_real:
        cfg_real = pathlib.Path(tmp_real) / "config.toml"
        cfg_real.write_text(documento(ctx.config.dado), encoding="utf-8")
        antes_cfg = os.environ.get("RSL_CONFIG")
        os.environ["RSL_CONFIG"] = str(cfg_real)

        def roda_real(argv):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                codigo = M.main(list(argv))
            return Saida(codigo), out.getvalue(), err.getvalue()

        try:
            for argv, eh_json in (
                    (("projeto", "mostrar", "--gramatica"), False),
                    (("projeto", "mostrar", "--gramatica", "--json"), True),
                    (("projeto", "mostrar", "--configuracao", "--pendencias"), False)):
                comando_real = " ".join(argv)
                cod_r, out_r, err_r = roda_real(argv)
                achados = confere_saida(comando_real, cod_r, out_r, err_r, json_=eh_json,
                                        largura_=ctx.config.largura())
                g.testa(f"saída real de `{comando_real}` passa nas conferências de "
                        f"apresentação", not achados, "; ".join(achados))

            original = REL.cmd_gramatica

            def defeito_largura(_ctx, _a):
                S.bruto(sys.stdout).write(" ".join(["palavra"] * 20) + "\n")
                S.registra_resumo("conferido: defeito injetado")
                return Saida.OK

            REL.cmd_gramatica = defeito_largura
            try:
                cod_d, out_d, err_d = roda_real(("projeto", "mostrar", "--gramatica"))
            finally:
                REL.cmd_gramatica = original
            achados_d = confere_saida("projeto mostrar --gramatica", cod_d, out_d, err_d,
                                      largura_=ctx.config.largura())
            g.testa("defeito real injetado (linha longa fora do fluxo) é acusado nomeando "
                    "comando e linha",
                    any("projeto mostrar --gramatica" in x and "linha 1" in x
                        for x in achados_d), "; ".join(achados_d))

            def defeito_sem_acao(_ctx, _a):
                return reprova()

            REL.cmd_gramatica = defeito_sem_acao
            try:
                cod_f, out_f, err_f = roda_real(("projeto", "mostrar", "--gramatica"))
            finally:
                REL.cmd_gramatica = original
            achados_f = confere_saida("projeto mostrar --gramatica", cod_f, out_f, err_f,
                                      largura_=ctx.config.largura())
            g.testa("defeito real injetado (código não OK sem resumo nem ação) é acusado "
                    "nomeando o comando",
                    any("projeto mostrar --gramatica" in x
                        and _norm(ACAO_NAO_DECLARADA) in x for x in achados_f)
                    and any("projeto mostrar --gramatica" in x
                            and _norm(RESUMO_NAO_DECLARADO) in x for x in achados_f),
                    "; ".join(achados_f))
        finally:
            if antes_cfg is None:
                os.environ.pop("RSL_CONFIG", None)
            else:
                os.environ["RSL_CONFIG"] = antes_cfg

    f.segundos = 1.25
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        relatorio([f], tempo=True)
    texto_tempo = saida.getvalue()
    g.testa("--tempo relata o tempo por grupo e o total; a saída padrão não",
            "1.2s" in texto_tempo and "Tempo total: 1.2s" in texto_tempo
            and "Tempo total" not in texto_padrao, texto_tempo[-200:])
