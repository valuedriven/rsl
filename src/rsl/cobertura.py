"""Cobertura de cada base: os blocos compostos da fonte do procedimento de busca medidos
contra a string (STR) do protocolo.

As conferências leem o derivado da base (`da_base(...).derivado`): a fonte e a estrutura dos
blocos que o compositor monta, com os termos de cada faceta em cada consulta. Nada se
reconhece pelo texto do bloco. Continuam independentes do código de composição: o que o
compositor deveria ter posto é recalculado aqui, da STR, da fonte e da flexão, para que um
compositor errado reprove.

A cobertura é medida contra o vocabulário vigente — os termos da STR do protocolo, nos
idiomas que o procedimento de busca declara, sem filtro por linha do QT — e contra a redução própria da base,
declarada termo a termo: termo vigente ausente e não declarado reprova, e termo da base que
não derive da STR também, inclusive o que só conste do quadro terminológico. A cobertura por
faceta sai como número, porque é ela que mede o preço da forma de cada base.
"""

import functools
import re

from .dominio.expressoes import PAPEL_EXECUTADA
from . import adaptadores as A
from .achados import Achado, FORA_DA_LISTA
from .dominio.termos import (FACETA_EXCLUIDOS, Indecidivel, formas, formas_de_numero,
                             nao_contavel, vetadas)
from .geracao import analisa_termo, nucleo, subsume
from .adaptadores import MODO_CURADA, MODOS_EXECUCAO
from .dominio.comum import sem_repeticao
from .dominio.controle_terminologico import LINHAS
from .markdown import normaliza
from .memo import digest

# Palavras de ligação não distinguem termo de termo: "característica do aluno" e
# "características dos alunos" são o mesmo termo qualificado, não dois.
FUNCIONAIS = {"de", "do", "da", "dos", "das", "del", "de", "los", "las", "el", "la",
              "of", "and", "the", "in", "for", "to", "a", "e", "o", "os", "as", "no",
              "na", "nos", "nas", "em", "en", "y", "con", "com", "por", "para"}


def _tokens(s):
    return normaliza(s).split()


@functools.lru_cache(maxsize=65536)
def _conteudo(s):
    """Tokens de conteúdo: a palavra de ligação sai, o termo fica.

    Folha pura da string (regra de `memo`): a tupla guardada é imutável, e a comparação par
    a par de `_mesmo_termo` deixa de normalizar o mesmo termo a cada par."""
    return tuple(t for t in _tokens(s) if t not in FUNCIONAIS)


@functools.lru_cache(maxsize=65536)
def _candidatos(tok):
    """Formas de singular do token; duas palavras casam se as formas se tocam.

    Não é lematização: é reconhecimento de flexão de número e de gênero sobre a forma já sem
    acento — plural em -s, -es, -ies, -ais, -eis e -coes —, que é o que os procedimentos de
    busca declaram como desdobramento morfológico.
    """
    c = {tok}
    for sufixo, troca in (("ies", "y"), ("coes", "cao"), ("ais", "al"), ("eis", "el")):
        if tok.endswith(sufixo) and len(tok) > len(sufixo) + 1:
            c.add(tok[:-len(sufixo)] + troca)
    if tok.endswith("s") and len(tok) > 3:
        c.add(tok[:-1])
    if tok.endswith("es") and len(tok) > 4:
        c.add(tok[:-2])
    return frozenset(c)


def _mesmo_termo(a, b):
    """Mesmo termo, admitida a flexão de número e gênero e a palavra de ligação."""
    ta, tb = _conteudo(a), _conteudo(b)
    if not ta or not tb:
        return False
    def cobre(xs, ys):
        return all(any(_candidatos(x) & _candidatos(y) for y in ys) for x in xs)
    return cobre(ta, tb) and cobre(tb, ta)


def _radical_alcanca(termo, consulta):
    """O termo `consulta`, da string da base, alcança `termo` pela forma radical.

    Alcança quando `consulta` está contido em `termo`, por inteiro e na mesma ordem: palavra
    solta casa a palavra em qualquer posição do termo, e frase entre aspas só casa o termo que
    a contém inteira. Partilhar uma palavra não é alcance — `"ontology engineering"` não
    alcança `ontological engineering` —, e a flexão admitida é a de número e gênero de
    `_candidatos`, não a derivação: `ontology` não alcança `ontological`.
    """
    tt, tc = _conteudo(termo), _conteudo(consulta)
    if not tt or not tc or len(tc) > len(tt):
        return False
    return any(all(_candidatos(tt[i + j]) & _candidatos(tc[j]) for j in range(len(tc)))
               for i in range(len(tt) - len(tc) + 1))


