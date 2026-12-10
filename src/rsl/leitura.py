"""Leitura do protocolo: questões, facetas, quadro, instrumentos, strings, expressões,
critérios, fontes e sementes.

O protocolo (os arquivos TOML de `[protocolo]` do config.toml, ou o Markdown pelo leitor que permanece) é a fonte única desses valores. Parâmetros
estruturais — composição das expressões, instrumentos, bases, conjunto-semente e idiomas do
quadro — vêm só do protocolo: ausência ou valor inválido reprova. Os demais têm padrão no
config.toml; o que o protocolo declara prevalece, e trecho presente e ilegível reprova, sem
cair no padrão. A forma exigida está em `gramatica.py`.

Cada leitor registra em `d["locais"]` a linha (índice em `texto.split("\\n")`) de onde leu
cada valor: é dela que o autoteste gera as cópias defeituosas.
"""

import re
import urllib.parse

from . import doi as _doi
from . import gramatica as G
from .erros import DadosInvalidos, ProtocoloInvalido
from .dominio.comum import (ORIGEM_PROTOCOLO, _estrutural, _parametro,
                            numeracao, origem_padrao, percentual, sem_repeticao)
from .integracoes.zotero.copia import CMD_COPIAR
from .integracoes.zotero.item import por_doi
from .markdown import desescapa, normaliza
from .arquivos import TOMLDecodeError, le_toml

LINHAS = tuple(r.interno for r in G.LINHAS_CT)




# ------------------------------------------------------------------------ parâmetros










# ------------------------------------------------------------------------ questões


# ------------------------------------------------------------------------- facetas












def lingua_nativa(idiomas):
    """A língua nativa: o primeiro idioma do primeiro quadro, que fixa a ordem do projeto.
    Vale pelo nome, e não pela posição da coluna em cada QT."""
    return idiomas[0]




# -------------------------------------------------------------------- instrumentos


def endereco(instrumento, idioma):
    """Endereço resolvido do instrumento no idioma: o `Caminho` com `{idioma}` trocado."""
    return instrumento["caminho"].replace(G.MARCADOR_IDIOMA, idioma)


def instrumentos_do_termo(d, fid, idioma):
    """Instrumentos em que se valida um termo da faceta `fid` no `idioma`, cada um com o
    endereço resolvido para esse idioma (`endereco`)."""
    return [{**i, "endereco": endereco(i, idioma)}
            for i in d["instrumentos_por_faceta"][fid] if idioma in i["idiomas"]]


# ------------------------------------------------------------------------- strings


# ---------------------------------------------------------------------- expressões
def grupos_de_composicao(comb, ident):
    """Composição na forma estrita `STRa AND STRb AND (STRc OR STRd)`.

    A forma devolvida é uma lista de grupos; todo grupo tem de ser satisfeito e, dentro do
    grupo, basta um dos STRn. `AND`, em maiúsculas, é a única conjunção; `OR`, em
    maiúsculas, só aparece dentro de parênteses, sem aninhamento. Qualquer outra forma —
    `+`, operador em minúscula, `OR` fora de parênteses — reprova: a expressão do protocolo
    é a que se executa, e leitura tolerante esconderia a divergência.
    """
    E, forma = G.F_COMPOSICAO, G.F_COMPOSICAO.texto
    comb = " ".join(comb.split())
    if "+" in comb:
        raise ProtocoloInvalido(E, f"expressão {ident}: `+` não é conjunção da forma "
                                   f"estrita {forma}; use AND: {comb!r}")
    minusculas = sorted({m.group(0) for m in re.finditer(r"\b(?:and|or|not)\b", comb,
                                                          re.I)} - {"AND", "OR"})
    if minusculas:
        raise ProtocoloInvalido(E, f"expressão {ident}: operador fora da forma estrita "
                                   f"{forma} {minusculas}: {comb!r}")
    partes, profundidade, atual = [], 0, ""
    for tok in re.split(r"(\(|\)|\bAND\b)", comb):
        if tok == "(":
            profundidade += 1
            if profundidade > 1:
                raise ProtocoloInvalido(E, f"expressão {ident}: parênteses aninhados fora "
                                           f"da forma estrita {forma}: {comb!r}")
        elif tok == ")":
            profundidade -= 1
            if profundidade < 0:
                raise ProtocoloInvalido(E, f"expressão {ident}: parêntese fechado sem abrir")
        if tok == "AND" and profundidade == 0:
            partes.append(atual)
            atual = ""
        else:
            atual += tok
    partes.append(atual)
    if profundidade:
        raise ProtocoloInvalido(E, f"expressão {ident}: parêntese aberto sem fechar")

    grupos = []
    for parte in partes:
        p = parte.strip()
        if not p:
            raise ProtocoloInvalido(E, f"expressão {ident}: operador AND sem operando")
        s_ = G.I_STR.prefixo
        m = re.fullmatch(rf"\(\s*({s_}\d+(?:\s+OR\s+{s_}\d+)+)\s*\)", p)
        if m:
            membros = [x.strip() for x in m.group(1).split("OR")]
        elif re.fullmatch(rf"{s_}\d+", p):
            membros = [p]
        else:
            raise ProtocoloInvalido(E, f"expressão {ident}: composição fora da forma "
                                       f"estrita {forma}: {comb!r}")
        grupos.append(membros)
    return grupos


