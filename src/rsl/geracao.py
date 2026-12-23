"""Geração das strings de busca por faceta (STR) a partir do quadro terminológico.

A STR esperada de uma faceta é a união dos termos das linhas "Termo livre", "Descritores
correspondentes" e "Termos sinônimos ou relacionados" do QT dessa faceta, nos idiomas do
cabeçalho, menos os subsumidos por outro termo da mesma STR. A STR é transformação básica do
quadro para validação visual, e não string executável (LINHAS_CT). O quadro é a fonte; a
tabela "Strings de busca por faceta" do protocolo é saída de geração, regravada por
`termos validar --gravar` (o `expressoes gerar --gravar` continua como reparo manual) e conferida
por `protocolo validar`.

Subsunção: `a` subsume `b` quando as palavras de `a` aparecem, contíguas e na mesma
ordem, em `b`, com a mesma grafia — acento e hífen inclusive, sem flexão. A regra é
conservadora porque o tratamento de diacrítico e de hífen pelas bases não está medido:
deixar de retirar custa comprimento; retirar demais custa recall.
"""

import copy
import functools
import re

from . import arquivos as A
from .dominio.expressoes import (FACETA_EXCLUIDOS, ID_STR_EXCLUIDOS, T_E_STRINGS,
                                 exclusao_de)
from . import adaptadores as AD
from .erros import FonteMudou, ProtocoloInvalido
from .dominio.termos import (Indecidivel, formas, formas_de_numero, le_excecoes,
                             plural_por_regra)
from .dominio.controle_terminologico import LINHAS
from .markdown import normaliza, normaliza_termo
from .saida import Saida, detalhe, registra_resumo, reprova

CMD = "python3 -m rsl"
CMD_GERAR = f"{CMD} expressoes gerar --gravar"


# ---------------------------------------------------------------------- subsunção
def _palavras(termo):
    """Palavras do termo, separadas só por espaço: o hífen pertence à palavra."""
    return termo.split()


def subsume(a, b):
    """`a` subsume `b`: as palavras de `a`, contíguas e na ordem, com a mesma grafia, em `b`."""
    pa, pb = _palavras(a), _palavras(b)
    if not pa or len(pa) >= len(pb):
        return False
    return any(pb[i:i + len(pa)] == pa for i in range(len(pb) - len(pa) + 1))


def subsumidos(termos):
    """{subsumido: termo que o subsume}, sobre uma lista de termos.

    O termo que subsume é o primeiro, na ordem da lista, que não é ele mesmo subsumido —
    é o que fica na STR. A contiguidade é transitiva, de modo que esse termo sempre existe.

    Função pura dos termos: o resultado de cada lista fica guardado por processo
    (`memo.py`, exceção da função folha pura), e cada chamada recebe um dict novo.
    """
    return dict(_subsumidos(tuple(termos)))


@functools.lru_cache(maxsize=1024)
def _subsumidos(termos):
    sub = {b for b in termos if any(subsume(a, b) for a in termos)}
    saida = {}
    for b in termos:
        if b in sub:
            saida[b] = next(a for a in termos if a not in sub and subsume(a, b))
    return tuple(saida.items())


# ------------------------------------------------------------------- STR esperada
def candidatos(f, idiomas, linhas=LINHAS):
    """Termos das `linhas` do QT da faceta na ordem da STR: idioma do cabeçalho, linha do QT
    (termo livre, descritores, sinônimos ou relacionados), célula. Sem `linhas`, o quadro
    inteiro; a STR usa as mesmas linhas, na mesma ordem.

    A forma repetida entre idiomas entra uma vez. A repetição se reconhece pela grafia exata,
    como a subsunção: `ontologia` e `ontología` são duas formas, porque o tratamento de
    diacrítico pelas bases não está medido.
    """
    return list(dict.fromkeys(x for i in idiomas for c in linhas for x in f["linhas"][i][c]))


def esperada(f, idiomas):
    """(termos da STR esperada, {subsumido: termo que o subsume})."""
    todos = candidatos(f, idiomas)
    sub = subsumidos(todos)
    return [x for x in todos if x not in sub], sub


def nucleo(d, fid):
    """Termos do núcleo da faceta: o quadro nos idiomas do protocolo, menos os subsumidos.

    É a STR esperada sem acréscimos. Engine, composição, seleção, cobertura e relato de
    exceções órfãs partem daqui, e não da STR lida do protocolo.
    """
    f = next(x for x in d["tabelas"] if x["id"] == fid)
    return esperada(f, d["idiomas"])[0]