def _radical_sem_alcance(base):
    """Linhas da redução cujo motivo invoca a forma radical sem que a string as alcance.

    O motivo escrito é afirmação sobre a busca, e afirmação se confere: linha declarada como
    alcançada pela forma radical que nenhum termo da string alcança é perda de recall com o
    rótulo de cobertura.
    """
    decl = base.get("declaracao") or {}
    radical = A.DERIVACAO_RADICAL in set(decl.get("derivacoes") or [])
    saida = []
    for e in decl.get("exclusoes", []):
        if A.MOTIVO_RADICAL not in normaliza(e["motivo"]):
            continue
        achados = [x for s in base["facetas"] if s["faceta"] == e["faceta"] for x in s["termos"]]
        if not radical:
            saida.append((e, "o procedimento de busca não declara a derivação radical"))
        elif not any(_radical_alcanca(e["termo"], a) for a in achados):
            saida.append((e, "nenhum termo da string o contém"))
    return saida


def _vocabulario(fid, d, decl):
    """Vocabulário de uma faceta para uma base.

    Devolve (vigentes, fora_da_string): `vigentes` são os termos da STR do protocolo nos
    idiomas que o procedimento de busca declara, em todas as linhas do QT, classificados pelo
    quadro; `fora_da_string` são os termos do quadro da faceta, em qualquer idioma, que a
    STR não traz. O quadro é vocabulário de referência; o que vale para a busca é a STR.
    """
    f = next(x for x in d["tabelas"] if x["id"] == fid)
    idiomas = decl.get("idiomas", {}).get(fid) or list(d["idiomas"])
    na_str = {normaliza(x) for x in d["strings"][fid]["termos"]}
    # Repetição exata, não normalizada: `ontologia` (pt) e `ontología` (es) são termos
    # distintos da STR, e a base pode distinguir o acento.
    tabela = list(dict.fromkeys(x for i in idiomas for c in LINHAS
                                for x in f["linhas"][i][c]))
    vigentes = [x for x in tabela if normaliza(x) in na_str]
    quadro = sem_repeticao([x for i in d["idiomas"] for c in LINHAS
                             for x in f["linhas"][i][c]])
    fora = [x for x in quadro if normaliza(x) not in na_str]
    return vigentes, fora


def _subsumido_por(termo_quadro, fid, d):
    """Termo da STR da faceta que subsume o termo do quadro, na regra da geração; ou None."""
    return next((x for x in nucleo(d, fid) if subsume(x, termo_quadro)), None)


def subsumidos_na_base(base, d):
    """[(faceta, termo da base, termo do quadro, termo da STR que o subsume)].

    É relato, não reprovação: o subsumido no mesmo campo do termo que o subsume é
    redundância a retirar do procedimento de busca; em campo próprio, é especificidade de campo.
    """
    saida = []
    for fid in sorted(d["strings"]):
        if fid == FACETA_EXCLUIDOS:
            continue
        _, fora = _vocabulario(fid, d, base.get("declaracao") or {})
        for s in base["facetas"]:
            if s["faceta"] != fid:
                continue
            for termo in s["termos"]:
                p = next((x for x in fora if _mesmo_termo(termo, x)), None)
                por = p and _subsumido_por(p, fid, d)
                if por:
                    saida.append((fid, s.get("id", fid), termo, por))
    return saida


def _truncamento_alcanca(termo, achados):
    """Algum termo truncado (`radical*`) da string alcança o termo, em qualquer número."""
    alvo = normaliza(termo)
    for a in achados:
        if a.endswith("*"):
            prefixo = normaliza(a.rstrip("*"))
            if prefixo and re.search(r"(?:^| )" + re.escape(prefixo), alvo):
                return True
    return False


