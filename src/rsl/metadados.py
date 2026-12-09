"""Resumo e palavras-chave das sementes por fonte externa, consultada por DOI: a OpenAlex e,
como complemento só do resumo, o Crossref; e o registro do DOI para criar o item da semente.

São etapas de `sementes sincronizar --gravar`: a de metadados consulta a OpenAlex; a de
complemento do resumo consulta o Crossref só para as sementes ainda sem resumo em fonte
nenhuma. Cada resposta 200 se grava
bruta no cache `[temporarios] metadados`/<fonte>/<DOI normalizado>.json, dentro da pasta de
temporários (fora do controle de versão); o 404 deixa o marcador `<DOI normalizado>.404`, com
a data e hora, para que "sem registro" não se confunda com "não consultada" nem com "consulta
interrompida". O nome vem do DOI, não do `id`, e só se leem as respostas dos DOIs do arquivo
de sementes: a de semente retirada não entra em cálculo nenhum. Por padrão, só se consulta o
DOI sem resultado registrado na fonte. Cache ausente é refeito por
`sementes sincronizar --gravar`.

Acesso (AGENTS.md §9): sem e-mail nem identificação pessoal (agente de usuário genérico);
uma consulta por vez, com pausa; qualquer resposta que não 200 ou 404, corpo fora de JSON ou
erro de rede interrompe as consultas restantes, sem nova tentativa e sem outra rota. O
Crossref não é acionado automaticamente depois de erro da OpenAlex: é execução à parte,
pedida como etapa seguinte, e só para as sementes que a OpenAlex deixou sem resumo (404 ou
200 sem resumo); a falha da OpenAlex interrompe a sincronização antes dela.

As palavras-chave da OpenAlex são atribuídas por ela: não são as do autor nem as da base. O
Crossref só traz resumo quando a editora o deposita, e não traz palavras-chave. A semente sem
resumo em fonte nenhuma fica para o pesquisador, que o preenche no Zotero.
"""

import datetime
import html
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from . import doi as _doi
from .config import CAMPOS_METADADOS, relativo
from .erros import FonteExterna
from .saida import Saida

UA = "rsl-sementes/1.0"
TIMEOUT = 45
PAUSA = 1.0
OPENALEX, CROSSREF = "openalex", "crossref"
# Subpastas de `[temporarios] metadados`: respostas brutas da OpenAlex e do Crossref (complemento do
# resumo), nomeadas pelo DOI.
SUBPASTA_OPENALEX = "openalex"
SUBPASTA_CROSSREF = "crossref"
FONTES = {
    OPENALEX: {"nome": "OpenAlex", "da": "da", "na": "na", "url": "https://api.openalex.org/works/doi:{doi}",
               "subpasta": SUBPASTA_OPENALEX},
    CROSSREF: {"nome": "Crossref", "da": "do", "na": "no", "url": "https://api.crossref.org/works/{doi}",
               "subpasta": SUBPASTA_CROSSREF},
}
# O comando que consulta as fontes (etapas de metadados de `sementes sincronizar --gravar`).
CMD = "python3 -m rsl sementes sincronizar --gravar"


def pasta(ctx, fonte=OPENALEX):
    """Subpasta da fonte no cache `[temporarios] metadados`."""
    return ctx.config.caminho("temporarios.metadados") / FONTES[fonte]["subpasta"]


def marcador(nome_json):
    """Nome do marcador de 404 correspondente ao nome da resposta."""
    return nome_json[:-len(".json")] + ".404"


