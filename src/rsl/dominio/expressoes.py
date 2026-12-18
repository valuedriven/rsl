"""Strings, expressões, papéis, parâmetros de qualidade e trechos de prosa: a forma e a
leitura do arquivo `[protocolo] expressoes`, e a álgebra da composição."""

import itertools
import re

from ..erros import ProtocoloInvalido
from ..markdown import desescapa
from . import comum as C
from . import esquema as DE
from .comum import EXPRESSAO_CONTROLE
from .esquema import (DOC, OPCIONAL, PROSA, CampoFonte, Dominio, FrasePadrao,
                      Identificador, Secao, Tabela, TabelaFonte, TrechoRegra)
from .questoes import I_FCT, T_Q_FACETAS
from .termos import FACETA_EXCLUIDOS

# A STR de exclusão: id fixo `STRX`, faceta `excluidos` (design, decisão 3).
ID_STR_EXCLUIDOS = "STRX"

# Papéis da expressão: nome na chave e no JSON, e forma por extenso na ajuda e nos relatórios.
PAPEL_EXECUTADA = "executada"
PAPEL_CONTROLE = "controle"

P = "protocolo"

S_STRINGS = Secao("strings", P, "Strings de busca por faceta", 2)
I_STR = Identificador("str", P, S_STRINGS, "STR", sequencia=False,
                      descricao="STRn tem de ser da faceta FCTn; uma string por faceta; a "
                                f"STR de exclusão é a única de id {ID_STR_EXCLUIDOS!r}, "
                                f"com faceta {FACETA_EXCLUIDOS!r}")
F_STRING = FrasePadrao("string", P, S_STRINGS, '("termo" OR "termo" OR …)',
                       r'"([^"]+)"',
                       descricao="termos entre aspas ligados por OR; resíduo fora desse "
                                 "padrão reprova; a STR de exclusão usa o mesmo formato")

S_EXPRESSOES = Secao("expressoes", P, "Expressões de busca", 2)
T_EXPRESSOES = Tabela(
    "expressoes", P, S_EXPRESSOES,
    ("ID", "Expressão", "Finalidade", "Modo de execução", "Uso dos resultados"),
    modo="exato",
    descricao="cabeçalho diferente reprova: as colunas são lidas pela posição. A composição "
              "está na coluna 'Expressão'; as demais são texto livre, de que nada se lê. "
              f"Executada e {EXPRESSAO_CONTROLE} são identificadas pela composição: nenhuma ou mais de uma "
              "candidata reprova")
I_EB = Identificador("eb", P, S_EXPRESSOES, "EB")
F_COMPOSICAO = FrasePadrao(
    "composicao", P, S_EXPRESSOES, "STRn AND STRn AND (STRn OR STRn)", r"STR\d+",
    descricao="AND em maiúsculas é a única conjunção; OR só entre parênteses, sem "
              "aninhamento; `+`, operador em minúscula ou OR fora de parênteses reprovam")
S_NOTAS = Secao("notas", P, "Notas operacionais", 3, exigencia=OPCIONAL, pai=S_EXPRESSOES,
                descricao="opcional e não lida; ausente não reprova: o conteúdo é texto "
                          "humano")

# Parâmetros de qualidade da busca: a tabela é a fonte dos limiares; sem ela, valem os
# padrões de `[padroes]`. As chaves são as do config.toml, para que `projeto mostrar --configuracao`
# ligue o valor do protocolo ao padrão sem tabela de correspondência.
S_PARAMETROS = Secao("parametros_qualidade", P, "Parâmetros de qualidade da busca", 3,
                     exigencia=OPCIONAL, pai=S_EXPRESSOES,
                     descricao="opcional; sem ela, valem os padrões de `[padroes]`")
PARAMETROS_QUALIDADE = {
    "limiar_recuperacao_sementes": "percentual",
    "sensibilidade": "dois percentuais (`5% a 15%`)",
    "divergencia_fidelidade": "percentual",
    "fracao_cega": "percentual",
    "capacidade_filtragem": "inteiro positivo de registros",
}
D_PARAMETRO = Dominio("parametro_qualidade", P, S_PARAMETROS, "Parâmetro",
                      {k: k for k in PARAMETROS_QUALIDADE}, exigencia=OPCIONAL,
                      formas=PARAMETROS_QUALIDADE,
                      descricao="chave de `[padroes]`; a forma do valor de cada uma está na "
                                "coluna Valor")