def _idiomas_do_termo(d, fid):
    f = next(x for x in d["tabelas"] if x["id"] == fid)
    saida = {}
    for i in d["idiomas"]:
        for c in LINHAS:
            for x in f["linhas"][i][c]:
                saida.setdefault(x, set()).add(i)
    return saida


def listas_a_mao(base):
    """[(faceta, rótulo, [termos])] das listas de termos que se escrevem à mão na fonte: os
    blocos de string e de subconjunto e as consultas da forma curada (termos entre aspas)."""
    saida = [(s["faceta"], s["id"], s["termos"]) for s in base["facetas"]
             if not s.get("radical")]
    faceta_de = {}
    for c in base.get("curadas", []):
        for fid in c["facetas"]:
            faceta_de.setdefault(fid, []).append(c)
    for fid, cs in faceta_de.items():
        termos = [m for c in cs for m in re.findall(r'"([^"]+)"', c["consulta"])]
        saida.append((fid, "forma curada", termos))
    return saida


def numero_unico_na_base(base, d, excecoes):
    """[(faceta, termo da STR, idioma, lista)] presentes numa lista da base numa só forma de
    número, em idioma de plural explícito. Não conta o termo `nao_contavel`, o de forma
    vetada, o indecidível sem exceção (que já reprova a geração) e o alcançado por
    truncamento."""
    decl = base.get("declaracao") or {}
    plural = decl.get("plural") or {}
    saida = []
    for fid in sorted(d["strings"]):
        if fid == FACETA_EXCLUIDOS:
            continue
        idioma_de = _idiomas_do_termo(d, fid)
        da_faceta = decl.get("idiomas", {}).get(fid, [])
        for f_, rotulo, termos in listas_a_mao(base):
            if f_ != fid:
                continue
            presentes = {normaliza(x) for x in termos}
            literais = nucleo(d, fid)
            ja = formas_de_numero(literais, lambda x: idioma_de.get(x, ()), excecoes)
            for t in literais:
                if normaliza(t) not in presentes or _truncamento_alcanca(t, termos) or t in ja:
                    continue
                for i in sorted(idioma_de.get(t, ())):
                    if i not in da_faceta or plural.get(i) != A.PLURAL_EXPLICITO:
                        continue
                    if nao_contavel(t, i, excecoes) or vetadas(t, i, excecoes):
                        continue
                    try:
                        fs = [x for x, _ in formas(t, i, excecoes)]
                    except Indecidivel:
                        continue
                    if fs and not any(normaliza(x) in presentes for x in fs):
                        saida.append((fid, t, i, rotulo))
    return saida


def consultas_executaveis(base):
    """[(expressão, rótulo, texto)] de cada consulta que vai à base."""
    return [(ident, c["rotulo"] or c["id"], c["texto"])
            for ident, e in sorted(base["expressoes"].items()) for c in e["consultas"]]


def maior_consulta(base):
    """(comprimento, expressão, rótulo) da consulta executável mais longa, ou None."""
    consultas = consultas_executaveis(base)
    if not consultas:
        return None
    ident, rotulo, texto = max(consultas, key=lambda c: len(c[2]))
    return len(texto), ident, rotulo


def _variantes(fid, d, classes=None, idiomas=None):
    """{classe: {termo original: [variantes]}} do engine para a faceta.

    Sem `classes`, todas as classes; com, só as declaradas. Sem `idiomas`, todos os idiomas
    do termo; com, só os que a base declara. Serve à conferência, que recalcula as formas
    esperadas sem confiar no compositor.
    """
    idioma_de = _idiomas_do_termo(d, fid)
    saida = {}
    for termo in nucleo(d, fid):
        for idioma in idioma_de.get(termo, ()):
            if idiomas is not None and idioma not in idiomas:
                continue
            info = analisa_termo(termo, idioma)
            for v in info["variantes"]:
                if classes is not None and v["classe"] not in classes:
                    continue
                saida.setdefault(v["classe"], {}).setdefault(termo, []).append(v["termo"])
    return saida


