"""Operações na biblioteca do Zotero, pelo cliente: coleções, itens, versões, RIS, mover,
apagar, lixeira, procura por DOI e criação de item.
"""

import datetime
import json
import urllib.parse
import uuid

from ...dominio.comum import normaliza
from ...erros import DadosInvalidos, FonteExterna
from .cliente import POR_PAGINA, Conflito, sem_espera
from .item import doi_do_item, rotulo_do_item


def le_colecao(cliente, biblioteca, colecao):
    """A coleção lida pela via do cliente: {biblioteca, colecao, versao, via, lida_em,
    itens}, com os itens de topo como a API os devolve (formato json)."""
    itens, inicio, total, versao = [], 0, None, None
    while total is None or inicio < total:
        caminho = (f"{biblioteca}/collections/{colecao}/items/top?"
                   + urllib.parse.urlencode({"format": "json", "limit": POR_PAGINA,
                                             "start": inicio}))
        status, h, texto = cliente.pedido("GET", caminho)
        rotulo = cliente.rotulo("GET", caminho)
        if status != 200:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        sem_espera(h, rotulo)
        try:
            pagina = json.loads(texto)
            total = int(h.get("total-results", len(pagina)))
            versao = int(h["last-modified-version"])
        except (json.JSONDecodeError, KeyError, ValueError):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
        if not isinstance(pagina, list):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}")
        itens += pagina
        if not pagina:
            break
        inicio += len(pagina)
    lida = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    return {"biblioteca": biblioteca, "colecao": colecao, "versao": versao,
            "via": cliente.via, "lida_em": lida, "itens": itens}


def chave_e_versao(item):
    dado = item.get("data") or {}
    chave = item.get("key") or dado.get("key")
    versao = item.get("version", dado.get("version"))
    if not chave or versao is None:
        raise FonteExterna("item sem chave ou versão na resposta do Zotero")
    return str(chave), int(versao)


def chaves_por_etiqueta(cliente, biblioteca, etiqueta):
    """As chaves dos itens de topo da biblioteca com a etiqueta, pela via do cliente.

    O filtro é o `tag` da API (`/items/top?tag=`), paginado como `le_colecao`: uma
    requisição por vez, sem nova tentativa, com as regras de acesso do cliente. `/items/top`
    deixa de fora os anexos e, por padrão, os itens na lixeira."""
    chaves, inicio, total = [], 0, None
    while total is None or inicio < total:
        caminho = (f"{biblioteca}/items/top?"
                   + urllib.parse.urlencode({"format": "json", "tag": etiqueta,
                                             "limit": POR_PAGINA, "start": inicio}))
        status, h, texto = cliente.pedido("GET", caminho)
        rotulo = cliente.rotulo("GET", caminho)
        if status != 200:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        sem_espera(h, rotulo)
        try:
            pagina = json.loads(texto)
            total = int(h.get("total-results", len(pagina)))
        except (json.JSONDecodeError, TypeError, ValueError):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
        if not isinstance(pagina, list):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
        chaves += [chave_e_versao(item)[0] for item in pagina]
        if not pagina:
            break
        inicio += len(pagina)
    return chaves


def versao_biblioteca(cliente, biblioteca, desde=None):
    """(304, None) quando nada mudou desde `desde`; (200, versão) com a versão corrente.

    É o nível 1 da conferência: um pedido condicional por biblioteca. `desde` ausente ou
    zero faz o pedido sem o cabeçalho."""
    caminho = f"{biblioteca}/items?" + urllib.parse.urlencode({"limit": 1})
    cabecalhos = ({"If-Modified-Since-Version": str(int(desde))}
                  if desde not in (None, "", 0, "0") else {})
    status, h, _ = cliente.pedido("GET", caminho, cabecalhos=cabecalhos, aceitar=(304,))
    rotulo = cliente.rotulo("GET", caminho)
    if status == 304:
        return 304, None
    if status != 200:
        raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
    sem_espera(h, rotulo)
    try:
        return 200, int(h["last-modified-version"])
    except (KeyError, ValueError):
        raise FonteExterna(f"resposta sem `Last-Modified-Version` em {rotulo}") from None


