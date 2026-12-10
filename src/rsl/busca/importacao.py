"""Importação da exportação de uma execução para a coleção dela no Zotero.

O RIS é lido por `leitores.le_ris`; aqui cada registro se converte no item JSON que a API
do Zotero recebe. A conversão cobre os campos que as análises leem (título, resumo,
palavras-chave, ano, DOI, autores, veículo, idioma e tipo); o RIS original fica no cache da
execução, e a importação não é a fonte dos campos das análises.

A escrita é um item por pedido, sem paralelo e sem nova tentativa: a coleção é conferida
contra a exportação depois da importação, e a repetição só acrescenta o que falta.
"""

import json

from ..integracoes.zotero import biblioteca as ZB, item as ZI
from ..erros import FonteExterna
from ..markdown import normaliza
from .registro import chave_dedup

# Tipo canônico do leitor (`TIPOS_RIS`) para o `itemType` do Zotero. Tipo desconhecido vira
# documento, que aceita os campos comuns e não inventa veículo.
ITEM_TIPO = {"JOUR": "journalArticle", "CPAPER": "conferencePaper", "CHAP": "bookSection",
             "BOOK": "book", "THES": "thesis", "RPRT": "report", "CONF": "conferencePaper"}


def _autor(texto):
    """Criador do Zotero a partir de `Sobrenome, Nome` ou de um nome institucional."""
    texto = (texto or "").strip()
    if not texto:
        return None
    if "," in texto:
        sobrenome, nome = (x.strip() for x in texto.split(",", 1))
        return {"creatorType": "author", "lastName": sobrenome, "firstName": nome}
    return {"creatorType": "author", "name": texto}


def item_de(reg, colecao):
    """O item JSON de um registro RIS, ligado à coleção da execução."""
    tipo = ITEM_TIPO.get((reg.get("tipo") or "").strip().upper(), "document")
    item = {"itemType": tipo, "title": (reg.get("titulo") or "").strip(),
            "collections": [colecao]}
    if (reg.get("resumo") or "").strip():
        item["abstractNote"] = reg["resumo"].strip()
    if (reg.get("ano") or "").strip():
        item["date"] = reg["ano"].strip()
    if (reg.get("doi") or "").strip():
        item["DOI"] = reg["doi"].strip()
    if (reg.get("idioma") or "").strip():
        item["language"] = reg["idioma"].strip()
    fonte = (reg.get("fonte") or "").strip()
    if fonte:
        campo = ZI.VEICULO.get(tipo)
        if campo:
            item[campo] = fonte
        else:
            item["extra"] = f"Publicação: {fonte}"
    autores = [a for a in (_autor(x) for x in (reg.get("autores") or "").split("; ")) if a]
    if autores:
        item["creators"] = autores
    palavras = [x.strip() for x in (reg.get("palavras_chave") or "").split("; ") if x.strip()]
    if palavras:
        item["tags"] = [{"tag": p} for p in palavras]
    return item


def _chaves(regs):
    return [chave_dedup(r) for r in regs]


def _chaves_de_itens(itens):
    return [chave_dedup({"doi": c["doi"], "titulo": c["titulo"]})
            for c in (ZI.campos(i) for i in itens)]


def _resposta_de_criacao(texto, rotulo):
    """A chave do item criado, ou FONTE_EXTERNA nomeando a recusa."""
    try:
        resposta = json.loads(texto)
        falha = resposta.get("failed") or {}
        if falha:
            motivo = next(iter(falha.values())).get("message", "")
            raise FonteExterna(f"item não criado em {rotulo}: {motivo or falha}")
        return resposta["successful"]["0"]["key"]
    except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
        raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None


def importa(cliente, biblioteca, colecao, regs):
    """Importa os registros que faltam na coleção e confere o conjunto contra a exportação.

    Devolve as chaves dos itens da coleção, na ordem em que a API os devolve. Item já
    presente (mesma chave de deduplicação) não é criado de novo; a conferência final exige
    a mesma lista de chaves, com as repetições, do arquivo.
    """
    atuais = ZB.le_colecao(cliente, biblioteca, colecao)["itens"]
    pendentes = _chaves_de_itens(atuais)
    faltam = []
    for r in regs:
        k = chave_dedup(r)
        if k in pendentes:
            pendentes.remove(k)
        else:
            faltam.append(r)
    for r in faltam:
        caminho = f"{biblioteca}/items"
        status, h, texto = cliente.pedido("POST", caminho, [item_de(r, colecao)])
        rotulo = cliente.rotulo("POST", caminho)
        _resposta_de_criacao(texto, rotulo)
        if h.get("backoff") or h.get("retry-after"):
            raise FonteExterna(f"item criado e o Zotero pediu espera "
                               f"({h.get('backoff') or h.get('retry-after')} s) em {rotulo}: "
                               f"nenhum pedido depois dele")
    itens = ZB.le_colecao(cliente, biblioteca, colecao)["itens"]
    obtidas = _chaves_de_itens(itens)
    esperadas = _chaves(regs)
    if len(obtidas) != len(esperadas) or sorted(obtidas) != sorted(esperadas):
        raise FonteExterna(
            f"a coleção {colecao} de {biblioteca} tem {len(obtidas)} item(ns) e a exportação "
            f"tem {len(esperadas)}; as chaves de deduplicação não fecham. Nada foi registrado")
    return [i.get("key") or (i.get("data") or {}).get("key") for i in itens]


def chave_vazia(reg):
    """Registro sem DOI e sem título: não entra em grupo de duplicatas."""
    return not (reg.get("doi") or normaliza(reg.get("titulo")))