def esperado_por_faceta(base, d, excecoes):
    """{faceta: termos} que os blocos da base têm de trazer, recalculado sem o compositor:
    os vigentes da STR visual, as variantes das classes declaradas (`singular`, `padrao`), as
    formas de número (`morfologia`) e a forma radical, mais os subconjuntos declarados."""
    fonte = base["fonte"]
    dado = fonte["dado"]
    decl = base["declaracao"]
    modos = set(decl.get("derivacoes") or [])
    radical = {r["faceta"]: r["termos"] for r in dado.get("radical", [])}
    saida = {}
    for fid in d["strings"]:
        if fid == FACETA_EXCLUIDOS:
            continue
        if fid in radical:
            saida[fid] = set(radical[fid])
            continue
        vigentes_, _ = _vocabulario(fid, d, decl)
        reduzidos = {normaliza(e["termo"]) for e in decl.get("exclusoes", [])
                     if e["faceta"] == fid}
        originais = [x for x in vigentes_ if normaliza(x) not in reduzidos]
        termos = list(originais)
        for classe, por_termo in _variantes(fid, d, modos,
                                            idiomas=set(decl["idiomas"].get(fid, []))).items():
            for termo, variantes in por_termo.items():
                if termo not in originais:
                    continue
                termos += [v for v in variantes
                           if v not in termos and normaliza(v) not in reduzidos]
        if A.DERIVACAO_MORFOLOGIA in modos:
            termos = _com_plurais(termos, fid, d, decl, excecoes)
        saida[fid] = set(termos)
    for s in dado.get("subconjuntos", []):
        termos = list(s["termos"])
        if A.DERIVACAO_MORFOLOGIA in modos:
            termos = _com_plurais(termos, s["faceta"], d, decl, excecoes)
        saida[s["faceta"]] |= set(termos)
    return saida


def _com_plurais(termos, fid, d, decl, excecoes):
    idioma_de = _idiomas_do_termo(d, fid)
    ja = formas_de_numero(list(nucleo(d, fid)) + list(termos),
                          lambda x: idioma_de.get(x, ()), excecoes)
    saida = list(termos)
    for t in termos:
        if t in ja:
            continue
        for i in idioma_de.get(t, ()):
            if i in decl["idiomas"].get(fid, []) and \
                    decl["plural"].get(i) == A.PLURAL_EXPLICITO:
                try:
                    saida += [x for x, _ in formas(t, i, excecoes)]
                except Indecidivel:
                    pass
    return saida


def _facetas_da_composicao(d, ident):
    """Facetas exigidas por uma expressão, pela composição lida do protocolo."""
    faceta_de = {s["id"]: fid for fid, s in d["strings"].items()
                 if fid != FACETA_EXCLUIDOS}
    return sorted({faceta_de[x] for g in d["expressoes"][ident] for x in g})


def _ordem_criterio(cid):
    return int(cid[2:])


def cobertura_base(base, d, excecoes=None, memo=None):
    """Problemas da base: critérios, vocabulário, plural, teto, expressões e execução.

    Com o derivado vindo do memo (`_memo_chave`), a cobertura fica na mesma chave, mais o
    digest das exceções de flexão. Compositor injetado não traz `_memo_chave` e é sempre
    recalculado; a lista devolvida é cópia, porque o chamador pode acrescentar problemas."""
    memo = memo if memo is not None else base.get("_memo")
    chave = base.get("_memo_chave")
    if memo is None or chave is None:
        return _cobertura_base(base, d, excecoes)
    return list(memo.pega("cobertura_base", (chave, digest(excecoes or {})),
                          lambda: _cobertura_base(base, d, excecoes)))


