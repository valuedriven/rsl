"""Arquivo de sementes: o esquema mínimo, a leitura, a junção com a cópia da coleção do
Zotero, a referência curta, a autoria exibida e a distribuição pelas bases.

A normalização do DOI fica em `comum.py`, de onde os demais consumidores a importam; aqui ela
é reexportada para os consumidores do arquivo de sementes."""

import re

from ..arquivos import TOMLDecodeError, le_toml
from ..erros import DadosInvalidos, ProtocoloInvalido
from ..integracoes.zotero.item import por_doi
from ..markdown import normaliza as normaliza_texto
from . import comum as C
from . import esquema as DE
from .comum import nome_arquivo, normaliza  # noqa: F401  (DOI, reexportados)
from .esquema import EXIGIDO, CampoToml, FrasePadrao, Identificador, TabelaToml
from .fontes import T_F_BASES
from .questoes import T_Q_FACETAS

# O caminho do arquivo vem do config.toml (`[protocolo] sementes`), não da gramática.
A = DE.SEMENTES

I_SE = Identificador("se", A, None, "SE", descricao="id fora da sequência reprova")

TT_SEMENTES = TabelaToml(
    "sementes", A, "sementes",
    descricao="TOML inválido, tabela ausente ou vazia e campo desconhecido reprovam, "
              "nomeando a semente e o campo")


def _campo(chave, tipo_valor, descricao, exigencia=EXIGIDO):
    return CampoToml(f"sementes.{chave}", A, TT_SEMENTES, chave, tipo_valor,
                     exigencia=exigencia, descricao=descricao)


_OPC = "campo opcional: ausente equivale a vazio; presente e de outro tipo, reprova"
# Esquema mínimo: o controle e o juízo do pesquisador. Os dados bibliográficos, o resumo e as
# palavras-chave vêm do item da cópia da coleção do Zotero (`[temporarios] zotero`), ligado pelo
# DOI; os campos bibliográficos, `facetas` e `veiculo_conferido` reprovam como desconhecidos.
C_ID = _campo("id", "texto", f"ausente, de outro tipo, fora da forma {I_SE.prefixo}n, "
                             "repetido ou fora da sequência a partir do primeiro, sem lacuna, "
                             "reprova")
C_DOI = _campo("doi", "texto", "liga a semente ao item da cópia da coleção do Zotero "
                               "(`[temporarios] zotero`); ausente, vazio, fora da forma 10.x/… ou "
                               "repetido (sem distinção de caixa) reprova")
C_REFERENCIA_CURTA = _campo(
    "referencia_curta", "texto",
    "identificação legível, `<sobrenome do primeiro autor> <ano>: <início do título>`, conferida "
    "contra o item do Zotero por `protocolo validar --sementes`; ausente reprova a leitura")
# Aferição.
C_BASES = _campo("bases", "lista de textos",
                 "siglas das bases que indexam a semente (indexação, não recuperação); "
                 "lista vazia, base que não é sigla da tabela de bases do protocolo (grafia "
                 "exata) e base repetida reprovam")
# Juízo e conferência do pesquisador.
C_ALINHAMENTO = _campo(
    "alinhamento_facetas", "tabela de textos",
    "tabela embutida { FCTn = \"frase\" }: por que a semente se alinha a cada faceta, juízo "
    "do pesquisador; chave fora da tabela de facetas ou frase vazia reprova; ausente ou vazia "
    "vira pendência", DE.OPCIONAL)
C_VERIFICACAO = _campo("verificacao", "booleano",
                       "true: o pesquisador declara conferidos os dados bibliográficos do item "
                       "no Zotero; false ou ausente: conferência pendente (`pendencias "
                       "mostrar`); texto ou outro tipo reprova", DE.OPCIONAL)
# `nota`: só informação relativa à revisão sistemática (limitação da semente para o teste ou
# pendência específica dela); não guarda dado bibliográfico, que fica no Zotero, nem o
# conteúdo do estudo, que vai ao alinhamento, nem registro de conferência ou de decisão.
C_NOTA = _campo("nota", "texto", _OPC, DE.OPCIONAL)
# Campos bibliográficos: lidos do item do Zotero, nunca do arquivo.
BIBLIOGRAFICOS = ("autores", "ano", "titulo", "veiculo", "volume", "numero", "paginas")

