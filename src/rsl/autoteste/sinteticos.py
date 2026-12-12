"""Dados sintéticos do autoteste, gerados do protocolo corrente.

Nada aqui vem do relógio nem do acaso: a mesma execução gera o mesmo documento, e o que se
gera é validado pela mesma função de leitura do cache real — forma que o leitor rejeita
reprova o próprio autoteste, em vez de virar caso silenciosamente quebrado.

As sementes saem do arquivo de sementes (`ctx.texto_sementes`): um item por semente, na forma
da cópia da coleção do Zotero (`le_copia`), com o DOI, o título e o resumo que os leitores
consomem. A autoria completa e o ano saem da §5 dos procedimentos de busca versionados — o
documento corrente —, para a igualdade dos procedimentos, a junção por DOI e a conferência da
referência curta encontrarem no item o que o documento declara.

Os metadados saem dos mesmos itens: para cada DOI, a resposta da OpenAlex (com resumo,
palavras-chave e idioma) e a do Crossref (com resumo), e o último DOI fica sem registro na
OpenAlex (404), com o marcador do cache real. As respostas são gravadas na pasta do processo
pelos mesmos leitores e pelo mesmo gravador do cache, e conferidas ao gerar.
"""

import copy
import html
import json
import pathlib
import re
import tempfile

from ..adaptadores.leitores import le_ris
from ..busca.registro import (caminho_do_cache, caminho_do_registro,
                              identificador_execucao, le_texto, problemas_registro,
                              texto_do_registro)
