"""Autoteste das contagens do fluxograma PRISMA.

Os casos montam uma cópia da pasta de `execucao`, escrevem o registro das execuções e o
mapeamento, e leem as etapas de um Zotero sintético com coleções e etiquetas. Cada
conferência é provada desligada: sem ela, o defeito que lhe cabe passa, e o caso falharia.
A identificação vem do registro; a etapa não mapeada aparece como não mapeada e não acessa
o Zotero.
"""

import contextlib
import io
import json
import pathlib
import tempfile
import tomllib
import types

from .. import dados as DA
from ..arquivos import grava
from ..auditoria_corpus import contagem as CT
from ..auditoria_corpus import esquema as EC
from ..erros import ErroRSL
from ..integracoes.memoria import (CHAVE_SINTETICA, ServidorVersoes,
                                   credenciais_sinteticas)
from ..integracoes.zotero import cliente as ZC
from ..saida import Saida
from ..dominio.expressoes import I_EB
from ..adaptadores import I_EX
from . import ident
from . import acoes_de
from .busca import entrada_do_registro, _texto_vigente
from .dados import _so_as_chaves
from .fontes import com_registro


def _roda(funcao):
    """(código, stdout, mensagem da exceção)."""
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            r = funcao()
        return Saida(r), out.getvalue(), ""
    except ErroRSL as e:
        return Saida(e.codigo), out.getvalue(), str(e)


def _args(**extra):
    base = {"json": False, "gravar": False, "copia": False}
    base.update(extra)
    return types.SimpleNamespace(**base)


def _cenario(ctx, pasta):
    """Cópia da pasta de `execucao` em `pasta`, sem o registro central e sem os arquivos de
    mapeamento e instantâneo; devolve o contexto."""
    from .busca import _cenario_de_registro_em_memoria                  # noqa: PLC0415
    cx, _ = _cenario_de_registro_em_memoria(ctx, pasta)
    _so_as_chaves(cx.config, "execucao", [b["sigla"] for b in ctx.protocolo()["bases"]])
    (cx.config.caminho("execucao.mapeamento_zotero")).unlink(missing_ok=True)
    (cx.config.caminho("execucao.instantaneo_prisma")).unlink(missing_ok=True)
    return cx


def _com_execucoes(cx, por_sigla):
    """O contexto com o `execucoes.toml` de cada base em memória; a base sem entrada fica sem
    arquivo. A execução sem texto recebe o texto vigente da expressão na sua base, para o
    caso não nascer defasado; o texto explicitado (o da execução de antes da mudança) fica.
    A execução sem expressão é da executada: as contagens do fluxograma são do corpus dela."""
    executada = cx.protocolo()["papeis"]["geral"]
    for x in cx.protocolo()["bases"]:
        for e in por_sigla.get(x["sigla"]) or []:
            if not e.get("expressao"):
                e["expressao"] = executada
            if not e.get("texto"):
                e["texto"] = _texto_vigente(cx, x["sigla"], e.get("expressao") or "")
    return com_registro(cx, {"bases": {
        x["id"]: {"base": x["sigla"], "execucoes": por_sigla.get(x["sigla"]) or []}
        for x in cx.protocolo()["bases"]}})


def _execucao(ident, lidos, quando="2026-01-01T10:00", **extra):
    """A entrada do registro; sem `expressao` explícita, fica None e `_com_execucoes` a
    completa com a executada (as contagens do fluxograma são do corpus dela)."""
    e = entrada_do_registro(ident, quando, "ativa", lidos=lidos, **extra)
    e["expressao"] = extra.get("expressao")
    return e


def _item(chave, titulo, colecoes=(), tags=()):
    return {"key": chave, "version": 1,
            "data": {"key": chave, "version": 1, "itemType": "journalArticle",
                     "title": titulo, "collections": list(colecoes),
                     "tags": [{"tag": t} for t in tags]}}


def _servidor(ctx, colecoes, itens):
    biblioteca = ctx.config.valor("zotero.search_library")
    return ServidorVersoes(biblioteca, colecoes, {i["key"]: i for i in itens})


def _cliente(ctx, servidor, via="web"):
    if via == "web":
        return ZC.Cliente("web", CHAVE_SINTETICA, servidor)
    return ZC.Cliente("local", None, servidor, credenciais_sinteticas)


def _com_cliente(cx, servidor, via="web"):
    return cx.com_integracoes(zotero=_cliente(cx, servidor, via))


def _escreve(cx, chave, texto):
    grava(cx.config.caminho(f"execucao.{chave}"), texto)