F_DOI = FrasePadrao("doi", A, None, "10.<prefixo>/<sufixo>  (no campo doi, sem `DOI:` nem "
                                    "URL)",
                    r"^10\.\d{4,9}/\S+$", exigencia=DE.OPCIONAL,
                    descricao="doi presente fora da forma reprova")


# ------------------------------------------------------------------------ leitura
def _semente_invalida(elemento, ident, detalhe):
    return ProtocoloInvalido(elemento, f"semente {ident}: {detalhe}")


def _lista_de_siglas(item, campo, ident, admitidas, rotulo_tabela, vazia_reprova):
    """Lista de siglas sem espaço sobrando: cada uma da tabela (grafia exata), sem
    repetição."""
    valores = [x.strip() for x in item.get(campo.chave, [])]
    if vazia_reprova and not valores:
        raise _semente_invalida(campo, ident, f"campo '{campo.chave}' vazio: semente sem "
                                              f"base")
    fora = [x for x in valores if x not in admitidas]
    if fora:
        raise _semente_invalida(campo, ident, f"{campo.chave} {fora} não é sigla da "
                                              f"{rotulo_tabela} {list(admitidas)}")
    if len(set(valores)) != len(valores):
        raise _semente_invalida(campo, ident, f"{campo.chave} com repetição {valores}")
    return valores


def sementes(texto, siglas, facetas_, locais):
    """Sementes do arquivo de sementes (TOML), campo a campo, no esquema mínimo.

    O esquema é o da gramática (`TT_SEMENTES` e os seus campos): campo exigido ausente,
    campo de outro tipo ou campo desconhecido — inclusive os bibliográficos —
    reprova, nomeando a semente e o campo. Cada base citada tem de ser sigla da tabela de
    bases, e cada faceta do alinhamento, `FCTn` da tabela de facetas; o `id`, em sequência a
    partir do primeiro; o DOI, na forma e sem repetição. Os dados bibliográficos vêm depois, da
    cópia da coleção do Zotero (`junta_zotero`). Campo opcional ausente vale vazio.
    """
    T = TT_SEMENTES
    campos = {c.chave: c for c in T.campos}
    try:
        dado = le_toml(texto)
    except TOMLDecodeError as e:
        raise ProtocoloInvalido(T, f"não é TOML válido: {e}") from None
    fora = sorted(set(dado) - {T.chave})
    if fora:
        raise ProtocoloInvalido(T, f"chave fora do esquema no arquivo: {fora}")
    itens = dado.get(T.chave)
    if not isinstance(itens, list) or not itens or not all(isinstance(x, dict)
                                                         for x in itens):
        raise ProtocoloInvalido(T, f"tabela [[{T.chave}]] ausente ou vazia")
    locais["semente"] = {}
    estudos, vistos, dois = [], set(), {}
    for k, item in enumerate(itens, 1):
        bruto = item.get(C_ID.chave)
        ident = bruto if isinstance(bruto, str) and bruto.strip() else f"nº {k}"
        desconhecidos = sorted(set(item) - set(campos))
        if desconhecidos:
            raise _semente_invalida(T, ident, f"campo desconhecido {desconhecidos}; campos "
                                              f"do esquema {list(campos)}")
        for c in T.campos:
            if c.chave not in item:
                if c.exigido:
                    raise _semente_invalida(c, ident, f"falta o campo '{c.chave}'")
                continue
            if not c.aceita(item[c.chave]):
                raise _semente_invalida(c, ident, f"campo '{c.chave}' não é "
                                                  f"{c.tipo_valor}: {item[c.chave]!r}")
        ident = item[C_ID.chave].strip()
        if not I_SE.casa(ident):
            raise _semente_invalida(I_SE, ident, f"campo '{C_ID.chave}' fora da forma "
                                                 f"{I_SE.prefixo}n")
        if ident in vistos:
            raise _semente_invalida(C_ID, ident, f"campo '{C_ID.chave}' repetido")
        vistos.add(ident)
        e = {"id": ident}
        for c in T.campos:
            if c is C_ID:
                continue
            vazio = {"lista de textos": [], "booleano": False,
                     "tabela de textos": {}}.get(c.tipo_valor, "")
            valor = item.get(c.chave, vazio)
            e[c.chave] = valor.strip() if isinstance(valor, str) else valor
        if not e[C_REFERENCIA_CURTA.chave]:
            raise _semente_invalida(C_REFERENCIA_CURTA, ident,
                                    f"campo '{C_REFERENCIA_CURTA.chave}' vazio")
        if not e[C_DOI.chave]:
            raise _semente_invalida(C_DOI, ident, f"campo '{C_DOI.chave}' vazio")
        if not F_DOI.padrao.match(e[C_DOI.chave]):
            raise _semente_invalida(F_DOI, ident, f"campo '{C_DOI.chave}' "
                                                  f"{e[C_DOI.chave]!r} fora da forma "
                                                  f"{F_DOI.texto.split()[0]}")
        e[C_BASES.chave] = _lista_de_siglas(item, C_BASES, ident, siglas,
                                            T_F_BASES.rotulo, vazia_reprova=True)
        normalizado = C.normaliza(e[C_DOI.chave])
        if normalizado in dois:
            raise _semente_invalida(C_DOI, ident, f"campo '{C_DOI.chave}' repetido: "
                                                  f"{e[C_DOI.chave]!r} já é de "
                                                  f"{dois[normalizado]}")
        dois[normalizado] = ident
        alinhamento = {}
        for fid, frase in (item.get(C_ALINHAMENTO.chave) or {}).items():
            if fid.strip() not in facetas_:
                raise _semente_invalida(C_ALINHAMENTO, ident,
                                        f"{C_ALINHAMENTO.chave}: {fid!r} não é faceta da "
                                        f"{T_Q_FACETAS.rotulo} {list(facetas_)}")
            if not frase.strip():
                raise _semente_invalida(C_ALINHAMENTO, ident,
                                        f"{C_ALINHAMENTO.chave}: frase vazia em {fid}")
            alinhamento[fid.strip()] = frase.strip()
        e[C_ALINHAMENTO.chave] = alinhamento
        estudos.append(e)
        locais["semente"][ident] = k - 1
    C.numeracao([e["id"] for e in estudos], I_SE, "sementes", A)
    return estudos