# Trechos que remetem à tabela: percentual neles reprova, porque seria segunda fonte. A
# coluna "Uso dos resultados" é a quinta da tabela de expressões (posição lida do cabeçalho).
COLUNA_USO = T_EXPRESSOES.colunas.index("Uso dos resultados")
TRECHO_USO_EB4 = TrechoRegra(
    "uso_eb4", P, S_EXPRESSOES, "coluna 'Uso dos resultados' da EB4",
    rf"^\|\s*{I_EB.prefixo}4\s*\|", coluna=COLUNA_USO, parametro="sensibilidade",
    descricao="a célula remete à tabela de parâmetros; percentual nela reprova")
TRECHO_USO_EB5 = TrechoRegra(
    "uso_eb5", P, S_EXPRESSOES, "coluna 'Uso dos resultados' da EB5",
    rf"^\|\s*{I_EB.prefixo}5\s*\|", coluna=COLUNA_USO, parametro="sensibilidade",
    descricao="a célula remete à tabela de parâmetros; percentual nela reprova")
TRECHO_NOTA_EB4 = TrechoRegra(
    "nota_eb4", P, S_NOTAS, "nota operacional da EB4",
    rf"^\|\s*{I_EB.prefixo}4\s*\|", coluna=1, parametro="sensibilidade",
    descricao="a nota remete à tabela de parâmetros; percentual nela reprova")

# Parâmetros que a regra de decisão cita pelo nome: sem o nome, a regra não remete à tabela.

# ---- [protocolo] expressoes
T_E_RAIZ = TabelaFonte("expressoes.raiz", DOC["expressoes"], "",
                       descricao="campos do nível do arquivo")
T_E_STRINGS = TabelaFonte("expressoes.strings", DOC["expressoes"], "strings", multipla=True,
                          exibicao="Strings de busca por faceta",
                          descricao="uma por faceta; identificador fora de STRn, faceta "
                                    "inexistente e string fora da forma reprovam; a STR de "
                                    f"exclusão é a única de id {ID_STR_EXCLUIDOS!r}, para "
                                    f"a faceta {FACETA_EXCLUIDOS!r}")
CampoFonte(T_E_STRINGS, "id", "texto", descricao=I_STR.forma())
CampoFonte(T_E_STRINGS, "faceta", "texto")
CampoFonte(T_E_STRINGS, "string", "texto", descricao=f"forma: {F_STRING.texto}")
T_E_EXPRESSOES = TabelaFonte("expressoes.expressoes", DOC["expressoes"], "expressoes",
                             multipla=True, exibicao="Expressões de busca")
CampoFonte(T_E_EXPRESSOES, "id", "texto", descricao=I_EB.forma())
CampoFonte(T_E_EXPRESSOES, "composicao", "texto",
           descricao=f"composição por STR, `AND`, `OR` e parênteses; {F_COMPOSICAO.texto}")
CampoFonte(T_E_EXPRESSOES, "finalidade", "texto", descricao=PROSA)
CampoFonte(T_E_EXPRESSOES, "modo_execucao", "texto", descricao=PROSA)
CampoFonte(T_E_EXPRESSOES, "uso_resultados", "texto",
           descricao=f"{PROSA}; o da EB4 e o da EB5 citam o parâmetro `sensibilidade` pelo "
                     f"nome, sem repetir o valor")
T_E_NOTAS = TabelaFonte("expressoes.notas", DOC["expressoes"], "notas", multipla=True,
                        exigencia=OPCIONAL, minimo=0, exibicao="Notas operacionais",
                        descricao="opcional; a nota da EB4 cita o parâmetro `sensibilidade` "
                                  "pelo nome, sem repetir o valor")
CampoFonte(T_E_NOTAS, "item", "texto",
           descricao="a expressão ou a faixa de expressões a que a nota se refere")
