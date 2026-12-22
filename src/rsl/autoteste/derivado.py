"""Autoteste da cobertura por base: as conferências leem o derivado da fonte e reprovam o
defeito só na base afetada.

Os defeitos entram de dois modos:
- na cópia em memória da fonte de uma base (`fontes.py`): campo retirado ou fora do domínio,
  critério renumerado, plural pela lematização sem medição, termo só no singular na forma
  curada;
- num compositor errado (`ctx.com_composicao(Classe)`): termo omitido, consulta acima
  do teto, flexão desligada. É o invariante contra gerador errado: as conferências recalculam
  o esperado sem o compositor.

A base de cada caso é escolhida pela estrutura da fonte ("a primeira base com teto
numérico", "a primeira base com proximidade"), e não pelo nome.
"""

import copy
import re

from ..dominio.criterios import I_CE
from .. import adaptadores as A
from ..cobertura import (cobertura_base, cobertura_por_faceta, esperado_por_faceta,
                        maior_consulta)
from ..erros import ProtocoloInvalido, Reprovado
from ..adaptadores import da_base
from ..adaptadores.derivado import _chave_derivacao
from ..dominio.termos import Indecidivel, le_excecoes, plural_por_regra
from .. import geracao as GE
from ..geracao import analisa_termo, esperada_str, idiomas_do_termo, nucleo, texto_str
from ..dominio.expressoes import I_EB
from . import ident
from . import dado_protocolo as DP
from ..adaptadores import Composicao, gera_base
from ..memo import Memo
from ..saida import Saida
from .fontes import resultado_sintetico, base_com, com_fonte, fonte_de

R, P, OK = Saida.REPROVADO, Saida.PROTOCOLO_ILEGIVEL, Saida.OK


def _problemas(ctx, d, sigla, Classe=None):
    """(código, mensagens) da conferência de cobertura de uma base."""
    try:
        if Classe is not None:
            ctx = ctx.com_composicao(Classe)
        base = da_base(ctx, d, sigla).derivado
        p = cobertura_base(base, d, le_excecoes(ctx))
        if base["comp"].indecidiveis:
            p.append("flexão indecidível")
        return (R if p else OK), p
    except ProtocoloInvalido as e:
        return P, [str(e)]
    except Reprovado as e:
        return R, [str(e)]


def _omite(fid, ident):
    """Compositor que omite, em toda consulta de `ident`, o último termo de `fid`."""
    class Omite(Composicao):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            alvo = self.strings[fid]["termos"][-1]
            for c in self.expressoes[ident]["consultas"]:
                if c.get("termos") and alvo in c["termos"].get(fid, []):
                    c["termos"][fid] = [t for t in c["termos"][fid] if t != alvo]
            self.omitido = alvo
    return Omite


def _alonga(ident, tamanho):
    """Compositor que estica a primeira consulta de `ident` além de `tamanho`."""
    class Alonga(Composicao):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            c = self.expressoes[ident]["consultas"][0]
            c["texto"] = c["texto"] + " " * (tamanho + 1 - len(c["texto"]))
    return Alonga


def _sem_flexao(*a, **k):
    """Compositor que esquece a flexão (o gerador errado que perde o plural)."""
    k["flexao"] = False
    return Composicao(*a, **k)


def _inventa(fid, ident, termo):
    """Compositor que acrescenta um termo sem origem à primeira consulta de `ident`."""
    class Inventa(Composicao):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            c = self.expressoes[ident]["consultas"][0]
            c["termos"].setdefault(fid, []).append(termo)
    return Inventa


def _termo_regular(d, fid, idioma):
    """Um termo da STR de `fid` em `idioma` com plural regular decidível."""
    tabela = next(f for f in d["tabelas"] if f["id"] == fid)
    for linha in tabela["linhas"][idioma].values():
        for t in linha:
            if t in d["strings"][fid]["literais"] and " " in t:
                try:
                    plural_por_regra(t, idioma)
                    return t
                except Indecidivel:
                    continue
    return None


def _transforma_a_executada(dado, executada):
    """A fonte tem consulta de sondagem que transforma a expressão executada."""
    return any(c.get("expressao") == executada
               and any(x in c for x in ("sem_proximidade", "distancia", "metade", "restricao"))
               for s in dado.get("sondagens", []) for c in s["consultas"])