def junta_zotero(estudos, doc):
    """Junta cada semente ao item da cópia da coleção com o mesmo DOI (caixa baixa, sem
    prefixo de URL), trazendo `resumo` e `palavras_chave` do item, e os campos do item em
    `zotero`, e os dados bibliográficos — autores, ano, título, veículo, volume, número e
    páginas —, sem transcrição: o dicionário de saída é o mesmo de antes, com outra origem.
    DOI sem item, ou com mais de um, e item sem título, sem autor ou sem ano reprovam com
    DADOS, nomeando a semente, o DOI, o item e `sementes sincronizar --gravar`. Devolve os itens da cópia
    cujo DOI não está no arquivo de sementes."""
    from ..integracoes.zotero.copia import CMD_COPIAR                # noqa: PLC0415
    indice = por_doi(doc)
    for e in estudos:
        chave = C.normaliza(e["doi"])
        itens = indice.get(chave) or []
        if len(itens) != 1:
            motivo = ("nenhum item da cópia da coleção tem esse DOI" if not itens
                      else f"{len(itens)} itens da cópia da coleção têm esse DOI")
            raise DadosInvalidos(f"semente {e['id']}: DOI {e['doi']} — {motivo}; acertar o "
                                 f"DOI no arquivo de sementes ou no Zotero e rodar  "
                                 f"{CMD_COPIAR}")
        z = itens[0]
        faltam = [n for n, v in (("título", z["titulo"]), ("autor", z["autores"]),
                                 ("ano", z["ano"])) if not v]
        if faltam:
            raise DadosInvalidos(f"semente {e['id']}: o item {z['chave_item']} do Zotero "
                                 f"(DOI {e['doi']}) está sem {', '.join(faltam)}; completar o "
                                 f"item no Zotero e rodar  {CMD_COPIAR}")
        e["zotero"] = z
        for campo in BIBLIOGRAFICOS:
            e[campo] = list(z[campo]) if isinstance(z[campo], list) else z[campo]
        e["resumo"] = z["resumo"]
        e["palavras_chave"] = list(z["palavras_chave"])
        e["chave"] = f"{z['autores'][0].split(',')[0].strip()} {z['ano']}"
    dois = {C.normaliza(e["doi"]) for e in estudos}
    return [c for k, cs in indice.items() if k not in dois for c in cs]


PALAVRAS_REFERENCIA_CURTA = 8
# Regra do et al.: com quatro ou mais autores, a autoria se abrevia ao primeiro autor seguido
# de "et al.", na exibição e no registro do arquivo de sementes.
ET_AL_MINIMO = 4
_ET_AL = re.compile(r"\s*,?\s*et\s+al\.?\s*$", re.IGNORECASE)


