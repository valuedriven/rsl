"""Leitores das exportações das bases: RIS, texto plano da Web of Science, MEDLINE (`.nbib`,
do ERIC), CSV e TSV."""

import csv
import pathlib
import re

# Separador entre valores de um mesmo campo (várias palavras-chave, várias colunas de
# palavras-chave): o casamento local o usa para não casar termo através de dois valores.
SEPARADOR_VALORES = "; "
# Campos em que uma repetição de tag é um valor novo, e não a continuação do mesmo valor.
# A continuação (linha indentada) sempre se une com espaço.
MULTIVALORADOS = {"palavras_chave"}

CAMPOS = ("titulo", "resumo", "palavras_chave", "ano", "doi", "id_base", "autores", "fonte")
# Campos lidos para a anatomia da perda (ano, idioma e tipo documental da semente
# filtrada). Não entram nas saídas da derivação, que usam `CAMPOS`.
EXTRAS = ("idioma", "tipo")


def vazio():
    return {k: "" for k in CAMPOS + EXTRAS}


# Códigos de tipo RIS que designam o mesmo tipo documental, na forma canônica: a conferência
# é `CPAPER` na WoS e `CONF` na Scopus e no Zotero; o capítulo é `CHAP` na WoS e no Zotero, e a
# Scopus exporta o rótulo interno não traduzido.
TIPOS_RIS = {"CONF": "CPAPER", "label.ris.referenceType.BOOK_CHAPTER": "CHAP"}
# Campos em que só vale o primeiro valor: o item do Zotero guarda um só DOI, e a chave de
# deduplicação se calcula dele.
PRIMEIRO_VALOR = {"doi"}


def le_ris(texto):
    """Registros RIS. O BOM inicial não esconde a primeira tag; `A1` são autores, como `AU`;
    `C3` (título dos anais, na exportação do Zotero) é a fonte, como `JO` e `T2`; só o primeiro
    `DO` vale; o tipo sai na forma canônica de `TIPOS_RIS`."""
    regs, atual = [], vazio()
    mapa = {"TI": "titulo", "T1": "titulo", "AB": "resumo", "N2": "resumo",
            "KW": "palavras_chave", "PY": "ano", "Y1": "ano", "DO": "doi",
            "AU": "autores", "A1": "autores", "JO": "fonte", "T2": "fonte", "C3": "fonte",
            "ID": "id_base", "LA": "idioma", "TY": "tipo"}
    for linha in texto.lstrip("\ufeff").splitlines():
        m = re.match(r"^([A-Z][A-Z0-9])\s+-\s?(.*)$", linha)
        if not m:
            continue
        tag, val = m.group(1), m.group(2).strip()
        if tag == "ER":
            if atual["titulo"]:
                regs.append(atual)
            atual = vazio()
        elif tag in mapa:
            campo = mapa[tag]
            if campo == "tipo":
                val = TIPOS_RIS.get(val, val)
            if atual[campo] and campo in PRIMEIRO_VALOR:
                continue
            atual[campo] = (atual[campo] + SEPARADOR_VALORES + val).strip(SEPARADOR_VALORES) \
                if atual[campo] else val
    if atual["titulo"]:
        regs.append(atual)
    return regs


def le_wos_txt(texto):
    """Exportação 'Plain text' da Web of Science: campos de duas letras."""
    regs, atual, tag = [], vazio(), None
    mapa = {"TI": "titulo", "AB": "resumo", "DE": "palavras_chave", "ID": "palavras_chave",
            "PY": "ano", "DI": "doi", "AF": "autores", "AU": "autores", "SO": "fonte",
            "UT": "id_base", "LA": "idioma", "DT": "tipo"}
    for linha in texto.splitlines():
        if linha.startswith("ER"):
            if atual["titulo"]:
                regs.append(atual)
            atual, tag = vazio(), None
            continue
        m = re.match(r"^([A-Z0-9]{2}) (.*)$", linha)
        if m:
            tag, val = m.group(1), m.group(2).strip()
            continua = False
        elif linha.startswith("   ") and tag:
            val = linha.strip()
            continua = True
        else:
            continue
        if tag in mapa:
            campo = mapa[tag]
            if not atual[campo]:
                atual[campo] = val
            else:
                # Tag repetida de campo multivalorado são valores distintos (`DE learning`
                # seguido de `DE context awareness`); a continuação é o mesmo valor.
                separador = (" " if continua or campo not in MULTIVALORADOS
                             else SEPARADOR_VALORES)
                atual[campo] += separador + val
    if atual["titulo"]:
        regs.append(atual)
    return regs