def _textos_da_base(ctx, d, sigla):
    """Os textos das consultas de todas as expressões da composição corrente da base (sem
    memo nem conferência de lastro), um por linha."""
    comp = da_base(ctx, d, sigla, lastro=False).comp
    return "\n".join(c["texto"] for e in comp.expressoes.values() for c in e["consultas"])


def _ligado_a_str():
    """Contraprova: liga o engine, a composição, a seleção e a cobertura à STR lida do
    protocolo, e não ao núcleo do quadro (nem ao vocabulário do quadro que a STR traz).
    Devolve o desfazimento."""
    from ..adaptadores import composicao, selecao                      # noqa: PLC0415
    from .. import cobertura                                           # noqa: PLC0415
    modulos = (GE, composicao, selecao, cobertura)
    originais = [m.nucleo for m in modulos]
    vocabulario = cobertura._vocabulario
    for m in modulos:
        m.nucleo = lambda d, fid: d["strings"][fid]["literais"]
    cobertura._vocabulario = lambda fid, d, decl: (
        list(d["strings"][fid]["literais"]), vocabulario(fid, d, decl)[1])

    def desfaz():
        for m, o in zip(modulos, originais):
            m.nucleo = o
        cobertura._vocabulario = vocabulario
    return desfaz


def plural_da_str(ctx, g, primeira, dado_lematiza):
    """O plural da STR não chega à base (`engine-de-derivacao`): a base que lematiza não o
    recebe, a de plural explícito o recebe uma vez, e a composição de cada base é a mesma
    com e sem o plural na STR. A contraprova liga o engine à STR do protocolo."""
    d = ctx.protocolo()
    excecoes = le_excecoes(ctx)
    alvo = None                 # (faceta, termo do núcleo, forma de plural que a STR traz)
    for fid in sorted(d["strings"]):
        base = nucleo(d, fid)
        esperada = esperada_str(d, fid, excecoes)[0]
        for t in base:
            k = esperada.index(t)
            if (k + 1 < len(esperada) and esperada[k + 1] not in base
                    and esperada[k + 1] in d["strings"][fid]["literais"]):
                alvo = (fid, t, esperada[k + 1])
                break
        if alvo:
            break
    if alvo is None:
        g.falha("mutação não aplicável: plural da STR na base — a STR do protocolo não traz "
                "forma de plural")
        return
    fid, termo, forma = alvo
    unico = f'"{forma}"'

    cx_l = com_fonte(ctx, primeira, dado_lematiza)
    outras = [s for s in (b["sigla"] for b in d["bases"]) if s != primeira]
    explicita = next((s for s in outras
                      if forma_pt_en(fonte_de(ctx, d, s), fid, forma, termo, d)), None)
    lemat = _textos_da_base(cx_l, cx_l.protocolo(), primeira)
    g.testa(f"plural da STR ({forma!r}): a base que lematiza traz {termo!r} e não traz a "
            f"forma [{primeira}]", f'"{termo}"' in lemat and unico not in lemat,
            "o plural da STR chegou à base")
    if explicita is None:
        g.falha(f"mutação não aplicável: plural explícito — nenhuma base outra que {primeira} "
                f"com o idioma de {termo!r} em {fid}")
    else:
        texto = _textos_da_base(ctx, d, explicita)
        g.testa(f"plural da STR ({forma!r}): a base de plural explícito traz a forma "
                f"[{explicita}], só pela flexão", f'"{forma}"' in texto
                and all(c["texto"].count(unico) <= 1 for e in
                        da_base(ctx, d, explicita, lastro=False).comp.expressoes.values()
                        for c in e["consultas"]), "a forma faltou ou se repetiu")

    # Composição de cada base: a mesma com e sem o plural na STR.
    sem_plural = DP.textos(ctx)
    from ..dominio.termos import FACETA_EXCLUIDOS                   # noqa: PLC0415
    for fx in (x for x in d["strings"] if x != FACETA_EXCLUIDOS):
        sem_plural = DP.troca_string(sem_plural, fx, lambda c, fx=fx: texto_str(nucleo(d, fx)))
    cx_sem = DP.com_dados(ctx, sem_plural)
    d_sem = cx_sem.protocolo()
    siglas = [b["sigla"] for b in d["bases"]]
    antes = {s: _textos_da_base(cx_sem, d_sem, s) for s in siglas}
    depois = {s: _textos_da_base(ctx, d, s) for s in siglas}
    iguais = [s for s in siglas if antes[s] == depois[s]]
    g.testa("strings das bases inalteradas: a composição de cada base é a mesma com e sem o "
            "plural na STR", d_sem["strings"][fid]["literais"] != d["strings"][fid]["literais"]
            and iguais == siglas, f"diferem: {sorted(set(siglas) - set(iguais))}")
    # O engine parte do quadro: a string genérica de cada faceta é a mesma com e sem o plural
    # na STR. Ligado à STR do protocolo, ela traz o plural e o caso falharia.
    g.testa("engine: a string genérica é a mesma com e sem o plural na STR",
            GE.textos_genericos(d) == GE.textos_genericos(d_sem),
            "a string genérica mudou com o plural na STR")
    desfaz = _ligado_a_str()
    try:
        ligado = GE.textos_genericos(d)
        ligado_sem = GE.textos_genericos(d_sem)
    finally:
        desfaz()
    g.testa("com o engine ligado à STR do protocolo, o caso falharia (a string genérica traz o "
            "plural da STR)", ligado != ligado_sem and f'"{forma}"' in str(ligado),
            "a string genérica não mudou com o engine ligado à STR")