def _texto_do_mapeamento(etapas):
    """`etapas` [(etapa, tipo, valor)] no texto TOML que o pesquisador edita."""
    linhas = []
    for etapa, tipo, valor in etapas:
        linhas += [f"[{etapa}]", f'{tipo} = "{valor}"', ""]
    return "\n".join(linhas)


def _contagens_do_json(saida):
    dado = json.loads(saida)
    return {c["nome"]: c["valor"] for c in dado["contagens"]}, dado


def _identificacao(ctx, g):
    """A identificação e as duplicatas vêm do registro, e a ausência de etapa mapeada não
    acessa o Zotero."""
    with tempfile.TemporaryDirectory() as tmp:
        cx = _cenario(ctx, pathlib.Path(tmp) / "cenario")
        siglas = [b["sigla"] for b in ctx.protocolo()["bases"]]
        cx = _com_execucoes(cx, {siglas[0]: [_execucao(ident(I_EX, 1), 100)],
                             siglas[1]: [_execucao(ident(I_EX, 1), 150,
                                                   duplicatas_removidas=30)]})
        srv = _servidor(ctx, {}, [])
        cx = _com_cliente(cx, srv)
        cod, saida, erro = _roda(lambda: CT.cmd_contar(cx, _args(json=True)))
        contagens, dado = _contagens_do_json(saida)
        g.testa("sem etapa mapeada: identificação por base, total e duplicatas, e as etapas "
                "seguintes como não mapeadas",
                cod == Saida.OK
                and dado["identificacao"]["total_registros_lidos"] == 250
                and dado["identificacao"]["duplicatas_removidas"] == 30
                and [x["base"] for x in dado["identificacao"]["por_base"]] == siglas[:2]
                and set(contagens.values()) == {None},
                f"{cod.name} {erro[:120]} {contagens}")
        g.testa("sem etapa mapeada: o comando não acessa o Zotero (nenhum pedido)",
                srv.pedidos == [], f"{len(srv.pedidos)} pedido(s)")

        # Execução defasada: a Leitura do corpus é construída antes de ler o Zotero e a
        # defasagem vai ao relato; o comando prossegue. Sem o relato, o elo some e o caso
        # falharia.
        from ..busca import registro as RG                            # noqa: PLC0415
        executada = cx.protocolo()["papeis"]["geral"]
        antigo = "texto da execução de antes da mudança das STRs"
        cx_d = _com_execucoes(cx, {siglas[0]: [_execucao(ident(I_EX, 1), 100, expressao=executada,
                                                         texto=antigo)],
                                   siglas[1]: [_execucao(ident(I_EX, 1), 150,
                                                         duplicatas_removidas=30)]})
        cod, out, erro = _roda(lambda: CT.cmd_contar(cx_d, _args()))
        g.testa("execução defasada: `corpus contar` prossegue, registra o elo do texto e "
                "sai OK", cod == Saida.OK and "texto diferente do vigente" in out
                and siglas[0] in out and "buscas importar" in out,
                f"{cod.name} {erro[:120]} {out[-200:]}")
        original = RG.RELATA_DEFASAGENS
        RG.RELATA_DEFASAGENS = False
        try:
            cod_s, out_s, _ = _roda(lambda: CT.cmd_contar(cx_d, _args()))
        finally:
            RG.RELATA_DEFASAGENS = original
        g.testa("execução defasada: sem o relato da Leitura, o elo some e o caso falharia "
                "(o comando continua OK)",
                cod_s == Saida.OK and "texto diferente do vigente" not in out_s,
                f"{cod_s.name} {out_s[-160:]}")
        # A prova acima vale também no modo padrão de produção; o caso seguinte desliga a
        # cópia e injeta o cliente, para que a leitura viva das sementes apareceria como
        # pedido ao servidor se `corpus contar` ainda carregasse o protocolo com o Zotero.
        vivo = _servidor(ctx, {}, [])
        cx_vivo = _com_cliente(cx._copia(copia=False, zotero=None), vivo)
        cod_v, _saida_v, erro_v = _roda(lambda: CT.cmd_contar(cx_vivo, _args(json=True)))
        g.testa("sem etapa mapeada: com a leitura viva habilitada, o comando não acessa o "
                "Zotero (nenhum pedido)",
                cod_v == Saida.OK and vivo.pedidos == [],
                f"{cod_v.name} {erro_v[:120]} {len(vivo.pedidos)} pedido(s)")


