"""As regras de consistência do quadro terminológico (QT): sincronia com o registro,
`equivale`, classificação (a linha de cada termo contra a recomendação e o aceite do ReT),
repetição, duplicata, comparação entre idiomas e relatos estruturais.

É o dono dessas regras: `coerencia` as chama daqui, e `termos/*` nunca importa `coerencia`
(decisão 4 da change `08-regras-dos-termos`). A comparação de forma é a de `normaliza_termo`
dentro do idioma e a de `grafia_entre_idiomas` entre idiomas.
"""

import functools
import re
import unicodedata

from .. import achados as A
from ..achados import Problema, Relato
from ..dominio.controle_terminologico import (LINHAS, R_DESCRITORES, R_LIVRE, R_RELACIONADOS,
                                              SEM_EQUIVALENTE, lingua_nativa)
from ..erros import DadosInvalidos
from ..markdown import normaliza_termo
from ..saida import Saida
from . import decisao as D
from . import registro as R
from .decisao import ROTULO

# Precedência da linha do QT quando a mesma forma aparece em mais de uma: a do menor valor
# sobrevive. Dona da regra de duplicata; `termos.quadro` a lê daqui.
PRIORIDADE_LINHA = {R_DESCRITORES.interno: 0,
                    R_RELACIONADOS.interno: 1,
                    R_LIVRE.interno: 2}


_ARQUIVO_DO_REGISTRO = {"consultas": "registro de consultas (`[execucao] consultas`)",
                        "termos": "arquivo de termos (`[protocolo] termos`)"}


def problemas_sincronia(d, tabelas, ausente=False):
    """Os dois arquivos (registro de consultas e arquivo de termos) têm, em disco, exatamente
    uma tabela por termo do quadro: nomeia cada termo do quadro ausente de um deles e cada
    tabela sem termo no quadro. Os arquivos se sincronizam, sem busca, por `termos validar
    --gravar`; a busca efetiva é de `termos buscar --gravar`. Registro ausente é um problema
    só."""
    cmd = ("python3 -m rsl termos validar --gravar (sincroniza, sem busca; a busca efetiva é "
           "python3 -m rsl termos buscar --gravar)")
    if ausente:
        return [f"registro das consultas e arquivo de termos ausentes — rode  {cmd}"]
    ausentes, excedentes = R.diferenca(d, tabelas)
    em = {R.chave_de(t): t.get("_em") for t in tabelas or []}
    saida = []
    for fid, idioma, t in ausentes:
        faltam = sorted({"consultas", "termos"} - (em.get(R.chave(fid, idioma, t)) or set()))
        onde = " e ".join(_ARQUIVO_DO_REGISTRO[x] for x in faltam)
        saida.append(f"registro dessincronizado: termo do quadro {t!r} ({fid}, {idioma}) "
                     f"ausente do {onde} — rode  {cmd}")
    saida += [f"registro dessincronizado: tabela de {t!r} ({fid}, {idioma}) sem termo no "
              f"quadro — rode  {cmd}" for fid, idioma, t in excedentes]
    return saida


