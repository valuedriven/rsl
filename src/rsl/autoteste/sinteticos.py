"""Dados sintéticos do autoteste, gerados do protocolo corrente.

Nada aqui vem do relógio nem do acaso: a mesma execução gera o mesmo documento, e o que se
gera é validado pela mesma função de leitura do cache real — forma que o leitor rejeita
reprova o próprio autoteste, em vez de virar caso silenciosamente quebrado.

As sementes saem do arquivo de sementes (`ctx.texto_sementes`): um item por semente, na forma
da cópia da coleção do Zotero (`le_copia`), com o DOI, o título e o resumo que os leitores
consomem. A autoria completa e o ano saem da §5 dos procedimentos de busca versionados — o
documento corrente —, para a igualdade dos procedimentos, a junção por DOI e a conferência da
referência curta encontrarem no item o que o documento declara.
"""

import json
import pathlib
import re
import tempfile

from ..dominio.sementes import TT_SEMENTES
from ..erros import ProtocoloInvalido
from ..integracoes.zotero.copia import grava_texto, le_copia
from .textos import itens_toml


# Instante fixo de leitura: o documento não muda entre execuções.
LIDA_EM = "2026-01-01T00:00:00-03:00"
# Etiqueta de todo item sintético: semente com palavras-chave ausentes é defeito injetado,
# não estado inicial.
ETIQUETA = "autoteste"
# Piso de legibilidade do título (o mesmo que `coerencia` exige da semente).
TITULO_MINIMO = 12


def sementes(ctx):
    """Documento da coleção de sementes na forma de `le_copia`, com um item por semente do
    arquivo de sementes, validado por `le_copia` ao gerar."""
    itens = [_item(k, semente, ctx)
             for k, semente in enumerate(itens_toml(ctx.texto_sementes, TT_SEMENTES.chave), 1)]
    doc = {
        "biblioteca": ctx.config.biblioteca(),
        "colecao": ctx.config.valor("zotero.seeds_collection"),
        "versao": 1,
        "lida_em": LIDA_EM,
        "itens": itens,
    }
    _confere(doc)
    return doc


def grava_instantaneo(ctx, caminho):
    """Grava o documento sintético de `sementes` em `caminho` e o confere com `le_copia`;
    devolve o documento, para o contexto lê-lo também em memória."""
    doc = sementes(ctx)
    grava_texto(pathlib.Path(caminho), json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    le_copia(caminho)
    return doc


def _item(k, semente, ctx):
    """O item de uma semente: DOI do arquivo, título da `referencia_curta`, resumo e etiqueta,
    e a autoria e o ano da §5 do procedimento da base, que é o que a igualdade dos
    procedimentos e a junção leem do item."""
    referencia = (semente.get("referencia_curta") or "").strip()
    _, _, titulo = referencia.partition(":")
    titulo = _sem_reticencias(titulo) or referencia or f"Semente sintética {k}"
    if len(titulo) < TITULO_MINIMO:
        titulo = f"{titulo} do autoteste"
    resumo = "; ".join(frase for frase in (semente.get("alinhamento_facetas") or {}).values()
                       if frase)
    autoria, ano = _autoria_e_ano(ctx, semente, k)
    chave = f"AUTO{k:04d}"
    dado = {
        "key": chave, "version": k, "itemType": "journalArticle",
        "title": titulo,
        "creators": [{"creatorType": "author", "lastName": nome, "firstName": "A."}
                     for nome in _sobrenomes(autoria)],
        "DOI": semente.get("doi") or "", "abstractNote": resumo,
        "tags": [{"tag": ETIQUETA}],
        "collections": [ctx.config.valor("zotero.seeds_collection")],
        "publicationTitle": "Publicação sintética",
        "volume": "", "issue": "", "pages": "", "extra": "",
    }
    return {"key": chave, "version": k, "meta": {"parsedDate": str(ano)}, "data": dado}


def _autoria_e_ano(ctx, semente, k):
    """(autoria exibida, ano) da linha da semente na §5 das bases em que ela aparece. As bases
    têm de concordar: divergência é inconsistência do documento corrente, e o autoteste para
    em vez de escolher uma."""
    achados = {}
    for sigla in semente.get("bases") or []:
        par = _linha_da_semente(ctx, sigla, semente)
        if par is not None:
            achados[sigla] = par
    if len(set(achados.values())) > 1:
        raise ProtocoloInvalido(
            f"semente {semente.get('id')}: autoria ou ano diverge entre as bases — "
            + "; ".join(f"{s} {a} ({ano})" for s, (a, ano) in sorted(achados.items())))
    if achados:
        return next(iter(achados.values()))
    # Semente fora de toda §5: a referência curta é o único dado do documento; o `conferir`
    # reprova a falta onde ela importa.
    referencia = (semente.get("referencia_curta") or "").strip()
    autoria, _, _ = referencia.partition(":")
    casamento = re.fullmatch(r"(.+?)\s+(\d{4})", autoria.strip())
    return ((casamento.group(1), casamento.group(2)) if casamento
            else (f"Autor{k}", str(2000 + k)))


def _linha_da_semente(ctx, sigla, semente):
    """(autoria, ano) da linha `| <id> | <autoria> (<ano>) | ... |` da §5 do procedimento da
    base, ou None se a linha não existe. A linha tem de citar o DOI da semente."""
    caminho = ctx.config.procedimento(sigla)
    texto = ctx.procedimento(sigla, caminho) if caminho else None
    if not texto:
        return None
    doi = (semente.get("doi") or "").strip()
    linha = re.search(rf"^\|\s*{re.escape(semente['id'])}\s*\|\s*([^|]+?)\s*\|[^|]*\|",
                      texto, re.MULTILINE)
    if not linha or (doi and doi not in linha.group(0)):
        return None
    estudo = linha.group(1)
    casamento = re.fullmatch(r"(.+?)\s+\((\d{4})\)", estudo.strip())
    return (casamento.group(1), casamento.group(2)) if casamento else None


def _sobrenomes(autoria):
    """Os sobrenomes que `autoria_exibida` tem de reproduzir: os da lista, ou o primeiro mais
    preenchimento determinístico quando a exibição é abreviada por "et al." (o preenchimento
    nunca aparece na §5)."""
    nomes = [n.strip() for n in re.sub(r"\s+et\s+al\.?$", "", autoria.strip(),
                                       flags=re.IGNORECASE).replace(" & ", ", ").split(",")
             if n.strip()]
    if not nomes:
        return ["Autor"]
    if re.search(r"\bet\s+al\.?$", autoria.strip(), re.IGNORECASE):
        return [nomes[0]] + [f"Etal {n}" for n in ("Um", "Dois", "Três")]
    return nomes


def _sem_reticencias(titulo):
    """O título sem as reticências finais da referência curta, que abrevia o título do item."""
    return re.sub(r"(?:…|\.\.\.)\s*$", "", titulo.strip()).strip()


def _confere(doc):
    """A forma que `le_copia` aceita: o documento é lido de um arquivo temporário, como o
    cache real, para a validação ser a mesma da leitura."""
    with tempfile.TemporaryDirectory(prefix="rsl-sinteticos-") as tmp:
        caminho = pathlib.Path(tmp) / "zotero.json"
        grava_texto(caminho, json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
        le_copia(caminho)
