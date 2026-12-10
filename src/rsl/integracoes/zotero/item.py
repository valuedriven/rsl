"""A tradução do item do Zotero em campos: autores, ano, título, veículo, resumo, etiquetas
e DOI, e a linha de proveniência do complemento.
"""

import datetime

from ...dominio.comum import normaliza


# Tipo da etiqueta automática no Zotero (a manual é 0).
ETIQUETA_AUTOMATICA = 1


# Campo do veículo por tipo de item; tipo fora da lista usa o primeiro preenchido.
VEICULO = {"journalArticle": "publicationTitle", "conferencePaper": "proceedingsTitle",
           "bookSection": "bookTitle"}


_VEICULOS = ("publicationTitle", "proceedingsTitle", "bookTitle")


def doi_do_item(dado):
    """DOI do campo DOI ou, na falta, da linha `DOI:` do campo extra; normalizado."""
    valor = (dado.get("DOI") or "").strip()
    if not valor:
        for linha in (dado.get("extra") or "").splitlines():
            if linha.strip().lower().startswith("doi:"):
                valor = linha.split(":", 1)[1].strip()
                break
    return normaliza(valor)


def campos(item):
    """Os campos de uma semente extraídos do item, sem transcrição."""
    dado = item.get("data") or {}
    autores = []
    for c in dado.get("creators") or []:
        if c.get("creatorType") != "author":
            continue
        if c.get("lastName"):
            autores.append(", ".join(x for x in (c["lastName"].strip(),
                                                 (c.get("firstName") or "").strip()) if x))
        elif (c.get("name") or "").strip():
            autores.append(c["name"].strip())
    data = str((item.get("meta") or {}).get("parsedDate") or "")
    tipo = dado.get("itemType") or ""
    veiculo = dado.get(VEICULO[tipo], "") if tipo in VEICULO else next(
        (dado[c] for c in _VEICULOS if dado.get(c)), "")
    return {
        "chave_item": item.get("key") or dado.get("key") or "",
        "versao_item": item.get("version", dado.get("version")),
        "tipo": tipo,
        "doi": doi_do_item(dado),
        "autores": autores,
        "ano": int(data[:4]) if data[:4].isdigit() else None,
        "titulo": (dado.get("title") or "").strip(),
        "veiculo": (veiculo or "").strip(),
        "volume": (dado.get("volume") or "").strip(),
        "numero": (dado.get("issue") or "").strip(),
        "paginas": (dado.get("pages") or "").strip(),
        "resumo": (dado.get("abstractNote") or "").strip(),
        "palavras_chave": [t["tag"] for t in dado.get("tags") or [] if t.get("tag")],
        "idioma": (dado.get("language") or "").strip(),
        "extra": (dado.get("extra") or "").strip(),
        "colecoes": list(dado.get("collections") or []),
    }


def por_doi(doc):
    """{DOI normalizado: [campos dos itens com esse DOI]}; item sem DOI fica sob ""."""
    saida = {}
    for item in doc.get("itens") or []:
        c = campos(item)
        saida.setdefault(c["doi"], []).append(c)
    return saida


def campos_vazios(c, pedidos):
    """Os campos pedidos que estão vazios no item, na ordem em que foram pedidos.

    `c` é o que `campos()` devolve; `pedidos` é a lista de `campos`. `resumo` e `idioma`
    vazios são texto em branco; `palavras_chave` vazio é item sem nenhuma etiqueta."""
    vazios = []
    for campo in pedidos:
        valor = c.get(campo)
        if campo == "palavras_chave":
            if not valor:
                vazios.append(campo)
        elif not str(valor or "").strip():
            vazios.append(campo)
    return vazios


def linha_proveniencia(campo, fonte, data=None):
    """A linha que o complemento acrescenta ao `Extra` do item: campo, fonte e data."""
    data = data or datetime.date.today().isoformat()
    return f"rsl-complemento: {campo} {fonte} {data}"


def rotulo_do_item(doi, c):
    return doi or f"(sem DOI, item {c['chave_item']})"
