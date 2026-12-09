"""Geração das strings de busca por faceta (STR) a partir do quadro terminológico.

A STR esperada de uma faceta é a união dos termos das linhas "Termo livre", "Descritores
correspondentes" e "Termos sinônimos ou relacionados" do QT dessa faceta, nos idiomas do
cabeçalho, menos os subsumidos por outro termo da mesma STR. A STR é transformação básica do
quadro para validação visual, e não string executável (G.LINHAS_CT). O quadro é a fonte; a
tabela "Strings de busca por faceta" do protocolo é saída de geração, regravada por
`termos validar --gravar` (o `strings gerar --gravar` continua como reparo manual) e conferida
por `documentos validar`.

Subsunção (D2): `a` subsume `b` quando as palavras de `a` aparecem, contíguas e na mesma
ordem, em `b`, com a mesma grafia — acento e hífen inclusive, sem flexão. A regra é
conservadora porque o tratamento de diacrítico e de hífen pelas bases não está medido:
deixar de retirar custa comprimento; retirar demais custa recall.
"""

import copy
import functools
import os
import re
import tempfile
import tomllib

from . import gramatica as G
from . import toml_edicao as E
from . import toml_texto as T
from .erros import ProtocoloInvalido
from .flexao import Indecidivel, plural_por_regra
from .leitura import LINHAS
from .markdown import normaliza, normaliza_termo
from .saida import Saida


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


def texto_str(termos):
    """A célula de string: termos entre aspas ligados por OR, entre parênteses."""
    return "(" + " OR ".join(f'"{t}"' for t in termos) + ")"


def diferencas(d):
    """Diferença de cada faceta entre a STR do protocolo e a esperada.

    {fid: {"esperada", "subsumidos", "acrescentar", "retirar", "duplicados", "ordem"}}, só
    para as facetas que diferem. `duplicados` é {termo: ocorrências} dos termos que a STR do
    protocolo traz mais de uma vez; `ordem` é verdadeiro quando os termos coincidem, sem
    duplicidade, e só a ordem difere.
    """
    saida = {}
    for f in d["tabelas"]:
        fid = f["id"]
        termos, sub = esperada(f, d["idiomas"])
        atual = d["strings"][fid]["literais"]
        duplicados = d["strings"][fid].get("repetidos", {})
        if atual == termos and not duplicados:
            continue
        a_mais = [t for t in atual if t not in termos]
        a_menos = [t for t in termos if t not in atual]
        saida[fid] = {"esperada": termos, "subsumidos": sub,
                      "acrescentar": a_menos, "retirar": a_mais, "duplicados": duplicados,
                      "ordem": not a_mais and not a_menos and not duplicados}
    return saida


def duplicidade(termo, vezes):
    """A mensagem única da duplicidade, usada pela geração e por `documentos validar`."""
    return f"{termo!r} em DUPLICIDADE: {vezes} ocorrências na STR; a STR gerada o traz uma vez"


def descreve(fid, dif, d):
    """Linhas legíveis da diferença de uma faceta, com o motivo de cada retirada."""
    sid = d["strings"][fid]["id"]
    if dif["ordem"]:
        return [f"{sid} ({fid}): mesmos termos, ordem diferente da do quadro"]
    saida = [f"{sid} ({fid}): {len(dif['acrescentar'])} a acrescentar, "
             f"{len(dif['retirar'])} a retirar, {len(dif['duplicados'])} em duplicidade"]
    for t, n in dif["duplicados"].items():
        saida.append(f"    ! {duplicidade(t, n)}")
    for t in dif["acrescentar"]:
        saida.append(f"    + {t!r}")
    for t in dif["retirar"]:
        if t in dif["subsumidos"]:
            motivo = f"subsumido por {dif['subsumidos'][t]!r}"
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