def plural_na_cobertura(ctx, g, primeira, dado_lematiza):
    """A cobertura vigente ignora as formas de plural da STR: a base que lematiza, com a
    lematização medida, não reprova pela ausência delas. A contraprova liga a cobertura à STR
    do protocolo, e a ausência passa a ser apontada."""
    d = ctx.protocolo()
    from ..dominio.termos import FACETA_EXCLUIDOS                   # noqa: PLC0415
    formas_str = [x for fid in sorted(d["strings"]) if fid != FACETA_EXCLUIDOS
                  for x in d["strings"][fid]["literais"] if x not in nucleo(d, fid)]
    if not formas_str:
        g.falha("mutação não aplicável: plural da STR na cobertura — a STR do protocolo não "
                "traz forma de plural")
        return

    def ausentes(cx):
        _, msgs = _problemas(cx, d, primeira)
        return [x for x in formas_str if any(repr(x) in m for m in msgs)], msgs[:1]

    cx_l = com_fonte(ctx, primeira, dado_lematiza)
    achadas, msgs = ausentes(cx_l)
    g.testa(f"plural da STR em base que lematiza: a conferência não reprova pela ausência de "
            f"{formas_str[0]!r} [{primeira}]", not achadas, f"{achadas[:2]} {msgs}")
    desfaz = _ligado_a_str()
    try:
        # Memo próprio: a cobertura memoizada sem a ligação não pode mascarar a contraprova.
        ligada, _ = ausentes(com_fonte(ctx._copia(memo=Memo()), primeira, dado_lematiza))
    finally:
        desfaz()
    g.testa("com a cobertura ligada à STR do protocolo, o caso falharia (a ausência do plural "
            "é apontada)", bool(ligada), "a cobertura não apontou o plural com a ligação")


def forma_pt_en(dado, fid, forma, termo, d):
    """A base declara plural explícito e cobre o idioma de `termo` na faceta `fid`."""
    idiomas = idiomas_do_termo(d, fid)[termo]
    return (dado["cobertura"]["plural"] == A.PLURAL_EXPLICITO
            and any(i in dado["cobertura"]["idiomas"].get(fid, []) for i in idiomas))