def _cobertura_base(base, d, excecoes=None):
    excecoes = excecoes or {}
    problemas = []
    decl = base.get("declaracao") or {}
    modos = set(decl.get("derivacoes") or [])
    fonte = f"fonte {base['base']['fonte']}"

    # Os IDs de [[criterios]] são os do protocolo: renumerar o protocolo sem atualizar a
    # fonte deixaria a triagem aplicando um critério que o documento já não nomeia.
    protocolo = {c["id"] for c in d["criterios"]}
    citados = set(base.get("criterios") or [])
    for cid in sorted(citados - protocolo, key=_ordem_criterio):
        problemas.append(f"{fonte}: cita {cid}, que não existe na tabela de critérios do "
                         f"protocolo")
    for cid in sorted(protocolo - citados, key=_ordem_criterio):
        problemas.append(f"{fonte}: não cita {cid}, que o protocolo declara")

    esperado_flexionado = esperado_por_faceta(base, d, excecoes or {})
    for fid in sorted(d["strings"]):
        if fid == FACETA_EXCLUIDOS:
            continue
        if not decl.get("idiomas", {}).get(fid):
            problemas.append(f"{fid}: a declaração de cobertura não declara idiomas")
        esperados, fora = _vocabulario(fid, d, decl)
        achados = [x for s in base["facetas"] if s["faceta"] == fid for x in s["termos"]]
        excluidos = [e["termo"] for e in decl.get("exclusoes", []) if e["faceta"] == fid]
        todas = _variantes(fid, d)
        if A.DERIVACAO_MORFOLOGIA not in modos:
            formas_m = _com_plurais(esperados, fid, d, decl, excecoes or {})
            todas[A.DERIVACAO_MORFOLOGIA] = {
                t: [f for f in formas_m if f != t] for t in esperados}
        declaradas = {c: v for c, v in todas.items() if c in modos}
        nao_declaradas = {c: v for c, v in todas.items() if c not in modos}
        for termo in esperados:
            if any(_mesmo_termo(termo, a) for a in achados):
                continue
            # A variante de uma classe declarada também cobre o termo da STR visual: a base
            # pode usar a forma derivada no lugar da original, sem perder a cobertura.
            if any(_mesmo_termo(termo, original)
                   and any(_mesmo_termo(v, a) for v in vs for a in achados)
                   for por_termo in declaradas.values()
                   for original, vs in por_termo.items()):
                continue
            if A.DERIVACAO_RADICAL in modos and any(_radical_alcanca(termo, a) for a in achados):
                continue
            if any(_mesmo_termo(termo, e) for e in excluidos):
                continue
            problemas.append(Achado(
                f"{fid}: {termo!r} está no protocolo, não está nos blocos desta base e não "
                f"consta da redução declarada", FORA_DA_LISTA))
        for termo in achados:
            # A forma de número por regra ou por exceção vem do recálculo independente do
            # compositor (`esperado_por_faceta`); a heurística de `_mesmo_termo` não conhece
            # todas as terminações (-m/-ns, -ão/-ões, -il/-is, -z/-ces).
            if termo in esperado_flexionado.get(fid, ()):
                continue
            if termo in esperados:
                continue
            # Classe não declarada: a forma está no bloco, mas a base não a autorizou. A
            # mensagem nomeia a classe e o termo, e não se confunde com termo inventado.
            classe = next((c for c, por_termo in nao_declaradas.items()
                           if any(_mesmo_termo(termo, v) for vs in por_termo.values()
                                  for v in vs)), None)
            if classe:
                problemas.append(f"{fid}: {termo!r} está nos blocos desta base como variante "
                                 f"da classe {classe!r}, que a fonte não declara em "
                                 f"[cobertura] derivacoes")
                continue
            if any(_mesmo_termo(termo, p) for p in esperados):
                continue
            so_quadro = next((p for p in fora if _mesmo_termo(termo, p)), None)
            if so_quadro and _subsumido_por(so_quadro, fid, d):
                continue
            if so_quadro:
                problemas.append(f"{fid}: {termo!r} está nos blocos desta base e não está na "
                                 f"string do protocolo (consta só do quadro: {so_quadro!r})")
                continue
            if A.DERIVACAO_RADICAL in modos and any(_radical_alcanca(p, termo) for p in esperados):
                continue
            problemas.append(f"{fid}: {termo!r} está nos blocos desta base e não deriva do "
                             f"protocolo")
    for e, porque in _radical_sem_alcance(base):
        problemas.append(f"{e['faceta']}: {e['termo']!r} consta da redução como alcançado "
                         f"pela forma radical, e {porque}")

    # Termo só no singular, em idioma de plural explícito, reprova (as listas escritas à
    # mão na fonte: subconjuntos e forma curada; nos blocos gerados, a flexão o impede).
    for fid, termo, idioma, rotulo in numero_unico_na_base(base, d, excecoes):
        problemas.append(f"{fid}: {termo!r} ({idioma}) só no singular em {rotulo}, com "
                         f"plural explícito; acrescentar o plural ou declarar exceção")

    # Plural pela lematização é afirmação sobre a base: só com a lematização daquele idioma
    # medida e a medição citada.
    sintaxe = base.get("sintaxe") or []
    for idioma, valor in sorted((decl.get("plural") or {}).items()):
        if valor != A.PLURAL_LEMATIZACAO:
            continue
        lemas = [s for s in sintaxe if s["categoria"] == A.CATEGORIA_LEMATIZACAO
                 and s.get("idioma") in (None, idioma)]
        medidos = [s for s in lemas if s["situacao"] == A.SITUACAO_MEDICAO and s.get("citacao")]
        if not medidos:
            nomes = ", ".join(repr(s["elemento"]) for s in lemas) or "nenhum elemento"
            problemas.append(f"{fonte}: declara plural {A.PLURAL_LEMATIZACAO!r} em {idioma}, "
                             f"e a lematização não está medida com citação ({nomes} na "
                             f"categoria {A.CATEGORIA_LEMATIZACAO!r})")

    # Teto de caracteres: invariante da partição.
    teto = decl.get("teto")
    if teto is not None:
        for ident, rotulo, texto in consultas_executaveis(base):
            if len(texto) > teto:
                problemas.append(f"{ident}: consulta {rotulo[:60]!r} tem {len(texto)} "
                                 f"caracteres, acima do teto de caracteres declarado ({teto})")

    previstas = sorted(d["expressoes"])
    if sorted(base["expressoes"]) != previstas:
        problemas.append(f"expressões {sorted(base['expressoes'])} não são as do protocolo "
                         f"{previstas}")
    ancoras_ = set(d["ancoras"])
    esperado = esperado_por_faceta(base, d, excecoes)
    for ident, expr in sorted(base["expressoes"].items()):
        if ident not in d["expressoes"]:
            continue
        compostas = _facetas_da_composicao(d, ident)
        if expr["facetas"] != compostas:
            problemas.append(f"{ident}: facetas {expr['facetas']} não são {compostas} do "
                             f"protocolo")
        if not ancoras_ <= set(expr["facetas"]):
            problemas.append(f"{ident}: falta âncora obrigatória ({sorted(ancoras_)})")
        com_bloco = expr["estatuto"] in A.ESTATUTOS_COM_BLOCO
        if com_bloco and not expr["consultas"]:
            problemas.append(f"{ident}: expressão que se executa sem consulta nesta base")
        if not com_bloco and expr["consultas"]:
            problemas.append(f"{ident}: expressão derivada não se executa e não leva bloco")
        consultas = [c for c in expr["consultas"] if c.get("termos") is not None]
        if not consultas:
            continue
        # Os termos dos blocos são os das strings que a expressão declara: a união, por
        # faceta, sobre as consultas da expressão, recalculada sem o compositor.
        for fid in expr["facetas"]:
            uniao = {x for c in consultas for x in c["termos"].get(fid, [])}
            for termo in sorted(esperado.get(fid, set()) - uniao):
                problemas.append(f"{ident}: termo {termo!r} de {fid} não está no bloco")
            for termo in sorted(uniao - esperado.get(fid, set())):
                classes_nao = [c for c, por_termo in _variantes(fid, d).items()
                               if c not in modos
                               and any(_mesmo_termo(termo, v) for vs in por_termo.values()
                                       for v in vs)]
                if classes_nao:
                    problemas.append(f"{ident}: termo {termo!r} de {fid} é variante da classe "
                                     f"{classes_nao[0]!r}, não declarada em "
                                     f"[cobertura] derivacoes")
                    continue
                problemas.append(f"{ident}: termo {termo!r} do bloco não consta das facetas "
                                 f"declaradas ({', '.join(expr['facetas'])})")

    execucao = base["execucao"]
    if execucao["expressao"] != d[PAPEL_EXECUTADA]:
        problemas.append(f"a base executa {execucao['expressao']}, e o protocolo declara "
                         f"executada {d[PAPEL_EXECUTADA]}")
    if execucao["modo"] not in MODOS_EXECUCAO:
        problemas.append(f"modo de execução desconhecido: {execucao['modo']!r}")
    if not execucao["itens"]:
        problemas.append("execução sem consulta legível")
    return problemas