def consulta(fonte, doi, abrir=None):
    """(status, corpo) da consulta de um DOI: 200 ou 404; o resto é FonteExterna."""
    f = FONTES[fonte]
    url = f["url"].format(doi=urllib.parse.quote(_doi.normaliza(doi), safe="/"))
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with (abrir or urllib.request.urlopen)(req, timeout=TIMEOUT) as r:
            status, corpo = r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return 404, ""
        raise FonteExterna(f"resposta HTTP {e.code} {f['da']} {f['nome']} para o DOI {doi}") from None
    except Exception as e:                                          # noqa: BLE001
        motivo = getattr(e, "reason", None) or e
        raise FonteExterna(f"erro de rede {f['na']} {f['nome']} para o DOI {doi}: "
                           f"{type(e).__name__} ({motivo})") from None
    if status != 200:
        raise FonteExterna(f"resposta HTTP {status} {f['da']} {f['nome']} para o DOI {doi}")
    try:
        json.loads(corpo)
    except json.JSONDecodeError:
        raise FonteExterna(f"corpo fora do formato esperado (JSON) {f['da']} {f['nome']} para o DOI "
                           f"{doi}: {corpo[:80]!r}") from None
    return 200, corpo


# --------------------------------------------------------------------- extração
def resumo_openalex(resposta):
    """O resumo reconstruído de `abstract_inverted_index`; "" se ausente."""
    indice = (resposta or {}).get("abstract_inverted_index") or {}
    posicoes = [(p, palavra) for palavra, ps in indice.items() for p in ps]
    return " ".join(palavra for _, palavra in sorted(posicoes))


def palavras_chave_openalex(resposta):
    """As palavras-chave atribuídas pela OpenAlex (`keywords[].display_name`)."""
    return [k["display_name"] for k in (resposta or {}).get("keywords") or []
            if isinstance(k, dict) and k.get("display_name")]


def idioma_openalex(resposta):
    """O idioma do trabalho na OpenAlex (`language`, código ISO), "" se ausente."""
    return str((resposta or {}).get("language") or "").strip()


def resumo_crossref(resposta):
    """O resumo do Crossref (`message.abstract`, em JATS) sem a marcação nem o título
    "Abstract"; "" se ausente."""
    texto = ((resposta or {}).get("message") or {}).get("abstract") or ""
    texto = re.sub(r"<(?:jats:)?title>.*?</(?:jats:)?title>", " ", texto, flags=re.S)
    texto = html.unescape(re.sub(r"<[^>]+>", " ", texto))
    return re.sub(r"\s+", " ", texto).strip()


RESUMO = {OPENALEX: resumo_openalex, CROSSREF: resumo_crossref}


# ----------------------------------------------------------------- estado gravado
def estado(ctx, fonte, doi):
    """O que está gravado para o DOI na fonte: ("resposta", dict), ("sem registro", None) ou
    ("não consultada", None) — esta cobre a consulta interrompida."""
    nome = _doi.nome_arquivo(doi)
    arq = pasta(ctx, fonte) / nome
    if arq.exists():
        return "resposta", json.loads(arq.read_text(encoding="utf-8"))
    if (pasta(ctx, fonte) / marcador(nome)).exists():
        return "sem registro", None
    return "não consultada", None


def resumos_do_zotero(ctx):
    """{DOI: resumo do item} da cópia da coleção; vazio se a cópia não existe."""
    from .zotero import le_copia, por_doi                           # noqa: PLC0415
    caminho = ctx.config.caminho("temporarios.zotero")
    if not caminho.exists():
        return {}
    return {d: cs[0]["resumo"] for d, cs in por_doi(le_copia(caminho)).items() if d and cs}


def respostas_gravadas(ctx, dois):
    """{DOI: {"resumo", "fonte_resumo", "palavras_chave", "idioma"}} do que está gravado no
    cache: o resumo da OpenAlex ou, na falta dele, o do Crossref; as palavras-chave e o
    idioma, só da OpenAlex. Só os DOIs com alguma resposta."""
    saida = {}
    for d in dois:
        k_oa, r_oa = estado(ctx, OPENALEX, d)
        k_cr, r_cr = estado(ctx, CROSSREF, d)
        if k_oa != "resposta" and k_cr != "resposta":
            continue
        item = {}
        resumo_oa, resumo_cr = resumo_openalex(r_oa), resumo_crossref(r_cr)
        if resumo_oa:
            item["resumo"], item["fonte_resumo"] = resumo_oa, FONTES[OPENALEX]["nome"]
        elif resumo_cr:
            item["resumo"], item["fonte_resumo"] = resumo_cr, FONTES[CROSSREF]["nome"]
        palavras = palavras_chave_openalex(r_oa)
        if palavras:
            item["palavras_chave"] = palavras
        idioma = idioma_openalex(r_oa)
        if idioma:
            item["idioma"] = idioma
        if item:
            saida[_doi.normaliza(d)] = item
    return saida


