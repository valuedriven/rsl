"""Cópia conferida com o Zotero: marcador, conferência em dois níveis e download.

As cópias das execuções e a cópia da coleção de sementes são conferidas antes da leitura.
O nível 1 é um pedido condicional por biblioteca (`If-Modified-Since-Version`); o nível 2 é
o mapa `{chave: versão}` da coleção, que diz se entrou, saiu ou mudou item. Uma mudança da
biblioteca só em outra coleção não baixa a cópia: o mapa da coleção confirma que ela está
igual, e o marcador passa a guardar essa verificação para o próximo caminho barato.

Baixar de novo só acontece quando a cópia ou o marcador faltam, a via, a biblioteca ou a
coleção diferem do marcado, a coleção mudou ou `--force` foi pedido. O download de uma
execução relê a coleção em RIS, recompõe os itens que a deduplicação moveu, confere
`registros_lidos` e só então grava a cópia e, depois dela, o marcador.
"""

import datetime
import pathlib
import tempfile

from .. import marcador as M
from .. import zotero as Z
from ..erros import DadosInvalidos


def _vazia(c):
    return int(c.get("registros_lidos") or 0) == 0


def _agora():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def _status(ctx):
    """A lista de cópias conferidas nesta execução, guardada no contexto."""
    guardados = getattr(ctx, "_copias_status", None)
    if guardados is None:
        guardados = []
        setattr(ctx, "_copias_status", guardados)
    return guardados


def _conferidas(ctx):
    feitas = getattr(ctx, "_copias_conferidas", None)
    if feitas is None:
        feitas = set()
        setattr(ctx, "_copias_conferidas", feitas)
    return feitas


def _rotulo_execucao(c):
    ident = c.get("identificador") or "?"
    return f"execução {c.get('execucao') or c.get('id') or '?'} ({ident})"


def _anota(ctx, rotulo, estado, motivo, doc, tipo, biblioteca, colecao, versao=None,
           quando=None):
    doc = doc or {}
    if versao is None:
        versao = doc.get("versao_verificada")
        if versao is None:
            versao = doc.get("versao_biblioteca")
    item = {"rotulo": rotulo, "estado": estado, "motivo": motivo or "", "tipo": tipo,
            "biblioteca": biblioteca, "colecao": colecao, "versao": versao,
            "lida_em": doc.get("lida_em") or "",
            "verificada_em": quando or doc.get("verificada_em") or doc.get("lida_em") or ""}
    _status(ctx).append(item)
    return item


def bibliotecas_conferidas(ctx):
    """{biblioteca: {versao, conferida_em}} da cópia de versão mais alta conferida.

    Alimenta o relatório de indicadores: cada biblioteca lida é nomeada com a versão
    conferida e a hora da conferência (D7)."""
    res = {}
    for item in _status(ctx):
        bib = item.get("biblioteca")
        if not bib:
            continue
        atual = res.get(bib)
        if atual is None or (item.get("versao") or 0) >= (atual.get("versao") or 0):
            res[bib] = {"versao": item.get("versao"),
                        "conferida_em": item.get("verificada_em") or ""}
    return res


def _linha(item):
    if item.get("motivo"):
        return f"  {item['rotulo']}: {item['estado']}: {item['motivo']}"
    return f"  {item['rotulo']}: {item['estado']}"


def relata_status(ctx, saida=print):
    """Imprime uma vez, por cópia, se ela foi reaproveitada ou baixada e por quê."""
    for item in _status(ctx):
        if item.get("impresso"):
            continue
        item["impresso"] = True
        saida(_linha(item))


def _motivo_estrutural(copia, doc, motivo, biblioteca, colecao, cliente):
    """O motivo de baixar que não depende de consultar as versões; None se a cópia pode ser
    conferida pelo nível 1."""
    caminho = pathlib.Path(copia)
    if not caminho.exists():
        return "cópia ausente"
    if doc is None:
        return motivo or "marcador ausente"
    if str(doc.get("biblioteca")) != str(biblioteca):
        return f"biblioteca marcada {doc.get('biblioteca')} difere da atual"
    if str(doc.get("colecao")) != str(colecao):
        return f"coleção marcada {doc.get('colecao')} difere da atual"
    if str(doc.get("via")) != str(cliente.via):
        return f"lida pela via {doc.get('via')}"
    try:
        int(doc.get("versao_biblioteca"))
    except (TypeError, ValueError):
        return "marcador sem versão da biblioteca"
    return None