def _identificacao_de_todas(b):
    """A identificação como antes da change 26: todas as ativas, sem o recorte da executada
    (a prova de "Expressões fora do corpus")."""
    from ..busca.registro import versao_ativa                        # noqa: PLC0415
    ativas, _, _, _ = versao_ativa(b.registro.consultas())
    por_base = {}
    for c in ativas:
        k = por_base.setdefault(c["base"], {"base": c["base"], "execucoes": 0,
                                            "registros_lidos": 0,
                                            "duplicatas_removidas": 0})
        k["execucoes"] += 1
        k["registros_lidos"] += c.get("registros_lidos") or 0
        k["duplicatas_removidas"] += c.get("duplicatas_removidas") or 0
    ordem = [x["sigla"] for x in b.d["bases"]]
    itens = [por_base[x] for x in ordem if x in por_base]
    total = sum(x["registros_lidos"] for x in itens)
    duplicatas = sum(x["duplicatas_removidas"] for x in itens)
    return {"por_base": itens, "total_registros_lidos": total,
            "duplicatas_removidas": duplicatas,
            "identificacao_depurada": total - duplicatas}


def _identificacao_pelo_retorno(b):
    """A identificação que somaria o retorno declarado de cada lote, e não os
    `registros_lidos` (a prova de "Lotes de uma consulta")."""
    from ..busca.registro import versao_ativa                        # noqa: PLC0415
    ativas, _, _, _ = versao_ativa(b.registro.consultas())
    total = sum(c.get("retorno_declarado") or 0 for c in ativas)
    return {"por_base": [], "total_registros_lidos": total,
            "duplicatas_removidas": 0, "identificacao_depurada": total}


def _fora_do_corpus_e_lotes(ctx, g):
    """As contagens somam só a executada — fidelidade e controle ficam fora — e os lotes de
    uma consulta somam os `registros_lidos`, não o retorno vezes o número de lotes. Cada
    recorte é provado desligado: sem ele, o caso falharia."""
    # Expressões fora do corpus (spec `fluxograma-prisma`).
    with tempfile.TemporaryDirectory() as tmp:
        cx = _cenario(ctx, pathlib.Path(tmp) / "cenario")
        executada = cx.protocolo()["papeis"]["geral"]
        wos = next(x["sigla"] for x in ctx.protocolo()["bases"]
                   if x["sigla"] == "wos")
        cx = _com_execucoes(cx, {wos: [
            _execucao("E4", 183, expressao=executada),
            _execucao("E2", 49, expressao=ident(I_EB, 2)),
            _execucao("E3", 53, expressao=ident(I_EB, 3)),
            _execucao("E5", 4798, expressao=ident(I_EB, 5))]})
        cod, saida, erro = _roda(lambda: CT.cmd_contar(cx, _args(json=True)))
        dado = json.loads(saida)["identificacao"]
        w = next(x for x in dado["por_base"] if x["base"] == wos)
        g.testa("expressões fora do corpus: os identificados da WoS são só os da executada "
                "(183), sem as de fidelidade nem a de controle",
                cod == Saida.OK and w["registros_lidos"] == 183 and w["execucoes"] == 1
                and dado["total_registros_lidos"] == 183,
                f"{cod.name} {erro[:120]} {w}")
        original = CT._identificacao
        try:
            CT._identificacao = _identificacao_de_todas
            cod, saida, _ = _roda(lambda: CT.cmd_contar(cx, _args(json=True)))
            total = json.loads(saida)["identificacao"]["total_registros_lidos"]
        finally:
            CT._identificacao = original
        g.testa("sem o recorte da executada, as quatro expressões da WoS somariam 5 083 "
                "(o caso falharia)", total == 5083, f"{cod.name} {total}")

    # Lotes de uma consulta (spec `fluxograma-prisma`).
    with tempfile.TemporaryDirectory() as tmp:
        cx = _cenario(ctx, pathlib.Path(tmp) / "cenario")
        executada = cx.protocolo()["papeis"]["geral"]
        eric = next(x["sigla"] for x in ctx.protocolo()["bases"]
                    if x["sigla"] == "eric")
        fracionados = [189, 189, 189, 189, 189, 190, 190, 190]
        lotes = [_execucao(f"L{i}", lidos, expressao=executada, retorno=1515)
                 for i, lidos in enumerate(fracionados, 1)]
        cx = _com_execucoes(cx, {eric: lotes})
        cod, saida, erro = _roda(lambda: CT.cmd_contar(cx, _args(json=True)))
        dado = json.loads(saida)["identificacao"]
        e = next(x for x in dado["por_base"] if x["base"] == eric)
        g.testa("lotes de uma consulta: a ERIC soma os registros lidos dos oito lotes "
                "(1 515) e não oito vezes o retorno",
                cod == Saida.OK and e["registros_lidos"] == 1515 and e["execucoes"] == 8
                and dado["total_registros_lidos"] == 1515,
                f"{cod.name} {erro[:120]} {e}")
        original = CT._identificacao
        try:
            CT._identificacao = _identificacao_pelo_retorno
            cod, saida, _ = _roda(lambda: CT.cmd_contar(cx, _args(json=True)))
            total = json.loads(saida)["identificacao"]["total_registros_lidos"]
        finally:
            CT._identificacao = original
        g.testa("somando o retorno de cada lote ativo, os identificados da ERIC sairiam com "
                "12 120 (o caso falharia)", total == 8 * 1515, f"{cod.name} {total}")