def elegiveis_crossref(ctx, sementes):
    """Sementes sem resumo em fonte nenhuma, com resultado da OpenAlex registrado (resposta
    sem resumo ou 404). A não consultada na OpenAlex não é elegível: falta a primeira fonte,
    e o Crossref não substitui consulta interrompida."""
    no_zotero = resumos_do_zotero(ctx)
    saida = []
    for e in sementes:
        k, r = estado(ctx, OPENALEX, e["doi"])
        if k == "não consultada" or resumo_openalex(r):
            continue
        if no_zotero.get(_doi.normaliza(e["doi"])):
            continue
        saida.append(e)
    return saida


def tem_resultado(ctx, fonte, sementes):
    """O cache tem resultado da fonte (resposta ou marcador de 404) de alguma das sementes."""
    return any(estado(ctx, fonte, e["doi"])[0] != "não consultada"
               for e in sementes if e.get("doi"))


def pendencias(ctx, d):
    """Linhas de `pendencias mostrar`, calculadas das respostas, dos marcadores e da cópia.
    Sem resultado da OpenAlex de semente nenhuma, o cache é tratado como ausente, e não como
    consulta interrompida para todas: nenhuma pendência que dependa dela se relata, e só o
    resumo ausente no item, calculado da cópia. A semente cujo item já tem todos os campos
    de `[metadados] campos` não entra: nenhuma fonte externa seria consultada para ela."""
    from .zotero import campos_vazios                            # noqa: PLC0415
    campos = ctx.config.valor("metadados.campos")
    sementes = [e for e in d["sementes"]
                if e.get("doi") and campos_vazios(e.get("zotero") or {}, campos)]
    if not tem_resultado(ctx, OPENALEX, sementes):
        return [f"[semente {e['id']} {e['chave']}] dados: resumo ausente no item do Zotero — "
                f"{CMD} consulta as fontes"
                for e in sementes
                if not (e.get("zotero") or {}).get("resumo")]
    no_zotero = resumos_do_zotero(ctx)
    linhas = []
    for e in sementes:
        abertos = []
        k_oa, r_oa = estado(ctx, OPENALEX, e["doi"])
        k_cr, r_cr = estado(ctx, CROSSREF, e["doi"])
        if k_oa == "não consultada":
            abertos.append(f"sem resposta da OpenAlex (não consultada ou interrompida) — "
                           f"{CMD}")
        else:
            if k_oa == "sem registro":
                abertos.append("sem registro na OpenAlex")
            tem_resumo = (resumo_openalex(r_oa) or resumo_crossref(r_cr)
                          or no_zotero.get(_doi.normaliza(e["doi"])))
            de_fonte = resumo_openalex(r_oa) or resumo_crossref(r_cr)
            if de_fonte and not no_zotero.get(_doi.normaliza(e["doi"])):
                abertos.append(f"resumo ausente no item do Zotero, disponível na fonte — "
                               f"{CMD}")
            if not tem_resumo and k_cr == "não consultada":
                abertos.append(f"resumo ausente na OpenAlex, Crossref não consultado — {CMD}")
            elif not tem_resumo:
                abertos.append("resumo ausente em todas as fontes (OpenAlex, Crossref, "
                               "Zotero) — o pesquisador preenche o resumo no Zotero")
        if abertos:
            linhas.append(f"[semente {e['id']} {e['chave']}] dados: {'; '.join(abertos)}")
    return linhas