# Tipo documental do ERIC (`PT`) na forma canônica do RIS: o artigo vale sobre qualquer outro
# `PT` do registro; senão, o primeiro reconhecido, pelo prefixo.
PT_ARTIGO = "Journal Articles"
PT_TIPOS = (("Speeches/Meeting Papers", "CPAPER"), ("Collected Works - Proceedings", "CPAPER"),
            ("Books", "BOOK"), ("Dissertations/Theses", "THES"), ("Reports", "RPRT"))
_PREFIXO_DOI = re.compile(r"^(?:https?://)?(?:dx\.)?(?:doi\.org/)", re.I)


def _tipo_nbib(tipos):
    if PT_ARTIGO in tipos:
        return "JOUR"
    for pt in tipos:
        for prefixo, tipo in PT_TIPOS:
            if pt == prefixo or pt.startswith(prefixo + " "):
                return tipo
    return ""


def le_nbib(texto):
    """Exportação MEDLINE (`.nbib`) do ERIC: tag de duas a quatro letras, hífen e valor; a
    linha indentada continua o valor anterior; o registro começa em `OWN` ou depois de linha
    em branco. `OT` são as palavras-chave, um valor por tag; o DOI sai de `AID` sem o
    prefixo de URL, e o valor que não é DOI não conta; o ano é o último de quatro dígitos
    (19xx ou 20xx) de `DP`; o tipo é o canônico de `PT` (`_tipo_nbib`)."""
    mapa = {"TI": "titulo", "AB": "resumo", "OT": "palavras_chave", "AU": "autores",
            "DP": "ano", "JT": "fonte", "AID": "doi", "OID": "id_base", "LA": "idioma"}
    regs, atual, tipos, campo = [], vazio(), [], None

    def fecha():
        if atual["titulo"]:
            atual["tipo"] = _tipo_nbib(tipos)
            regs.append(atual)

    for linha in texto.lstrip("\ufeff").splitlines():
        if not linha.strip():
            fecha()
            atual, tipos, campo = vazio(), [], None
            continue
        m = re.match(r"^([A-Z]{2,4})\s*-\s?(.*)$", linha)
        if m is None:
            if linha[:1].isspace() and campo:
                atual[campo] = (atual[campo] + " " + linha.strip()).strip()
            continue
        tag, val = m.group(1), m.group(2).strip()
        if tag == "OWN" and (atual["titulo"] or tipos):
            fecha()
            atual, tipos = vazio(), []
        campo = None
        if tag == "PT":
            tipos.append(val)
            continue
        if tag not in mapa:
            continue
        campo = mapa[tag]
        if campo == "doi":
            if not _PREFIXO_DOI.match(val) and not val.startswith("10."):
                campo = None
                continue
            val = _PREFIXO_DOI.sub("", val)
        elif campo == "ano":
            # O ERIC põe às vezes o número do artigo antes do ano (`e12809 2024`): vale o
            # último ano de quatro dígitos isolado, não os primeiros dígitos.
            anos = re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)", val)
            val = anos[-1] if anos else ""
        if atual[campo] and campo in PRIMEIRO_VALOR | {"ano"}:
            campo = None
            continue
        atual[campo] = atual[campo] + SEPARADOR_VALORES + val if atual[campo] else val
    fecha()
    return regs