def _triagem_e_texto(ctx, g):
    """A triagem mapeada a uma coleção e o texto completo a uma etiqueta: as contagens
    derivadas e a mesma leitura nas duas vias."""
    with tempfile.TemporaryDirectory() as tmp:
        cx = _cenario(ctx, pathlib.Path(tmp) / "cenario")
        siglas = [b["sigla"] for b in ctx.protocolo()["bases"]]
        cx = _com_execucoes(cx, {siglas[0]: [_execucao(ident(I_EX, 1), 100)],
                             siglas[1]: [_execucao(ident(I_EX, 1), 100,
                                                   duplicatas_removidas=80)]})
        itens = [_item(f"AUTO{i:04d}", f"Estudo {i}", [ "TRI00001" ],
                       ["avaliado"] if i < 30 else [])
                 for i in range(120)]
        _escreve(cx, "mapeamento_zotero",
                 _texto_do_mapeamento([(EC.TRIAGEM, "colecao", "TRI00001"),
                                       (EC.TEXTO, "etiqueta", "avaliado")]))
        cols = {"TRI00001": ("Triagem", None)}
        for via in ("web", "local"):
            srv = _servidor(ctx, cols, itens)
            c = _com_cliente(cx, srv, via)
            cod, saida, erro = _roda(lambda c=c: CT.cmd_contar(c, _args(json=True)))
            contagens, dado = _contagens_do_json(saida)
            g.testa(f"via {via}: triagem 120 e texto completo 30 dão 120 triados, 90 "
                    f"excluídos na triagem, 30 avaliados e as etapas seguintes não mapeadas",
                    cod == Saida.OK
                    and contagens["triados"] == 120
                    and contagens["excluidos_triagem"] == 90
                    and contagens["avaliados_texto_completo"] == 30
                    and contagens["excluidos_texto_completo"] is None
                    and contagens["incluidos"] is None
                    and dado["mapeamento"][EC.TRIAGEM] == {"tipo": "colecao",
                                                           "valor": "TRI00001"},
                    f"{cod.name} {erro[:120]} {contagens}")
            g.testa(f"via {via}: a saída em JSON traz a origem de cada contagem",
                    all(x["origem"] for x in dado["contagens"])
                    and any("colecao" in x["origem"] for x in dado["contagens"])
                    and any("etiqueta" in x["origem"] for x in dado["contagens"]),
                    f"{dado['contagens']}")