def problemas_equivale(d, tabelas):
    """`equivale` do arquivo de termos: cada termo citado, na forma `"<termo> (<idioma>)"`,
    é termo do quadro, da mesma faceta e em idioma diferente do da tabela. Termo ausente do
    quadro, de outra faceta ou no mesmo idioma reprova, nomeando a tabela e o termo citado. A
    equivalência é declaração do pesquisador: não precisa ser recíproca."""
    forma = re.compile(r"^(.*\S)\s*\(([^()]+)\)$")
    por_faceta = {f["id"]: {(i, normaliza_termo(t)) for i in d["idiomas"]
                            for t in f["termos"][i]} for f in d["tabelas"]}
    todos = {(i, normaliza_termo(t)): f["id"] for f in d["tabelas"] for i in d["idiomas"]
             for t in f["termos"][i]}
    saida = []
    for t in tabelas or []:
        for citado in t.get("equivale", []):
            onde = f"{t['termo_informado']!r} ({t['faceta']}, {t['idioma']})"
            m = forma.match(citado.strip())
            if not m:
                saida.append(f"`equivale` de {onde}: {citado!r} fora da forma "
                             f"`<termo> (<idioma>)`")
                continue
            termo, idioma = m.group(1).strip(), m.group(2).strip()
            chave = (idioma, normaliza_termo(termo))
            if idioma == t["idioma"]:
                saida.append(f"`equivale` de {onde}: {citado!r} está no mesmo idioma; a "
                             f"equivalência é entre idiomas")
            elif chave not in por_faceta.get(t["faceta"], set()):
                outra = todos.get(chave)
                saida.append(f"`equivale` de {onde}: {citado!r} não é termo do quadro da "
                             f"{t['faceta']}" + (f" (está na {outra})" if outra else ""))
    return saida


def problemas_classificacao(ctx, d):
    """A linha de cada termo do QT confere com a recomendação e o aceite do ReT
    (`termos/decisao.py`), a forma não se duplica no QT e o registro da validação está
    sincronizado com o quadro.

    A repetição na mesma célula e entre as três linhas do mesmo QT e idioma reprova, na
    comparação por `normaliza_termo`; a duplicata entre células e entre idiomas reprova pela
    comparação de `problemas_duplicata`. A classificação é híbrida: só "Descritores
    correspondentes" é estrita, porque é a única linha que afirma autoridade — termo nela sem
    `aceite_ReT = true` + `descritor` reprova, e termo com `true` + `descritor` fora dela
    também. A divergência em "Termo livre" e em "Termos sinônimos ou relacionados" é
    editorial e vai ao relato, sem reprovar. Registro ilegível ou com valor fora do domínio
    não é ausente: DADOS.
    """
    saida = problemas_repeticao(d) + problemas_duplicata(d)
    try:
        tabelas = D.registro(ctx)
    except DadosInvalidos as e:
        return saida + [Problema(str(e), Saida.DADOS)]
    saida += [Problema(x) for x in problemas_sincronia(d, tabelas, tabelas is None)]
    saida += [Problema(x) for x in problemas_equivale(d, tabelas)]
    if validacao_completa(d, tabelas):
        saida += [Problema(x, tipo=A.CLASSIFICACAO) for x in divergencias_estritas(d, tabelas)]
    return saida


def problemas_repeticao(d):
    """A parte de `problemas_classificacao` que depende só do quadro: repetição na mesma
    célula e entre as três linhas do mesmo QT e idioma, comparada por `normaliza_termo`."""
    saida = []
    for f in d["tabelas"]:
        for i in d["idiomas"]:
            onde = {}
            for c in LINHAS:
                vistos = {}
                for termo in f["linhas"][i][c]:
                    k = normaliza_termo(termo)
                    if k in vistos:
                        saida.append(Problema(
                            f"faceta {f['id']} {i}: {termo!r} repetido na linha "
                            f"{ROTULO[c]!r} do {f['ct']} (já consta como {vistos[k]!r}); "
                            f"cada termo aparece uma única vez na célula"))
                    else:
                        vistos[k] = termo
                    onde.setdefault(k, (termo, []))
                    if c not in onde[k][1]:
                        onde[k][1].append(c)
            for termo, cs in onde.values():
                if len(cs) > 1:
                    saida.append(Problema(
                        f"faceta {f['id']} {i}: {termo!r} em mais de uma linha do "
                        f"{f['ct']} ({', '.join(repr(ROTULO[c]) for c in cs)}); cada termo "
                        f"tem uma única linha"))
    return saida


MARCA_DUPLICATA = "duplicata no QT"