CampoFonte(T_E_NOTAS, "regra", "texto", descricao=PROSA)
T_E_PARAMETROS = TabelaFonte(
    "expressoes.parametros", DOC["expressoes"], "parametros", multipla=True,
    exigencia=OPCIONAL, minimo=0, exibicao="Parâmetros de qualidade da busca",
    descricao="opcional; chave fora das admitidas, valor ilegível, fora de 0–100% ou faixa "
              "invertida reprovam")
CampoFonte(T_E_PARAMETROS, "parametro", "texto", dominio=D_PARAMETRO.valores,
           descricao="chave de `[padroes]`; forma do valor: "
                     + "; ".join(f"{k}: {v}" for k, v in PARAMETROS_QUALIDADE.items()))
CampoFonte(T_E_PARAMETROS, "valor", "texto",
           descricao="o valor na forma do parâmetro (`80%`, `5% a 15%`, `2000`)")
CampoFonte(T_E_PARAMETROS, "uso", "texto", descricao=PROSA)

# ------------------------------------------------------------------------ leitura
def grupos_de_composicao(comb, ident):
    """Composição na forma estrita `STRa AND STRb AND (STRc OR STRd)`.

    A forma devolvida é uma lista de grupos; todo grupo tem de ser satisfeito e, dentro do
    grupo, basta um dos STRn. `AND`, em maiúsculas, é a única conjunção; `OR`, em
    maiúsculas, só aparece dentro de parênteses, sem aninhamento. Qualquer outra forma —
    `+`, operador em minúscula, `OR` fora de parênteses — reprova: a expressão do protocolo
    é a que se executa, e leitura tolerante esconderia a divergência.
    """
    E, forma = F_COMPOSICAO, F_COMPOSICAO.texto
    comb = " ".join(comb.split())
    if re.search(rf"\b{ID_STR_EXCLUIDOS}\b", comb):
        raise ProtocoloInvalido(
            E, f"expressão {ident}: a composição cita {ID_STR_EXCLUIDOS}; a exclusão é "
               f"aplicada pela geração, como AND NOT ({ID_STR_EXCLUIDOS}) implícito, e não "
               f"se escreve na composição: {comb!r}")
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
        s_ = I_STR.prefixo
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
    raise ProtocoloInvalido(T_EXPRESSOES, f"{achado}; a {papel} é a única expressão "
                                          f"{criterio}")


def papeis_das_expressoes(params, comp, ancoras_, strings_):
    """(executada, controle) pela composição e pelas âncoras; registra os dois papéis em
    `params`. Nenhum texto de documento entra: é o que as duas formas do protocolo, a de hoje
    e a decomposta, têm em comum."""
    executada = _papel_pela_composicao(
        PAPEL_EXECUTADA, sorted(k for k, v in comp.items() if any(len(g) > 1 for g in v)),
        "com grupo OR")
    str_de = {fid: s_["id"] for fid, s_ in strings_.items()
              if fid != FACETA_EXCLUIDOS}
    alvo = sorted([str_de[a]] for a in ancoras_ if a in str_de)
    controle = _papel_pela_composicao(
        EXPRESSAO_CONTROLE, sorted(k for k, v in comp.items() if sorted(v) == alvo),
        f"formada só pelas âncoras ({' AND '.join(g[0] for g in alvo)})")
    for nome, valor in ((PAPEL_EXECUTADA, executada), (PAPEL_CONTROLE, controle)):
        params[nome] = {"valor": valor, "origem": ORIGEM_COMPOSICAO}
    return executada, controle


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
                D_PARAMETRO, f"`{chave}`: valor {bruto!r} fora da forma exigida, inteiro "
                             f"positivo de registros, como `2000`")
        return int(m.group(1).replace(".", ""))
    if chave == "sensibilidade":
        m = _FAIXA.fullmatch(bruto)
        if not m:
            raise ProtocoloInvalido(
                D_PARAMETRO, f"`{chave}`: valor {bruto!r} ilegível; a faixa se declara "
                             f"`inferior% a superior%`")
        valor = [C.percentual(m.group(1)), C.percentual(m.group(2))]
        if not valor[0] < valor[1]:
            raise ProtocoloInvalido(
                D_PARAMETRO, f"`{chave}`: faixa {bruto!r} invertida; o inferior deve ser "
                             f"menor que o superior")
    else:
        m = _PERCENTUAL.fullmatch(bruto)
        if not m:
            raise ProtocoloInvalido(
                D_PARAMETRO, f"`{chave}`: valor {bruto!r} ilegível; esperado um percentual "
                             f"como `80%`")
        valor = C.percentual(m.group(1))
    fora = [x for x in (valor if isinstance(valor, list) else [valor]) if not 0 <= x <= 1]
    if fora:
        raise ProtocoloInvalido(D_PARAMETRO, f"`{chave}`: valor {bruto!r} fora do intervalo "
                                             f"0–100%")
    return valor