def abrevia_autoria(autores):
    """(sobrenomes, et_al): os sobrenomes registrados e se a lista termina abreviada por
    "et al." (o último autor registrado traz a marca)."""
    nomes = list(autores or [])
    et_al = bool(nomes) and bool(_ET_AL.search(nomes[-1]))
    if et_al:
        nomes[-1] = _ET_AL.sub("", nomes[-1])
    return [n.split(",")[0].strip() for n in nomes if n.strip()], et_al


def autoria_exibida(autores):
    """Autoria abreviada pela regra do et al.: até três autores, todos; quatro ou mais, ou a
    lista já abreviada, o primeiro seguido de "et al."."""
    nomes, et_al = abrevia_autoria(autores)
    if et_al or len(nomes) >= ET_AL_MINIMO:
        return f"{nomes[0]} et al."
    if len(nomes) <= 2:
        return " & ".join(nomes)
    return f"{', '.join(nomes[:-1])} & {nomes[-1]}"


def referencia_curta_sugerida(z):
    """`<sobrenome do primeiro autor> <ano>: <primeiras palavras do título>`, do item do
    Zotero; reticências quando o título continua."""
    sobrenome = (z["autores"][0].split(",")[0].strip() if z["autores"] else "")
    palavras = z["titulo"].split()
    inicio = " ".join(palavras[:PALAVRAS_REFERENCIA_CURTA]).rstrip(" .,:;")
    return (f"{sobrenome} {z['ano']}: {inicio}"
            f"{'…' if len(palavras) > PALAVRAS_REFERENCIA_CURTA else ''}")


def confere_referencia_curta(e):
    """Motivo da divergência entre `referencia_curta` e o item do Zotero; None se confere
    ou se o campo está ausente. O ano é o do item; o resto se compara sem acento, caixa nem
    pontuação; o título abreviado
    é o começo do título do item, por palavras inteiras; reticências finais são aceitas."""
    rc = e.get(C_REFERENCIA_CURTA.chave) or ""
    if not rc:
        return None
    z = e["zotero"]
    autoria, _, titulo = rc.partition(":")
    m = re.fullmatch(r"(.+?)\s+(\d{4})", autoria.strip())
    if not _ or not m:
        return "fora da forma `<sobrenome> <ano>: <início do título>`"
    sobrenome, ano = m.group(1), int(m.group(2))
    titulo = titulo.strip()
    titulo = re.sub(r"(?:…|\.\.\.)$", "", titulo).strip()
    primeiro = z["autores"][0].split(",")[0] if z["autores"] else ""
    if normaliza_texto(sobrenome) != normaliza_texto(primeiro):
        return f"o sobrenome {sobrenome!r} não é o do primeiro autor do item ({primeiro!r})"
    if ano != z["ano"]:
        return f"o ano {ano} não é o do item ({z['ano']})"
    abreviado, completo = (normaliza_texto(titulo).split(),
                          normaliza_texto(z["titulo"]).split())
    if not abreviado or completo[:len(abreviado)] != abreviado:
        return "o título abreviado não é o começo do título do item"
    return None


def referencia(e):
    """A semente como referência legível, montada dos campos na ordem autores, ano, título,
    veículo, volume, número, páginas e DOI; campo vazio não deixa marcador. É exibição:
    não se grava."""
    partes = [f"{'; '.join(e['autores'])} ({e['ano']}). {e['titulo']}. {e['veiculo']}"]
    for campo, marca in (("volume", "v. "), ("numero", "n. "), ("paginas", "p. ")):
        if e.get(campo):
            partes.append(f"{marca}{e[campo]}")
    texto = ", ".join(partes) + "."
    if e.get("doi"):
        texto += f" DOI: {e['doi']}"
    return texto


def distribuicao(estudos, siglas):
    """Distribuição das sementes pelas bases, calculada do arquivo de sementes.

    Não confere prosa. `por_base` conta incidências: a semente indexada em duas bases conta
    nas duas, como manda a leitura do conjunto-semente.
    """
    por_base = {b: 0 for b in siglas}
    for e in estudos:
        for b in e["bases"]:
            por_base[b] += 1
    multi = sum(1 for e in estudos if len(e["bases"]) > 1)
    return {
        "por_base": por_base, "incidencias": sum(por_base.values()),
        "registros": len(estudos), "em_mais_de_uma_base": multi,
        "em_uma_so": len(estudos) - multi,
    }