def versoes_da_colecao(cliente, biblioteca, colecao):
    """({chave: versão} dos itens de topo da coleção, versão da biblioteca na leitura).

    É o nível 2 da conferência: o mapa diz se entrou, saiu ou mudou item da coleção."""
    itens, inicio, total, versao = {}, 0, None, None
    while total is None or inicio < total:
        caminho = (f"{biblioteca}/collections/{colecao}/items/top?"
                   + urllib.parse.urlencode({"format": "versions", "limit": POR_PAGINA,
                                             "start": inicio}))
        status, h, texto = cliente.pedido("GET", caminho)
        rotulo = cliente.rotulo("GET", caminho)
        if status != 200:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        sem_espera(h, rotulo)
        try:
            pagina = json.loads(texto)
            total = int(h.get("total-results", len(pagina)))
            versao = int(h["last-modified-version"])
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
        if not isinstance(pagina, dict):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}")
        itens.update({str(k): int(v) for k, v in pagina.items()})
        if not pagina:
            break
        inicio += len(pagina)
    return itens, versao


def versoes_dos_itens(cliente, biblioteca, chaves):
    """{chave: versão} das chaves pedidas, em lotes de 50. Chave ausente do mapa foi
    apagada da biblioteca (ou está na lixeira)."""
    mapa = {}
    chaves = [str(c) for c in chaves if c]
    for i in range(0, len(chaves), 50):
        lote = chaves[i:i + 50]
        caminho = (f"{biblioteca}/items?"
                   + urllib.parse.urlencode({"itemKey": ",".join(lote),
                                             "format": "versions"}))
        status, h, texto = cliente.pedido("GET", caminho)
        rotulo = cliente.rotulo("GET", caminho)
        if status != 200:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        sem_espera(h, rotulo)
        try:
            pagina = json.loads(texto)
        except json.JSONDecodeError:
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
        if not isinstance(pagina, dict):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}")
        mapa.update({str(k): int(v) for k, v in pagina.items()})
    return mapa


def le_item(cliente, biblioteca, item):
    """Um item lido pela via do cliente, no formato json (com `key`, `version` e `data`).
    Item ausente ou na lixeira é DADOS, sem nada gravar."""
    caminho = (f"{biblioteca}/items/{item}?"
               + urllib.parse.urlencode({"format": "json"}))
    status, h, texto = cliente.pedido("GET", caminho)
    rotulo = cliente.rotulo("GET", caminho)
    if status == 404:
        raise DadosInvalidos(f"item {item} não existe na biblioteca {biblioteca} "
                             f"({rotulo}); nada foi lido")
    if status != 200:
        raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
    sem_espera(h, rotulo)
    try:
        dado = json.loads(texto)
    except json.JSONDecodeError:
        raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
    if not isinstance(dado, dict) or not (dado.get("key") or (dado.get("data") or {}).get("key")):
        raise FonteExterna(f"resposta fora do formato esperado em {rotulo}")
    return dado


def ris_do_item(cliente, biblioteca, item):
    """O RIS de um item, pela via do cliente. Item ausente é DADOS, sem apagar a cópia."""
    caminho = f"{biblioteca}/items/{item}?format=ris"
    status, h, texto = cliente.pedido("GET", caminho)
    rotulo = cliente.rotulo("GET", caminho)
    if status == 404:
        raise DadosInvalidos(f"item {item}, registrado em `duplicatas`, não existe mais na "
                             f"biblioteca ({rotulo}); a cópia não foi alterada")
    if status != 200:
        raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
    sem_espera(h, rotulo)
    return texto


def subcolecoes(cliente, biblioteca, mae):
    """[(chave, nome)] das coleções-filhas de `mae` (None: as da raiz da biblioteca), lidas
    pela via do cliente, paginadas."""
    filhas, inicio, total = [], 0, None
    lista = f"{biblioteca}/collections/top" if mae is None \
        else f"{biblioteca}/collections/{mae}/collections"
    while total is None or inicio < total:
        caminho = (f"{lista}?"
                   + urllib.parse.urlencode({"format": "json", "limit": POR_PAGINA,
                                             "start": inicio}))
        status, h, texto = cliente.pedido("GET", caminho)
        rotulo = cliente.rotulo("GET", caminho)
        if status != 200:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        sem_espera(h, rotulo)
        try:
            pagina = json.loads(texto)
            total = int(h.get("total-results", len(pagina)))
            filhas += [(c["key"], (c.get("data") or {})["name"]) for c in pagina]
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
        if not pagina:
            break
        inicio += len(pagina)
    return filhas