def aplica_parametros(ctx, params, declarados, usos):
    """Cada parâmetro de qualidade: o declarado no protocolo, ou o padrão do `config.toml`."""
    for chave in PARAMETROS_QUALIDADE:
        C._parametro(ctx, params, chave, declarados.get(chave), f"padroes.{chave}")
        params[chave]["uso"] = usos.get(chave, "")


def strings(dado, ids_faceta):
    """Termos executados de cada faceta, extraídos da string entre aspas."""
    c, T = "expressoes", T_E_STRINGS
    saida = {}
    for item in dado["strings"]:
        if item["id"] != ID_STR_EXCLUIDOS and item["faceta"] == FACETA_EXCLUIDOS:
            DE._recusa(c, T, f"{item['id']!r} e {item['faceta']!r}: a STR de exclusão é "
                    f"o par {ID_STR_EXCLUIDOS!r} e {FACETA_EXCLUIDOS!r}")
        if item["id"] == ID_STR_EXCLUIDOS or item["faceta"] == FACETA_EXCLUIDOS:
            if item["id"] != ID_STR_EXCLUIDOS or item["faceta"] != FACETA_EXCLUIDOS:
                DE._recusa(c, T, f"{item['id']!r} e {item['faceta']!r}: a STR de exclusão é "
                        f"o par {ID_STR_EXCLUIDOS!r} e {FACETA_EXCLUIDOS!r}")
            id_faceta, id_string, rotulo = FACETA_EXCLUIDOS, ID_STR_EXCLUIDOS, "STR de exclusão"
        else:
            mi, mf = I_STR.casa(item["id"]), I_FCT.casa(item["faceta"])
            if not (mi and mf):
                DE._recusa(c, T, f"{item['id']!r} e {item['faceta']!r}: fora das formas "
                        f"{I_STR.prefixo}n e {I_FCT.prefixo}n, ou do par "
                        f"{ID_STR_EXCLUIDOS}/{FACETA_EXCLUIDOS}")
            n, nf = int(mi.group(1)), int(mf.group(1))
            if n != nf:
                DE._recusa(c, I_STR, f"{item['id']} está declarada como {item['faceta']}: "
                        f"identificadores não casam")
            id_faceta, id_string = f"{I_FCT.prefixo}{n}", f"{I_STR.prefixo}{n}"
            if id_faceta not in ids_faceta:
                DE._recusa(c, I_STR, f"{id_string} sem faceta {id_faceta} na "
                        f"{T_Q_FACETAS.exibicao}")
            rotulo = f"faceta {n}"
        if id_faceta in saida:
            DE._recusa(c, T, (f"{rotulo} com mais de uma string"
                              if id_faceta == FACETA_EXCLUIDOS else
                              f"faceta {id_faceta} com mais de uma string"))
        celula = item["string"].strip()
        termos = F_STRING.padrao.findall(celula)
        if not termos:
            DE._recusa(c, F_STRING, f"string da {rotulo} sem termos entre aspas")
        residuo = F_STRING.padrao.sub("", celula)
        residuo = residuo.replace("OR", " ").replace("(", " ").replace(")", " ")
        if residuo.strip(" .;|"):
            DE._recusa(c, F_STRING, f"string da {rotulo} tem conteúdo fora do padrão "
                    f"{F_STRING.texto}: {residuo.strip()[:60]!r}")
        saida[id_faceta] = {"id": id_string, "texto": celula, "termos": termos}
    facetas = {fid: s_ for fid, s_ in saida.items() if fid != FACETA_EXCLUIDOS}
    if sorted(facetas) != sorted(ids_faceta):
        DE._recusa(c, T, f"esperava uma string por faceta ({sorted(ids_faceta)}), achei "
                f"{sorted(facetas)}")
    return saida