from ..dominio.comum import nome_arquivo, normaliza
from ..dominio.sementes import TT_SEMENTES
from ..erros import ProtocoloInvalido
from ..integracoes import metadados as FM
from ..integracoes.zotero.copia import (grava_marcador, grava_texto, le_copia, le_marcador,
                                        marcador_de_doc)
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
    """Grava o documento sintético de `sementes` em `caminho`, com o marcador do cache real
    (`marcador_de_doc`), e confere os dois pelos leitores do cache; devolve o documento."""
    doc = sementes(ctx)
    caminho = pathlib.Path(caminho)
    grava_texto(caminho, json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    grava_marcador(caminho, marcador_de_doc(doc))
    le_copia(caminho)
    _, motivo = le_marcador(caminho)
    if motivo:
        raise ProtocoloInvalido(f"marcador sintético do instantâneo: {motivo}")
    return doc


def cliente_do_zotero(doc):
    """Cliente do Zotero em memória sobre a coleção de `doc`, para o contexto-base no modo
    cache conferir o instantâneo sintético sem rede: a coleção, os itens e a versão da
    biblioteca são os do documento, de modo que o instantâneo e o marcador gravados por
    `grava_instantaneo` são conferidos como atuais. Os casos que provam a renovação trocam
    este cliente pelo simulador próprio, com a versão alterada."""
    from .busca import _FakeZotero                                # noqa: PLC0415
    cliente = _FakeZotero()
    cliente.cols = {doc["colecao"]: ("sementes", None)}
    cliente.itens = {i["key"]: copy.deepcopy(i) for i in doc["itens"]}
    cliente.versao_forcada = int(doc["versao"])
    return cliente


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


# Instantes fixos das execuções sintéticas: as duas ativas no mesmo dia (uma por expressão) e
# a vencida no dia anterior. Nada vem do relógio.
QUANDO_ATIVA = "2026-01-05T10:00:00-03:00"
QUANDO_VENCIDA = "2026-01-04T10:00:00-03:00"


def registro(ctx):
    """Registro sintético das execuções por base do protocolo, com a cópia RIS e o marcador de
    cada execução.

    Devolve `(bases, copias)`: `bases` é {BDn: {"base": sigla, "execucoes": [...]}}, o conteúdo
    de cada `execucoes.toml`; `copias` é {identificador: {"sigla", "texto", "marcador"}}, a
    exportação de cada execução e o marcador que a acompanha. Por base há a execução ativa da
    executada, a ativa da expressão de controle e uma vencida, mais antiga. Cada exportação
    traz parte das sementes da base (pelo DOI) e registros de preenchimento; a da expressão de
    controle traz também um registro perdido, para a sensibilidade ter numerador e denominador.

    As mesmas funções de leitura do cache real validam o que se gera: o identificador sai das
    chaves dos registros lidos, o texto do registro é relido pelo `le_texto` e o registro
    inteiro é conferido por `problemas_registro`. Forma que o leitor rejeita reprova o
    autoteste, em vez de virar caso silenciosamente quebrado.
    """
    from .busca import (_ris_sim, _texto_vigente,                # noqa: PLC0415
                        entrada_do_registro)

    d = ctx.protocolo()
    execu = d["executada"]
    controle = d["controle"]
    colecao = ctx.config.valor("zotero.search_collection")
    bases, copias = {}, {}
    for base in d["bases"]:
        bd, sigla = base["id"], base["sigla"]
        sementes = [e for e in d["sementes"]
                    if sigla in (e.get("bases") or []) and e.get("titulo") and e.get("doi")]
        # Parte das sementes: a recuperação mede numerador e denominador sem recuperar todas.
        recuperadas = [e for k, e in enumerate(sementes) if k % 2 == 0]
        executada = _linhas_das_sementes(recuperadas) + _preenchimento(sigla)
        perda = executada + [_perdida(sigla)]
        vencida = [_vencida(sigla)]
        texto_exec = _texto_vigente(ctx, sigla, execu)
        texto_controle = _texto_vigente(ctx, sigla, controle)
        execucoes = []
        for ident, expr, quando, linhas, texto in (
                ("EX1", execu, QUANDO_ATIVA, executada, texto_exec),
                ("EX2", controle, QUANDO_ATIVA, perda, texto_controle),
                ("EX3", execu, QUANDO_VENCIDA, vencida, texto_exec)):
            ris = _ris_sim(linhas)
            lidos = le_ris(ris)
            ident_exec = identificador_execucao(sigla, expr, quando, lidos)
            execucoes.append(entrada_do_registro(
                ident, quando, estado="ativa" if quando == QUANDO_ATIVA else "vencido",
                lidos=len(lidos), expressao=expr, colecao=colecao, texto=texto,
                identificador=ident_exec))
            copias[ident_exec] = {"sigla": sigla, "texto": ris,
                                  "marcador": _marcador(ctx, sigla, colecao, lidos)}
        bases[bd] = {"base": sigla, "execucoes": execucoes}
    _confere_registro(ctx, bases)
    return bases, copias


def grava(ctx, cfg, com_cache=True):
    """Grava o registro sintético de `registro` nos caminhos do cache real e, com `com_cache`,
    a exportação e o marcador de cada execução. O registro já sai conferido pela leitura do
    próprio texto; aqui o marcador é relido por `le_marcador` depois de gravado. Devolve
    `(bases, copias)`."""
    bases, copias = registro(ctx)
    for base in bases.values():
        caminho = caminho_do_registro(cfg, base["base"])
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(texto_do_registro(base["execucoes"]), encoding="utf-8")
    if not com_cache:
        return bases, copias
    for ident, copia in copias.items():
        destino = caminho_do_cache(cfg, copia["sigla"], ident)
        destino.parent.mkdir(parents=True, exist_ok=True)
        grava_texto(destino, copia["texto"])
        grava_marcador(destino, copia["marcador"])
        _, motivo = le_marcador(destino)
        if motivo:
            raise ProtocoloInvalido(f"marcador sintético da execução {ident}: {motivo}")
    return bases, copias


def _linhas_das_sementes(sementes):
    """As sementes na forma de linha de `_ris_sim` (título, ano, DOI, palavras-chave, resumo)."""
    return [(e["titulo"], e["ano"], e["doi"],
             "; ".join(e.get("palavras_chave") or []), e.get("resumo") or "")
            for e in sementes]


def _preenchimento(sigla):
    """Registros de preenchimento com resumo e palavras-chave, para a fração cega e a
    calibração terem sobre o que medir."""
    return [(f"Registro de preenchimento {sigla} {k}", 2020 + k,
             f"10.0000/autoteste.{sigla.lower()}.{k}", f"autoteste; {sigla}",
             f"resumo de preenchimento {k} em {sigla}") for k in (1, 2)]


def _perdida(sigla):
    return (f"Registro perdido da expressão de controle em {sigla}", 2022,
            f"10.0000/autoteste.{sigla.lower()}.perdido", "autoteste",
            "registro que só a expressão de controle recupera")


def _vencida(sigla):
    return (f"Registro da execução vencida em {sigla}", 2019,
            f"10.0000/autoteste.{sigla.lower()}.vencido", "", "")


def _marcador(ctx, sigla, colecao, registros):
    """O marcador da cópia de execução, com os campos de `CAMPOS_MARCADOR`: a conferência do
    cache real o aceita, mesmo sem o Zotero para comparar."""
    itens = {f"AUTO{sigla.upper()}{k:04d}": 1 for k in range(1, len(registros) + 1)}
    return {"biblioteca": ctx.config.biblioteca("zotero.search_library"),
            "colecao": colecao, "via": "web", "versao_biblioteca": 1,
            "lida_em": LIDA_EM, "itens": itens, "colecao_chaves": sorted(itens),
            "versao_verificada": 1, "verificada_em": LIDA_EM}


def _confere_registro(ctx, bases):
    """Relê o texto de cada `execucoes.toml` e confere o registro inteiro: os mesmos leitores
    do registro real reprovam a forma que eles rejeitariam."""
    for base in bases.values():
        texto = texto_do_registro(base["execucoes"])
        _, erro = le_texto(texto, caminho_do_registro(ctx.config, base["base"]))
        if erro:
            raise ProtocoloInvalido(f"registro sintético de {base['base']}: {erro}")
    problemas = problemas_registro(
        ctx, {bd: {"execucoes": b["execucoes"]} for bd, b in bases.items()},
        ctx.protocolo()["bases"])
    if problemas:
        raise ProtocoloInvalido("registro sintético incoerente: " + "; ".join(problemas))


# Idioma e palavras-chave atribuídos pela OpenAlex nas respostas sintéticas. O conjunto é o
# mesmo para todo DOI, para os casos que contam etiquetas terem número previsível; não vêm do
# autor nem da base, como no dado real.
IDIOMA = "pt"
PALAVRAS_CHAVE = ("ontologia", "ensino", "modelagem", "aprendizagem", "tecnologia")


def metadados(ctx, doc=None):
    """Respostas sintéticas da OpenAlex e do Crossref para os DOIs das sementes sintéticas, e
    o DOI que fica sem registro na OpenAlex (404).

    Devolve {"openalex": {DOI: resposta}, "crossref": {DOI: resposta}, "sem_registro": DOI ou
    None}. O último DOI é o do 404, de modo que os casos que usam as primeiras sementes leem
    respostas 200. Cada resposta tem a forma que os leitores de `integracoes/metadados.py`
    consomem — título, autoria, ano, resumo e, na OpenAlex, palavras-chave e idioma —, e o
    resumo é o mesmo do item sintético da semente.
    """
    doc = doc or sementes(ctx)
    itens = [i for i in doc["itens"] if normaliza(i["data"].get("DOI") or "")]
    dois = [normaliza(i["data"]["DOI"]) for i in itens]
    sem_registro = dois[-1] if dois else None
    openalex, crossref = {}, {}
    for k, (doi, item) in enumerate(zip(dois, itens)):
        titulo = (item["data"].get("title") or "").strip()
        resumo = (item["data"].get("abstractNote") or titulo).strip()
        ano = _ano_do_item(item)
        autores = [(c.get("lastName") or c.get("name") or "").strip()
                   for c in item["data"].get("creators") or []]
        autores = [a for a in autores if a]
        crossref[doi] = _resposta_crossref(titulo, resumo, ano, autores)
        if doi != sem_registro:
            openalex[doi] = _resposta_openalex(k, doi, titulo, resumo, ano, autores)
    return {"openalex": openalex, "crossref": crossref, "sem_registro": sem_registro}


def grava_metadados(ctx, dois=None, doc=None):
    """Grava as respostas sintéticas de `metadados` no cache `[temporarios] metadados` do
    contexto — todas as sementes, ou só as dos `dois` — e o marcador do 404, e confere o que
    ficou gravado pelos leitores de `integracoes/metadados.py`. Forma que o leitor rejeita
    reprova o autoteste, em vez de virar caso silenciosamente quebrado. Devolve o documento
    de `metadados`."""
    d = metadados(ctx, doc)
    escolhidos = {normaliza(x) for x in dois} if dois is not None else None
    for fonte, respostas in ((FM.OPENALEX, d["openalex"]), (FM.CROSSREF, d["crossref"])):
        for doi, resposta in respostas.items():
            if escolhidos is not None and doi not in escolhidos:
                continue
            FM.grava_resultado(FM.pasta(ctx, fonte), doi, 200,
                               json.dumps(resposta, ensure_ascii=False) + "\n")
    sem_registro = d["sem_registro"]
    if sem_registro and (escolhidos is None or sem_registro in escolhidos):
        destino = FM.pasta(ctx, FM.OPENALEX) / FM.marcador(nome_arquivo(sem_registro))
        grava_texto(destino, f"HTTP 404 em {LIDA_EM}\n")
    _confere_metadados(ctx, d, escolhidos)
    return d


def _ano_do_item(item):
    data = str((item.get("meta") or {}).get("parsedDate") or "")
    return int(data[:4]) if data[:4].isdigit() else None


def _indice(texto):
    """O `abstract_inverted_index` da OpenAlex: cada palavra e as posições em que ocorre."""
    indice = {}
    for posicao, palavra in enumerate(texto.split()):
        indice.setdefault(palavra, []).append(posicao)
    return indice


def _resposta_openalex(k, doi, titulo, resumo, ano, autores):
    return {
        "id": f"https://openalex.org/W{k + 1}",
        "doi": f"https://doi.org/{doi}",
        "display_name": titulo, "title": titulo,
        "publication_year": ano, "type": "article", "language": IDIOMA,
        "abstract_inverted_index": _indice(resumo),
        "keywords": [{"display_name": p} for p in PALAVRAS_CHAVE],
        "authorships": [{"author": {"display_name": a}} for a in autores],
        "primary_location": {"source": {"display_name": "Publicação sintética"}},
        "biblio": {"volume": "", "issue": "", "first_page": "", "last_page": ""},
    }


def _resposta_crossref(titulo, resumo, ano, autores):
    m = {"type": "journal-article", "title": [titulo],
         "author": [{"name": a} for a in autores],
         "container-title": ["Publicação sintética"],
         "abstract": f"<jats:title>Abstract</jats:title><jats:p>{html.escape(resumo)}"
                     f"</jats:p>"}
    if ano:
        m["issued"] = {"date-parts": [[ano]]}
    return {"message": m}


def _confere_metadados(ctx, d, escolhidos):
    """Os mesmos leitores do cache real sobre o que se acabou de gravar: o estado (resposta
    ou 404), o resumo reconstruído de cada fonte, as palavras-chave e o idioma da OpenAlex, e
    o registro de que o item se cria."""
    dois = sorted(d["crossref"])
    if escolhidos is not None:
        dois = [x for x in dois if x in escolhidos]
    gravadas = FM.respostas_gravadas(ctx, dois)
    for doi in dois:
        k_cr, r_cr = FM.estado(ctx, FM.CROSSREF, doi)
        if k_cr != "resposta" or not FM.resumo_crossref(r_cr):
            raise ProtocoloInvalido(
                f"resposta sintética do Crossref para {doi}: não lida como resumo")
        if FM.faltam_no_registro(FM.registro_crossref(r_cr)):
            raise ProtocoloInvalido(
                f"resposta sintética do Crossref para {doi}: registro incompleto")
        entrada = gravadas.get(doi) or {}
        if not entrada.get("resumo"):
            raise ProtocoloInvalido(f"metadados sintéticos: {doi} sem resumo gravado")
        if doi == d["sem_registro"]:
            if FM.estado(ctx, FM.OPENALEX, doi)[0] != "sem registro":
                raise ProtocoloInvalido(
                    f"metadados sintéticos: {doi} devia estar sem registro na OpenAlex")
            if entrada.get("fonte_resumo") != FM.FONTES[FM.CROSSREF]["nome"]:
                raise ProtocoloInvalido(
                    f"metadados sintéticos: {doi} devia ler o resumo do Crossref")
            continue
        k_oa, r_oa = FM.estado(ctx, FM.OPENALEX, doi)
        if (k_oa != "resposta" or not FM.resumo_openalex(r_oa)
                or not FM.palavras_chave_openalex(r_oa) or not FM.idioma_openalex(r_oa)):
            raise ProtocoloInvalido(
                f"resposta sintética da OpenAlex para {doi}: resumo, palavras-chave ou "
                f"idioma não lidos")
        if FM.faltam_no_registro(FM.registro_openalex(r_oa)):
            raise ProtocoloInvalido(
                f"resposta sintética da OpenAlex para {doi}: registro incompleto")
        if (entrada.get("fonte_resumo") != FM.FONTES[FM.OPENALEX]["nome"]
                or not entrada.get("palavras_chave") or not entrada.get("idioma")):
            raise ProtocoloInvalido(
                f"metadados sintéticos: {doi} devia ler resumo, palavras-chave e idioma da "
                f"OpenAlex")