def localiza(filhas, nome, identificador=None):
    """A chave da única filha com o nome ou, com `identificador`, da única cujo nome começa
    por ele (coleção de execução). Nenhuma é None; duas ou mais é DADOS, nomeando as chaves,
    sem escolher uma."""
    if identificador:
        achadas = [(k, n) for k, n in filhas
                   if n == identificador or n.startswith(f"{identificador} ")]
        alvo = f"com o identificador {identificador!r} no início do nome"
    else:
        achadas = [(k, n) for k, n in filhas if n == nome]
        alvo = f"nomeadas {nome!r}"
    if len(achadas) > 1:
        raise DadosInvalidos(f"{len(achadas)} coleções-filhas {alvo}: "
                             + ", ".join(f"{k} ({n!r})" for k, n in achadas)
                             + " — o Zotero tem de ter uma só; nenhuma foi escolhida")
    return achadas[0][0] if achadas else None


def subcolecao(cliente, biblioteca, mae, nome, identificador=None):
    """A chave da filha, para quem só lê: ausente é DADOS, e nada se cria."""
    chave = localiza(subcolecoes(cliente, biblioteca, mae), nome, identificador)
    if chave is None:
        onde = "na raiz" if mae is None else f"dentro da coleção {mae}"
        raise DadosInvalidos(f"coleção {nome!r} ausente {onde} de {biblioteca}; nada foi "
                             f"criado: só um subcomando que escreve no Zotero a cria")
    return chave


def garante(cliente, biblioteca, mae, nome, identificador=None):
    """A chave da filha, criando-a quando ausente. Só para subcomandos que escrevem."""
    chave = localiza(subcolecoes(cliente, biblioteca, mae), nome, identificador)
    if chave is not None:
        return chave
    caminho = f"{biblioteca}/collections"
    status, h, texto = cliente.pedido("POST", caminho, [
        {"name": nome, **({"parentCollection": mae} if mae is not None else {})}])
    rotulo = cliente.rotulo("POST", caminho)
    try:
        resposta = json.loads(texto)
        criada = resposta["successful"]["0"]["key"]
    except (json.JSONDecodeError, KeyError, TypeError):
        falha = ""
        try:
            falha = f": {json.loads(texto)['failed']['0'].get('message', '')}"
        except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
            pass
        raise cliente._recusa("POST", f"coleção {nome!r} não criada{falha}", rotulo) from None
    for cab in ("backoff", "retry-after"):
        if h.get(cab):
            raise FonteExterna(f"coleção {nome!r} criada ({criada}), e o Zotero pediu espera "
                               f"({cab}: {h[cab]} s) em {rotulo}: nenhum pedido depois dele")
    return criada


def confere_colecao(cliente, biblioteca, chave, raiz=False):
    """Confere que a coleção de `chave` existe em `biblioteca`, pela via do cliente. Ausente é
    DADOS, nomeando biblioteca e chave; com `raiz`, coleção dentro de outra também é DADOS. Só
    leitura: nada se cria."""
    caminho = f"{biblioteca}/collections/{chave}"
    status, h, texto = cliente.pedido("GET", caminho, aceitar=(404,))
    rotulo = cliente.rotulo("GET", caminho)
    if status == 404:
        raise DadosInvalidos(f"coleção {chave} ausente em {biblioteca} (via {cliente.via}): a "
                             f"chave de `[zotero]` não aponta uma coleção dessa biblioteca; "
                             f"nada foi criado")
    if status != 200:
        raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
    sem_espera(h, rotulo)
    try:
        doc = json.loads(texto)
        mae = (doc.get("data") or {}).get("parentCollection")
    except (json.JSONDecodeError, AttributeError):
        raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
    if raiz and mae:
        raise DadosInvalidos(f"coleção {chave} de {biblioteca} está dentro de {mae}: a coleção "
                             f"das buscas fica na raiz da biblioteca; nada foi criado")
    return doc