def esperada_str(d, fid, excecoes):
    """(termos da STR esperada, [Indecidivel]): o núcleo da faceta com as formas de plural logo
    depois de cada termo, no idioma de cada um (`idiomas_do_termo`) e com as contagens do
    arquivo de termos (`excecoes`).

    Forma que já consta do núcleo ou já foi posta não se repete. O termo que já é forma de
    número de outro não se flexiona, e o não contável não ganha forma. Só o núcleo se
    flexiona, e por isso o subsumido não entra pelo plural. O termo de plural indecidível sem
    contagem declarada fica sem forma e vai na lista, para reprovar a geração e a validação.
    """
    if fid == FACETA_EXCLUIDOS:
        idiomas = idiomas_do_termo(d, fid)
        base = list(idiomas)
    else:
        base = nucleo(d, fid)
        idiomas = idiomas_do_termo(d, fid)
    de_numero = formas_de_numero(base, lambda t: idiomas[t], excecoes)
    vistos, saida, indecidiveis = set(base), [], []
    for t in base:
        saida.append(t)
        if t in de_numero:
            continue
        for i in idiomas[t]:
            try:
                novas = formas(t, i, excecoes)
            except Indecidivel as e:
                indecidiveis.append(e)
                continue
            for f, _ in novas:
                if f not in vistos:
                    vistos.add(f)
                    saida.append(f)
    return saida, indecidiveis


def texto_str(termos):
    """A célula de string: termos entre aspas ligados por OR, entre parênteses."""
    return "(" + " OR ".join(f'"{t}"' for t in termos) + ")"


def diferencas(d, excecoes):
    """Diferença de cada faceta entre a STR do protocolo e a esperada.

    {fid: {"esperada", "subsumidos", "acrescentar", "retirar", "duplicados", "ordem",
    "indecidiveis"}}, só para as facetas que diferem ou têm termo de plural indecidível.
    `excecoes` são as contagens do arquivo de termos (`dominio.termos.le_excecoes`).
    `duplicados` é {termo: ocorrências} dos termos que a STR do
    protocolo traz mais de uma vez; `ordem` é verdadeiro quando os termos coincidem, sem
    duplicidade, e só a ordem difere.
    """
    saida = {}
    for f in d["tabelas"]:
        fid = f["id"]
        sub = esperada(f, d["idiomas"])[1]
        termos, indecidiveis = esperada_str(d, fid, excecoes)
        atual = d["strings"][fid]["literais"]
        duplicados = d["strings"][fid].get("repetidos", {})
        if atual == termos and not duplicados and not indecidiveis:
            continue
        a_mais = [t for t in atual if t not in termos]
        a_menos = [t for t in termos if t not in atual]
        saida[fid] = {"esperada": termos, "subsumidos": sub,
                      "acrescentar": a_menos, "retirar": a_mais, "duplicados": duplicados,
                      "indecidiveis": indecidiveis,
                      "ordem": not a_mais and not a_menos and not duplicados
                      and not indecidiveis}
    fid = FACETA_EXCLUIDOS
    entrada = d["strings"].get(fid)
    termos, indecidiveis = esperada_str(d, fid, excecoes)
    atual = entrada["literais"] if entrada else []
    duplicados = entrada.get("repetidos", {}) if entrada else {}
    if entrada is None and (termos or indecidiveis) or (
            entrada is not None and not (
                atual == termos and not duplicados and not indecidiveis)):
        a_mais = [t for t in atual if t not in termos]
        a_menos = [t for t in termos if t not in atual]
        saida[fid] = {
            "esperada": termos, "subsumidos": {},
            "acrescentar": a_menos, "retirar": a_mais, "duplicados": duplicados,
            "indecidiveis": indecidiveis,
            "ordem": not a_mais and not a_menos and not duplicados
            and not indecidiveis,
            "ausente": entrada is None,
            "sobrando": entrada is not None and not termos,
        }
    return saida


def duplicidade(termo, vezes):
    """A mensagem única da duplicidade, usada pela geração e por `protocolo validar`."""
    return f"{termo!r} em DUPLICIDADE: {vezes} ocorrências na STR; a STR gerada o traz uma vez"


def indecidivel(fid, e):
    """A mensagem única do plural indecidível, usada pela geração e por `protocolo validar`."""
    return (f"{fid}: plural de {e.termo!r} ({e.idioma}) indecidível: {e.motivo}; declarar a "
            f"contagem do termo no arquivo de termos")