def _gravacao_e_instantaneo(ctx, g):
    """`--gravar` grava origem e chaves ordenadas, sem contagem; `--copia` repete as
    contagens sem o Zotero e com o mesmo resultado."""
    with tempfile.TemporaryDirectory() as tmp:
        cx = _cenario(ctx, pathlib.Path(tmp) / "cenario")
        siglas = [b["sigla"] for b in ctx.protocolo()["bases"]]
        cx = _com_execucoes(cx, {siglas[0]: [_execucao(ident(I_EX, 1), 100)],
                             siglas[1]: [_execucao(ident(I_EX, 1), 100,
                                                   duplicatas_removidas=80)]})
        itens = [_item(f"AUTO{i:04d}", f"Estudo {i}", ["TRI00001"],
                       ["avaliado"] if i < 30 else []) for i in range(120)]
        _escreve(cx, "mapeamento_zotero",
                 _texto_do_mapeamento([(EC.TRIAGEM, "colecao", "TRI00001"),
                                       (EC.TEXTO, "etiqueta", "avaliado")]))
        cols = {"TRI00001": ("Triagem", None)}
        cx_z = _com_cliente(cx, _servidor(ctx, cols, itens))
        cod, saida, erro = _roda(lambda: CT.cmd_contar(cx_z, _args(gravar=True, json=True)))
        contagens, _ = _contagens_do_json(saida)
        caminho = cx.config.caminho("execucao.instantaneo_prisma")
        dado = tomllib.loads(caminho.read_text(encoding="utf-8"))
        triagem = dado.get(EC.TRIAGEM) or {}
        chaves = triagem.get("chaves") or []
        g.testa("`--gravar`: o instantâneo traz a origem e as chaves ordenadas da etapa, sem "
                "contagem",
                cod == Saida.OK and triagem.get("colecao") == "TRI00001"
                and len(chaves) == 120 and chaves == sorted(chaves)
                and "data_hora" in dado
                and not any(k in ("contagem", "contagens", "itens", "total") for k in triagem),
                f"{cod.name} {erro[:120]} {triagem.get('colecao')} {len(chaves)}")
        # Sem o Zotero: o servidor novo registraria qualquer pedido, e não deve haver nenhum.
        vazio = _servidor(ctx, {}, [])
        cx_i = _com_cliente(cx, vazio)
        cod_i, saida_i, erro_i = _roda(lambda: CT.cmd_contar(
            cx_i, _args(copia=True, json=True)))
        contagens_i, _ = _contagens_do_json(saida_i)
        g.testa("`--copia` repete as contagens sem o Zotero e com o mesmo resultado",
                cod_i == Saida.OK and contagens_i == contagens and vazio.pedidos == [],
                f"{cod_i.name} {erro_i[:120]} {contagens_i} {len(vazio.pedidos)}")
        # Com a cópia desligada, o cliente vivo receberia o pedido das sementes se o comando
        # ainda as carregasse; `--copia` não pode tocar o Zotero nem nesse modo.
        vivo_i = _servidor(ctx, {}, [])
        cx_vi = _com_cliente(cx._copia(copia=False, zotero=None), vivo_i)
        cod_vi, saida_vi, erro_vi = _roda(lambda: CT.cmd_contar(
            cx_vi, _args(copia=True, json=True)))
        contagens_vi, _ = _contagens_do_json(saida_vi)
        g.testa("`--copia` não acessa o Zotero nem com a leitura viva habilitada",
                cod_vi == Saida.OK and contagens_vi == contagens and vivo_i.pedidos == [],
                f"{cod_vi.name} {erro_vi[:120]} {len(vivo_i.pedidos)} pedido(s)")
        caminho.unlink()
        cod, _, erro = _roda(lambda: CT.cmd_contar(cx_i, _args(copia=True)))
        g.testa("`--copia` sem o arquivo do instantâneo sai com USO, nomeando-o",
                cod == Saida.USO and "instantaneo_prisma" in erro, f"{cod.name} {erro[:120]}")
        cod, _, erro = _roda(lambda: CT.cmd_contar(
            cx_i, _args(gravar=True, copia=True)))
        g.testa("`--gravar` com `--copia` sai com USO (as duas leituras se excluem)",
                cod == Saida.USO, f"{cod.name} {erro[:120]}")
        return cx, itens, cols