def mesma_forma(termo_a, idioma_a, termo_b, idioma_b):
    """A mesma forma em duas ocorrências do QT: dentro do mesmo idioma, a comparação é a de
    `normaliza_termo` (caixa e acento removidos, hífen preservado); entre idiomas, a de `grafia_entre_idiomas`
    (acento preservado: `taxonomia` pt e `taxonomía` es são formas distintas). Nomeada para
    que o autoteste a troque e prove que o caso falharia com a comparação errada."""
    if idioma_a == idioma_b:
        return normaliza_termo(termo_a) == normaliza_termo(termo_b)
    return grafia_entre_idiomas(termo_a) == grafia_entre_idiomas(termo_b)


def grupos_duplicata(ocorrencias, prioridade, nativa=None):
    """[(sobrevivente, [retiradas])] das ocorrências duplicadas de um QT, cada ocorrência
    como (idioma, linha, termo). O agrupamento é **par a par**: a ocorrência que não é a
    mesma forma de nenhuma já sobrevivente sobrevive; a que é a mesma forma de uma sobrevivente
    é retirada, atribuída à primeira delas. Uma ocorrência intermediária não une duas
    formas distintas que só ela liga (cadeia): `taxonomia` pt, `taxonomia` es e `taxonomía`
    es têm duplicata entre as duas primeiras, mas a ponta acentuada difere da não acentuada
    em outro idioma e sobrevive. A ordem de preferência é `prioridade[linha]`, depois o
    idioma nativo (`nativa`), depois a posição na lista (a primeira ocorrência). Usada pela
    detecção (`problemas_duplicata`) e pela remoção (`termos.quadro._retiradas`), para que as
    duas não divirjam."""
    ordem = sorted(range(len(ocorrencias)),
                   key=lambda k: (prioridade[ocorrencias[k][1]],
                                  0 if ocorrencias[k][0] == nativa else 1, k))
    sobreviventes, retiradas = [], {}
    for k in ordem:
        idioma, _, termo = ocorrencias[k]
        conflito = next((s for s in sobreviventes
                         if mesma_forma(termo, idioma, ocorrencias[s][2], ocorrencias[s][0])),
                        None)
        if conflito is None:
            sobreviventes.append(k)
            retiradas[k] = []
        else:
            retiradas[conflito].append(k)
    return [(ocorrencias[s], [ocorrencias[r] for r in rs])
            for s, rs in retiradas.items() if rs]


def problemas_duplicata(d):
    """A mesma forma em mais de uma ocorrência do mesmo QT: reprova, nomeando o QT, a forma e
    as células. A repetição dentro da mesma célula é de `problemas_repeticao`; aqui entram as
    ocorrências em células diferentes, no mesmo idioma (`normaliza_termo`) ou em idiomas
    diferentes (`grafia_entre_idiomas`). O agrupamento é o de `grupos_duplicata` (par a
    par)."""
    saida = []
    for f in d["tabelas"]:
        ocorrencias = [(i, c, termo) for i in d["idiomas"] for c in LINHAS
                       for termo in f["linhas"][i][c]]
        if len(ocorrencias) < 2:
            continue
        for sobrevive, retiradas in grupos_duplicata(
                ocorrencias, PRIORIDADE_LINHA, lingua_nativa(d["idiomas"])):
            grupo = [sobrevive] + retiradas
            if len({(i, c) for i, c, _ in grupo}) < 2:
                continue                    # repetição na mesma célula: outra reprovação
            detalhe = "; ".join(f"{i} {ROTULO[c]!r} {termo!r}" for i, c, termo in grupo)
            saida.append(Problema(
                f"{MARCA_DUPLICATA}: faceta {f['id']} ({f['ct']}): a forma {sobrevive[2]!r} "
                f"aparece mais de uma vez — {detalhe}; a mesma forma consta uma única vez do "
                f"QT"))
    return saida