def _desde(doc):
    valor = doc.get("versao_verificada") or doc.get("versao_biblioteca")
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


def _marcado(doc, chaves):
    itens = doc.get("itens") or {}
    return {k: int(itens[k]) for k in chaves if k in itens}


def _atualiza_verificacao(doc, versao, agora):
    doc["versao_verificada"] = int(versao)
    doc["verificada_em"] = agora
    return doc


def _movidas(c):
    return [str(d["item"]) for d in c.get("duplicatas") or []
            if isinstance(d, dict) and d.get("item")]


def baixa_execucao(b, c, cliente):
    """Baixa a cópia de uma execução, confere `registros_lidos` e grava a cópia e o marcador.

    A coleção é lida em RIS; os itens que a deduplicação moveu entram pelo RIS do item. O
    mapa de versões é lido antes do download, para que uma mudança durante a leitura deixe o
    marcador para trás e a conferência seguinte baixe de novo. Nada se grava se a conta não
    fecha ou se um item movido não existe mais."""
    ident = c.get("identificador")
    if not ident:
        raise DadosInvalidos(f"execução {c.get('id') or '?'} sem identificador")
    colecao = str(c.get("colecao_zotero") or "")
    if not colecao:
        raise DadosInvalidos(f"execução {c.get('id') or '?'} sem coleção no Zotero")
    biblioteca = b.config.biblioteca("zotero.search_library")
    movidas = _movidas(c)
    mapa, versao = Z.versoes_da_colecao(cliente, biblioteca, colecao)
    mapa_movidas = Z.versoes_dos_itens(cliente, biblioteca, movidas) if movidas else {}
    for chave in movidas:
        if chave not in mapa_movidas:
            raise DadosInvalidos(
                f"item {chave}, registrado em `duplicatas`, não existe mais na biblioteca "
                f"(via {cliente.via}); a cópia anterior não foi alterada")
    with tempfile.TemporaryDirectory() as tmp:
        provisorio = pathlib.Path(tmp) / "execucao.ris"
        Z.obtem_exportacao(cliente, biblioteca, colecao, provisorio)
        partes = [provisorio.read_text(encoding="utf-8")]
    for chave in movidas:
        partes.append(Z.ris_do_item(cliente, biblioteca, chave).strip("\n"))
    texto = "\n\n".join(p for p in partes if p.strip()) + "\n"
    n = Z._registros_ris(texto)
    esperado = int(c.get("registros_lidos", -1))
    if n != esperado:
        raise DadosInvalidos(
            f"execução {c.get('id') or ident}: a cópia baixada tem {n} registros e o registro "
            f"diz {esperado}; nada foi gravado")
    lida = _agora()
    Z.grava_texto(c["exportacao"], texto, cliente.chave)
    doc = {
        "biblioteca": biblioteca, "colecao": colecao, "via": cliente.via,
        "versao_biblioteca": versao,
        "itens": {**mapa, **mapa_movidas},
        "colecao_chaves": sorted(mapa),
        "lida_em": lida,
        "versao_verificada": versao, "verificada_em": lida,
    }
    M.grava(c["exportacao"], doc)
    return n, doc


def _copia_igual(cliente, biblioteca, c, doc, mapa):
    """A cópia marcada corresponde à coleção viva e aos itens movidos?"""
    chaves = [str(k) for k in doc.get("colecao_chaves") or []]
    if set(chaves) != set(mapa):
        return False
    if _marcado(doc, chaves) != mapa:
        return False
    movidas = _movidas(c)
    marcadas = {k: int(v) for k, v in (doc.get("itens") or {}).items()
                if k not in set(chaves)}
    if set(marcadas) != set(movidas):
        return False
    if movidas:
        atuais = Z.versoes_dos_itens(cliente, biblioteca, movidas)
        if set(atuais) != set(movidas):
            return False
        if {k: int(atuais[k]) for k in movidas} != marcadas:
            return False
    return True