# -------------------------------------------------------------------- consulta
def grava_resultado(destino, doi, status, corpo):
    """Grava no cache da fonte o resultado de uma consulta: a resposta 200, bruta, pelo nome
    do DOI (e apaga o marcador de 404), ou o marcador de 404, com a data e hora. Devolve o
    arquivo gravado."""
    destino.mkdir(parents=True, exist_ok=True)
    nome = _doi.nome_arquivo(doi)
    if status == 404:
        agora = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        alvo = destino / marcador(nome)
        alvo.write_text(f"HTTP 404 em {agora}\n", encoding="utf-8")
        return alvo
    alvo = destino / nome
    alvo.write_text(corpo, encoding="utf-8")
    (destino / marcador(nome)).unlink(missing_ok=True)
    return alvo


def metadados(ctx, fonte=OPENALEX, abrir=None, pausa=PAUSA):
    """Consulta a fonte para as sementes devidas, em ordem; grava as respostas 200 e os
    marcadores de 404. Só se consulta o DOI sem resultado registrado na fonte. Devolve (linhas do relato, ids sem registro). FonteExterna interrompe
    as restantes, depois de imprimir o já feito."""
    f = FONTES[fonte]
    destino = pasta(ctx, fonte)
    destino.mkdir(parents=True, exist_ok=True)
    from .zotero import campos_vazios                            # noqa: PLC0415
    pedidos = ctx.config.valor("metadados.campos")
    sementes = [e for e in ctx.protocolo()["sementes"] if e.get("doi")]
    if fonte == CROSSREF:
        if "resumo" not in pedidos:
            return [], []
        sementes = elegiveis_crossref(ctx, sementes)
    else:
        sementes = [e for e in sementes
                    if campos_vazios(e.get("zotero") or {}, pedidos)]
    sementes = [e for e in sementes if estado(ctx, fonte, e["doi"])[0] == "não consultada"]
    linhas, sem_registro = [], []
    for k, e in enumerate(sementes):
        if k and pausa:
            time.sleep(pausa)
        try:
            status, corpo = consulta(fonte, e["doi"], abrir)
        except FonteExterna as erro:
            for l in linhas:
                print(l)
            raise FonteExterna(f"{e['id']}: {erro}. Consultas restantes não feitas: "
                               f"{len(sementes) - k - 1}; já registradas nesta execução: "
                               f"{len(linhas)}. Nenhuma nova tentativa nem outra fonte foi "
                               f"acionada") from None
        arq = grava_resultado(destino, e["doi"], status, corpo)
        if status == 404:
            sem_registro.append(e["id"])
            linhas.append(f"  {e['id']:>4} {e['doi']}: sem registro {f['na']} {f['nome']}")
            continue
        resposta = json.loads(corpo)
        resumo = RESUMO[fonte](resposta)
        texto = f"sim ({len(resumo.split())} palavras)" if resumo else "não"
        extra = (f", {len(palavras_chave_openalex(resposta))} palavra(s)-chave"
                 if fonte == OPENALEX else "")
        linhas.append(f"  {e['id']:>4} {e['doi']}: resumo {texto}{extra} → {relativo(arq)}")
    return linhas, sem_registro


def executa(ctx, fonte=OPENALEX, abrir=None, pausa=PAUSA):
    """A etapa de metadados de `sementes sincronizar --gravar`, com o relato. `abrir`
    substitui o `urlopen` (autoteste)."""
    linhas, sem_registro = metadados(ctx, fonte, abrir=abrir, pausa=pausa)
    f = FONTES[fonte]
    nome = f["nome"]
    if not linhas:
        print(f"{nome}: nenhuma semente a consultar (só as sem resultado registrado).")
    else:
        nota = (" (palavras-chave atribuídas pela OpenAlex, não pelo autor nem pela base)"
                if fonte == OPENALEX else " (só o resumo; o Crossref não traz palavras-chave)")
        print(f"Respostas {f['da']} {nome} por semente{nota}:")
        for l in linhas:
            print(l)
    if sem_registro:
        print(f"Sem registro {f['na']} {nome}: {', '.join(sem_registro)}")
    return Saida.OK