def _divergencias(ctx, g):
    """A inclusão entre etapas e a triagem contra a identificação depurada reprovam; cada
    uma é provada desligada."""
    with tempfile.TemporaryDirectory() as tmp:
        cx = _cenario(ctx, pathlib.Path(tmp) / "cenario")
        siglas = [b["sigla"] for b in ctx.protocolo()["bases"]]
        cx = _com_execucoes(cx, {siglas[0]: [_execucao(ident(I_EX, 1), 100)],
                             siglas[1]: [_execucao(ident(I_EX, 1), 100,
                                                   duplicatas_removidas=80)]})
        # `incluidos` com um item que não está em `texto_completo` (nem na triagem).
        itens = [_item(f"AUTO{i:04d}", f"Estudo {i}", ["TRI00001"],
                       ["avaliado"] if i < 30 else []) for i in range(120)]
        itens.append(_item("FORA0001", "Fora do texto completo", ["INC00001"],
                           ["incluido"]))
        _escreve(cx, "mapeamento_zotero",
                 _texto_do_mapeamento([(EC.TRIAGEM, "colecao", "TRI00001"),
                                       (EC.TEXTO, "etiqueta", "avaliado"),
                                       (EC.INCLUIDOS, "colecao", "INC00001")]))
        cols = {"TRI00001": ("Triagem", None), "INC00001": ("Incluídos", None)}
        original = CT._confere_inclusao
        try:
            CT._confere_inclusao = lambda conjuntos: []
            cx_d = _com_cliente(cx, _servidor(ctx, cols, itens))
            cod, saida, erro = _roda(lambda: CT.cmd_contar(cx_d, _args()))
        finally:
            CT._confere_inclusao = original
        g.testa("com a conferência de inclusão desligada, o incluído fora do texto completo "
                "passa (o caso falharia)", cod == Saida.OK, f"{cod.name} {erro[:120]}")
        srv = _servidor(ctx, cols, itens)
        cx_d = _com_cliente(cx, srv)
        cod, saida, acoes = acoes_de(lambda: CT.cmd_contar(cx_d, _args()))
        g.testa("incluído fora do texto completo: sai REPROVADO, lista a chave e as "
                "contagens das duas etapas",
                cod == Saida.REPROVADO and "FORA0001" in saida
                and EC.INCLUIDOS in saida and EC.TEXTO in saida,
                f"{cod.name} {saida[:300]}")
        g.testa("divergência do corpus declara conferir no Zotero e corrigir o mapeamento "
                "e repetir `corpus contar`",
                len(acoes) == 1 and "conferir no Zotero" in acoes[0]
                and "execução do pesquisador" in acoes[0]
                and "corrigir o mapeamento" in acoes[0]
                and "corpus contar`" in acoes[0], f"{acoes!r}")
        cod, saida_j, _ = acoes_de(lambda: CT.cmd_contar(cx_d, _args(json=True)))
        dado_j = json.loads(saida_j)
        g.testa("divergência do corpus com --json traz `resumo` e não traz `acoes` no "
                "objeto",
                cod == Saida.REPROVADO and "acoes" not in dado_j
                and isinstance(dado_j.get("resumo"), list) and bool(dado_j.get("resumo")),
                f"{dado_j.get('resumo')!r} {dado_j.get('acoes')!r}")
        # Divergência impede a gravação: o instantâneo existente fica byte a byte.
        caminho = cx.config.caminho("execucao.instantaneo_prisma")
        grava(caminho, "data_hora = \"2026-01-01T00:00:00+00:00\"\n")
        antes = caminho.read_bytes()
        cod, _, erro = _roda(lambda: CT.cmd_contar(cx_d, _args(gravar=True)))
        g.testa("com divergência, `--gravar` sai REPROVADO e não toca o instantâneo",
                cod == Saida.REPROVADO and caminho.read_bytes() == antes,
                f"{cod.name} {erro[:120]}")

    with tempfile.TemporaryDirectory() as tmp:
        cx = _cenario(ctx, pathlib.Path(tmp) / "cenario")
        siglas = [b["sigla"] for b in ctx.protocolo()["bases"]]
        cx = _com_execucoes(cx, {siglas[0]: [_execucao(ident(I_EX, 1), 250)],
                             siglas[1]: [_execucao(ident(I_EX, 1), 250,
                                                   duplicatas_removidas=80)]})
        itens = [_item(f"AUTO{i:04d}", f"Estudo {i}", ["TRI00001"]) for i in range(410)]
        _escreve(cx, "mapeamento_zotero",
                 _texto_do_mapeamento([(EC.TRIAGEM, "colecao", "TRI00001")]))
        cols = {"TRI00001": ("Triagem", None)}
        original = CT._confere_triagem
        try:
            CT._confere_triagem = lambda conjuntos, i, d: []
            cx_d = _com_cliente(cx, _servidor(ctx, cols, itens))
            cod, _, erro = _roda(lambda: CT.cmd_contar(cx_d, _args()))
        finally:
            CT._confere_triagem = original
        g.testa("com a conferência da triagem desligada, triados diferentes da identificação "
                "depurada passam (o caso falharia)", cod == Saida.OK, f"{cod.name} {erro[:120]}")
        cx_d = _com_cliente(cx, _servidor(ctx, cols, itens))
        cod, saida, erro = _roda(lambda: CT.cmd_contar(cx_d, _args()))
        g.testa("triados diferentes da identificação depurada: sai REPROVADO, nomeando as "
                "três contagens",
                cod == Saida.REPROVADO and "410" in saida and "500" in saida
                and "80" in saida, f"{cod.name} {erro[:120]} {saida[:300]}")