def casos(ctx, g):
    # A cobertura é por faceta da questão: o cenário sem exclusão é construído, e não suposto
    # do projeto.
    from .dado_protocolo import sem_exclusao                          # noqa: PLC0415
    ctx = sem_exclusao(ctx)
    d = ctx.protocolo()
    siglas = [b["sigla"] for b in d["bases"]]
    executada = d["expressao_geral"]
    correntes = {s: _problemas(ctx, d, s) for s in siglas}
    reprovadas = [s for s, (c, _) in correntes.items() if c != OK]
    if reprovadas:
        g.falha(f"bases correntes já reprovadas: {reprovadas} — "
                f"{correntes[reprovadas[0]][1][:1]}")
        return

    def so_a_base(nome, alvo, mutar, codigo, trechos, composicao=None):
        """Mutação na fonte de `alvo` (ou compositor errado): reprova `alvo` com o código e
        os trechos esperados, e nenhuma outra base."""
        if alvo is None:
            g.falha(f"mutação não aplicada: {nome} (nenhuma base com a condição)")
            return
        dado = fonte_de(ctx, d, alvo)
        original = copy.deepcopy(dado)
        if mutar:
            mutar(dado)
            if dado == original:
                g.falha(f"mutação não aplicada: {nome}")
                return
        cx = com_fonte(ctx, alvo, dado)
        cod, msgs = _problemas(cx, d, alvo, composicao)
        outras = {s: _problemas(cx, d, s)[0] for s in siglas if s != alvo}
        trechos = (trechos,) if isinstance(trechos, str) else tuple(trechos)
        faltam = [x for x in trechos if not any(x in m for m in msgs)]
        afetadas = [s for s, c in outras.items() if c != OK]
        if cod != codigo:
            g.falha(f"{nome} [{alvo}]: código {cod.name}, esperado {codigo.name} — "
                    f"{msgs[:1]}")
        elif faltam:
            g.falha(f"{nome} [{alvo}]: faltou {faltam} — {msgs[:1]}")
        elif afetadas:
            g.falha(f"{nome} [{alvo}]: reprovou também {afetadas}")
        else:
            achado = next(m for m in msgs if any(x in m for x in trechos))
            g.ok(f"reprovou só a base ({cod.name}): {nome} [{alvo}] — {achado[:80]}")

    primeira = siglas[0]
    ultima = siglas[-1]

    # Critérios: renumerar o protocolo sem atualizar a fonte.
    ce = sorted({c["id"] for c in d["criterios"]}, key=lambda x: int(x[2:]))
    novo = f"{I_CE.prefixo}{int(ce[-1][2:]) + 90}"
    def renumera(x):
        for c in x["criterios"]:
            c["ids"] = [novo if i == ce[0] else i for i in c["ids"]]
    so_a_base("fonte cita critério inexistente e omite o vigente", primeira, renumera, R,
              (novo, ce[0]))

    # Forma de execução: ausente e fora do domínio.
    so_a_base("forma de execução ausente", ultima,
              lambda x: x["execucao"].pop("forma"), P, ("`forma`",))
    so_a_base("forma de execução fora do domínio", ultima,
              lambda x: x["execucao"].update(forma="dividida"), P, ("dividida",))

    # Teto: ausente e ilegível.
    so_a_base("teto ausente", primeira, lambda x: x["cobertura"].pop("teto"), P, ("`teto`",))
    so_a_base("teto ilegível", primeira, lambda x: x["cobertura"].update(teto="curto"), P,
              ("curto",))

    # Plural: ausente, fora do domínio, idioma sem valor.
    so_a_base("plural ausente", primeira, lambda x: x["cobertura"].pop("plural"), P,
              ("`plural`",))
    so_a_base("plural fora do domínio", primeira,
              lambda x: x["cobertura"].update(plural="omitido"), P,
              (A.PLURAL_EXPLICITO, A.PLURAL_LEMATIZACAO))
    multi = base_com(ctx, d, lambda x: len({i for v in x["cobertura"]["idiomas"].values()
                                           for i in v}) > 1)
    if multi:
        dado_m = fonte_de(ctx, d, multi)
        idiomas_m = sorted({i for v in dado_m["cobertura"]["idiomas"].values() for i in v})
        so_a_base("plural por idioma sem um dos idiomas", multi,
                  lambda x: x["cobertura"].update(
                      plural={i: A.PLURAL_EXPLICITO for i in idiomas_m[:-1]}), P,
                  (idiomas_m[-1],))
    else:
        g.falha("mutação não aplicada: plural por idioma (nenhuma base com mais de um idioma)")

    # Plural pela lematização sem lematização medida; e com ela medida (não reprova).
    def lematizacao_nao_medida(x):
        """A lematização sem medição: sem resultado da sondagem que a verifica (a situação
        calculada cai a `nao_verificado`), ou declarada não verificada."""
        x["cobertura"]["plural"] = A.PLURAL_LEMATIZACAO
        for s in x["sintaxe"]:
            if s["categoria"] == A.CATEGORIA_LEMATIZACAO:
                # Desligado da sondagem (que pode sustentar outras capacidades), declarado
                # não verificado.
                sd = s.pop("sondagem", None)
                for roteiro in x.get("sondagens", []):
                    if roteiro["id"] == sd:
                        roteiro["elementos"] = [e for e in roteiro["elementos"]
                                                if e != s["elemento"]]
                s.update(situacao=A.SITUACAO_NAO_VERIFICADO, sem_sondagem="autoteste")
    so_a_base("plural pela lematização sem lematização medida", primeira,
              lematizacao_nao_medida, R, (A.PLURAL_LEMATIZACAO,))
    dado = fonte_de(ctx, d, primeira)
    dado["cobertura"]["plural"] = A.PLURAL_LEMATIZACAO
    # Lematização medida: resultado sintético de leitura de medição da sondagem que a
    # verifica; a situação e a citação saem calculadas.
    roteiro = {x["id"]: x for x in dado.get("sondagens", [])}
    for s in dado["sintaxe"]:
        if s["categoria"] == A.CATEGORIA_LEMATIZACAO and s.get("sondagem") in roteiro:
            sd = roteiro[s["sondagem"]]
            k = next((i for i, x in enumerate(sd["leituras"], 1)
                      if x["estado"] == A.SITUACAO_MEDICAO), None)
            if k is not None:
                dado[A.TABELA_RESULTADOS] = [r for r in dado.get(A.TABELA_RESULTADOS, [])
                                             if r.get("sondagem") != sd["id"]]
                dado[A.TABELA_RESULTADOS].append(resultado_sintetico(sd, k))
            s.pop("idioma", None)
    cod, msgs = _problemas(com_fonte(ctx, primeira, dado), d, primeira)
    g.testa(f"plural pela lematização com lematização medida e citada não reprova "
            f"essa dimensão [{primeira}]",
            not any(A.PLURAL_LEMATIZACAO in m for m in msgs), f"{cod.name} {msgs[:1]}")
    plural_da_str(ctx, g, primeira, dado)
    plural_na_cobertura(ctx, g, primeira, dado)

    # Termo só no singular na forma curada, e o mesmo termo declarado não contável. A base
    # não pode ter sondagem que transforme a expressão executada: na forma curada ela deixa
    # de ter consulta composta, e a transformação reprovaria por outro motivo antes do
    # diagnóstico que este caso mede.
    alvo_c = base_com(ctx, d, lambda x: any("en" in v for v in
                                            x["cobertura"]["idiomas"].values())
                      and x["cobertura"]["plural"] == A.PLURAL_EXPLICITO
                      and not _transforma_a_executada(x, executada))
    fid_c = next((f for f in sorted(d["strings"]) if _termo_regular(d, f, "en")), None)
    if alvo_c and fid_c:
        termo = _termo_regular(d, fid_c, "en")
        dado_c = fonte_de(ctx, d, alvo_c)
        if "en" not in dado_c["cobertura"]["idiomas"].get(fid_c, []):
            alvo_c = None
    if alvo_c and fid_c:
        ancoras = list(d["ancoras"])
        def curada(x):
            x["execucao"]["forma"] = "curada"
            x["curadas"] = [{"grupo": "autoteste", "consulta": f'"{termo}"',
                             "facetas": sorted(set(ancoras + [fid_c]))}]
            # A forma curada tem uma só consulta, de id "1": a referência de sondagem a
            # outra consulta da executada deixa de existir e é realinhada na cópia, para o
            # caso medir o plural e não a referência.
            for s in x.get("sondagens", []):
                for c in s["consultas"]:
                    if (c.get("expressao") == executada and "consulta" in c
                            and c["consulta"] not in ("1", A.CONSULTA_MAIS_LONGA)):
                        c["consulta"] = "1"
        so_a_base("termo só no singular na forma curada", alvo_c, curada, R,
                  (repr(termo), fid_c, "en"))
        dado = fonte_de(ctx, d, alvo_c)
        curada(dado)
        from ..dominio.termos import principal                              # noqa: PLC0415
        exc = (ctx.texto_termos.rstrip("\n") + "\n\n[[palavras]]\n"
               f'forma = "{principal(termo, "en")}"\nidioma = "en"\ncontagem = "nao_contavel"\n'
               'origem = "autoteste"\n')
        cx = com_fonte(ctx, alvo_c, dado).com_termos(exc)
        _, msgs = _problemas(cx, d, alvo_c)
        g.testa(f"termo só no singular declarado não contável não reprova [{alvo_c}]",
                not any("só no singular" in m and repr(termo) in m for m in msgs),
                f"{msgs[:1]}")
    else:
        g.falha("mutação não aplicada: termo só no singular na forma curada")

    # Invariante contra gerador errado.
    # A geral só contém as âncoras: a mutação cai numa faceta que o seu bloco tem.
    fid_omite = sorted(d["ancoras"])[-1]
    so_a_base(f"compositor omite um termo de {fid_omite} no bloco de {executada}", primeira,
              None, R, ("não está no bloco",), composicao=_omite(fid_omite, executada))
    com_teto = base_com(ctx, d, lambda x: isinstance(x["cobertura"]["teto"], int))
    if com_teto:
        teto = fonte_de(ctx, d, com_teto)["cobertura"]["teto"]
        so_a_base("compositor deixa consulta acima do teto", com_teto, None, R,
                  (f"acima do teto de caracteres declarado ({teto})",),
                  composicao=_alonga(executada, teto))
    else:
        g.falha("mutação não aplicada: consulta acima do teto (nenhuma base com teto)")
    com_explicito = base_com(ctx, d, lambda x: x["cobertura"]["plural"] ==
                             A.PLURAL_EXPLICITO and not x.get("radical"))
    so_a_base("compositor esquece a flexão", com_explicito, None, R, ("não está no bloco",),
              composicao=_sem_flexao)

    # Termo sem origem e variante de classe não declarada: o adaptador não inventa termo e a
    # cobertura nomeia a classe que a fonte não autorizou.
    inventado = "termo inventado pelo autoteste"
    so_a_base("compositor acrescenta termo sem origem", primeira, None, R,
              ("não consta das facetas", inventado),
              composicao=_inventa(fid_omite, executada, inventado))
    alvo_p = next(((fid, t, i, v["termo"])
                   for fid, s in d["strings"].items() for t in s["literais"]
                   for i in idiomas_do_termo(d, fid).get(t, ())
                   for v in analisa_termo(t, i)["variantes"]
                   if v["classe"] == A.DERIVACAO_PADRAO and v["termo"] not in s["literais"]),
                  None)
    if alvo_p:
        fid_p, termo_p, idioma_p, variante_p = alvo_p
        so_a_base("compositor acrescenta variante de padrão não declarada", primeira, None, R,
                  (fid_p, A.DERIVACAO_PADRAO, variante_p),
                  composicao=_inventa(fid_p, executada, variante_p))
        dado_p = fonte_de(ctx, d, primeira)
        dado_p["cobertura"]["derivacoes"] = list(
            dict.fromkeys(list(dado_p["cobertura"].get("derivacoes") or [])
                          + [A.DERIVACAO_PADRAO]))
        base_p = da_base(com_fonte(ctx, primeira, dado_p), d, primeira).derivado
        esperado_p = esperado_por_faceta(base_p, d, le_excecoes(ctx))
        g.testa(f"classe `padrao` declarada inclui a variante no esperado [{primeira}]",
                variante_p in esperado_p.get(fid_p, set()), f"{variante_p!r} ausente")
    else:
        g.nao_executa("variante de padrão fora da STR: nenhum termo do quadro a produz",
                      quantos=2)
    # `singular`: a variante mecânica de um plural que a flexão de número não cobre. O
    # termo é sintético, para não depender das exceções de flexão do projeto.
    fid_s = sorted(d["ancoras"])[-1]
    if fid_s in d["strings"]:
        d_s = copy.deepcopy(d)
        tabela_s = next(f for f in d_s["tabelas"] if f["id"] == fid_s)
        tabela_s["linhas"]["pt"]["livre"].append("práticas autotestes")
        d_s["strings"][fid_s]["literais"].append("práticas autotestes")
        d_s["strings"][fid_s]["termos"].append("práticas autotestes")
        variante_s = "prática autoteste"
        cod, msgs = _problemas(ctx, d_s, primeira,
                               _inventa(fid_s, d_s["expressao_geral"], variante_s))
        g.testa("forma singular não declarada reprova, nomeando a classe e o termo",
                cod == R and any(variante_s in m and A.DERIVACAO_SINGULAR in m
                                 for m in msgs), f"{cod.name} {msgs[:1]}")
        dado_s = fonte_de(ctx, d, primeira)
        dado_s["cobertura"]["derivacoes"] = list(
            dict.fromkeys(list(dado_s["cobertura"].get("derivacoes") or [])
                          + [A.DERIVACAO_SINGULAR]))
        base_s = da_base(com_fonte(ctx, primeira, dado_s), d_s, primeira).derivado
        esperado_s = esperado_por_faceta(base_s, d_s, le_excecoes(ctx))
        g.testa(f"classe `singular` declarada inclui a forma no esperado [{primeira}]",
                variante_s in esperado_s.get(fid_s, set()), f"{variante_s!r} ausente")
    else:
        g.falha(f"mutação não aplicada: faceta {fid_s} ausente")

    # Estratégia de proximidade: bloco cercado no campo de `[prosa]` não entra no derivado.
    prox = base_com(ctx, d, lambda x: isinstance(x["composicao"]["proximidade"], dict))
    if prox:
        dado = fonte_de(ctx, d, prox)
        antes = da_base(ctx, d, prox).derivado
        dado[A.T_PROSA.chave]["estrategia_de_proximidade"] = \
            "Discussão.\n\n```\nTS=(a NEAR/2 b)\n```\n"
        cx = com_fonte(ctx, prox, dado)
        depois = da_base(cx, d, prox).derivado
        _, _, texto = gera_base(cx, d, prox)
        g.testa(f"bloco cercado na estratégia de proximidade não entra no derivado [{prox}]",
                antes["expressoes"] == depois["expressoes"]
                and re.search(r"^### Estratégia de proximidade$", texto, re.M) is not None,
                "derivado mudou ou subseção ausente")
    else:
        g.falha("mutação não aplicada: estratégia de proximidade (nenhuma base com "
                "proximidade)")

    # Memo da derivação: mudar um termo da faceta, com a mesma fonte, muda o derivado e a
    # chave. Desligada a chave de conteúdo, o segundo caso devolveria o derivado do primeiro.
    radicais = {r["faceta"] for r in fonte_de(ctx, d, primeira).get("radical", [])}
    fid_m = next((f for f in sorted(d["strings"])
                  if f not in radicais and len(nucleo(d, f)) >= 2), None)
    if fid_m is None:
        g.nao_executa("memo da derivação: nenhuma faceta com dois termos para retirar")
    else:
        termo_m = nucleo(d, fid_m)[-1]
        d_m = copy.deepcopy(d)
        d_m["strings"][fid_m]["literais"].remove(termo_m)
        # As bases partem do núcleo do quadro: o termo sai também das linhas do QT.
        for linhas in next(f for f in d_m["tabelas"] if f["id"] == fid_m)["linhas"].values():
            for lista in linhas.values():
                while termo_m in lista:
                    lista.remove(termo_m)
        antes = da_base(ctx, d, primeira).derivado
        depois = da_base(ctx, d_m, primeira).derivado
        termos_antes = {t for x in antes["facetas"] if x["faceta"] == fid_m
                        for t in x["termos"]}
        termos_depois = {t for x in depois["facetas"] if x["faceta"] == fid_m
                         for t in x["termos"]}
        g.testa(f"memo da derivação ({primeira}, {fid_m}): mudar um termo da faceta muda o "
                f"derivado e a chave",
                termo_m in termos_antes and termo_m not in termos_depois
                and antes.get("_memo_chave") != depois.get("_memo_chave"),
                f"{termo_m!r} em antes={termo_m in termos_antes}, "
                f"em depois={termo_m in termos_depois}")
        # A cobertura usa a mesma chave da derivação: rederivada a base com o termo retirado,
        # a cobertura da faceta muda e não volta do memo anterior.
        cob_antes = cobertura_por_faceta(antes, d, le_excecoes(ctx))
        cob_depois = cobertura_por_faceta(depois, d_m, le_excecoes(ctx))
        g.testa(f"memo da cobertura ({primeira}, {fid_m}): mudar um termo da faceta muda a "
                f"cobertura",
                cob_antes.get(fid_m) != cob_depois.get(fid_m),
                f"antes={cob_antes.get(fid_m)} depois={cob_depois.get(fid_m)}")

    # A chave cobre tudo o que a leitura da fonte consulta além do texto: a escada do
    # protocolo (variantes) e, na configuração, a pasta e a dimensão do recorte. A geração
    # reusa a composição do memo; chave sem esses insumos devolveria a composição de antes.
    chave = _chave_derivacao(ctx, d, primeira, True)
    d_e = copy.deepcopy(d)
    d_e["escada"] = list(d.get("escada") or []) + [{"degrau": "autoteste"}]
    cfg_c = copy.copy(ctx.config)
    cfg_c.dado = copy.deepcopy(ctx.config.dado)
    cfg_c.dado["conferencia"]["dimensao_recorte"] += "-autoteste"
    g.testa(f"memo da derivação ({primeira}): mudar a escada do protocolo muda a chave",
            _chave_derivacao(ctx, d_e, primeira, True) != chave, "chave igual")
    g.testa(f"memo da derivação ({primeira}): mudar a dimensão do recorte na configuração "
            f"muda a chave",
            _chave_derivacao(ctx.com_config(cfg_c), d, primeira, True) != chave,
            "chave igual")
    # O digest é do conteúdo, não da identidade: a cópia do protocolo que o autoteste altera
    # no lugar reusa o derivado enquanto não muda. Chave por objeto faltaria sempre.
    g.testa(f"memo da derivação ({primeira}): cópia do protocolo dá a mesma chave",
            _chave_derivacao(ctx, copy.deepcopy(d), primeira, True) == chave,
            "chave diferente")

    # Relatos das bases: o rótulo do teto igual ao número da expressão não se repete, e a
    # cobertura omite as contagens iguais a zero.
    from .. import achados as AH                                    # noqa: PLC0415
    from .. import coerencia as CO                                  # noqa: PLC0415
    derivadas = {s: da_base(ctx, d, s).derivado for s in siglas}
    rels = CO.relatos_bases(ctx, d)
    alvo_rotulo = next((s for s in siglas
                        if derivadas[s]["declaracao"].get("teto") is None
                        and (m := maior_consulta(derivadas[s]))
                        and m[2] == m[1].removeprefix("EB")), None)
    if alvo_rotulo:
        m = maior_consulta(derivadas[alvo_rotulo])
        texto = next(str(x) for x in rels if x.tipo == AH.TETO and x.sigla == alvo_rotulo)
        g.testa(f"relato do teto [{alvo_rotulo}]: rótulo do teto igual ao número da "
                f"expressão é omitido", f"({m[1]})" in texto and f"({m[1]}," not in texto,
                texto)
        original = CO.maior_consulta
        try:
            CO.maior_consulta = lambda base: (123, ident(I_EB, 4), "4a2")
            texto_r = next(str(x) for x in CO.relatos_bases(ctx, d)
                           if x.tipo == AH.TETO and x.sigla == alvo_rotulo)
        finally:
            CO.maior_consulta = original
        g.testa(f"relato do teto [{alvo_rotulo}]: rótulo diferente do número da expressão "
                f"mantém o rótulo", f"({ident(I_EB, 4)}, '4a2')" in texto_r, texto_r)
    else:
        g.falha("mutação não aplicada: rótulo do teto igual ao número da expressão")

    covs = [x for x in rels if x.tipo == AH.COBERTURA and x.dados]
    com_zero = [str(x) for x in covs
                if any(x.dados[k] == 0 and f"0 {rotulo}" in str(x)
                       for k, rotulo in (("por_radical", "por radical"),
                                         ("declarados", "declarados"),
                                         ("descobertos", "descobertos")))]
    g.testa("relatos de cobertura omitem as contagens iguais a zero", not com_zero,
            f"{com_zero[:1]}")
    incompleta = next((x for x in covs
                       if x.dados["descobertos"] == 0
                       and (x.dados["cobertos"] != x.dados["esperados"]
                            or any(v["fora"] for v in x.dados["classes"].values()))), None)
    if incompleta:
        texto = str(incompleta)
        g.testa("relato incompleto de cobertura sem contagem zerada: mantém as contagens "
                "positivas e omite as zeradas",
                "0 descobertos" not in texto and "0 por radical" not in texto
                and "0 declarados" not in texto
                and any(f"{incompleta.dados[k]} {rotulo}" in texto
                        for k, rotulo in (("por_radical", "por radical"),
                                          ("declarados", "declarados"))),
                texto)
    else:
        g.falha("mutação não aplicada: relato incompleto de cobertura com contagem zerada")
