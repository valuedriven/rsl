"""Cópias locais do Zotero: a coleção de sementes, a exportação RIS de cada execução e o
marcador de atualização que acompanha cada cópia.

Junto de cada cópia fica `<nome sem a extensão>.versao.json`. Ele guarda a biblioteca, a
coleção, a via, a versão da biblioteca na leitura, a versão de cada item lido (com as chaves da
coleção separadas das chaves que a deduplicação moveu) e a data e hora da leitura. A
conferência usa esses dados para decidir se a cópia pode ser reaproveitada; o marcador é
gravado depois da cópia, para que uma interrupção nunca deixe marcador novo sobre cópia velha.
"""

import json
import pathlib
import urllib.parse

from ...arquivos import grava
from ...config import relativo
from ...erros import DadosInvalidos, FonteExterna
from .biblioteca import chave_e_versao, confere_colecao, le_colecao
from .cliente import POR_PAGINA, acesso, configurado, sem_espera
from .item import campos, rotulo_do_item


SUFIXO_MARCADOR = ".versao.json"
CAMPOS_MARCADOR = ("biblioteca", "colecao", "via", "versao_biblioteca", "lida_em", "itens",
                   "colecao_chaves")
# Campos opcionais do marcador: a data da última conferência que reaproveitou a cópia e a
# marca de que a última leitura foi feita sem resposta do Zotero. Marcador antigo sem eles
# continua válido; só estes dois se regravam na conferência, fora a cópia e o marcador
# inteiros que o download grava.
CAMPOS_VERIFICACAO = ("verificada_em", "nao_verificada")


def caminho_do_marcador(arquivo):
    """O marcador que acompanha a cópia: mesma pasta, nome sem a extensão e `SUFIXO_MARCADOR`."""
    caminho = pathlib.Path(arquivo)
    raiz = caminho.name[:-len(caminho.suffix)] if caminho.suffix else caminho.name
    return caminho.with_name(raiz + SUFIXO_MARCADOR)