def _colecao_ausente_e_etapa_vazia(ctx, g):
    """Coleção mapeada ausente reprova antes de contar; etiqueta vazia é zero, não ausente."""
    with tempfile.TemporaryDirectory() as tmp:
        cx = _cenario(ctx, pathlib.Path(tmp) / "cenario")
        siglas = [b["sigla"] for b in ctx.protocolo()["bases"]]
        cx = _com_execucoes(cx, {siglas[0]: [_execucao(ident(I_EX, 1), 120)]})
        _escreve(cx, "mapeamento_zotero",
                 _texto_do_mapeamento([(EC.TEXTO, "colecao", "FANT0001")]))
        itens = [_item(f"AUTO{i:04d}", f"Estudo {i}", []) for i in range(3)]
        original = CT._confere_colecoes
        try:
            CT._confere_colecoes = lambda *a, **k: None
            cod, _, erro = _roda(lambda: CT.cmd_contar(
                _com_cliente(cx, _servidor(ctx, {}, itens)), _args()))
        finally:
            CT._confere_colecoes = original
        g.testa("com a conferência da coleção desligada, a coleção ausente não sai REPROVADO "
                "(o caso falharia)", cod != Saida.REPROVADO, f"{cod.name} {erro[:120]}")
        srv = _servidor(ctx, {}, itens)
        cod, saida, acoes = acoes_de(lambda: CT.cmd_contar(_com_cliente(cx, srv), _args()))
        g.testa("coleção mapeada ausente: sai REPROVADO, nomeando a etapa e a chave, sem "
                "exibir contagem de etapa",
                cod == Saida.REPROVADO and EC.TEXTO in saida and "FANT0001" in saida
                and "IDENTIFICAÇÃO" not in saida and "CONTAGENS" not in saida,
                f"{cod.name} {saida[:160]}")
        g.testa("coleção mapeada ausente declara conferir no Zotero (execução do "
                "pesquisador) ou corrigir o mapeamento e repetir `corpus contar`",
                len(acoes) == 1
                and "conferir no Zotero a coleção 'FANT0001' mapeada na etapa" in acoes[0]
                and "execução do pesquisador" in acoes[0]
                and "corrigir o mapeamento" in acoes[0]
                and "corpus contar`" in acoes[0], f"{acoes!r}")

    with tempfile.TemporaryDirectory() as tmp:
        cx = _cenario(ctx, pathlib.Path(tmp) / "cenario")
        siglas = [b["sigla"] for b in ctx.protocolo()["bases"]]
        cx = _com_execucoes(cx, {siglas[0]: [_execucao(ident(I_EX, 1), 120)]})
        itens = [_item(f"AUTO{i:04d}", f"Estudo {i}", ["TRI00001"],
                       ["avaliado"] if i < 30 else []) for i in range(120)]
        _escreve(cx, "mapeamento_zotero",
                 _texto_do_mapeamento([(EC.TRIAGEM, "colecao", "TRI00001"),
                                       (EC.TEXTO, "etiqueta", "avaliado"),
                                       (EC.INCLUIDOS, "etiqueta", "nenhum-item")]))
        cols = {"TRI00001": ("Triagem", None)}
        cx_e = _com_cliente(cx, _servidor(ctx, cols, itens))
        cod, saida, erro = _roda(lambda: CT.cmd_contar(cx_e, _args(json=True)))
        contagens, _ = _contagens_do_json(saida)
        g.testa("etapa mapeada e vazia é zero incluídos, e não 'não mapeada'",
                cod == Saida.OK and contagens["incluidos"] == 0
                and contagens["excluidos_texto_completo"] == 30,
                f"{cod.name} {erro[:120]} {contagens}")


def _instantaneo_divergente(ctx, g):
    """O instantâneo tem de corresponder ao mapeamento: etapa ausente ou origem diferente
    reprova nomeando a etapa; desligada a conferência, o caso passaria."""
    with tempfile.TemporaryDirectory() as tmp:
        cx = _cenario(ctx, pathlib.Path(tmp) / "cenario")
        siglas = [b["sigla"] for b in ctx.protocolo()["bases"]]
        cx = _com_execucoes(cx, {siglas[0]: [_execucao(ident(I_EX, 1), 120)]})
        _escreve(cx, "mapeamento_zotero",
                 _texto_do_mapeamento([(EC.TRIAGEM, "colecao", "TRI00001"),
                                       (EC.TEXTO, "etiqueta", "avaliado")]))
        _escreve(cx, "instantaneo_prisma",
                 'data_hora = "2026-01-01T00:00:00+00:00"\n'
                 '[triagem_titulo_resumo]\ncolecao = "TRI00001"\n'
                 f'chaves = {json.dumps([f"AUTO{i:04d}" for i in range(120)])}\n')
        original = CT._confere_instantaneo
        try:
            CT._confere_instantaneo = lambda *a, **k: None
            cod, _, erro = _roda(lambda: CT.cmd_contar(cx, _args(copia=True)))
        finally:
            CT._confere_instantaneo = original
        g.testa("com a conferência do instantâneo desligada, a etapa mapeada ausente do "
                "instantâneo passa (o caso falharia)", cod == Saida.OK,
                f"{cod.name} {erro[:120]}")
        cod, texto, acoes = acoes_de(lambda: CT.cmd_contar(cx, _args(copia=True)))
        g.testa("etapa mapeada e ausente do instantâneo: sai REPROVADO, nomeando a etapa",
                cod == Saida.REPROVADO and EC.TEXTO in texto, f"{cod.name} {texto[:160]}")
        g.testa("instantâneo divergente declara corrigir o mapeamento ou regravar o "
                "instantâneo com `corpus contar --gravar`",
                len(acoes) == 1 and "corrigir o mapeamento" in acoes[0]
                and "regravar o instantâneo com `python3 -m rsl corpus contar --gravar`"
                in acoes[0], f"{acoes!r}")
        # `incluidos` passa de etiqueta (mapeamento) a coleção (instantâneo antigo).
        _escreve(cx, "mapeamento_zotero",
                 _texto_do_mapeamento([(EC.TRIAGEM, "colecao", "TRI00001"),
                                       (EC.INCLUIDOS, "etiqueta", "incluido")]))
        _escreve(cx, "instantaneo_prisma",
                 'data_hora = "2026-01-01T00:00:00+00:00"\n'
                 '[triagem_titulo_resumo]\ncolecao = "TRI00001"\n'
                 f'chaves = {json.dumps([f"AUTO{i:04d}" for i in range(120)])}\n'
                 '[incluidos]\ncolecao = "OUTRA0001"\nchaves = []\n')
        cod, texto, acoes = acoes_de(lambda: CT.cmd_contar(cx, _args(copia=True)))
        g.testa("mapeamento mudado depois do instantâneo: `incluidos` passa de etiqueta a "
                "coleção, e a leitura sai REPROVADO, nomeando a etapa",
                cod == Saida.REPROVADO and EC.INCLUIDOS in texto
                and any("corrigir o mapeamento" in a for a in acoes),
                f"{cod.name} {texto[:160]}")