def descreve(fid, dif, d):
    """Linhas legíveis da diferença de uma faceta, com o motivo de cada retirada."""
    sid = (d["strings"].get(fid) or {}).get("id") or (
        ID_STR_EXCLUIDOS if fid == FACETA_EXCLUIDOS else fid)
    if dif.get("ausente"):
        saida = [f"{sid} ({fid}): STR de exclusão ausente; "
                 f"{len(dif['acrescentar'])} a acrescentar"]
        for e in dif["indecidiveis"]:
            saida.append(f"    ! {indecidivel(sid, e)}")
        for t in dif["acrescentar"]:
            saida.append(f"    + {t!r}")
        return saida
    if dif.get("sobrando"):
        return [f"{sid} ({fid}): STR de exclusão a retirar "
                f"({len(dif['retirar'])} termo(s)); a seção [excluidos] está vazia"]
    if dif["ordem"]:
        return [f"{sid} ({fid}): mesmos termos, ordem diferente da do quadro"]
    saida = [f"{sid} ({fid}): {len(dif['acrescentar'])} a acrescentar, "
             f"{len(dif['retirar'])} a retirar, {len(dif['duplicados'])} em duplicidade"]
    for e in dif["indecidiveis"]:
        saida.append(f"    ! {indecidivel(sid if fid == FACETA_EXCLUIDOS else fid, e)}")
    for t, n in dif["duplicados"].items():
        saida.append(f"    ! {duplicidade(t, n)}")
    for t in dif["acrescentar"]:
        saida.append(f"    + {t!r}")
    for t in dif["retirar"]:
        if t in dif["subsumidos"]:
            motivo = f"subsumido por {dif['subsumidos'][t]!r}"
        elif fid == FACETA_EXCLUIDOS:
            motivo = "não consta da seção [excluidos]"
        else:
            motivo = "não consta do quadro da faceta"
        saida.append(f"    - {t!r} ({motivo})")
    return saida


# ------------------------------------------------------------- atribuição única
def atribuicao_unica(d):
    """Formas normalizadas presentes no quadro de mais de uma faceta.

    Devolve [(forma do primeiro quadro, [facetas])]. A mesma forma em idiomas da mesma
    faceta não conta: a regra incide entre facetas.
    """
    onde, grafia = {}, {}
    for f in d["tabelas"]:
        for x in candidatos(f, d["idiomas"], LINHAS):
            k = normaliza_termo(x)
            grafia.setdefault(k, x)
            onde.setdefault(k, [])
            if f["id"] not in onde[k]:
                onde[k].append(f["id"])
    return [(grafia[k], fs) for k, fs in onde.items() if len(fs) > 1]


def problemas_atribuicao(d):
    return [f"{x!r} consta do quadro de {' e '.join(fs)}: cada termo pertence a uma faceta "
            f"só (atribuição única)" for x, fs in atribuicao_unica(d)]


def problemas_str(d, excecoes):
    """Problemas de STR divergente da esperada, para `protocolo validar`."""
    saida = []
    for fid, dif in sorted(diferencas(d, excecoes).items()):
        sid = (d["strings"].get(fid) or {}).get("id") or (
            ID_STR_EXCLUIDOS if fid == FACETA_EXCLUIDOS else fid)
        if fid == FACETA_EXCLUIDOS:
            for e in dif["indecidiveis"]:
                saida.append(f"{sid}: {indecidivel(sid, e)}")
            if dif.get("ausente"):
                saida.append(f"{sid}: STR de exclusão ausente, com termo em [excluidos] — "
                             f"a menos: {', '.join(repr(t) for t in dif['acrescentar'])}; "
                             f"corrigir com `termos validar --gravar` (detalhe em "
                             f"`expressoes gerar`)")
                continue
            if dif.get("sobrando"):
                saida.append(f"{sid}: STR de exclusão a retirar — a seção [excluidos] está "
                             f"vazia; corrigir com `termos validar --gravar` (detalhe em "
                             f"`expressoes gerar`)")
                continue
        else:
            saida += [f"{sid}: {indecidivel(fid, e)}" for e in dif["indecidiveis"]]
        if not (dif["ordem"] or dif["duplicados"] or dif["retirar"] or dif["acrescentar"]):
            continue
        if dif["ordem"]:
            if fid == FACETA_EXCLUIDOS:
                saida.append(f"{sid}: mesmos termos da STR de exclusão gerada da seção "
                             f"[excluidos], em ordem diferente da da seção; corrigir com "
                             f"`termos validar --gravar` (detalhe em `expressoes gerar`)")
            else:
                saida.append(f"{sid}: mesmos termos da STR gerada, em ordem diferente da do "
                             f"quadro; corrigir com `termos validar --gravar` (detalhe em "
                             f"`expressoes gerar`)")
            continue
        partes = [duplicidade(t, n) for t, n in dif["duplicados"].items()]
        if dif["retirar"]:
            itens = []
            for t in dif["retirar"]:
                if t in dif["subsumidos"]:
                    itens.append(f"{t!r} (subsumido por {dif['subsumidos'][t]!r})")
                else:
                    itens.append(repr(t))
            partes.append(f"a mais: {', '.join(itens)}")
        if dif["acrescentar"]:
            partes.append(f"a menos: {', '.join(repr(t) for t in dif['acrescentar'])}")
        if fid == FACETA_EXCLUIDOS:
            saida.append(f"{sid}: difere da STR gerada da seção [excluidos] — "
                         f"{'; '.join(partes)}; corrigir com `termos validar --gravar` "
                         f"(detalhe em `expressoes gerar`)")
        else:
            saida.append(f"{sid}: difere da STR gerada do quadro de {fid} — "
                         f"{'; '.join(partes)}; corrigir com `termos validar --gravar` "
                         f"(detalhe em `expressoes gerar`)")
    return saida


