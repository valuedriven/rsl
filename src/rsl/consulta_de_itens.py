"""Consulta de metadados (OpenAlex e Crossref) para os itens de um alvo e os campos pedidos:
o plano dos DOIs e o relato, com as consultas feitas pela integração."""

import json
import time

from .config import relativo
from .erros import FonteExterna
from .integracoes.metadados import (CROSSREF, FONTES, OPENALEX, PAUSA, RESUMO, consulta, estado,
                                    grava_resultado, palavras_chave_openalex, pasta,
                                    resumo_openalex)
from .integracoes.zotero.item import campos as campos_do_item, campos_vazios
from .saida import Saida


def dois_para_fonte(ctx, itens, campos, fonte):
    """DOIs dos itens com campo pedido vazio, para a fonte.

    A OpenAlex recebe o DOI do item com qualquer campo pedido vazio. O Crossref recebe só o
    DOI cujo resumo continua vazio depois da OpenAlex (resposta sem resumo ou 404), e só se
    `resumo` foi pedido."""
    if fonte == CROSSREF and "resumo" not in campos:
        return []
    dois = []
    for item in itens:
        c = campos_do_item(item)
        if not c["doi"] or not campos_vazios(c, campos):
            continue
        if fonte == CROSSREF and "resumo" not in campos_vazios(c, campos):
            continue
        dois.append(c["doi"])
    if fonte == CROSSREF:
        elegiveis = []
        for d in dois:
            k, r = estado(ctx, OPENALEX, d)
            if k != "não consultada" and not resumo_openalex(r):
                elegiveis.append(d)
        dois = elegiveis
    return sorted(set(dois))


def consulta_lista(ctx, fonte, dois, abrir=None, pausa=PAUSA):
    """Consulta a fonte para os DOIs ainda sem resultado registrado e grava as respostas.
    Uma consulta por DOI, em ordem, com pausa; a primeira falha interrompe as restantes.
    Devolve (linhas do relato, DOIs sem registro)."""
    f = FONTES[fonte]
    destino = pasta(ctx, fonte)
    destino.mkdir(parents=True, exist_ok=True)
    pendentes = [d for d in dois if d and estado(ctx, fonte, d)[0] == "não consultada"]
    linhas, sem_registro = [], []
    for k, doi in enumerate(pendentes):
        if k and pausa:
            time.sleep(pausa)
        try:
            status, corpo = consulta(fonte, doi, abrir)
        except FonteExterna as erro:
            raise FonteExterna(f"{doi}: {erro}. Consultas restantes não feitas: "
                               f"{len(pendentes) - k - 1}; já registradas nesta execução: "
                               f"{len(linhas)}. Nenhuma nova tentativa nem outra fonte foi "
                               f"acionada") from None
        arq = grava_resultado(destino, doi, status, corpo)
        if status == 404:
            sem_registro.append(doi)
            linhas.append(f"  {doi}: sem registro {f['na']} {f['nome']}")
            continue
        resposta = json.loads(corpo)
        resumo = RESUMO[fonte](resposta)
        texto = f"sim ({len(resumo.split())} palavras)" if resumo else "não"
        extra = (f", {len(palavras_chave_openalex(resposta))} palavra(s)-chave"
                 if fonte == OPENALEX else "")
        linhas.append(f"  {doi}: resumo {texto}{extra} → {relativo(arq)}")
    return linhas, sem_registro


def executa_fonte_itens(ctx, fonte, itens, campos, abrir=None, pausa=PAUSA):
    """Etapa de consulta de uma fonte para os itens do alvo, com o relato.

    Só os itens com campo pedido vazio entram; o plano é calculado antes de qualquer
    consulta. Devolve Saida.OK e interrompe com FONTE_EXTERNA na primeira falha."""
    f = FONTES[fonte]
    nome = f["nome"]
    dois = dois_para_fonte(ctx, itens, campos, fonte)
    linhas, sem_registro = consulta_lista(ctx, fonte, dois, abrir=abrir, pausa=pausa)
    if not linhas:
        print(f"{nome}: nenhum item a consultar (só os com campo pedido vazio e sem "
              f"resultado registrado).")
    else:
        nota = (" (palavras-chave atribuídas pela OpenAlex, não pelo autor nem pela base)"
                if fonte == OPENALEX else " (só o resumo; o Crossref não traz palavras-chave)")
        print(f"Respostas {f['da']} {nome} por item{nota}:")
        for l in linhas:
            print(l)
    if sem_registro:
        print(f"Sem registro {f['na']} {nome}: {', '.join(sem_registro)}")
    return Saida.OK


def consulta_itens(ctx, itens, campos, abrir=None, pausa=PAUSA):
    """As duas fontes, na ordem, para os itens do alvo: OpenAlex e, depois, Crossref."""
    executa_fonte_itens(ctx, OPENALEX, itens, campos, abrir=abrir, pausa=pausa)
    if "resumo" in campos:
        executa_fonte_itens(ctx, CROSSREF, itens, campos, abrir=abrir, pausa=pausa)
    return Saida.OK