def exclusao_de(protocolo):
    """Termos excluídos declarados em `[excluidos]`: `{idioma: [termos]}`, só com os idiomas
    que têm termo, na ordem dos idiomas do quadro; vazio quando não há termo excluído.

    Ponto único da exclusão (design, decisão 4): derivação, composição, anatomia, geração e
    relato perguntam aqui se há exclusão e quais termos. Aceita o protocolo lido (`excluidos`,
    `idiomas`) e o dado TOML de `controle_terminologico` ainda não lido (`quadros`)."""
    if not protocolo:
        return {}
    bruto = protocolo.get("excluidos") or {}
    idiomas = protocolo.get("idiomas")
    if idiomas is None:
        quadros = protocolo.get("quadros") or []
        primeira = next((v for k, v in (quadros[0].items() if quadros else ())
                         if k != "faceta" and isinstance(v, dict)), None)
        idiomas = list(primeira) if primeira else list(bruto)
    saida = {}
    for i in idiomas:
        termos = [str(x).strip() for x in (bruto.get(i) or []) if str(x).strip()]
        if termos:
            saida[i] = termos
    return saida


def expressoes(dado, params, ancoras_, strings_):
    """Composição das expressões, a executada e a de controle: (composição, executada,
    controle)."""
    c, composicao = "expressoes", {}
    for item in dado["expressoes"]:
        ident = item["id"]
        if not I_EB.casa(ident):
            DE._recusa(c, I_EB, f"{ident!r} fora da forma {I_EB.prefixo}n")
        comb = item["composicao"].strip()
        if not F_COMPOSICAO.padrao.search(comb):
            DE._recusa(c, F_COMPOSICAO, f"expressão {ident} sem composição legível")
        composicao[ident] = DE._no_arquivo(c, grupos_de_composicao, comb, ident)
    C.numeracao(list(composicao), I_EB, "expressões", DOC[c])
    comp = C._estrutural(params, "composicao", composicao)
    return (comp, *DE._no_arquivo(c, papeis_das_expressoes, params, comp, ancoras_, strings_))


def parametros_de_qualidade(ctx, dado, params):
    """Parâmetros de qualidade: a tabela do arquivo prevalece, o padrão é o do `config.toml`.
    Valor ilegível, fora do domínio, faixa invertida e parâmetro desconhecido reprovam."""
    c, declarados, usos = "expressoes", {}, {}
    for item in dado.get("parametros", []):
        chave = item["parametro"]
        if chave in declarados:
            DE._recusa(c, D_PARAMETRO, f"parâmetro `{chave}` repetido")
        declarados[chave] = DE._no_arquivo(c, _valor_do_parametro, chave, item["valor"])
        usos[chave] = item["uso"].strip()
    aplica_parametros(ctx, params, declarados, usos)
    return {chave: params[chave] for chave in PARAMETROS_QUALIDADE}