ORIGEM_COMPOSICAO = "protocolo (composição)"


def _papel_pela_composicao(papel, candidatas, criterio):
    """O único candidato; nenhum ou mais de um reprova, nomeando os candidatos e o papel
    pela sua forma por extenso (`papel`)."""
    if len(candidatas) == 1:
        return candidatas[0]
    achado = (f"nenhuma candidata a {papel}" if not candidatas
              else f"{len(candidatas)} candidatas a {papel}: {candidatas}")
    raise ProtocoloInvalido(G.T_EXPRESSOES, f"{achado}; a {papel} é a única expressão "
                                            f"{criterio}")




def papeis_das_expressoes(params, comp, ancoras_, strings_):
    """(executada, controle) pela composição e pelas âncoras; registra os dois papéis em
    `params`. Nenhum texto de documento entra: é o que as duas formas do protocolo, a de hoje
    e a decomposta, têm em comum."""
    executada = _papel_pela_composicao(
        G.PAPEL_EXECUTADA, sorted(k for k, v in comp.items() if any(len(g) > 1 for g in v)),
        "com grupo OR")
    str_de = {fid: s_["id"] for fid, s_ in strings_.items()}
    alvo = sorted([str_de[a]] for a in ancoras_ if a in str_de)
    controle = _papel_pela_composicao(
        G.EXPRESSAO_CONTROLE, sorted(k for k, v in comp.items() if sorted(v) == alvo),
        f"formada só pelas âncoras ({' AND '.join(g[0] for g in alvo)})")
    for nome, valor in ((G.PAPEL_EXECUTADA, executada), (G.PAPEL_CONTROLE, controle)):
        params[nome] = {"valor": valor, "origem": ORIGEM_COMPOSICAO}
    return executada, controle


# ---------------------------------------------------------------------- critérios


def recorte(ctx, crit, params, locais):
    """Recorte temporal: ano inicial e teto, com o texto que o declara."""
    dimensao = ctx.config.valor("conferencia.dimensao_recorte")
    declarado = next((c for c in crit
                      if c["dimensao"] == dimensao and c["acao"] == G.ACAO_INCLUIR), None)
    ano = None
    if declarado:
        m = G.F_RECORTE.padrao.search(declarado["criterio"])
        if not m:
            raise ProtocoloInvalido(G.F_RECORTE, f"recorte temporal declarado sem ano "
                                                 f"legível ('{G.F_RECORTE.texto}')")
        # "após o ano AAAA" inclui a partir de AAAA + 1. O teto é a data de execução.
        ano = int(m.group(1)) + 1
        locais["recorte"] = locais.get("criterio", {}).get(declarado["id"])
    ano = _parametro(ctx, params, "recorte_ano_min", ano, "padroes.recorte_ano_min")
    return {"ano_min": ano, "ano_max": None,
            "texto": declarado["criterio"] if declarado else ""}


# Formas do valor na tabela de parâmetros de qualidade: percentual único ou faixa de dois.
_PERCENTUAL = re.compile(r"\s*(\d+(?:[.,]\d+)?)\s*%\s*")
_FAIXA = re.compile(r"\s*(\d+(?:[.,]\d+)?)\s*%\s*(?:a|–|—|-)\s*(\d+(?:[.,]\d+)?)\s*%\s*")
_PERCENTUAL_NO_TEXTO = re.compile(r"\d+(?:[.,]\d+)?\s*%")
_INTEIRO = re.compile(r"\s*(\d{1,3}(?:\.\d{3})+|\d+)\s*")
# Número solto (não parte de identificador como `R1`): seria segunda fonte de um valor inteiro.
_NUMERO_NO_TEXTO = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)*(?![\w%])")