def _formas_por_classe(base, d, excecoes, fid):
    """{classe: formas esperadas} da faceta, sem confundir cobertura com recall."""
    fonte, decl = base["fonte"], base["declaracao"]
    modos = set(decl.get("derivacoes") or [])
    vigentes_, _ = _vocabulario(fid, d, decl)
    reduzidos = {normaliza(e["termo"]) for e in decl.get("exclusoes", [])
                 if e["faceta"] == fid}
    originais = [x for x in vigentes_ if normaliza(x) not in reduzidos]
    saida = {"original": set(originais)}
    todas = _variantes(fid, d, idiomas=set(decl["idiomas"].get(fid, [])))
    for classe in (A.DERIVACAO_SINGULAR, A.DERIVACAO_PADRAO):
        if classe in modos:
            saida[classe] = {v for termo, por_termo in todas.get(classe, {}).items()
                             if termo in originais
                             for v in por_termo if normaliza(v) not in reduzidos}
    if A.DERIVACAO_MORFOLOGIA in modos:
        saida[A.DERIVACAO_MORFOLOGIA] = set(
            _com_plurais(originais, fid, d, decl, excecoes)) - set(originais)
    radical = {r["faceta"]: r["termos"] for r in fonte["dado"].get("radical", [])}
    if fid in radical:
        saida[A.DERIVACAO_RADICAL] = set(radical[fid])
    sub = [s for s in fonte["dado"].get("subconjuntos", []) if s["faceta"] == fid]
    if sub:
        saida["subconjunto"] = {t for s in sub for t in s["termos"]}
    return {c: {t for t in ts if t} for c, ts in saida.items()}


