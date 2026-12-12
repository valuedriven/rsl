"""Cópias de execução conferidas com o Zotero: marcador, conferência em dois níveis e
download.

As cópias das execuções são conferidas antes da leitura. O instantâneo das sementes usa a
mesma conferência (`confere_copia`) no modo cache; fora dele, o padrão é a leitura viva, e o
instantâneo de `--copia` é lido como está.
O nível 1 é um pedido condicional por biblioteca (`If-Modified-Since-Version`); o nível 2 é
o mapa `{chave: versão}` da coleção, que diz se entrou, saiu ou mudou item. Uma mudança da
biblioteca só em outra coleção não baixa a cópia: o mapa da coleção confirma que ela está
igual, e o marcador passa a guardar essa verificação para o próximo caminho barato.

A conferência (`confere_copia`) não baixa nem repete pedido: devolve `atual`, `obsoleta`
(com o motivo) ou `não verificada` (o Zotero não respondeu). Baixar de novo só acontece
quando a cópia ou o marcador faltam, a via, a biblioteca ou a coleção diferem do marcado, a
coleção mudou ou `--force` foi pedido. O download de uma execução relê a coleção em RIS,
recompõe os itens que a deduplicação moveu, confere `registros_lidos` e só então grava a
cópia e, depois dela, o marcador.
"""

import datetime
import pathlib

from ..arquivos import temporaria
from ..integracoes.zotero import biblioteca as ZB, copia as ZP
from ..erros import DadosInvalidos, FonteExterna
from .registro import falta_exportacao, vazia


# Resultado da conferência de uma cópia, sem download: a cópia e o marcador estão iguais ao
# Zotero, divergem (com o motivo) ou não puderam ser conferidos (o Zotero não respondeu).
ATUAL, OBSOLETA, NAO_VERIFICADA = "atual", "obsoleta", "não verificada"