def _valor_do_parametro(chave, celula):
    """Valor da linha da tabela de parâmetros, no domínio 0–1; faixa ordenada."""
    bruto = desescapa(celula).strip()
    if chave == "capacidade_filtragem":
        m = _INTEIRO.fullmatch(bruto)
        if not m or int(m.group(1).replace(".", "")) < 1:
            raise ProtocoloInvalido(
                G.D_PARAMETRO, f"`{chave}`: valor {bruto!r} fora da forma exigida, inteiro "
                               f"positivo de registros, como `2000`")
        return int(m.group(1).replace(".", ""))
    if chave == "sensibilidade":
        m = _FAIXA.fullmatch(bruto)
        if not m:
            raise ProtocoloInvalido(
                G.D_PARAMETRO, f"`{chave}`: valor {bruto!r} ilegível; a faixa se declara "
                               f"`inferior% a superior%`")
        valor = [percentual(m.group(1)), percentual(m.group(2))]
        if not valor[0] < valor[1]:
            raise ProtocoloInvalido(
                G.D_PARAMETRO, f"`{chave}`: faixa {bruto!r} invertida; o inferior deve ser "
                               f"menor que o superior")
    else:
        m = _PERCENTUAL.fullmatch(bruto)
        if not m:
            raise ProtocoloInvalido(
                G.D_PARAMETRO, f"`{chave}`: valor {bruto!r} ilegível; esperado um percentual "
                               f"como `80%`")
        valor = percentual(m.group(1))
    fora = [x for x in (valor if isinstance(valor, list) else [valor]) if not 0 <= x <= 1]
    if fora:
        raise ProtocoloInvalido(G.D_PARAMETRO, f"`{chave}`: valor {bruto!r} fora do intervalo "
                                                f"0–100%")
    return valor




def aplica_parametros(ctx, params, declarados, usos):
    """Cada parâmetro de qualidade: o declarado no protocolo, ou o padrão do `config.toml`."""
    for chave in G.PARAMETROS_QUALIDADE:
        _parametro(ctx, params, chave, declarados.get(chave), f"padroes.{chave}")
        params[chave]["uso"] = usos.get(chave, "")




def ancoras(pal, params):
    """Facetas marcadas `Sim`, na ordem da tabela. Estrutural: a leitura já reprovou a
    tabela sem âncora."""
    return _estrutural(params, "ancoras", [f["id"] for f in pal if f["ancora"]])


# ------------------------------------------------------- orientação e escada de ajuste






# ------------------------------------------------------------------------- fontes