def confere_execucoes(b, consultas, force=False, cliente=None):
    """Confere (e, se preciso, baixa) cada cópia de execução; só as consultas recebidas.

    As cópias de uma mesma biblioteca que precisam de conferência vão juntas no nível 1; se
    ele responde 304, todas se reaproveitam. Se a biblioteca mudou, cada coleção é comparada
    pelo mapa de versões. Cópia de execução sem coleção no Zotero não é conferida: é lida do
    arquivo registrado, como antes."""
    ctx = b.ctx
    feitas = _conferidas(ctx)
    grupos, baixar = {}, []
    for c in consultas:
        if _vazia(c) or not c.get("colecao_zotero"):
            continue
        caminho = str(c["exportacao"])
        if caminho in feitas:
            continue
        if force:
            baixar.append((c, "forçada (--force)"))
            continue
        if cliente is None:
            cliente = Z.cliente(ctx)
        biblioteca = b.config.biblioteca("zotero.search_library")
        colecao = str(c["colecao_zotero"])
        doc, motivo = M.le(c["exportacao"])
        razao = _motivo_estrutural(c["exportacao"], doc, motivo, biblioteca, colecao,
                                   cliente)
        if razao:
            baixar.append((c, razao))
        else:
            grupos.setdefault(str(doc["biblioteca"]), []).append((c, doc))

    if cliente is None and (grupos or baixar):
        cliente = Z.cliente(ctx)
    for biblioteca, itens in grupos.items():
        desde = min((_desde(doc) for _, doc in itens if _desde(doc) is not None),
                    default=None)
        status, versao = Z.versao_biblioteca(cliente, biblioteca, desde)
        agora = _agora()
        if status == 304:
            for c, doc in itens:
                rotulo = _rotulo_execucao(c)
                _anota(ctx, rotulo, "atualizada", "", doc, "execucao", biblioteca,
                       str(c["colecao_zotero"]), versao=_desde(doc), quando=agora)
                feitas.add(str(c["exportacao"]))
            continue
        for c, doc in itens:
            colecao = str(c["colecao_zotero"])
            mapa, _ = Z.versoes_da_colecao(cliente, biblioteca, colecao)
            if _copia_igual(cliente, biblioteca, c, doc, mapa):
                _atualiza_verificacao(doc, versao, agora)
                M.grava(c["exportacao"], doc)
                _anota(ctx, _rotulo_execucao(c), "atualizada", "", doc, "execucao",
                       biblioteca, colecao, versao=versao, quando=agora)
                feitas.add(str(c["exportacao"]))
            else:
                baixar.append((c, "a coleção mudou desde a cópia"))

    for c, razao in baixar:
        colecao = str(c["colecao_zotero"])
        biblioteca = b.config.biblioteca("zotero.search_library")
        _, doc = baixa_execucao(b, c, cliente)
        _anota(ctx, _rotulo_execucao(c), "baixada", razao, doc, "execucao", biblioteca,
               colecao)
        feitas.add(str(c["exportacao"]))


def confere_sementes(ctx, force=False):
    """Confere (e, se preciso, baixa) a cópia da coleção de sementes.

    Cópia em memória fornecida pelo contexto (autoteste e leituras já preparadas) não é
    conferida: ela foi entregue de propósito. Na execução normal, o contexto ainda não leu a
    cópia quando esta função roda."""
    if getattr(ctx, "_zotero", None) is not None:
        return
    destino = ctx.config.caminho("temporarios.zotero")
    feitas = _conferidas(ctx)
    chave = ("sementes", str(destino))
    if chave in feitas:
        return
    biblioteca = ctx.config.biblioteca()
    colecao = ctx.config.valor("zotero.seeds_collection")
    cliente = Z.cliente(ctx)
    doc, motivo = M.le(destino)
    razao = "forçada (--force)" if force else _motivo_estrutural(
        destino, doc, motivo, biblioteca, colecao, cliente)
    if razao is None:
        status, versao = Z.versao_biblioteca(cliente, biblioteca, _desde(doc))
        agora = _agora()
        if status == 304:
            _anota(ctx, f"cópia das sementes ({colecao})", "atualizada", "", doc,
                   "sementes", biblioteca, colecao, versao=_desde(doc), quando=agora)
            feitas.add(chave)
            return
        mapa, _ = Z.versoes_da_colecao(cliente, biblioteca, colecao)
        chaves = [str(k) for k in doc.get("colecao_chaves") or []]
        if set(chaves) == set(mapa) and _marcado(doc, chaves) == mapa:
            _atualiza_verificacao(doc, versao, agora)
            M.grava(destino, doc)
            _anota(ctx, f"cópia das sementes ({colecao})", "atualizada", "", doc,
                   "sementes", biblioteca, colecao, versao=versao, quando=agora)
            feitas.add(chave)
            return
        razao = "a coleção mudou desde a cópia"
    Z.copia(ctx, cliente)
    doc, motivo = M.le(destino)
    _anota(ctx, f"cópia das sementes ({colecao})", "baixada", razao, doc, "sementes",
           biblioteca, colecao)
    feitas.add(chave)