def colecao_das_buscas(ctx, cliente):
    """(biblioteca, chave) da coleção das buscas, pelo par `[zotero] search_library` e
    `[zotero] search_collection`, conferido na raiz da biblioteca. Só leitura: ausente é
    DADOS, e nada se cria."""
    biblioteca, chave = ctx.config.buscas()
    confere_colecao(cliente, biblioteca, chave, raiz=True)
    return biblioteca, chave


def _versao_do_documento(doc, rotulo):
    """A versão de um documento do Zotero, no topo ou em `data`; ausente é FONTE_EXTERNA."""
    versao = doc.get("version")
    if versao is None:
        versao = (doc.get("data") or {}).get("version")
    try:
        return int(versao)
    except (TypeError, ValueError):
        raise FonteExterna(f"versão ausente na resposta de {rotulo}") from None


def versao_da_colecao(cliente, biblioteca, chave):
    """A versão corrente da coleção, lida na hora da escrita."""
    caminho = f"{biblioteca}/collections/{chave}"
    doc = confere_colecao(cliente, biblioteca, chave)
    return _versao_do_documento(doc, cliente.rotulo("GET", caminho))


def mover_colecao(cliente, biblioteca, chave, mae, versao=None):
    """Move a coleção `chave` para a mãe `mae`, trocando só `parentCollection`.

    Um pedido único, com `If-Unmodified-Since-Version`; conflito, erro da fonte ou pedido de
    espera interrompem sem nova tentativa."""
    if versao is None:
        versao = versao_da_colecao(cliente, biblioteca, chave)
    caminho = f"{biblioteca}/collections/{chave}"
    try:
        status, h, _ = cliente.pedido(
            "PATCH", caminho, {"parentCollection": mae},
            {"If-Unmodified-Since-Version": str(versao)})
    except Conflito:
        raise FonteExterna(
            f"conflito de versão ao mover a coleção {chave} para {mae}: a coleção mudou no "
            f"Zotero depois da leitura; nada foi repetido") from None
    rotulo = cliente.rotulo("PATCH", caminho)
    if status != 204:
        raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
    sem_espera(h, rotulo)


def apagar_colecao(cliente, biblioteca, chave, versao=None):
    """Apaga a coleção `chave`, um pedido único com `If-Unmodified-Since-Version`.

    A coleção é apagada; os itens continuam na biblioteca, e a coleção some da pertença
    deles."""
    if versao is None:
        versao = versao_da_colecao(cliente, biblioteca, chave)
    caminho = f"{biblioteca}/collections/{chave}"
    try:
        status, h, _ = cliente.pedido(
            "DELETE", caminho, None,
            {"If-Unmodified-Since-Version": str(versao)})
    except Conflito:
        raise FonteExterna(
            f"conflito de versão ao apagar a coleção {chave}: a coleção mudou no Zotero "
            f"depois da leitura; nada foi repetido") from None
    rotulo = cliente.rotulo("DELETE", caminho)
    if status != 204:
        raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
    sem_espera(h, rotulo)


def apagar_itens(cliente, biblioteca, chaves, versao):
    """Apaga os itens em lotes de até 50, um pedido por lote, com a versão da biblioteca.

    `versao` é a versão conferida imediatamente antes do lote; mudança entre a conferência e
    o pedido chega como conflito (HTTP 412) e interrompe sem nova tentativa. Devolve os
    cabeçalhos do último lote."""
    chaves = [str(c) for c in chaves if c]
    h = {}
    for i in range(0, len(chaves), 50):
        lote = chaves[i:i + 50]
        caminho = (f"{biblioteca}/items?"
                   + urllib.parse.urlencode({"itemKey": ",".join(lote)}))
        try:
            status, h, _ = cliente.pedido(
                "DELETE", caminho, None,
                {"If-Unmodified-Since-Version": str(versao)})
        except Conflito:
            raise FonteExterna(
                f"conflito de versão ao apagar o lote de {len(lote)} item(ns) "
                f"(começa em {lote[0]}): a biblioteca mudou desde a conferência; nada foi "
                f"repetido") from None
        rotulo = cliente.rotulo("DELETE", caminho)
        if status != 204:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        sem_espera(h, rotulo)
    return h