# ------------------------------------------------------------------------ sementes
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
    campo de outro tipo ou campo desconhecido — inclusive os bibliográficos retirados —
    reprova, nomeando a semente e o campo. Cada base citada tem de ser sigla da tabela de
    bases, e cada faceta do alinhamento, `FCTn` da tabela de facetas; o `id`, em sequência a
    partir de SE1; o DOI, na forma e sem repetição. Os dados bibliográficos vêm depois, da
    cópia da coleção do Zotero (`junta_zotero`). Campo opcional ausente vale vazio.
    """
    T = G.TT_SEMENTES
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
        bruto = item.get(G.C_ID.chave)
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
        ident = item[G.C_ID.chave].strip()
        if not G.I_SE.casa(ident):
            raise _semente_invalida(G.I_SE, ident, f"campo '{G.C_ID.chave}' fora da forma "
                                                   f"{G.I_SE.prefixo}n")
        if ident in vistos:
            raise _semente_invalida(G.C_ID, ident, f"campo '{G.C_ID.chave}' repetido")
        vistos.add(ident)
        e = {"id": ident}
        for c in T.campos:
            if c is G.C_ID:
                continue
            vazio = {"lista de textos": [], "booleano": False,
                     "tabela de textos": {}}.get(c.tipo_valor, "")
            valor = item.get(c.chave, vazio)
            e[c.chave] = valor.strip() if isinstance(valor, str) else valor
        if not e[G.C_REFERENCIA_CURTA.chave]:
            raise _semente_invalida(G.C_REFERENCIA_CURTA, ident,
                                    f"campo '{G.C_REFERENCIA_CURTA.chave}' vazio")
        if not e[G.C_DOI.chave]:
            raise _semente_invalida(G.C_DOI, ident, f"campo '{G.C_DOI.chave}' vazio")
        if not G.F_DOI.padrao.match(e[G.C_DOI.chave]):
            raise _semente_invalida(G.F_DOI, ident, f"campo '{G.C_DOI.chave}' "
                                                    f"{e[G.C_DOI.chave]!r} fora da forma "
                                                    f"{G.F_DOI.texto.split()[0]}")
        e[G.C_BASES.chave] = _lista_de_siglas(item, G.C_BASES, ident, siglas,
                                              G.T_F_BASES.rotulo, vazia_reprova=True)
        normalizado = _doi.normaliza(e[G.C_DOI.chave])
        if normalizado in dois:
            raise _semente_invalida(G.C_DOI, ident, f"campo '{G.C_DOI.chave}' repetido: "
                                                    f"{e[G.C_DOI.chave]!r} já é de "
                                                    f"{dois[normalizado]}")
        dois[normalizado] = ident
        alinhamento = {}
        for fid, frase in (item.get(G.C_ALINHAMENTO.chave) or {}).items():
            if fid.strip() not in facetas_:
                raise _semente_invalida(G.C_ALINHAMENTO, ident,
                                        f"{G.C_ALINHAMENTO.chave}: {fid!r} não é faceta da "
                                        f"{G.T_Q_FACETAS.rotulo} {list(facetas_)}")
            if not frase.strip():
                raise _semente_invalida(G.C_ALINHAMENTO, ident,
                                        f"{G.C_ALINHAMENTO.chave}: frase vazia em {fid}")
            alinhamento[fid.strip()] = frase.strip()
        e[G.C_ALINHAMENTO.chave] = alinhamento
        estudos.append(e)
        locais["semente"][ident] = k - 1
    numeracao([e["id"] for e in estudos], G.I_SE, "sementes", G.SEMENTES)
    return estudos


def sementes_do_arquivo(ctx):
    """As sementes do arquivo de sementes do contexto, validadas contra o protocolo (esquema,
    siglas da tabela de bases, facetas da tabela de facetas), sem o casamento com a cópia da
    coleção (`junta_zotero`): a semente ainda sem item no Zotero aprova. É a leitura de
    `sementes sincronizar`, que cria o item; `ctx.protocolo()` faz a leitura e o casamento.
    As facetas e as siglas vêm dos arquivos TOML do protocolo."""
    from .protocolo_toml import sementes_do_arquivo as do_toml          # noqa: PLC0415
    return do_toml(ctx)


def junta_zotero(estudos, doc):
    """Junta cada semente ao item da cópia da coleção com o mesmo DOI (caixa baixa, sem
    prefixo de URL), trazendo `resumo` e `palavras_chave` do item, e os campos do item em
    `zotero`, e os dados bibliográficos — autores, ano, título, veículo, volume, número e
    páginas —, sem transcrição: o dicionário de saída é o mesmo de antes, com outra origem.
    DOI sem item, ou com mais de um, e item sem título, sem autor ou sem ano reprovam com
    DADOS, nomeando a semente, o DOI, o item e `sementes sincronizar --gravar`. Devolve os itens da cópia
    cujo DOI não está no arquivo de sementes."""
    indice = por_doi(doc)
    for e in estudos:
        chave = _doi.normaliza(e["doi"])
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
        for campo in G.BIBLIOGRAFICOS:
            e[campo] = list(z[campo]) if isinstance(z[campo], list) else z[campo]
        e["resumo"] = z["resumo"]
        e["palavras_chave"] = list(z["palavras_chave"])
        e["chave"] = f"{z['autores'][0].split(',')[0].strip()} {z['ano']}"
    dois = {_doi.normaliza(e["doi"]) for e in estudos}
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
    rc = e.get(G.C_REFERENCIA_CURTA.chave) or ""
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
    if normaliza(sobrenome) != normaliza(primeiro):
        return f"o sobrenome {sobrenome!r} não é o do primeiro autor do item ({primeiro!r})"
    if ano != z["ano"]:
        return f"o ano {ano} não é o do item ({z['ano']})"
    abreviado, completo = normaliza(titulo).split(), normaliza(z["titulo"]).split()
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


# ------------------------------------------------------------------------- análise
def papeis(d):
    """Papéis das expressões, calculados uma única vez a partir da composição e das âncoras.

    Função pura sobre o resultado de `analisa()` (precisa de `expressoes`, `executada`,
    `controle`, `ancoras` e `strings`). Devolve:
      ancoras             grupos unitários das STR das facetas-âncora, na ordem declarada
      ancoras_sem_string  âncoras que não são faceta com string (a conferência reprova)
      especificas         {expressão: STR distintiva} — exceto executada e controle, com
                          exatamente um grupo unitário além das âncoras
      gerais              {expressão: grupos além das âncoras} — exceto executada e controle,
                          com mais de um grupo além das âncoras
      executada, controle    os identificadores declarados
    É este cálculo que a conferência de coerência e a derivação usam; não se recalcula.
    """
    comp, exec_, controle = d["expressoes"], d[G.PAPEL_EXECUTADA], d[G.PAPEL_CONTROLE]
    str_de = {fid: s["id"] for fid, s in d["strings"].items()}
    ancora = [[str_de[a]] for a in d["ancoras"] if a in str_de]
    especificas, gerais = {}, {}
    for k, v in comp.items():
        if k in (exec_, controle):
            continue
        alem = [g for g in v if g not in ancora]
        if len(alem) == 1 and len(alem[0]) == 1:
            especificas[k] = alem[0][0]
        elif len(alem) > 1:
            gerais[k] = alem
    return {
        "ancoras": ancora,
        "ancoras_sem_string": [a for a in d["ancoras"] if a not in str_de],
        "especificas": especificas,
        "gerais": gerais,
        G.PAPEL_EXECUTADA: exec_,
        G.PAPEL_CONTROLE: controle,
    }
