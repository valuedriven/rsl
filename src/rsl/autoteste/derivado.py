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
from ..cobertura import cobertura_base, cobertura_por_faceta, esperado_por_faceta
from ..erros import ProtocoloInvalido, Reprovado
from ..adaptadores import da_base
from ..adaptadores.derivado import _chave_derivacao
from ..dominio.termos import Indecidivel, le_excecoes, plural_por_regra
from ..geracao import analisa_termo, idiomas_do_termo
from ..adaptadores import Composicao, gera_base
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


def casos(ctx, g):
    d = ctx.protocolo()
    siglas = [b["sigla"] for b in d["bases"]]
    executada = d["executada"]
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
    fid_omite = sorted(d["strings"])[-1]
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
    fid_s = "FCT3"
    if fid_s in d["strings"]:
        d_s = copy.deepcopy(d)
        tabela_s = next(f for f in d_s["tabelas"] if f["id"] == fid_s)
        tabela_s["linhas"]["pt"]["livre"].append("práticas autotestes")
        d_s["strings"][fid_s]["literais"].append("práticas autotestes")
        d_s["strings"][fid_s]["termos"].append("práticas autotestes")
        variante_s = "prática autoteste"
        cod, msgs = _problemas(ctx, d_s, primeira,
                               _inventa(fid_s, d_s["executada"], variante_s))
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
                  if f not in radicais and len(d["strings"][f]["literais"]) >= 2), None)
    if fid_m is None:
        g.nao_executa("memo da derivação: nenhuma faceta com dois termos para retirar")
    else:
        termo_m = d["strings"][fid_m]["literais"][-1]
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