# ------------------------------------------------------------------------ engine
# O engine é a etapa geral entre a STR visual e o adaptador: não conhece base, campo,
# filtro nem operador. Ele reconhece a locução, singulariza quando a inversão da regra de
# número é mecânica, deriva a variante de padrão que a língua permite e marca cada forma com
# a origem e o estado. O adaptador escolhe as classes que usa; a STR visual não muda.
PREPOSICOES_LOCUCAO = {
    "pt": {"de", "do", "da", "dos", "das"},
    "es": {"de", "del", "de", "los", "las"},
    "en": {"of", "for", "in", "to", "on", "at", "by", "with", "from"},
}
PREPOSICAO_DE = {"pt": "de", "es": "de", "en": "of"}
# Adjetivos relacionais com o substantivo correspondente. É um léxico pequeno e fechado:
# fora dele a transformação não é mecânica e o termo fica `indeterminado`. A lista é de
# língua, não de base, e não contém termo do protocolo.
NOMES_POR_ADJETIVO = {
    "pt": {"educacional": "ensino", "instrucional": "instrução", "docente": "docência",
           "contextual": "contexto", "situacional": "situação"},
    "en": {"educational": "education", "instructional": "instruction",
           "teacher": "teaching", "contextual": "context", "situational": "situation"},
    "es": {"educacional": "enseñanza", "instruccional": "instrucción",
           "docente": "docencia", "contextual": "contexto", "situacional": "situación"},
}
ADJETIVO_POR_NOME = {}
for _idioma, _pares in NOMES_POR_ADJETIVO.items():
    _inverso = {}
    for _adj, _nome in _pares.items():
        _inverso.setdefault(_nome, []).append(_adj)
    ADJETIVO_POR_NOME[_idioma] = {n: a[0] for n, a in _inverso.items() if len(a) == 1}
# Sintaxe de base que o engine nunca produz: a conferência do autoteste procura essas marcas.
MARCAS_DE_BASE = ("TS=", "TITLE-ABS-KEY", "abstract:", "title:", "descriptor:",
                  "PUBYEAR", "DOI(")


def idiomas_do_termo(d, fid):
    """{termo: [idiomas]} do quadro da faceta: o idioma de cada termo da STR. Para a faceta
    de exclusão, os idiomas e a ordem vêm de `[excluidos]`."""
    if fid == FACETA_EXCLUIDOS:
        saida = {}
        for i, termos in exclusao_de(d).items():
            for t in termos:
                saida.setdefault(t, [])
                if i not in saida[t]:
                    saida[t].append(i)
        return saida
    f = next(x for x in d["tabelas"] if x["id"] == fid)
    saida = {}
    for i in d["idiomas"]:
        for c in LINHAS:
            for t in f["linhas"][i][c]:
                saida.setdefault(t, [])
                if i not in saida[t]:
                    saida[t].append(i)
    return saida


def _adjetivo(palavra, idioma):
    """O adjetivo relacional conhecido no idioma; None fora do léxico fechado."""
    return NOMES_POR_ADJETIVO.get(idioma, {}).get(palavra.lower())


