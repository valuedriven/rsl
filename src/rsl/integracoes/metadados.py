"""Consulta a OpenAlex e ao Crossref por DOI: o pedido, a leitura das respostas e o cache das
respostas brutas por DOI, a pausa entre as consultas e o registro do DOI.

Acesso (AGENTS.md §9): sem e-mail nem identificação pessoal (agente de usuário genérico);
uma consulta por vez, com pausa; qualquer resposta que não 200 ou 404, corpo fora de JSON ou
erro de rede interrompe as consultas restantes, sem nova tentativa e sem outra rota. O
Crossref não é acionado automaticamente depois de erro da OpenAlex: é execução à parte,
pedida como etapa seguinte.

Cada resposta 200 se grava bruta no cache `[temporarios] metadados`/<fonte>/<DOI
normalizado>.json, dentro da pasta de temporários (fora do controle de versão), com a data e
hora da consulta no arquivo `<DOI normalizado>.consulta` ao lado; o 404 deixa o marcador
`<DOI normalizado>.404`, com a data e hora, para que "sem registro" não se confunda com "não
consultada" nem com "consulta interrompida". O nome vem do DOI, não do `id`. A resposta gravada
é lida antes de qualquer consulta, nos dois modos, e não é tida como obsoleta: renová-la é
apagar a resposta e consultar de novo. Resposta sem o `.consulta` continua aceita, com a data
desconhecida.

As palavras-chave da OpenAlex são atribuídas por ela: não são as do autor nem as da base. O
Crossref só traz resumo quando a editora o deposita, e não traz palavras-chave.
"""

import datetime
import html
import json
import pathlib
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from ..dominio.comum import nome_arquivo, normaliza
from .. import cache
from ..arquivos import grava
from ..erros import FonteExterna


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


def pasta(ctx, fonte=OPENALEX):
    """Subpasta da fonte no cache `[temporarios] metadados`."""
    return cache.pasta_dos_metadados(ctx.config) / FONTES[fonte]["subpasta"]


def marcador(nome_json):
    """Nome do marcador de 404 correspondente ao nome da resposta."""
    return nome_json[:-len(".json")] + ".404"


# O arquivo `<nome>.consulta`, ao lado da resposta, guarda a data e hora da consulta, no molde
# do `.404`. A resposta continua bruta; sem o arquivo, a data é desconhecida (resposta gravada
# antes desta exigência).
SUFIXO_CONSULTA = ".consulta"


def arquivo_da_consulta(resposta):
    """O arquivo `<nome>.consulta` ao lado da resposta (um `Path`)."""
    resposta = pathlib.Path(resposta)
    return resposta.with_name(resposta.name[:-len(".json")] + SUFIXO_CONSULTA)


def data_da_consulta(resposta):
    """A data e hora da consulta gravada ao lado da resposta, ou "" quando o arquivo não
    existe ou está ilegível: data desconhecida, e a resposta continua aceita."""
    try:
        return arquivo_da_consulta(resposta).read_text(encoding="utf-8").strip()
    except (OSError, UnicodeDecodeError):
        return ""


def consulta(fonte, doi, abrir=None):
    """(status, corpo) da consulta de um DOI: 200 ou 404; o resto é FonteExterna."""
    f = FONTES[fonte]
    url = f["url"].format(doi=urllib.parse.quote(normaliza(doi), safe="/"))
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


def estado(ctx, fonte, doi):
    """O que está gravado para o DOI na fonte: ("resposta", dict), ("sem registro", None) ou
    ("não consultada", None) — esta cobre a consulta interrompida."""
    arq = cache.caminho_da_resposta(ctx.config, fonte, doi)
    if arq.exists():
        return "resposta", json.loads(arq.read_text(encoding="utf-8"))
    if (arq.parent / marcador(arq.name)).exists():
        return "sem registro", None
    return "não consultada", None