ALIAS = {
    "titulo": ("title", "article title", "titulo", "título", "ti"),
    "resumo": ("abstract", "resumo", "ab"),
    "palavras_chave": ("author keywords", "keywords", "palavras-chave", "index keywords",
                       "keywords plus", "de", "id"),
    "ano": ("publication year", "year", "ano", "py"),
    "doi": ("doi", "di"),
    "id_base": ("ut (unique wos id)", "ut", "eid", "accession number", "id"),
    "autores": ("authors", "author full names", "autores", "af", "au"),
    "fonte": ("source title", "journal", "fonte", "so"),
    "idioma": ("language", "idioma", "la"),
    "tipo": ("document type", "tipo documental", "tipo", "dt"),
}


def le_tabela(caminho, delim):
    regs = []
    with open(caminho, encoding="utf-8-sig", newline="") as fh:
        leitor = csv.DictReader(fh, delimiter=delim)
        cols = {(c or "").strip().lower(): c for c in (leitor.fieldnames or [])}
        casa = {}
        for campo, nomes in ALIAS.items():
            for n in nomes:
                if n in cols:
                    casa.setdefault(campo, []).append(cols[n])
        for linha in leitor:
            r = vazio()
            for campo, origens in casa.items():
                r[campo] = SEPARADOR_VALORES.join(str(linha.get(o) or "").strip()
                                     for o in origens if linha.get(o))
            if r["titulo"]:
                regs.append(r)
    return regs


def ris_de(regs):
    """Os registros na forma RIS, para o cache de uma execução sem exportação RIS original.

    Só os campos que o leitor lê; tag repetida para autores e palavras-chave. O tipo entra na
    forma canônica de `TIPOS_RIS`, que `le_ris` reconhece."""
    linhas = []
    for r in regs:
        linhas.append(f"TY  - {r.get('tipo') or 'JOUR'}")
        for tag, campo in (("TI", "titulo"), ("AB", "resumo")):
            if (r.get(campo) or "").strip():
                linhas.append(f"{tag}  - {r[campo].strip()}")
        for valor in (r.get("palavras_chave") or "").split(SEPARADOR_VALORES):
            if valor.strip():
                linhas.append(f"KW  - {valor.strip()}")
        for tag, campo in (("PY", "ano"), ("DO", "doi"), ("JO", "fonte"), ("LA", "idioma")):
            if (r.get(campo) or "").strip():
                linhas.append(f"{tag}  - {r[campo].strip()}")
        for valor in (r.get("autores") or "").split(SEPARADOR_VALORES):
            if valor.strip():
                linhas.append(f"AU  - {valor.strip()}")
        linhas.append("ER  - ")
    return "\n".join(linhas) + ("\n" if linhas else "")


def le_arquivo(caminho, memo=None):
    """Registros de uma exportação; com `memo`, o resultado por caminho, tamanho e mtime.

    O conteúdo lido é o da chave: reescrever o arquivo muda tamanho ou mtime e o cálculo lê
    o conteúdo novo. Os registros devolvidos são cópias, porque `coleta` os marca e os
    recorta; o cache guarda a leitura, não o estado do chamador."""
    caminho = pathlib.Path(caminho)
    if memo is None:
        return _le_arquivo(caminho)
    try:
        estado = caminho.stat()
    except OSError:
        return _le_arquivo(caminho)
    chave = (str(caminho), estado.st_size, estado.st_mtime_ns)
    guardados = memo.pega("exportacao", chave, lambda: _le_arquivo(caminho))
    return [dict(r) for r in guardados]


def _le_arquivo(caminho):
    ext = caminho.suffix.lower()
    if ext == ".ris":
        return le_ris(caminho.read_text(encoding="utf-8", errors="replace"))
    if ext == ".nbib":
        return le_nbib(caminho.read_text(encoding="utf-8", errors="replace"))
    if ext == ".csv":
        return le_tabela(caminho, ",")
    if ext in (".tsv", ".tab"):
        return le_tabela(caminho, "\t")
    if ext == ".txt":
        texto = caminho.read_text(encoding="utf-8", errors="replace")
        if re.search(r"^(PT|FN|VR) ", texto, re.M):
            return le_wos_txt(texto)
        if "\t" in texto.splitlines()[0]:
            return le_tabela(caminho, "\t")
        return le_ris(texto)
    return []