def item_na_lixeira(cliente, biblioteca, chave):
    """(existe, na_lixeira) do item depois da exclusão: ausente é (False, False); encontrado
    com `deleted` é (True, True). Só leitura."""
    caminho = (f"{biblioteca}/items/{chave}?"
               + urllib.parse.urlencode({"format": "json", "includeTrashed": "1"}))
    status, h, texto = cliente.pedido("GET", caminho, aceitar=(404,))
    rotulo = cliente.rotulo("GET", caminho)
    if status == 404:
        return False, False
    if status != 200:
        raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
    sem_espera(h, rotulo)
    try:
        doc = json.loads(texto)
    except json.JSONDecodeError:
        raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
    return True, bool((doc.get("data") or {}).get("deleted"))


def procura_doi(cliente, biblioteca, doi):
    """Os itens de topo da biblioteca com o DOI, pela via do cliente: um pedido por página,
    com `q` e `qmode=everything`. Como `q` busca por trecho, só conta o item cujo DOI
    normalizado (campo DOI ou linha `DOI:` do extra) é o procurado."""
    alvo = normaliza(doi)
    achados, inicio, total = [], 0, None
    while total is None or inicio < total:
        caminho = (f"{biblioteca}/items/top?"
                   + urllib.parse.urlencode({"q": alvo, "qmode": "everything",
                                             "format": "json", "limit": POR_PAGINA,
                                             "start": inicio}))
        status, h, texto = cliente.pedido("GET", caminho)
        rotulo = cliente.rotulo("GET", caminho)
        if status != 200:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        sem_espera(h, rotulo)
        try:
            pagina = json.loads(texto)
            total = int(h.get("total-results", len(pagina)))
        except (json.JSONDecodeError, ValueError):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
        if not isinstance(pagina, list):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}")
        achados += [i for i in pagina if doi_do_item(i.get("data") or {}) == alvo]
        if not pagina:
            break
        inicio += len(pagina)
    return achados


def cria_item(cliente, biblioteca, dado, rotulo, feitas):
    """Cria um item por pedido (`POST`, com `Zotero-Write-Token`). Resposta com `failed`,
    sem `successful` ou com pedido de espera interrompe, nomeando os já gravados."""
    caminho = f"{biblioteca}/items"
    try:
        status, h, texto = cliente.pedido("POST", caminho, [dado],
                                          {"Zotero-Write-Token": uuid.uuid4().hex})
    except FonteExterna as e:
        interrompe(feitas, f"na criação do item de {rotulo}: {e}")
    try:
        resposta = json.loads(texto)
        falha = (resposta.get("failed") or {}).get("0")
        sucesso = (resposta.get("successful") or {}).get("0")
        chave = (sucesso or {}).get("key") or (resposta.get("success") or {}).get("0")
    except (json.JSONDecodeError, AttributeError):
        interrompe(feitas, f"resposta fora do formato esperado na criação do item de "
                            f"{rotulo}")
    if falha or not chave:
        motivo = (falha or {}).get("message", "") if isinstance(falha, dict) else falha
        interrompe(feitas, f"item de {rotulo} não criado"
                            + (f": {motivo}" if motivo else " (resposta sem `successful`)"))
    feitas.append({"campos": {"doi": normaliza(dado.get("DOI")), "chave_item": chave}})
    print(f"  criado: {rotulo} → item {chave}")
    if h.get("backoff") or h.get("retry-after"):
        interrompe(feitas, f"pedido de espera do Zotero depois da criação do item de {rotulo}")
    return chave


def interrompe(feitas, motivo):
    raise FonteExterna(f"gravação interrompida, sem nova tentativa — {motivo}. "
                       f"{len(feitas)} item(ns) gravado(s) antes da interrupção"
                       + (": " + ", ".join(rotulo_do_item(x["campos"]["doi"], x["campos"])
                                           for x in feitas) if feitas else ""))