def papeis(d):
    """Papéis das expressões, calculados uma única vez a partir da composição e das âncoras.

    Função pura sobre o resultado de `carrega` (precisa de `expressoes`, `executada`,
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
    comp, exec_, controle = d["expressoes"], d[PAPEL_EXECUTADA], d[PAPEL_CONTROLE]
    str_de = {fid: s["id"] for fid, s in d["strings"].items()
              if fid != FACETA_EXCLUIDOS}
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
        PAPEL_EXECUTADA: exec_,
        PAPEL_CONTROLE: controle,
    }


# ---------------------------------------------------------------------- álgebra
def grupos_em_facetas(expressoes, faceta_de):
    """Composição em STRn → composição em facetas (FCTn)."""
    return {eb: [[faceta_de[s] for s in g] for g in gs] for eb, gs in expressoes.items()}


def combinacoes(facetas):
    """Todas as combinações das facetas com string (2^n)."""
    facetas = sorted(set(facetas))
    return [set(c) for r in range(len(facetas) + 1)
            for c in itertools.combinations(facetas, r)]


def satisfaz_em(grupos, ident, fac):
    """Pertinência a uma expressão: todo grupo satisfeito, cada grupo por uma faceta; a
    faceta de exclusão atingida nega a pertinência (design, decisão 5)."""
    if FACETA_EXCLUIDOS in fac:
        return False
    return all(any(f in fac for f in grupo) for grupo in grupos[ident])


def derivaveis(grupos, executada, facetas):
    """Expressões cujo conjunto está contido na executada, provado sobre as combinações.

    A expressão de controle é superconjunto da executada: a pertinência a ela NÃO se calcula sobre a
    exportação da executada, porque os registros que só a expressão de controle recupera não estão nesse
    arquivo. Ela entra com execução própria, e por isso fica fora desta lista.
    """
    conjuntos = {eb: set() for eb in grupos}
    for fac in combinacoes(facetas):
        for eb in grupos:
            if satisfaz_em(grupos, eb, fac):
                conjuntos[eb].add(frozenset(fac))
    alvo = conjuntos[executada]
    return {eb for eb, s in conjuntos.items() if eb != executada and s <= alvo}


def prova_da_composicao(grupos, papeis_, faceta_de):
    """Confere a álgebra das expressões sobre todas as combinações de faceta.

    As relações vêm dos papéis: a executada é a união das específicas; a expressão de controle contém toda
    expressão; cada geral está contida em cada específica cuja string distintiva ela exige;
    as deriváveis são a composição menos a executada e a expressão de controle.

    A prova existe porque o caso degenerado passa em silêncio: com a lista de facetas
    errada, todas as combinações dão falso, a união vale trivialmente e o erro só aparece
    quando a busca roda. Por isso toda expressão precisa ser satisfeita por ao menos uma
    combinação, além das contenções.
    """
    exec_, controle = papeis_[PAPEL_EXECUTADA], papeis_[PAPEL_CONTROLE]
    especificas = {eb: faceta_de[s] for eb, s in papeis_["especificas"].items()}
    gerais = {eb: {faceta_de[g[0]] for g in alem if len(g) == 1}
              for eb, alem in papeis_["gerais"].items()}
    facetas = set(faceta_de.values())
    combos = combinacoes(facetas)
    problemas = []
    faltam = sorted(({exec_, controle} | set(especificas) | set(gerais)) - set(grupos))
    if faltam:
        return [f"expressões dos papéis ausentes da composição: {faltam}"]
    if not especificas:
        problemas.append(f"nenhuma expressão específica: a executada {exec_} não tem de "
                         f"que ser a união")
    for eb in grupos:
        if not any(satisfaz_em(grupos, eb, f) for f in combos):
            problemas.append(f"{eb} não é satisfeita por nenhuma combinação de facetas — "
                             f"mapeamento de faceta provavelmente errado")
    for f in combos:
        s = {eb: satisfaz_em(grupos, eb, f) for eb in grupos}
        uniao = any(s[e] for e in especificas)
        if especificas and s[exec_] != uniao:
            problemas.append(f"{exec_} ≠ {' ∪ '.join(sorted(especificas))} em {sorted(f)}")
        for eb in grupos:
            if eb != controle and s[eb] and not s[controle]:
                problemas.append(f"{controle} não contém {eb} em {sorted(f)}")
        for g, exige in gerais.items():
            contem = [e for e, fac in especificas.items() if fac in exige]
            if s[g] and not all(s[e] for e in contem):
                problemas.append(f"{g} não está contida em {' e '.join(sorted(contem))} "
                                 f"em {sorted(f)}")
    esperadas = set(grupos) - {exec_, controle}
    deriv = derivaveis(grupos, exec_, facetas)
    if deriv != esperadas:
        problemas.append(f"deriváveis de {exec_} deveriam ser {sorted(esperadas)} "
                         f"(composição menos a executada e a {EXPRESSAO_CONTROLE}), não {sorted(deriv)}")
    return problemas