class Conferencia:
    """O que a conferência apurou sobre uma cópia, sem baixar nem repetir pedido.

    `estado` é `atual`, `obsoleta` (com `motivo`) ou `não verificada`; `versao` é a versão da
    biblioteca que confirma a cópia atual e `marcou` diz se a confirmação veio do nível 2 (o
    mapa da coleção), que regrava a verificação no marcador. O nível 1 (304) não regrava."""

    def __init__(self, estado, motivo="", versao=None, marcou=False):
        self.estado = estado
        self.motivo = motivo
        self.versao = versao
        self.marcou = marcou

    def __repr__(self):
        return (f"Conferencia({self.estado!r}, {self.motivo!r}, {self.versao!r}, "
                f"{self.marcou!r})")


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
    conferida e a hora da conferência."""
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
    sufixo = ""
    if item.get("estado") == NAO_VERIFICADA and item.get("verificada_em"):
        sufixo = f"; última verificação em {item['verificada_em']}"
    if item.get("motivo"):
        return f"  {item['rotulo']}: {item['estado']}: {item['motivo']}{sufixo}"
    return f"  {item['rotulo']}: {item['estado']}{sufixo}"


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
    mapa, versao = ZB.versoes_da_colecao(cliente, biblioteca, colecao)
    mapa_movidas = ZB.versoes_dos_itens(cliente, biblioteca, movidas) if movidas else {}
    for chave in movidas:
        if chave not in mapa_movidas:
            raise DadosInvalidos(
                f"item {chave}, registrado em `duplicatas`, não existe mais na biblioteca "
                f"(via {cliente.via}); a cópia anterior não foi alterada")
    with temporaria() as tmp:
        provisorio = pathlib.Path(tmp) / "execucao.ris"
        ZP.obtem_exportacao(cliente, biblioteca, colecao, provisorio)
        partes = [provisorio.read_text(encoding="utf-8")]
    for chave in movidas:
        partes.append(ZB.ris_do_item(cliente, biblioteca, chave).strip("\n"))
    texto = "\n\n".join(p for p in partes if p.strip()) + "\n"
    n = ZP._registros_ris(texto)
    esperado = int(c.get("registros_lidos", -1))
    if n != esperado:
        raise DadosInvalidos(
            f"execução {c.get('id') or ident}: a cópia baixada tem {n} registros e o registro "
            f"diz {esperado}; nada foi gravado")
    lida = _agora()
    ZP.grava_texto(c["exportacao"], texto, cliente.chave)
    doc = {
        "biblioteca": biblioteca, "colecao": colecao, "via": cliente.via,
        "versao_biblioteca": versao,
        "itens": {**mapa, **mapa_movidas},
        "colecao_chaves": sorted(mapa),
        "lida_em": lida,
        "versao_verificada": versao, "verificada_em": lida,
    }
    ZP.grava_marcador(c["exportacao"], doc)
    return n, doc


def _copia_igual(cliente, biblioteca, movidas, doc, mapa):
    """A cópia marcada corresponde à coleção viva e aos itens movidos?"""
    chaves = [str(k) for k in doc.get("colecao_chaves") or []]
    if set(chaves) != set(mapa):
        return False
    if _marcado(doc, chaves) != mapa:
        return False
    movidas = [str(k) for k in movidas]
    marcadas = {k: int(v) for k, v in (doc.get("itens") or {}).items()
                if k not in set(chaves)}
    if set(marcadas) != set(movidas):
        return False
    if movidas:
        atuais = ZB.versoes_dos_itens(cliente, biblioteca, movidas)
        if set(atuais) != set(movidas):
            return False
        if {k: int(atuais[k]) for k in movidas} != marcadas:
            return False
    return True


def confere_copia(arquivo, doc, cliente, biblioteca, colecao, movidas=(), motivo="",
                  force=False):
    """Compara uma cópia e o marcador com o Zotero, sem baixar e sem nova tentativa.

    `arquivo` é a cópia; `doc` e `motivo`, o marcador lido por `le_marcador`; `biblioteca` e
    `colecao`, o par esperado; `movidas`, as chaves que a deduplicação moveu (só nas cópias
    de execução). Devolve `Conferencia`: `atual`, com a versão que confirma a cópia (e
    `marcou` quando a confirmação veio do nível 2, que regrava a verificação no marcador);
    `obsoleta`, com o motivo de baixar; ou `não verificada`, quando o Zotero não respondeu.
    O nível 1 é o pedido condicional da biblioteca; o nível 2, o mapa de versões da coleção.
    Qualquer resposta fora do esperado do Zotero vira `não verificada`, e nada se repete."""
    if force:
        return Conferencia(OBSOLETA, "forçada (--force)")
    razao = _motivo_estrutural(arquivo, doc, motivo, biblioteca, colecao, cliente)
    if razao:
        return Conferencia(OBSOLETA, razao)
    try:
        status, versao = ZB.versao_biblioteca(cliente, biblioteca, _desde(doc))
        if status == 304:
            return Conferencia(ATUAL, versao=_desde(doc))
        mapa, _ = ZB.versoes_da_colecao(cliente, biblioteca, colecao)
        if _copia_igual(cliente, biblioteca, movidas, doc, mapa):
            return Conferencia(ATUAL, versao=versao, marcou=True)
        return Conferencia(OBSOLETA, "a coleção mudou desde a cópia")
    except FonteExterna as e:
        return Conferencia(NAO_VERIFICADA, str(e))


def confere_execucoes(b, consultas, force=False):
    """Confere (e, se preciso, baixa) cada cópia de execução; só as consultas recebidas.

    A conferência (`confere_copia`) não baixa: a cópia igual é reaproveitada, a divergente ou
    ausente é baixada de novo antes da leitura, e o download interrompido sai sem gravar
    cópia nem marcador. No modo cache (`[temporarios] usar_cache`), a cópia atual tem a nova
    verificação gravada no marcador; a cópia presente que o Zotero não respondeu é usada e
    marcada não verificada; e a ausente, sem resposta, sai com DADOS, nomeando `buscas obter`.
    Fora do modo cache, a falta de resposta do Zotero termina com FONTE_EXTERNA, como antes.
    Cópia de execução sem coleção no Zotero não é conferida: é lida do arquivo registrado."""
    from .. import cache                                                # noqa: PLC0415
    ctx = b.ctx
    usar_cache = cache.modo(b.config)
    feitas = _conferidas(ctx)
    cliente = None
    for c in consultas:
        if vazia(c) or not c.get("colecao_zotero"):
            continue
        arquivo = str(c["exportacao"])
        if arquivo in feitas:
            continue
        if cliente is None:
            cliente = ctx.integracoes.zotero()
        biblioteca = b.config.biblioteca("zotero.search_library")
        colecao = str(c["colecao_zotero"])
        doc, motivo = ZP.le_marcador(c["exportacao"])
        conf = confere_copia(c["exportacao"], doc, cliente, biblioteca, colecao,
                             movidas=_movidas(c), motivo=motivo, force=force)
        agora = _agora()
        if conf.estado == ATUAL:
            _reaproveita(b, c, doc, biblioteca, colecao, conf, agora, usar_cache)
            feitas.add(arquivo)
        elif conf.estado == OBSOLETA:
            _baixa(b, c, cliente, conf.motivo, usar_cache)
            feitas.add(arquivo)
        elif usar_cache:
            _usa_nao_verificada(b, c, doc, biblioteca, colecao, conf.motivo)
            feitas.add(arquivo)
        else:
            raise FonteExterna(conf.motivo)


def _reaproveita(b, c, doc, biblioteca, colecao, conf, agora, usar_cache):
    """Reaproveita a cópia conferida: no modo cache, grava a verificação no marcador; fora
    dele, só o nível 2 regrava (o nível 1 confirmou pela versão da biblioteca)."""
    if usar_cache:
        ZP.regrava_verificacao(c["exportacao"], verificada_em=agora, nao_verificada=False)
        doc = dict(doc or {}, verificada_em=agora, nao_verificada=False)
    elif conf.marcou:
        _atualiza_verificacao(doc, conf.versao, agora)
        ZP.grava_marcador(c["exportacao"], doc)
    _anota(b.ctx, _rotulo_execucao(c), "atualizada", "", doc, "execucao", biblioteca,
           colecao, versao=conf.versao, quando=agora)


def _baixa(b, c, cliente, razao, usar_cache):
    """Baixa a cópia divergente ou ausente; a falha sai sem calcular, sem tocar a cópia nem
    o marcador. No modo cache, a cópia ausente sem resposta do Zotero é DADOS, nomeando o
    comando que a obtém."""
    colecao = str(c["colecao_zotero"])
    biblioteca = b.config.biblioteca("zotero.search_library")
    try:
        _, doc = baixa_execucao(b, c, cliente)
    except FonteExterna:
        if usar_cache and not pathlib.Path(c["exportacao"]).exists():
            raise DadosInvalidos(falta_exportacao(c["exportacao"], c.get("execucao"))) \
                from None
        raise
    _anota(b.ctx, _rotulo_execucao(c), "baixada", razao, doc, "execucao", biblioteca,
           colecao)
    return doc


def _usa_nao_verificada(b, c, doc, biblioteca, colecao, motivo):
    """Usa a cópia presente sem resposta do Zotero: grava a marca no marcador e relata não
    verificada, com a data da última verificação que o marcador traz."""
    ZP.regrava_verificacao(c["exportacao"], nao_verificada=True)
    _anota(b.ctx, _rotulo_execucao(c), NAO_VERIFICADA, motivo, doc, "execucao", biblioteca,
           colecao)