def _dados_validar(ctx, g):
    """O mapeamento e o instantâneo na gramática de `dados validar`: o arquivo ausente é
    aceito; a etapa desconhecida, a origem dupla e o instantâneo sem `data_hora` reprovam,
    nomeando o que falta."""
    with tempfile.TemporaryDirectory() as tmp:
        cx = _cenario(ctx, pathlib.Path(tmp) / "cenario")
        siglas = [b["sigla"] for b in ctx.protocolo()["bases"]]
        cx = _com_execucoes(cx, {siglas[0]: [_execucao(ident(I_EX, 1), 10)]})
        base = DA.problemas_do_corpus(cx)
        g.testa("mapeamento e instantâneo ausentes: `dados validar` não reprova",
                base == [], f"{base[:1]}")
        _escreve(cx, "mapeamento_zotero",
                 _texto_do_mapeamento([(EC.TRIAGEM, "colecao", "AB12CD34")]))
        g.testa("etapa mapeada por coleção: `dados validar` não reprova o mapeamento",
                DA.problemas_do_corpus(cx) == [], f"{DA.problemas_do_corpus(cx)[:1]}")
        _escreve(cx, "mapeamento_zotero",
                 f'[incluidos]\ncolecao = "AB12CD34"\netiqueta = "lida"\n')
        probs = DA.problemas_do_corpus(cx)
        g.testa("coleção e etiqueta juntas: `dados validar` reprova, nomeando a etapa e os "
                "dois campos",
                bool(probs) and EC.INCLUIDOS in probs[0] and "colecao" in probs[0]
                and "etiqueta" in probs[0], f"{probs[:1]}")
        _escreve(cx, "mapeamento_zotero", '[elegibilidade]\ncolecao = "AB12CD34"\n')
        probs = DA.problemas_do_corpus(cx)
        g.testa("etapa desconhecida: `dados validar` reprova, nomeando a etapa e as aceitas",
                bool(probs) and "elegibilidade" in probs[0]
                and all(x in probs[0] for x in EC.ETAPAS), f"{probs[:1]}")
        (cx.config.caminho("execucao.mapeamento_zotero")).unlink()
        g.testa("mapeamento ausente: a pasta da execução continua fechada",
                not [p for p in DA.problemas_pasta_fechada(cx.config, siglas)
                     if "mapeamento_zotero" in str(p)],
                f"{DA.problemas_pasta_fechada(cx.config, siglas)[:1]}")
        _escreve(cx, "instantaneo_prisma",
                 '[triagem_titulo_resumo]\ncolecao = "AB12CD34"\nchaves = ["A"]\n')
        probs = DA.problemas_do_corpus(cx)
        g.testa("instantâneo sem `data_hora`: `dados validar` reprova, nomeando o campo",
                bool(probs) and "data_hora" in probs[0], f"{probs[:1]}")


def casos(ctx, g):
    _identificacao(ctx, g)
    _fora_do_corpus_e_lotes(ctx, g)
    _triagem_e_texto(ctx, g)
    _gravacao_e_instantaneo(ctx, g)
    _divergencias(ctx, g)
    _colecao_ausente_e_etapa_vazia(ctx, g)
    _instantaneo_divergente(ctx, g)
    _dados_validar(ctx, g)