def validacao_completa(d, tabelas):
    """A tabela de controle terminológico está toda validada: há registro e todo termo do
    quadro tem decisão do ReT (`aceite_ReT`, true ou false). Só então a linha esperada em
    "Descritores correspondentes" é cobrada com reprovação; antes, a divergência é relatada
    (decisão do pesquisador, 2026-11-30). As ações pendentes não entram na condição: aplicá-las
    é o que a cobrança exige depois."""
    return tabelas is not None and not D.sem_aceite(d, tabelas)


def divergencias_estritas(d, tabelas):
    """[texto] das divergências da linha estrita: termo em "Descritores correspondentes"
    sem `aceite_ReT = true` + `descritor`, e termo com `true` + `descritor` fora dela."""
    origem = "pelo registro da validação" if tabelas is not None else \
        "sem registro da validação, sem linha esperada"
    mapa = D.linhas_esperadas(d, tabelas)
    saida = []
    for f in d["tabelas"]:
        for i in d["idiomas"]:
            for c in LINHAS:
                for termo in f["linhas"][i][c]:
                    e = D.esperada(mapa, f["id"], i, termo)
                    if c == R_DESCRITORES.interno:
                        if e == R_DESCRITORES.interno:
                            continue
                        motivo = ("não há `aceite_ReT = true` + `descritor` para o termo"
                                  if e is None
                                  else f"a linha esperada é {ROTULO[e]!r}")
                        saida.append(f"faceta {f['id']} {i}: {termo!r} na linha "
                                     f"{ROTULO[c]!r} do {f['ct']}; {motivo} ({origem})")
                    elif e == R_DESCRITORES.interno:
                        saida.append(f"faceta {f['id']} {i}: {termo!r} na linha "
                                     f"{ROTULO[c]!r} do {f['ct']}; a linha esperada é "
                                     f"{ROTULO[e]!r} ({origem})")
    return saida


def relatos_classificacao(ctx, d):
    """Divergências editoriais entre a linha do termo e o aceite do ReT: a posição em
    "Termo livre" ou em "Termos sinônimos ou relacionados" é declaração de proveniência e
    não se reprova. Só "Descritores correspondentes" é estrita (`problemas_classificacao`).
    """
    try:
        tabelas = D.registro(ctx)
    except DadosInvalidos:
        return []                       # já reprovado em problemas_classificacao (DADOS)
    mapa = D.linhas_esperadas(d, tabelas)
    aceitos = D.aceitos_sem_recomendacao(tabelas)
    saida = []
    if not validacao_completa(d, tabelas):
        falta = ("sem registro da validação" if tabelas is None
                 else f"{len(D.sem_aceite(d, tabelas))} termo(s) sem aceite do ReT")
        saida += [f"{x} — validação incompleta ({falta}): passa a reprovar quando todo termo "
                  f"do quadro tiver aceite" for x in divergencias_estritas(d, tabelas)]
    for f in d["tabelas"]:
        for i in d["idiomas"]:
            for c in LINHAS:
                for termo in f["linhas"][i][c]:
                    e = D.esperada(mapa, f["id"], i, termo)
                    if c == R_DESCRITORES.interno or e == R_DESCRITORES.interno:
                        continue                    # divergência estrita, tratada acima
                    if e == R_RELACIONADOS.interno and c != R_RELACIONADOS.interno:
                        saida.append(
                            f"faceta {f['id']} {i}: {termo!r} em {ROTULO[c]!r} do {f['ct']}; "
                            f"o aceite `true` + `sinônimo` recomenda {ROTULO[e]!r} — posição "
                            f"editorial, não reprova")
                    elif (c == R_RELACIONADOS.interno and e is None
                          and (f["id"], i, normaliza_termo(termo)) not in aceitos):
                        saida.append(
                            f"faceta {f['id']} {i}: {termo!r} em {ROTULO[c]!r} do {f['ct']}; "
                            f"não há `true` + `sinônimo` — a posição é editorial e a linha fica "
                            f"a decidir pelo ReT, sem reprovar")
    return [Relato(x, A.CLASSIFICACAO) for x in saida]