# ------------------------------------------- consulta parametrizada por itens e campos
def dois_para_fonte(ctx, itens, campos, fonte):
    """DOIs dos itens com campo pedido vazio, para a fonte.

    A OpenAlex recebe o DOI do item com qualquer campo pedido vazio. O Crossref recebe só o
    DOI cujo resumo continua vazio depois da OpenAlex (resposta sem resumo ou 404), e só se
    `resumo` foi pedido."""
    from .zotero import campos as campos_do_item, campos_vazios  # noqa: PLC0415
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


# ------------------------------------------------------ registro do DOI (item novo)
# Tipo do item do Zotero pelo tipo do registro (Crossref ou OpenAlex); tipo fora da lista vira
# `journalArticle`, com o tipo de origem no relato.
TIPOS = {"journal-article": "journalArticle", "article": "journalArticle",
         "proceedings-article": "conferencePaper", "book-chapter": "bookSection"}
TIPO_PADRAO = "journalArticle"
# Campos que cada tipo admite no Zotero, além de `title`, `creators`, `date` e `DOI`, comuns
# aos três: o veículo (primeiro), o volume, o número e as páginas (esquema da API do Zotero).
CAMPOS_DO_TIPO = {"journalArticle": ("publicationTitle", "volume", "issue", "pages"),
                  "conferencePaper": ("proceedingsTitle", "volume", "issue", "pages"),
                  "bookSection": ("bookTitle", "volume", "pages")}
_DO_REGISTRO = {"volume": "volume", "issue": "numero", "pages": "paginas"}
_NOMES = {"volume": "volume", "issue": "número", "pages": "páginas"}


def _primeiro(valor):
    """O primeiro texto não vazio de uma lista do registro, ou o próprio texto."""
    if isinstance(valor, list):
        return next((str(x).strip() for x in valor if str(x or "").strip()), "")
    return str(valor or "").strip()


def registro_crossref(resposta):
    """Os dados do item no registro do Crossref (`message`): autor com sobrenome e prenome
    (`family`, `given`), ou nome único (`name`); ano da publicação impressa
    (`published-print`), quando há, e, na falta, o de `issued` (a primeira publicação, em
    geral a em linha), decisão do pesquisador."""
    m = (resposta or {}).get("message") or {}
    autores = []
    for a in m.get("author") or []:
        sobrenome, prenome = (a.get("family") or "").strip(), (a.get("given") or "").strip()
        if sobrenome:
            autores.append({"creatorType": "author", "lastName": sobrenome,
                            "firstName": prenome})
        elif (a.get("name") or "").strip():
            autores.append({"creatorType": "author", "name": a["name"].strip()})
    ano = None
    for chave in ("published-print", "issued", "published", "published-online"):
        partes = ((m.get(chave) or {}).get("date-parts") or [[]])[0] or []
        if partes and isinstance(partes[0], int):
            ano = partes[0]
            break
    return {"tipo": m.get("type") or "", "titulo": _primeiro(m.get("title")),
            "autores": autores, "ano": ano, "veiculo": _primeiro(m.get("container-title")),
            "volume": _primeiro(m.get("volume")), "numero": _primeiro(m.get("issue")),
            "paginas": _primeiro(m.get("page"))}


def registro_openalex(resposta):
    """Os dados do item no registro da OpenAlex: o autor vem em nome único
    (`display_name`), sem separação de sobrenome, e vai ao campo `name` do criador."""
    r = resposta or {}
    autores = [{"creatorType": "author", "name": a["author"]["display_name"].strip()}
               for a in r.get("authorships") or []
               if ((a.get("author") or {}).get("display_name") or "").strip()]
    biblio = r.get("biblio") or {}
    primeira, ultima = _primeiro(biblio.get("first_page")), _primeiro(biblio.get("last_page"))
    paginas = f"{primeira}-{ultima}" if primeira and ultima and ultima != primeira \
        else primeira
    ano = r.get("publication_year")
    return {"tipo": r.get("type") or "", "titulo": _primeiro(r.get("title") or
                                                             r.get("display_name")),
            "autores": autores, "ano": ano if isinstance(ano, int) else None,
            "veiculo": _primeiro(((r.get("primary_location") or {}).get("source") or {})
                                 .get("display_name")),
            "volume": _primeiro(biblio.get("volume")), "numero": _primeiro(biblio.get("issue")),
            "paginas": paginas}