def respostas_gravadas(ctx, dois):
    """{DOI: {"resumo", "fonte_resumo", "palavras_chave", "idioma", "consultado_em"}} do que
    está gravado no cache: o resumo da OpenAlex ou, na falta dele, o do Crossref; as
    palavras-chave e o idioma, só da OpenAlex; `consultado_em`, a data e hora da consulta que
    gravou a resposta usada, ou "" quando desconhecida (resposta sem o arquivo `.consulta`).
    Só os DOIs com alguma resposta."""
    saida = {}
    for d in dois:
        k_oa, r_oa = estado(ctx, OPENALEX, d)
        k_cr, r_cr = estado(ctx, CROSSREF, d)
        if k_oa != "resposta" and k_cr != "resposta":
            continue
        item = {}
        resumo_oa, resumo_cr = resumo_openalex(r_oa), resumo_crossref(r_cr)
        arq_oa = cache.caminho_da_resposta(ctx.config, OPENALEX, d)
        arq_cr = cache.caminho_da_resposta(ctx.config, CROSSREF, d)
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
            usada = arq_oa if (resumo_oa or k_oa == "resposta") else arq_cr
            item["consultado_em"] = data_da_consulta(usada)
            saida[normaliza(d)] = item
    return saida


def grava_resultado(destino, doi, status, corpo):
    """Grava no cache da fonte o resultado de uma consulta: a resposta 200, bruta, pelo nome
    do DOI (e apaga o marcador de 404) com a data e hora da consulta no arquivo
    `<nome>.consulta` ao lado, ou o marcador de 404, com a data e hora. Devolve o arquivo
    gravado."""
    destino.mkdir(parents=True, exist_ok=True)
    nome = nome_arquivo(doi)
    agora = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    if status == 404:
        alvo = destino / marcador(nome)
        grava(alvo, f"HTTP 404 em {agora}\n")
        return alvo
    alvo = destino / nome
    grava(alvo, corpo)
    grava(arquivo_da_consulta(alvo), f"{agora}\n")
    (destino / marcador(nome)).unlink(missing_ok=True)
    return alvo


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


class Metadados:
    """O adapter HTTP da consulta por DOI. `abrir` substitui `urllib.request.urlopen`: é por
    ele que o adapter em memória (`memoria.py`) responde no lugar da rede."""

    def __init__(self, abrir=None):
        self._abrir = abrir

    def consulta(self, fonte, doi):
        """(status, corpo) da consulta de um DOI: 200 ou 404; o resto é FonteExterna."""
        return consulta(fonte, doi, self._abrir)


class Pausa:
    """A pausa entre as consultas a fonte externa de uma execução: nenhuma antes da primeira."""

    def __init__(self, segundos=PAUSA):
        self.segundos, self.feitas = segundos, 0

    def antes(self):
        if self.feitas and self.segundos:
            time.sleep(self.segundos)
        self.feitas += 1


def _resposta(ctx, fonte, doi, pausa):
    """(resposta ou None, consultada): a do cache, se há resultado registrado; senão, a da
    consulta, gravada no cache como na etapa de metadados. None é "sem registro" (404)."""
    k, r = estado(ctx, fonte, doi)
    if k == "resposta":
        return r, False
    if k == "sem registro":
        return None, False
    pausa.antes()
    status, corpo = ctx.integracoes.metadados.consulta(fonte, doi)
    grava_resultado(pasta(ctx, fonte), doi, status, corpo)
    return (json.loads(corpo) if status == 200 else None), True


def registro_do_doi(ctx, doi, pausa=None):
    """O registro do DOI para criar o item: o do Crossref e, se ele não tem registro (404) ou
    chega sem título, autor ou ano, o da OpenAlex. Usa o resultado já registrado no cache e
    grava o da consulta. Erro diferente de 404 é FonteExterna, sem consultar a outra fonte.
    Devolve {"fonte", "registro", "faltam", "tentadas"}; sem registro completo, "fonte" é
    None e "faltam" traz o que faltou na última fonte com registro."""
    pausa = pausa or Pausa()
    tentadas, faltam = [], ["registro"]
    for fonte in (CROSSREF, OPENALEX):
        f = FONTES[fonte]
        resposta, _ = _resposta(ctx, fonte, doi, pausa)
        if resposta is None:
            tentadas.append(f"sem registro {f['na']} {f['nome']}")
            continue
        reg = REGISTRO[fonte](resposta)
        faltam = faltam_no_registro(reg)
        if not faltam:
            return {"fonte": fonte, "registro": reg, "faltam": [], "tentadas": tentadas}
        tentadas.append(f"registro {f['da']} {f['nome']} sem {', '.join(faltam)}")
    return {"fonte": None, "registro": None, "faltam": faltam, "tentadas": tentadas}