def _padrao(termo, idioma):
    """(padrão, [variantes], motivo) da locução. `indeterminado` quando não é mecânica."""
    palavras = termo.split()
    if "-" in termo:
        return "indeterminado", [], "composto hifenizado"
    if len(palavras) == 2:
        a, b = palavras
        adj_a, adj_b = _adjetivo(a, idioma), _adjetivo(b, idioma)
        if adj_a and adj_b:
            return "indeterminado", [], "duas classes adjetivas"
        if adj_b:
            nome = NOMES_POR_ADJETIVO[idioma][b.lower()]
            return "N+ADJ", [f"{a} {PREPOSICAO_DE[idioma]} {nome}"], ""
        if adj_a:
            nome = NOMES_POR_ADJETIVO[idioma][a.lower()]
            return "ADJ+N", [f"{b} {PREPOSICAO_DE[idioma]} {nome}"], ""
    if len(palavras) == 3 and palavras[1].lower() in PREPOSICOES_LOCUCAO.get(idioma, set()):
        nome = palavras[2]
        adj = ADJETIVO_POR_NOME.get(idioma, {}).get(nome.lower())
        variantes = [f"{palavras[0]} {adj}"] if adj else []
        return "N+PREP+N", variantes, ""
    if len(palavras) > 1:
        if idioma == "en" and palavras[-1].lower().endswith("ing"):
            return "indeterminado", [], "gerúndio"
        return "indeterminado", [], "locução fora dos padrões reconhecidos"
    return None, [], ""


def _candidatos_singular(palavra, idioma):
    """Formas de singular possíveis da palavra, das terminações específicas para a genérica.

    A ordem é a prioridade: `educacionais` oferece `educacional` (regra -ais) antes de
    `educacionai` (regra -s), e a primeira forma que `plural_por_regra` confirma é a usada.
    """
    w = palavra.lower()
    c = []
    if w.endswith("ies") and len(w) > 3:
        c.append(palavra[:-3] + "y")
    if w.endswith("ais") and len(w) > 3:
        c.append(palavra[:-3] + "al")
    if w.endswith("eis") and len(w) > 3:
        c.append(palavra[:-3] + "el")
    if w.endswith("ois") and len(w) > 3:
        c.append(palavra[:-3] + "ol")
    if w.endswith("ns") and len(w) > 2:
        c.append(palavra[:-2] + "m")
    if w.endswith("ces") and len(w) > 3:
        c.append(palavra[:-3] + "z")
    if w.endswith("es") and len(w) > 2:
        c.append(palavra[:-2])
    if w.endswith("s") and len(w) > 1 and not w.endswith(("us", "ss", "is")):
        c.append(palavra[:-1])
    return list(dict.fromkeys(c))


def singular_por_regra(termo, idioma):
    """O singular mecânico de `termo` no idioma, ou None quando a inversão é ambígua."""
    from itertools import product                                    # noqa: PLC0415
    palavras = termo.split()
    if not palavras or idioma not in PREPOSICAO_DE:
        return None
    if idioma == "en":
        if any(p.lower() in PREPOSICOES_LOCUCAO["en"] for p in palavras[:-1]):
            return None
        escolhas = _candidatos_singular(palavras[-1], idioma)
        candidatos = [" ".join(palavras[:-1] + [x]) for x in escolhas]
    else:
        corte = next((k for k, p in enumerate(palavras)
                      if p.lower() in PREPOSICOES_LOCUCAO[idioma]), len(palavras))
        escolhas = [_candidatos_singular(p, idioma) for p in palavras[:corte]]
        if any(not e for e in escolhas):
            return None
        candidatos = [" ".join(list(x) + palavras[corte:]) for x in product(*escolhas)]
    validos = []
    for c in dict.fromkeys(candidatos):
        if c == termo:
            continue
        try:
            if plural_por_regra(c, idioma) == termo and c not in validos:
                validos.append(c)
        except Indecidivel:
            continue
    return validos[0] if validos else None