def le_marcador(arquivo):
    """(documento, motivo): `(None, "marcador ausente")` sem arquivo, `(None, motivo)` se
    ilegível ou fora da forma, `(doc, "")` quando utilizável."""
    caminho_marcador = caminho_do_marcador(arquivo)
    if not caminho_marcador.exists():
        return None, "marcador ausente"
    try:
        doc = json.loads(caminho_marcador.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None, "marcador ilegível"
    if not isinstance(doc, dict):
        return None, "marcador fora da forma"
    faltam = [c for c in CAMPOS_MARCADOR if c not in doc]
    if faltam or not isinstance(doc.get("itens"), dict) \
            or not isinstance(doc.get("colecao_chaves"), list):
        return None, "marcador fora da forma"
    # Os campos de verificação são opcionais; presentes, têm de vir na forma certa (a data
    # em texto e a marca em booleano), ou o marcador não é utilizável.
    if ("verificada_em" in doc and not isinstance(doc["verificada_em"], str)) \
            or ("nao_verificada" in doc and not isinstance(doc["nao_verificada"], bool)):
        return None, "marcador fora da forma"
    return doc, ""


def grava_marcador(arquivo, doc):
    """Grava o marcador de forma atômica, depois da cópia já gravada."""
    destino = caminho_do_marcador(arquivo)
    grava(destino, json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    return destino


# O comando que (re)grava a cópia: as mensagens de cópia ausente ou defasada o indicam.
CMD_COPIAR = "python3 -m rsl sementes sincronizar --gravar"


def regrava_verificacao(arquivo, **campos):
    """Regrava no marcador só os campos de verificação (`CAMPOS_VERIFICACAO`), preservando
    os demais (biblioteca, coleção, versões, `lida_em`). É o registro da conferência que
    reaproveitou a cópia: um marcador antigo, sem eles, continua utilizável. Chave fora
    deles é erro de programação; marcador ausente ou fora da forma é DADOS, e nada se grava."""
    fora = sorted(set(campos) - set(CAMPOS_VERIFICACAO))
    if fora:
        raise ValueError(f"campo de marcador que não é de verificação: {fora}")
    doc, motivo = le_marcador(arquivo)
    if doc is None:
        raise DadosInvalidos(f"marcador de {relativo(arquivo)} {motivo}; regravá-lo com "
                             f" {CMD_COPIAR}")
    doc.update(campos)
    grava_marcador(arquivo, doc)
    return doc


# Campos comparados entre duas cópias, na ordem do relato.
COMPARADOS = ("autores", "ano", "titulo", "veiculo", "volume", "numero", "paginas", "resumo",
              "palavras_chave")


def marcador_de_doc(doc):
    """O marcador de uma cópia lida por `le_colecao`, com a versão de cada item."""
    itens = dict(chave_e_versao(item) for item in doc.get("itens") or [])
    return {
        "biblioteca": doc["biblioteca"],
        "colecao": doc["colecao"],
        "via": via_da_copia(doc),
        "versao_biblioteca": int(doc["versao"]),
        "itens": itens,
        "colecao_chaves": sorted(itens),
        "lida_em": doc["lida_em"],
        # Última verificação que reaproveitou a cópia: permite o caminho barato (304) mesmo
        # depois de uma mudança da biblioteca fora desta coleção.
        "versao_verificada": int(doc["versao"]),
        "verificada_em": doc["lida_em"],
    }


def le_copia(caminho):
    """A cópia gravada; ausente ou ilegível é DADOS, com a indicação de
    `sementes sincronizar --gravar`."""
    caminho = pathlib.Path(caminho)
    if not caminho.exists():
        raise DadosInvalidos(f"cópia da coleção do Zotero {relativo(caminho)} ausente — "
                             f"gravá-la com  {CMD_COPIAR}")
    try:
        doc = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        raise DadosInvalidos(f"cópia da coleção do Zotero {relativo(caminho)} ilegível "
                             f"({e}) — regravá-la com  {CMD_COPIAR}") from None
    faltam = [c for c in ("biblioteca", "colecao", "versao", "lida_em", "itens")
              if c not in doc] if isinstance(doc, dict) else ["(não é objeto JSON)"]
    if faltam or not isinstance(doc.get("itens"), list):
        raise DadosInvalidos(f"cópia da coleção do Zotero {relativo(caminho)} fora da forma "
                             f"(falta {', '.join(faltam) or 'a lista de itens'}) — regravá-la "
                             f"com  {CMD_COPIAR}")
    return doc


def diferencas(anterior, nova):
    """Linhas do relato: itens acrescentados, retirados e campos alterados, por DOI."""
    def indice(doc):
        saida = {}
        for item in (doc or {}).get("itens") or []:
            c = campos(item)
            saida[c["doi"] or f"chave:{c['chave_item']}"] = c
        return saida
    antes, depois = indice(anterior), indice(nova)
    linhas = []
    for k in depois:
        if k not in antes:
            linhas.append(f"  + acrescentado: {rotulo_do_item(depois[k]['doi'], depois[k])} — "
                          f"{depois[k]['titulo'][:70]}")
    for k in antes:
        if k not in depois:
            linhas.append(f"  - retirado: {rotulo_do_item(antes[k]['doi'], antes[k])} — "
                          f"{antes[k]['titulo'][:70]}")
    for k in depois:
        if k in antes:
            for campo in COMPARADOS:
                a, b = antes[k][campo], depois[k][campo]
                if a != b:
                    linhas.append(f"  ~ alterado: {rotulo_do_item(depois[k]['doi'], depois[k])} "
                                  f"{campo}: {_curto(a)!r} → {_curto(b)!r}")
    return linhas


def _curto(valor, n=90):
    texto = "; ".join(valor) if isinstance(valor, list) else str(valor if valor is not None
                                                                  else "")
    return texto if len(texto) <= n else texto[:n - 1] + "…"


def _registros_ris(texto):
    return sum(1 for l in texto.splitlines() if l.startswith("ER  -"))


def grava_texto(destino, texto, chave=None):
    """Grava num temporário do mesmo diretório e só então substitui o anterior: interrupção
    no meio deixa o anterior intacto e nenhum arquivo parcial com o nome final. Se o texto
    contiver a chave da API, nada se grava (garantia, não conferência posterior)."""
    if chave and chave in texto:
        raise FonteExterna("o conteúdo a gravar contém a chave da API; nada foi gravado")
    grava(destino, texto)


def grava_json(destino, doc, chave=None):
    """O documento em JSON, gravado por `grava_texto`."""
    grava_texto(destino, json.dumps(doc, ensure_ascii=False, indent=1) + "\n", chave)


def obtem_exportacao(cliente, biblioteca, colecao, destino):
    """A exportação de uma coleção de execução, em RIS, pela via do cliente, paginada
    (`limit`, `start`, `Total-Results`), gravada em `destino` só depois de lida por inteiro.
    Devolve o número de registros. Página fora do esperado, pedido de espera ou erro param
    sem novo pedido, e o arquivo anterior fica intacto."""
    paginas, inicio, total = [], 0, None
    while total is None or inicio < total:
        caminho = (f"{biblioteca}/collections/{colecao}/items/top?"
                   + urllib.parse.urlencode({"format": "ris", "limit": POR_PAGINA,
                                             "start": inicio}))
        status, h, texto = cliente.pedido("GET", caminho)
        rotulo = cliente.rotulo("GET", caminho)
        if status != 200:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        sem_espera(h, rotulo)
        try:
            total = int(h["total-results"])
        except (KeyError, ValueError):
            raise FonteExterna(f"resposta sem `Total-Results` em {rotulo}; nada foi "
                               f"gravado") from None
        n = _registros_ris(texto)
        if n == 0 and inicio < total:
            raise FonteExterna(f"página vazia em {rotulo} com {inicio} de {total} registros "
                               f"lidos; nada foi gravado")
        paginas.append(texto.strip("\n"))
        inicio += n
    if inicio != total:
        raise FonteExterna(f"{inicio} registros lidos de {total} anunciados em "
                           f"{biblioteca}/collections/{colecao}; nada foi gravado")
    if total == 0:
        # A via local responde 200, sem itens, também à coleção que não existe mais; e
        # execução sem registros não tem exportação. Nada se grava.
        raise DadosInvalidos(f"coleção {colecao} de {biblioteca} sem itens (vazia ou "
                             f"inexistente, via {cliente.via}); nada foi gravado")
    grava_texto(destino, "\n\n".join(paginas) + "\n", cliente.chave)
    return inicio


def via_da_copia(doc):
    """A via que leu a cópia; a cópia gravada antes do registro da via é da via web, a única
    que havia."""
    return doc.get("via") or "web"


def origem_das_sementes(z):
    """A origem das sementes de `d["zotero"]`, para os relatórios: a coleção viva, com via,
    coleção, versão e data e hora, ou o instantâneo, com via e data e hora."""
    if z.get("modo_cache"):
        estado = z.get("cache_estado") or "sem conferência"
        return (f"instantâneo de {z['colecao']} em {z['biblioteca']}, lido em {z['lida_em']} "
                f"(via {z['via']}); {estado}")
    if z.get("instantaneo"):
        return (f"instantâneo de {z['colecao']} em {z['biblioteca']}, lido em {z['lida_em']} "
                f"(via {z['via']}); sem conferência")
    return (f"coleção viva {z['colecao']} de {z['biblioteca']}, versão {z['versao']}, lida em "
            f"{z['lida_em']} (via {z['via']})")


def copia(ctx, cliente):
    """Lê a coleção, relata a diferença para a cópia anterior e grava a nova cópia."""
    from ... import cache                                      # noqa: PLC0415
    biblioteca, colecao = configurado(ctx)
    # A conferência precede a leitura: na via local, chave morta responde 200 sem itens, e a
    # cópia seria gravada vazia. `completa` não a repete: ele planeja sobre a cópia e não abre
    # a coleção, então não precisa de pedido ao Zotero.
    confere_colecao(cliente, biblioteca, colecao)
    destino = cache.caminho_das_sementes(ctx.config)
    anterior = le_copia(destino) if destino.exists() else None
    nova = le_colecao(cliente, biblioteca, colecao)
    linhas = diferencas(anterior, nova)
    print(f"Coleção {colecao} de {biblioteca}: {len(nova['itens'])} itens, versão "
          f"{nova['versao']} da biblioteca, lida em {nova['lida_em']} ({acesso(cliente)})")
    if anterior is None:
        print("Sem cópia anterior: todos os itens entram como acrescentados.")
    else:
        print(f"Diferença para a cópia anterior (versão {anterior['versao']}, lida em "
              f"{anterior['lida_em']}"
              + (f", via {anterior['via']}" if anterior.get("via") else "")
              + f"): {len(linhas) or 'nenhuma'}")
        if via_da_copia(anterior) != cliente.via:
            print(f"AVISO: a cópia anterior foi lida pela via {via_da_copia(anterior)} e esta, "
                  f"pela via {cliente.via}. A versão não se compara entre vias, e a ordem das "
                  f"etiquetas pode diferir sem mudança de conteúdo. A premissa é manter a mesma "
                  f"via em toda a sessão.")
    for l in linhas:
        print(l)
    grava_json(destino, nova, cliente.chave)
    grava_marcador(destino, marcador_de_doc(nova))
    print(f"Cópia gravada em {relativo(destino)}.")
    return nova