@functools.lru_cache(maxsize=65536)
def grafia_entre_idiomas(termo):
    """A chave da comparação entre idiomas: caixa baixa e pontuação e espaços reduzidos a um
    espaço, **com** os acentos. Entre línguas, o acento distingue a forma (`taxonomia` pt e
    `taxonomía` es são formas diferentes), por decisão do pesquisador (2026-12-01). O hífen
    interno também é preservado: o termo com hífen é um termo único (2026-12-07). Nomeada
    para que o autoteste a troque e prove que o caso falharia."""
    t = unicodedata.normalize("NFC", (termo or "").lower())
    t = re.sub(r"[^\w-]+", " ", t)
    t = re.sub(r"(?<!\w)-+|-+(?!\w)", " ", t)
    return re.sub(r" +", " ", t).strip()


def grupos_forma_entre_idiomas(d):
    """[(faceta, forma, ocorrências)] de cada forma que aparece em linhas diferentes entre
    idiomas do mesmo QT, comparada pela grafia com os acentos (`grafia_entre_idiomas`). Cada
    ocorrência é (idioma, linha interna, termo). Conferência lexical: não pareia formas
    diferentes do mesmo conceito."""
    saida = []
    for f in d["tabelas"]:
        por_forma = {}
        for i in d["idiomas"]:
            for c in LINHAS:
                for termo in f["linhas"][i][c]:
                    por_forma.setdefault(grafia_entre_idiomas(termo), []).append((i, c, termo))
        for forma, ocorrencias in sorted(por_forma.items()):
            if len({i for i, _, _ in ocorrencias}) < 2:
                continue
            if len({c for _, c, _ in ocorrencias}) < 2:
                continue
            saida.append((f, forma, ocorrencias))
    return saida


def formas_entre_idiomas(d):
    """[texto] de cada forma que aparece em linhas diferentes entre idiomas do mesmo QT,
    comparada pela grafia com os acentos (`grafia_entre_idiomas`). Conferência lexical: não
    pareia formas diferentes do mesmo conceito."""
    return [f"{f['ct']}: a forma {forma!r} aparece em linhas diferentes entre idiomas — "
            + "; ".join(f"{i} {ROTULO[c]!r} {termo!r}" for i, c, termo in ocorrencias)
            for f, forma, ocorrencias in grupos_forma_entre_idiomas(d)]


LIMITE_LEXICAL = ("A conferência entre idiomas é LEXICAL: compara a forma, com os acentos (a "
                  "grafia com acento diferente é outra forma), e não pareia formas diferentes "
                  "que designem o mesmo conceito.")


def relatos_estruturais(d):
    """Contagem por faceta e idioma e formas normalizadas em linhas diferentes entre
    idiomas do mesmo QT. É conferência lexical, e a saída declara esse limite."""
    saida = []
    for f in d["tabelas"]:
        for i in d["idiomas"]:
            contagem = ", ".join(f"{ROTULO[c]} {len(f['linhas'][i][c])}" for c in LINHAS)
            # A célula com o marcador "sem equivalente" não tem termo, mas não é vazia: é
            # decisão do ReT, contada à parte.
            marcadas = f["sem_equivalente"][i]
            vazias = [ROTULO[c] for c in LINHAS if not f["linhas"][i][c] and c not in marcadas]
            extra = f"; células vazias: {', '.join(vazias)}" if vazias else ""
            if marcadas:
                extra += (f"; células sem equivalente ({SEM_EQUIVALENTE}): "
                          f"{', '.join(ROTULO[c] for c in LINHAS if c in marcadas)}")
            saida.append(f"{f['ct']} {i}: {contagem}{extra}")
    saida += formas_entre_idiomas(d)
    saida.append(LIMITE_LEXICAL)
    return [Relato(x, A.ESTRUTURA) for x in saida]