def analisa_termo(termo, idioma, padrao=True):
    """Análise de um termo: padrão, estado e variantes marcadas, sem tocar no texto.

    `estado` é `original` (termo de uma palavra, sem padrão a reconhecer), `derivado`
    (variante mecânica) ou `indeterminado` (locução que não se deixa transformar sem
    ambiguidade). A forma original está sempre em `termo`, e as variantes nunca a substituem.
    """
    saida = {"termo": termo, "idioma": idioma, "padrao": None, "estado": "original",
             "motivo": "", "variantes": []}
    singular = singular_por_regra(termo, idioma)
    if singular:
        saida["variantes"].append({"termo": singular, "classe": AD.DERIVACAO_SINGULAR,
                                   "origem": "singular", "estado": "derivado"})
    if padrao:
        padrao_, variantes, motivo = _padrao(termo, idioma)
        saida["padrao"] = padrao_
        if padrao_ == "indeterminado":
            saida["estado"] = "indeterminado"
            saida["motivo"] = motivo
        elif padrao_ and variantes:
            saida["estado"] = "derivado"
            for v in variantes:
                saida["variantes"].append({"termo": v, "classe": AD.DERIVACAO_PADRAO,
                                           "origem": f"padrão {padrao_}",
                                           "estado": "derivado"})
        elif padrao_:
            saida["estado"] = "original"
            saida["motivo"] = f"padrão {padrao_} reconhecido, sem variante mecânica"
    elif len(termo.split()) > 1:
        saida["motivo"] = "derivação de padrão desligada"
    return saida


def string_generica(d, fid, padrao=True):
    """Entradas da string genérica da faceta, na ordem da STR visual.

    Parte do núcleo do quadro (`nucleo`), não da STR do protocolo: a STR é saída paralela.
    Cada entrada é `{termo, idioma, classe, origem, estado, origem_termo}`. A forma original
    entra uma vez, com `classe = "original"`; as variantes entram logo depois e só se não
    repetirem um termo já presente. `origem_termo` é o termo do núcleo de que a entrada
    nasceu — o próprio termo, quando original — e permite ao adaptador aplicar a redução e os
    idiomas ao termo de origem, não só à variante. A função é somente leitura sobre o
    protocolo.
    """
    idioma_de = idiomas_do_termo(d, fid)
    originais = set(nucleo(d, fid))
    saida, vistos = [], {}

    def entra(termo, idioma, classe, origem, estado, origem_termo):
        if termo in vistos:
            e = saida[vistos[termo]]
            # Um termo que também é da STR visual nunca perde a classe original por ter
            # nascido antes como variante de outro termo.
            if termo in originais and e["classe"] != "original":
                e.update(classe="original", origem="original", estado=estado,
                         origem_termo=termo)
            return
        vistos[termo] = len(saida)
        saida.append({"termo": termo, "idioma": idioma, "classe": classe,
                      "origem": origem, "estado": estado, "origem_termo": origem_termo})

    for termo in nucleo(d, fid):
        idiomas = idioma_de.get(termo) or [None]
        for idioma in idiomas:
            if idioma is None:
                entra(termo, None, "original", "original", "original", termo)
                continue
            info = analisa_termo(termo, idioma, padrao)
            entra(termo, idioma, "original", "original", info["estado"], termo)
            for v in info["variantes"]:
                entra(v["termo"], idioma, v["classe"], v["origem"], v["estado"], termo)
    return saida


def textos_genericos(d, padrao=True):
    """{fid: texto genérico} de cada faceta, para a composição genérica, a partir do núcleo
    do quadro (não da STR do protocolo)."""
    return {fid: texto_str([x["termo"] for x in string_generica(d, fid, padrao)])
            for fid in d["strings"] if fid != FACETA_EXCLUIDOS}


def composicao_generica(d, padrao=True):
    """{expressão: composição genérica}, sem campo, filtro nem sintaxe de base."""
    fid_de = {s["id"]: fid for fid, s in d["strings"].items()
              if fid != FACETA_EXCLUIDOS}
    textos = textos_genericos(d, padrao)
    saida = {}
    for ident, grupos in d["expressoes"].items():
        partes = []
        for g in grupos:
            nomes = [textos[fid_de[x]] for x in g]
            partes.append(nomes[0] if len(nomes) == 1 else "(" + " OR ".join(nomes) + ")")
        saida[ident] = " AND ".join(partes)
    return saida


def tem_marca_de_base(texto, siglas=()):
    """A primeira marca de sintaxe ou sigla de base no texto, ou None.

    As siglas são as da tabela "Bases de dados" do protocolo e se procuram como palavra
    inteira: a saída do engine não pode conhecer a base, nem por sintaxe, nem por sigla.
    """
    marca = next((m for m in MARCAS_DE_BASE if m in texto), None)
    if marca:
        return marca
    for sigla in siglas:
        if re.search(rf"(?<!\w){re.escape(sigla)}(?!\w)", texto, re.IGNORECASE):
            return sigla
    return None