REGISTRO = {CROSSREF: registro_crossref, OPENALEX: registro_openalex}


def faltam_no_registro(reg):
    """Os dados sem os quais o item não se cria: título, autor e ano."""
    return [n for n, v in (("título", reg["titulo"]), ("autor", reg["autores"]),
                           ("ano", reg["ano"])) if not v]


def item_do_registro(reg, doi, colecao):
    """(dados do item novo do Zotero, notas do relato): só os campos que o tipo admite, e só
    os preenchidos; o DOI é o do arquivo de sementes, e a coleção, a de sementes."""
    tipo = TIPOS.get(reg["tipo"], TIPO_PADRAO)
    notas = [] if reg["tipo"] in TIPOS else [
        f"tipo {reg['tipo'] or '(vazio)'!r} da fonte sem correspondente: criado como {tipo}"]
    dado = {"itemType": tipo, "title": reg["titulo"], "creators": list(reg["autores"]),
            "date": str(reg["ano"]), "DOI": doi, "collections": [colecao]}
    veiculo, *outros = CAMPOS_DO_TIPO[tipo]
    if reg["veiculo"]:
        dado[veiculo] = reg["veiculo"]
    for campo in outros:
        if reg[_DO_REGISTRO[campo]]:
            dado[campo] = reg[_DO_REGISTRO[campo]]
    for campo, chave in _DO_REGISTRO.items():
        if reg[chave] and campo not in outros:
            notas.append(f"{_NOMES[campo]} {reg[chave]!r} descartado: o tipo {tipo} não tem "
                         f"esse campo")
    return dado, notas


class Pausa:
    """A pausa entre as consultas a fonte externa de uma execução: nenhuma antes da primeira."""

    def __init__(self, segundos=PAUSA):
        self.segundos, self.feitas = segundos, 0

    def antes(self):
        if self.feitas and self.segundos:
            time.sleep(self.segundos)
        self.feitas += 1


def _resposta(ctx, fonte, doi, abrir, pausa):
    """(resposta ou None, consultada): a do cache, se há resultado registrado; senão, a da
    consulta, gravada no cache como na etapa de metadados. None é "sem registro" (404)."""
    k, r = estado(ctx, fonte, doi)
    if k == "resposta":
        return r, False
    if k == "sem registro":
        return None, False
    pausa.antes()
    status, corpo = consulta(fonte, doi, abrir)
    grava_resultado(pasta(ctx, fonte), doi, status, corpo)
    return (json.loads(corpo) if status == 200 else None), True


def registro_do_doi(ctx, doi, abrir=None, pausa=None):
    """O registro do DOI para criar o item: o do Crossref e, se ele não tem registro (404) ou
    chega sem título, autor ou ano, o da OpenAlex. Usa o resultado já registrado no cache e
    grava o da consulta. Erro diferente de 404 é FonteExterna, sem consultar a outra fonte.
    Devolve {"fonte", "registro", "faltam", "tentadas"}; sem registro completo, "fonte" é
    None e "faltam" traz o que faltou na última fonte com registro."""
    pausa = pausa or Pausa()
    tentadas, faltam = [], ["registro"]
    for fonte in (CROSSREF, OPENALEX):
        f = FONTES[fonte]
        resposta, _ = _resposta(ctx, fonte, doi, abrir, pausa)
        if resposta is None:
            tentadas.append(f"sem registro {f['na']} {f['nome']}")
            continue
        reg = REGISTRO[fonte](resposta)
        faltam = faltam_no_registro(reg)
        if not faltam:
            return {"fonte": fonte, "registro": reg, "faltam": [], "tentadas": tentadas}
        tentadas.append(f"registro {f['da']} {f['nome']} sem {', '.join(faltam)}")
    return {"fonte": None, "registro": None, "faltam": faltam, "tentadas": tentadas}