def problemas_str(d):
    """Problemas de STR divergente da esperada, para `documentos validar`."""
    saida = []
    for fid, dif in sorted(diferencas(d).items()):
        sid = d["strings"][fid]["id"]
        if dif["ordem"]:
            saida.append(f"{sid}: mesmos termos da STR gerada, em ordem diferente da do "
                         f"quadro; corrigir com `termos validar --gravar` (detalhe em "
                         f"`strings gerar`)")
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
        saida.append(f"{sid}: difere da STR gerada do quadro de {fid} — "
                     f"{'; '.join(partes)}; corrigir com `termos validar --gravar` "
                     f"(detalhe em `strings gerar`)")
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
    """{termo: [idiomas]} do quadro da faceta: o idioma de cada termo da STR."""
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
        saida["variantes"].append({"termo": singular, "classe": G.DERIVACAO_SINGULAR,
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
                saida["variantes"].append({"termo": v, "classe": G.DERIVACAO_PADRAO,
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

    Cada entrada é `{termo, idioma, classe, origem, estado, origem_termo}`. A forma original
    entra uma vez, com `classe = "original"`; as variantes entram logo depois e só se não
    repetirem um termo já presente. `origem_termo` é o termo da STR visual de que a entrada
    nasceu — o próprio termo, quando original — e permite ao adaptador aplicar a redução e os
    idiomas ao termo de origem, não só à variante. A função é somente leitura sobre o
    protocolo.
    """
    idioma_de = idiomas_do_termo(d, fid)
    originais = set(d["strings"][fid]["literais"])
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

    for termo in d["strings"][fid]["literais"]:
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
    """{fid: texto genérico} de cada faceta, para a composição genérica."""
    return {fid: texto_str([x["termo"] for x in string_generica(d, fid, padrao)])
            for fid in d["strings"]}


def composicao_generica(d, padrao=True):
    """{expressão: composição genérica}, sem campo, filtro nem sintaxe de base."""
    fid_de = {s["id"]: fid for fid, s in d["strings"].items()}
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
def regrava_toml(texto, d):
    """Texto de `[protocolo] expressoes` com o campo `string` de cada `[[strings]]` trocado
    pela STR esperada do quadro. Só o valor divergente muda; o resto fica igual byte a byte.
    O resultado é relido e tem de ser o dado lido com só as strings trocadas: senão a
    gravação é recusada (ProtocoloInvalido), e nada se grava."""
    dado = tomllib.loads(texto)
    esperado = copy.deepcopy(dado)
    novas = {f["id"]: texto_str(esperada(f, d["idiomas"])[0]) for f in d["tabelas"]}
    for i, item in enumerate(dado["strings"]):
        nova = novas.get(item["faceta"])
        if nova is None or item["string"].strip() == nova:
            continue
        esperado["strings"][i]["string"] = nova
        try:
            texto = E.troca(texto, ("strings", i, "string"), T.valor(nova))
        except E.EdicaoImpossivel as e:
            raise ProtocoloInvalido(G.T_E_STRINGS, f"{item['id']}: string não isolável para "
                                                   f"a gravação ({e})") from None
    if not E.confere(texto, esperado):
        raise ProtocoloInvalido(G.T_E_STRINGS, "as STRs regravadas não se relêem como o "
                                               "esperado")
    return texto


def mudou_desde_a_leitura(bruto, lido):
    """O arquivo relido do disco (`bruto`, sem tradução de quebra de linha) difere do texto que
    a execução leu (`lido`)? Se difere, a gravação é recusada: a edição feita depois da leitura
    não se perde."""
    return bruto.replace("\r\n", "\n") != lido


def grava_atomico(caminho, texto):
    """Grava num temporário do mesmo diretório e renomeia: falha no meio não toca o arquivo."""
    pasta = os.path.dirname(os.path.abspath(caminho))
    fd, tmp = tempfile.mkstemp(dir=pasta, prefix=".tmp_", suffix=os.path.splitext(caminho)[1] or ".md")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(texto)
        try:
            os.chmod(tmp, os.stat(caminho).st_mode & 0o7777)
        except FileNotFoundError:
            pass
        os.replace(tmp, caminho)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


# ------------------------------------------------------------------------ comando
def gera(ctx, gravar=False, caminho=None, saida=print):
    """Compara as STRs do protocolo com as geradas e, com `gravar`, regrava `caminho`.

    `caminho` é o arquivo do protocolo (padrão: o da configuração); o autoteste passa uma
    cópia temporária. Devolve o código de saída.
    """
    d = ctx.protocolo()
    duplicados = problemas_atribuicao(d)
    difs = diferencas(d)

    for fid in sorted(difs):
        for linha in descreve(fid, difs[fid], d):
            saida(linha)
    if not difs:
        saida("Nenhuma diferença: as STRs do protocolo são as geradas do quadro.")
    if duplicados:
        saida("ATRIBUIÇÃO ÚNICA VIOLADA:")
        for p in duplicados:
            saida(f"  - {p}")

    if not gravar:
        if difs or duplicados:
            saida("\nEnsaio: nada foi gravado.")
            return Saida.REPROVADO
        return Saida.OK
    if duplicados:
        saida("\nGravação recusada: o quadro tem termo em mais de uma faceta, e as STRs "
              "geradas se implicariam. Nada foi gravado.")
        return Saida.REPROVADO
    if not difs:
        return Saida.OK
    caminho = caminho or ctx.config.arquivos_do_protocolo()["expressoes"]
    # O arquivo corrente é relido imediatamente antes de gravar, sem tradução de quebra de
    # linha: o restante fica igual byte a byte, e a edição feita depois da leitura não se
    # perde — a gravação é recusada.
    with open(caminho, encoding="utf-8", newline="") as fh:
        bruto = fh.read()
    lido = bruto.replace("\r\n", "\n")
    if mudou_desde_a_leitura(bruto, ctx.arquivos_do_protocolo["expressoes"]):
        saida("\nGravação recusada: o protocolo mudou durante a execução. Nada foi gravado.")
        return Saida.REPROVADO
    try:
        novo = regrava_toml(lido, d)
    except ProtocoloInvalido as e:
        saida(f"\nGravação recusada: {e}. Nada foi gravado.")
        return Saida.REPROVADO
    grava_atomico(caminho, novo.replace("\n", "\r\n") if "\r\n" in bruto else novo)
    saida(f"\nGravado: {len(difs)} STR(s) em {caminho}.")
    return Saida.OK


def cmd_gerar(ctx, a):
    return gera(ctx, gravar=getattr(a, "gravar", False))