# ------------------------------------------------------------------------ gravação
def regrava_toml(texto, d, excecoes):
    """Texto de `[protocolo] expressoes` com o campo `string` de cada `[[strings]]` trocado
    pela STR esperada do quadro. Só o valor divergente muda; o resto fica igual byte a byte.
    O resultado é relido e tem de ser o dado lido com só as strings trocadas: senão a
    gravação é recusada (ProtocoloInvalido), e nada se grava."""
    dado = A.le_toml(texto)
    esperado = copy.deepcopy(dado)
    novas = {}
    for f in d["tabelas"]:
        termos, indecidiveis = esperada_str(d, f["id"], excecoes)
        if indecidiveis:
            raise ProtocoloInvalido(T_E_STRINGS, "; ".join(
                indecidivel(f["id"], e) for e in indecidiveis))
        novas[f["id"]] = texto_str(termos)
    termos_x, indec_x = esperada_str(d, FACETA_EXCLUIDOS, excecoes)
    # A STRX com plural indecidível não é regravada aqui: `expressoes gerar --gravar` e
    # `protocolo validar --expressoes` a reprovam até a contagem ser declarada, e
    # `termos validar --gravar` ainda precisa criar a tabela que a recebe.
    gerar_x = not indec_x
    indice_x = next((i for i, item in enumerate(dado["strings"])
                     if item["faceta"] == FACETA_EXCLUIDOS), None)
    if gerar_x and indice_x is not None and termos_x:
        novas[FACETA_EXCLUIDOS] = texto_str(termos_x)
    for i, item in enumerate(dado["strings"]):
        nova = novas.get(item["faceta"])
        if nova is None or item["string"].strip() == nova:
            continue
        esperado["strings"][i]["string"] = nova
        try:
            texto = A.troca(texto, ("strings", i, "string"), A.valor(nova))
        except A.EdicaoImpossivel as e:
            raise ProtocoloInvalido(T_E_STRINGS, f"{item['id']}: string não isolável para "
                                                   f"a gravação ({e})") from None
    if gerar_x and indice_x is None and termos_x:
        nova = texto_str(termos_x)
        texto = _insere_str_excluidos(texto, nova)
        esperado["strings"].append({"id": ID_STR_EXCLUIDOS,
                                    "faceta": FACETA_EXCLUIDOS, "string": nova})
    elif gerar_x and indice_x is not None and not termos_x:
        texto = _retira_str_excluidos(texto, indice_x)
        esperado["strings"].pop(indice_x)
    if not A.confere(texto, esperado):
        raise ProtocoloInvalido(T_E_STRINGS, "as STRs regravadas não se relêem como o "
                                               "esperado")
    return texto


def _bloco_str_excluidos(nova):
    """O bloco TOML de uma STRX nova, no formato de `[[strings]]`."""
    return ("[[strings]]\n"
            f"id = {A.valor(ID_STR_EXCLUIDOS)}\n"
            f"faceta = {A.valor(FACETA_EXCLUIDOS)}\n"
            f"string = {A.valor(nova)}\n")


def _insere_str_excluidos(texto, nova):
    """Acrescenta o bloco `[[strings]]` da STRX ao fim da seção de strings do texto."""
    cab = A.cabecalhos(texto)
    strs = [pos for p, pos in cab if len(p) == 2 and p[0] == "strings"]
    corte = min((pos for p, pos in cab if pos > max(strs, default=-1)), default=len(texto))
    antes = texto[:corte]
    if not antes.endswith("\n\n"):
        antes += "\n" if antes.endswith("\n") else "\n\n"
    bloco = _bloco_str_excluidos(nova)
    try:
        return antes + bloco + ("\n" if corte < len(texto) else "") + texto[corte:]
    except Exception as e:                                      # noqa: BLE001
        raise ProtocoloInvalido(T_E_STRINGS,
                                f"{ID_STR_EXCLUIDOS} não isolável para a gravação ({e})")


def _retira_str_excluidos(texto, indice):
    """Retira do texto o bloco `[[strings]]` do índice `indice` (a STRX)."""
    cab = A.cabecalhos(texto)
    alvo = next((pos for p, pos in cab if p == ("strings", indice)), None)
    if alvo is None:
        raise ProtocoloInvalido(T_E_STRINGS,
                                f"{ID_STR_EXCLUIDOS}: bloco não localizado para a retirada")
    fim = min((pos for p, pos in cab if pos > alvo), default=len(texto))
    if fim < len(texto):
        return texto[:alvo] + texto[fim:]
    return texto[:alvo].rstrip("\n") + "\n"