def cobertura_por_faceta(base, d, excecoes=None, memo=None):
    """Números de cobertura por faceta e por classe. É medida, não aprovação.

    `original`, `singular`, `padrao`, `morfologia`, `radical` e `subconjunto` contam as
    formas que a base deveria trazer e as que os blocos trazem. A separação mostra o preço de
    cada classe; não é recall, que exige execução na base.

    Mesma chave da derivação e das exceções de flexão; o resultado cacheado é devolvido como
    cópia, para que o chamador não altere o memo."""
    memo = memo if memo is not None else base.get("_memo")
    chave = base.get("_memo_chave")
    if memo is None or chave is None:
        return _cobertura_por_faceta(base, d, excecoes)
    guardada = memo.pega("cobertura_por_faceta", (chave, digest(excecoes or {})),
                         lambda: _cobertura_por_faceta(base, d, excecoes))
    return {fid: {**v, "classes": {k: dict(x) for k, x in v["classes"].items()}}
            for fid, v in guardada.items()}


def _cobertura_por_faceta(base, d, excecoes=None):
    excecoes = excecoes or {}
    decl = base.get("declaracao") or {}
    modos = set(decl.get("derivacoes") or [])
    saida = {}
    for fid in sorted(d["strings"]):
        if fid == FACETA_EXCLUIDOS:
            continue
        tabela, _ = _vocabulario(fid, d, decl)
        achados = [x for s in base["facetas"] if s["faceta"] == fid for x in s["termos"]]
        excluidos = [e["termo"] for e in decl.get("exclusoes", []) if e["faceta"] == fid]
        cobertos = sum(1 for t in tabela if any(_mesmo_termo(t, a) for a in achados))
        por_radical = sum(1 for t in tabela
                          if not any(_mesmo_termo(t, a) for a in achados)
                          and A.DERIVACAO_RADICAL in modos
                          and any(_radical_alcanca(t, a) for a in achados))
        declarados = sum(1 for t in tabela
                         if not any(_mesmo_termo(t, a) for a in achados)
                         and not (A.DERIVACAO_RADICAL in modos
                                  and any(_radical_alcanca(t, a) for a in achados))
                         and any(_mesmo_termo(t, e) for e in excluidos))
        classes = {}
        for classe, formas in _formas_por_classe(base, d, excecoes, fid).items():
            presentes = sum(1 for t in formas if any(_mesmo_termo(t, a) for a in achados))
            classes[classe] = {"esperados": len(formas), "cobertos": presentes,
                               "fora": len(formas) - presentes}
        saida[fid] = {"esperados": len(tabela), "na_string": len(achados),
                      "cobertos": cobertos, "por_radical": por_radical,
                      "declarados": declarados,
                      "descobertos": len(tabela) - cobertos - por_radical - declarados,
                      "classes": classes}
    return saida