# ------------------------------------------------------------------------ comando
def gera(ctx, gravar=False, saida=print):
    """Compara as STRs do protocolo com as geradas e, com `gravar`, regrava o arquivo de
    `[protocolo] expressoes` pelo `Contexto` (design D3): a conferência do arquivo contra o
    que a execução leu é de `ctx.grava`, e a recusa deixa o arquivo como está e nada grava.
    Devolve o código de saída.
    """
    d = ctx.protocolo()
    excecoes = le_excecoes(ctx)
    duplicados = problemas_atribuicao(d)
    difs = diferencas(d, excecoes)
    indecidiveis = any(dif["indecidiveis"] for dif in difs.values())

    for fid in sorted(difs):
        for linha in descreve(fid, difs[fid], d):
            saida(linha)
    if not difs:
        detalhe("Nenhuma diferença: as STRs do protocolo são as geradas do quadro.",
                emite=saida)
    if duplicados:
        saida("ATRIBUIÇÃO ÚNICA VIOLADA:")
        for p in duplicados:
            saida(f"  - {p}")

    def acao_duplicados():
        return (f"retirar a forma repetida da faceta indevida no quadro terminológico "
                f"(`{ctx.config.valor('protocolo.controle_terminologico')}`) e executar "
                f"`{CMD} termos padronizar --gravar`")

    if indecidiveis:
        saida("\nPlural indecidível: a STR não se gera sem a contagem declarada. "
              + ("Nada foi gravado." if gravar else "Ensaio: nada foi gravado."))
        registra_resumo(f"conferido: plural indecidível em {len(difs)} faceta(s); "
                        + ("nada foi gravado" if gravar else "ensaio, nada foi gravado"))
        return reprova(
            f"declarar a contagem do termo na tabela do termo em "
            f"`{ctx.config.valor('protocolo.termos')}` e executar `{CMD_GERAR}`")
    if not gravar:
        if difs or duplicados:
            saida("\nEnsaio: nada foi gravado.")
            registra_resumo(f"conferido: {len(difs)} faceta(s) com diferença, "
                            f"{len(duplicados)} violação(ões) de atribuição única; ensaio, "
                            f"nada foi gravado")
            acoes = []
            if difs:
                acoes.append(f"executar `{CMD_GERAR}`")
            if duplicados:
                acoes.append(acao_duplicados())
            return reprova(*acoes)
        registra_resumo("conferido: as STRs do protocolo são as geradas do quadro; "
                        "nada foi gravado")
        return Saida.OK
    if duplicados:
        saida("\nGravação recusada: o quadro tem termo em mais de uma faceta, e as STRs "
              "geradas se implicariam. Nada foi gravado.")
        registra_resumo(f"gravação recusada: {len(duplicados)} violação(ões) de atribuição "
                        f"única no quadro; nada foi gravado")
        return reprova(acao_duplicados())
    if not difs:
        registra_resumo("conferido: as STRs do protocolo são as geradas do quadro; "
                        "nada foi gravado")
        return Saida.OK
    try:
        novo = regrava_toml(ctx.arquivos_do_protocolo["expressoes"], d, excecoes)
    except ProtocoloInvalido as e:
        saida(f"\nGravação recusada: {e}. Nada foi gravado.")
        registra_resumo(f"gravação recusada: as STRs não se regeneram ({e}); "
                        f"nada foi gravado")
        return reprova(f"corrigir a causa indicada na geração das STRs e executar "
                       f"`{CMD_GERAR}`")
    try:
        ctx.grava(("protocolo", "expressoes"), novo)
    except FonteMudou:
        saida("\nGravação recusada: o protocolo mudou durante a execução. Nada foi gravado.")
        registra_resumo("gravação recusada: o protocolo mudou durante a execução; "
                        "nada foi gravado")
        return reprova(f"corrigir a causa da mudança em `[protocolo] expressoes` e repetir "
                       f"`{CMD_GERAR}`")
    saida(f"\nGravado: {len(difs)} STR(s) em "
          f"{ctx.config.arquivos_do_protocolo()['expressoes']}.")
    registra_resumo(f"gerado e gravado: {len(difs)} STR(s) em `[protocolo] expressoes`")
    return Saida.OK


def cmd_gerar(ctx, a):
    return gera(ctx, gravar=getattr(a, "gravar", False))
