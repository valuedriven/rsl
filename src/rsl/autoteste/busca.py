"""Autoteste da busca: a prova da composição reprova cada relação quebrada, a recuperação das sementes é
relatada sobre o conjunto, sem intervalo, o casamento local usa os termos da base e o
corpus da derivação é só a executada."""

import contextlib
import copy
import csv
import hashlib
import io
import json
import pathlib
import re
import shutil
import tempfile
import tomllib
import urllib.error
import urllib.parse

from ..dominio.controle_terminologico import MARCADOR_DOI
from .. import adaptadores as A
from ..integracoes.memoria import EspiaoZotero
from ..integracoes.zotero import cliente as ZC, copia as ZP
from ..busca import Busca
from ..busca import deduplicacao as D
from ..busca import execucao as E
from ..busca.recuperacao import (VIA_AMBOS, VIA_DOI, avalia_recuperacao, casa_sementes,
                                 casa_titulo, chave_titulo, recupera_sementes,
                                 registros_unicos)
from ..busca.anatomia import diagnosticar, monta_niveis, selecao
from ..dominio.expressoes import (I_EB, derivaveis, grupos_em_facetas, papeis,
                                  prova_da_composicao,
                                  satisfaz_em)
from ..busca.derivacao import (carrega_facetas, derivar, expressoes_de, facetas_atingidas,
                               padrao, texto_do, vocabulario_da_base)
from ..busca.fidelidade import fidelidade
from ..adaptadores.leitores import (SEPARADOR_VALORES, TIPOS_RIS, le_arquivo, le_nbib,
                                    le_ris, le_wos_txt, ris_de)
from ..busca.registro import (caminho_do_cache, caminho_do_registro,
                              chave_dedup, identificador_execucao, le_texto,
                              problemas_registro, texto_do_registro)
from ..busca.sensibilidade import sensibilidade
from ..busca.simulacao import diagnostica, simula_base, valida_termos
from ..busca.simulacao import candidatos as candidatos_da_amostra
from ..config import Configuracao, DadoDeEnsaio, relativo
from ..erros import DadosInvalidos, ErroRSL, FonteExterna, Uso
from ..dominio.fontes import I_BD
from ..dominio.questoes import I_FCT
from ..dominio.sementes import I_SE
from ..dominio.termos import FACETA_EXCLUIDOS, formas_de_numero
from ..markdown import normaliza
from ..memo import Memo
from ..saida import Saida, em_verboso
from ..adaptadores import I_EX, da_base
from ..geracao import idiomas_do_termo, nucleo
from . import ident
from . import acoes_de, copia_da_entidade, temporarios_em
from .fontes import (base_com, com_fonte, com_piloto_de_fidelidade, com_registro,
                     contexto_com_exclusao, contexto_com_exclusao_e_negacao, execucoes_gravadas,
                     fonte_de, piloto_de_fidelidade_na_pasta)
from ..integracoes.zotero.copia import CMD_COPIAR as Z_CMD


def composicao(ctx, g):
    """Cada defeito é injetado numa cópia da composição lida (em STRn, como no protocolo);
    os papéis são recalculados sobre a cópia, como a leitura faria, e a prova tem de
    reprovar pelo motivo esperado. Os identificadores vêm dos papéis do protocolo."""
    d = ctx.protocolo()
    p = d["papeis"]
    geral, complementares = p["geral"], p["complementares"]
    faceta_de = {v["id"]: fid for fid, v in d["strings"].items()}

    def prova(expressoes, complementares_=None, extra=None):
        dm = copy.deepcopy(d)
        dm["expressoes"] = expressoes
        if complementares_ is not None:
            dm["expressoes_complementares"] = complementares_
        # `extra` mapeia uma STR a uma faceta fora do conjunto provado: o grupo que a usa
        # nunca é satisfeito por nenhuma combinação.
        grupos = grupos_em_facetas(expressoes, {**faceta_de, **(extra or {})})
        return prova_da_composicao(grupos, papeis(dm), faceta_de)

    def testa(nome, achados_, espera):
        achados = [x for x in achados_ if espera in x]
        if achados:
            g.ok(f"reprovou: {nome} — {achados[0][:88]}")
        else:
            g.falha(f"não reprovou pelo motivo esperado ({espera!r}): {nome}")

    achados_base = prova(copy.deepcopy(d["expressoes"]))
    g.testa("composição do protocolo aprovada pela prova", not achados_base,
            achados_base[0][:80] if achados_base else "")
    if not complementares or len(d["expressoes"][geral]) < 2:
        g.falha(f"o protocolo não tem complementar e geral de dois grupos para mutar: {p}")
        return

    # Complementar mais larga que a geral: sem o último grupo da geral, ela a contém.
    m = copy.deepcopy(d["expressoes"])
    alvo = next((c for c in complementares if m[c] != m[geral][:-1]), complementares[0])
    m[alvo] = m[geral][:-1]
    if m == d["expressoes"]:
        g.falha(f"mutação não aplicada: complementar {alvo} fora da geral")
    else:
        achados_fora = prova(m)
        testa(f"complementar {alvo} fora da geral {geral}", achados_fora, "não está contida")
        # A falha nomeia a combinação de facetas em que a contenção não vale.
        g.testa("a reprovação da complementar nomeia a combinação de facetas",
                any(" em [" in x for x in achados_fora if "não está contida" in x))
    m = copy.deepcopy(d["expressoes"])
    m[alvo] = m[alvo] + [["STRZ"]]
    testa(f"complementar {alvo} insatisfazível", prova(m, extra={"STRZ": "FCTZ"}),
          "não é satisfeita por nenhuma combinação")
    m = copy.deepcopy(d["expressoes"])
    m["MUT1"] = copy.deepcopy(m[geral])
    testa("complementar declarada e ausente da composição",
          prova(d["expressoes"], complementares + ["MUT1"]), "ausentes da composição")
    # Número de complementares variável: uma a mais, contida na geral, não reprova e entra nas
    # deriváveis sem alteração de código.
    dm = copy.deepcopy(d)
    dm["expressoes"] = m
    dm["expressoes_complementares"] = complementares + ["MUT1"]
    g.testa("complementar a mais, contida na geral, não reprova e é derivável",
            not prova(m, complementares + ["MUT1"])
            and "MUT1" in derivaveis(papeis(dm)))

    # Exclusão na composição: o grupo da STRX entra depois das facetas e antes das
    # cláusulas, inteiro em cada consulta, e fica fora dos termos das facetas.
    if "en" not in d["idiomas"]:
        g.falha("mutação não aplicável: composição com exclusão — sem o idioma en")
        return
    cx_ex, d_ex = contexto_com_exclusao(ctx)
    base_sc = base_com(cx_ex, d_ex, lambda x: any(
        c.get("campo") == "TITLE-ABS-KEY" for c in x["composicao"]["facetas"]))
    if base_sc is None:
        base_sc = base_com(cx_ex, d_ex, lambda x: x["execucao"]["forma"] == "unica")
    if base_sc is None:
        g.falha("mutação não aplicada: base para a composição com exclusão")
        return
    dado = fonte_de(cx_ex, d_ex, base_sc)
    dado["sintaxe"].append({
        "elemento": "Negação por AND NOT no campo TITLE-ABS-KEY",
        "categoria": "negacao", "situacao": "oficial", "fonte": "https://exemplo/autoteste"})
    dado["composicao"]["negacao"] = {
        "operador": "AND NOT", "campo": "TITLE-ABS-KEY", "forma": "envolve"}
    comp = da_base(com_fonte(cx_ex, base_sc, dado), d_ex, base_sc).composicao
    bloco = 'AND NOT TITLE-ABS-KEY("child rearing" OR "child rearings")'
    cl = next((c["clausula"] for c in dado["criterios"] if c.get("clausula")), None)
    cons = [c for k in (d_ex["expressao_geral"], *d_ex["expressoes_complementares"])
            for c in comp.expressoes[k]["consultas"]]
    g.testa(f"composição da exclusão: grupo da STRX antes das cláusulas e fora dos termos "
            f"das facetas [{base_sc}]",
            comp.exclusao_termos == ["child rearing", "child rearings"]
            and all(bloco in c["texto"] and (cl is None or
                    c["texto"].index(bloco) < c["texto"].index(cl)) for c in cons)
            and all("excluidos" not in (c.get("termos") or {}) for c in cons),
            f"{cons[:1]} {comp.exclusao_termos}")
    dado_ns = fonte_de(ctx, d, base_sc)
    dado_ns["sintaxe"].append({
        "elemento": "Negação por AND NOT no campo TITLE-ABS-KEY",
        "categoria": "negacao", "situacao": "oficial", "fonte": "https://exemplo/autoteste"})
    dado_ns["composicao"]["negacao"] = {
        "operador": "AND NOT", "campo": "TITLE-ABS-KEY", "forma": "envolve"}
    b_ns = da_base(com_fonte(ctx, base_sc, dado_ns), d, base_sc).composicao
    b0 = da_base(ctx, d, base_sc).composicao
    g.testa(f"sem STRX, a negação declarada não altera a composição [{base_sc}]",
            all(c["texto"] == c0["texto"]
                for k in (d["expressao_geral"], *d["expressoes_complementares"])
                for c, c0 in zip(b_ns.expressoes[k]["consultas"],
                                 b0.expressoes[k]["consultas"]))
            and all(bloco not in c["texto"]
                    for k in (d["expressao_geral"], *d["expressoes_complementares"])
                    for c in b0.expressoes[k]["consultas"]),
            f"{b0.expressoes[d['expressao_geral']]['consultas'][:1]}")


def recuperacao(ctx, g):
    """Relato único sobre o conjunto, sem intervalo, com dados sintéticos."""
    # O cenário sem exclusão é construído, e não suposto do projeto: o termo que o
    # pesquisador exclui não altera o que o caso prova.
    from .dado_protocolo import sem_exclusao                      # noqa: PLC0415
    ctx = sem_exclusao(ctx)
    idx = {chave_titulo("Um título completo para o teste"): [{"base": "x"}]}
    exatas, prefixo = casa_titulo(idx, chave_titulo("Um título completo para o teste"))
    g.testa("título exato é recuperação", bool(exatas) and not prefixo)
    exatas, prefixo = casa_titulo(idx, chave_titulo("Um título completo"))
    g.testa("prefixo é indício, não recuperação", not exatas and bool(prefixo))

    sementes = [{"id": ident(I_SE, k)} for k in range(1, 11)]
    av = avalia_recuperacao(sementes, {ident(I_SE, k) for k in range(1, 9)}, limiar=0.8)
    g.testa("relato único: 8/10 = 80%, sem intervalo, no limiar",
            av["recuperadas"] == 8 and av["total"] == 10 and av["proporcao"] == 0.8
            and av["aprovada"] and "intervalo" not in av and "por_papel" not in av,
            f"{av['recuperadas']}/{av['total']} aprovada={av['aprovada']}")
    av = avalia_recuperacao(sementes, {ident(I_SE, k) for k in range(1, 8)}, limiar=0.8)
    g.testa("7/10 fica abaixo do limiar de 80% e é declarada abaixo",
            av["recuperadas"] == 7 and not av["aprovada"], f"{av['proporcao']:.1%}")
    g.testa("ids recuperados na ordem das sementes",
            av["ids"] == [ident(I_SE, k) for k in range(1, 8)], f"{av['ids']}")

    # Recuperação também pelo DOI: título divergente com o mesmo DOI conta, pelo DOI; o
    # prefixo confirmado pelo DOI conta pelo DOI; o prefixo sem DOI segue indício.
    titulo = "Um título completo para o teste de recuperação pelo identificador"
    regs = [{"titulo": "Título que a base grafou de outra forma", "doi": "10.9999/AUTO.1",
             "base": "x"},
            {"titulo": titulo + " com subtítulo", "doi": "https://doi.org/10.9999/auto.2",
             "base": "x"},
            {"titulo": titulo + " e outro subtítulo", "doi": "10.9999/outro", "base": "x"},
            {"titulo": "Título exato da semente quatro do autoteste", "doi": "10.9999/auto.4",
             "base": "x"}]
    sementes = [{"id": "SX1", "titulo": "Título da semente no Zotero", "doi": "10.9999/auto.1"},
                {"id": "SX2", "titulo": titulo, "doi": "10.9999/auto.2"},
                {"id": "SX3", "titulo": titulo, "doi": "10.9999/auto.3"},
                {"id": "SX4", "titulo": "Título exato da semente quatro do autoteste",
                 "doi": "10.9999/auto.4"}]
    via = {e["id"]: (v, bool(p)) for e, v, _, p in recupera_sementes(sementes, regs)}
    g.testa("título divergente e mesmo DOI: recuperada, pelo DOI",
            via["SX1"] == (VIA_DOI, False), str(via["SX1"]))
    g.testa("prefixo de título confirmado pelo DOI: recuperada, pelo DOI",
            via["SX2"] == (VIA_DOI, False), str(via["SX2"]))
    g.testa("prefixo de título sem o DOI da semente: segue indício, não recuperada",
            via["SX3"] == ("", True), str(via["SX3"]))
    g.testa("título exato e DOI: recuperada pelos dois",
            via["SX4"] == (VIA_AMBOS, False), str(via["SX4"]))

    # STRX: a semente não recuperada cujo título, resumo ou palavras-chave casa o termo
    # excluído sai como indício de perda pela exclusão, com o termo casado e sem mudar a
    # contagem; sem STRX, a mesma exportação não aponta o indício.
    from ..busca.recuperacao import recuperacao as roda_recuperacao        # noqa: PLC0415
    from .sinteticos import sementes as sementes_do_zotero               # noqa: PLC0415
    bx0, sigla_x, motivos_x = _base_que_compoe(ctx)
    if sigla_x is None:
        g.nao_executa("recuperação com STRX: nenhuma base com composição legível — "
                      + "; ".join(motivos_x), quantos=2)
    else:
        doc = copy.deepcopy(sementes_do_zotero(ctx))
        idx = next(k for k, e in enumerate(bx0.d["sementes"])
                   if sigla_x in (e.get("bases") or []))
        alvo = bx0.d["sementes"][idx]
        doc["itens"][idx]["data"]["abstractNote"] = (
            (doc["itens"][idx]["data"].get("abstractNote") or "") + " child rearing")
        cx_m = ctx.com_zotero(doc)
        cx_x, _ = contexto_com_exclusao_e_negacao(cx_m)
        with tempfile.TemporaryDirectory() as tmp:
            pasta = pathlib.Path(tmp)
            (pasta / "exec.ris").write_text(
                _ris([("Registro sintetico sem relacao", 2020, "10.0000/at.rec1")]),
                encoding="utf-8")
            saidas = {}
            for rotulo, c in (("com", cx_x), ("sem", cx_m)):
                registro = {"bases": {bx0.bd_de[sigla_x]: {"base": sigla_x, "execucoes": [
                    {"id": ident(I_EX, 1), "expressao": bx0.geral,
                     "arquivo": str(pasta / "exec.ris"), "registros_lidos": 1,
                     "status": "valida"}]}}}
                cfg = _em_cache(c, registro, pasta / rotulo)
                bx_c = Busca(com_registro(c.com_config(cfg), registro))
                saidas[rotulo] = _roda_analise(lambda: roda_recuperacao(bx_c))
            cod, out, erro = saidas["com"]
            total = len(bx0.d["sementes"])
            g.testa("STRX: semente não recuperada com o termo excluído no resumo sai como "
                    "indício de perda pela exclusão, com o termo casado e a contagem igual",
                    cod == Saida.OK
                    and "INDÍCIO DE PERDA PELA EXCLUSÃO — 1 semente(s) NÃO contabilizada(s):"
                    in out
                    and f"    {alvo['id']}: título, resumo ou palavras-chave casam "
                        f"'child rearing' da STRX; rever `[excluidos]` sem alterá-lo" in out
                    and f"RECUPERAÇÃO DAS SEMENTES — 0/{total} sementes recuperadas" in out,
                    f"{cod.name} {erro[:80]} {out[-300:]}")
            cod_s, out_s, erro_s = saidas["sem"]
            g.testa("sem STRX: a mesma semente não recuperada não gera o indício de perda "
                    "pela exclusão, e a contagem é a mesma",
                    cod_s == Saida.OK
                    and "INDÍCIO DE PERDA PELA EXCLUSÃO" not in out_s
                    and f"RECUPERAÇÃO DAS SEMENTES — 0/{total} sementes recuperadas" in out_s,
                    f"{cod_s.name} {erro_s[:80]} {out_s[-200:]}")


# ------------------------------------------------------------- casamento e corpus
def _padrao_com_sufixo(termo):
    """O casamento anterior a esta conferência: cada palavra com sufixo `s`/`es` opcional.
    Existe só para provar que o caso do plural irregular o reprova."""
    partes = [re.escape(x) + r"(?:e?s)?" for x in normaliza(termo).split()]
    return re.compile(r"(?<!\w)" + r"\s+".join(partes) + r"(?!\w)")


def _base_que_compoe(ctx):
    """(Busca, sigla, composição) da primeira base da tabela cuja composição se lê; (Busca,
    None, motivos) se nenhuma."""
    b = Busca(ctx)
    motivos = []
    for base in b.d["bases"]:
        try:
            return b, base["sigla"], da_base(ctx, b.d, base["sigla"]).composicao
        except ErroRSL as e:
            motivos.append(f"{base['sigla']}: {str(e)[:60]}")
    return b, None, motivos


def _segunda_base_legivel(ctx, b, sigla):
    """Sigla da primeira base além de `sigla` cuja composição se lê; None se nenhuma."""
    for base in b.d["bases"]:
        if base["sigla"] == sigla:
            continue
        try:
            da_base(ctx, b.d, base["sigla"]).composicao
            return base["sigla"]
        except ErroRSL:
            continue
    return None


def _formas_da_composicao(d, comp, fid):
    """Termos da string que a base recebe e as formas de número deles: o que o casamento
    local tem de reconhecer, lido da composição e não do vocabulário sob teste."""
    termos = comp.strings[fid]["termos"]
    idioma_de = idiomas_do_termo(d, fid)
    numero = formas_de_numero([t for t in termos if "*" not in t],
                              lambda x: idioma_de.get(x, []), comp.excecoes)
    return list(termos) + sorted(numero - set(termos))


def pre_filtro_do_padrao(_ctx, g):
    """O pré-filtro de `padrao` (as palavras literais do termo) não muda o casamento: em
    cada par de termo e trecho, `search` acha o que o regex sozinho acha. Os termos cobrem
    o '*' no fim, no meio e no começo, o acento e o hífen que `normaliza` reduz, várias
    palavras e a palavra contida noutra (o filtro passa e o regex recusa)."""
    termos = ("learning", "learn*", "e-learning", "Educação", "educa*ão", "*learning",
              "learn* environ*", "ensino-aprendizagem", "Machine  Learning", "a*b*c",
              "ambiente virtual", "Ação Docente")
    trechos = [normaliza(x) for x in (
        "Machine learning in e-learning environments", "relearning and unlearning",
        "educação a distância", "educacao", "ensino aprendizagem", "ensino; aprendizagem",
        "ambiente  virtual de aprendizagem", "virtual ambiente", "abc", "a xb c",
        "learners environmental", "acao docente", "learn", "")]
    divergentes = [(t, x) for t in termos for x in trechos
                   if (padrao(t).search(x) is None) != (padrao(t).regex.search(x) is None)]
    casados = sum(1 for t in termos for x in trechos if padrao(t).regex.search(x))
    g.testa("pré-filtro do padrão não muda o casamento em nenhum par de termo e trecho",
            not divergentes, str(divergentes[:5]))
    g.testa("controle do pré-filtro: os pares incluem casamentos e recusas",
            0 < casados < len(termos) * len(trechos), f"{casados} casamento(s)")


def casamento(ctx, g):
    """O plural que o sufixo `s`/`es` não alcança, tomado da composição de uma base, é
    reconhecido pelo vocabulário da base e não pelo casamento antigo sobre os termos do
    protocolo; nenhum sufixo aproximado volta; a base que lematiza casa a forma de número
    que a string dela não traz; e cada registro se casa com os termos da sua base."""
    # O cenário sem exclusão é construído, e não suposto do projeto: o termo que o
    # pesquisador exclui não altera o que o caso prova.
    from .dado_protocolo import sem_exclusao                      # noqa: PLC0415
    ctx = sem_exclusao(ctx)
    b, sigla, comp = _base_que_compoe(ctx)
    if sigla is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(comp))
        return
    vocab = carrega_facetas(b, [sigla])
    # O casamento antigo partia dos termos do protocolo sem o plural que a STR agora traz (o
    # núcleo do quadro): com a STR, `thesauri` seria termo do protocolo e o caso perderia a
    # premissa de uma forma de número fora do alcance do sufixo.
    from ..dominio.termos import FACETA_EXCLUIDOS                   # noqa: PLC0415
    facetas = [fid for fid in b.d["strings"] if fid != FACETA_EXCLUIDOS]
    antigos = {fid: [_padrao_com_sufixo(t) for t in nucleo(b.d, fid)] for fid in facetas}
    do_protocolo = {fid: {t.lower() for t in nucleo(b.d, fid)} for fid in facetas}
    achado = None
    for fid in comp.strings:
        for forma in _formas_da_composicao(b.d, comp, fid):
            if "*" in forma or forma.lower() in do_protocolo.get(fid, ()):
                continue
            reg = {"titulo": forma, "resumo": "", "palavras_chave": "", "base": sigla}
            if not any(p.search(texto_do(reg)) for p in antigos.get(fid, [])):
                achado = (fid, forma, reg)
                break
        if achado:
            break
    if achado is None:
        g.nao_executa(f"{sigla}: nenhuma forma de número fora do alcance do sufixo s/es",
                      quantos=1)
    else:
        fid, forma, reg = achado
        antigo = {n for n, ps in antigos.items() if any(p.search(texto_do(reg)) for p in ps)}
        novo = facetas_atingidas(reg, vocab)
        g.testa(f"plural irregular ({sigla}, {fid}, {forma!r}) reconhecido pelos termos da "
                f"base e não pelo sufixo s/es", fid in novo and fid not in antigo,
                f"termos da base: {sorted(novo)}; sufixo s/es: {sorted(antigo)}")

    # Sufixo aproximado: um termo da base acrescido de `es`, fora do vocabulário, não casa.
    todos = {t.lower() for f in vocab[sigla].values() for t in f["termos"]}
    alvo = next(((fid, t) for fid, f in vocab[sigla].items() for t in f["termos"]
                 if "*" not in t and (t + "es").lower() not in todos), None)
    if alvo is None:
        g.nao_executa(f"{sigla}: nenhum termo sem '*' para testar o sufixo", quantos=1)
    else:
        fid, t = alvo
        reg = {"titulo": t + "es", "resumo": "", "palavras_chave": "", "base": sigla}
        g.testa(f"sem sufixo aproximado: {t + 'es'!r} não é reconhecido em {fid} ({sigla})",
                fid not in facetas_atingidas(reg, vocab))

    _fronteira(g, sigla, vocab)
    _leitor_wos_txt(g)
    _lematizacao(ctx, g, b, sigla)
    _outra_base(ctx, g, b)

    # Memo do casamento: o registro alterado tem outra chave e o resultado muda; desligada a
    # chave de conteúdo, o segundo caso devolveria o conjunto do primeiro.
    par = next(((fid, t) for fid, f in vocab[sigla].items() for t in f["termos"]
                if "*" not in t and t), None)
    if par is None:
        g.nao_executa(f"{sigla}: nenhum termo literal para provar a invalidação do memo")
    else:
        fid, termo = par
        memo = Memo()
        com = facetas_atingidas({"titulo": termo, "resumo": "", "palavras_chave": "",
                                 "base": sigla}, vocab, memo=memo)
        sem = facetas_atingidas({"titulo": "texto sem o termo", "resumo": "",
                                 "palavras_chave": "", "base": sigla}, vocab, memo=memo)
        g.testa(f"memo do casamento ({sigla}, {fid}, {termo!r}): registro alterado muda o "
                f"resultado", fid in com and fid not in sem, f"{sorted(com)} × {sorted(sem)}")

    # STRX: o grupo `excluidos` entra no vocabulário da base com as formas de número; o
    # registro que o atinge é negado na avaliação local (`satisfaz_em`), e o grupo não é
    # exibido como faceta. Sem STRX, o vocabulário e o casamento são os de antes.
    cx_x, _ = contexto_com_exclusao_e_negacao(ctx)
    bx_x, sigla_x, comp_x = _base_que_compoe(cx_x)
    if sigla_x is None:
        g.nao_executa("STRX: nenhuma base com composição legível — " + "; ".join(comp_x),
                      quantos=6)
        return
    vocab_x = carrega_facetas(bx_x, [sigla_x])[sigla_x]
    g.testa(f"STRX: grupo `excluidos` no vocabulário ({sigla_x}), com nome vazio e as "
            "formas de número do termo",
            vocab_x.get(FACETA_EXCLUIDOS, {}).get("nome") == ""
            and vocab_x.get(FACETA_EXCLUIDOS, {}).get("termos")
            == ["child rearing", "child rearings"],
            str(vocab_x.get(FACETA_EXCLUIDOS)))
    partes = [next(t for t in vocab_x[f["id"]]["termos"] if "*" not in t)
              for f in bx_x.d["facetas"]]
    reg = {"titulo": " ".join(partes), "resumo": "contexto child rearing",
           "palavras_chave": "", "base": sigla_x}
    fac = facetas_atingidas(reg, {sigla_x: vocab_x})
    g.testa("STRX: registro com as facetas e o termo excluído no resumo é negado na "
            "derivação local",
            FACETA_EXCLUIDOS in fac and bx_x.ancoras <= fac
            and not satisfaz_em(bx_x.grupos, ident(I_EB, 1), fac)
            and expressoes_de(bx_x, fac) == [],
            f"{sorted(fac)} {expressoes_de(bx_x, fac)}")
    sem_ex = fac - {FACETA_EXCLUIDOS}
    g.testa(f"STRX: sem o grupo `excluidos`, o mesmo registro satisfaz {ident(I_EB, 1)} e compõe a "
            "executada",
            satisfaz_em(bx_x.grupos, ident(I_EB, 1), sem_ex)
            and expressoes_de(bx_x, sem_ex) == [ident(I_EB, 1), ident(I_EB, 2), ident(I_EB, 3), ident(I_EB, 4)],
            f"{sorted(sem_ex)} {expressoes_de(bx_x, sem_ex)}")
    vocab_0 = carrega_facetas(b, [sigla_x])[sigla_x]
    fac_0 = facetas_atingidas(reg, {sigla_x: vocab_0})
    g.testa("sem STRX: sem `excluidos` no vocabulário, o registro casa as facetas e "
            f"satisfaz {ident(I_EB, 1)} como antes",
            FACETA_EXCLUIDOS not in vocab_0 and FACETA_EXCLUIDOS not in fac_0
            and satisfaz_em(b.grupos, ident(I_EB, 1), fac_0)
            and expressoes_de(b, fac_0) == [ident(I_EB, 1), ident(I_EB, 2), ident(I_EB, 3), ident(I_EB, 4)],
            f"{sorted(fac_0)} {expressoes_de(b, fac_0)}")
    termo_ex = vocab_x[FACETA_EXCLUIDOS]["termos"][0]
    plural_ex = vocab_x[FACETA_EXCLUIDOS]["termos"][-1]
    reg_unido = {"titulo": "", "resumo": "", "palavras_chave": termo_ex,
                 "base": sigla_x}
    reg_partido = {"titulo": "", "resumo": "",
                   "palavras_chave": SEPARADOR_VALORES.join(termo_ex.split()),
                   "base": sigla_x}
    reg_plural = {"titulo": "", "resumo": plural_ex, "palavras_chave": "",
                  "base": sigla_x}
    g.testa("STRX: o casamento do grupo de exclusão respeita a fronteira entre trechos "
            "e reconhece a forma de número",
            FACETA_EXCLUIDOS in facetas_atingidas(reg_unido, {sigla_x: vocab_x})
            and FACETA_EXCLUIDOS not in facetas_atingidas(reg_partido, {sigla_x: vocab_x})
            and FACETA_EXCLUIDOS in facetas_atingidas(reg_plural, {sigla_x: vocab_x}),
            f"{sorted(facetas_atingidas(reg_unido, {sigla_x: vocab_x}))} "
            f"{sorted(facetas_atingidas(reg_partido, {sigla_x: vocab_x}))} "
            f"{sorted(facetas_atingidas(reg_plural, {sigla_x: vocab_x}))}")

    with tempfile.TemporaryDirectory() as tmp:
        pasta = pathlib.Path(tmp)
        (pasta / "exec.ris").write_text(_ris_sim([
            (reg["titulo"], 2020, "10.0000/at.x1", "", "contexto child rearing"),
            ("Registro generico sem casamento", 2021, "10.0000/at.x2", "", ""),
        ]), encoding="utf-8")
        facetas_esperadas = " ".join(sorted(f["id"] for f in bx_x.d["facetas"]))
        for rotulo, c in (("com", bx_x), ("sem", b)):
            registro = {"bases": {c.bd_de[sigla_x]: {"base": sigla_x, "execucoes": [
                {"id": ident(I_EX, 1), "expressao": c.geral,
                 "arquivo": str(pasta / "exec.ris"), "registros_lidos": 2,
                 "status": "valida"}]}}}
            cfg = _em_cache(c.ctx, registro, pasta / rotulo)
            cr = com_registro(c.ctx.com_config(cfg), registro)
            bx_c = Busca(cr)
            with contextlib.redirect_stdout(io.StringIO()):
                derivar(bx_c)
            por_titulo = {x["titulo"]: x for x in _linhas_csv(cfg.saida("registros"))}
            contagem = {x["expressao"]: x["registros"]
                        for x in _linhas_csv(cfg.saida("contagens"))}
            casado = por_titulo.get(reg["titulo"], {})
            if rotulo == "com":
                g.testa(f"STRX: derivação nega o registro casado, omite `excluidos` das "
                        f"facetas exibidas e não o conta em {ident(I_EB, 1)}–{ident(I_EB, 4)}",
                        casado.get("facetas") == facetas_esperadas
                        and casado.get("expressoes") == ""
                        and all("excluidos" not in x["facetas"]
                                for x in por_titulo.values())
                        and [contagem.get(e) for e in (ident(I_EB, 1), ident(I_EB, 2), ident(I_EB, 3), ident(I_EB, 4))]
                        == ["0", "0", "0", "1"],
                        f"{casado!r} {contagem}")
            else:
                g.testa(f"sem STRX: derivação do registro casado compõe {ident(I_EB, 1)}–{ident(I_EB, 4)} e as "
                        "contagens são as de antes",
                        casado.get("facetas") == facetas_esperadas
                        and casado.get("expressoes") == " ".join(ident(I_EB, k) for k in range(1, 5))
                        and [contagem.get(e) for e in (ident(I_EB, 1), ident(I_EB, 2), ident(I_EB, 3), ident(I_EB, 4))]
                        == ["1", "1", "1", "2"],
                        f"{casado!r} {contagem}")


def _leitor_wos_txt(g):
    """O texto plano da WoS separa palavras-chave repetidas com o mesmo separador que os
    demais leitores: unidas por espaço, a fronteira entre valores se perderia no casamento."""
    reg = le_wos_txt("PT J\nTI Titulo do teste\nDE learning\nDE context awareness\nER\n")[0]
    esperado = f"learning{SEPARADOR_VALORES}context awareness"
    g.testa("leitor .txt da WoS separa palavras-chave repetidas com o separador de valores",
            reg["palavras_chave"] == esperado, repr(reg["palavras_chave"]))


def _fronteira(g, sigla, vocab):
    """Um termo de várias palavras, partido em dois pedaços que sozinhos não casam a
    faceta, não é reconhecido quando os pedaços estão em palavras-chave distintas nem
    quando um está no título e o outro no resumo; inteiro numa palavra-chave, é. O termo e
    o corte vêm do vocabulário da base, e a escolha usa os padrões, não a função sob teste."""
    achado = None
    for fid, f in vocab[sigla].items():
        for t in f["termos"]:
            palavras = t.split()
            if "*" in t or len(palavras) < 2:
                continue
            for k in range(1, len(palavras)):
                a, c = " ".join(palavras[:k]), " ".join(palavras[k:])
                if not any(p.search(normaliza(x)) for p in f["padroes"] for x in (a, c)):
                    achado = (fid, t, a, c)
                    break
            if achado:
                break
        if achado:
            break
    if achado is None:
        g.nao_executa(f"fronteira ({sigla}): nenhum termo de várias palavras partível")
        return
    fid, t, a, c = achado
    sep = SEPARADOR_VALORES
    inteiro = {"titulo": "", "resumo": "", "palavras_chave": f"outra{sep}{t}", "base": sigla}
    entre_chaves = dict(inteiro, palavras_chave=f"{a}{sep}{c}")
    entre_campos = dict(inteiro, titulo=a, resumo=c, palavras_chave="")
    g.testa(f"fronteira ({sigla}, {fid}): {t!r} inteiro numa palavra-chave é reconhecido",
            fid in facetas_atingidas(inteiro, vocab))
    g.testa(f"fronteira ({sigla}, {fid}): {a!r}{sep}{c!r} em palavras-chave distintas não "
            f"forma {t!r}", fid not in facetas_atingidas(entre_chaves, vocab))
    g.testa(f"fronteira ({sigla}, {fid}): {a!r} no título e {c!r} no resumo não formam "
            f"{t!r}", fid not in facetas_atingidas(entre_campos, vocab))
    # Controle: com o texto unido, o mesmo par casaria. É o que prova que os dois casos
    # acima reprovam se o casamento voltar a procurar no texto único.
    g.testa(f"controle da fronteira ({sigla}, {fid}): com o texto unido, {t!r} casaria",
            any(p.search(texto_do(entre_chaves)) for p in f["padroes"]),
            texto_do(entre_chaves))


def _lematizacao(ctx, g, b, sigla):
    """Na cópia da fonte com plural `pela lematização`, a string da base não traz a forma de
    número, e o casamento local a reconhece mesmo assim, pela forma de número do termo."""
    try:
        dado = fonte_de(ctx, b.d, sigla)
    except LookupError as e:
        g.nao_executa(f"base que lematiza: {e}")
        return
    dado.setdefault("cobertura", {})["plural"] = A.PLURAL_LEMATIZACAO
    cx = com_fonte(ctx, sigla, dado)
    bx = Busca(cx)
    try:
        comp = da_base(cx, bx.d, sigla).composicao
    except ErroRSL as e:
        g.nao_executa(f"base que lematiza ({sigla}): {str(e)[:80]}")
        return
    vocab = carrega_facetas(bx, [sigla])
    achado = None
    for fid, s in comp.strings.items():
        na_string = {t.lower() for t in s["termos"]}
        forma = next((x for x in _formas_da_composicao(bx.d, comp, fid)
                      if "*" not in x and x.lower() not in na_string), None)
        if forma:
            achado = (fid, forma)
            break
    if achado is None:
        g.nao_executa(f"base que lematiza ({sigla}): nenhuma forma de número fora da string")
        return
    fid, forma = achado
    reg = {"titulo": forma, "resumo": "", "palavras_chave": "", "base": sigla}
    g.testa(f"base que lematiza ({sigla}, {fid}): {forma!r}, ausente da string, reconhecido "
            f"pela forma de número", fid in facetas_atingidas(reg, vocab),
            f"reconhecidas: {sorted(facetas_atingidas(reg, vocab))}")


def _outra_base(ctx, g, b):
    """Um termo que só a string de uma base traz reconhece a faceta no registro dessa base e
    não no mesmo registro atribuído a outra: cada registro se casa com os termos da sua base."""
    vocab = {}
    for base in b.d["bases"]:
        try:
            vocab.update(carrega_facetas(b, [base["sigla"]]))
        except ErroRSL:
            continue
    for a in vocab:
        for c in vocab:
            if a == c:
                continue
            for fid, f in vocab[a].items():
                for t in f["termos"]:
                    if "*" in t or fid not in vocab[c]:
                        continue
                    # O par se escolhe pelos padrões de cada base, não pela função sob teste.
                    if any(p.search(normaliza(t)) for p in vocab[c][fid]["padroes"]):
                        continue
                    em_a = {"titulo": t, "resumo": "", "palavras_chave": "", "base": a}
                    em_c = dict(em_a, base=c)
                    g.testa(f"termos de outra base: {t!r} reconhece {fid} em {a} e não em {c}",
                            fid in facetas_atingidas(em_a, vocab)
                            and fid not in facetas_atingidas(em_c, vocab))
                    return
    g.nao_executa("termos de outra base: nenhum par de bases com strings diferentes", quantos=1)


def _ris(registros):
    return "".join(f"TY  - JOUR\nTI  - {t}\nPY  - {ano}\nDO  - {doi}\nER  - \n\n"
                   for t, ano, doi in registros)


def _linhas_csv(caminho):
    with caminho.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def _registro_de_outra_base(b, sigla, conf):
    """(sigla, (título, ano, doi)) de uma base diferente de `sigla`, cujo título reúne um
    termo de cada grupo de `conf` pelo vocabulário dela e é reconhecido como pertencente a
    `conf`; (None, None) se nenhuma base compõe."""
    for base in b.d["bases"]:
        outra = base["sigla"]
        if outra == sigla:
            continue
        try:
            vocab = carrega_facetas(b, [outra])
        except ErroRSL:
            continue
        termos = []
        for grupo in b.grupos[conf]:
            fid = next((f for f in grupo if f in vocab[outra]), None)
            termo = fid and next((t for t in vocab[outra][fid]["termos"] if "*" not in t),
                                 None)
            if not termo:
                break
            termos.append(termo)
        else:
            titulo = " ".join(termos)
            reg = {"titulo": titulo, "resumo": "", "palavras_chave": "", "base": outra}
            if satisfaz_em(b.grupos, conf, facetas_atingidas(reg, vocab)):
                return outra, (titulo, b.ano_min, "10.0000/autoteste.outra.1")
    return None, None


def corpus(ctx, g):
    """Geral com N registros, num registro de execução e numa pasta de saídas temporários, mais
    a execução direta de uma complementar com um registro que a geral não traz: ele não entra
    nos registros, na ordem de triagem, na contagem da geral nem na recuperação das sementes; a
    execução direta é lida pela fidelidade, como arquivo ou registrada; e `derivar` e
    `fidelidade` relatam as lidas e as deixadas de fora, com o motivo."""
    # Nenhuma base real declara piloto de fidelidade (decisão do pesquisador): o caso
    # declara o estatuto na cópia em memória, que regenera o procedimento, sem tocar a pasta.
    ctx, _ = com_piloto_de_fidelidade(ctx, ctx.protocolo())
    b, sigla, comp = _base_que_compoe(ctx)
    if sigla is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(comp))
        return
    bd = b.bd_de[sigla]
    if not b.complementares:
        g.nao_executa("o protocolo não declara complementar")
        return
    executados = [(f"Registro sintetico {k} da geral no autoteste", b.ano_min,
                   f"10.0000/autoteste.geral.{k}") for k in (1, 2)]
    so_conferencia = ("Registro sintetico presente so na execucao direta de complementar",
                      b.ano_min, "10.0000/autoteste.conferencia.1")
    # A complementar com consulta no procedimento da base tem texto vigente a que a execução
    # direta se compara; sem nenhuma, o caso da execução direta defasada não se executa.
    conf = next((c for c in b.complementares if comp.expressoes.get(c, {}).get("consultas")),
                b.complementares[0])
    tem_vigente = bool(comp.expressoes.get(conf, {}).get("consultas"))
    n = len(executados)
    with tempfile.TemporaryDirectory() as tmp:
        pasta = pathlib.Path(tmp)
        (pasta / "executada.ris").write_text(_ris(executados), encoding="utf-8")
        (pasta / "conferencia.ris").write_text(_ris(executados[:1] + [so_conferencia]),
                                               encoding="utf-8")
        registro = {"bases": {bd: {"base": sigla, "execucoes": [
            {"id": ident(I_EX, 1), "expressao": b.geral, "arquivo": str(pasta / "executada.ris"),
             "registros_lidos": n, "status": "valida"},
            {"id": ident(I_EX, 2), "expressao": conf, "arquivo": str(pasta / "conferencia.ris"),
             "registros_lidos": 2, "status": "valida"}]}}}
        # Outra base, com a geral trazendo um registro que satisfaz a complementar pelos
        # termos DELA: a fidelidade da primeira base não pode contá-lo.
        outra, de_outra = _registro_de_outra_base(b, sigla, conf)
        if outra is not None:
            (pasta / "outra.ris").write_text(_ris([de_outra]), encoding="utf-8")
            registro["bases"][b.bd_de[outra]] = {"base": outra, "execucoes": [
                {"id": ident(I_EX, 1), "expressao": b.geral, "arquivo": str(pasta / "outra.ris"),
                 "registros_lidos": 1, "status": "valida"}]}
        cfg = _em_cache(ctx, registro, pasta)
        cr = com_registro(ctx.com_config(cfg), registro)
        bx = Busca(cr)
        relato, relato_fid = io.StringIO(), io.StringIO()
        with em_verboso(True), contextlib.redirect_stdout(relato):
            derivar(bx)
            unicos = registros_unicos(bx)
        relato_reg = io.StringIO()
        with em_verboso(True), contextlib.redirect_stdout(relato_fid):
            fidelidade(bx, sigla, conf, str(pasta / "conferencia.ris"))
        with contextlib.redirect_stdout(relato_reg):
            fidelidade(bx, sigla, conf)

        def sem_execucao(id_execucao):
            """Busca com o registro de execuções sem a execução `id_execucao` da base testada."""
            d2 = copy.deepcopy(registro)
            d2["bases"][bd]["execucoes"] = [
                e for e in d2["bases"][bd]["execucoes"] if e["id"] != id_execucao]
            return Busca(com_registro(cr, d2))

        # A primeira execução é a geral; a segunda é a execução direta da complementar.
        cod_sem_executada, _, erro_sem_executada = _roda_analise(
            lambda: fidelidade(sem_execucao(ident(I_EX, 1)), sigla, conf))
        cod_sem_direta, _, erro_sem_direta = _roda_analise(
            lambda: fidelidade(sem_execucao(ident(I_EX, 2)), sigla, conf))
        # Só os da base sob teste: a segunda base, quando há, entra nas saídas pela sua
        # própria executada.
        registros = [x for x in _linhas_csv(cfg.saida("registros")) if x["base"] == sigla]
        ordem = [x for x in _linhas_csv(cfg.saida("ordem_filtragem")) if x["base"] == sigla]
        contagem = next((x for x in _linhas_csv(cfg.saida("contagens"))
                         if x["base"] == sigla and x["expressao"] == b.geral), {})

        # Defasagem na leitura: a medida prossegue com o que há e registra cada elo; o
        # relato é provado desligando-o (a medida continua, o elo some).
        rel_fid = cfg.saida("fidelidade", base=sigla, expressao=conf)

        def variante(nome, muta):
            d2 = copy.deepcopy(registro)
            muta(d2)
            return Busca(com_registro(cr, d2))

        def execucoes_de(d2, expr):
            return [e for e in d2["bases"][bd]["execucoes"] if e["expressao"] == expr]

        def com_texto(*exprs, valor="texto que não é o vigente"):
            def muta(d2):
                for expr in exprs:
                    for e in execucoes_de(d2, expr):
                        e["texto"] = valor
            return muta

        rel_fid.unlink(missing_ok=True)
        cod, texto, erro = _roda_analise(
            lambda: fidelidade(variante("fid_exec_def", com_texto(b.geral)),
                               sigla, conf, str(pasta / "conferencia.ris")))
        g.testa("defasagem na fidelidade: executada defasada com ARQUIVO prossegue, mede e "
                "registra o elo",
                cod in (Saida.OK, Saida.REPROVADO) and "TESTE DE FIDELIDADE" in texto
                and f"execução {sigla}: {b.geral}" in texto
                and "texto diferente do vigente" in texto and rel_fid.exists(),
                f"{cod.name} {texto[-200:]}")
        rel_fid.unlink(missing_ok=True)
        cod, texto, erro = _roda_analise(
            lambda: fidelidade(variante("fid_exec_def_sem_arq", com_texto(b.geral)),
                               sigla, conf))
        g.testa("defasagem na fidelidade: executada defasada sem ARQUIVO prossegue, mede e "
                "registra o elo",
                cod in (Saida.OK, Saida.REPROVADO) and "TESTE DE FIDELIDADE" in texto
                and f"execução {sigla}: {b.geral}" in texto
                and "texto diferente do vigente" in texto and rel_fid.exists(),
                f"{cod.name} {texto[-200:]}")
        rel_fid.unlink(missing_ok=True)
        if tem_vigente:
            cod, texto, erro = _roda_analise(
                lambda: fidelidade(variante("fid_direta_def", com_texto(conf)), sigla, conf))
            g.testa("defasagem na fidelidade: só a execução direta defasada prossegue, "
                    "nomeando-a",
                    cod in (Saida.OK, Saida.REPROVADO)
                    and f"execução {sigla}: {conf}" in texto
                    and f"execução {sigla}: {b.geral}" not in texto
                    and "texto diferente do vigente" in texto and rel_fid.exists(),
                    f"{cod.name} {texto[-200:]}")
        else:
            g.nao_executa(f"{sigla}: nenhuma complementar com consulta no procedimento da "
                          f"base; sem texto vigente, a execução direta não se confere "
                          f"defasada", quantos=1)
        cod, texto, erro = _roda_analise(
            lambda: fidelidade(bx, sigla, conf, str(pasta / "conferencia.ris")))
        g.testa("fidelidade com ARQUIVO e executada vigente mede como antes, sem relato de "
                "defasagem",
                "TESTE DE FIDELIDADE" in texto and rel_fid.exists()
                and "texto diferente do vigente" not in texto,
                f"{cod.name} {texto[-120:]}")
        fora = pasta / "fora.ris"
        fora.write_text(_ris([(f"Registro estranho {k} da conferência", b.ano_min,
                               f"10.0000/autoteste.fora.{k}") for k in range(10)]),
                        encoding="utf-8")
        cod, texto_f, acoes_f = acoes_de(
            lambda: fidelidade(bx, sigla, conf, str(fora)))
        g.testa("fidelidade acima do limiar reprova e indica as execuções separadas, a "
                "emenda ao protocolo e a decisão do pesquisador",
                cod == Saida.REPROVADO and "TESTE DE FIDELIDADE" in texto_f
                and rel_fid.exists() and len(acoes_f) == 1
                and "rever as execuções separadas por expressão" in acoes_f[0]
                and "emenda ao protocolo" in acoes_f[0]
                and "decisão do pesquisador" in acoes_f[0]
                and "avaliar-busca" in acoes_f[0]
                and f"indicadores medir --fidelidade --base {sigla} --expressao {conf}"
                in acoes_f[0] and "limiar" not in acoes_f[0].lower(),
                f"{cod.name} {texto_f[-120:]} {acoes_f!r}")
        from ..busca import registro as RG                    # noqa: PLC0415
        original = RG.RELATA_DEFASAGENS
        RG.RELATA_DEFASAGENS = False
        try:
            rel_fid.unlink(missing_ok=True)
            cod, texto, erro = _roda_analise(
                lambda: fidelidade(variante("fid_sem_relato", com_texto(b.geral)),
                                   sigla, conf, str(pasta / "conferencia.ris")))
        finally:
            RG.RELATA_DEFASAGENS = original
        g.testa("defasagem na fidelidade: sem o relato, o elo da defasagem some e o caso "
                "falharia (a medida continua)",
                "TESTE DE FIDELIDADE" in texto and rel_fid.exists()
                and "texto diferente do vigente" not in texto,
                f"{cod.name} {texto[-160:]}")
    chave = normaliza(so_conferencia[0])
    g.testa(f"registro só da execução direta de {conf} fora de `registros.csv` "
            f"({len(registros)} de {n})",
            len(registros) == n and all(normaliza(x["titulo"]) != chave for x in registros))
    esperado = [f"{bd}/{ident(I_EX, 1)}  {sigla} {b.geral}\n",
                f"{bd}/{ident(I_EX, 2)}  {sigla} {conf} — execução direta de complementar\n"]
    for nome, texto in (("derivar", relato.getvalue()), ("fidelidade", relato_fid.getvalue())):
        lidas, _, fora = texto.partition("deixadas de fora")
        g.testa(f"relato de `{nome}`: {b.geral} lida; {conf} deixada de fora, com o motivo", esperado[0] in lidas
                and all(x in fora and x not in lidas for x in esperado[1:]), texto[:300])
    g.testa(f"`fidelidade medir {conf}` lê o arquivo como execução direta (2 registros)",
            re.search(r"execução direta na base\s*:\s*2\b", relato_fid.getvalue()) is not None,
            relato_fid.getvalue()[-300:])
    g.testa(f"`fidelidade medir {sigla} {conf}` sem arquivo lê a execução registrada "
            f"(2 registros)", re.search(r"execução direta na base\s*:\s*2\b",
                                        relato_reg.getvalue()) is not None,
            relato_reg.getvalue()[-300:])
    g.testa("fidelidade sem a geral registrada sai com DADOS e nomeia o registro",
            cod_sem_executada == Saida.DADOS and b.geral in erro_sem_executada
            and "buscas importar" in erro_sem_executada,
            f"{cod_sem_executada.name} {erro_sem_executada[:120]}")
    g.testa("fidelidade sem execução direta registrada sai com DADOS e nomeia o registro",
            cod_sem_direta == Saida.DADOS and conf in erro_sem_direta
            and "buscas importar" in erro_sem_direta,
            f"{cod_sem_direta.name} {erro_sem_direta[:120]}")
    if outra is None:
        g.nao_executa("fidelidade por base: nenhuma segunda base com registro que "
                      f"satisfaça {conf}", quantos=1)
    else:
        g.testa(f"fidelidade de {sigla} não conta o registro da executada de {outra} que "
                f"satisfaz {conf} (conjunto derivado 0)",
                re.search(r"conjunto derivado\s*:\s*0\b", relato_fid.getvalue()) is not None,
                relato_fid.getvalue()[-300:])
    g.testa(f"registro só da execução direta de {conf} fora de `ordem_filtragem.csv` "
            f"({len(ordem)} de {n})",
            len(ordem) == n and all(normaliza(x["titulo"]) != chave for x in ordem))
    g.testa(f"contagem de {b.geral} igual aos registros da executada ({n})",
            contagem.get("registros") == str(n)
            and contagem.get("registros_com_duplicatas") == str(n), str(contagem))
    sementes = [{"id": "SX1", "titulo": so_conferencia[0]},
                {"id": "SX2", "titulo": executados[0][0]}]
    casados = {e["id"]: bool(exatas) for e, exatas, _ in casa_sementes(sementes, unicos)}
    g.testa("semente só na execução direta de complementar não conta na recuperação das sementes; a da geral conta",
            casados == {"SX1": False, "SX2": True}, str(casados))

    # Corpus sobre executada defasada (cenário da spec): a execução registrada com o texto
    # de antes da mudança das STRs prossegue, grava as saídas e registra o elo no relato.
    antigo = "texto da execução de antes da mudança das STRs"
    cfg.saida("registros").unlink(missing_ok=True)
    cod_def, texto_def, erro_def = _roda_analise(
        lambda: derivar(variante("derivada_defasada", com_texto(b.geral, valor=antigo))))
    g.testa("corpus sobre executada defasada: deriva com a execução disponível, grava as "
            "saídas e registra a base e a execução com o motivo",
            cod_def == Saida.OK and cfg.saida("registros").exists()
            and f"execução {sigla}: {b.geral}" in texto_def
            and "texto diferente do vigente" in texto_def,
            f"{cod_def.name} {texto_def[-200:]}")
    original = RG.RELATA_DEFASAGENS
    RG.RELATA_DEFASAGENS = False
    try:
        cod_sem, texto_sem, _ = _roda_analise(
            lambda: derivar(variante("derivada_defasada_sem_relato",
                                     com_texto(b.geral, valor=antigo))))
    finally:
        RG.RELATA_DEFASAGENS = original
    g.testa("corpus sobre executada defasada: sem o relato da Leitura, o caso falharia (a "
            "derivação continua e grava)",
            cod_sem == Saida.OK and "texto diferente do vigente" not in texto_sem,
            f"{cod_sem.name} {texto_sem[-160:]}")


def fidelidade_entre_bases(ctx, g):
    """O mesmo registro (título e DOI), na geral e na execução direta de uma complementar nas
    duas bases: o conjunto derivado de cada base o conta (1 registro) e a divergência é 0 nas
    duas. Medir as duas dispensa supor a ordem de leitura do corpus; sem par de bases que
    componha, o caso não se executa."""
    from ..busca import fidelidade as F                           # noqa: PLC0415

    # Nenhuma base real declara piloto de fidelidade: o estatuto entra na cópia em memória,
    # que regenera o procedimento, como no caso do corpus.
    ctx, pilotos = com_piloto_de_fidelidade(ctx, ctx.protocolo())
    b = Busca(ctx)
    comps = sorted(set(pilotos.values()))
    if not comps:
        g.nao_executa("fidelidade entre bases: o protocolo não declara complementar com "
                      "procedimento legível")
        return
    conf = comps[0]
    vocabulario = {}
    for base in b.d["bases"]:
        sigla = base["sigla"]
        if pilotos.get(sigla) != conf:
            continue
        try:
            vocabulario[sigla] = carrega_facetas(b, [sigla])[sigla]
        except ErroRSL:
            continue
    par = None
    siglas = list(vocabulario)
    for i, a in enumerate(siglas):
        for c in siglas[i + 1:]:
            ta = _titulo_que_satisfaz(b, a, conf, vocabulario[a])
            tc = _titulo_que_satisfaz(b, c, conf, vocabulario[c])
            if ta is None or tc is None:
                continue
            titulo = f"{ta} {tc}"
            ok = True
            for alvo in (a, c):
                reg = {"titulo": titulo, "resumo": "", "palavras_chave": "", "base": alvo}
                if not satisfaz_em(b.grupos, conf,
                                   facetas_atingidas(reg, {alvo: vocabulario[alvo]})):
                    ok = False
                    break
            if ok:
                par = (a, c, titulo)
                break
        if par:
            break
    if par is None:
        g.nao_executa(f"fidelidade entre bases: nenhum par de bases com título que "
                      f"satisfaça {conf} pelo vocabulário das duas")
        return
    a, c, titulo = par
    comum = (titulo, b.ano_min, "10.0000/autoteste.comum.1")
    with tempfile.TemporaryDirectory() as tmp:
        pasta = pathlib.Path(tmp)
        (pasta / "comum.ris").write_text(_ris([comum]), encoding="utf-8")
        registro = {"bases": {}}
        for sigla in (a, c):
            bd = b.bd_de[sigla]
            registro["bases"][bd] = {"base": sigla, "execucoes": [
                {"id": ident(I_EX, 1), "expressao": b.geral,
                 "arquivo": str(pasta / "comum.ris"), "registros_lidos": 1,
                 "status": "valida"},
                {"id": ident(I_EX, 2), "expressao": conf,
                 "arquivo": str(pasta / "comum.ris"), "registros_lidos": 1,
                 "status": "valida"},
            ]}
        cfg = _em_cache(ctx, registro, pasta)
        bx = Busca(com_registro(ctx.com_config(cfg), registro))
        for sigla in (a, c):
            m = F.mede_divergencia(bx, sigla, conf, saida=lambda *_a, **_k: None)
            g.testa(f"registro comum a {a} e {c} na geral e na execução direta de {conf}: "
                    f"fidelidade de {sigla} com derivado 1 e divergência 0",
                    len(m["derivado"]) == 1 and m["divergencia"] == 0,
                    f"derivado {len(m['derivado'])}, divergência {m['divergencia']:.1%}")


def acoes_da_derivacao(ctx, g):
    """Cada ação grava só o seu arquivo, com o conteúdo do cálculo único; e a condição do
    caso falha quando a ação grava o arquivo de outra."""
    b, sigla, motivos = _base_que_compoe(ctx)
    if sigla is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(motivos))
        return
    bd = b.bd_de[sigla]
    executados = [(f"Registro sintetico {k} da executada no autoteste", b.ano_min,
                   f"10.0000/autoteste.executada.{k}") for k in (1, 2)]
    nomes = ("registros", "contagens", "ordem_filtragem")
    acoes = (("expressoes derivar", {"contagens"}),
             ("registros derivar", {"registros"}),
             ("filtragem derivar", {"ordem_filtragem"}))
    with tempfile.TemporaryDirectory() as tmp:
        pasta = pathlib.Path(tmp)
        (pasta / "executada.ris").write_text(_ris(executados), encoding="utf-8")
        registro = {"bases": {bd: {"base": sigla, "execucoes": [
            {"id": ident(I_EX, 1), "expressao": b.geral, "arquivo": str(pasta / "executada.ris"),
             "registros_lidos": len(executados), "status": "valida"}]}}}
        cfg = _em_cache(ctx, registro, pasta)
        cr = com_registro(ctx.com_config(cfg), registro)
        # O cálculo único, sem `saidas`, é a referência do conteúdo de cada ação.
        with contextlib.redirect_stdout(io.StringIO()):
            derivar(Busca(cr))
        esperado = {k: cfg.saida(k).read_bytes() for k in nomes}

        def so_o_seu(gravados, pedidas):
            return gravados == set(pedidas)

        for nome, pedidas in acoes:
            for k in nomes:
                cfg.saida(k).unlink(missing_ok=True)
            with contextlib.redirect_stdout(io.StringIO()):
                derivar(Busca(cr), pedidas)
            gravados = {k for k in nomes if cfg.saida(k).exists()}
            g.testa(f"`{nome}` grava só {', '.join(sorted(pedidas))}.csv, com o conteúdo "
                    f"do cálculo único",
                    so_o_seu(gravados, pedidas)
                    and all(cfg.saida(k).read_bytes() == esperado[k] for k in pedidas),
                    f"gravou {sorted(gravados)}")
        # A mesma condição reprova a ação que grava as três: um `expressoes derivar` que também
        # gravasse registros ou ordem de triagem não passaria no caso acima.
        for k in nomes:
            cfg.saida(k).unlink(missing_ok=True)
        with contextlib.redirect_stdout(io.StringIO()):
            derivar(Busca(cr), nomes)
        gravados = {k for k in nomes if cfg.saida(k).exists()}
        g.testa("a condição do caso falha quando uma ação grava o arquivo de outra",
                len(gravados) == 3 and not so_o_seu(gravados, {"contagens"}),
                str(sorted(gravados)))


def recorte_local(ctx, g):
    """Recorte local com exportações sintéticas: uma base que declara o critério de intervalo
    com `destino = "local"` e a mesma base na fonte original, com filtro.

    O registro anterior à janela sai da derivação, da recuperação das sementes, da fidelidade (registrada e
    com ARQUIVO), da sensibilidade, da simulação e dos indicadores; o registro sem ano fica,
    marcado; a base com filtro não muda e a conferência do recorte segue como antes. Cada
    retirada se demonstra desligando `bases_recorte_local`, quando o registro volta ao uso.
    """
    from ..busca import fidelidade as F                          # noqa: PLC0415
    from ..busca import indicadores as I                         # noqa: PLC0415
    from ..busca import registro as R                            # noqa: PLC0415
    from ..busca import simulacao as SI                          # noqa: PLC0415

    b, sigla, motivos = _base_que_compoe(ctx)
    if sigla is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(motivos),
                      quantos=8)
        return
    dimensao = ctx.config.valor("conferencia.dimensao_recorte")
    ids_recorte = {x["id"] for x in b.d["criterios"] if x["dimensao"] == dimensao}
    try:
        dado = fonte_de(ctx, b.d, sigla)
        k = next(k for k, c in enumerate(dado["criterios"])
                 if c["ids"] and set(c["ids"]) <= ids_recorte)
    except (ErroRSL, LookupError, StopIteration) as e:
        g.nao_executa(f"{sigla}: fonte sem critério de intervalo temporal legível — "
                      f"{str(e)[:80]}", quantos=8)
        return
    # A base de recorte local: a fonte original com o critério de intervalo em `local`.
    dado["criterios"][k]["destino"] = A.DESTINO_LOCAL
    dado["criterios"][k].pop("clausula", None)
    ctx_local = com_fonte(ctx, sigla, dado)

    if not b.complementares:
        g.nao_executa("o protocolo não declara complementar", quantos=8)
        return
    conf = b.complementares[0]
    ano = b.ano_min
    in1 = ("Registro sintetico dentro da janela 1 do autoteste", str(ano),
           "10.0000/autoteste.recorte.in1")
    in2 = ("Registro sintetico dentro da janela 2 do autoteste", str(ano + 1),
           "10.0000/autoteste.recorte.in2")
    perdido = ("Registro sintetico perdido dentro da janela do autoteste", str(ano + 2),
               "10.0000/autoteste.recorte.perdido")
    velho_exec = ("Registro sintetico anterior a janela na geral", str(ano - 1),
                  "10.0000/autoteste.recorte.velhoexec")
    sem_ano = ("Registro sintetico sem ano do autoteste", "",
               "10.0000/autoteste.recorte.semano")
    executada = [in1, in2, velho_exec, sem_ano, perdido]
    conferencia = [in1, velho_exec, sem_ano]

    def chave(reg):
        return chave_dedup({"doi": reg[2], "titulo": reg[0]})

    velho_exec_k, sem_ano_k = chave(velho_exec), chave(sem_ano)
    with tempfile.TemporaryDirectory() as tmp:
        pasta = pathlib.Path(tmp)
        (pasta / "executada.ris").write_text(_ris(executada), encoding="utf-8")
        (pasta / "conferencia.ris").write_text(_ris(conferencia), encoding="utf-8")
        bd = b.bd_de[sigla]
        registro = {"bases": {bd: {"base": sigla, "execucoes": [
            {"id": ident(I_EX, 1), "expressao": b.geral,
             "arquivo": str(pasta / "executada.ris"), "registros_lidos": len(executada),
             "status": "valida"},
            {"id": ident(I_EX, 2), "expressao": conf, "arquivo": str(pasta / "conferencia.ris"),
             "registros_lidos": len(conferencia), "status": "valida"}]}}}
        cfg = _em_cache(ctx, registro, pasta)

        def busca(onde):
            return Busca(com_registro(onde.com_config(cfg), registro))

        bx = busca(ctx_local)
        desligada = busca(ctx_local)
        desligada._bases_recorte_local = frozenset()
        filtrada = busca(ctx)

        def quieto(*_a, **_k):
            pass

        def derivacao(caixa):
            cod, texto, erro = _roda_analise(lambda: derivar(caixa), verbose=True)
            linhas = _linhas_csv(cfg.saida("registros"))
            return cod, texto, erro, linhas

        cod_l, texto_l, erro_l, linhas_l = derivacao(bx)
        _, texto_d, _, linhas_d = derivacao(desligada)
        _, texto_f, _, _ = derivacao(filtrada)
        titulos_l = {normaliza(x["titulo"]) for x in linhas_l}
        titulos_d = {normaliza(x["titulo"]) for x in linhas_d}
        linha_sem_ano = next((x for x in linhas_l
                              if normaliza(x["titulo"]) == normaliza(sem_ano[0])), {})

        g.testa("derivação: registro anterior ao intervalo retirado e relatado",
                cod_l == Saida.OK and "retirados pelo recorte local" in texto_l
                and f"{sigla}: {len(executada)} lidos, 1 retirados pelo recorte local, "
                    f"{len(executada) - 1} seguem" in texto_l
                and normaliza(velho_exec[0]) not in titulos_l,
                f"{cod_l.name} {erro_l[:100]} — {texto_l[-200:]}")
        g.testa("derivação: conferência do recorte continua zero na base local",
                "fora ........... 0" in texto_l, texto_l[-200:])
        g.testa("derivação: registro sem ano mantido e marcado como `ano ausente`",
                normaliza(sem_ano[0]) in titulos_l
                and linha_sem_ano.get("recorte") == "ano ausente", str(linha_sem_ano))
        g.testa("com o recorte local desligado, o registro antigo sai pela conferência do "
                "recorte, que pede investigação",
                "retirados pelo recorte local" not in texto_d
                and "fora ........... 1" in texto_d and "Investigar" in texto_d
                and normaliza(velho_exec[0]) not in titulos_d,
                texto_d[-250:])
        g.testa("base com filtro: leitura intocada e conferência do recorte como antes",
                sigla not in filtrada.bases_recorte_local
                and "retirados pelo recorte local" not in texto_f
                and "fora ........... 1" in texto_f and "Investigar" in texto_f,
                texto_f[-250:])

        def unicos(caixa):
            with contextlib.redirect_stdout(io.StringIO()):
                return {chave_dedup(r) for r in registros_unicos(caixa)}

        ader_l, ader_d = unicos(bx), unicos(desligada)
        g.testa("recuperação das sementes: registro anterior ao intervalo fora do corpus; sem o recorte, "
                "ele conta",
                velho_exec_k not in ader_l and sem_ano_k in ader_l
                and velho_exec_k in ader_d, f"{len(ader_l)} com, {len(ader_d)} sem")

        def direto(caixa, caminho=None):
            return F.mede_divergencia(caixa, sigla, conf, caminho=caminho, saida=quieto)

        arq = str(pasta / "conferencia.ris")
        reg_l = direto(bx)["direto"]
        arq_l = direto(bx, arq)["direto"]
        reg_d = direto(desligada)["direto"]
        arq_d = direto(desligada, arq)["direto"]
        g.testa("fidelidade registrada: registro anterior ao intervalo fora da execução "
                "direta; sem o recorte, ele entra",
                velho_exec_k not in reg_l and sem_ano_k in reg_l
                and velho_exec_k in reg_d, f"{len(reg_l)} com, {len(reg_d)} sem")
        g.testa("fidelidade com ARQUIVO: arquivo também passa pelo recorte local; sem o "
                "recorte, o registro antigo entra",
                velho_exec_k not in arq_l and sem_ano_k in arq_l
                and velho_exec_k in arq_d, f"{len(arq_l)} com, {len(arq_d)} sem")

        geral_l, perda_l = SI.leitura_da_perda(bx, sigla)
        geral_d, perda_d = SI.leitura_da_perda(desligada, sigla)
        g.testa("perda da restrição e simulação: registro anterior ao intervalo fora da geral e "
                "da perda; sem o recorte, ele entra",
                velho_exec_k not in perda_l and sem_ano_k in perda_l
                and len(perda_l) == 4
                and velho_exec_k in perda_d and len(perda_d) == 5,
                f"perda {len(perda_l)} com, {len(perda_d)} sem")

        def indicador(caixa):
            return next(x for x in I.calcula(caixa, sigla, apenas=["sensibilidade"])
                        if x["indicador"] == "sensibilidade")

        ind_l, ind_d = indicador(bx), indicador(desligada)
        g.testa("indicadores: a geral lida pelo indicador não traz o registro anterior ao "
                "intervalo; sem o recorte, traz",
                (ind_l["numerador"], ind_l["denominador"]) == (4, 4)
                and (ind_d["numerador"], ind_d["denominador"]) == (5, 5),
                f"{ind_l['numerador']}/{ind_l['denominador']} com, "
                f"{ind_d['numerador']}/{ind_d['denominador']} sem")

        g.testa("`recorta_local` na base com filtro devolve os registros como vieram",
                R.recorta_local(filtrada, sigla, [{"titulo": velho_exec[0],
                                                   "ano": velho_exec[1],
                                                   "doi": velho_exec[2]}])[1] == [])


# ------------------------------------------------------------- anatomia da perda
def _ris_anat(linhas):
    """RIS de ensaio com idioma e tipo, que a causa `filtro` relata."""
    return "".join(
        f"TY  - {tipo}\nTI  - {titulo}\nPY  - {ano}\nLA  - {idioma}\nDO  - {doi}\nER  - \n\n"
        for titulo, ano, doi, idioma, tipo in linhas)


def _roda_anatomia(funcao):
    """(código, saída, mensagem) de uma chamada do diagnóstico, com a saída recolhida."""
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            r = funcao()
        return Saida(r), out.getvalue(), ""
    except ErroRSL as e:
        return Saida(e.codigo), out.getvalue(), str(e)


def _base_com_proximidade(ctx, b):
    """(sigla, dado da fonte) da primeira base com proximidade e geral de consulta única,
    legível."""
    for base in b.d["bases"]:
        sigla = base["sigla"]
        try:
            dado = fonte_de(ctx, b.d, sigla)
            if not isinstance(dado.get("composicao", {}).get("proximidade"), dict):
                continue
            comp = da_base(ctx, b.d, sigla).composicao
        except ErroRSL:
            continue
        if len(comp.expressoes[b.geral]["consultas"]) == 1:
            return sigla, dado
    return None


def anatomia(ctx, g):
    """Anatomia da perda com fonte de ensaio e exportações sintéticas: uma semente por
    causa, a recusa por exportação que não confere, nível faltando, incoerência entre
    níveis, DOI estranho e base sem `[composicao] doi`.

    A causa de cada semente é o PRIMEIRO nível em que o DOI some; usar o último faria as
    sementes ausentes desde o nível 1 saírem com a causa do último nível, e os casos de causa
    abaixo reprovariam. A conferência de subconjunto é provada pelo caso do DOI que
    reaparece: desligada, ele deixaria de reprovar.
    """
    # O cenário sem exclusão é construído, e não suposto do projeto: o termo que o
    # pesquisador exclui não altera o que o caso prova.
    from .dado_protocolo import sem_exclusao                      # noqa: PLC0415
    ctx = sem_exclusao(ctx)
    b = Busca(ctx)
    achado = _base_com_proximidade(ctx, b)
    if achado is None:
        g.nao_executa("nenhuma base com proximidade e geral de consulta única")
        return
    sigla, dado0 = achado
    dado = copy.deepcopy(dado0)
    dado.setdefault("composicao", {})[A.C_DOI_MODELO.chave] = f"DOI({MARCADOR_DOI})"

    # Dois títulos próprios: o da semente F difere do registro da geral, para que a
    # recuperação das sementes não a conte como recuperada e o último nível revele a
    # divergência de casamento.
    titulo_exec = "Registro sintetico da geral no autoteste da anatomia"
    definicao = {
        "SX1": ("10.0000/at.a", 2019, "eng", "JOUR"),   # não indexada
        "SX2": ("10.0000/at.b", 2020, "eng", "JOUR"),   # filtro
        "SX3": ("10.0000/at.c", 2021, "eng", "JOUR"),   # âncoras
        "SX4": ("10.0000/at.d", 2022, "eng", "JOUR"),   # proximidade
        "SX6": ("10.0000/at.f", 2024, "eng", "JOUR"),   # presente na geral
    }
    def_sx5 = ("10.0000/at.e", 2023, "eng", "JOUR")                # exclusão (só no caso da STRX)
    sementes = [{"id": k, "titulo": f"Semente sintetica {k} do autoteste da anatomia",
                 "doi": v[0], "bases": [sigla], "ano": v[1]} for k, v in definicao.items()]
    esperado = {"SX1": "não indexada", "SX2": "filtro", "SX3": "âncoras",
                "SX4": "proximidade", "SX6": "presente na geral"}

    def registros(ids, titulo_de=None):
        titulo_de = titulo_de or {}
        return _ris_anat([(titulo_de.get(k, f"Semente sintetica {k} do autoteste da anatomia"),
                           definicao[k][1], definicao[k][0], definicao[k][2],
                           definicao[k][3]) for k in ids])

    with tempfile.TemporaryDirectory() as tmp:
        pasta = pathlib.Path(tmp)
        l1, l2, l3 = pasta / "n1.ris", pasta / "n2.ris", pasta / "n3.ris"
        l1.write_text(registros(["SX2", "SX3", "SX4", "SX6"]), encoding="utf-8")
        l2.write_text(registros(["SX3", "SX4", "SX6"]), encoding="utf-8")
        l3.write_text(registros(["SX4", "SX6"]), encoding="utf-8")
        (pasta / "executada.ris").write_text(
            _ris_anat([(titulo_exec, 2024, "10.0000/at.f", "eng", "JOUR")]), encoding="utf-8")
        # A execução registrada só se lê com o texto vigente da expressão: o registro
        # sintético traz o texto composto agora, como `execucoes importar` o gravaria.
        _, _, niveis0 = monta_niveis(Busca(com_fonte(ctx, sigla, dado)), sigla,
                                     sementes)
        vigente = {n["expressao"]: n["texto_expressao"] for n in niveis0 if n["expressao"]}
        registro = {"bases": {b.bd_de[sigla]: {"base": sigla, "execucoes": [
            {"id": ident(I_EX, 1), "expressao": b.geral, "arquivo": str(pasta / "executada.ris"),
             "registros_lidos": 1, "status": "valida", "data_hora": "2026-11-25T10:00",
             "texto": vigente[b.geral]}]}}}
        # Outra base recupera SX7, esperada também nesta: a seleção é da geral desta
        # base, e SX7 tem de ser diagnosticada aqui mesmo recuperada lá.
        titulo_sx7 = "Semente sintetica SX7 recuperada so na outra base"
        outra = next((x["sigla"] for x in b.d["bases"] if x["sigla"] != sigla), None)
        if outra is not None:
            (pasta / "outra.ris").write_text(
                _ris_anat([(titulo_sx7, 2021, "10.0000/at.g", "eng", "JOUR")]),
                encoding="utf-8")
            registro["bases"][b.bd_de[outra]] = {"base": outra, "execucoes": [
                {"id": ident(I_EX, 1), "expressao": b.geral, "arquivo": str(pasta / "outra.ris"),
                 "registros_lidos": 1, "status": "valida",
                 "data_hora": "2026-11-25T10:00"}]}
        cfg = _em_cache(ctx, registro, pasta)
        cx = com_registro(com_fonte(ctx, sigla, dado).com_config(cfg), registro)
        bx = Busca(cx)

        fonte, comp, niveis = monta_niveis(bx, sigla, sementes)
        g.testa(f"níveis da base com proximidade: 1, 2, 3, 4, com a geral no último [{sigla}]",
                [n["nivel"] for n in niveis] == [1, 2, 3, 4]
                and [n["expressao"] for n in niveis[:3]] == [None, None, None]
                and niveis[3]["expressao"] == b.geral
                and niveis[3]["texto_expressao"] == comp.texto_da_expressao(b.geral),
                [(n["nivel"], n["expressao"]) for n in niveis])

        sem_prox = copy.deepcopy(dado)
        sem_prox["composicao"]["proximidade"] = "nenhum"
        # Sem proximidade, as transformações dela não se declaram (a leitura as recusa).
        for s_ in sem_prox.get("sondagens", []):
            for c_ in s_["consultas"]:
                c_.pop("sem_proximidade", None)
                c_.pop("distancia", None)
        cx_np = com_registro(com_fonte(ctx, sigla, sem_prox).com_config(cfg), registro)
        _, _, niveis_np = monta_niveis(Busca(cx_np), sigla, sementes)
        g.testa("base sem proximidade funde os níveis 3 e 4 num só, que é a geral",
                [n["nivel"] for n in niveis_np] == [1, 2, 3]
                and niveis_np[2]["expressao"] == b.geral,
                [(n["nivel"], n["expressao"]) for n in niveis_np])

        particionada = None
        for base in b.d["bases"]:
            try:
                dado_p = fonte_de(ctx, b.d, base["sigla"])
            except LookupError:
                continue
            if dado_p["execucao"]["forma"] == "particionada":
                particionada = (base["sigla"], dado_p)
                break
        if particionada is None:
            g.nao_executa("nenhuma base particionada para a recusa", quantos=1)
        else:
            sigla_p, dado_p = particionada
            dado_p = copy.deepcopy(dado_p)
            dado_p.setdefault("composicao", {})[A.C_DOI_MODELO.chave] = f"DOI({MARCADOR_DOI})"
            cx_p = com_registro(com_fonte(ctx, sigla_p, dado_p).com_config(cfg), registro)
            cod, texto_p, acoes_p = acoes_de(
                lambda: (monta_niveis(Busca(cx_p), sigla_p, sementes), Saida.OK)[1])
            g.testa(f"base particionada reprova com REPROVADO [{sigla_p}] e indica a "
                    f"estratégia da base",
                    cod == Saida.REPROVADO and "consulta" in texto_p
                    and len(acoes_p) == 1
                    and f"corrigir a estratégia da base {sigla_p}" in acoes_p[0]
                    and f"buscas gerar --base {sigla_p} --gravar" in acoes_p[0],
                    f"{cod.name} {texto_p[:100]} {acoes_p!r}")

        def resultado(retornos=None, exportacoes=None, data_hora="2026-11-25T10:00"):
            return _roda_anatomia(lambda: diagnosticar(
                bx, sigla, retornos or [], exportacoes or [], data_hora, sementes=sementes))

        cod, texto, erro = resultado(
            retornos=[(1, 4), (2, 3), (3, 2)],
            exportacoes=[(1, l1), (2, l2), (3, l3)])
        g.testa(f"diagnóstico aceito com os três níveis submetidos e o da geral lido [{sigla}]",
                cod == Saida.OK and not erro, f"{cod.name} {erro[:120]}")
        g.testa("o resumo por causa conta também a semente presente na geral",
                "presente na geral: 1" in texto, texto[-200:])
        g.testa("submissão no dia das execuções lidas não avisa de datas diferentes",
                "AVISO: execuções lidas" not in texto
                and "a conferir" not in texto, texto[-200:])
        rel = cfg.saida("anatomia", base=sigla)
        cons = cfg.saida("anatomia_consultas", base=sigla)
        linhas = {x["semente"]: x for x in _linhas_csv(rel)} if rel.exists() else {}
        causas = {k: x["causa"] for k, x in linhas.items()}
        g.testa("uma causa por semente, pelo primeiro nível vazio",
                causas == esperado, str(causas))
        g.testa("o filtro relata ano, idioma e tipo documental lidos do nível 1",
                "ano: 2020" in linhas.get("SX2", {}).get("observacao", "")
                and "idioma: eng" in linhas["SX2"]["observacao"]
                and "tipo: JOUR" in linhas["SX2"]["observacao"],
                linhas.get("SX2", {}).get("observacao", ""))
        g.testa("a semente presente na geral aponta a divergência do casamento por título",
                "casamento por título" in linhas.get("SX6", {}).get("observacao", ""),
                linhas.get("SX6", {}).get("observacao", ""))
        consultas = _linhas_csv(cons) if cons.exists() else []
        g.testa("anatomia_consultas: uma linha por nível, com a origem submetida ou lida",
                [x["nivel"] for x in consultas] == ["1", "2", "3", "4"]
                and consultas[3]["origem"].startswith("execução")
                and consultas[0]["origem"] == "submetido", str(consultas[-1:]))

        # Texto registrado diferente do vigente, ou ausente: o nível é lido com o que há e a
        # defasagem vai ao relato, com o motivo (D4). Sem o relato, o motivo some e o caso
        # falharia; a leitura continua.
        from ..busca import registro as RG                      # noqa: PLC0415
        def roteiro_mud(muta):
            reg_mud = copy.deepcopy(registro)
            muta(reg_mud["bases"][b.bd_de[sigla]]["execucoes"][0])
            bx_m = Busca(com_registro(com_fonte(ctx, sigla, dado).com_config(cfg), reg_mud))
            return _roda_anatomia(lambda: diagnosticar(bx_m, sigla, [], [], "",
                                                       sementes=sementes))

        def texto_mudado(e):
            e["texto"] = e["texto"] + " OR zzz"
        cod, texto_m, erro = roteiro_mud(texto_mudado)
        cod_s, texto_s0, _ = roteiro_mud(lambda e: e.pop("texto"))
        g.testa("execução com texto diferente do vigente ou sem texto é lida e a defasagem "
                "vai ao relato, com o motivo",
                cod == Saida.OK and "texto diferente do vigente" in texto_m
                and cod_s == Saida.OK and "sem texto registrado" in texto_s0
                and "lido de" in texto_m and "lido de" in texto_s0,
                f"{cod.name} {texto_m[-200:]}")
        original = RG.RELATA_DEFASAGENS
        RG.RELATA_DEFASAGENS = False
        try:
            _, texto_sem, _ = roteiro_mud(texto_mudado)
        finally:
            RG.RELATA_DEFASAGENS = original
        g.testa("com o relato desligado, o motivo some e o caso falharia (a leitura continua)",
                "lido de" in texto_sem and "texto diferente do vigente" not in texto_sem,
                texto_sem[-120:])

        cod, texto_d, erro = resultado(retornos=[(1, 4), (2, 3), (3, 2)],
                                       exportacoes=[(1, l1), (2, l2), (3, l3)],
                                       data_hora="2026-11-27T10:00")
        obs_sx4 = {x["semente"]: x for x in _linhas_csv(rel)}.get("SX4", {}).get(
            "observacao", "") if rel.exists() else ""
        g.testa("submissão em outro dia avisa, e a causa proximidade sai a conferir",
                cod == Saida.OK and "AVISO: execuções lidas de 2026-11-25" in texto_d
                and "a conferir" in obs_sx4, f"{cod.name} {obs_sx4[:120]} {erro[:80]}")

        cod, _, erro = resultado(retornos=[(1, 5), (2, 3), (3, 2)],
                                 exportacoes=[(1, l1), (2, l2), (3, l3)])
        g.testa("exportação que não confere reprova com DADOS", cod == Saida.DADOS
                and "nível 1" in erro and "retorno 5" in erro, f"{cod.name} {erro[:100]}")
        cod, _, erro = resultado(retornos=[(1, 4), (3, 2)],
                                 exportacoes=[(1, l1), (3, l3)])
        g.testa("nível submetido sem resultado reprova com DADOS", cod == Saida.DADOS
                and "nível 2" in erro, f"{cod.name} {erro[:100]}")
        cod, _, erro = resultado(retornos=[(1, 4), (2, 3), (3, 0)],
                                 exportacoes=[(1, l1), (2, l2), (3, l3)])
        g.testa("exportação sobrando em nível de retorno 0 reprova com DADOS",
                cod == Saida.DADOS and "nível 3" in erro and "retorno 0" in erro,
                f"{cod.name} {erro[:100]}")
        cod, _, erro = resultado(retornos=[(1, 4), (2, 3), (3, 2), (4, 2)],
                                 exportacoes=[(1, l1), (2, l2), (3, l3)])
        g.testa("retorno sobrando em nível lido de execução reprova com DADOS",
                cod == Saida.DADOS and "nível 4" in erro, f"{cod.name} {erro[:100]}")
        cod, _, erro = resultado(retornos=[(1, 4), (2, 3), (3, 2)],
                                 exportacoes=[(1, l1), (2, l2), (3, l3)], data_hora="")
        g.testa("resultado sem --data-hora reprova com DADOS",
                cod == Saida.DADOS and "--data-hora" in erro, f"{cod.name} {erro[:100]}")

        sem_c = pasta / "sem_c.ris"
        sem_c.write_text(registros(["SX4", "SX6"]), encoding="utf-8")
        com_c = pasta / "com_c.ris"
        com_c.write_text(registros(["SX3", "SX4", "SX6"]), encoding="utf-8")
        cod, texto_c, acoes_c = acoes_de(
            lambda: diagnosticar(bx, sigla, [(1, 4), (2, 2), (3, 3)],
                                 [(1, l1), (2, sem_c), (3, com_c)], "2026-11-25T10:00",
                                 sementes=sementes))
        g.testa("DOI que reaparece num nível posterior reprova com REPROVADO e indica a "
                "conferência da submissão",
                cod == Saida.REPROVADO and "nível 3" in texto_c
                and "10.0000/at.c" in texto_c and len(acoes_c) == 1
                and f"conferir a consulta submetida no nível 3 de {sigla}" in acoes_c[0]
                and f"indicadores diagnosticar --recuperacao --base {sigla}" in acoes_c[0]
                and "execução do pesquisador" in acoes_c[0],
                f"{cod.name} {texto_c[:100]} {acoes_c!r}")

        estranho = pasta / "estranho.ris"
        estranho.write_text(_ris_anat([("Estranho", 2020, "10.9999/at.x", "eng", "JOUR")])
                            + registros(["SX2", "SX3", "SX4"]), encoding="utf-8")
        cod, texto_x, acoes_x = acoes_de(
            lambda: diagnosticar(bx, sigla, [(1, 4), (2, 3), (3, 2)],
                                 [(1, estranho), (2, l2), (3, l3)], "2026-11-25T10:00",
                                 sementes=sementes))
        g.testa("DOI fora das sementes reprova com REPROVADO e indica a conferência da "
                "submissão",
                cod == Saida.REPROVADO and "nível 1" in texto_x
                and "10.9999/at.x" in texto_x and len(acoes_x) == 1
                and f"conferir a consulta submetida no nível 1 de {sigla}" in acoes_x[0]
                and f"indicadores diagnosticar --recuperacao --base {sigla}" in acoes_x[0]
                and "execução do pesquisador" in acoes_x[0],
                f"{cod.name} {texto_x[:100]} {acoes_x!r}")

        sem_doi = copy.deepcopy(dado0)
        sem_doi.get("composicao", {}).pop("doi", None)
        # A consulta de sondagem com `sementes` resolveria o grupo antes do diagnóstico e
        # reprovaria por outro motivo; o caso mede a recusa do diagnóstico sem o modelo. A
        # marca sai da consulta, e não a sondagem do roteiro: retirar a sondagem abriria um
        # buraco na sequência de ids de sondagem sempre que ela não fosse a última.
        # A consulta que era só as sementes passa a ser a geral.
        for s in sem_doi.get("sondagens", []):
            for c in s["consultas"]:
                if c.pop("sementes", None) and not (c.get("texto") or c.get("expressao")):
                    c["expressao"] = b.geral
        cx2 = com_registro(com_fonte(ctx, sigla, sem_doi).com_config(cfg), registro)
        cod, texto_nd, acoes_nd = acoes_de(lambda: diagnosticar(
            Busca(cx2), sigla, sementes=sementes))
        g.testa("base sem [composicao] doi reprova com REPROVADO, nomeando base e campo, "
                "e indica a correção da fonte da base",
                cod == Saida.REPROVADO and sigla in texto_nd and "doi" in texto_nd
                and "composicao" in texto_nd and len(acoes_nd) == 1
                and "corrigir a fonte da base" in acoes_nd[0]
                and f"buscas gerar --base {sigla} --gravar" in acoes_nd[0],
                f"{cod.name} {texto_nd[:600]} {acoes_nd!r}")

        sem = copy.deepcopy(sementes)
        sem[0].pop("doi")
        with contextlib.redirect_stdout(io.StringIO()):
            sel = selecao(bx, sigla, sem)
        g.testa("semente sem DOI listada à parte e fora das consultas",
                [x["id"] for x in sel["sem_doi"]] == ["SX1"]
                and all(x["id"] != "SX1" for x in sel["diagnosticaveis"]),
                f"{[x['id'] for x in sel['sem_doi']]}")

        if outra is None:
            g.nao_executa("uma base só: sem outra base para a seleção por base", quantos=1)
        else:
            sx7 = {"id": "SX7", "titulo": titulo_sx7, "doi": "10.0000/at.g",
                   "bases": [sigla, outra], "ano": 2021}
            with contextlib.redirect_stdout(io.StringIO()):
                sel = selecao(bx, sigla, sementes + [sx7])
            g.testa(f"semente recuperada só em outra base ({outra}) é diagnosticada nesta",
                    any(x["id"] == "SX7" for x in sel["diagnosticaveis"]),
                    f"recuperadas: {sel['recuperadas']}")

        recuperada = {"id": "SX9", "titulo": titulo_exec, "doi": "10.0000/at.f",
                      "bases": [sigla], "ano": 2024}
        if rel.exists():
            rel.unlink()
        cod, texto, erro = _roda_anatomia(lambda: diagnosticar(
            bx, sigla, sementes=[recuperada]))
        g.testa("nada a diagnosticar informa e sai OK, sem gravar",
                cod == Saida.OK and "Nenhuma perda" in texto and not rel.exists(),
                f"{cod.name} {erro[:100]}")

        # STRX: os níveis 3 e 4 ficam sem o grupo de exclusão; o X traz a geral com a
        # exclusão e é lido da execução registrada. Sem STRX, os níveis são os de antes. A
        # semente que some no X sai como `exclusão`, e a presente na geral, como `presente
        # na executada`.
        cx_x, _ = contexto_com_exclusao_e_negacao(ctx)
        px = pasta / "strx"
        px.mkdir(parents=True, exist_ok=True)
        achado_x = _base_com_proximidade(cx_x, Busca(cx_x))
        if achado_x is None:
            g.nao_executa("STRX: nenhuma base com proximidade na fonte com negação",
                          quantos=5)
        else:
            sigla_x, dado00 = achado_x
            dado_x = copy.deepcopy(dado00)
            dado_x.setdefault("composicao", {})[A.C_DOI_MODELO.chave] = (
                f"DOI({MARCADOR_DOI})")
            defs_x = {"SX5": def_sx5, "SX6": definicao["SX6"]}
            sementes_x = [{"id": "SX5", "titulo": "Semente sintetica SX5 do autoteste da anatomia",
                           "doi": def_sx5[0], "bases": [sigla], "ano": def_sx5[1]},
                          *[s for s in sementes if s["id"] == "SX6"]]
            titulo_seed_x = {s["id"]: s["titulo"] for s in sementes_x}

            def registros_x(ids):
                return _ris_anat([(titulo_seed_x[k], defs_x[k][1], defs_x[k][0],
                                   defs_x[k][2], defs_x[k][3]) for k in ids])

            lx1, lx2, lx3, lx4 = [px / f"n{k}.ris" for k in (1, 2, 3, 4)]
            for p_ in (lx1, lx2, lx3, lx4):
                p_.write_text(registros_x(["SX5", "SX6"]), encoding="utf-8")
            (px / "executada.ris").write_text(
                _ris_anat([(titulo_exec, 2024, "10.0000/at.f", "eng", "JOUR")]),
                encoding="utf-8")
            _, comp_x, niveis_x = monta_niveis(
                Busca(com_fonte(cx_x, sigla_x, dado_x)), sigla_x, sementes_x)
            g.testa("STRX: níveis 1, 2, 3, 4 e X; 3 e 4 sem exclusão, X com a geral",
                    [n["nivel"] for n in niveis_x] == [1, 2, 3, 4, "X"]
                    and "AND NOT" not in niveis_x[2]["texto"]
                    and "AND NOT" not in niveis_x[3]["texto"]
                    and niveis_x[3]["expressao"] is None
                    and niveis_x[4]["expressao"] == b.geral
                    and niveis_x[4]["texto_expressao"]
                    == comp_x.texto_da_expressao(b.geral)
                    and "AND NOT" in niveis_x[4]["texto"],
                    str([(n["nivel"], n["expressao"]) for n in niveis_x]))

            sem_prox_x = copy.deepcopy(dado_x)
            sem_prox_x["composicao"]["proximidade"] = "nenhum"
            for s_ in sem_prox_x.get("sondagens", []):
                for c_ in s_["consultas"]:
                    c_.pop("sem_proximidade", None)
                    c_.pop("distancia", None)
            _, comp_np, niveis_npx = monta_niveis(
                Busca(com_fonte(cx_x, sigla_x, sem_prox_x)), sigla_x, sementes_x)
            g.testa("STRX sem proximidade: níveis 1, 2, 3 sem exclusão e X",
                    [n["nivel"] for n in niveis_npx] == [1, 2, 3, "X"]
                    and "AND NOT" not in niveis_npx[2]["texto"]
                    and niveis_npx[2]["expressao"] is None
                    and niveis_npx[3]["expressao"] == b.geral
                    and niveis_npx[3]["texto_expressao"]
                    == comp_np.texto_da_expressao(b.geral)
                    and "AND NOT" in niveis_npx[3]["texto"],
                    str([(n["nivel"], n["expressao"]) for n in niveis_npx]))

            vigente_x = {n["expressao"]: n["texto_expressao"]
                         for n in niveis_x if n["expressao"]}
            registro_x = {"bases": {b.bd_de[sigla_x]: {"base": sigla_x, "execucoes": [
                {"id": ident(I_EX, 2), "expressao": b.geral,
                 "arquivo": str(px / "executada.ris"), "registros_lidos": 1,
                 "status": "valida", "data_hora": "2026-11-25T10:00",
                 "texto": vigente_x[b.geral]}]}}}
            cfg_x = _em_cache(cx_x, registro_x, px)
            bx_x = Busca(com_registro(com_fonte(cx_x, sigla_x, dado_x).com_config(cfg_x),
                                      registro_x))
            cod, texto, erro = _roda_anatomia(lambda: diagnosticar(
                bx_x, sigla_x, [(1, 2), (2, 2), (3, 2), (4, 2)],
                [(1, lx1), (2, lx2), (3, lx3), (4, lx4)],
                "2026-11-25T10:00", sementes=sementes_x))
            rel_x = cfg_x.saida("anatomia", base=sigla_x)
            cons_x = cfg_x.saida("anatomia_consultas", base=sigla_x)
            linhas_x = {x["semente"]: x for x in _linhas_csv(rel_x)} \
                if rel_x.exists() else {}
            g.testa("STRX: a semente que some no X sai como `exclusão` com a sugestão de "
                    "rever `[excluidos]`, e a da geral, presente nela",
                    cod == Saida.OK
                    and linhas_x.get("SX5", {}).get("causa") == "exclusão"
                    and linhas_x["SX5"]["observacao"]
                    == "sugere rever os termos de `[excluidos]`: a exclusão retira a "
                       "semente da consulta (o comando não os altera)"
                    and linhas_x.get("SX6", {}).get("causa") == "presente na geral"
                    and linhas_x["SX5"].get("nivel_X") == ""
                    and linhas_x["SX6"].get("nivel_X") == "sim",
                    f"{cod.name} {erro[:100]} {linhas_x}")
            consultas_x = _linhas_csv(cons_x) if cons_x.exists() else []
            g.testa("STRX: anatomia_consultas traz os níveis 1, 2, 3, 4 e X, com o X lido da "
                    "execução registrada",
                    [x["nivel"] for x in consultas_x] == ["1", "2", "3", "4", "X"]
                    and consultas_x[-1]["origem"].startswith("execução")
                    and consultas_x[-2]["origem"] == "submetido",
                    str(consultas_x[-2:]))



# ------------------------------------------------------- análise da sensibilidade
def _titulo_que_satisfaz(b, sigla, expressao, vocab):
    """Título com um termo de cada grupo da expressão, pelo vocabulário da base; None se algum
    grupo não tem termo sem truncamento."""
    partes = []
    for grupo in b.grupos[expressao]:
        termo = next((t for fid in grupo
                      for t in vocab.get(fid, {}).get("termos", []) if "*" not in t), None)
        if termo is None:
            return None
        partes.append(termo)
    return " ".join(partes)


def _ris_sim(linhas):
    """(título, ano, doi, palavras-chave, resumo) em RIS de ensaio."""
    return "".join(
        f"TY  - JOUR\nTI  - {titulo}\nAB  - {resumo}\nKW  - {kw}\nPY  - {ano}\n"
        f"DO  - {doi}\nER  - \n\n"
        for titulo, ano, doi, kw, resumo in linhas)


def _texto_vigente(ctx, sigla, expr):
    """Texto de uma consulta vigente da expressão na fonte, para o registro sintético sair
    com o texto vigente, e não defasado. A expressão particionada tem mais de uma consulta, e
    qualquer uma delas é vigente."""
    try:
        comp = da_base(ctx, ctx.protocolo(), sigla).composicao
        consultas = comp.expressoes[expr]["consultas"]
    except (AttributeError, KeyError, ErroRSL):
        return ""
    return consultas[0]["texto"] if consultas else ""


def _em_cache(ctx, registro, pasta):
    """Põe a exportação de cada execução sintética no cache do identificador, que é a única
    forma de o registro das execuções resolver uma exportação. `arquivo` é só o modo de o caso
    declarar de onde vem o RIS; sai do registro. Execução sem `texto` recebe o vigente da
    expressão, e sem `data_hora` uma data fixa, como `execucoes importar` gravaria uma e
    outra. Devolve a configuração com os caches em `pasta/tmp` (a cópia da coleção vai
    junto) e a pasta de `[execucao]` copiada para `pasta/execucao`."""
    dado = temporarios_em(copy.deepcopy(ctx.config.dado), pasta / "tmp")
    # Os casos que usam este cenário provam a leitura do instantâneo e das cópias já
    # registradas, não o modo cache: `usar_cache` é falso desde o cenário.
    dado["temporarios"]["usar_cache"] = False
    (pasta / "tmp").mkdir(parents=True, exist_ok=True)
    # A pasta de `[execucao]` é copiada: o caso escreve a análise de sensibilidade e o registro
    # dentro dela, e o arquivo do projeto não é tocado.
    copia_da_entidade(dado, "execucao", pasta / "execucao")
    origem_zotero = ctx.config.caminho("temporarios.zotero")
    if origem_zotero.exists():
        shutil.copy(origem_zotero, pasta / "tmp" / origem_zotero.name)
    cfg = Configuracao(dado, ctx.config.arquivo)
    # A análise de sensibilidade do projeto não entra no cenário: cada caso escreve a sua, e a
    # base sem amostra tem de aparecer como `não medido`.
    for x in ctx.protocolo()["bases"]:
        cfg.execucao("sensibilidade", base=x["sigla"]).unlink(missing_ok=True)
    for bd, base in registro["bases"].items():
        for e in base["execucoes"]:
            if "texto" not in e:
                e["texto"] = _texto_vigente(ctx, base["base"], e["expressao"])
            e.setdefault("data_hora", "2026-01-01T00:00:00-03:00")
            origem = pathlib.Path(e.pop("arquivo"))
            id_execucao = hashlib.sha256(f"{bd}/{e['id']}".encode()).hexdigest()[:12]
            e["identificador"] = id_execucao
            destino = (cfg.caminho("temporarios.execucoes") / base["base"]
                       / f"{id_execucao}.ris")
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(origem, destino)
    return cfg


def _zotero_de(b, cliente):
    """A busca `b` com o cliente do Zotero entregue às integrações do seu contexto."""
    b.ctx = b.ctx.com_integracoes(zotero=cliente)
    return b


def _roda_analise(funcao, verbose=False):
    out = io.StringIO()
    try:
        with em_verboso(verbose), contextlib.redirect_stdout(out):
            r = funcao()
        return Saida(r), out.getvalue(), ""
    except ErroRSL as e:
        return Saida(e.codigo), out.getvalue(), str(e)


def sensibilidade_analise(ctx, g):
    """Análise da sensibilidade com a exportação sintética da geral e amostra classificada em
    TOML: a perda é o que a geral tem fora de toda complementar; o casamento da amostra, a exclusão do candidato já no vocabulário, a contagem da
    simulação só sobre a perda, a recusa por amostra incompleta e por faceta âncora, a ordem
    de leitura por semelhança (sem a medida no arquivo), a visão de leitura com o `resumo`
    como link em toda entrada da amostra, a perda completa em temporários, a preservação da
    classificação (inclusive em `[[fora_da_amostra]]`), as facetas sugeridas só na entrada
    sem classificação e a concordância.

    O termo de ensaio aparece também num registro da geral que uma complementar alcança:
    contar esse registro na simulação somaria um a mais, e o caso da contagem reprovaria. O plural do termo
    é palavra-chave de um elegível e o único termo de um registro perdido fora da amostra:
    sem as formas de número, o plural seria candidato à parte e o acréscimo perderia um.
    """
    from ..busca import sensibilidade as S                      # noqa: PLC0415
    b, sigla, motivos = _base_que_compoe(ctx)
    if sigla is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(motivos))
        return
    comp = da_base(ctx, b.d, sigla).composicao
    fct = next(f["id"] for f in b.d["facetas"] if f["id"] not in b.ancoras)
    termo = "special topic term"
    plural = "special topic terms"  # plural regular em inglês; pt e es não decidem
    # Três palavras-chave de prova, escolhidas pelos padrões da base:
    # - igual a termo de âncora: excluída;
    # - termo de âncora seguido de palavra sem sentido: só CONTÉM o termo, é candidata;
    # - termo de faceta não âncora: excluída, e num elegível é divergência do casamento.
    vocab = vocabulario_da_base(b, sigla)
    nao_ancora = [p for fid, f in vocab.items() if fid not in b.ancoras for p in f["padroes"]]
    simples = [(fid, t) for fid in comp.strings
               for t in comp.strings[fid]["termos"] if "*" not in t]
    fid_vocab, termo_vocab = next((fid, t) for fid, t in simples if fid in b.ancoras
                                  and not any(p.search(normaliza(f"{t} zzqx"))
                                              for p in nao_ancora))
    composto = normaliza(f"{termo_vocab} zzqx")
    # O termo da faceta não âncora não pode casar com outra faceta: senão a entrada
    # recebe uma faceta a mais e a prova depende do vocabulário corrente do quadro.
    outras = [p for fid, f in vocab.items() if fid != fct for p in f["padroes"]]
    termo_nao_ancora = next((t for fid, t in simples if fid == fct
                             and not any(p.search(normaliza(t)) for p in outras)), None)
    if termo_nao_ancora is None:
        g.nao_executa(f"nenhum termo de {fct} sem casamento com outra faceta")
        return
    # Registros da geral que a primeira complementar alcança: ficam fora da perda.
    titulo_c = _titulo_que_satisfaz(b, sigla, b.complementares[0], vocab)
    if titulo_c is None:
        g.nao_executa(f"{sigla} sem termo em todos os grupos de {b.complementares[0]}")
        return
    executados = [(f"{titulo_c} E1 do autoteste", 2020, "10.0000/sim.e1", "", ""),
                  (f"{titulo_c} E2 do autoteste", 2021, "10.0000/sim.e2", "", ""),
                  (f"{titulo_c} E3 do autoteste", 2022, "10.0000/sim.e3", "", ""),
                  (f"{termo} no registro alcançado pela complementar {titulo_c}", 2023,
                   "10.0000/sim.e4", "", "")]
    # O resumo de um dos perdidos casa a única semente com texto; o título é o inverso da
    # ordem de leitura, para a ordem gravada não se confundir com a do título.
    perdidos = [(f"Zulu: registro perdido L1 com {termo}", 2020, "10.0000/sim.l1",
                 f"{termo}; {termo_vocab}; {composto}; {termo_nao_ancora}", "zzqalpha"),
                (f"Yankee: registro perdido L2 com {termo}", 2021, "10.0000/sim.l2",
                 f"{termo}; {plural}", "zzqbeta"),
                (f"Xray: registro perdido L3 com {termo}", 2022, "10.0000/sim.l3", termo,
                 "zzqgamma"),
                (f"Whiskey: registro perdido L4 com {plural}", 2023, "10.0000/sim.l4", "",
                 "zzqdelta")]
    amostra = [("yes", "yes"), ("yes", "yes"), ("yes", "no")]
    with tempfile.TemporaryDirectory() as tmp:
        pasta = pathlib.Path(tmp)
        (pasta / "geral.ris").write_text(_ris_sim(executados + perdidos), encoding="utf-8")
        # Só a geral se exporta; a execução direta de uma complementar existe para provar que
        # a perda não a lê (nem a confere quanto à defasagem).
        registro = {"bases": {b.bd_de[sigla]: {"base": sigla, "execucoes": [
            {"id": ident(I_EX, 1), "expressao": b.geral, "arquivo": str(pasta / "geral.ris"),
             "registros_lidos": len(executados) + len(perdidos), "status": "valida"},
            {"id": ident(I_EX, 2), "expressao": b.complementares[0],
             "arquivo": str(pasta / "geral.ris"),
             "registros_lidos": len(executados) + len(perdidos), "status": "valida"}]}}}
        # Uma segunda base, com as mesmas exportações, para o caso de uma base defasada entre
        # várias; só entra se a composição dela se lê.
        segunda = _segunda_base_legivel(ctx, b, sigla)
        if segunda is not None:
            registro["bases"][b.bd_de[segunda]] = {"base": segunda, "execucoes": [
                {"id": ident(I_EX, 1), "expressao": b.geral, "arquivo": str(pasta / "geral.ris"),
                 "registros_lidos": len(executados) + len(perdidos), "status": "valida"}]}
        cfg = _em_cache(ctx, registro, pasta)
        # O instantâneo é o documento real com o texto das sementes reduzido a um só item com
        # `zzqalpha`: todas as sementes continuam casando por DOI, e só o Zulu casa por texto.
        copia_sementes = copy.deepcopy(ctx.zotero)
        for k, item in enumerate(copia_sementes["itens"]):
            item["data"]["abstractNote"] = ""
            item["data"]["tags"] = []
            item["data"]["title"] = "zzqalpha" if k == 0 else f"sementezzq{k}"
        cfg.caminho("temporarios.zotero").write_text(json.dumps(copia_sementes),
                                               encoding="utf-8")

        def le(caminho):
            if isinstance(caminho, bytes):
                return tomllib.loads(caminho.decode("utf-8"))
            return tomllib.loads(caminho.read_text(encoding="utf-8"))

        def chave_da_entrada(x):
            """Chave calculada de uma entrada lida do TOML: o arquivo não a traz."""
            return chave_dedup({"doi": x.get("doi", ""), "titulo": x.get("titulo", "")})

        link_visao = cfg.saida("leitura_sensibilidade", base=sigla).name

        def escreve_amostra(classificacoes):
            entradas = []
            for (titulo, ano, doi, palavras, _resumo), classif in zip(perdidos,
                                                                      classificacoes):
                facetas = classif[2] if len(classif) > 2 else {}
                entradas.append({"doi": doi, "titulo": titulo, "ano": ano,
                                 "palavras_chave": palavras,
                                 "elegivel": classif[1], "facetas": facetas, "nota": ""})
            rel = cfg.execucao("sensibilidade", base=sigla)
            rel.parent.mkdir(parents=True, exist_ok=True)
            rel.write_text(S.texto_sensibilidade(sigla, entradas, link=link_visao),
                           encoding="utf-8")
            return rel

        rel = escreve_amostra(amostra)
        antes_amostra = rel.read_bytes()
        bx = Busca(com_registro(_contexto_copia(ctx, cfg), registro).com_zotero(None))
        cod, texto, erro = _roda_analise(lambda: diagnostica(bx, sigla), verbose=True)
        g.testa("amostra inteira casada com a perda e analisada",
                cod == Saida.OK and "CASAMENTO LOCAL NA AMOSTRA — 3 registros" in texto,
                f"{cod.name} {erro[:100]}")
        candidatos = {x["termo"]: x for x in _linhas_csv(cfg.saida("candidatos", base=sigla))}
        g.testa("candidato já no vocabulário da base é excluído; o termo novo entra",
                normaliza(termo_vocab) not in candidatos
                and normaliza(termo_nao_ancora) not in candidatos and termo in candidatos,
                str(sorted(candidatos)[:5]))
        g.testa("o plural de outra candidata entra no grupo dela, e não é candidato à parte",
                plural not in candidatos
                and plural in candidatos.get(termo, {}).get("formas", "").split("; "),
                str({k: v.get("formas") for k, v in candidatos.items()}))
        g.testa(f"palavra-chave que só contém termo de âncora é candidata ({composto!r})",
                composto in candidatos, str(sorted(candidatos)[:5]))
        excl = texto.split("PALAVRAS-CHAVE EXCLUÍDAS", 1)[-1].split("LIMITES", 1)[0]
        g.testa("as excluídas saem listadas à parte, com o motivo",
                f"{normaliza(termo_vocab)} " in excl and "(âncora)" in excl
                and f"{normaliza(termo_nao_ancora)} " in excl and "(não âncora)" in excl,
                excl[:200])
        g.testa(f"sem faceta não âncora `true` na classificação, nenhum elegível diverge, "
                f"ainda que o casamento local reconheça {fct} no registro",
                "DIVERGÊNCIA DO CASAMENTO LOCAL" not in texto.replace(
                    "CASAMENTO LOCAL NA AMOSTRA", "")
                and "Nenhum elegível tem faceta não âncora `true`" in texto, texto[:300])
        # Divergência: o pesquisador marca `true` numa faceta não âncora; o relato a lista
        # com a chave e a faceta. Sem a marca (caso anterior), nenhuma divergência.
        rel_div = escreve_amostra([("yes", "yes", {fct: True}), ("yes", "yes"),
                                   ("yes", "no")])
        cod_d, texto_d, erro_d = _roda_analise(lambda: diagnostica(bx, sigla))
        chave_l1 = chave_dedup({"doi": perdidos[0][2], "titulo": perdidos[0][0]})
        trecho_d = texto_d.split("DIVERGÊNCIA DO CASAMENTO LOCAL", 2)[-1][:300]
        g.testa(f"elegível com {fct} `true` na classificação sai como divergência do casamento "
                f"local, com a chave e a faceta",
                cod_d == Saida.OK and "DIVERGÊNCIA DO CASAMENTO LOCAL — 1 elegível" in texto_d
                and chave_l1 in trecho_d and fct in trecho_d, f"{cod_d.name} {texto_d[:300]}")
        rel_div.write_bytes(antes_amostra)
        with contextlib.redirect_stdout(io.StringIO()):
            _, sem_kw, *_ = candidatos_da_amostra(bx, sigla, [
                ({"chave": "k1", "elegivel": "yes"},
                 {"titulo": "t1", "resumo": "", "palavras_chave": ""}),
                ({"chave": "k2", "elegivel": "yes"},
                 {"titulo": "t2", "resumo": "", "palavras_chave": "zzqx"}),
                ({"chave": "k3", "elegivel": "no"},
                 {"titulo": "t3", "resumo": "", "palavras_chave": ""})], {})
        g.testa("elegível sem palavras-chave é contado à parte (1 de 2 elegíveis)",
                sem_kw == 1, str(sem_kw))
        linha = candidatos.get(termo, {})
        g.testa("candidato: 2 elegíveis, 1 não elegível e acréscimo de 4 na perda, com o "
                "registro que só traz o plural",
                (linha.get("elegiveis"), linha.get("nao_elegiveis"),
                 linha.get("acrescimo")) == ("2", "1", "4"), str(linha))

        # Defasagem na leitura: o comando prossegue com o que há e registra cada elo. O
        # relato é provado desligando-o: a base continua medida e o elo some.
        def variante(nome, muta):
            copia = copy.deepcopy(registro)
            muta(copia)
            return Busca(com_registro(ctx.com_config(cfg), copia))

        def execucoes_de(reg, base_sigla, expr):
            return [e for e in reg["bases"][b.bd_de[base_sigla]]["execucoes"]
                    if e["expressao"] == expr]

        def com_texto(*exprs, valor="texto que não é o vigente"):
            def muta(reg):
                for expr in exprs:
                    for e in execucoes_de(reg, sigla, expr):
                        e["texto"] = valor
            return muta

        def sem_relato(funcao):
            from ..busca import registro as RG                  # noqa: PLC0415
            original = RG.RELATA_DEFASAGENS
            RG.RELATA_DEFASAGENS = False
            try:
                return funcao()
            finally:
                RG.RELATA_DEFASAGENS = original

        antes = rel.read_bytes()
        leitura_tmp = cfg.saida("leitura_sensibilidade", base=sigla)
        perda_tmp = cfg.saida("perda", base=sigla)
        cod, texto, erro = _roda_analise(
            lambda: sensibilidade(variante("defasada_geral", com_texto(b.geral)), sigla))
        g.testa("defasagem: a geral com texto diferente do vigente é medida e o elo vai ao "
                "relato",
                cod == Saida.OK
                and f"execução {sigla}: {b.geral}" in texto
                and "texto diferente do vigente" in texto
                and "PERDA DA RESTRIÇÃO DE SENSIBILIDADE" in texto
                and perda_tmp.exists() and leitura_tmp.exists(),
                f"{cod.name} {texto[-240:]} {erro[:80]}")
        _, sem, _ = _roda_analise(
            lambda: sem_relato(lambda: sensibilidade(variante(
                "defasada_sem_relato", com_texto(b.geral)), sigla)))
        g.testa("defasagem: sem o relato, o elo some e o caso falharia (a base é medida)",
                "PERDA DA RESTRIÇÃO DE SENSIBILIDADE" in sem
                and "texto diferente do vigente" not in sem, sem[-160:])
        cod, texto, erro = _roda_analise(
            lambda: sensibilidade(variante("defasada_complementar", com_texto(
                b.complementares[0])), sigla))
        g.testa("defasagem: só a geral é lida; a execução direta de complementar defasada "
                "não é lida nem relatada",
                cod == Saida.OK and f"execução {sigla}: {b.complementares[0]}" not in texto
                and "texto diferente do vigente" not in texto, f"{cod.name} {texto[-240:]}")
        cod, texto, erro = _roda_analise(
            lambda: sensibilidade(variante("sem_texto", com_texto(b.geral, valor="")), sigla))
        g.testa("defasagem: a geral sem texto registrado é medida com o motivo no relato",
                cod == Saida.OK and f"execução {sigla}: {b.geral}" in texto
                and "sem texto registrado" in texto, f"{cod.name} {texto[-240:]}")
        cod, texto, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
        g.testa("defasagem: execução com o texto vigente continua medida e gravada, sem "
                "relato de defasagem",
                cod == Saida.OK and "PERDA DA RESTRIÇÃO DE SENSIBILIDADE" in texto
                and rel.exists() and "texto diferente do vigente" not in texto,
                f"{cod.name} {texto[:160]}")

        def _com_lidos(reg, base, sg, n):
            copia = copy.deepcopy(reg)
            for e in copia["bases"][base.bd_de[sg]]["execucoes"]:
                if e["expressao"] == base.geral:
                    e["registros_lidos"] = n
            return copia

        # Perda vazia: a geral inteira está dentro de uma complementar. A gravação não tem
        # entrada, e o arquivo gravado tem de ser legível pelo próprio leitor, que exige a
        # tabela `[[amostra]]`; só a linha `amostra = []` a declara. O caso é provado tirando
        # a linha do texto gravado: sem ela a gravação sai OK e a leitura reprova.
        ex_geral = next(e for e in registro["bases"][b.bd_de[sigla]]["execucoes"]
                        if e["expressao"] == b.geral)
        cache_geral = (cfg.caminho("temporarios.execucoes") / sigla
                       / f"{ex_geral['identificador']}.ris")
        cache_original = cache_geral.read_bytes()
        rel_original = rel.read_bytes()
        try:
            cache_geral.write_text(_ris_sim(executados), encoding="utf-8")
            vazia = Busca(com_registro(ctx.com_config(cfg), _com_lidos(registro, b, sigla,
                                                                       len(executados))))
            rel.unlink()
            cod, texto, erro = _roda_analise(lambda: sensibilidade(vazia, sigla))
            relido, erro_leitura = None, ""
            if rel.exists():
                try:
                    relido = S.le_arquivo_sensibilidade(rel)
                except DadosInvalidos as e:
                    erro_leitura = str(e)
            g.testa("perda vazia: a gravação sai OK e o arquivo gravado é lido pelo leitor, "
                    "sem entrada na amostra",
                    cod == Saida.OK and relido == {"amostra": [], "fora_da_amostra": []},
                    f"{cod.name} {erro[:100]} {erro_leitura[:100]} {relido}")
            original_texto = S.texto_sensibilidade
            S.texto_sensibilidade = lambda *a, **k: original_texto(*a, **k).replace(
                "amostra = []\n", "")
            try:
                rel.unlink(missing_ok=True)
                cod_m, _, erro_m = _roda_analise(lambda: sensibilidade(vazia, sigla))
                relido_m, erro_leitura_m = None, ""
                if rel.exists():
                    try:
                        relido_m = S.le_arquivo_sensibilidade(rel)
                    except DadosInvalidos as e:
                        erro_leitura_m = str(e)
            finally:
                S.texto_sensibilidade = original_texto
            g.testa("perda vazia: sem a linha `amostra = []` o arquivo gravado não é lido pelo "
                    "leitor (o caso anterior reprovaria)",
                    relido_m is None and "falta a tabela `[[amostra]]`" in erro_leitura_m,
                    f"{cod_m.name} {erro_m[:100]} {erro_leitura_m[:100]} {relido_m}")
        finally:
            cache_geral.write_bytes(cache_original)
            rel.write_bytes(rel_original)
        if segunda is None:
            g.nao_executa("defasagem entre várias bases: nenhuma segunda base com "
                          "composição legível", quantos=1)
        else:
            cod, texto, erro = _roda_analise(
                lambda: sensibilidade(variante("uma_defasada", com_texto(b.geral))))
            g.testa("defasagem: sem base, a vigente e a defasada são medidas; o elo da "
                    "defasada é relatado e sai OK",
                    cod == Saida.OK
                    and f"PERDA DA RESTRIÇÃO DE SENSIBILIDADE — {segunda}" in texto
                    and f"PERDA DA RESTRIÇÃO DE SENSIBILIDADE — {sigla}" in texto
                    and f"execução {sigla}: {b.geral}" in texto,
                    f"{cod.name} {texto[-240:]}")

        # Os casos de defasagem acima e o da execução vigente regravam a amostra e
        # acrescentam a quarta perda, que o ensaio deixou fora da classificação. Os casos
        # seguintes usam a amostra de três entradas, byte a byte como foi escrita.
        rel.write_bytes(antes)

        # Defasagem na simulação: o comando prossegue com o que há e registra cada elo. O
        # relato é provado desligando-o: a base continua analisada/simulada e o elo some.
        cand = cfg.saida("candidatos", base=sigla)
        cand.unlink(missing_ok=True)
        cod, texto, erro = _roda_analise(
            lambda: diagnostica(variante("sim_defasada", com_texto(b.geral)),
                                sigla))
        g.testa("defasagem no diagnóstico: execução defasada é analisada, grava candidatos "
                "e o elo vai ao relato",
                cod == Saida.OK and f"execução {sigla}: {b.geral}" in texto
                and "texto diferente do vigente" in texto and cand.exists(),
                f"{cod.name} {texto[-200:]} {erro[:120]}")
        cod, texto, erro = _roda_analise(
            lambda: simula_base(variante("sim_defasada_t", com_texto(b.geral)),
                                sigla, [(fct, termo)]))
        g.testa("defasagem na simulação: execução defasada é simulada e o elo vai ao relato",
                cod == Saida.OK and f"execução {sigla}: {b.geral}" in texto
                and "texto diferente do vigente" in texto and "CONJUNTO:" in texto,
                f"{cod.name} {texto[-200:]}")
        # Execução sem texto registrado: o mesmo prosseguimento, com o motivo próprio.
        cod, texto, erro = _roda_analise(
            lambda: diagnostica(variante("sim_sem_texto", com_texto(b.geral, valor="")),
                                sigla))
        g.testa("sem texto no diagnóstico: execução sem texto registrado é analisada, grava "
                "candidatos e o motivo vai ao relato",
                cod == Saida.OK and f"execução {sigla}: {b.geral}" in texto
                and "sem texto registrado" in texto and cand.exists(),
                f"{cod.name} {texto[-200:]}")
        cod, texto, erro = _roda_analise(
            lambda: simula_base(variante("sim_sem_texto_t", com_texto(b.geral, valor="")),
                                sigla, [(fct, termo)]))
        g.testa("sem texto na simulação: execução sem texto registrado é simulada com o "
                "motivo no relato",
                cod == Saida.OK and f"execução {sigla}: {b.geral}" in texto
                and "sem texto registrado" in texto, f"{cod.name} {texto[-200:]}")
        amostra_bytes = rel.read_bytes()
        escreve_amostra([("yes", "yes"), ("yes", ""), ("yes", "no")])
        try:
            cod, texto, erro = _roda_analise(
                lambda: diagnostica(variante("sim_def_incompleta",
                                             com_texto(b.geral)), sigla))
            g.testa("defasagem no diagnóstico: o elo é relatado e a amostra incompleta "
                    "ainda reprova com DADOS",
                    cod == Saida.DADOS and "texto diferente do vigente" in texto
                    and "amostra inteira" in erro,
                    f"{cod.name} {texto[-120:]} {erro[:160]}")
        finally:
            rel.write_bytes(amostra_bytes)
        cod, texto, erro = _roda_analise(
            lambda: sem_relato(lambda: diagnostica(variante(
                "sim_sem_relato", com_texto(b.geral)), sigla)))
        g.testa("defasagem no diagnóstico: sem o relato, o elo some e o caso falharia (a "
                "base é analisada)",
                cod == Saida.OK and "texto diferente do vigente" not in texto,
                f"{cod.name} {texto[-160:]}")
        cod_s, texto_s, erro_s = _roda_analise(
            lambda: sem_relato(lambda: simula_base(variante(
                "sim_sem_relato_t", com_texto(b.geral)),
                sigla, [(fct, termo)])))
        g.testa("defasagem na simulação: sem o relato, o elo some e o caso falharia (a base "
                "é simulada)",
                cod_s == Saida.OK and "CONJUNTO:" in texto_s
                and "texto diferente do vigente" not in texto_s,
                f"{cod_s.name} {texto_s[-160:]}")

        # Fronteira na análise: o termo inteiro numa palavra-chave é candidato; o mesmo par
        # partido em duas palavras-chave não alcança o registro da perda.
        fronteira = "zzqx zzqy"
        com_termo = {"titulo": "", "resumo": "", "palavras_chave": fronteira, "base": sigla}
        com_partes = {"titulo": "", "resumo": "",
                      "palavras_chave": f"zzqx{SEPARADOR_VALORES}zzqy", "base": sigla}
        with contextlib.redirect_stdout(io.StringIO()):
            linhas_f, *_ = candidatos_da_amostra(
                bx, sigla, [({"chave": "F1", "elegivel": "yes"}, com_termo)],
                {"F2": com_partes})
        cand = {x[0]: x for x in linhas_f}.get(fronteira)
        g.testa("fronteira na análise: termo de duas palavras não alcança o registro com as "
                "partes em palavras-chave distintas",
                cand is not None and cand[3] == 0, str(cand))
        g.testa("controle da fronteira na análise: com o texto unido, o termo alcançaria",
                any(p.search(texto_do(com_partes)) for p in [padrao(fronteira)]),
                texto_do(com_partes))

        cand_antes = cand_f.read_bytes() if (cand_f := cfg.saida("candidatos", base=sigla)
                                              ).exists() else None
        cod, texto, erro = _roda_analise(lambda: simula_base(bx, sigla, [(fct, termo)]))
        g.testa("simulação não grava: `[saidas] candidatos` fica como estava, e o relato "
                "não traz a análise da perda",
                cod == Saida.OK
                and (cand_f.read_bytes() if cand_f.exists() else None) == cand_antes
                and "TERMOS CANDIDATOS" not in texto, f"{cod.name} {erro[:120]}")
        cand_f.unlink(missing_ok=True)
        cod_d, _, _ = _roda_analise(lambda: diagnostica(bx, sigla))
        g.testa("contraprova: o diagnóstico grava `[saidas] candidatos`",
                cod_d == Saida.OK and cand_f.exists(), cod_d.name)
        cod_v, _, erro_v = _roda_analise(lambda: simula_base(bx, sigla, []))
        g.testa("simulação sem termo: USO, remetendo a `indicadores diagnosticar --sensibilidade`",
                cod_v == Saida.USO and "indicadores diagnosticar --sensibilidade" in erro_v,
                f"{cod_v.name} {erro_v[:120]}")
        g.testa("simulação conta só a perda, com as formas de número do termo: 2/2 "
                "elegíveis, 1/1 não elegível, +4, total 8",
                cod == Saida.OK and "CONJUNTO: 2/2 elegíveis" in texto
                and f"(com {plural!r})" in texto
                and "1/1 não elegíveis, +4 registros (total 8)" in texto,
                f"{cod.name} {texto[-300:]} {erro[:200]}")

        escreve_amostra([("yes", "yes"), ("yes", ""), ("yes", "no")])
        cod, _, erro = _roda_analise(lambda: diagnostica(bx, sigla))
        g.testa("amostra incompleta reprova com DADOS, informando 2 de 3",
                cod == Saida.DADOS and "2 de 3" in erro, f"{cod.name} {erro[:120]}")

        escreve_amostra(amostra)
        cod, _, erro = _roda_analise(lambda: simula_base(
            bx, sigla, [(sorted(b.ancoras)[0], termo)]))
        g.testa("faceta âncora recusada com USO", cod == Saida.USO and "âncora" in erro,
                f"{cod.name} {erro[:120]}")

        # Regravação do arquivo de sensibilidade, em TOML: a ordem é a de leitura, a medida
        # não se grava, a classificação das chaves que continuam na perda fica byte a byte e
        # a de chave que saiu da perda é relatada e retirada.
        # A sugestão só se aplica à entrada sem classificação: com `elegivel` preenchido, as
        # facetas vazias ficam como estão.
        cod, _, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
        guardada = {x["titulo"].split(":")[0]: x for x in le(rel)["amostra"]}
        g.testa("entrada com `elegivel` preenchido não recebe sugestão de facetas",
                cod == Saida.OK and guardada["Zulu"]["facetas"] == {}
                and guardada["Zulu"]["elegivel"] == "yes",
                f"{cod.name} {guardada.get('Zulu')}")

        rel.unlink()
        _roda_analise(lambda: sensibilidade(bx, sigla))
        dado = le(rel)
        titulos = [x["titulo"].split(":", 1)[0] for x in dado["amostra"]]
        g.testa("amostra gravada em ordem decrescente de semelhança (não a do título)",
                titulos == ["Zulu", "Whiskey", "Xray", "Yankee"], str(titulos))
        g.testa("entrada nova traz exatamente os campos do arquivo, sem medida de semelhança",
                all(set(x) == set(S.CAMPOS) for x in dado["amostra"])
                and "semelhanca" not in rel.read_text(encoding="utf-8").lower(),
                str(dado["amostra"][:1]))
        zulu = next(x for x in dado["amostra"] if x["titulo"].startswith("Zulu"))
        bloco_zulu = rel.read_text(encoding="utf-8").split('titulo = "Zulu', 1)[1].split(
            "[[amostra]]", 1)[0]
        g.testa("entrada nova recebe em `facetas` a lista dos termos reconhecidos, uma por "
                "linha, e `ano` antes de `titulo`",
                all(isinstance(v, list) and v
                    and all(isinstance(t, str) and t.strip() for t in v)
                    for x in dado["amostra"] for v in x.get("facetas", {}).values())
                and set(zulu["facetas"]) == {fid_vocab, fct}
                and termo_nao_ancora in zulu["facetas"][fct]
                and termo_vocab in zulu["facetas"][fid_vocab]
                and all(f"facetas.{fid} = [" in bloco_zulu for fid in zulu["facetas"])
                and "facetas = {" not in bloco_zulu
                and 'ano = "2020"\ntitulo = "Zulu' in rel.read_text(encoding="utf-8"),
                str(dado["amostra"][:1]))
        vazio = S.texto_sensibilidade(
            sigla, [{"doi": "", "ano": "2020", "titulo": "sem termo",
                     "palavras_chave": "", "resumo": "", "facetas": {},
                     "nota": "", "elegivel": ""}],
            link=f"leitura_sensibilidade_{sigla.lower()}.md")
        g.testa("entrada sem termo reconhecido traz `facetas = {}`",
                "facetas = {}" in vazio, vazio.split("[[amostra]]", 1)[-1])
        leitura = cfg.saida("leitura_sensibilidade", base=sigla)
        perda_csv = cfg.saida("perda", base=sigla)
        texto_leitura = leitura.read_text(encoding="utf-8")
        g.testa("visão de leitura em tmp com resumo e semelhança; o TOML traz o link, "
                "não o texto",
                "zzqalpha" in texto_leitura and "Semelhança com as sementes" in texto_leitura
                and link_visao in rel.read_text(encoding="utf-8")
                and "zzqalpha" not in rel.read_text(encoding="utf-8"))
        g.testa("perda completa em tmp com os 4 registros, e o TOML só com a amostra",
                len(_linhas_csv(perda_csv)) == 4 and len(dado["amostra"]) == 4,
                f"{len(_linhas_csv(perda_csv))} linhas")

        # O arquivo versionado fica em `[execucao] sensibilidade`; nada da amostra se grava na
        # pasta da gestão, nem com o juízo do pesquisador, que é o que o arquivo carrega.
        dados = pasta / "gestao"
        dado_d = copy.deepcopy(cfg.dado)
        copia_da_entidade(dado_d, "gestao", dados)
        copia_da_entidade(dado_d, "execucao", pasta / "execucao_dados")
        cfg_dados = Configuracao(dado_d, cfg.arquivo)
        antes_gestao = {x.name: x.read_bytes() for x in dados.iterdir()}
        _roda_analise(lambda: sensibilidade(Busca(com_registro(ctx.com_config(cfg_dados), registro)), sigla))
        g.testa("nada da amostra se grava na pasta da gestão",
                {x.name: x.read_bytes() for x in dados.iterdir()} == antes_gestao,
                str(sorted(x.name for x in dados.iterdir())))

        # Valor fora do domínio: DADOS, nomeando a chave e os valores aceitos, sem gravar.
        # `sim` é o valor antigo: o vocabulário é um só, `yes`/`no`.
        for valor in ("talvez", "sim"):
            dado_bad = le(rel)
            chave_bad = chave_da_entrada(dado_bad["amostra"][0])
            dado_bad["amostra"][0]["elegivel"] = valor
            rel.write_text(S.texto_sensibilidade(sigla, dado_bad["amostra"], link=f"leitura_sensibilidade_{sigla.lower()}.md"),
                           encoding="utf-8")
            antes = rel.read_bytes()
            cod, _, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
            g.testa(f"valor fora do domínio ({valor!r}): `sensibilidade medir` sai com "
                    f"DADOS, nomeia a chave e os valores aceitos, sem gravar",
                    cod == Saida.DADOS and chave_bad in erro and "yes" in erro
                    and "no" in erro and rel.read_bytes() == antes,
                    f"{cod.name} {erro[:140]}")
            cod, _, erro = _roda_analise(lambda: diagnostica(bx, sigla))
            g.testa(f"`sensibilidade diagnosticar` também recusa o valor {valor!r}",
                    cod == Saida.DADOS and chave_bad in erro, f"{cod.name} {erro[:120]}")
        original = S.confere_elegivel
        S.confere_elegivel = lambda item, onde: None
        try:
            try:
                S.le_arquivo_sensibilidade(rel)
                passou = True
            except DadosInvalidos:
                passou = False
        finally:
            S.confere_elegivel = original
        g.testa("com a conferência do domínio desligada, `sim` passaria (o caso falharia)",
                passou, "a leitura reprovou mesmo sem a conferência")

        # Classificação preservada byte a byte, `facetas` e `nota` inclusive.
        ids = [f["id"] for f in b.d["facetas"]]
        entradas = le(rel)["amostra"]
        for i, x in enumerate(entradas):
            x["elegivel"] = "yes" if i % 2 == 0 else "no"
            x["facetas"] = {fid: (i % 2 == 0 or fid in b.ancoras) for fid in ids}
            x["nota"] = f"nota {i}" if i % 2 == 0 else ""
        rel.write_text(S.texto_sensibilidade(sigla, entradas, link=link_visao),
                       encoding="utf-8")
        classificado = rel.read_bytes()
        cod, texto, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
        g.testa("regeneração sem mudança na perda: classificação, facetas e nota preservadas "
                "byte a byte, sem chave relatada",
                cod == Saida.OK and rel.read_bytes() == classificado
                and "saíram da perda" not in texto, f"{cod.name} {erro[:100]}")
        g.testa("a classificação preservada traz as facetas preenchidas",
                any(x["facetas"] for x in le(rel)["amostra"]),
                str(le(rel)["amostra"][:1]))
        original = S.classificacao_anterior
        S.classificacao_anterior = lambda *a: ({}, {})
        try:
            _roda_analise(lambda: sensibilidade(bx, sigla))
        finally:
            S.classificacao_anterior = original
        g.testa("com a preservação desligada, a classificação se perde (o caso falharia)",
                rel.read_bytes() != classificado, "o arquivo regravado manteve a classificação")
        rel.write_bytes(classificado)

        # `nota` ou `facetas` já preenchidos, mesmo sem `elegivel`, não recebem sugestão
        # nova: a regravação preserva o arquivo como está.
        for rotulo, campos in (
                ("`nota`", {"elegivel": "", "facetas": {}, "nota": "nota sem elegivel"}),
                ("`facetas`", {"elegivel": "", "nota": "",
                               "facetas": {ids[0]: ["termo da sugestão"]}})):
            parcial = le(classificado)
            parcial["amostra"][0].update(campos)
            rel.write_text(S.texto_sensibilidade(sigla, parcial["amostra"],
                                                 link=link_visao), encoding="utf-8")
            antes_parcial = rel.read_bytes()
            cod, _, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
            g.testa(f"{rotulo} preenchido, sem `elegivel`, não recebe sugestão nova",
                    cod == Saida.OK and rel.read_bytes() == antes_parcial,
                    f"{cod.name} {erro[:120]}")
        rel.write_bytes(classificado)

        # Toda entrada da amostra, classificada ou não, traz o link para a visão de leitura;
        # a regravação o mantém e não devolve o texto do resumo.
        g.testa("entrada classificada traz o link da visão de leitura, e não o texto",
                all(x.get("resumo") == link_visao for x in le(classificado)["amostra"]),
                str(le(classificado)["amostra"][:1]))
        dado_m = le(classificado)
        dado_m["amostra"][1]["elegivel"] = ""
        rel.write_text(S.texto_sensibilidade(sigla, dado_m["amostra"], link=link_visao),
                       encoding="utf-8")
        cod, _, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
        regravado = le(rel)
        g.testa("regravação mantém o link na entrada classificada e na que ainda está por "
                "classificar",
                cod == Saida.OK and all(x.get("resumo") == link_visao
                                        for x in regravado["amostra"]),
                f"{cod.name} {erro[:120]}")
        rel.write_bytes(classificado)

        # O link se grava na `[[amostra]]` de qualquer entrada e não se grava em
        # `[[fora_da_amostra]]`; com a omissão invertida, ele apareceria fora (o caso
        # falharia).
        entrada_cr = {"doi": "10.0000/sim.cr", "titulo": "Entrada classificada com resumo",
                      "ano": 2020, "palavras_chave": "kw", "facetas": {}, "nota": "",
                      "elegivel": "yes"}
        texto_am = S.texto_sensibilidade(sigla, [entrada_cr], link=link_visao)
        texto_fora = S.texto_sensibilidade(sigla, [], [entrada_cr], link=link_visao)
        corpo_fora = "\n".join(l for l in texto_fora.splitlines() if not l.startswith("#"))
        g.testa("gravação escreve o link na entrada classificada da amostra e o omite em "
                "`[[fora_da_amostra]]`",
                f'resumo = "{link_visao}"' in texto_am
                and "[[fora_da_amostra]]" in corpo_fora
                and "resumo =" not in corpo_fora,
                texto_am[:160])
        original = S.omite_resumo
        S.omite_resumo = lambda tabela: False
        try:
            texto_inv = S.texto_sensibilidade(sigla, [], [entrada_cr], link=link_visao)
        finally:
            S.omite_resumo = original
        corpo_inv = "\n".join(l for l in texto_inv.splitlines() if not l.startswith("#"))
        g.testa("com a omissão desligada, o link apareceria em `[[fora_da_amostra]]` "
                "(o caso falharia)",
                f'resumo = "{link_visao}"' in corpo_inv, texto_inv[:160])

        # O campo `chave` não se grava: a chave é calculada do DOI ou do título.
        texto_c = S.texto_sensibilidade(sigla, le(classificado)["amostra"], link=f"leitura_sensibilidade_{sigla.lower()}.md")
        texto_c = texto_c.replace("[[amostra]]\n", '[[amostra]]\nchave = "doi:10.0/x"\n', 1)
        arq_chave = pasta / "sensibilidade_com_chave.toml"
        arq_chave.write_text(texto_c, encoding="utf-8")
        try:
            S.le_arquivo_sensibilidade(arq_chave)
            recusou, erro_chave = False, ""
        except DadosInvalidos as e:
            recusou, erro_chave = True, str(e)
        g.testa("campo `chave` no arquivo: a leitura sai com DADOS, dizendo que a chave é "
                "calculada do DOI ou do título",
                recusou and "chave" in erro_chave and "calculada" in erro_chave,
                erro_chave[:160])

        # Entrada sem DOI: a chave é o título normalizado, e a classificação se preserva por
        # ela na regravação.
        titulo_sem_doi = "Registro sem DOI do autoteste"
        entrada_sem_doi = {"doi": "", "titulo": titulo_sem_doi, "ano": 2020,
                           "palavras_chave": "kw", "resumo": "resumo",
                           "facetas": {}, "nota": "", "elegivel": "yes"}
        arq_sem_doi = pasta / "sensibilidade_sem_doi.toml"
        arq_sem_doi.write_text(S.texto_sensibilidade(sigla, [entrada_sem_doi], link=f"leitura_sensibilidade_{sigla.lower()}.md"),
                               encoding="utf-8")
        lido_sem_doi = S.le_arquivo_sensibilidade(arq_sem_doi)
        chave_titulo = "ti:" + normaliza(titulo_sem_doi)[:120]
        anterior_sem_doi, _ = S.classificacao_anterior(arq_sem_doi)
        g.testa("entrada sem DOI: a chave é o título normalizado e a classificação se "
                "preserva por ela",
                lido_sem_doi["amostra"][0]["chave"] == chave_titulo
                and lido_sem_doi["amostra"][0]["elegivel"] == "yes"
                and anterior_sem_doi.get(chave_titulo, {}).get("elegivel") == "yes",
                str(lido_sem_doi["amostra"][:1]))

        # Faceta inexistente: DADOS, nomeando a chave, a faceta e as facetas do protocolo,
        # sem gravar; com a conferência desligada, a leitura passaria (o caso falharia).
        inexistente = next(ident(I_FCT, i) for i in range(90, 100) if ident(I_FCT, i) not in ids)
        dado_f = le(classificado)
        chave_f = chave_da_entrada(dado_f["amostra"][0])
        dado_f["amostra"][0]["facetas"] = {inexistente: True}
        rel.write_text(S.texto_sensibilidade(sigla, dado_f["amostra"], link=f"leitura_sensibilidade_{sigla.lower()}.md"), encoding="utf-8")
        antes = rel.read_bytes()
        cod, _, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
        g.testa("faceta inexistente: `sensibilidade medir` sai com DADOS, nomeia a "
                "chave, a faceta e as do protocolo, sem gravar",
                cod == Saida.DADOS and chave_f in erro and inexistente in erro
                and ids[0] in erro and rel.read_bytes() == antes,
                f"{cod.name} {erro[:160]}")
        original = S.confere_facetas
        S.confere_facetas = lambda *a: None
        try:
            try:
                S.le_arquivo_sensibilidade(rel, b)
                passou = True
            except DadosInvalidos:
                passou = False
        finally:
            S.confere_facetas = original
        g.testa("com a conferência de facetas desligada, a faceta inexistente passaria (o "
                "caso falharia)", passou, "a leitura reprovou mesmo sem a conferência")
        cod, _, erro = _roda_analise(lambda: diagnostica(bx, sigla))
        g.testa("`sensibilidade diagnosticar` também recusa a faceta inexistente",
                cod == Saida.DADOS and inexistente in erro, f"{cod.name} {erro[:120]}")
        rel.write_bytes(classificado)

        # Valor de faceta inválido: DADOS, nomeando a chave, a faceta e que o valor é `true`,
        # `false` ou a lista dos termos; com a conferência desligada, a leitura passaria.
        def confere_invalido(nome, escreve):
            dado_v = le(classificado)
            chave_v = chave_da_entrada(dado_v["amostra"][0])
            escreve(dado_v)
            antes = rel.read_bytes()
            cod, _, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
            g.testa(f"valor de faceta inválido ({nome!r}): `sensibilidade medir` "
                    f"sai com DADOS, nomeia a chave, a faceta e `true`/`false`/lista, sem "
                    f"gravar",
                    cod == Saida.DADOS and chave_v in erro and ids[0] in erro
                    and "true" in erro and "false" in erro and rel.read_bytes() == antes,
                    f"{cod.name} {erro[:160]}")

        def escreve_invalido(d, valor):
            d["amostra"][0]["facetas"] = {ids[0]: valor}
            rel.write_text(S.texto_sensibilidade(
                sigla, d["amostra"], link=f"leitura_sensibilidade_{sigla.lower()}.md"),
                encoding="utf-8")

        for invalido in ("sim", []):
            confere_invalido(invalido, lambda d, v=invalido: escreve_invalido(d, v))
        # O escritor só serializa termos textuais; o elemento numérico se escreve à mão para
        # provar que a leitura o recusa.
        linhas_cru = classificado.decode("utf-8").splitlines()
        for i, linha_cru in enumerate(linhas_cru):
            if linha_cru.startswith(f"facetas.{ids[0]} = "):
                linhas_cru[i] = f"facetas.{ids[0]} = [1]"
                break
        confere_invalido("[1]", lambda d: rel.write_text("\n".join(linhas_cru) + "\n",
                                                         encoding="utf-8"))
        original = S.confere_facetas
        S.confere_facetas = lambda *a: None
        try:
            try:
                S.le_arquivo_sensibilidade(rel, b)
                passou = True
            except DadosInvalidos:
                passou = False
        finally:
            S.confere_facetas = original
        g.testa("com a conferência de facetas desligada, o valor inválido passaria (o caso "
                "falharia)", passou, "a leitura reprovou mesmo sem a conferência")
        rel.write_bytes(classificado)

        # Entrada sem `facetas`: DADOS, pela regra vigente do arquivo (o campo é exigido,
        # `facetas = {}` enquanto não há classificação). Com o campo posto, o mesmo arquivo
        # é lido: o único defeito é a ausência.
        sem_facetas = "\n".join(
            linha for linha in classificado.decode("utf-8").splitlines()
            if not (linha.startswith("facetas = ") or linha.startswith("facetas.")))
        rel.write_text(sem_facetas, encoding="utf-8")
        try:
            S.le_arquivo_sensibilidade(rel, b)
            msg_sem = ""
        except DadosInvalidos as e:
            msg_sem = str(e)
        g.testa("entrada sem `facetas`: a leitura reprova com DADOS, nomeando a chave e o campo",
                "falta `facetas`" in msg_sem and "chave" in msg_sem, msg_sem[:160])
        rel.write_text(sem_facetas.replace("[[amostra]]\n", "[[amostra]]\nfacetas = {}\n"),
                       encoding="utf-8")
        lido_com = S.le_arquivo_sensibilidade(rel, b)
        g.testa("posto `facetas = {}` em cada entrada, o mesmo arquivo é lido (o caso falha "
                "sem o campo exigido)",
                bool(lido_com["amostra"]) and all(x["facetas"] == {} for x in lido_com["amostra"]),
                str(lido_com["amostra"][:1]))
        rel.write_bytes(classificado)

        # Elegibilidade incoerente com a composição da geral: DADOS, nomeando a chave, a geral
        # e as facetas; com a conferência desligada, passaria. O mesmo `elegivel` com as
        # âncoras `true` é aceito.
        dado_c = le(classificado)
        chave_c = chave_da_entrada(dado_c["amostra"][0])
        dado_c["amostra"][0]["elegivel"] = "yes"
        dado_c["amostra"][0]["facetas"] = {fid: (fid in b.ancoras) for fid in ids}
        rel.write_text(S.texto_sensibilidade(sigla, dado_c["amostra"], link=f"leitura_sensibilidade_{sigla.lower()}.md"), encoding="utf-8")
        antes = rel.read_bytes()
        cod, _, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
        g.testa("elegível com as âncoras `true` e sem prática nem fator: aceito, porque a "
                "composição da geral são as âncoras",
                cod == Saida.OK, f"{cod.name} {erro[:160]}")
        rel.write_bytes(classificado)
        dado_c["amostra"][0]["facetas"] = {fid: (fid == sorted(b.ancoras)[0]) for fid in ids}
        rel.write_text(S.texto_sensibilidade(sigla, dado_c["amostra"], link=f"leitura_sensibilidade_{sigla.lower()}.md"), encoding="utf-8")
        antes = rel.read_bytes()
        cod, _, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
        g.testa("elegível sem uma âncora: `sensibilidade medir` sai com DADOS, "
                "nomeando a chave, a geral e as facetas",
                cod == Saida.DADOS and chave_c in erro and b.geral in erro
                and ids[0] in erro and rel.read_bytes() == antes,
                f"{cod.name} {erro[:160]}")
        original = S.confere_composicao
        S.confere_composicao = lambda *a: None
        try:
            try:
                S.le_arquivo_sensibilidade(rel, b)
                passou = True
            except DadosInvalidos:
                passou = False
        finally:
            S.confere_composicao = original
        g.testa("com a conferência da composição desligada, a incoerência passaria (o caso "
                "falharia)", passou, "a leitura reprovou mesmo sem a conferência")
        rel.write_bytes(classificado)

        # Lacuna e perfil por faceta: denominador com todas as facetas classificadas,
        # âncoras true e não âncoras false; sem leitura de regra.
        cod, texto, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
        g.testa("lacuna e perfil por faceta na amostra: 2/4, contagem por faceta e nada por "
                "classificar, sem leitura de regra",
                cod == Saida.OK and "LACUNA DE REPRESENTAÇÃO — 4 de 4" in texto
                and "lacuna (todas as âncoras, nenhuma faceta não âncora): 2/4" in texto
                and f"{ids[0]} (âncora): 4 de 4 com true" in texto
                and f"{next(fid for fid in ids if fid not in b.ancoras)} (não âncora): 2 de 4 "
                    f"com true" in texto
                and "entradas por classificar: 0" in texto
                and "sem limiar e sem leitura de regra" in texto, f"{cod.name} {texto[-300:]}")

        def sem_ancora(b_, entradas_):
            ids_ = [f["id"] for f in b_.d["facetas"]]
            completas = [x for x in entradas_
                         if all(S.e_classificacao((x.get("facetas") or {}).get(fid))
                                for fid in ids_)]
            return (len(completas), len(completas), len(entradas_),
                    {fid: sum(1 for x in completas if x["facetas"][fid]) for fid in ids_},
                    ids_)

        original = S.conta_lacuna
        S.conta_lacuna = sem_ancora
        try:
            _, texto_sem, _ = _roda_analise(lambda: sensibilidade(bx, sigla))
        finally:
            S.conta_lacuna = original
        g.testa("com a lacuna ignorando as âncoras, o caso falharia (4/4 em vez de 2/4)",
                "lacuna (todas as âncoras, nenhuma faceta não âncora): 4/4" in texto_sem
                and "lacuna (todas as âncoras, nenhuma faceta não âncora): 2/4"
                not in texto_sem, texto_sem[-300:])

        # Entrada só com facetas preenchidas conta como classificada em
        # `[[fora_da_amostra]]` e no relato das chaves que saíram da perda; a lista de
        # termos, sozinha, é sugestão e não conta.
        so_lista = {"elegivel": "", "nota": "", "facetas": {fid: ["termo"] for fid in ids}}
        g.testa("lista de termos sozinha não conta como classificação; booleano conta",
                not S.tem_classificacao(so_lista)
                and S.tem_classificacao({"elegivel": "", "nota": "",
                                         "facetas": {ids[0]: True}}),
                str(so_lista))
        _, classificadas_lista, total_lista, _, _ = S.conta_lacuna(b, [so_lista])
        g.testa("faceta com lista de termos não entra no denominador da lacuna",
                classificadas_lista == 0 and total_lista == 1,
                f"{classificadas_lista}/{total_lista}")
        fora_facetas = S.guarda_fora_da_amostra(
            {"k": {"elegivel": "", "nota": "", "facetas": {ids[0]: True}}}, {},
            set(), {"k": {"titulo": "t", "ano": 2020, "doi": "10.0000/f"}})
        g.testa("entrada só com `facetas` preenchidas conta como classificada e vai a "
                "`[[fora_da_amostra]]`",
                len(fora_facetas) == 1 and fora_facetas[0]["facetas"] == {ids[0]: True},
                str(fora_facetas))
        g.testa("entrada só com a sugestão de termos não vai a `[[fora_da_amostra]]`",
                not S.guarda_fora_da_amostra(
                    {"k": so_lista}, {}, set(),
                    {"k": {"titulo": "t", "ano": 2020, "doi": "10.0000/f"}}),
                "a sugestão foi tratada como classificação")
        saida_relato = io.StringIO()
        with contextlib.redirect_stdout(saida_relato):
            S.relata_descartadas(
                {"k": {"elegivel": "", "nota": "", "facetas": {ids[0]: True}}}, set(), "arq")
        g.testa("entrada só com `facetas` preenchidas é relatada ao sair da perda, com as "
                "facetas",
                "k" in saida_relato.getvalue() and "facetas" in saida_relato.getvalue(),
                saida_relato.getvalue()[-160:])

        fora_chave = chave_dedup({"doi": "10.0000/sim.fora", "titulo": "fora da perda"})
        dado_fora = le(rel)
        dado_fora["amostra"].append({"elegivel": "yes",
                                     "nota": "nota fora", "titulo": "fora da perda",
                                     "ano": 2020, "doi": "10.0000/sim.fora"})
        rel.write_text(S.texto_sensibilidade(sigla, dado_fora["amostra"], link=f"leitura_sensibilidade_{sigla.lower()}.md"), encoding="utf-8")
        cod, texto, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
        g.testa("chave classificada fora da perda nova: relatada com a classificação e "
                "retirada do arquivo",
                cod == Saida.OK
                and (f"{fora_chave}: elegivel = 'yes', facetas = {{}}, "
                     f"nota = 'nota fora'") in texto
                and "1 chave(s) classificada(s)" in texto
                and fora_chave not in rel.read_text(encoding="utf-8")
                and rel.read_bytes() == classificado, f"{cod.name} {texto[-240:]}")
        dado_fora = le(classificado)
        dado_fora["amostra"].append({"elegivel": "yes",
                                     "nota": "", "titulo": "fora da perda", "ano": 2020,
                                     "doi": "10.0000/sim.fora"})
        rel.write_text(S.texto_sensibilidade(sigla, dado_fora["amostra"], link=f"leitura_sensibilidade_{sigla.lower()}.md"), encoding="utf-8")
        original = S.relata_descartadas
        S.relata_descartadas = lambda *a: []
        try:
            _, texto, _ = _roda_analise(lambda: sensibilidade(bx, sigla))
        finally:
            S.relata_descartadas = original
        g.testa("com o relato desligado, a chave descartada não é nomeada (o caso falharia)",
                fora_chave not in texto, texto[-200:])
        rel.write_bytes(classificado)

        # A perda cresce, o passo da seleção muda e uma chave classificada deixa a amostra
        # sem deixar a perda: a classificação vai a `[[fora_da_amostra]]` e volta com a chave.
        id_geral = hashlib.sha256(
            f"{b.bd_de[sigla]}/{ident(I_EX, 1)}".encode()).hexdigest()[:12]
        geral_cache = cfg.caminho("temporarios.execucoes") / sigla / f"{id_geral}.ris"
        geral_antes = geral_cache.read_bytes()

        def conta_da_geral(n):
            """A contagem do registro da geral acompanha a exportação regravada: `coleta` reconfere. A
            busca `bx` é refeita sobre o registro em memória."""
            nonlocal bx
            for base in registro["bases"].values():
                for e in base["execucoes"]:
                    if e["id"] == ident(I_EX, 1):
                        e["registros_lidos"] = n
            bx = Busca(com_registro(_contexto_copia(ctx, cfg), registro).com_zotero(None))

        extras = [(f"Registro extra {i:03d}", 2020, f"10.0000/sim.x{i:03d}", "", "")
                  for i in range(1, 103)]
        geral_cache.write_text(_ris_sim(executados + extras + perdidos), encoding="utf-8")
        conta_da_geral(len(executados) + len(extras) + len(perdidos))
        chaves = [chave_dedup({"doi": d, "titulo": t}) for t, _, d, _, _ in perdidos]
        cod, texto, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
        crescido = le(rel)
        na_amostra = {chave_da_entrada(x) for x in crescido["amostra"]}
        na_fora = {chave_da_entrada(x): x["elegivel"] for x in crescido.get("fora_da_amostra", [])}
        g.testa("perda maior: chave classificada que deixou a amostra sem deixar a perda vai "
                "a `[[fora_da_amostra]]`",
                cod == Saida.OK and chaves[0] not in na_amostra and chaves[2] not in na_amostra
                and na_fora.get(chaves[0]) == "yes" and na_fora.get(chaves[2]) == "yes"
                and chaves[1] in na_amostra and chaves[3] in na_amostra,
                f"amostra {sorted(na_amostra)[:3]}, fora {na_fora}")
        g.testa("a saída nomeia as chaves guardadas em `[[fora_da_amostra]]`",
                "fora_da_amostra" in texto and chaves[0] in texto and chaves[2] in texto,
                texto[-240:])
        g.testa("a perda completa em tmp acompanha o crescimento",
                len(_linhas_csv(perda_csv)) == 106, f"{len(_linhas_csv(perda_csv))} linhas")
        fora_bytes = rel.read_bytes()
        original = S.guarda_fora_da_amostra
        S.guarda_fora_da_amostra = lambda *a: []
        try:
            _roda_analise(lambda: sensibilidade(bx, sigla))
        finally:
            S.guarda_fora_da_amostra = original
        sem_guarda = le(rel)
        g.testa("com a guarda fora da amostra desligada, a classificação se perde (o caso "
                "falharia)",
                not sem_guarda.get("fora_da_amostra")
                and chaves[0] not in {chave_da_entrada(x) for x in sem_guarda["amostra"]},
                str(sem_guarda)[:160])
        rel.write_bytes(fora_bytes)
        geral_cache.write_bytes(geral_antes)
        conta_da_geral(len(executados) + len(perdidos))
        _roda_analise(lambda: sensibilidade(bx, sigla))
        voltou = le(rel)
        voltaram = {chave_da_entrada(x): x["elegivel"] for x in voltou["amostra"]}
        g.testa("chave que volta à amostra traz a classificação de `[[fora_da_amostra]]`",
                voltaram.get(chaves[0]) == "yes" and voltaram.get(chaves[2]) == "yes"
                and not voltou.get("fora_da_amostra"), str(voltou.get("fora_da_amostra")))

        # A seleção da amostra não usa a ordem de leitura: trocar as sementes não muda o
        # conjunto de chaves. O caso falha se a seleção passar a usar a semelhança.
        outra = pasta / "selecao"
        dado2 = cfg.com("busca.amostra_sensibilidade", 2)
        copia_da_entidade(dado2, "execucao", outra / "execucao")
        cfg2 = Configuracao(dado2, cfg.arquivo)
        bx2 = Busca(com_registro(_contexto_copia(ctx, cfg2), registro).com_zotero(None))
        rel2 = cfg2.execucao("sensibilidade", base=sigla)
        _roda_analise(lambda: sensibilidade(bx2, sigla))
        conjunto_a = {chave_da_entrada(x) for x in le(rel2)["amostra"]}
        copia_b = copy.deepcopy(copia_sementes)
        copia_b["itens"][0]["data"]["title"] = "zzqdelta"
        cfg2.caminho("temporarios.zotero").write_text(json.dumps(copia_b), encoding="utf-8")
        _roda_analise(lambda: sensibilidade(bx2, sigla))
        conjunto_b = {chave_da_entrada(x) for x in le(rel2)["amostra"]}
        g.testa("trocar as sementes não muda o conjunto de chaves da amostra; só a ordem",
                conjunto_a == conjunto_b and len(conjunto_a) == 2,
                f"{sorted(conjunto_a)} × {sorted(conjunto_b)}")
        cfg2.caminho("temporarios.zotero").write_text(json.dumps(copia_sementes),
                                                encoding="utf-8")
        registros_perdidos = [{"titulo": t, "ano": a, "doi": d, "palavras_chave": kw,
                               "resumo": res} for t, a, d, kw, res in perdidos]
        ordem_a, _ = S.ordem_de_leitura(
            registros_perdidos, ZP.le_copia(cfg2.caminho("temporarios.zotero")))
        original = S.amostra_sistematica
        S.amostra_sistematica = lambda _o, passo: {
            chave_dedup(r) for i, (r, _) in enumerate(ordem_a) if i % passo == 0}
        try:
            _roda_analise(lambda: sensibilidade(bx2, sigla))
        finally:
            S.amostra_sistematica = original
        conjunto_falha = {chave_da_entrada(x) for x in le(rel2)["amostra"]}
        g.testa("com a seleção pela semelhança, trocar as sementes mudaria o conjunto (o caso "
                "falharia)",
                conjunto_falha != conjunto_b, f"{sorted(conjunto_falha)} × "
                                             f"{sorted(conjunto_b)}")

        # Sem o instantâneo no modo `--copia`: DADOS, sem amostra gravada.
        dado3 = cfg.com("temporarios.zotero", str(cfg.caminho("temporarios.pasta")
                                           / "zotero_ausente.json"))
        copia_da_entidade(dado3, "execucao", pasta / "execucao_sem_sementes")
        cfg3 = Configuracao(dado3, cfg.arquivo)
        rel3 = cfg3.execucao("sensibilidade", base=sigla)
        rel3.unlink(missing_ok=True)
        cod, texto, erro = _roda_analise(
            lambda: sensibilidade(Busca(com_registro(_contexto_copia(ctx, cfg3), registro).com_zotero(None)),
                                      sigla))
        g.testa("sem o instantâneo, `--copia` sai com DADOS, nomeia `sementes sincronizar "
                "--gravar` e não grava a amostra",
                cod == Saida.DADOS and Z_CMD in erro and not rel3.exists(),
                f"{cod.name} {erro[:80]}")

        # Concordância só com a amostra inteira classificada; incompleta diz quanto falta.
        cod, texto, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
        g.testa("amostra completa: AUC, elegíveis por terço, tamanho e declaração do que mede",
                cod == Saida.OK and "AUC da ordem de leitura" in texto
                and "elegíveis por terço" in texto and "amostra de 4 registros" in texto
                and "não a elegibilidade" in texto, f"{cod.name} {texto[-240:]}")
        dado_i = le(rel)
        dado_i["amostra"][0]["elegivel"] = ""
        rel.write_text(S.texto_sensibilidade(sigla, dado_i["amostra"], link=f"leitura_sensibilidade_{sigla.lower()}.md"), encoding="utf-8")
        cod, texto, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
        g.testa("amostra incompleta: sem concordância e com quantas entradas faltam",
                "concordância não relatada" in texto and "faltam 1 de 4" in texto
                and "AUC" not in texto, f"{cod.name} {texto[-200:]}")
        rel.write_bytes(classificado)

        # Amostra inteira numa só classe: a AUC é indefinida, e não 0,00, que sugeriria a
        # ordem invertida.
        dado_u = le(classificado)
        for x in dado_u["amostra"]:
            x["elegivel"] = "yes"
            x["facetas"] = {fid: True for fid in ids}
        rel.write_text(S.texto_sensibilidade(sigla, dado_u["amostra"], link=f"leitura_sensibilidade_{sigla.lower()}.md"), encoding="utf-8")
        cod, texto, erro = _roda_analise(lambda: sensibilidade(bx, sigla))
        g.testa("amostra de uma só classe: AUC não definida, e não 0,00",
                cod == Saida.OK and "AUC da ordem de leitura" in texto
                and "não definida" in texto and "0.00" not in texto,
                f"{cod.name} {texto[-200:]}")
        rel.write_bytes(classificado)

        # Arquivo só fora de `[execucao] sensibilidade`: a simulação não o lê.
        outra_pasta = pasta / "fora_da_chave"
        outra_pasta.mkdir(parents=True, exist_ok=True)
        (outra_pasta / rel.name).write_bytes(classificado)
        rel.unlink()
        cod, _, erro = _roda_analise(lambda: diagnostica(Busca(com_registro(ctx.com_config(cfg), registro)), sigla))
        g.testa("arquivo de sensibilidade só fora do lugar da chave: `sensibilidade diagnosticar` "
                "sai com DADOS, nomeando o caminho de `[execucao] sensibilidade`",
                cod == Saida.DADOS and str(rel.name) in erro
                and "[execucao] sensibilidade" in erro, f"{cod.name} {erro[:140]}")
        rel.write_bytes(classificado)

        # Geral não registrada: a análise exige a execução da geral e nomeia a que falta.
        registro_sem_geral = copy.deepcopy(registro)
        execucoes = registro_sem_geral["bases"][b.bd_de[sigla]]["execucoes"]
        registro_sem_geral["bases"][b.bd_de[sigla]]["execucoes"] = [
            e for e in execucoes if e["expressao"] != b.geral]
        cx5 = com_registro(ctx.com_config(cfg), registro_sem_geral)
        cod, _, erro = _roda_analise(lambda: diagnostica(Busca(cx5), sigla))
        g.testa("geral não registrada: `indicadores diagnosticar --sensibilidade` sai com DADOS, "
                "nomeando a geral e a base",
                cod == Saida.DADOS and b.geral in erro and sigla in erro,
                f"{cod.name} {erro[:160]}")
        # Sem complementar: não há restrição nem perda, e a análise sai com DADOS antes de
        # ler a amostra.
        sem_compl = Busca(com_registro(ctx.com_config(cfg), registro))
        sem_compl.complementares = []
        cod, _, erro = _roda_analise(lambda: diagnostica(sem_compl, sigla))
        cod_m, _, erro_m = _roda_analise(lambda: sensibilidade(sem_compl, sigla))
        g.testa("protocolo sem complementar: diagnóstico e medida saem com DADOS, dizendo que "
                "sem complementar não há restrição nem perda",
                cod == Saida.DADOS and cod_m == Saida.DADOS
                and "sem complementar" in erro and "sem complementar" in erro_m,
                f"{cod.name}/{cod_m.name} {erro[:120]}")

        # STRX na análise de sensibilidade: o grupo `excluidos` entra no vocabulário e o
        # casamento o reconhece, mas a análise não o exibe como faceta, não o usa como
        # faceta não âncora para excluir candidato e mantém o relato e a sugestão iguais aos
        # de antes. Sem STRX, o resultado é o mesmo.
        termo_ex = "zzexcircle term"
        forma_ex = "zzexcircle terms"
        cx_x, _ = contexto_com_exclusao_e_negacao(
            ctx, termo=termo_ex, contagem="irregular", formas=(forma_ex,))
        bx_x0, sigla_x, motivos_x = _base_que_compoe(cx_x)
        # O cenário sem STRX é construído, e não suposto do projeto.
        from .dado_protocolo import sem_exclusao                      # noqa: PLC0415
        b_x0, sigla_0, motivos_0 = _base_que_compoe(sem_exclusao(ctx))
        if sigla_x is None or sigla_0 is None or sigla_x != sigla_0:
            g.nao_executa("STRX na sensibilidade: nenhuma base comum legível — "
                          + "; ".join(motivos_x + motivos_0), quantos=4)
        else:
            vocab_x = carrega_facetas(bx_x0, [sigla_x])[sigla_x]
            vocab_n = carrega_facetas(b_x0, [sigla_x])[sigla_x]
            ids_x = [f["id"] for f in bx_x0.d["facetas"]]
            fid_proto = next((fid for fid in ids_x
                              if any("*" not in t for t in
                                     vocab_x.get(fid, {}).get("termos", []))), None)
            if (FACETA_EXCLUIDOS not in vocab_x
                    or FACETA_EXCLUIDOS in vocab_n or fid_proto is None):
                g.nao_executa("STRX na sensibilidade: vocabulário sem o grupo `excluidos` "
                              "ou sem termo de faceta do protocolo", quantos=4)
            else:
                t_proto = next(t for t in vocab_x[fid_proto]["termos"] if "*" not in t)
                executados_x = [
                    ("Registro da geral E1 do ensaio STRX", 2020,
                     "10.0000/simx.e1", "", "")]
                perdidos_x = [
                    (f"Zulu: registro perdido L1 com {t_proto}", 2020,
                     "10.0000/simx.l1", termo_ex, ""),
                    ("Yankee: registro perdido L2", 2021, "10.0000/simx.l2",
                     "zzotherterm", ""),
                    ("Xray: registro perdido L3", 2022, "10.0000/simx.l3",
                     "zzotherterm", ""),
                ]

                def cenario_sens(cx_base, b_base, rotulo):
                    p = pasta / f"strx_analise_{rotulo}"
                    p.mkdir(parents=True, exist_ok=True)
                    (p / "geral.ris").write_text(_ris_sim(executados_x + perdidos_x),
                                                 encoding="utf-8")
                    registro_ = {"bases": {b_base.bd_de[sigla_x]: {
                        "base": sigla_x, "execucoes": [
                            {"id": ident(I_EX, 1), "expressao": b_base.geral,
                             "arquivo": str(p / "geral.ris"),
                             "registros_lidos": len(executados_x) + len(perdidos_x),
                             "status": "valida"}]}}}
                    cfg_ = _em_cache(cx_base, registro_, p)
                    rel_ = cfg_.execucao("sensibilidade", base=sigla_x)
                    rel_.parent.mkdir(parents=True, exist_ok=True)
                    entradas_ = [{"doi": d, "titulo": t, "ano": a,
                                  "palavras_chave": kw, "elegivel": el,
                                  "facetas": {}, "nota": ""}
                                 for (t, a, d, kw, _r), el in
                                 zip(perdidos_x, ("yes", "yes", "no"))]
                    rel_.write_text(S.texto_sensibilidade(
                        sigla_x, entradas_,
                        link=f"leitura_sensibilidade_{sigla_x.lower()}.md"),
                        encoding="utf-8")
                    bx_ = Busca(com_registro(
                        _contexto_copia(cx_base, cfg_), registro_).com_zotero(None))
                    return cfg_, rel_, bx_

                from ..adaptadores import gera_base                     # noqa: PLC0415
                proc_x = gera_base(cx_x, cx_x.protocolo(), sigla_x)[2]
                cx_x = cx_x.com_procedimentos({sigla_x: proc_x})
                cfg_c, rel_c, bx_c = cenario_sens(cx_x, bx_x0, "com")
                cfg_s, rel_s, bx_s = cenario_sens(ctx, b_x0, "sem")
                g.testa("STRX: o grupo `excluidos` no vocabulário reconhece o termo "
                        "excluído inclusive no plural; sem STRX o grupo não existe",
                        FACETA_EXCLUIDOS in facetas_atingidas(
                            {"titulo": "", "resumo": "", "palavras_chave": termo_ex,
                             "base": sigla_x}, {sigla_x: vocab_x})
                        and FACETA_EXCLUIDOS in facetas_atingidas(
                            {"titulo": "", "resumo": "", "palavras_chave": forma_ex,
                             "base": sigla_x}, {sigla_x: vocab_x})
                        and FACETA_EXCLUIDOS not in facetas_atingidas(
                            {"titulo": "", "resumo": "", "palavras_chave": termo_ex,
                             "base": sigla_x}, {sigla_x: vocab_n}),
                        str(vocab_x.get(FACETA_EXCLUIDOS)))
                cod_c, txt_c, err_c = _roda_analise(
                    lambda: diagnostica(bx_c, sigla_x))
                cod_s, txt_s, err_s = _roda_analise(
                    lambda: diagnostica(bx_s, sigla_x))
                cand_c = _linhas_csv(cfg_c.saida("candidatos", base=sigla_x))
                cand_s = _linhas_csv(cfg_s.saida("candidatos", base=sigla_x))
                secao = lambda t: (t.split("CASAMENTO LOCAL NA AMOSTRA", 1)[-1]
                                   .split("TERMOS CANDIDATOS", 1)[0])
                termo_norm = normaliza(termo_ex)
                g.testa("STRX na sensibilidade: a análise não exibe `excluidos`, o termo "
                        "excluído não é faceta não âncora que exclua candidato e a seção da "
                        "amostra e os candidatos são os de antes",
                        cod_c == Saida.OK and cod_s == Saida.OK
                        and FACETA_EXCLUIDOS not in txt_c
                        and any(x["termo"] == termo_norm for x in cand_c)
                        and secao(txt_c) == secao(txt_s)
                        and cand_c == cand_s,
                        f"{cod_c.name}/{cod_s.name} {err_c[:80]} {err_s[:80]} "
                        f"{[x['termo'] for x in cand_c[:4]]}")

                nao_x = next((f["id"] for f in bx_x0.d["facetas"]
                              if f["id"] not in bx_x0.ancoras), None)
                if nao_x is None:
                    g.nao_executa("STRX na simulação: base sem faceta não âncora", quantos=1)
                else:
                    cs, ts, es = _roda_analise(
                        lambda: simula_base(bx_c, sigla_x, [(nao_x, termo_ex)]))
                    cs0, ts0, es0 = _roda_analise(
                        lambda: simula_base(bx_s, sigla_x, [(nao_x, termo_ex)]))
                    g.testa("STRX na simulação da restrição: o relato é OK, não menciona "
                            "`excluidos` e é igual ao de antes",
                            cs == Saida.OK and cs0 == Saida.OK and ts == ts0
                            and FACETA_EXCLUIDOS not in ts,
                            f"{cs.name}/{cs0.name} {es[:80]} {es0[:80]} "
                            f"{ts[-160:]} × {ts0[-160:]}")

                inc = {"doi": "10.0000/simx.l1", "titulo": perdidos_x[0][0],
                       "ano": 2020, "palavras_chave": termo_ex, "elegivel": "",
                       "facetas": {}, "nota": ""}
                sugestoes = {}
                for rotulo, cfg_, rel_, bx_ in (("com", cfg_c, rel_c, bx_c),
                                                ("sem", cfg_s, rel_s, bx_s)):
                    rel_.write_text(S.texto_sensibilidade(
                        sigla_x, [inc],
                        link=f"leitura_sensibilidade_{sigla_x.lower()}.md"),
                        encoding="utf-8")
                    codigo, _, err_ = _roda_analise(
                        lambda: sensibilidade(bx_, sigla_x))
                    texto_rel = rel_.read_text(encoding="utf-8")
                    dado_rel = tomllib.loads(texto_rel)
                    sugestoes[rotulo] = (
                        codigo, err_,
                        next((x for x in dado_rel["amostra"]
                              if x.get("titulo") == perdidos_x[0][0]), {}),
                        texto_rel)
                cod_c2, err_c2, ent_c, raw_c = sugestoes["com"]
                cod_s2, err_s2, ent_s, raw_s = sugestoes["sem"]
                fac_c = ent_c.get("facetas") or {}
                fac_s = ent_s.get("facetas") or {}
                g.testa("STRX na sugestão da amostra: a faceta `excluidos` não é sugerida "
                        "nem gravada, e as facetas sugeridas são as mesmas de antes",
                        cod_c2 == Saida.OK and cod_s2 == Saida.OK
                        and "facetas.excluidos" not in raw_c
                        and FACETA_EXCLUIDOS not in fac_c
                        and fid_proto in fac_c and fac_c.get(fid_proto)
                        and fac_c == fac_s,
                        f"{cod_c2.name}/{cod_s2.name} {err_c2[:80]} {err_s2[:80]} "
                        f"{fac_c!r} × {fac_s!r}")

@contextlib.contextmanager
def _sem_zotero(chamadas, *buscas):
    """O Zotero das `buscas` registra o uso e falha: todo acesso ao cliente fica em `chamadas`,
    e o caso prova que a análise não consulta o Zotero."""
    antes = [b.ctx for b in buscas]
    for b in buscas:
        b.ctx = b.ctx.com_integracoes(zotero=EspiaoZotero(chamadas.append))
    try:
        yield
    finally:
        for b, ctx in zip(buscas, antes):
            b.ctx = ctx


class _SemResposta:
    """O Zotero que registra o uso e falha com `FonteExterna`, como a falha de rede: a análise
    consulta o Zotero uma vez e, sem resposta, a cópia presente é usada não verificada e a
    ausente fica indisponível, sem novo pedido (a falta é guardada no contexto). `via` e
    `chave` são atributos de classe porque a conferência os lê sem pedido."""

    via, chave = "web", None

    def __init__(self, registra):
        self._registra = registra

    def __getattr__(self, nome):
        self._registra(f"zotero.{nome}")
        raise FonteExterna(f"o Zotero não respondeu ({nome})")


def exportacao_do_cache(ctx, g):
    """Execução registrada com `identificador`: a exportação é lida do cache em
    `[temporarios] execucoes`, pelo ponto único de resolução. Cache vazio: a leitura consulta o
    Zotero uma única vez (a falha de resposta fica guardada), prossegue sem DADOS, registra a
    execução com a baixa explícita e indica a obtenção do Zotero; a conferência
    (`dados validar`) não reprova por cache ausente; com o arquivo no cache, a mesma derivação
    passa e não repete o pedido (controle)."""
    b, sigla, motivos = _base_que_compoe(ctx)
    if sigla is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(motivos),
                      quantos=5)
        return
    if not b.complementares:
        g.nao_executa("o protocolo não declara complementar", quantos=5)
        return
    bd = b.bd_de[sigla]
    executados = [(f"Registro sintetico {k} do cache no autoteste", b.ano_min,
                   f"10.0000/autoteste.cache.{k}") for k in (1, 2)]
    ids = {ident(I_EX, 1): "a1b2c3d4e5f6", ident(I_EX, 2): "f6e5d4c3b2a1"}
    with tempfile.TemporaryDirectory() as tmp:
        pasta = pathlib.Path(tmp)
        registro = {"bases": {x["id"]: {"base": x["sigla"], "execucoes": []}
                              for x in b.d["bases"]}}
        registro["bases"][bd]["execucoes"] = [
            {"id": ident(I_EX, 1), "expressao": b.geral, "identificador": ids[ident(I_EX, 1)],
             "texto": _texto_vigente(ctx, sigla, b.geral),
             "filtros": {"ano": str(b.ano_min)}, "data_hora": "2026-01-01T00:00",
             "retorno": len(executados), "registros_lidos": len(executados),
             "colecao_zotero": "COL1", "duplicatas_removidas": 0, "duplicatas": [],
             "status": "valida", "estado": "ativa"},
            {"id": ident(I_EX, 2), "expressao": b.complementares[0], "identificador": ids[ident(I_EX, 2)],
             "texto": _texto_vigente(ctx, sigla, b.complementares[0]),
             "filtros": {"ano": str(b.ano_min)}, "data_hora": "2026-01-01T00:00",
             "retorno": len(executados), "registros_lidos": len(executados),
             "colecao_zotero": "COL2", "duplicatas_removidas": 0, "duplicatas": [],
             "status": "valida", "estado": "ativa"}]
        dado = copy.deepcopy(ctx.config.dado)
        copia_da_entidade(dado, "execucao", pasta / "execucao")
        temporarios_em(dado, pasta / "tmp")
        cfg = Configuracao(dado, ctx.config.arquivo)
        cx = com_registro(ctx.com_config(cfg), registro)
        bx = Busca(cx)
        chamadas = []
        # O spy fica no contexto por atribuição (fora de qualquer `with`): `com_integracoes`
        # copia o contexto, e a falta de resposta guardada nele precisa valer para os dois
        # trechos seguintes, inclusive o controle.
        bx.ctx = bx.ctx.com_integracoes(zotero=_SemResposta(chamadas.append))
        cod_d, texto_d, erro_d = _roda_analise(lambda: derivar(bx))
        cod_s, texto_s, erro_s = _roda_analise(lambda: sensibilidade(bx, sigla))
        arquivos = {x["id"]: {"execucoes": (registro["bases"].get(x["id"])
                                            or {}).get("execucoes", [])}
                    for x in b.d["bases"]}
        problemas = problemas_registro(cx, arquivos, b.d["bases"])
        esperado = cfg.caminho("temporarios.execucoes") / sigla / f"{ids[ident(I_EX, 1)]}.ris"
        comando_ex1 = (f"python3 -m rsl buscas obter --base {sigla} --expressao "
                       f"{b.geral} --execucao {ident(I_EX, 1)}")
        g.testa("cache vazio: `expressoes derivar` prossegue sem DADOS, registra a execução "
                "com a baixa explícita e indica a reobtenção com o comando montado",
                cod_d == Saida.OK and f"{bd}/{ident(I_EX, 1)}" in texto_d
                and comando_ex1 in texto_d and esperado.name in texto_d,
                f"{cod_d.name} {texto_d[-200:]}")
        g.testa("cache vazio: `sensibilidade medir` prossegue com o que há e indica a "
                "reobtenção com o comando montado",
                cod_s == Saida.OK and "ausente no cache" in texto_s
                and comando_ex1 in texto_s, f"{cod_s.name} {texto_s[-160:]}")
        g.testa("cache vazio: `dados validar` não reprova por cache ausente (a conferência não "
                "exige o cache; a leitura recupera)",
                not any(f"{bd}/{ident(I_EX, 1)}" in x and "buscas obter" in x for x in problemas),
                f"{problemas[:1]}")
        g.testa("cache vazio: um único pedido ao Zotero (a primeira falta sem resposta fica "
                "guardada e a leitura não repete o pedido)",
                len(chamadas) == 1, f"{chamadas[:2]}")
        prova = []
        with _sem_zotero(prova, bx):
            try:
                bx.ctx.integracoes.zotero().via
            except AssertionError:
                pass
        g.testa("o detector registra o acesso ao cliente do Zotero (sem isso, o caso acima "
                "nada provaria)", bool(prova), "nada registrado")
        esperado.parent.mkdir(parents=True)
        esperado.write_text(_ris(executados), encoding="utf-8")
        (esperado.parent / f"{ids[ident(I_EX, 2)]}.ris").write_text(_ris(executados),
                                                           encoding="utf-8")
        antes = len(chamadas)
        cod_c, saida_c, erro_c = _roda_analise(lambda: derivar(bx))
        g.testa("controle: com a exportação no cache (<execucoes>/<sigla>/<identificador>.ris)"
                ", a mesma derivação lê os registros, sem novo pedido ao Zotero",
                cod_c == Saida.OK and len(chamadas) == antes
                and f"{len(executados)} registros" in saida_c, f"{cod_c.name} {erro_c[:160]}")


def leitor_ris(ctx, g):
    """Leitura RIS do original da base e da reexportação do Zotero: BOM inicial, autores em
    `A1`, título dos anais em `C3`, só o primeiro `DO` e o tipo na forma canônica. Cada caso
    tem o controle que mostra o que o defeito faria."""
    bom = "\ufeffTY  - JOUR\nTI  - Primeiro registro com BOM\nER  - \n"
    r = le_ris(bom)
    g.testa("BOM inicial: o TY do primeiro registro é lido",
            len(r) == 1 and r[0]["tipo"] == "JOUR", f"{r[:1]}")
    g.testa("controle do BOM: sem retirá-lo, a expressão das tags não casaria a primeira linha",
            re.match(r"^([A-Z][A-Z0-9])\s+-\s?(.*)$", bom.splitlines()[0]) is None
            and re.match(r"^([A-Z][A-Z0-9])\s+-\s?(.*)$",
                         bom.lstrip("\ufeff").splitlines()[0]) is not None,
            "a primeira linha casaria mesmo com o BOM")
    r = le_ris("TY  - CHAP\nAU  - Eybers, OO\nA1  - Muller, A\nTI  - Capítulo\n"
               "T2  - Livro\nDO  - 10.1/a.ch1\nDO  - 10.1/a\nER  - \n")[0]
    g.testa("`A1` entra nos autores, depois de `AU`",
            r["autores"] == f"Eybers, OO{SEPARADOR_VALORES}Muller, A", r["autores"])
    g.testa("só o primeiro `DO` vale, e a chave de deduplicação sai dele",
            r["doi"] == "10.1/a.ch1" and chave_dedup(r) == "doi:10.1/a.ch1", r["doi"])
    conf = le_ris("TY  - CONF\nTI  - Trabalho\nC3  - Anais do Autoteste\nER  - \n")[0]
    g.testa("`C3` (título dos anais na exportação do Zotero) é a fonte",
            conf["fonte"] == "Anais do Autoteste", conf["fonte"])
    tipos = {x: le_ris(f"TY  - {x}\nTI  - T\nER  - \n")[0]["tipo"]
             for x in ("CPAPER", "CONF", "CHAP", "label.ris.referenceType.BOOK_CHAPTER", "JOUR")}
    g.testa("tipo canônico: CONF = CPAPER, rótulo de capítulo da Scopus = CHAP, JOUR intacto",
            tipos == {"CPAPER": "CPAPER", "CONF": "CPAPER", "CHAP": "CHAP",
                      "label.ris.referenceType.BOOK_CHAPTER": "CHAP", "JOUR": "JOUR"}
            and set(TIPOS_RIS.values()) <= {"CPAPER", "CHAP"}, f"{tipos}")

    # Memo da exportação: caminho, tamanho e mtime na chave; reescrever o arquivo muda o
    # tamanho e a leitura nova aparece. Sem memo, a leitura é sempre nova.
    with tempfile.TemporaryDirectory() as tmp:
        caminho = pathlib.Path(tmp) / "lidos.ris"
        caminho.write_text(_ris([("Um", 2020, "10.0000/autoteste.um")]), encoding="utf-8")
        memo = Memo()
        antes = le_arquivo(caminho, memo=memo)
        caminho.write_text(_ris([("Um", 2020, "10.0000/autoteste.um"),
                                 ("Dois", 2021, "10.0000/autoteste.dois")]),
                           encoding="utf-8")
        depois = le_arquivo(caminho, memo=memo)
        g.testa("memo da exportação: reescrever o arquivo muda o resultado",
                len(antes) == 1 and len(depois) == 2, f"{len(antes)} × {len(depois)}")
        g.testa("memo da exportação: sem memo, a leitura é sempre nova",
                len(le_arquivo(caminho)) == 2, f"{len(le_arquivo(caminho))}")


_NBIB = ("OWN - ERIC\r\nTI  - Registro sintetico do ERIC\r\nAU  - Autora Um\r\n"
         + "".join(f"OT  - Descritor {k}\r\n" for k in range(10))
         + "JT  - Revista do Autoteste\r\nSO  - v31 n10 p1-2 2023\r\n"
         "AID - http://dx.doi.org/10.1080/10494820.2022.2039947\r\nOID - EJ1406645\r\n"
         "DP  - 2023\r\nAB  - Resumo da primeira linha\r\n      e da continuacao\r\n"
         "LA  - English\r\nPT  - Reports - Research\r\nPT  - Journal Articles\r\n\r\n"
         "OWN - ERIC\r\nTI  - Relatorio sintetico do ERIC\r\nDP  - 2021\r\n"
         "AID - ED612345\r\nPT  - Reports - Descriptive\r\n\r\n"
         "OWN - ERIC\r\nAB  - Registro sem titulo\r\n")


def leitor_nbib(ctx, g):
    """Leitura MEDLINE (`.nbib`) do ERIC: campos pelo mapa das tags, CRLF, continuação,
    tipo canônico com o artigo prioritário, registro sem título fora; e a conferência do
    retorno de `buscas importar` sobre o arquivo, com o controle do despacho pela extensão."""
    regs = le_nbib(_NBIB)
    r = regs[0] if regs else {}
    g.testa("nbib: registro com CRLF lido com título, dez palavras-chave, ano, DOI sem "
            "prefixo, identificador e tipo JOUR",
            len(regs) == 2 and r["titulo"] == "Registro sintetico do ERIC"
            and r["palavras_chave"].split(SEPARADOR_VALORES)
            == [f"Descritor {k}" for k in range(10)]
            and r["ano"] == "2023" and r["doi"] == "10.1080/10494820.2022.2039947"
            and r["id_base"] == "EJ1406645" and r["tipo"] == "JOUR"
            and r["fonte"] == "Revista do Autoteste" and r["idioma"] == "English",
            f"{regs[:1]}")
    g.testa("nbib: valor continuado em linha indentada se une com espaço",
            r.get("resumo") == "Resumo da primeira linha e da continuacao", r.get("resumo"))
    rel = regs[1] if len(regs) > 1 else {}
    g.testa("nbib: relatório sem artigo sai RPRT, e o AID que não é DOI não conta",
            rel.get("tipo") == "RPRT" and rel.get("doi") == "", f"{rel}")
    anos = [x["ano"] for x in le_nbib(
        "OWN - ERIC\nTI  - A\nDP  - e12809 2024\n\nOWN - ERIC\nTI  - B\n"
        "DP  - Article 1263006 2017\n\nOWN - ERIC\nTI  - C\nDP  - 0\n")]
    g.testa("nbib: o ano é o último de quatro dígitos do DP, depois do número do artigo, e "
            "vazio sem ano",
            anos == ["2024", "2017", ""], f"{anos}")
    g.testa("controle do ano: os quatro primeiros dígitos dariam o número do artigo",
            re.search(r"\d{4}", "e12809 2024").group(0) == "1280", "a regra antiga daria o ano")
    b = Busca(ctx)
    sigla = b.d["bases"][0]["sigla"]
    with tempfile.TemporaryDirectory() as tmp:
        arq = pathlib.Path(tmp) / "eric_4b.nbib"
        arq.write_bytes(_NBIB.encode("utf-8"))
        como_ris = pathlib.Path(tmp) / "eric_4b.ris"
        como_ris.write_bytes(_NBIB.encode("utf-8"))
        g.testa("controle do despacho: o mesmo conteúdo lido como RIS não dá os dois "
                "registros (o caso falharia sem o despacho do `.nbib`)",
                len(le_arquivo(arq)) == 2 and len(le_arquivo(como_ris)) != 2,
                f"{len(le_arquivo(arq))} × {len(le_arquivo(como_ris))}")

        def prepara(retorno):
            try:
                return E.prepara(b, sigla, b.geral, arq, retorno,
                                 data_hora="2026-01-01T10:00:00-03:00",
                                 filtros={"ano": "2017-2026"}), ""
            except Exception as e:                                   # noqa: BLE001
                return None, str(e)
        aceita, erro = prepara(2)
        recusa, erro_div = prepara(3)
        g.testa(f"nbib: `buscas importar` confere o retorno contra os registros lidos "
                f"[{sigla}]",
                aceita is not None and aceita["lidos"] == 2 and aceita["status"] == "valida"
                and recusa is None and "declarou 3 registros" in erro_div,
                f"{erro[:160]} | {erro_div[:160]}")


def identificador(ctx, g):
    """Identificador da execução: indiferente à ordem dos registros, diferente com um
    registro a mais e com outra data e hora; 12 hexadecimais."""
    regs = le_ris(_ris([(f"Registro sintetico {k}", 2020, f"10.0000/autoteste.id.{k}")
                        for k in range(5)]))
    base = identificador_execucao("wos", ident(I_EB, 4), "2026-11-25T20:54:46-03:00", regs)
    g.testa("identificador: 12 hexadecimais",
            len(base) == 12 and all(c in "0123456789abcdef" for c in base), base)
    g.testa("identificador indiferente à ordem dos registros",
            identificador_execucao("wos", ident(I_EB, 4), "2026-11-25T20:54:46-03:00",
                                   list(reversed(regs))) == base)
    g.testa("identificador muda com um registro a mais",
            identificador_execucao("wos", ident(I_EB, 4), "2026-11-25T20:54:46-03:00",
                                   regs + regs[:1]) != base)
    g.testa("identificador muda com a mesma lista em outra data e hora",
            identificador_execucao("wos", ident(I_EB, 4), "2026-11-26T20:54:46-03:00", regs) != base)
    g.testa("identificador da execução vazia distingue textos submetidos",
            identificador_execucao("wos", ident(I_EB, 4), "2026-11-25T20:54:46-03:00", [],
                                   texto="texto submetido A")
            != identificador_execucao("wos", ident(I_EB, 4), "2026-11-25T20:54:46-03:00", [],
                                      texto="texto submetido B"))
    g.testa("identificador com registros não muda com o texto da execução",
            identificador_execucao("wos", ident(I_EB, 4), "2026-11-25T20:54:46-03:00", regs,
                                   texto="texto qualquer") == base)


class _FakeZotero:
    """Coleções e itens em memória, com os mesmos caminhos e respostas que o cliente lê."""

    via, chave = "web", None

    def __init__(self, chave="BUSCAS"):
        self.cols = {chave: ("buscas", None)}
        self.itens, self.n = {}, 0
        self.pedidos = []
        self.falhar_ris = False
        self.ris_baixados = 0
        self.versao_forcada = None

    def rotulo(self, metodo, caminho):
        return f"{metodo} {caminho}"

    def _versao(self):
        """Versão da biblioteca: a maior versão de item, como o Zotero reporta."""
        if self.versao_forcada is not None:
            return self.versao_forcada
        return max((i.get("version", 1) for i in self.itens.values()), default=1)

    def _recusa(self, metodo, condicao, rotulo, extra=""):
        return FonteExterna(f"{condicao} em {rotulo}{extra}")

    def pedido(self, metodo, caminho, corpo=None, cabecalhos=None, aceitar=()):
        p = urllib.parse.urlparse(caminho)
        q = urllib.parse.parse_qs(p.query)
        path = p.path.strip("/")
        if path.startswith("groups/"):
            path = "/".join(path.split("/")[2:])
        self.pedidos.append((metodo, path, corpo))
        if metodo == "GET" and path.startswith("collections/") \
                and "/" not in path[len("collections/"):]:
            k = path.split("/")[1]
            if k not in self.cols:
                return 404, {}, "Not found"
            n, m = self.cols[k]
            return 200, {}, json.dumps({"key": k, "version": self._versao(),
                                        "data": {"key": k, "name": n,
                                                 "parentCollection": m}})
        if metodo == "PATCH" and path.startswith("collections/") \
                and "/" not in path[len("collections/"):]:
            k = path.split("/")[1]
            if k not in self.cols:
                return 404, {}, "Not found"
            n, _ = self.cols[k]
            self.cols[k] = (n, corpo.get("parentCollection"))
            return 204, {}, ""
        if metodo == "GET" and path == "collections/top":
            fs = [{"key": k, "data": {"key": k, "name": n, "parentCollection": m}}
                  for k, (n, m) in self.cols.items() if m is None]
            return 200, {"total-results": str(len(fs)),
                         "last-modified-version": "1"}, json.dumps(fs)
        if metodo == "GET" and path.startswith("collections/") \
                and path.endswith("/collections"):
            mae = path.split("/")[1]
            fs = [{"key": k, "data": {"key": k, "name": n, "parentCollection": mae}}
                  for k, (n, m) in self.cols.items() if m == mae]
            return 200, {"total-results": str(len(fs)),
                         "last-modified-version": "1"}, json.dumps(fs)
        if metodo == "POST" and path == "collections":
            k = f"C{len(self.cols)}"
            self.cols[k] = (corpo[0]["name"], corpo[0].get("parentCollection"))
            return 200, {}, json.dumps({"successful": {"0": {"key": k}},
                                        "success": {"0": k}, "failed": {}})
        if metodo == "GET" and path.startswith("collections/") \
                and path.endswith("/items/top"):
            col = path.split("/")[1]
            its = [i for i in self.itens.values()
                   if col in i["data"].get("collections", [])]
            if q.get("format", ["json"])[0] == "ris":
                if self.falhar_ris:
                    raise FonteExterna("falha simulada no download da coleção")
                self.ris_baixados += 1
                return 200, {"total-results": str(len(its))}, ris_de(
                    [self._reg(i["data"]) for i in its])
            if q.get("format", ["json"])[0] == "versions":
                return 200, {"total-results": str(len(its)),
                             "last-modified-version": str(self._versao())}, json.dumps(
                    {k: i.get("version", 1) for k, i in self.itens.items()
                     if col in i["data"].get("collections", [])})
            return 200, {"total-results": str(len(its)),
                         "last-modified-version": str(self._versao())}, json.dumps(its)
        if metodo == "GET" and path == "items" and "itemKey" in q:
            chaves = [c for c in q["itemKey"][0].split(",") if c]
            if q.get("format", ["versions"])[0] == "json":
                return 200, {"total-results": str(len(chaves))}, json.dumps(
                    [self.itens[k] for k in chaves if k in self.itens])
            return 200, {"total-results": str(len(chaves))}, json.dumps(
                {k: self.itens[k].get("version", 1) for k in chaves if k in self.itens})
        if metodo == "GET" and path == "items":
            cab = {k.lower(): v for k, v in (cabecalhos or {}).items()}
            desde = cab.get("if-modified-since-version")
            versao = self._versao()
            if desde is not None and str(desde) == str(versao):
                return 304, {"last-modified-version": str(versao)}, ""
            return 200, {"total-results": str(len(self.itens)),
                         "last-modified-version": str(versao)}, json.dumps(
                list(self.itens.values())[:int(q.get("limit", ["1"])[0])])
        if metodo == "GET" and path.startswith("items/"):
            i = self.itens.get(path.split("/")[1])
            if i is None:
                return 404, {}, "Not found"
            if q.get("format", ["ris"])[0] == "json":
                return 200, {}, json.dumps(i)
            return 200, {"total-results": "1"}, ris_de([self._reg(i["data"])])
        if metodo == "POST" and path == "items":
            item = copy.deepcopy(corpo[0])
            k = f"I{self.n:04d}"
            self.n += 1
            self.itens[k] = {"key": k, "version": 1, "data": item,
                             "meta": {"parsedDate": (item.get("date") or "2020") + "-01-01"}}
            return 200, {}, json.dumps({"successful": {"0": {"key": k}},
                                        "success": {"0": k}, "failed": {}})
        if metodo == "PATCH" and path.startswith("items/"):
            k = path.split("/")[1]
            self.itens[k]["data"]["collections"] = corpo["collections"]
            self.itens[k]["version"] += 1
            return 204, {}, ""
        raise AssertionError(f"pedido não tratado: {metodo} {caminho}")

    @staticmethod
    def _reg(dado):
        return {"titulo": dado.get("title", ""), "doi": dado.get("DOI", ""),
                "ano": dado.get("date", ""), "tipo": "JOUR",
                "autores": ", ".join(c.get("lastName", "") for c in dado.get("creators", [])),
                "fonte": dado.get("publicationTitle", ""),
                "idioma": dado.get("language", "")}


class _FakeSemSegundoItem(_FakeZotero):
    """Aceita a criação do segundo item e não o guarda: importação parcial silenciosa."""

    def pedido(self, metodo, caminho, corpo=None, cabecalhos=None, aceitar=()):
        if metodo == "POST" and caminho.rstrip("/").endswith("/items"):
            self.criados = getattr(self, "criados", 0) + 1
            if self.criados == 2:
                self.pedidos.append((metodo, caminho, corpo))
                return 200, {}, json.dumps({"successful": {"0": {"key": "PERDIDO"}},
                                            "success": {"0": "PERDIDO"}, "failed": {}})
        return super().pedido(metodo, caminho, corpo, cabecalhos, aceitar)


class _FakeRecusaPatch(_FakeZotero):
    """Recusa todo movimento de item com HTTP 412."""

    def pedido(self, metodo, caminho, corpo=None, cabecalhos=None, aceitar=()):
        if metodo == "PATCH":
            self.pedidos.append((metodo, caminho, corpo))
            return 412, {}, "Precondition Failed"
        return super().pedido(metodo, caminho, corpo, cabecalhos, aceitar)


class _FakePatchSemEfeito(_FakeZotero):
    """Responde 204 ao movimento e não o aplica: a repetição continua na coleção."""

    def pedido(self, metodo, caminho, corpo=None, cabecalhos=None, aceitar=()):
        if metodo == "PATCH":
            self.pedidos.append((metodo, caminho, corpo))
            return 204, {}, ""
        return super().pedido(metodo, caminho, corpo, cabecalhos, aceitar)


def _ris_dedup(registros):
    """Exportação sintética; o CR isolado entre dois AD reproduz a exportação da WoS."""
    return "".join(
        f"TY  - JOUR\nTI  - {t}\nAB  - Resumo sintético\nKW  - ontology\n"
        f"AD  - Univ A, Cidade\rAD  - Univ B, Cidade\r\n"
        f"PY  - {ano}\nDO  - {doi}\nAU  - Silva, Ana\nJO  - Revista sintética\n"
        f"LA  - por\nER  - \n\n" for t, ano, doi in registros).encode("utf-8")


def copias_conferidas(ctx, g):
    """A conferência da cópia de execução em dois níveis: nível 1 (versão da biblioteca) e
    nível 2 (mapa da coleção), com download só do que mudou, rebaixamento para o caminho
    barato quando a mudança é em outra coleção, `--force`, e download interrompido que deixa a
    cópia anterior sendo usada não verificada, para a conferência seguinte baixar de novo.

    Cada caso exige o comportamento observável: o status da cópia e o marcador. Os casos de
    contagem divergente (`registros_lidos`) exigem DADOS, como o desenho quer, e o marcador
    anterior intacto."""
    import types                                                    # noqa: PLC0415
    from ..busca import copias as CP                                # noqa: PLC0415

    fake = _FakeZotero("COL1")
    fake.cols["OUTRA"] = ("outra", None)
    fake.versao_forcada = 9
    fake.itens = {
        "A1": {"key": "A1", "version": 1,
               "data": {"key": "A1", "title": "Estudo A1", "DOI": "10.0000/a1",
                        "collections": ["COL1"], "creators": [], "date": "2020",
                        "abstractNote": "", "tags": [], "language": "",
                        "publicationTitle": "Revista"}},
        "A2": {"key": "A2", "version": 2,
               "data": {"key": "A2", "title": "Estudo A2", "DOI": "10.0000/a2",
                        "collections": ["COL1"], "creators": [], "date": "2021",
                        "abstractNote": "", "tags": [], "language": "",
                        "publicationTitle": "Revista"}},
        "B1": {"key": "B1", "version": 9,
               "data": {"key": "B1", "title": "Estudo de outra coleção",
                        "DOI": "10.0000/b1", "collections": ["OUTRA"], "creators": [],
                        "date": "2022", "abstractNote": "", "tags": [], "language": "",
                        "publicationTitle": "Revista"}},
    }
    with tempfile.TemporaryDirectory() as tmp:
        cx, _ = _cenario_de_registro_em_memoria(ctx, pathlib.Path(tmp) / "principal")
        cx = cx.com_integracoes(zotero=fake)
        cache = cx.config.caminho("temporarios.execucoes") / "wos" / "COPIA1.ris"
        cache.parent.mkdir(parents=True, exist_ok=True)
        c = {"id": ident(I_EX, 1), "execucao": f"wos/{ident(I_EX, 1)}",
             "identificador": "COPIA1",
             "colecao_zotero": "COL1", "exportacao": cache, "registros_lidos": 2,
             "duplicatas": []}

        def confere(force=False):
            for attr in ("_copias_conferidas", "_copias_status", "_copias_sem_resposta"):
                if hasattr(cx, attr):
                    delattr(cx, attr)
            b = types.SimpleNamespace(ctx=cx, config=cx.config, force=force)

            def executa():
                CP.disponibiliza_execucao(b, c)
                return Saida.OK
            return _roda_analise(executa)

        def ris_baixados():
            return fake.ris_baixados

        def ultimo():
            return CP._status(cx)[-1] if CP._status(cx) else {}

        def mexe(chave, **campos):
            fake.itens[chave]["data"].update(campos)
            fake.itens[chave]["version"] += 1
            fake.versao_forcada += 1

        def bump():
            fake.versao_forcada += 1

        cod, saida, erro = confere()
        marca, motivo = ZP.le_marcador(cache)
        g.testa("cópia sem marcador é baixada e o marcador guarda a versão de cada item",
                cod == Saida.OK and cache.exists() and marca is not None
                and marca.get("itens") == {"A1": 1, "A2": 2}
                and marca.get("colecao_chaves") == ["A1", "A2"]
                and ultimo().get("estado") == "baixada", f"{cod.name} {erro} {motivo}")

        antes = ris_baixados()
        cod, saida, erro = confere()
        g.testa("cópia atualizada: o nível 1 responde 304 e não há novo download",
                cod == Saida.OK and ris_baixados() == antes
                and ultimo().get("estado") == "atualizada", f"{cod.name} {erro}")

        mexe("A1", title="Estudo A1 revisado")
        cod, saida, erro = confere()
        marca, motivo = ZP.le_marcador(cache)
        g.testa("item alterado na coleção: a cópia é baixada de novo, com o novo título e a "
                "nova versão",
                cod == Saida.OK and ris_baixados() == antes + 1
                and "revisado" in cache.read_text(encoding="utf-8")
                and (marca or {}).get("itens", {}).get("A1") == fake.itens["A1"]["version"],
                f"{cod.name} {erro} {motivo}")

        # Mudança em outra coleção: o nível 1 muda, o mapa da coleção não; reaproveita.
        antes_b = ris_baixados()
        mexe("B1", title="Outra coleção mexida 1")
        cod, saida, erro = confere()
        marca, motivo = ZP.le_marcador(cache)
        g.testa("mudança em outra coleção não baixa a cópia: o mapa da coleção confirma que "
                "ela está igual e a verificação fica marcada",
                cod == Saida.OK and ris_baixados() == antes_b
                and ultimo().get("estado") == "atualizada"
                and (marca or {}).get("versao_verificada") == fake._versao(),
                f"{cod.name} {erro} {motivo}")
        # Segunda mudança alheia: o caminho barato (304) já não vale, mas o mapa continua.
        antes_b = ris_baixados()
        mexe("B1", title="Outra coleção mexida 2")
        cod, saida, erro = confere()
        g.testa("segunda mudança alheia também reaproveita a cópia pelo mapa da coleção",
                cod == Saida.OK and ris_baixados() == antes_b
                and ultimo().get("estado") == "atualizada", f"{cod.name} {erro}")

        # --force baixa de novo mesmo com a cópia atualizada, e só a cópia de execução: o
        # instantâneo das sementes fica intacto e não recebe pedido.
        caminho_sementes = cx.config.caminho("temporarios.zotero")
        sementes_antes = caminho_sementes.read_bytes()
        pedidos_antes = len(fake.pedidos)
        antes_b = ris_baixados()
        cod, saida, erro = confere(force=True)
        sementes_depois = caminho_sementes.read_bytes()
        g.testa("--force baixa de novo a cópia atualizada, com o motivo 'forçada'",
                cod == Saida.OK and ris_baixados() == antes_b + 1
                and ultimo().get("estado") == "baixada"
                and "--force" in ultimo().get("motivo", ""), f"{cod.name} {erro}")
        g.testa("--force não baixa nem regrava o instantâneo das sementes",
                sementes_depois == sementes_antes
                and not any(f"collections/{cx.config.valor('zotero.seeds_collection')}"
                            in caminho for _, caminho, _ in fake.pedidos[pedidos_antes:]),
                f"{len(fake.pedidos) - pedidos_antes} pedido(s)")

        # Download interrompido: sem resposta do Zotero, a cópia anterior é usada não
        # verificada, com cópia e texto intactos; a conferência seguinte (outro comando) baixa.
        antes_marca, _ = ZP.le_marcador(cache)
        texto_antes = cache.read_text(encoding="utf-8")
        mexe("A1", title="Mudança que não deve ser gravada")
        fake.falhar_ris = True
        cod, saida, erro = confere()
        depois_marca, _ = ZP.le_marcador(cache)
        g.testa("download interrompido: a cópia anterior fica intacta e é usada não "
                "verificada, e a falta de resposta fica guardada no contexto",
                cod == Saida.OK and cache.read_text(encoding="utf-8") == texto_antes
                and ultimo().get("estado") == "não verificada"
                and (depois_marca or {}).get("nao_verificada") is True,
                f"{cod.name} {erro} {depois_marca}")
        fake.falhar_ris = False
        antes_b = ris_baixados()
        cod, saida, erro = confere()
        marca, motivo = ZP.le_marcador(cache)
        g.testa("depois da interrupção, a conferência seguinte baixa a cópia e grava o "
                "marcador novo",
                cod == Saida.OK and ris_baixados() == antes_b + 1
                and "não deve ser gravada" in cache.read_text(encoding="utf-8")
                and (marca or {}).get("itens", {}).get("A1") == fake.itens["A1"]["version"],
                f"{cod.name} {erro} {motivo}")

        # Item entrado: com a contagem do registro atualizada, a cópia é baixada com o item.
        fake.itens["A3"] = {
            "key": "A3", "version": 30,
            "data": {"key": "A3", "title": "Estudo A3", "DOI": "10.0000/a3",
                     "collections": ["COL1"], "creators": [], "date": "2023",
                     "abstractNote": "", "tags": [], "language": "",
                     "publicationTitle": "Revista"}}
        fake.versao_forcada = 30
        c["registros_lidos"] = 3
        antes_b = ris_baixados()
        cod, saida, erro = confere()
        marca, motivo = ZP.le_marcador(cache)
        g.testa("item entrado na coleção: a cópia é baixada com o item novo e o marcador o "
                "inclui",
                cod == Saida.OK and ris_baixados() == antes_b + 1
                and (marca or {}).get("itens", {}).get("A3") == 30
                and "A3" in (marca or {}).get("colecao_chaves", []), f"{cod.name} {erro}")

        # Saído ou apagado com a contagem antiga: a conferência tenta baixar e reprova a
        # contagem, sem aceitar a cópia nova em silêncio.
        for nome, prepara in (
                ("saído", lambda: mexe("A3", collections=[])),
                ("apagado", lambda: fake.itens.pop("A3"))):
            antes_marca, _ = ZP.le_marcador(cache)
            prepara()
            cod, saida, erro = confere()
            depois_marca, _ = ZP.le_marcador(cache)
            g.testa(f"item {nome} na coleção da execução: a conferência reprova a contagem "
                    f"e não grava a cópia nova",
                    cod == Saida.DADOS and any("registros" in m for m in
                                               ([erro] if erro else []))
                    and depois_marca == antes_marca, f"{cod.name} {erro}")


def modo_cache_das_execucoes(ctx, g):
    """A conferência das cópias de execução no modo cache (`[temporarios] usar_cache`).

    A cópia atual é usada sem download e a verificação vai ao marcador; a ausente, com o
    Zotero respondendo, é baixada antes da leitura; a divergente cujo download se interrompe
    é usada não verificada, com a cópia intacta; sem resposta do Zotero, a presente é usada e
    relatada não verificada, e a ausente fica indisponível, com a defasagem registrada
    nomeando `buscas obter`. Cada caso exige o comportamento observável: o status relatado, o
    marcador e o download."""
    import types                                                    # noqa: PLC0415
    from ..busca import copias as CP                                # noqa: PLC0415

    fake = _FakeZotero("COL1")
    fake.versao_forcada = 9
    fake.itens = {
        "A1": {"key": "A1", "version": 1,
               "data": {"key": "A1", "title": "Estudo A1", "DOI": "10.0000/a1",
                        "collections": ["COL1"], "creators": [], "date": "2020",
                        "abstractNote": "", "tags": [], "language": "",
                        "publicationTitle": "Revista"}},
        "A2": {"key": "A2", "version": 2,
               "data": {"key": "A2", "title": "Estudo A2", "DOI": "10.0000/a2",
                        "collections": ["COL1"], "creators": [], "date": "2021",
                        "abstractNote": "", "tags": [], "language": "",
                        "publicationTitle": "Revista"}},
    }

    def fechado(req, timeout=None):
        raise urllib.error.URLError(ConnectionRefusedError(111, "Connection refused"))

    with tempfile.TemporaryDirectory() as tmp:
        base, _ = _cenario_de_registro_em_memoria(ctx, pathlib.Path(tmp) / "principal")
        dado = copy.deepcopy(base.config.dado)
        dado["temporarios"]["usar_cache"] = True
        cfg = Configuracao(dado, base.config.arquivo)
        cx = base.com_config(cfg).com_integracoes(zotero=fake)
        cache = cx.config.caminho("temporarios.execucoes") / "wos" / "COPIA1.ris"
        cache.parent.mkdir(parents=True, exist_ok=True)
        c = {"id": ident(I_EX, 1), "execucao": f"wos/{ident(I_EX, 1)}",
             "identificador": "COPIA1",
             "colecao_zotero": "COL1", "exportacao": cache, "registros_lidos": 2,
             "duplicatas": []}
        b = types.SimpleNamespace(ctx=cx, config=cx.config, force=False)

        def confere(contexto=None):
            contexto = contexto or cx
            for attr in ("_copias_conferidas", "_copias_status", "_copias_sem_resposta"):
                if hasattr(contexto, attr):
                    delattr(contexto, attr)
            b.ctx, b.config = contexto, contexto.config

            def executa():
                CP.disponibiliza_execucao(b, c)
                CP.relata_status(contexto)
                return Saida.OK
            return _roda_analise(executa)

        def ultimo(contexto=None):
            status = CP._status(contexto or cx)
            return status[-1] if status else {}

        def mexe(chave, **campos):
            fake.itens[chave]["data"].update(campos)
            fake.itens[chave]["version"] += 1
            fake.versao_forcada += 1

        # "Cópia de execução atual": a versão da biblioteca não mudou desde a verificação
        # marcada. O marcador nasce do download e recebe uma verificação antiga, para o caso
        # distinguir a gravação nova.
        CP.baixa_execucao(b, c, fake)
        marca, _ = ZP.le_marcador(cache)
        marca["verificada_em"] = "2020-01-01T00:00:00-03:00"
        ZP.grava_marcador(cache, marca)
        antes = fake.ris_baixados
        cod, saida, erro = confere()
        marca, motivo = ZP.le_marcador(cache)
        g.testa("Cópia de execução atual: sem download, e o marcador recebe a nova "
                "verificação",
                cod == Saida.OK and fake.ris_baixados == antes
                and ultimo().get("estado") == "atualizada"
                and (marca or {}).get("verificada_em") != "2020-01-01T00:00:00-03:00"
                and (marca or {}).get("nao_verificada") is False,
                f"{cod.name} {erro} {motivo} {marca}")

        # "Cópia ausente com Zotero disponível": a cópia e o marcador são baixados antes da
        # leitura.
        cache.unlink(missing_ok=True)
        ZP.caminho_do_marcador(cache).unlink(missing_ok=True)
        antes = fake.ris_baixados
        cod, saida, erro = confere()
        marca, motivo = ZP.le_marcador(cache)
        g.testa("Cópia ausente com Zotero disponível: a cópia é baixada, com o marcador, "
                "antes do cálculo",
                cod == Saida.OK and cache.exists() and marca is not None
                and fake.ris_baixados == antes + 1 and ultimo().get("estado") == "baixada",
                f"{cod.name} {erro} {motivo}")

        # "Download da renovação falha": a conferência aponta a cópia divergente e o
        # download é interrompido; sem resposta, nada é baixado e a cópia anterior é usada
        # não verificada, intacta.
        texto_antes = cache.read_text(encoding="utf-8")
        mexe("A1", title="Mudança que não deve ser gravada")
        fake.falhar_ris = True
        cod, saida, erro = confere()
        fake.falhar_ris = False
        g.testa("Download da renovação falha: sem resposta, a cópia anterior é usada não "
                "verificada e o download não é repetido",
                cod == Saida.OK
                and cache.read_text(encoding="utf-8") == texto_antes
                and ultimo().get("estado") == "não verificada", f"{cod.name} {erro}")

        # "Zotero indisponível": a cópia presente é usada e relatada não verificada, sem
        # FONTE_EXTERNA.
        cx_off = cx.com_integracoes(zotero=ZC.Cliente("web", "SINTETICA1234567890", fechado))
        antes_marca, _ = ZP.le_marcador(cache)
        antes_marca["verificada_em"] = "2021-02-03T04:05:06-03:00"
        ZP.grava_marcador(cache, antes_marca)
        cod, saida, erro = confere(cx_off)
        marca, motivo = ZP.le_marcador(cache)
        g.testa("Zotero indisponível: a cópia presente é usada, relatada não verificada com "
                "a data da última verificação",
                cod == Saida.OK and ultimo(cx_off).get("estado") == "não verificada"
                and "não verificada" in saida
                and "última verificação em 2021-02-03T04:05:06-03:00" in saida
                and (marca or {}).get("nao_verificada") is True
                and cache.read_text(encoding="utf-8") == texto_antes,
                f"{cod.name} {erro} {saida[-160:]!r} {motivo} {marca}")

        # "Zotero indisponível sem cópia": a execução fica indisponível, sem DADOS nem
        # FONTE_EXTERNA; a defasagem registrada na leitura nomeia o arquivo e `buscas obter`.
        from ..busca import registro as R                       # noqa: PLC0415
        cache.unlink(missing_ok=True)
        ZP.caminho_do_marcador(cache).unlink(missing_ok=True)
        cod, saida, erro = confere(cx_off)
        leitura = R.Leitura(b, [c], [], R.elos_das_execucoes(b, [c]))
        lidos = leitura.registros(saida=lambda *_a, **_k: None)
        g.testa("Zotero indisponível sem cópia: a leitura não sai DADOS nem FONTE_EXTERNA, e "
                "a defasagem registrada nomeia o arquivo e `buscas obter`",
                cod == Saida.OK and lidos == []
                and any("buscas obter" in e.get("correcao", "")
                        and "COPIA1.ris" in e.get("motivo", "") for e in leitura.defasagens),
                f"{cod.name} {erro} {leitura.defasagens}")


def instantaneo_renovado_em_cache(ctx, g):
    """O instantâneo das sementes no modo cache: obsoleto, é renovado antes do cálculo.

    Um item da coleção de sementes muda no Zotero simulado. No modo cache, a conferência
    aponta a cópia obsoleta, a etapa de cópia de `sementes sincronizar` a regrava e o cálculo
    passa a ver o título atual; o relato diz que a cópia foi renovada e por quê. Fora do modo,
    com `--copia`, o instantâneo é usado como está, sem acesso à rede e sem conferência."""
    from ..contexto import Contexto                                 # noqa: PLC0415
    from ..integracoes.memoria import EspiaoZotero                  # noqa: PLC0415

    base = ctx.zotero
    fake = _FakeZotero(base["colecao"])
    fake.cols[base["colecao"]] = ("sementes", None)
    fake.itens = {i["key"]: copy.deepcopy(i) for i in base["itens"]}
    fake.versao_forcada = max(int(i.get("version") or 1) for i in fake.itens.values())
    alvo = next(iter(fake.itens.values()))
    novo = "Título atualizado no Zotero pelo autoteste"
    with tempfile.TemporaryDirectory() as tmp:
        dado = copy.deepcopy(ctx.config.dado)
        # O controle prova `--copia` sem o modo cache; o cenário do modo o liga abaixo.
        dado["temporarios"]["usar_cache"] = False
        pasta = pathlib.Path(tmp) / "tmp"
        pasta.mkdir(parents=True, exist_ok=True)
        temporarios_em(dado, pasta, zotero="zotero.json")
        caminho = pathlib.Path(dado["temporarios"]["zotero"])
        ZP.grava_json(caminho, base)
        ZP.grava_marcador(caminho, ZP.marcador_de_doc(base))

        # Controle: `--copia` sem o modo lê o instantâneo como está, sem rede e sem
        # conferência.
        tocados = []
        copia = Contexto(Configuracao(dado, ctx.config.arquivo), copia=True).com_integracoes(
            zotero=EspiaoZotero(tocados.append))

        def le_copia():
            copia.zotero
            return Saida.OK
        cod_c, out_c, erro_c = _roda_analise(le_copia)
        sem_rede = not tocados and "sem conferência" in out_c

        # Modo cache: o item mudou; o instantâneo e o marcador são regravados antes do
        # cálculo, que vê o título novo.
        fake.itens[alvo["key"]]["data"]["title"] = novo
        fake.itens[alvo["key"]]["version"] += 1
        fake.versao_forcada = max(int(i.get("version") or 1) for i in fake.itens.values())
        dado_cache = copy.deepcopy(dado)
        dado_cache["temporarios"]["usar_cache"] = True
        cfg = Configuracao(dado_cache, ctx.config.arquivo)
        cx = Contexto(cfg, copia=False).com_integracoes(zotero=fake)
        lido = {}

        def le():
            lido["doc"] = cx.zotero
            return Saida.OK
        cod, saida, erro = _roda_analise(le)
        doc = lido.get("doc") or {}
        gravado = ZP.le_copia(caminho)
        marca, motivo = ZP.le_marcador(caminho)
        título = lambda d: next((i["data"]["title"] for i in (d.get("itens") or [])
                                 if i["key"] == alvo["key"]), "")
        g.testa("`--copia` sem o modo cache: usa o instantâneo como está, sem rede e sem "
                "conferência", cod_c == Saida.OK and sem_rede,
                f"{cod_c.name} {erro_c} {out_c[-120:]!r} {tocados}")
        g.testa("Instantâneo obsoleto renovado: o cálculo usa o título atual, e o instantâneo "
                "e o marcador são regravados",
                cod == Saida.OK and título(doc) == novo and título(gravado) == novo,
                f"{cod.name} {erro} {título(doc)!r} {saida[-160:]!r}")
        g.testa("Instantâneo obsoleto renovado: o marcador novo guarda a versão do item "
                "alterado",
                (marca or {}).get("itens", {}).get(alvo["key"])
                == fake.itens[alvo["key"]]["version"]
                and (marca or {}).get("versao_biblioteca") == fake._versao(),
                f"{motivo} {marca}")
        g.testa("Instantâneo obsoleto renovado: o relato diz que a cópia foi renovada e por "
                "quê",
                "renovada" in saida and "a coleção mudou desde a cópia" in saida,
                saida[-200:])

        # "Zotero indisponível": com o instantâneo e o marcador presentes, o modo cache usa o
        # instantâneo, relata-o não verificado com a data da última verificação e marca o
        # marcador, sem FONTE_EXTERNA e sem regravar a cópia.
        def fechado(req, timeout=None):
            raise urllib.error.URLError(
                ConnectionRefusedError(111, "Connection refused"))

        antes_marca, _ = ZP.le_marcador(caminho)
        texto_antes = caminho.read_text(encoding="utf-8")
        cx_off = Contexto(cfg, copia=False).com_integracoes(
            zotero=ZC.Cliente("web", "SINTETICA1234567890", fechado))
        lido_off = {}

        def le_off():
            lido_off["doc"] = cx_off.zotero
            return Saida.OK
        cod_off, out_off, erro_off = _roda_analise(le_off)
        marca_off, motivo_off = ZP.le_marcador(caminho)
        ultima = (antes_marca or {}).get("verificada_em")
        g.testa("Zotero indisponível: a presente é usada, relatada não verificada com a data "
                "da última verificação e o marcador marcado",
                cod_off == Saida.OK
                and lido_off.get("doc") == ZP.le_copia(caminho)
                and "não verificada" in out_off
                and bool(ultima) and f"última verificação em {ultima}" in out_off
                and (marca_off or {}).get("nao_verificada") is True
                and caminho.read_text(encoding="utf-8") == texto_antes,
                f"{cod_off.name} {erro_off} {out_off[-200:]!r} {motivo_off} {marca_off}")

        # "Zotero indisponível sem instantâneo": DADOS, nomeando o arquivo e o comando que o
        # grava (`sementes sincronizar --gravar`).
        caminho.unlink(missing_ok=True)
        ZP.caminho_do_marcador(caminho).unlink(missing_ok=True)
        cod_aus, out_aus, erro_aus = _roda_analise(
            lambda: Contexto(cfg, copia=False).com_integracoes(
                zotero=ZC.Cliente("web", "SINTETICA1234567890", fechado)).zotero)
        g.testa("Zotero indisponível sem instantâneo: DADOS, nomeando o arquivo e "
                "`sementes sincronizar --gravar`",
                cod_aus == Saida.DADOS and caminho.name in erro_aus
                and ZP.CMD_COPIAR in erro_aus,
                f"{cod_aus.name} {erro_aus}")


def recuperacao_com_copia_renovada(ctx, g):
    """A leitura viva usa o título atual; `--copia` usa o instantâneo, sem o renovar.

    O título de uma semente muda no Zotero e a exportação registrada casa só pelo título.
    Sem `--copia`, `recuperacao medir` lê a coleção viva e usa o título atual. Com `--copia`,
    usa o instantâneo como está (com o título velho), sem pedido ao Zotero e sem regravá-lo;
    regravado o instantâneo por `sementes sincronizar --gravar`, a medição usa o título novo.
    """
    from ..dominio.comum import normaliza                                       # noqa: PLC0415
    from ..busca import recuperacao as R                             # noqa: PLC0415
    from ..contexto import Contexto                                  # noqa: PLC0415

    b0 = Busca(ctx)
    sigla, motivos = None, []
    for base in b0.d["bases"]:
        try:
            da_base(ctx, b0.d, base["sigla"]).composicao
            sigla = base["sigla"]
            break
        except ErroRSL as e:
            motivos.append(f"{base['sigla']}: {str(e)[:60]}")
    if sigla is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(motivos),
                      quantos=7)
        return
    z = ctx.zotero
    por_doi = {}
    for item in z["itens"]:
        chave = normaliza((item.get("data") or {}).get("DOI"))
        if chave:
            por_doi.setdefault(chave, []).append(item)
    alvo = next(((e, itens[0]) for e in b0.d["sementes"]
                 for itens in [por_doi.get(normaliza(e.get("doi")), [])]
                 if len(itens) == 1 and e.get("titulo")), None)
    if alvo is None:
        g.nao_executa("nenhuma semente com um item único e título na cópia do Zotero",
                      quantos=7)
        return
    semente, item = alvo
    velho = semente["titulo"]
    novo = "Zzq renovada: título atual da semente no autoteste"
    bd = b0.bd_de[sigla]
    with tempfile.TemporaryDirectory() as tmp:
        pasta = pathlib.Path(tmp)
        cx, _ = _cenario_de_registro_em_memoria(ctx, pasta / "principal")
        # Uma execução da executada cujo cache casa a semente pelo título velho e por outro
        # DOI: só o título a recupera, e a medição depende do título que as sementes fornecem.
        registro = {"bases": {x["id"]: {"base": x["sigla"], "execucoes": []}
                              for x in b0.d["bases"]}}
        registro["bases"][bd]["execucoes"] = [{
            "id": ident(I_EX, 1), "expressao": b0.geral, "identificador": "RENOVA1",
            "texto": _texto_vigente(ctx, sigla, b0.geral),
            "filtros": {}, "data_hora": "2026-01-01T00:00",
            "retorno": 1, "registros_lidos": 1, "colecao_zotero": "",
            "duplicatas_removidas": 0, "duplicatas": [], "status": "valida"}]
        cache = cx.config.caminho("temporarios.execucoes") / sigla / "RENOVA1.ris"
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(_ris([(velho, b0.ano_min, "10.0000/autoteste.renova.outro")]),
                         encoding="utf-8")
        caminho_semente = cx.config.caminho("temporarios.zotero")
        copia = ZP.le_copia(caminho_semente)
        fake = _FakeZotero(cx.config.valor("zotero.seeds_collection"))
        fake.itens = {i["key"]: copy.deepcopy(i) for i in copia["itens"]}
        fake.itens[item["key"]]["data"]["title"] = novo
        fake.itens[item["key"]]["version"] = int(item.get("version") or 1) + 5
        fake.versao_forcada = max(int(i.get("version") or 1) for i in fake.itens.values())

        class _Resposta:
            def __init__(self, status, cabecalhos, texto):
                self.status = status
                self.headers = dict(cabecalhos or {})
                self._texto = texto or ""

            def read(self):
                return self._texto.encode("utf-8")

            def __enter__(self):
                return self

            def __exit__(self, *_a):
                return False

        def abrir(req, timeout=None):
            cab = {k: v for k, v in req.header_items()}
            corpo = json.loads(req.data.decode("utf-8")) if req.data else None
            status, h, texto = fake.pedido(req.get_method(), req.full_url, corpo, cab)
            return _Resposta(status, h, texto)

        cliente = ZC.Cliente("web", "SINTETICA1234567890", abrir)
        vivo = com_registro(
            Contexto(cx.config, copia=False).com_integracoes(zotero=cliente), registro)
        cod_v, out_v, erro_v = _roda_analise(
            lambda: R.recuperacao(Busca(vivo)), verbose=True)
        antes = caminho_semente.read_bytes()
        pedidos = len(fake.pedidos)
        velha = com_registro(
            Contexto(cx.config, copia=True).com_integracoes(zotero=cliente), registro)
        cod_c, out_c, erro_c = _roda_analise(
            lambda: R.recuperacao(Busca(velha)), verbose=True)
        intocada = caminho_semente.read_bytes() == antes and len(fake.pedidos) == pedidos
        renovada_doc = copy.deepcopy(copia)
        for it in renovada_doc["itens"]:
            if it["key"] == item["key"]:
                it["data"]["title"] = novo
        caminho_semente.write_text(json.dumps(renovada_doc), encoding="utf-8")
        renovada = com_registro(
            Contexto(cx.config, copia=True).com_integracoes(zotero=cliente), registro)
        cod_n, out_n, erro_n = _roda_analise(
            lambda: R.recuperacao(Busca(renovada)), verbose=True)
        g.testa("leitura viva padrão: a medição usa o título atual do Zotero",
                cod_v == Saida.OK and novo[:40] in out_v and velho[:40] not in out_v,
                f"{cod_v.name} {erro_v} {out_v[-200:]!r}")
        g.testa("`--copia` sem renovar: usa o título do instantâneo, sem pedido ao Zotero e "
                "sem regravá-lo",
                cod_c == Saida.OK and velho[:40] in out_c and novo[:40] not in out_c
                and intocada, f"{cod_c.name} {erro_c} {out_c[-200:]!r}")
        g.testa("`--copia` com o instantâneo renovado por `sementes sincronizar --gravar`: a "
                "medição usa o título novo",
                cod_n == Saida.OK and novo[:40] in out_n and velho[:40] not in out_n,
                f"{cod_n.name} {erro_n} {out_n[-200:]!r}")


def _grava_execucoes_da_base(bx, sigla, execucoes):
    """Materializa as execuções no registro da base (ensaio): no destino em memória, quando é
    o caso, e senão no `execucoes.toml` do disco, para os casos que provam a gravação."""
    texto = texto_do_registro(execucoes)
    if getattr(bx.ctx, "_destino", None) is not None:
        alvo = ("fonte", sigla, "execucoes")
        bruta = bx.ctx._fontes.get(sigla) or {}
        bx.ctx = bx.ctx.com_fontes({sigla: {
            **bruta, "arquivos": {**(bruta.get("arquivos") or {}), "execucoes": texto},
            "estranhos": bruta.get("estranhos") or []}})
        bx.ctx._lidos[alvo] = texto
        bx.ctx._destino[alvo] = texto
        bx._registro = None
        return
    caminho_do_registro(bx.config, sigla).write_text(texto, encoding="utf-8")


def _registro_nas_pastas(ctx, cfg, registro):
    """Materializa o registro agregado de ensaio nos `execucoes.toml` das pastas das bases;
    a base sem entrada, ou sem execução, fica sem arquivo. Devolve `cfg`."""
    for x in ctx.protocolo()["bases"]:
        base = (registro.get("bases") or {}).get(x["id"]) or {}
        execucoes = base.get("execucoes") or []
        caminho = caminho_do_registro(cfg, x["sigla"])
        if not execucoes:
            caminho.unlink(missing_ok=True)
            continue
        caminho.write_text(texto_do_registro(execucoes), encoding="utf-8")
    return cfg


def _cenario_de_registro(ctx, pasta):
    """Configuração com o cache, as saídas e o instantâneo sintético das sementes dentro de
    `pasta`, sem execução registrada. A fonte que o contexto-base trazia em memória com o
    registro das execuções é descartada antes de tudo: `com_config` preserva as fontes em
    memória, e uma fonte sem a chave `execucoes` também esconderia o registro sintético
    gravado no disco depois."""
    pasta.mkdir(parents=True, exist_ok=True)
    dado = copy.deepcopy(ctx.config.dado)
    # O cenário prova a leitura do instantâneo (`--copia`) e das cópias de execução como
    # antes do modo cache; os casos do modo cache o ligam explicitamente.
    dado["temporarios"]["usar_cache"] = False
    temporarios_em(dado, pasta / "tmp")
    (pasta / "tmp").mkdir(parents=True, exist_ok=True)
    ZP.grava_json(pasta / "tmp" / pathlib.Path(dado["temporarios"]["zotero"]).name, ctx.zotero)
    copia_da_entidade(dado, "execucao", pasta / "execucao")
    cx = ctx.com_config(Configuracao(dado, ctx.config.arquivo))
    herdadas = {s for s, b in cx._fontes.items()
                if "execucoes" in ((b or {}).get("arquivos") or {})}
    if herdadas:
        cx = cx._copia(fontes={s: b for s, b in cx._fontes.items() if s not in herdadas})
    # O cenário parte sem execução registrada: os `execucoes.toml` da cópia saem.
    for x in cx.protocolo()["bases"]:
        (cx.config.raiz / cx.config.arquivo_da_base(x["sigla"], "execucoes")).unlink(
            missing_ok=True)
    return cx, Busca(cx)


def _cenario_de_registro_em_memoria(ctx, pasta, registro=None):
    """Cenário de `_cenario_de_registro` com o registro das execuções em memória: o
    `execucoes.toml` de cada base vem de `com_fontes`, e o destino da gravação é o dict de
    `com_destino_em_memoria` — nada é lido nem gravado no disco. `registro`, quando dado, é
    {sigla: texto do `execucoes.toml` da base, ou None para o arquivo ausente}; a sigla com
    texto entra com o arquivo presente, e o destino nasce com ele, para a primeira gravação
    conferir contra o lido."""
    cx, _ = _cenario_de_registro(ctx, pasta)
    fontes = {}
    for x in cx.protocolo()["bases"]:
        bruta = cx.fonte_bruta(x["sigla"], cx.config.fonte(x["sigla"])) or {}
        fontes[x["sigla"]] = {**bruta, "arquivos": {
            **(bruta.get("arquivos") or {}),
            "execucoes": (registro or {}).get(x["sigla"])},
            "estranhos": bruta.get("estranhos") or []}
    cx = cx.com_fontes(fontes)
    cx = cx.com_destino_em_memoria()
    for sigla, texto in (registro or {}).items():
        if texto is None:
            continue
        alvo = ("fonte", sigla, "execucoes")
        cx._lidos[alvo] = texto
        cx._destino[alvo] = texto
    return cx, Busca(cx)


def _cenario_sintetico(ctx, pasta, com_cache=True):
    """Cenário com o registro e o cache sintéticos das execuções: a cópia das sementes, a
    pasta de `[execucao]` e os temporários vêm de `_cenario_de_registro`; o registro e, com
    `com_cache`, a exportação e o marcador de cada execução são gravados por
    `sinteticos.grava`. Sem `com_cache`, o registro existe e o cache está ausente, para o caso
    que prova a exportação ausente no cache."""
    from . import sinteticos                                         # noqa: PLC0415
    cx, bx = _cenario_de_registro(ctx, pasta)
    sinteticos.grava(cx, cx.config, com_cache=com_cache)
    return cx, bx


def _contexto_copia(ctx, cfg):
    """Contexto de ensaio sobre `cfg` na leitura `--copia`: as sementes vêm do instantâneo
    gravado na pasta do caso, não da leitura viva. O contexto-base do autoteste não é
    `copia=True`; os casos que provam `--copia` o impõem aqui, e o `com_zotero(None)` seguinte
    relê o instantâneo do disco, como o comando faria."""
    return ctx.com_config(cfg)._copia(copia=True)


def execucao_de_teste(id_execucao, quando, estado, status="valida", lidos=10,
                      base="wos", expressao=ident(I_EB, 1)):
    """Consulta sintética do cálculo da versão ativa, com os campos que ele lê."""
    return {"execucao": f"{base.upper()}/{id_execucao}", "execucao_id": id_execucao,
            "base": base,
            "expressao": expressao, "data_hora": quando, "estado": estado,
            "status": status, "registros_lidos": lidos, "retorno": lidos}


def entrada_do_registro(id_execucao, quando, estado=None, status="valida", lidos=0,
                        expressao=ident(I_EB, 1), colecao="", texto=None, ctx=None, sigla=None,
                        **extra):
    """Entrada crua do registro, com os campos que a conferência exige; `estado` ausente
    quando None. `texto` omitido é o texto vigente da expressão na base (`ctx` e `sigla`),
    para a execução sintética não nascer defasada; sem eles, vazio."""
    if texto is None:
        texto = _texto_vigente(ctx, sigla, expressao) if ctx is not None else ""
    e = {"id": id_execucao, "identificador": f"ident{id_execucao}",
         "expressao": expressao,
         "texto": texto, "filtros": {}, "data_hora": quando, "retorno": lidos,
         "registros_lidos": lidos, "colecao_zotero": colecao,
         "duplicatas_removidas": 0, "duplicatas": [], "status": status}
    if estado is not None:
        e["estado"] = estado
    e.update(extra)
    return e


def versoes_das_execucoes(ctx, g):
    """Cálculo central da versão ativa, materialização do `estado` e coerência do registro.

    Cada caso desliga a regra que prova: sem o empate, sem a exclusão da expurgada, com a
    reativação da anterior ou sem a materialização, o caso correspondente falharia.
    """
    import types                                                    # noqa: PLC0415
    from .. import dados as DADOS                                    # noqa: PLC0415
    from ..busca import registro as R                                # noqa: PLC0415

    sigla0 = ctx.protocolo()["bases"][0]["sigla"]
    c = execucao_de_teste
    # Empate no maior instante: as três do grupo vencem juntas.
    todas = [c(ident(I_EX, 1), "2026-01-01T10:00", "vencido"),
             c(ident(I_EX, 2), "2026-01-04T10:00", "ativa"),
             c(ident(I_EX, 3), "2026-01-04T10:00", "ativa"),
             c(ident(I_EX, 4), "2026-01-04T10:00", "ativa")]
    ativas, vencidas, expurgadas, sem = R.versao_ativa(todas)
    g.testa("versão ativa: empate no maior `data_hora` mantém as três empatadas e vence a "
            "anterior",
            [x["execucao_id"] for x in ativas] == [ident(I_EX, 2), ident(I_EX, 3), ident(I_EX, 4)]
            and [x["execucao_id"] for x in vencidas] == [ident(I_EX, 1)] and not sem,
            f"{[x['execucao_id'] for x in ativas]} {[x['execucao_id'] for x in vencidas]}")
    # Retorno zero concorre e vence.
    ativas, vencidas, _, _ = R.versao_ativa([
        c(ident(I_EX, 1), "2026-01-01T10:00", "vencido"),
        c(ident(I_EX, 2), "2026-01-04T10:00", "ativa", lidos=0)])
    g.testa("versão ativa: a execução de retorno zero vence a anterior",
            [x["execucao_id"] for x in ativas] == [ident(I_EX, 2)]
            and [x["execucao_id"] for x in vencidas] == [ident(I_EX, 1)], str(ativas))
    # Expurgada não concorre, mesmo sendo a mais recente.
    ativas, vencidas, expurgadas, _ = R.versao_ativa([
        c(ident(I_EX, 1), "2026-01-04T10:00", "ativa"),
        c(ident(I_EX, 2), "2026-01-05T10:00", "expurgada")])
    g.testa("versão ativa: a expurgada não concorre, e a anterior volta a ser ativa",
            [x["execucao_id"] for x in ativas] == [ident(I_EX, 1)]
            and [x["execucao_id"] for x in expurgadas] == [ident(I_EX, 2)], str(ativas))
    # Status inválido no maior grupo: sem versão ativa e sem reativar a anterior.
    todas = [c(ident(I_EX, 1), "2026-01-01T10:00", "vencido"),
             c(ident(I_EX, 2), "2026-01-04T10:00", "ativa", status="falhou")]
    ativas, vencidas, _, sem = R.versao_ativa(todas)
    try:
        R.exige_ativa(sem)
        erro = None
    except DadosInvalidos as e:
        erro = str(e)
    g.testa("versão ativa: status inválido no maior grupo deixa o par sem versão ativa, "
            "mantém a anterior vencida e a leitura reprova sem reativá-la",
            not ativas and [x["execucao_id"] for x in vencidas] == [ident(I_EX, 1)]
            and (ident(I_EX, 2) in (erro or "")) and "é reativada" in (erro or ""),
            f"{ativas} {vencidas} {erro}")
    # Materialização do par: ativa/vencido/expurgada, e a expurgada não muda.
    dado = {"bases": {ident(I_BD, 1): {"base": "wos", "execucoes": [
        entrada_do_registro(ident(I_EX, 1), "2026-01-01T10:00", ctx=ctx, sigla=sigla0),
        entrada_do_registro(ident(I_EX, 2), "2026-01-04T10:00", ctx=ctx, sigla=sigla0),
        entrada_do_registro(ident(I_EX, 3), "2026-01-04T10:00", ctx=ctx, sigla=sigla0),
        entrada_do_registro(ident(I_EX, 4), "2026-01-02T10:00", estado="expurgada", ctx=ctx, sigla=sigla0)]}}}
    R.recalcula_par(dado, ident(I_BD, 1), ident(I_EB, 1))
    estados = {e["id"]: e.get("estado") for e in dado["bases"][ident(I_BD, 1)]["execucoes"]}
    g.testa("materialização: o grupo de maior instante fica ativa, a anterior vencida e a "
            "expurgada permanece expurgada",
            estados == {ident(I_EX, 1): "vencido", ident(I_EX, 2): "ativa", ident(I_EX, 3): "ativa",
                        ident(I_EX, 4): "expurgada"}, str(estados))
    # Coerência conferida pelo `dados validar`.
    coerente = {"bases": {ident(I_BD, 1): {"base": "wos", "execucoes": [
        entrada_do_registro(ident(I_EX, 1), "2026-01-01T10:00", "vencido", ctx=ctx, sigla=sigla0),
        entrada_do_registro(ident(I_EX, 2), "2026-01-04T10:00", "ativa", ctx=ctx, sigla=sigla0)]}}}
    g.testa("coerência: estado gravado igual ao calculado não reprova",
            R._problemas_versao_ativa(coerente, {ident(I_BD, 1): "wos"}, "registro") == [],
            str(R._problemas_versao_ativa(coerente, {ident(I_BD, 1): "wos"}, "registro")))
    atrasado = copy.deepcopy(coerente)
    atrasado["bases"][ident(I_BD, 1)]["execucoes"][1]["estado"] = "vencido"
    probs = R._problemas_versao_ativa(atrasado, {ident(I_BD, 1): "wos"}, "registro")
    g.testa("coerência: ativa gravada como vencida reprova, nomeando execução, gravado e "
            "calculado",
            any(ident(I_EX, 2) in x and "'vencido'" in x and "'ativa'" in x for x in probs),
            str(probs))
    avancada = copy.deepcopy(coerente)
    avancada["bases"][ident(I_BD, 1)]["execucoes"][0]["estado"] = "ativa"
    probs = R._problemas_versao_ativa(avancada, {ident(I_BD, 1): "wos"}, "registro")
    g.testa("coerência: anterior gravada como ativa reprova, nomeando os dois valores",
            any(ident(I_EX, 1) in x and "'ativa'" in x and "'vencido'" in x for x in probs),
            str(probs))
    recente = copy.deepcopy(coerente)
    recente["bases"][ident(I_BD, 1)]["execucoes"].append(
        entrada_do_registro(ident(I_EX, 3), "2026-01-05T10:00", "expurgada",
                            colecao="COLX", ctx=ctx, sigla=sigla0))
    probs = R._problemas_versao_ativa(recente, {ident(I_BD, 1): "wos"}, "registro")
    g.testa("coerência: expurgada mais recente que o grupo ativo reprova, nomeando a "
            "execução e o grupo",
            any(ident(I_EX, 3) in x and "expurgada" in x and "mais recente" in x for x in probs),
            str(probs))
    invalido = copy.deepcopy(coerente)
    invalido["bases"][ident(I_BD, 1)]["execucoes"].append(
        entrada_do_registro(ident(I_EX, 4), "2026-01-05T10:00", "ativa", status="falhou",
                            ctx=ctx, sigla=sigla0))
    probs = R._problemas_versao_ativa(invalido, {ident(I_BD, 1): "wos"}, "registro")
    g.testa("coerência: par sem versão ativa por status inválido reprova",
            any("sem versão ativa" in x and ident(I_EX, 4) in x for x in probs), str(probs))

    # `dados validar`: estado obrigatório e restrito, no arquivo da base.
    bases = ctx.protocolo()["bases"]
    bd = bases[0]["id"]
    minimo = {bd: {"execucoes": [
        entrada_do_registro(ident(I_EX, 1), "2026-01-01T10:00", "ativa", ctx=ctx, sigla=sigla0)]}}
    sem_estado = copy.deepcopy(minimo)
    sem_estado[bd]["execucoes"][0].pop("estado")
    probs = problemas_registro(ctx, sem_estado, bases)
    g.testa("registro: entrada sem `estado` reprova e nomeia o campo",
            any(ident(I_EX, 1) in x and "estado" in x and "sem" in x for x in probs), str(probs))
    fora = copy.deepcopy(minimo)
    fora[bd]["execucoes"][0]["estado"] = "expirada"
    probs = problemas_registro(ctx, fora, bases)
    g.testa("registro: `estado` fora de ativa/vencido/expurgada reprova e nomeia o valor",
            any(ident(I_EX, 1) in x and "expirada" in x for x in probs), str(probs))

    # `execucoes versoes`: plano sem gravar, gravação e escopo.
    with tempfile.TemporaryDirectory() as tmp:
        cx, bx = _cenario_de_registro(ctx, pathlib.Path(tmp) / "versoes")
        sigla = bx.d["bases"][0]["sigla"]
        bd = bx.d["bases"][0]["id"]
        arquivo = caminho_do_registro(bx.config, sigla)
        expr = next(iter(bx.d["expressoes"]))
        expr2 = next((x for x in bx.d["expressoes"] if x != expr), expr)
        reg = {"bases": {x["id"]: {"base": x["sigla"], "execucoes": []}
                         for x in bx.d["bases"]}}
        reg["bases"][bd]["execucoes"] = [
            entrada_do_registro(ident(I_EX, 1), "2026-01-01T10:00", "ativa", expressao=expr,
                                ctx=ctx, sigla=sigla),
            entrada_do_registro(ident(I_EX, 2), "2026-01-04T10:00", None, expressao=expr,
                                ctx=ctx, sigla=sigla)]
        _registro_nas_pastas(ctx, cx.config, reg)
        antes = arquivo.read_bytes()
        cod, saida, erro = _roda_analise(lambda: E.cmd_versoes(
            cx, types.SimpleNamespace(base=None, expressao=None, gravar=False)))
        g.testa("`execucoes versoes`: o plano lista o par, aponta a divergência e não grava",
                cod == Saida.OK and antes == arquivo.read_bytes()
                and f"{sigla} {expr}" in saida and "Divergência" in saida,
                f"{cod.name} {erro[:120]} {saida[:200]}")
        cod, saida, erro = _roda_analise(lambda: E.cmd_versoes(
            cx, types.SimpleNamespace(base=None, expressao=None, gravar=True)))
        gravado = execucoes_gravadas(bx, sigla)
        estados = {e["id"]: e["estado"] for e in gravado}
        g.testa("`execucoes versoes --gravar`: o estado gravado passa a coincidir com a "
                "versão calculada",
                cod == Saida.OK and estados == {ident(I_EX, 1): "vencido", ident(I_EX, 2): "ativa"},
                f"{cod.name} {erro[:120]} {estados}")
        # Filtro por expressão: o outro par fica fora da saída e intocado.
        outro = {"bases": {bd: {"base": sigla, "execucoes": list(gravado)}}}
        outro["bases"][bd]["execucoes"] += [
            entrada_do_registro(ident(I_EX, 3), "2026-01-02T10:00", "ativa", expressao=expr2,
                                ctx=ctx, sigla=sigla),
            entrada_do_registro(ident(I_EX, 4), "2026-01-05T10:00", "ativa", expressao=expr2,
                                ctx=ctx, sigla=sigla)]
        _registro_nas_pastas(ctx, cx.config, outro)
        # Nova invocação, novo contexto: a leitura desta execução é a do disco reescrito
        # (como o `__main__` cria um Contexto por comando); o snapshot da invocação
        # anterior não pode recusar esta gravação.
        cx = cx._copia(lidos={}, destino=None)
        cod, saida, erro = _roda_analise(lambda: E.cmd_versoes(
            cx, types.SimpleNamespace(base=sigla, expressao=expr, gravar=True)))
        depois = {e["id"]: e["estado"] for e in execucoes_gravadas(bx, sigla)}
        g.testa("`execucoes versoes` com base e expressão trata só o par pedido e deixa o "
                "outro par intocado",
                cod == Saida.OK and expr2 not in saida
                and depois == {ident(I_EX, 1): "vencido", ident(I_EX, 2): "ativa", ident(I_EX, 3): "ativa",
                               ident(I_EX, 4): "ativa"}, f"{cod.name} {erro[:120]} {depois}")
        # Versão impossível de gravar: REPROVADO nomeando a execução, sem gravar.
        invalido = {"bases": {bd: {"base": sigla, "execucoes": [
            entrada_do_registro(ident(I_EX, 1), "2026-01-01T10:00", "ativa", expressao=expr,
                                ctx=ctx, sigla=sigla),
            entrada_do_registro(ident(I_EX, 2), "2026-01-04T10:00", "ativa", status="falhou",
                                expressao=expr, ctx=ctx, sigla=sigla)]}}}
        _registro_nas_pastas(ctx, cx.config, invalido)
        cx = cx._copia(lidos={}, destino=None)
        antes = arquivo.read_bytes()
        cod, saida_v, acoes_v = acoes_de(lambda: E.cmd_versoes(
            cx, types.SimpleNamespace(base=None, expressao=None, gravar=True)))
        g.testa("`execucoes versoes --gravar`: par sem versão ativa sai com REPROVADO, "
                "nomeia a execução, não grava e indica a ação corretiva",
                cod == Saida.REPROVADO and ident(I_EX, 2) in saida_v
                and antes == arquivo.read_bytes() and len(acoes_v) == 1
                and "corrigir o `status` das execuções inválidas" in acoes_v[0]
                and "buscas versionar --gravar" in acoes_v[0]
                and "execução no Zotero é do pesquisador" in acoes_v[0],
                f"{cod.name} {saida_v[:200]} {acoes_v!r}")


def lotes_de_uma_consulta(ctx, g):
    """Coerência dos lotes de uma consulta em `problemas_registro`: execuções ativas da
    mesma base, expressão e texto são lotes de uma só exportação, com o mesmo retorno e a
    soma de `registros_lidos` igualando-o. O retorno divergente reprova com DADOS nomeando o
    grupo, as execuções, a soma e o retorno; oito lotes coerentes da ERIC não reprovam; e a
    prova desligada mostra que é esta a regra que reprova o caso divergente."""
    from .procedimentos import _desligada                            # noqa: PLC0415
    from ..busca import registro as R                                # noqa: PLC0415

    bases = ctx.protocolo()["bases"]
    geral = ctx.protocolo()["expressao_geral"]
    outra = (list(ctx.protocolo()["expressoes_complementares"]) or [geral])[0]
    por_sigla = {b["sigla"]: b for b in bases}
    if "wos" not in por_sigla or "eric" not in por_sigla:
        g.nao_executa("o protocolo não traz as bases wos e eric do cenário", quantos=4)
        return

    # O instante de importação é o mesmo para os lotes de uma consulta: na versão ativa
    # eles empatam e ficam ativos juntos, como no registro real (Ex.: os lotes da ERIC,
    # todos "2026-12-03T21:40:00-03:00").
    quando = "2026-12-03T21:40:00-03:00"

    def consulta(sigla, expressao, lotes):
        """{BDn: entradas ativas} da consulta, com `lotes` como (id, retorno, lidos,
        texto); os demais campos são os que a conferência do registro exige."""
        bd = por_sigla[sigla]["id"]
        return {bd: {"execucoes": [
            entrada_do_registro(id_execucao, quando, "ativa", lidos=lidos,
                                retorno=retorno, expressao=expressao, colecao="COL",
                                texto=texto, ctx=ctx, sigla=sigla)
            for id_execucao, retorno, lidos, texto in lotes]}}

    def problemas(sigla, expressao, lotes):
        return problemas_registro(ctx, consulta(sigla, expressao, lotes), bases)

    def lotes_wos():
        """Seis lotes da geral da WoS, um com retorno divergente (o lote recolocado)."""
        texto = "texto da geral da WoS"
        return [(ident(I_EX, 17), 3848, 50, texto), (ident(I_EX, 18), 4798, 1000, texto),
                (ident(I_EX, 19), 4798, 1000, texto), (ident(I_EX, 20), 4798, 1000, texto),
                (ident(I_EX, 21), 4798, 798, texto), (ident(I_EX, 22), 4798, 1000, texto)]

    probs = problemas("wos", geral, lotes_wos())
    g.testa("lotes: retorno divergente reprova com DADOS, nomeando o grupo, as execuções, "
            "a soma e o retorno",
            any(getattr(x, "codigo", None) == Saida.DADOS and f"wos {geral}" in x
                and ident(I_EX, 17) in x and ident(I_EX, 22) in x
                and "os registros lidos somam 4 848 para o retorno de 4 798" in x
                for x in probs),
            "; ".join(str(x) for x in probs[:3]))

    def lotes_eric():
        """Oito lotes coerentes da geral da ERIC: retorno 1 515, lidos somando 1 515."""
        texto = "texto da geral da ERIC"
        return [(ident(I_EX, 4), 1515, 200, texto), (ident(I_EX, 5), 1515, 200, texto),
                (ident(I_EX, 6), 1515, 200, texto), (ident(I_EX, 7), 1515, 200, texto),
                (ident(I_EX, 8), 1515, 200, texto), (ident(I_EX, 9), 1515, 200, texto),
                (ident(I_EX, 10), 1515, 200, texto), (ident(I_EX, 11), 1515, 115, texto)]
    g.testa("lotes: oito lotes da ERIC com o mesmo retorno e a soma dos lidos igualando-o "
            "não reprovam", problemas("eric", geral, lotes_eric()) == [],
            str(problemas("eric", geral, lotes_eric())[:2]))

    def lotes_particionadas():
        """Quatro textos de uma complementar da ERIC: expressão particionada em consultas distintas."""
        return [(ident(I_EX, 1), 67, 67, "texto A"), (ident(I_EX, 2), 10, 10, "texto B"),
                (ident(I_EX, 3), 7, 7, "texto C"), (ident(I_EX, 13), 0, 0, "texto D")]
    g.testa("lotes: textos diferentes partem a expressão em grupos próprios, sem reprovação "
            "pela regra", problemas("eric", outra, lotes_particionadas()) == [],
            str(problemas("eric", outra, lotes_particionadas())[:2]))

    def casos_lotes():
        p = problemas("wos", geral, lotes_wos())
        return Saida.DADOS if any(getattr(x, "codigo", None) == Saida.DADOS
                                  for x in p) else Saida.OK
    cod, texto = _desligada(R, "_problemas_lotes", lambda *a, **k: [], casos_lotes)
    g.testa("lotes: desligada a conferência, o retorno divergente deixa de reprovar e o "
            "caso falharia", cod == Saida.OK and not texto.strip(),
            f"{cod} {texto[:160]}")


def _execucoes_gravadas(bx, bd):
    """As execuções gravadas na base `bd`: lidas do `execucoes.toml` dela, na cópia em
    memória (alvo ausente: nenhuma) ou no disco."""
    sigla = bx.sigla_de_bd[bd]
    if getattr(bx.ctx, "_destino", None) is not None:
        texto = bx.ctx._destino.get(("fonte", sigla, "execucoes"))
        if texto is None:
            return []
        dado = le_texto(texto, caminho_do_registro(bx.ctx.config, sigla))[0]
        return (dado or {}).get("execucoes") or []
    return execucoes_gravadas(bx, sigla)


def _arquivos_das_pastas(bx):
    """{BDn: dado do `execucoes.toml` da base, ou None quando o arquivo não existe}, na
    forma que `problemas_registro` recebe. Na cópia em memória, "existe" é o alvo do
    destino presente; no disco, o arquivo existir."""
    if getattr(bx.ctx, "_destino", None) is not None:
        return {bd: ({"execucoes": _execucoes_gravadas(bx, bd)}
                     if bx.ctx._destino.get(("fonte", sigla, "execucoes")) is not None
                     else None)
                for bd, sigla in bx.sigla_de_bd.items()}
    return {bd: ({"execucoes": execucoes_gravadas(bx, sigla)}
                 if caminho_do_registro(bx.config, sigla).exists() else None)
            for bd, sigla in bx.sigla_de_bd.items()}


def _re_semeia_o_registro(bx):
    """Refaz a semeadura das fontes (o que os leitores do `Contexto`, `_le_registro`, veem) a
    partir do destino em memória, onde `E.registrar` e a deduplicação gravaram o registro
    corrente, e descarta o memo do registro: a próxima leitura de `bx.registro` o
    reconstruirá da semente, e o objeto memo antigo não fica defasado."""
    fontes = {}
    for x in bx.d["bases"]:
        bruta = bx.ctx._fontes.get(x["sigla"]) or {}
        fontes[x["sigla"]] = {**bruta, "arquivos": {
            **(bruta.get("arquivos") or {}),
            "execucoes": bx.ctx._destino.get(("fonte", x["sigla"], "execucoes"))},
            "estranhos": bruta.get("estranhos") or []}
    bx.ctx = bx.ctx.com_fontes(fontes)
    bx._registro = None


def _patches(fake):
    return sum(1 for m, _, _ in fake.pedidos if m == "PATCH")


def _entrada(chave, doi, titulo, base="B", execucao=ident(I_EX, 1), colecao="COL"):
    """Entrada sintética do plano de deduplicação."""
    return {"bd": ident(I_BD, 0), "base": base, "execucao": execucao, "identificador": "x",
            "colecao": colecao, "item": {},
            "campos": {"chave_item": chave, "doi": doi, "titulo": titulo}}


def plano_de_duplicatas(ctx, g):
    """Plano e contagem da deduplicação: chave exata (inclusive DOI com prefixo de URL ou
    `doi:`), par duvidoso, registro sem chave e soma das removidas, em `D.plano` e `D._relato`
    puros; a prova da normalização da chave; e o comando sobre um cenário real em memória — a
    mesclagem reprova e não grava, e a mesma DOI em duas bases é uma duplicata relatada."""
    p = D.plano([_entrada("A", "10.1/x", "Mesmo estudo"),
                 _entrada("B", "10.1/x", "Mesmo estudo", base="C"),
                 _entrada("C", "10.1/y", "Mesmo estudo"),
                 _entrada("D", "", "Sem DOI igual"),
                 _entrada("E", "", "Sem doi IGUAL"),
                 _entrada("F", "", ""),
                 _entrada("G", "", "")])
    movidos = [(m["campos"]["chave_item"], x["campos"]["chave_item"]) for m, x, _ in p.grupos]
    g.testa("plano: mesmo DOI e, sem DOI, mesmo título normalizado são duplicatas; fica a "
            "primeira", movidos == [("A", "B"), ("D", "E")], str(movidos))
    g.testa("plano: título igual com DOI diferente não é duplicata e é par duvidoso",
            [(a["campos"]["chave_item"], d["campos"]["chave_item"])
             for a, d, _ in p.duvidosos] == [("A", "C")], str(p.duvidosos)[:120])
    g.testa("plano: registros sem DOI e sem título não se agrupam e são relatados",
            [e["campos"]["chave_item"] for e in p.vazios] == ["F", "G"],
            str([e["campos"]["chave_item"] for e in p.vazios]))
    pref = D.plano([_entrada("A2", "10.1111/EXSY.12246", "Estudo com prefixo"),
                    _entrada("B2", "https://doi.org/10.1111/exsy.12246", "Estudo com prefixo"),
                    _entrada("C2", "doi:10.2/b", "Estudo com prefixo doi:"),
                    _entrada("D2", "10.2/B", "Estudo com prefixo doi:")])
    movidos_pref = [(m["campos"]["chave_item"], x["campos"]["chave_item"])
                    for m, x, _ in pref.grupos]
    g.testa("plano: mesmo DOI com e sem prefixo de URL, e com e sem `doi:`, é duplicata",
            movidos_pref == [("A2", "B2"), ("C2", "D2")], str(movidos_pref))
    g.testa("chave: a exportação com `doi:`, a semente na outra caixa e o DOI com URL dão a "
            "mesma chave de deduplicação",
            chave_dedup({"doi": "doi:10.1/a", "titulo": "T"})
            == chave_dedup({"doi": "10.1/A", "titulo": "T"})
            == chave_dedup({"doi": "https://doi.org/10.1/a", "titulo": "T"})
            == "doi:10.1/a",
            chave_dedup({"doi": "doi:10.1/a", "titulo": "T"}))
    # Prova da normalização da chave (delta controle-de-duplicatas): com a regra antiga —
    # caixa baixa apenas —, o mesmo DOI com e sem prefixo deixa de casar; o caso falharia.
    def so_caixa_baixa(valor):
        return str(valor or "").strip().lower()

    def com_a_normalizacao_desligada():
        p_ = D.plano([_entrada("A3", "10.1111/EXSY.12246", "Estudo com prefixo"),
                      _entrada("B3", "https://doi.org/10.1111/exsy.12246", "Estudo com prefixo")])
        return Saida.OK if not p_.grupos else Saida.DADOS

    from ..busca import registro as R                                # noqa: PLC0415
    from .procedimentos import _desligada                            # noqa: PLC0415
    cod, _ = _desligada(R, "normaliza_doi", so_caixa_baixa,
                        com_a_normalizacao_desligada)
    g.testa("prova: com a normalização da chave desligada (caixa baixa apenas), o mesmo DOI "
            "com e sem prefixo deixa de ser duplicata — o caso falharia",
            cod == Saida.OK, f"{cod.name}")
    m = D.plano([_entrada("A", "10.1/x", "Mesmo item", execucao=ident(I_EX, 1), colecao="COL1"),
                 _entrada("A", "10.1/x", "Mesmo item", execucao=ident(I_EX, 2), colecao="COL2")])
    g.testa("plano: mesmo item em duas coleções de execução é mesclagem e fica fora do plano",
            len(m.mesclados) == 1 and not m.grupos,
            f"{len(m.mesclados)} {m.grupos}")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        D._relato(p, {}, [], "moveria")
    g.testa("relato: nomeia o par duvidoso e os registros sem chave",
            "Pares duvidosos" in out.getvalue() and "sem DOI e sem título" in out.getvalue(),
            out.getvalue()[:120])
    registro = {"bases": {ident(I_BD, 1): {"base": "a", "execucoes": [
        {"id": ident(I_EX, 1), "registros_lidos": 40, "duplicatas_removidas": 3},
        {"id": ident(I_EX, 2), "registros_lidos": 60, "duplicatas_removidas": 5}]}}}
    consultas = [{"execucao": f"{ident(I_BD, 1)}/{ident(I_EX, 1)}"},
                 {"execucao": f"{ident(I_BD, 1)}/{ident(I_EX, 2)}"}]
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        D._relato(D.Plano(), registro, consultas, "moveria")
    g.testa("contagem: 3 + 5 removidas somam 8 e os únicos são 100 − 8",
            D.contagem(registro, consultas) == (100, 8) and "únicos: 92" in out.getvalue()
            and "primeira filtragem" in out.getvalue(), out.getvalue()[-160:])

    b0, sigla1, motivos = _base_que_compoe(ctx)
    if sigla1 is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(motivos),
                      quantos=2)
        return
    sigla2 = _segunda_base_legivel(ctx, b0, sigla1)
    if sigla2 is None:
        g.nao_executa("nenhuma segunda base com composição legível", quantos=2)
        return
    quando, filtros = "2026-01-01T10:00:00-03:00", {"ano": "2020-2026"}
    bd1, bd2 = b0.bd_de[sigla1], b0.bd_de[sigla2]
    with tempfile.TemporaryDirectory() as tmp:
        raiz = pathlib.Path(tmp)
        cx, b = _cenario_de_registro_em_memoria(ctx, raiz / "mesclagem")
        fake = _FakeZotero(cx.config.valor("zotero.search_collection"))
        arq1 = raiz / "base1.ris"
        arq1.write_bytes(_ris_dedup([("Estudo X da primeira base", 2020, "10.0000/plano.x")]))
        arq2 = raiz / "base2.ris"
        arq2.write_bytes(_ris_dedup([("Estudo Y da segunda base", 2021, "10.0000/plano.y")]))

        def registra_mescla(bx, sigla_, arq_):
            return _roda_analise(lambda: E.registrar(
                _zotero_de(bx, fake), sigla_, bx.geral, arq_, 1,
                data_hora=quando, filtros=filtros))

        cod1, _, erro1 = registra_mescla(b, sigla1, arq1)
        cod2, _, erro2 = registra_mescla(b, sigla2, arq2)
        colecao2 = (_execucoes_gravadas(b, bd2) or [{}])[0].get("colecao_zotero")
        # O item da primeira base entra também na coleção da segunda: mesclagem no Zotero.
        fake.itens[next(iter(fake.itens))]["data"]["collections"].append(colecao2)
        _re_semeia_o_registro(b)
        cod, out, acoes_m = acoes_de(lambda: D.deduplicar(_zotero_de(b, fake), gravar=True))
        g.testa("comando real: o mesmo item em duas coleções de execução é mesclagem, "
                "reprova, não grava e indica a ação corretiva",
                cod1 == Saida.OK and cod2 == Saida.OK and cod == Saida.REPROVADO
                and "mesclagem" in out and "nada foi alterado" in out and _patches(fake) == 0
                and len(acoes_m) == 1
                and "desfazer no Zotero a mesclagem" in acoes_m[0]
                and "corpus deduplicar --gravar" in acoes_m[0]
                and "a execução no Zotero é do pesquisador" in acoes_m[0],
                f"{cod.name} {out[-160:]} {acoes_m!r}")

        cx3, b3 = _cenario_de_registro_em_memoria(ctx, raiz / "duplicata")
        fake3 = _FakeZotero(cx3.config.valor("zotero.search_collection"))
        dup1 = raiz / "dup1.ris"
        dup1.write_bytes(_ris_dedup([("Estudo X repetido", 2020, "10.0000/plano.dup")]))
        dup2 = raiz / "dup2.ris"
        dup2.write_bytes(_ris_dedup([("Estudo Y repetido", 2021, "10.0000/plano.dup")]))

        def registra_dup(bx, sigla_, arq_):
            return _roda_analise(lambda: E.registrar(
                _zotero_de(bx, fake3), sigla_, bx.geral, arq_, 1,
                data_hora=quando, filtros=filtros))

        registra_dup(b3, sigla1, dup1)
        registra_dup(b3, sigla2, dup2)
        _re_semeia_o_registro(b3)
        cod, out, _ = _roda_analise(lambda: D.deduplicar(_zotero_de(b3, fake3), gravar=False))
        g.testa("comando real: a mesma DOI em duas bases é uma duplicata, relatada sem gravar",
                cod == Saida.OK and "Duplicatas: 1." in out, f"{cod.name} {out[-140:]}")


def registro_e_dedup(ctx, g):
    """Registro novo, importação, cache e deduplicação, com cliente simulado.

    O caso exige o comportamento observável de cada etapa: campos do registro, cache com os
    registros originais, ensaio seco sem escrita, movimento de uma duplicata só no corpus,
    preservação de outra pertença, contagem e recomposição do cache. Cada recusa prova que
    reprova: importação parcial, movimento recusado, duplicata remanescente, item movido
    ausente e falta de filtro.
    """
    # Nenhuma base real declara piloto de fidelidade (decisão do pesquisador): o caso
    # declara o estatuto na cópia em memória, que regenera o procedimento, sem tocar a pasta.
    ctx, _ = com_piloto_de_fidelidade(ctx, ctx.protocolo())
    b, sigla, motivos = _base_que_compoe(ctx)
    if sigla is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(motivos),
                      quantos=24)
        return
    registros = [(f"Estudo sintético {k}", 2020 + k, doi)
                 for k, doi in enumerate(("10.0000/autoteste.dedup.1",
                                          "10.0000/autoteste.dedup.1",
                                          "10.0000/autoteste.dedup.3"))]
    quando, filtros = "2026-01-01T10:00:00-03:00", {"ano": "2020-2026"}
    bd = b.bd_de[sigla]
    with tempfile.TemporaryDirectory() as tmp:
        raiz = pathlib.Path(tmp)
        pasta = raiz / "principal"
        cx, b = _cenario_de_registro_em_memoria(ctx, pasta)
        chave_buscas = cx.config.valor("zotero.search_collection")
        arquivo = raiz / "execucao.ris"
        arquivo.write_bytes(_ris_dedup(registros))
        complementar = raiz / "complementar.ris"
        complementar.write_bytes(_ris_dedup([("Estudo sintético na complementar", 2021,
                                       "10.0000/autoteste.dedup.1"),
                                      ("Estudo sintético só da complementar", 2022,
                                       "10.0000/autoteste.dedup.9")]))

        def registra(bx, fake, arq=arquivo, expr=None, n=len(registros), sem_filtro=False):
            return _roda_analise(lambda: E.registrar(
                _zotero_de(bx, fake), sigla, expr or bx.geral, arq, n, data_hora=quando,
                filtros=None if sem_filtro else filtros,
                sem_filtro=sem_filtro))

        fake = _FakeZotero(chave_buscas)
        cod, _, erro = registra(b, fake)
        ex = (_execucoes_gravadas(b, bd) or [{}])[0]
        g.testa("registro: execução com identificador, filtros, texto e coleção",
                cod == Saida.OK and ex.get("identificador") and ex.get("filtros")
                and ex.get("texto") and ex.get("colecao_zotero")
                and ex.get("registros_lidos") == len(registros), f"{cod.name} {erro[:100]}")
        divergente = len(registros) + 7
        cod, texto_div, acoes_div = acoes_de(lambda: E.registrar(
            _zotero_de(b, fake), sigla, b.geral, arquivo, divergente, data_hora=quando,
            filtros=filtros))
        g.testa("retorno divergente sem justificar: REPROVADO com a ação de conferir o "
                "arquivo e de repetir com --justificar",
                cod == Saida.REPROVADO and "RECUSADO" in texto_div
                and f"declarou {divergente} registros" in texto_div
                and len(acoes_div) == 1
                and "conferir o arquivo exportado" in acoes_div[0]
                and f"--retorno {divergente}" in acoes_div[0]
                and '--justificar "motivo" --gravar' in acoes_div[0]
                and "execução no Zotero é do pesquisador" in acoes_div[0]
                and len(_execucoes_gravadas(b, bd)) == 1,
                f"{cod.name} {texto_div[:160]} {acoes_div!r}")
        cache = cx.config.caminho("temporarios.execucoes") / sigla / f"{ex.get('identificador')}.ris"
        g.testa("registro: cache com os registros originais",
                cache.exists() and sum(1 for x in cache.read_text(encoding="utf-8")
                                       .splitlines() if x.startswith("ER  -")) == len(registros),
                str(cache))
        marca, motivo = ZP.le_marcador(cache)
        g.testa("registro: o cache é a cópia baixada do Zotero, com marcador da coleção e "
                "dos itens",
                cache.exists() and marca is not None
                and marca.get("colecao") == ex.get("colecao_zotero")
                and marca.get("biblioteca") and len(marca.get("itens") or {}) == len(registros),
                f"{cache} {motivo} {(marca or {}).get('colecao')}")
        g.testa("importação: a coleção tem um item por registro",
                len(fake.itens) == len(registros), str(len(fake.itens)))
        item = next(iter(fake.itens.values()))["data"]
        g.testa("importação: título, DOI, ano, autores, etiquetas, idioma e tipo no item",
                item.get("title") and item.get("DOI") and item.get("date")
                and item.get("creators") and item.get("tags") and item.get("language")
                and item.get("itemType") == "journalArticle", str(item)[:160])
        doc = _arquivos_das_pastas(b)
        todos = b.d["bases"]
        g.testa("registro novo: `dados validar` não reprova",
                not problemas_registro(cx, doc, todos),
                str(problemas_registro(cx, doc, todos)[:1]))
        copia = copy.deepcopy(doc)
        copia[bd]["execucoes"][0].pop("filtros")
        g.testa("registro novo: execução sem `filtros` reprova",
                bool(problemas_registro(cx, copia, todos)))
        copia = copy.deepcopy(doc)
        copia[bd]["execucoes"][0]["identificador"] = ""
        g.testa("registro novo: execução sem `identificador` reprova e não se resolve por "
                "caminho de arquivo",
                any("sem `identificador`" in x for x in problemas_registro(cx, copia, todos)),
                str(problemas_registro(cx, copia, todos)[:1]))
        n_itens = len(fake.itens)
        registra(b, fake)
        g.testa("retomada: repetir o mesmo registro não importa item de novo nem duplica a "
                "execução",
                len(fake.itens) == n_itens and len(_execucoes_gravadas(b, bd)) == 1,
                str(len(fake.itens)))

        # A execução direta de complementar traz a mesma duplicata e fica fora do corpus: a
        # deduplicação não a toca.
        # Só a complementar que o procedimento da base prevê executar (piloto de fidelidade)
        # tem consulta; sem ela, os dois casos não rodam.
        expressoes_base = da_base(cx, b.d, sigla).composicao.expressoes
        direta = next((c for c in b.complementares
                       if expressoes_base.get(c, {}).get("consultas")), None)
        exec_col = ex["colecao_zotero"]
        itens_complementar, complementar_col = set(), None
        if direta is None:
            g.nao_executa(f"{sigla}: nenhuma complementar com consulta no procedimento da "
                          f"base; a execução direta de complementar não se registra", quantos=2)
        else:
            cod, _, erro = registra(b, fake, complementar, direta, 2)
            complementar_col = next((e["colecao_zotero"] for e in _execucoes_gravadas(b, bd)
                                     if e["expressao"] == direta), None)
            g.testa("complementar registrada, com a duplicata da geral",
                    cod == Saida.OK and complementar_col is not None,
                    f"{cod.name} {erro[:100]}")
            itens_complementar = {k for k, i in fake.itens.items()
                                  if complementar_col in i["data"]["collections"]}
        movido = [k for k, i in fake.itens.items()
                  if exec_col in i["data"]["collections"]
                  and i["data"].get("DOI") == "10.0000/autoteste.dedup.1"][1]
        fake.itens[movido]["data"]["collections"].append("OUTRA")
        n_patch = _patches(fake)
        _re_semeia_o_registro(b)
        cod, out, erro = _roda_analise(lambda: D.deduplicar(_zotero_de(b, fake), gravar=False))
        g.testa("deduplicação sem --gravar: relata a duplicata e não escreve",
                cod == Saida.OK and "Duplicatas: 1." in out and n_patch == _patches(fake),
                f"{cod.name} {erro[:100]} {out[-120:]}")
        _re_semeia_o_registro(b)
        cod, out, erro = _roda_analise(lambda: D.deduplicar(_zotero_de(b, fake), gravar=True))
        ex = _execucoes_gravadas(b, bd)[0]
        g.testa("deduplicação --gravar: move uma duplicata, grava a contagem e relata os "
                "únicos depois do movimento",
                cod == Saida.OK and ex.get("duplicatas_removidas") == 1
                and [d.get("item") for d in ex.get("duplicatas") or []] == [movido]
                and f"únicos: {len(registros) - 1}" in out,
                f"{cod.name} {erro[:100]} {out[-120:]}")
        cols = fake.itens[movido]["data"]["collections"]
        g.testa("deduplicação --gravar: o item sai da coleção da execução, entra em "
                "`duplicatas` e mantém a outra pertença",
                exec_col not in cols and "OUTRA" in cols
                and any(fake.cols.get(c, ("",))[0] == D.NOME_DUPLICATAS for c in cols),
                str(cols))
        alvos = {c.rstrip("/").split("/")[-1] for m, c, _ in fake.pedidos if m == "PATCH"}
        if direta is not None:
            g.testa("deduplicação: a complementar, fora do corpus, não é movida nem contada",
                    not (alvos & itens_complementar) and len(itens_complementar) == 2
                    and all(complementar_col in fake.itens[k]["data"]["collections"]
                            for k in itens_complementar)
                    and f"lidos: {len(registros)};" in out, f"{sorted(alvos)} {out[-160:]}")
        n_patch = _patches(fake)
        _re_semeia_o_registro(b)
        cod, _, erro = _roda_analise(lambda: D.deduplicar(_zotero_de(b, fake), gravar=True))
        ex2 = _execucoes_gravadas(b, bd)[0]
        g.testa("deduplicação repetida: não move de novo nem soma a contagem",
                cod == Saida.OK and ex2.get("duplicatas_removidas") == 1
                and n_patch == _patches(fake), f"{cod.name} {erro[:100]}")
        n_itens = len(fake.itens)
        _re_semeia_o_registro(b)
        cod, _, erro = registra(b, fake)
        g.testa("execução já deduplicada: reimportar reprova sem reimportar a duplicata",
                cod == Saida.DADOS and len(fake.itens) == n_itens, f"{cod.name} {erro[:100]}")
        cod, _, erro = _roda_analise(lambda: E.obter(_zotero_de(b, fake), sigla, b.geral))
        g.testa("reobtenção: recompõe o cache com os registros movidos",
                cod == Saida.OK and sum(1 for x in cache.read_text(encoding="utf-8")
                                       .splitlines() if x.startswith("ER  -"))
                == len(registros), f"{cod.name} {erro[:100]}")
        antes = cache.read_bytes()
        guardado = fake.itens.pop(movido)
        cod, _, erro = _roda_analise(lambda: E.obter(_zotero_de(b, fake), sigla, b.geral))
        g.testa("reobtenção com item movido ausente: DADOS, nomeia o item e não altera o cache",
                cod == Saida.DADOS and movido in erro and cache.read_bytes() == antes,
                f"{cod.name} {erro[:100]}")
        fake.itens[movido] = guardado
        _re_semeia_o_registro(b)
        cod, _, erro = _roda_analise(lambda: derivar(b))
        saida_reg = cx.config.saida("registros")
        g.testa("derivação lê o registro novo e o cache, com os três registros",
                cod == Saida.OK and saida_reg.exists()
                and len(_linhas_csv(saida_reg)) == len(registros), f"{cod.name} {erro[:100]}")
        n_itens = len(fake.itens)
        cod, _, _ = _roda_analise(lambda: E.registrar(
            _zotero_de(b, fake), sigla, b.geral, arquivo, len(registros)))
        g.testa("registro sem --filtro: USO antes de qualquer pedido ao Zotero",
                cod == Saida.USO and len(fake.itens) == n_itens, cod.name)

        pasta5 = raiz / "sem_filtro"
        cx5, b5 = _cenario_de_registro_em_memoria(ctx, pasta5)
        fake5 = _FakeZotero(chave_buscas)
        cod, _, erro = registra(b5, fake5, sem_filtro=True)
        ex5 = (_execucoes_gravadas(b5, bd) or [{}])[0]
        doc5 = _arquivos_das_pastas(b5)
        g.testa("registro com --sem-filtro: `filtros` vazio, grava, e `dados validar` aceita",
                cod == Saida.OK and ex5.get("filtros") == {}
                and not problemas_registro(cx5, doc5, b5.d["bases"]),
                f"{cod.name} {erro[:120]} {ex5.get('filtros')}")
        cod, _, erro = _roda_analise(lambda: E.registrar(
            _zotero_de(b5, fake5), sigla, b5.geral, arquivo, len(registros), data_hora=quando,
            filtros=["ano=2020"], sem_filtro=True))
        g.testa("--sem-filtro com --filtro: USO, nada registrado",
                cod == Saida.USO and "--sem-filtro" in erro
                and len(_execucoes_gravadas(b5, bd)) == 1, f"{cod.name} {erro[:120]}")
        from ..__main__ import _parser                            # noqa: PLC0415
        _, grupos_ = _parser()
        sub_ = next(x for x in grupos_["buscas"]._actions if x.choices)
        ajuda = " ".join(sub_.choices["importar"].format_help().split())
        g.testa("a ajuda de `buscas importar` mostra `--sem-filtro` e a exclusão de "
                "`--filtro`", "--sem-filtro" in ajuda and "filtros" in ajuda
                and "Exclui --filtro" in ajuda, ajuda[:300])

        # Importação parcial: a coleção fica sem um item, e nada é registrado.
        pasta2 = raiz / "parcial"
        _, b2 = _cenario_de_registro_em_memoria(ctx, pasta2)
        parcial = _FakeSemSegundoItem(chave_buscas)
        cod, _, erro = registra(b2, parcial)
        g.testa("importação parcial: FONTE_EXTERNA, nomeia a coleção e não grava a execução",
                cod == Saida.FONTE_EXTERNA and "coleção" in erro
                and not _execucoes_gravadas(b2, bd), f"{cod.name} {erro[:100]}")
        cod, _, erro = registra(b2, parcial)
        g.testa("importação parcial retomada: importa só o que falta e registra",
                cod == Saida.OK and len(parcial.itens) == len(registros)
                and len(_execucoes_gravadas(b2, bd)) == 1, f"{cod.name} {erro[:100]}")

        # Movimento recusado: para no primeiro, sem nova tentativa e sem gravar contagem.
        pasta3 = raiz / "recusa"
        _, b3 = _cenario_de_registro_em_memoria(ctx, pasta3)
        recusa = _FakeRecusaPatch(chave_buscas)
        tres = raiz / "tres.ris"
        tres.write_bytes(_ris_dedup(registros[:2] + [("Estudo sintético 9", 2024,
                                                      "10.0000/autoteste.dedup.1")]))
        registra(b3, recusa, tres)
        _re_semeia_o_registro(b3)
        cod, _, erro = _roda_analise(lambda: D.deduplicar(_zotero_de(b3, recusa), gravar=True))
        ex3 = (_execucoes_gravadas(b3, bd) or [{}])[0]
        g.testa("movimento recusado: FONTE_EXTERNA no primeiro PATCH, sem nova tentativa e "
                "sem contagem gravada",
                cod == Saida.FONTE_EXTERNA and _patches(recusa) == 1
                and ex3.get("duplicatas_removidas") == 0, f"{cod.name} {erro[:100]}")

        # Movimento sem efeito: a conferência depois de --gravar reprova a remanescente.
        pasta4 = raiz / "remanescente"
        _, b4 = _cenario_de_registro_em_memoria(ctx, pasta4)
        sem_efeito = _FakePatchSemEfeito(chave_buscas)
        registra(b4, sem_efeito)
        _re_semeia_o_registro(b4)
        cod, texto_r, acoes_r = acoes_de(
            lambda: D.deduplicar(_zotero_de(b4, sem_efeito), gravar=True))
        restou = [x for x in texto_r.splitlines() if " restou " in x]
        g.testa("conferência depois de --gravar: duplicata remanescente reprova, nomeia os "
                "dois itens e a coleção, e indica a ação corretiva",
                cod == Saida.REPROVADO and len(restou) == 1
                and restou[0].count("coleção") == 2 and len(acoes_r) == 1
                and "revisar no Zotero as duplicatas restantes" in acoes_r[0]
                and "corpus deduplicar --gravar" in acoes_r[0]
                and "execução no Zotero é do pesquisador" in acoes_r[0],
                f"{cod.name} {texto_r[-200:]} {acoes_r!r}")


class _FakeFalhaNaColecao(_FakeZotero):
    """Falha, com FonteExterna, na criação da coleção de execução de número `falha_em`
    (1 = a primeira); as coleções de base não contam."""

    def __init__(self, chave="BUSCAS", falha_em=None):
        super().__init__(chave)
        self.falha_em, self.execucoes = falha_em, 0

    def pedido(self, metodo, caminho, corpo=None, cabecalhos=None, aceitar=()):
        if metodo == "POST" and caminho.rstrip("/").endswith("/collections") \
                and " " in corpo[0]["name"]:
            self.execucoes += 1
            if self.execucoes == self.falha_em:
                self.pedidos.append((metodo, caminho, corpo))
                raise FonteExterna(f"HTTP 503 (simulado) em POST {caminho}")
        return super().pedido(metodo, caminho, corpo, cabecalhos, aceitar)


def importacao_por_manifesto(ctx, g):
    """`execucoes importar --lote`: conferência prévia sem Zotero, recusa conjunta com o código
    mais grave, importação sequencial, pulo da já registrada e parada em FONTE_EXTERNA, com a
    retomada pela repetição do manifesto."""
    import argparse                                                  # noqa: PLC0415
    b, sigla, motivos = _base_que_compoe(ctx)
    if sigla is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(motivos))
        return
    bd = b.bd_de[sigla]
    with tempfile.TemporaryDirectory() as tmp:
        raiz = pathlib.Path(tmp)
        arquivos = []
        for k in range(4):
            arq = raiz / f"exportacao_{k + 1}.ris"
            arq.write_bytes(_ris_dedup([(f"Estudo do manifesto {k}.{j}", 2020 + j,
                                         f"10.0000/autoteste.lote.{k}.{j}")
                                        for j in range(k + 1)]))
            arquivos.append((arq, k + 1))

        def manifesto(nome, entradas):
            linhas = []
            for e in entradas:
                linhas.append("[[execucoes]]")
                for c, v in e.items():
                    if isinstance(v, dict):
                        v = "{ " + ", ".join(f'{x} = "{y}"' for x, y in v.items()) + " }"
                    elif isinstance(v, bool):
                        v = "true" if v else "false"
                    elif isinstance(v, str):
                        v = json.dumps(v, ensure_ascii=False)
                    linhas.append(f"{c} = {v}")
                linhas.append("")
            arq = raiz / nome
            arq.write_text("\n".join(linhas), encoding="utf-8")
            return str(arq)

        def entrada(k, **mud):
            arq, n = arquivos[k]
            e = {"base": sigla, "expressao": b.geral, "arquivo": str(arq), "retorno": n,
                 "data_hora": f"2026-01-0{k + 1}T10:00:00-03:00",
                 "filtros": {"ano": "2020-2026"}}
            e.update(mud)
            return e
        validas = [entrada(k) for k in range(4)]
        chave_buscas = ctx.config.valor("zotero.search_collection")

        def roda(bx, man, fake):
            return _roda_analise(lambda: E.importar_lote(_zotero_de(bx, fake), man))

        # Aceito: as quatro, em sequência, cada uma na sua coleção.
        _, b1 = _cenario_de_registro(ctx, raiz / "aceito")
        fake = _FakeZotero(chave_buscas)
        man = manifesto("aceito.toml", validas)
        cod, out, erro = roda(b1, man, fake)
        ex = _execucoes_gravadas(b1, bd)
        cols = {e.get("colecao_zotero") for e in ex}
        g.testa("manifesto aceito: quatro execuções registradas, cada uma na sua coleção",
                cod == Saida.OK and len(ex) == 4 and len(cols) == 4
                and len(fake.itens) == sum(n for _, n in arquivos),
                f"{cod.name} {len(ex)} {erro[:120]}")

        # Recusa antes do Zotero: arquivo inexistente na terceira entrada.
        _, b2 = _cenario_de_registro(ctx, raiz / "recusa")
        fake = _FakeZotero(chave_buscas)
        recusada = [validas[0], validas[1],
                    entrada(2, arquivo=str(raiz / "nao_existe.ris")), validas[3]]
        cod, out, erro = roda(b2, manifesto("recusa.toml", recusada), fake)
        g.testa("recusa antes do Zotero: DADOS, nenhuma importada, nenhum pedido ao Zotero, "
                "a recusa listada",
                cod == Saida.DADOS and not fake.pedidos and not _execucoes_gravadas(b2, bd)
                and "execucoes[3]" in erro and "nao_existe.ris" in erro,
                f"{cod.name} {len(fake.pedidos)} {erro[:160]}")
        duas = [entrada(0, retorno=99), validas[1],
                entrada(2, arquivo=str(raiz / "nao_existe.ris")), validas[3]]
        cod, out, erro = roda(b2, manifesto("duas.toml", duas), fake)
        g.testa("duas recusas: ambas listadas, o código mais grave (DADOS sobre REPROVADO), "
                "nada importado",
                cod == Saida.DADOS and "execucoes[1]" in erro and "execucoes[3]" in erro
                and not fake.pedidos and not _execucoes_gravadas(b2, bd),
                f"{cod.name} {erro[:200]}")
        cod, out, erro = roda(b2, manifesto("sem_filtros.toml",
                                            [{k: v for k, v in validas[0].items()
                                              if k != "filtros"}]), fake)
        g.testa("entrada sem campo obrigatório (`filtros`): USO, nada importado",
                cod == Saida.USO and "filtros" in erro and not fake.pedidos,
                f"{cod.name} {erro[:120]}")

        _, b_semf = _cenario_de_registro(ctx, raiz / "sem_filtro_lote")
        fake_semf = _FakeZotero(chave_buscas)
        cod, out, erro = roda(b_semf, manifesto("sem_filtro.toml",
                                                [entrada(0, filtros={}, sem_filtro=True)]),
                              fake_semf)
        ex4 = _execucoes_gravadas(b_semf, bd)
        g.testa("manifesto com `sem_filtro = true` e `filtros` vazio: importa com filtros "
                "vazio", cod == Saida.OK and len(ex4) == 1
                and ex4[0].get("filtros") == {}, f"{cod.name} {erro[:120]}")
        cod, out, erro = roda(b2, manifesto("filtros_vazio.toml", [entrada(0, filtros={})]),
                              fake)
        g.testa("manifesto com `filtros` vazio e sem `sem_filtro`: USO, nada importado",
                cod == Saida.USO and "sem_filtro" in erro and not fake.pedidos,
                f"{cod.name} {erro[:120]}")

        # Retomada: falha externa na terceira; a repetição pula as duas registradas.
        _, b3 = _cenario_de_registro(ctx, raiz / "retomada")
        falha = _FakeFalhaNaColecao(chave_buscas, falha_em=3)
        man = manifesto("retomada.toml", validas)
        cod, out, erro = roda(b3, man, falha)
        ex = _execucoes_gravadas(b3, bd)
        g.testa("falha externa na terceira: FONTE_EXTERNA, duas registradas, a terceira e a "
                "quarta listadas como não importadas",
                cod == Saida.FONTE_EXTERNA and len(ex) == 2 and "execucoes[3]" in out
                and "execucoes[4]" in out
                and out.index("Não importadas") < out.index("execucoes[3]"),
                f"{cod.name} {len(ex)} {out[-200:]} {erro[:100]}")
        pedidos_falha = falha.execucoes
        g.testa("parada sem nova tentativa: nenhuma coleção de execução criada depois da "
                "falha", pedidos_falha == 3, f"{pedidos_falha}")
        falha.falha_em = None
        cod, out, erro = roda(b3, man, falha)
        ex = _execucoes_gravadas(b3, bd)
        g.testa("retomada: pula as duas registradas, listando-as, e importa as restantes",
                cod == Saida.OK and len(ex) == 4 and out.count("Pulada") == 2
                and "execucoes[1]" in out and "execucoes[2]" in out
                and len(falha.itens) == sum(n for _, n in arquivos),
                f"{cod.name} {len(ex)} {out[-200:]} {erro[:100]}")

        # Uso: --lote com argumento individual; sem --lote, faltam os posicionais.
        def ns(**k):
            base = dict(lote=None, base=None, expressao=None, arquivo=None, retorno=None,
                        data_hora=None, texto=None, filtro=[], sem_filtro=False,
                        justificar="")
            base.update(k)
            return argparse.Namespace(**base)
        lote_com = ns(lote="m.toml", base=sigla, expressao=ident(I_EB, 4), arquivo="a.ris")
        cod, _, erro = _roda_analise(lambda: E.recusa_lote_com_individual(lote_com))
        g.testa("--lote com argumento posicional: USO, nomeando-os",
                cod == Saida.USO and "BASE" in erro and "ARQUIVO" in erro, f"{cod.name}")
        cod, _, erro = _roda_analise(lambda: E.recusa_lote_com_individual(
            ns(lote="m.toml", filtro=["ano=2020"])))
        g.testa("--lote com opção individual (--filtro): USO", cod == Saida.USO
                and "--filtro" in erro, f"{cod.name}")
        cod, _, erro = _roda_analise(lambda: E.recusa_lote_com_individual(ns()))
        g.testa("sem --lote e sem BASE EXPRESSAO ARQUIVO: USO", cod == Saida.USO,
                f"{cod.name}")


def defasagem_na_importacao(ctx, g):
    """`execucoes importar` recusa, antes do Zotero e sem gravar, a STR defasada em qualquer
    faceta (bloqueia toda base) e o procedimento defasado da própria base; o procedimento
    defasado de outra base não bloqueia, e o lote com uma base defasada não importa nenhuma
    entrada. Cada caso de recusa se demonstra com a guarda desligada: a importação passa e o
    caso deixa de reprovar."""
    from .procedimentos import _desligada
    from . import dado_protocolo as DP
    from ..busca import registro as R

    b, sigla, motivos = _base_que_compoe(ctx)
    if sigla is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(motivos))
        return
    d = ctx.protocolo()
    fid = next(iter(d["strings"]))
    sid = d["strings"][fid]["id"]
    defasada = DP.troca_string(DP.textos(ctx), fid, lambda _: '("termo inventado sem origem")')
    outra = _segunda_base_legivel(ctx, b, sigla)
    chave = ctx.config.valor("zotero.search_collection")
    bd = b.bd_de[sigla]
    defasado = "procedimento defasado pelo autoteste\n"
    quando, filtros = "2026-01-01T10:00:00-03:00", {"ano": "2020-2026"}
    with tempfile.TemporaryDirectory() as tmp:
        raiz = pathlib.Path(tmp)
        arq = raiz / "execucao.ris"
        arq.write_bytes(_ris_dedup([("Estudo da importação defasada", 2022,
                                     "10.0000/autoteste.defasagem.1")]))

        def cenario(nome, texto=None, procedimentos=None):
            cx, _ = _cenario_de_registro(ctx, raiz / nome)
            if texto is not None:
                cx = DP.com_dados(cx, texto)
            if procedimentos is not None:
                cx = cx.com_procedimentos(procedimentos)
            return Busca(cx), _FakeZotero(chave)

        def registra(bx, fake):
            return E.registrar(_zotero_de(bx, fake), sigla, bx.geral, arq, 1, data_hora=quando,
                               filtros=filtros)

        def importa(bx, fake):
            return _roda_analise(lambda: registra(bx, fake))

        def sem_guarda(funcao):
            return _desligada(E, "problemas_defasagem", lambda *a, **k: [], funcao)

        # Reexecução depois da mudança (spec `vigencia-das-execucoes`): a execução anterior
        # da base está defasada pela STR antiga, e as STRs e o procedimento estão vigentes;
        # `buscas importar` da nova execução segue, importa e sai OK. A execução defasada no
        # registro não entra na conferência de importação, que só olha STR e procedimento.
        def cenario_em_memoria(nome, execucoes):
            cx, _ = _cenario_de_registro_em_memoria(
                ctx, raiz / nome, registro={sigla: R.texto_do_registro(execucoes)})
            return Busca(cx), _FakeZotero(chave)

        antiga = entrada_do_registro(ident(I_EX, 0), "2025-12-01T10:00", expressao=b.geral,
                                     texto="texto da execução de antes da mudança",
                                     ctx=ctx, sigla=sigla)
        bx, fake = cenario_em_memoria("reexecucao", [antiga])
        cod, out, erro = importa(bx, fake)
        g.testa("execução defasada registrada e STR e procedimento vigentes: "
                "`buscas importar` da nova execução segue, importa e sai OK",
                cod == Saida.OK and bd in out
                and len(_execucoes_gravadas(bx, bd)) == 2,
                f"{cod.name} {erro[:160]} {out[-200:]}")

        bx, fake = cenario("str", texto=defasada)
        cod, out, acoes = acoes_de(lambda: registra(bx, fake))
        g.testa("STR defasada: REPROVADO, nomeia a STR e a correção, sem Zotero e sem gravar, "
                "e indica a ação corretiva",
                cod == Saida.REPROVADO and sid in out and "termos validar --gravar" in out
                and not fake.pedidos and not _execucoes_gravadas(bx, bd)
                and len(acoes) == 1 and "corrigir a causa indicada acima" in acoes[0]
                and "termos validar --gravar" in acoes[0]
                and f"buscas gerar --base {sigla} --gravar" in acoes[0]
                and "buscas importar --base" in acoes[0]
                and "execução no Zotero é do pesquisador" in acoes[0],
                f"{cod.name} {out[:160]} {acoes!r}")
        cod, _ = sem_guarda(lambda: registra(bx, fake))
        g.testa("STR defasada: com a guarda desligada, a importação passaria (o caso falharia)",
                cod == Saida.OK, f"{cod}")

        bx, fake = cenario("procedimento", procedimentos={sigla: defasado})
        cod, out, acoes = acoes_de(lambda: registra(bx, fake))
        g.testa("procedimento da própria base defasado: REPROVADO, nomeia a base e a "
                "correção, e indica a ação corretiva",
                cod == Saida.REPROVADO and sigla in out
                and f"buscas gerar --base {sigla} --gravar" in out and not fake.pedidos
                and not _execucoes_gravadas(bx, bd) and len(acoes) == 1
                and "corrigir a causa indicada acima" in acoes[0]
                and f"buscas gerar --base {sigla} --gravar" in acoes[0]
                and "execução no Zotero é do pesquisador" in acoes[0],
                f"{cod.name} {out[:160]} {acoes!r}")
        cod, _ = sem_guarda(lambda: registra(bx, fake))
        g.testa("procedimento da própria base defasado: com a guarda desligada, a importação "
                "passaria (o caso falharia)", cod == Saida.OK, f"{cod}")

        if outra is None:
            g.nao_executa("nenhuma segunda base legível para o procedimento e o lote",
                          quantos=2)
        else:
            bx, fake = cenario("outra_base", procedimentos={outra: defasado})
            cod, out, erro = importa(bx, fake)
            g.testa("procedimento de outra base defasado não bloqueia a importação desta",
                    cod == Saida.OK and len(_execucoes_gravadas(bx, bd)) == 1,
                    f"{cod.name} {erro[:160]}")

            bx, fake = cenario("lote", procedimentos={outra: defasado})
            linhas = []
            for base_ in (sigla, outra):
                linhas += ["[[execucoes]]", f'base = "{base_}"',
                           f'expressao = "{bx.geral}"', f'arquivo = "{arq}"',
                           "retorno = 1", f'data_hora = "{quando}"',
                           'filtros = { ano = "2020-2026" }', ""]
            man = raiz / "lote.toml"
            man.write_text("\n".join(linhas), encoding="utf-8")
            cod, out, erro = _roda_analise(
                lambda: E.importar_lote(_zotero_de(bx, fake), str(man)))
            outra_bd = bx.bd_de[outra]
            g.testa("lote com uma base defasada: REPROVADO, nenhuma entrada importada, "
                    "Zotero não acessado, a entrada da base listada",
                    cod == Saida.REPROVADO and not fake.pedidos
                    and not _execucoes_gravadas(bx, bd)
                    and not _execucoes_gravadas(bx, outra_bd) and outra in erro,
                    f"{cod.name} {erro[:200]}")
            cod, _ = sem_guarda(
                lambda: E.importar_lote(_zotero_de(bx, fake), str(man)))
            g.testa("lote com uma base defasada: com a guarda desligada, as entradas seriam "
                    "importadas (o caso falharia)", cod == Saida.OK, f"{cod}")


def leitura_da_cadeia(ctx, g):
    """A `Leitura` seleciona as últimas informações disponíveis e registra cada elo defasado
    sem interromper: STR fora do quadro, procedimento fora da geração, texto diferente do
    vigente, texto ausente e exportação ausente no cache. O relato nomeia o elo e o comando
    que o corrige; mudança do quadro que não altera a STR deixa só o procedimento defasado (pelo selo do quadro). Cada caso de
    relato se demonstra com o relato desligado: ele deixa de nomear o elo."""
    from ..dominio.controle_terminologico import R_LIVRE
    from ..busca import registro as R
    from ..geracao import problemas_str
    from ..dominio.termos import le_excecoes
    from . import dado_protocolo as DP

    b, sigla, comp = _base_que_compoe(ctx)
    if sigla is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(comp), quantos=11)
        return
    d = ctx.protocolo()
    bd = b.bd_de[sigla]
    expressao = b.geral
    vigente = _texto_vigente(ctx, sigla, expressao)
    fid = d["tabelas"][0]["id"]
    idioma = d["idiomas"][0]
    termo_novo = "termo novo do autoteste de defasagem"
    quando = "2026-01-01T00:00:00-03:00"

    def entrada(texto, lidos=0, id_execucao=ident(I_EX, 1)):
        return {"bases": {bd: {"base": sigla, "execucoes": [
            {"id": id_execucao, "identificador": f"ident-{id_execucao}",
             "expressao": expressao,
             "texto": texto, "data_hora": quando, "retorno": lidos,
             "registros_lidos": lidos, "colecao_zotero": "" if lidos == 0 else "COL",
             "duplicatas_removidas": 0, "duplicatas": [], "status": "valida",
             "estado": "ativa"}]}}}

    def cenario(registro, protocolo=None, procedimentos=None):
        cx = ctx
        if protocolo is not None:
            cx = DP.com_dados(cx, protocolo)
        if procedimentos is not None:
            cx = cx.com_procedimentos(procedimentos)
        return Busca(com_registro(cx, registro))

    def roda(bx):
        """Constrói a Leitura, relata as defasagens e lê os registros disponíveis: o comando
        prossegue, e o retorno é OK quando nada levanta."""
        leitura = bx.registro.leitura(sigla, expressao)
        leitura.relata()
        leitura.registros()
        return leitura

    def relato(bx):
        cod, texto, erro = _roda_analise(lambda: (roda(bx), Saida.OK)[1])
        return cod, texto + erro

    def desligado(funcao):
        original = R.RELATA_DEFASAGENS
        R.RELATA_DEFASAGENS = False
        try:
            return funcao()
        finally:
            R.RELATA_DEFASAGENS = original

    # Quadro editado com as STRs ainda não regeneradas: a STR defasada é o elo que a
    # conferência da execução sozinha não vê, e a execução continua com o texto da STR antiga.
    protocolo_str = DP.troca_lista(DP.textos(ctx), fid, R_LIVRE.interno, idioma,
                                   lambda c: c + [termo_novo])
    bx = cenario(entrada(vigente), protocolo=protocolo_str)
    cod, texto = relato(bx)
    leitura = bx.registro.leitura(sigla, expressao)
    g.testa("STR fora do quadro: a leitura prossegue com a execução vigente contra a STR "
            "gravada e registra o elo STR com `termos validar --gravar`",
            cod == Saida.OK and any(x["elo"] == R.ELO_STR for x in leitura.defasagens)
            and "termos validar --gravar" in texto, f"{cod.name} {texto[-200:]}")
    _, sem_relato = desligado(lambda: relato(bx))
    g.testa("STR fora do quadro: sem o relato da Leitura, o caso falharia (o elo some)",
            "termos validar --gravar" not in sem_relato, sem_relato[-160:])

    # Procedimento gravado fora da geração: só a base lida.
    defasado = "procedimento defasado pelo autoteste\n"
    bx = cenario(entrada(vigente), procedimentos={sigla: defasado})
    cod, texto = relato(bx)
    g.testa("procedimento fora da geração: a leitura prossegue e registra o elo do "
            "procedimento com `buscas gerar --gravar`",
            cod == Saida.OK and f"buscas gerar --base {sigla} --gravar" in texto,
            f"{cod.name} {texto[-200:]}")
    _, sem_relato = desligado(lambda: relato(bx))
    g.testa("procedimento fora da geração: sem o relato da Leitura, o caso falharia (o elo "
            "some)", f"buscas gerar --base {sigla} --gravar" not in sem_relato,
            sem_relato[-160:])

    # Execução com texto diferente do vigente.
    bx = cenario(entrada("texto da execução anterior à mudança"))
    cod, texto = relato(bx)
    leitura = bx.registro.leitura(sigla, expressao)
    g.testa("texto diferente do vigente: a leitura prossegue e registra a execução com o "
            "motivo e a reexecução com importação",
            cod == Saida.OK and any(x["elo"] == R.ELO_EXECUCAO
                                    and "texto diferente do vigente" in x["motivo"]
                                    and "buscas importar" in x["correcao"]
                                    for x in leitura.defasagens),
            f"{cod.name} {texto[-200:]}")
    _, sem_relato = desligado(lambda: relato(bx))
    g.testa("texto diferente do vigente: sem o relato da Leitura, o caso falharia (o elo "
            "some)", "texto diferente do vigente" not in sem_relato, sem_relato[-160:])

    # Execução sem texto registrado.
    bx = cenario(entrada(""))
    cod, texto = relato(bx)
    leitura = bx.registro.leitura(sigla, expressao)
    g.testa("sem texto: a leitura prossegue e registra a execução sem texto registrado",
            cod == Saida.OK and any(x["elo"] == R.ELO_EXECUCAO
                                    and "sem texto registrado" in x["motivo"]
                                    for x in leitura.defasagens),
            f"{cod.name} {texto[-200:]}")
    _, sem_relato = desligado(lambda: relato(bx))
    g.testa("sem texto: sem o relato da Leitura, o caso falharia (o elo some)",
            "sem texto registrado" not in sem_relato, sem_relato[-160:])

    # Mudança do quadro que não altera a STR: termo subsumido por um da própria STR.
    subsumido = d["strings"][fid]["literais"][0] + " subsumido pelo autoteste"
    protocolo_sub = DP.troca_lista(DP.textos(ctx), fid, R_LIVRE.interno, idioma,
                                   lambda c: c + [subsumido])
    cx_sub = DP.com_dados(ctx, protocolo_sub)
    nao_mudou = not problemas_str(cx_sub.protocolo(), le_excecoes(cx_sub))
    bx = cenario(entrada(vigente), protocolo=protocolo_sub)
    cod, texto = relato(bx)
    leitura = bx.registro.leitura(sigla, expressao)
    # O selo cobre todos os dados do quadro: o procedimento fica defasado por ele, e só ele.
    elos = [x["elo"] for x in leitura.defasagens]
    g.testa("mudança do quadro que não altera a STR deixa só o procedimento defasado (pelo "
            "selo) e nenhum elo a jusante da STR",
            nao_mudou and cod == Saida.OK and elos == [R.ELO_PROCEDIMENTO]
            and "selo" in leitura.defasagens[0]["motivo"],
            f"{cod.name} {leitura.defasagens} {texto[-160:]}")

    # Ausência de exportação no cache local: com o Zotero sem resposta, é defasagem
    # registrada, e a leitura prossegue com as últimas informações sem DADOS e sem novo
    # pedido (a falta fica guardada no contexto).
    bx = cenario(entrada(vigente, lidos=5))
    chamadas = []
    bx.ctx = bx.ctx.com_integracoes(zotero=_SemResposta(chamadas.append))
    cod, texto = relato(bx)
    leitura = bx.registro.leitura(sigla, expressao)
    lidos = leitura.registros()
    g.testa("ausência de exportação no cache: a leitura prossegue sem DADOS e registra a "
            "execução com a baixa explícita",
            cod == Saida.OK and leitura.execucoes and lidos == []
            and any(x["elo"] == R.ELO_EXECUCAO
                    and "exportação" in x["motivo"] and "ausente no cache" in x["motivo"]
                    and "buscas obter" in x["correcao"]
                    for x in leitura.defasagens)
            and len(chamadas) == 1,
            f"{cod.name} {texto[-200:]}")
    _, sem_relato = desligado(lambda: relato(bx))
    g.testa("ausência de exportação no cache: sem o relato da Leitura, o caso falharia "
            "(o elo some)", "ausente no cache" not in sem_relato, sem_relato[-160:])


def importacao_sem_registros(ctx, g):
    """`execucoes importar` da execução de retorno zero: ARQUIVO dispensado só com retorno zero,
    registro sem cliente do Zotero e sem cache, identificador com o texto submetido e o
    arquivo vazio ainda recusado por DADOS. Cada guarda se demonstra desligada: o caso deixa
    de reprovar."""
    import argparse                                              # noqa: PLC0415
    from .procedimentos import _desligada

    b, sigla, motivos = _base_que_compoe(ctx)
    if sigla is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(motivos),
                      quantos=11)
        return
    bd = b.bd_de[sigla]
    quando, filtros = "2026-01-01T10:00:00-03:00", {"ano": "2020-2026"}
    chave = ctx.config.valor("zotero.search_collection")
    with tempfile.TemporaryDirectory() as tmp:
        raiz = pathlib.Path(tmp)

        def cenario(nome):
            _, bx = _cenario_de_registro(ctx, raiz / nome)
            return bx

        def registra(bx, arquivo=None, texto="consulta sem retorno", retorno=0):
            return _roda_analise(lambda: E.registrar(
                bx, sigla, bx.geral, arquivo, retorno, data_hora=quando,
                filtros=filtros, texto=texto))

        def problemas(bx):
            return problemas_registro(bx.ctx, _arquivos_das_pastas(bx), bx.d["bases"])

        def manifesto(nome, entradas):
            linhas = []
            for e in entradas:
                linhas.append("[[execucoes]]")
                for c, v in e.items():
                    if isinstance(v, dict):
                        v = "{ " + ", ".join(f'{x} = "{y}"' for x, y in v.items()) + " }"
                    elif isinstance(v, str):
                        v = json.dumps(v, ensure_ascii=False)
                    linhas.append(f"{c} = {v}")
                linhas.append("")
            arq = raiz / nome
            arq.write_text("\n".join(linhas), encoding="utf-8")
            return str(arq)

        # 1.1: sem ARQUIVO e retorno positivo é USO; sem a guarda, passaria.
        def ns(**k):
            base = dict(lote=None, base=None, expressao=None, arquivo=None, retorno=None,
                        data_hora=None, texto=None, filtro=[], sem_filtro=False,
                        justificar="")
            base.update(k)
            return argparse.Namespace(**base)
        individual = ns(base=sigla, expressao=b.geral, retorno=3, data_hora=quando)
        cod, _, erro = _roda_analise(lambda: E.recusa_lote_com_individual(individual))
        g.testa("sem ARQUIVO e retorno positivo: USO, nomeando ARQUIVO",
                cod == Saida.USO and "ARQUIVO" in erro, f"{cod.name} {erro[:120]}")
        cod, _ = _desligada(E, "exige_arquivo_ou_retorno_zero", lambda *a, **k: None,
                            lambda: E.recusa_lote_com_individual(individual))
        g.testa("sem ARQUIVO e retorno positivo: com a guarda desligada, não recusaria (o "
                "caso falharia)", cod == Saida.OK, f"{cod}")

        # 1.2: a vazia registra sem cliente e sem cache.
        bx = cenario("vazia")
        chamadas = []
        with _sem_zotero(chamadas, bx):
            cod, out, erro = registra(bx, texto="consulta sem retorno A")
        ex = _execucoes_gravadas(bx, bd)
        g.testa("retorno zero: registra sem ARQUIVO, sem cliente do Zotero e sem cache",
                cod == Saida.OK and len(ex) == 1 and not chamadas
                and ex[0].get("registros_lidos") == 0 and ex[0].get("retorno") == 0
                and ex[0].get("colecao_zotero") == ""
                and ex[0].get("texto") == "consulta sem retorno A",
                f"{cod.name} {chamadas} {erro[:120]}")
        g.testa("retorno zero: `dados validar` aceita a coleção vazia",
                not problemas(bx), str(problemas(bx)[:1]))

        # Duas vazias: mesma expressão, base e data e hora, textos diferentes.
        with _sem_zotero(chamadas, bx):
            cod, _, erro = registra(bx, texto="consulta sem retorno B")
        ex = _execucoes_gravadas(bx, bd)
        g.testa("duas vazias da mesma expressão e data e hora, com textos diferentes: dois "
                "identificadores distintos e duas entradas",
                cod == Saida.OK and len(ex) == 2
                and ex[0].get("identificador") != ex[1].get("identificador"),
                f"{cod.name} {[e.get('identificador') for e in ex]}")

        # Sem o texto no identificador, as duas colidiriam: uma entrada só.
        bx2 = cenario("sem_texto")
        original = E.identificador_execucao

        def sem_texto(sigla_, expressao, data_hora, regs, texto=None):
            return original(sigla_, expressao, data_hora, regs)

        def duas():
            for t in ("A", "B"):
                E.registrar(bx2, sigla, bx2.geral, None, 0, data_hora=quando,
                            filtros=filtros, texto=t)
            return Saida.OK
        cod, _ = _desligada(E, "identificador_execucao", sem_texto, duas)
        g.testa("com o texto fora do identificador, as duas vazias colidiriam (o caso "
                "falharia)", cod == Saida.OK
                and len(_execucoes_gravadas(bx2, bd)) == 1,
                f"{cod} {len(_execucoes_gravadas(bx2, bd))}")

        # Arquivo vazio com retorno zero continua DADOS.
        vazio = raiz / "vazio.ris"
        vazio.write_text("", encoding="utf-8")
        cod, _, erro = registra(bx, arquivo=vazio, texto="com arquivo vazio")
        g.testa("arquivo vazio com --retorno 0 continua DADOS, nada registrado",
                cod == Saida.DADOS and len(_execucoes_gravadas(bx, bd)) == 2,
                f"{cod.name} {erro[:120]}")

        # 1.1 no lote: entrada sem `arquivo` e retorno positivo é USO; sem a guarda, passaria.
        entrada = {"base": sigla, "expressao": b.geral, "retorno": 3,
                   "data_hora": quando, "filtros": filtros, "justificar": "sintético"}
        man = manifesto("sem_arquivo.toml", [entrada])
        bx3 = cenario("lote_sem_arquivo")
        fake = _FakeZotero(chave)
        cod, out, erro = _roda_analise(lambda: E.importar_lote(_zotero_de(bx3, fake), man))
        g.testa("manifesto sem `arquivo` e retorno positivo: USO, nada importado",
                cod == Saida.USO and not fake.pedidos
                and not _execucoes_gravadas(bx3, bd), f"{cod.name} {erro[:120]}")
        cod, _ = _desligada(E, "exige_arquivo_ou_retorno_zero", lambda *a, **k: None,
                            lambda: E.importar_lote(_zotero_de(bx3, fake), man))
        g.testa("manifesto sem `arquivo` e retorno positivo: com a guarda desligada, "
                "passaria (o caso falharia)", cod == Saida.OK
                and len(_execucoes_gravadas(bx3, bd)) == 1, f"{cod}")

        # 1.2 no lote: a entrada de retorno zero não abre cliente.
        man_vazio = manifesto("lote_vazio.toml", [{
            "base": sigla, "expressao": b.geral, "retorno": 0,
            "data_hora": quando, "filtros": filtros,
            "texto": "consulta sem retorno pelo manifesto"}])
        bx4 = cenario("lote_vazio")
        chamadas = []
        with _sem_zotero(chamadas, bx4):
            cod, out, erro = _roda_analise(
                lambda: E.importar_lote(bx4, man_vazio))
        ex4 = _execucoes_gravadas(bx4, bd)
        g.testa("manifesto: entrada de retorno zero registra sem abrir cliente do Zotero",
                cod == Saida.OK and len(ex4) == 1 and not chamadas
                and ex4[0].get("colecao_zotero") == ""
                and ex4[0].get("registros_lidos") == 0,
                f"{cod.name} {chamadas} {erro[:120]}")

        # Pelo comando: a consulta com aspas importada aparece no registro sem escape.
        aspas = 'TS=(("ontologia" OR "ontologias"))'
        man_aspas = manifesto("lote_aspas.toml", [{
            "base": sigla, "expressao": b.geral, "retorno": 0,
            "data_hora": quando, "filtros": filtros, "texto": aspas}])
        bx5 = cenario("lote_aspas")
        with _sem_zotero([], bx5):
            cod, out, erro = _roda_analise(
                lambda: E.importar_lote(bx5, man_aspas))
        linhas = (caminho_do_registro(bx5.config, sigla).read_text(encoding="utf-8").splitlines()
                  if caminho_do_registro(bx5.config, sigla).exists() else [])
        g.testa("importação de consulta com aspas: a linha do registro traz `\"ontologia\"` "
                "sem barra invertida, e a leitura devolve o texto",
                cod == Saida.OK and any(aspas in x and "\\" not in x for x in linhas)
                and _execucoes_gravadas(bx5, bd)[0].get("texto") == aspas,
                f"{cod.name} {erro[:120]}")


def leitura_sem_registros(ctx, g):
    """Leitura da execução de retorno zero: derivar, recuperação das sementes, fidelidade
    registrada, sensibilidade e indicadores não saem DADOS, e a contagem lista a execução com
    zero; com o atalho vazio desligado, a derivação sairia DADOS."""
    from ..busca import recuperacao as AN
    from ..busca import derivacao as DV
    from ..busca import fidelidade as FI
    from ..busca import indicadores as IN
    from ..busca import registro as R
    from ..busca import sensibilidade as S
    from .procedimentos import _desligada

    with tempfile.TemporaryDirectory() as tmp:
        cx, _ = _cenario_sintetico(ctx, pathlib.Path(tmp))
        # A cópia da pasta de execução do cenário recebe o piloto de fidelidade e o
        # procedimento regenerado; o registro continua no disco.
        cx, _ = piloto_de_fidelidade_na_pasta(cx, cx.protocolo())
        bx = Busca(cx)
        b, sigla_comp, motivos = _base_que_compoe(cx)
        if sigla_comp is None:
            g.nao_executa("nenhuma base com composição legível — " + "; ".join(motivos),
                          quantos=6)
            return
        # O caso precisa, na mesma base, da executada e de uma expressão derivável
        # registradas. O gerador sintético traz só a executada e a de controle; a derivável
        # entra aqui, com a exportação no cache do identificador, como `execucoes importar`
        # gravaria.
        conferencia = next((e for e in sorted(b.derivaveis)
                            if _texto_vigente(cx, sigla_comp, e)), None)
        if conferencia is not None:
            bd_comp = b.bd_de[sigla_comp]
            quando = "2026-01-05T10:00:00-03:00"
            ris = _ris_sim([(f"Registro derivável de {sigla_comp}", 2021,
                             f"10.0000/autoteste.{sigla_comp}.derivavel", "autoteste",
                             "registro da expressão derivável")])
            lidos = le_ris(ris)
            ident_der = identificador_execucao(sigla_comp, conferencia, quando, lidos)
            destino = caminho_do_cache(cx.config, sigla_comp, ident_der)
            destino.parent.mkdir(parents=True, exist_ok=True)
            from ..integracoes.zotero.copia import grava_texto         # noqa: PLC0415
            grava_texto(destino, ris)
            execucoes_comp = _execucoes_gravadas(bx, bd_comp)
            execucoes_comp.append(entrada_do_registro(
                ident(I_EX, 0), quando, estado="ativa", lidos=len(lidos), expressao=conferencia,
                colecao="", texto=_texto_vigente(cx, sigla_comp, conferencia),
                identificador=ident_der))
            _grava_execucoes_da_base(bx, sigla_comp, execucoes_comp)
            b = Busca(bx.ctx)
        ativas, _, _, _ = R.versao_ativa(b.registro.consultas())
        validas = [c for c in ativas if c.get("status") in R.STATUS_VALIDOS]
        por_base = {}
        for c in validas:
            por_base.setdefault(c["base"], set()).add(c.get("expressao"))
        alvo = next(((base["sigla"], e) for base in b.d["bases"]
                     for e in sorted(b.derivaveis)
                     if e in por_base.get(base["sigla"], set())
                     and b.geral in por_base.get(base["sigla"], set())
                     and _texto_vigente(ctx, base["sigla"], b.geral)), None)
        if alvo is None:
            g.nao_executa("nenhuma base com execução da executada e de expressão "
                          "derivável", quantos=6)
            return
        sigla, conferencia = alvo
        texto = _texto_vigente(ctx, sigla, b.geral)
        bd = bx.bd_de[sigla]
        execucoes = _execucoes_gravadas(bx, bd)
        ids = {e.get("id") for e in execucoes if isinstance(e, dict)}
        n = 1
        while ident(I_EX, n) in ids:
            n += 1
        id_vazia = "vazia" + "0" * 7
        execucoes.append({
            "id": ident(I_EX, n), "identificador": id_vazia, "expressao": bx.geral,
            "texto": texto, "filtros": {"ano": "2020-2026"},
            # Posterior a toda execução real: a recuperação lê só a mais recente da base.
            "data_hora": "2099-01-01T00:00:00-03:00", "retorno": 0, "registros_lidos": 0,
            "colecao_zotero": "", "duplicatas_removidas": 0, "duplicatas": [],
            "status": "valida"})
        _grava_execucoes_da_base(bx, sigla, execucoes)
        alvo = f"{bx.sigla_de_bd.get(bd, bd)}-{bx.geral}-{id_vazia}"

        cod, out, erro = _roda_analise(lambda: DV.derivar(bx), verbose=True)
        g.testa("derivação lê a execução vazia como zero, sem cache",
                cod == Saida.OK and f"{alvo}: 0 registros" in out,
                f"{cod.name} {erro[:160]}")
        cod, out, erro = _roda_analise(lambda: AN.recuperacao(bx), verbose=True)
        g.testa("recuperação das sementes lê a execução vazia como zero, sem DADOS",
                cod == Saida.OK and f"{alvo}: 0 registros" in out,
                f"{cod.name} {erro[:160]}")
        cod, out, erro = _roda_analise(
            lambda: FI.fidelidade(bx, sigla, conferencia))
        g.testa("fidelidade registrada lê a execução vazia como zero, sem DADOS",
                cod in (Saida.OK, Saida.REPROVADO), f"{cod.name} {erro[:160]}")
        cod, out, erro = _roda_analise(lambda: S.sensibilidade(bx, sigla))
        g.testa("sensibilidade da base lê a execução vazia como zero, sem DADOS",
                cod != Saida.DADOS, f"{cod.name} {erro[:160]}")

        def mede():
            IN.calcula(bx, sigla)
            return Saida.OK
        cod, out, erro = _roda_analise(mede)
        g.testa("indicadores da base leem a execução vazia como zero, sem DADOS",
                cod == Saida.OK, f"{cod.name} {erro[:160]}")
        cod_v, texto_v = _desligada(R, "vazia", lambda c: False,
                                    lambda: DV.derivar(bx))
        g.testa("com o atalho vazio desligado, a derivação não leria a execução vazia e o "
                "caso falharia", f"{alvo}: 0 registros" not in texto_v,
                f"{cod_v} {texto_v[-160:]}")


def dedup_e_obtencao_sem_registros(ctx, g):
    """A deduplicação e `execucoes obter` da execução de retorno zero não acessam o Zotero: a
    consulta vazia não tem coleção a abrir nem exportação a recompor."""
    b, sigla, motivos = _base_que_compoe(ctx)
    if sigla is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(motivos),
                      quantos=6)
        return
    bd = b.bd_de[sigla]
    quando, filtros = "2026-01-01T10:00:00-03:00", {"ano": "2020-2026"}
    chave = ctx.config.valor("zotero.search_collection")
    with tempfile.TemporaryDirectory() as tmp:
        raiz = pathlib.Path(tmp)

        def vazia(nome):
            _, bx = _cenario_de_registro_em_memoria(ctx, raiz / nome)
            with _sem_zotero([], bx):
                cod, _, erro = _roda_analise(lambda: E.registrar(
                    bx, sigla, bx.geral, None, 0, data_hora=quando, filtros=filtros,
                    texto="consulta sem retorno"))
            _re_semeia_o_registro(bx)
            return bx, cod, erro

        bx, cod, erro = vazia("dedup")
        fake = _FakeZotero(chave)
        cod_d, out_d, erro_d = _roda_analise(
            lambda: D.deduplicar(_zotero_de(bx, fake), gravar=False))
        g.testa("deduplicação da única execução vazia: OK e nenhum pedido ao Zotero",
                cod == Saida.OK and cod_d == Saida.OK and not fake.pedidos,
                f"{cod.name} {cod_d.name} {len(fake.pedidos)} {erro_d[:120]}")
        g.testa("deduplicação da única execução vazia: não há duplicata a mover",
                "Nenhuma duplicata" in out_d or "Duplicatas: 0." in out_d,
                out_d[-160:])

        # A cadeia defasada com `--gravar` prossegue, registra o elo e não acessa o Zotero: a
        # execução vazia não tem coleção a abrir nem exportação a exigir (D5).
        from ..busca import registro as RG                              # noqa: PLC0415
        fake_g = _FakeZotero(chave)
        cod_g, out_g, erro_g = _roda_analise(
            lambda: D.deduplicar(Busca(bx.ctx.com_integracoes(zotero=fake_g),
                                       com_zotero=False), gravar=True))
        g.testa("deduplicação --gravar de executada defasada: prossegue, registra o elo e "
                "não acessa o Zotero",
                cod_g == Saida.OK and not fake_g.pedidos
                and "texto diferente do vigente" in out_g and f"execução {sigla}" in out_g,
                f"{cod_g.name} {len(fake_g.pedidos)} {erro_g[:120]} {out_g[-160:]}")
        original = RG.RELATA_DEFASAGENS
        RG.RELATA_DEFASAGENS = False
        try:
            fake_sem = _FakeZotero(chave)
            cod_sem, out_sem, _ = _roda_analise(
                lambda: D.deduplicar(Busca(bx.ctx.com_integracoes(zotero=fake_sem),
                                           com_zotero=False), gravar=True))
        finally:
            RG.RELATA_DEFASAGENS = original
        g.testa("deduplicação --gravar de executada defasada: sem o relato da Leitura, o "
                "caso falharia (o comando continua sem tocar o Zotero)",
                cod_sem == Saida.OK and not fake_sem.pedidos
                and "texto diferente do vigente" not in out_sem,
                f"{cod_sem.name} {len(fake_sem.pedidos)} {out_sem[-160:]}")

        bx2, cod, erro = vazia("obter")
        chamadas = []
        with _sem_zotero(chamadas, bx2):
            cod_o, out_o, erro_o = _roda_analise(
                lambda: E.obter(bx2, sigla, bx2.geral))
        g.testa("execucoes obter da execução vazia: OK, informa a ausência de exportação, sem "
                "cliente do Zotero",
                cod == Saida.OK and cod_o == Saida.OK and not chamadas
                and "sem exportação" in out_o,
                f"{cod.name} {cod_o.name} {chamadas} {erro_o[:120]}")


def recuperacao_na_geral(ctx, g):
    """`recuperacao medir` lê, por base, só a execução mais recente da geral e deixa de fora a
    execução direta de complementar.

    Registro sintético de uma base: a geral em três datas (sem fuso, com -03:00 e com +00:00,
    esta posterior como texto e anterior como instante), cada data com uma semente só nela; uma
    complementar em duas partes com a mesma data e numa data anterior. Só a geral mais recente
    é lida; as execuções diretas da complementar ficam de fora com o motivo, e a semente só nelas
    não conta como recuperada. Data ilegível é DADOS nomeando a execução. Cada regra desligada
    faz o caso correspondente falhar."""
    import datetime                                                  # noqa: PLC0415
    from ..busca import recuperacao as R                             # noqa: PLC0415
    from ..busca import registro as RG                               # noqa: PLC0415
    from .procedimentos import _desligada                            # noqa: PLC0415

    b, sigla, motivos = _base_que_compoe(ctx)
    if sigla is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(motivos),
                      quantos=11)
        return
    if not b.complementares:
        g.nao_executa("o protocolo não declara complementar", quantos=11)
        return
    sementes = [e for e in b.d["sementes"] if e.get("titulo")][:4]
    if len(sementes) < 4:
        g.nao_executa("menos de quatro sementes com título", quantos=11)
        return
    s1, s2, s3, s4 = [(e["titulo"], b.ano_min, f"10.0000/autoteste.recsonda.{k}")
                      for k, e in enumerate(sementes, 1)]
    i1, i2, i3, i4 = [e["id"] for e in sementes]
    r1 = ("Registro sintetico comum da recuperacao da geral 1", b.ano_min,
          "10.0000/autoteste.recsonda.r1")
    r2 = ("Registro sintetico comum da recuperacao da geral 2", b.ano_min,
          "10.0000/autoteste.recsonda.r2")
    bd, n = b.bd_de[sigla], len(b.d["sementes"])
    exe, son = b.geral, b.complementares[0]
    completo = [
        (ident(I_EX, 1), exe, "2026-12-03T22:00", [s1, r1]),
        (ident(I_EX, 2), exe, "2026-12-04T21:00:00-03:00", [r1, r2]),
        (ident(I_EX, 3), exe, "2026-12-04T23:00:00+00:00", [s2, r1]),
        (ident(I_EX, 4), son, "2026-12-04T21:05:00-03:00", [r1, r2]),
        (ident(I_EX, 5), son, "2026-12-04T21:05:00-03:00", [s3]),
        (ident(I_EX, 6), son, "2026-12-01T00:00:00-03:00", [s4]),
    ]

    def cenario(pasta, execucoes):
        pasta.mkdir(parents=True)
        lista = []
        for id_execucao, expr, quando, regs in execucoes:
            arq = pasta / f"{id_execucao}.ris"
            arq.write_text(_ris(regs), encoding="utf-8")
            lista.append({"id": id_execucao, "expressao": expr, "data_hora": quando,
                          "arquivo": str(arq), "registros_lidos": len(regs),
                          "status": "valida"})
        registro = {"bases": {bd: {"base": sigla, "execucoes": lista}}}
        cfg = _em_cache(ctx, registro, pasta)
        return Busca(com_registro(ctx.com_config(cfg), registro))

    def linha(texto, ex, *partes):
        return next((x for x in texto.splitlines()
                     if f" {bd}/{ex} " in x and all(p in x for p in partes)), None)

    def lida(texto, ex, quando):
        x = linha(texto, ex, quando)
        return x is not None and " — " not in x

    def deixada(texto, ex, quando):
        return linha(texto, ex, quando, RG.MOTIVO_ANTERIOR) is not None

    def semente(texto, id_semente):
        return next((x for x in texto.splitlines() if f"] {id_semente:>4}. " in x), "")

    def recupera(b_):
        with em_verboso(True):
            return R.recuperacao(b_)

    with tempfile.TemporaryDirectory() as tmp:
        raiz = pathlib.Path(tmp)
        bx = cenario(raiz / "completo", completo)
        cod, out, erro = _roda_analise(lambda: recupera(bx))
        g.testa("recuperação: da geral em duas datas, só a mais recente é lida, e a anterior "
                "fica de fora com a data e o motivo",
                cod == Saida.OK and lida(out, ident(I_EX, 2), "2026-12-04T21:00:00-03:00")
                and deixada(out, ident(I_EX, 1), "2026-12-03T22:00")
                and semente(out, i1).startswith("  [   ]"),
                f"{cod.name} {erro[:120]} {out[:400]!r}")
        g.testa("recuperação: data e hora comparadas como instante — a posterior como texto "
                "(+00:00) e anterior como instante fica de fora",
                deixada(out, ident(I_EX, 3), "2026-12-04T23:00:00+00:00")
                and semente(out, i2).startswith("  [   ]"), out[:400])
        g.testa("recuperação: a execução direta de complementar fica de fora, com o motivo",
                all(linha(out, ex, "2026-12-04T21:05", RG.MOTIVO_DIRETA) is not None
                    for ex in (ident(I_EX, 4), ident(I_EX, 5)))
                and "INFORMATIVA" not in out, out[:700])
        g.testa("recuperação: semente só na execução direta de complementar não conta",
                semente(out, i3).startswith("  [   ]") and semente(out, i4).startswith("  [   ]")
                and f"— 0/{n} sementes" in out, f"{semente(out, i3)!r} {out[-500:]!r}")
        g.testa("recuperação: só a da geral se compara ao limiar",
                out.count("APROVADA") + out.count("REPROVADA") == 1, out[-500:])

        bi = cenario(raiz / "ilegivel", [(i, e, "ontem" if i == ident(I_EX, 2) else q, r)
                                         for i, e, q, r in completo])
        cod_i, _, erro_i = _roda_analise(lambda: recupera(bi))
        g.testa("recuperação: data e hora ilegível da geral reprova com DADOS, nomeando a "
                "execução", cod_i == Saida.DADOS and f"{bd}/{ident(I_EX, 2)}" in erro_i,
                f"{cod_i.name} {erro_i[:160]}")

        _, txt = _desligada(RG, "versao_ativa",
                            lambda cs: (list(cs), [], [], {}),
                            lambda: recupera(bx))
        g.testa("sem a seleção pela versão ativa, a semente da geral anterior contaria (o caso "
                "falharia)", semente(txt, i1).startswith("  [OK ]"), txt[-300:])
        _, txt = _desligada(RG, "instante", lambda c: str(c.get("data_hora")),
                            lambda: recupera(bx))
        g.testa("comparando a data e hora como texto, a execução +00:00 seria a mais recente "
                "(o caso falharia)", semente(txt, i2).startswith("  [OK ]"), txt[-300:])
        cod_x, txt = _desligada(RG, "instante",
                                lambda c: datetime.datetime.fromisoformat(c["data_hora"]),
                                lambda: recupera(bx))
        g.testa("sem o fuso local para a data sem fuso, a comparação quebraria (o caso "
                "falharia)", cod_x != Saida.OK, f"{cod_x} {txt[-160:]}")
        cod_x, txt = _desligada(RG, "instante",
                                lambda c: datetime.datetime(2026, 1, 1).astimezone(),
                                lambda: recupera(bi))
        g.testa("sem a recusa da data ilegível, a medição seguiria (o caso falharia)",
                cod_x != Saida.DADOS, f"{cod_x} {txt[-160:]}")

        def todas(b_):
            leituras = [b_.registro.leitura(base["sigla"], e) for base in b_.d["bases"]
                        for e in (b_.geral, *b_.complementares)]
            return RG.Leitura(b_, [c for x in leituras for c in x.execucoes], [], [])
        _, txt = _desligada(R, "consultas_da_recuperacao", todas, lambda: recupera(bx))
        g.testa("lendo também a execução direta de complementar, a semente só nela contaria (o "
                "caso falharia)", semente(txt, i3).startswith("  [OK ]"), txt[-300:])


def registro_em_toml(_ctx, g):
    """O registro das execuções em TOML, na raiz `[[execucoes]]`: a consulta sem escape, a de
    `'''` preservada, a gravação que troca só o bloco da entrada, a entrada nova ao fim e a
    retirada do bloco. Tudo sobre o destino em memória do `Contexto`: a gravação vai por
    `ctx.grava`, sem tocar no disco, e cada passo recomeça do texto gravado pelo anterior,
    como um comando releria o arquivo."""
    from .. import arquivos as A                                     # noqa: PLC0415
    from ..busca import registro as RT                          # noqa: PLC0415

    def entrada(id_execucao, texto):
        return {"id": id_execucao, "identificador": f"id{id_execucao}",
                "duplicatas": [],
                "duplicatas_removidas": 0, "expressao": ident(I_EB, 4), "texto": texto,
                "filtros": {"ano": "2017-2026"}, "data_hora": "2026-01-01T10:00",
                "retorno": 1, "registros_lidos": 1, "colecao_zotero": "COL",
                "status": "valida", "justificativa_divergencia": "", "estado": "ativa"}

    def sem_escape(texto, consulta):
        """A linha da consulta aparece no arquivo como foi submetida, sem barra invertida."""
        return any(consulta in linha and "\\" not in linha for linha in texto.splitlines())

    aspas = 'TS=(("ontologia" OR "ontologias"))'
    triplas = "TI=(x'''y) AND \"z\""
    comentario = "# anotação do pesquisador\n"
    sigla = _ctx.protocolo()["bases"][0]["sigla"]

    def com_registro(texto):
        """Contexto com o `execucoes.toml` da base em memória (texto, ou None para o arquivo
        ausente) e o destino em memória."""
        cx = _ctx.com_fontes({sigla: {"arquivos": {"execucoes": texto}, "estranhos": []}})
        return cx.com_destino_em_memoria()

    def gravado_em(cx):
        return cx._destino.get(("fonte", sigla, "execucoes"))

    def grava(cx, sigla, execucoes):
        """`grava_toml` devolve o texto desde esta change; a escrita vai por `ctx.grava`,
        como `Registro.salva` faz, com a conferência contra o lido."""
        cx.grava(("fonte", sigla, "execucoes"), RT.grava_toml(cx, sigla, execucoes))

    lista = [entrada(ident(I_EX, 1), aspas), entrada(ident(I_EX, 2), "A")]
    cx = com_registro(None)
    grava(cx, sigla, lista)
    texto = gravado_em(cx)
    g.testa("consulta com aspas: a linha traz `\"ontologia\"` sem barra invertida e a "
            "leitura devolve o texto submetido",
            sem_escape(texto, aspas) and A.le_toml(texto)["execucoes"][0]["texto"] == aspas,
            texto[:200])
    g.testa("a conferência da consulta sem escape reprova a forma entre aspas do JSON "
            "(o caso falharia com o escritor antigo)",
            not sem_escape(f"texto = {A.texto(aspas)}", aspas))

    lista[1]["texto"] = triplas
    cx = com_registro(texto)
    grava(cx, sigla, lista)
    texto = gravado_em(cx)
    g.testa("consulta com `'''`: a gravação a preserva e a leitura devolve o texto",
            A.le_toml(texto)["execucoes"][1]["texto"] == triplas)

    # Troca só da entrada afetada: um comentário à mão no topo e as outras entradas ficam. O
    # comentário é um estado legítimo do arquivo na leitura, e a troca por bloco o preserva
    # byte a byte.
    cx = com_registro(comentario + texto)
    alvo_do_registro = ("fonte", sigla, "execucoes")
    # O comentário é estado do arquivo na leitura desta invocação (como um comando novo
    # releria o disco): a base lida e o destino corrente passam a tê-lo. A conferência de
    # `grava` compara o lido com o destino, então os dois precisam andar juntos.
    cx._lidos[alvo_do_registro] = cx._destino[alvo_do_registro] = comentario + texto
    texto = gravado_em(cx)
    lista.append(entrada(ident(I_EX, 3), aspas + " AND PY=2020"))
    grava(cx, sigla, lista)
    depois = gravado_em(cx)
    g.testa("entrada nova ao fim: o texto anterior fica igual byte a byte, comentário "
            "incluído",
            depois.startswith(texto) and comentario in depois
            and A.le_toml(depois) == {"execucoes": lista}, depois[:300])
    lista[0]["estado"] = "vencido"
    antes = depois
    cx = com_registro(antes)
    grava(cx, sigla, lista)
    depois = gravado_em(cx)
    mudadas = [n for n, (a, b) in enumerate(zip(antes.splitlines(), depois.splitlines()))
               if a != b]
    g.testa("entrada alterada: só a linha do campo mudado difere",
            len(antes.splitlines()) == len(depois.splitlines()) and len(mudadas) == 1
            and 'estado = "vencido"' in depois.splitlines()[mudadas[0]]
            and A.le_toml(depois) == {"execucoes": lista}, f"{mudadas}")

    # Consulta que termina em aspa simples: ainda literal, sem escape.
    fim_aspa = 'TI=("x" OR \'y\')\''
    lista[1]["texto"] = fim_aspa
    cx = com_registro(depois)
    grava(cx, sigla, lista)
    depois = gravado_em(cx)
    g.testa("consulta que termina em aspa simples: sem escape, e a leitura a devolve",
            sem_escape(depois, fim_aspa) and A.le_toml(depois)["execucoes"][1]["texto"] == fim_aspa)

    # Entrada retirada: só o bloco dela sai.
    antes = depois
    retirada = lista.pop()
    cx = com_registro(antes)
    grava(cx, sigla, lista)
    depois = gravado_em(cx)
    ini = antes.index(f'id = "{ident(I_EX, 3)}"')
    ini = antes.rindex("[[execucoes]]", 0, ini)
    g.testa("entrada retirada: só o bloco dela sai, e o resto fica byte a byte",
            depois == antes[:ini]
            and A.le_toml(depois) == {"execucoes": lista}, f"{retirada['id']}")

    # Arquivo vazio: a primeira entrada entra, e a leitura a devolve.
    cx = com_registro("")
    grava(cx, sigla, [entrada(ident(I_EX, 1), aspas)])
    vazio = gravado_em(cx)
    g.testa("arquivo vazio: a primeira entrada entra e a leitura a devolve",
            A.le_toml(vazio) == {"execucoes": [entrada(ident(I_EX, 1), aspas)]}, vazio[:200])

    # Com a troca por bloco desligada, o comentário do pesquisador se perderia.
    cx = com_registro(comentario + depois)
    guardada = RT._por_bloco
    RT._por_bloco = lambda *_a: None
    try:
        lista[1]["estado"] = "vencido"
        grava(cx, sigla, lista)
    finally:
        RT._por_bloco = guardada
    g.testa("com a troca por bloco desligada, o comentário se perderia (os casos de "
            "preservação falhariam)",
            comentario.strip() not in gravado_em(cx))

    # Registro das execuções editado durante a gravação (spec "Registro das execuções editado
    # durante `buscas importar`"): o destino em memória alterado depois da leitura recusa com
    # `FonteMudou` (REPROVADO), nomeia o arquivo e deixa o destino com a edição do
    # pesquisador; nada é gravado.
    from ..erros import FonteMudou                                # noqa: PLC0415
    alvo_reg = ("fonte", sigla, "execucoes")
    base_reg = depois
    editado_reg = base_reg + "# editado pelo pesquisador durante a execução\n"
    cx = com_registro(base_reg)
    cx._lidos[alvo_reg] = cx._destino[alvo_reg] = base_reg
    cx._destino[alvo_reg] = editado_reg
    recusou = None
    try:
        grava(cx, sigla, lista)
    except FonteMudou as e:
        recusou = str(e)
    g.testa("registro das execuções editado no meio: `FonteMudou` (REPROVADO) nomeia "
            f"`{RT.nome_do_arquivo('execucoes')}` e nada é gravado, o destino ficando com a "
            f"edição do pesquisador",
            recusou is not None and RT.nome_do_arquivo("execucoes") in recusou
            and "nada foi gravado" in recusou
            and cx._destino[alvo_reg] == editado_reg, f"{recusou!r}")
    # Demonstração (por construção): sem a conferência, a recusa não dispara e a gravação
    # passaria, cobrindo a edição do pesquisador; a troca é desfeita em seguida.
    from ..contexto import Contexto                                # noqa: PLC0415
    original_confere = Contexto._mesmo_texto
    Contexto._mesmo_texto = staticmethod(lambda lido, corrente: True)
    aceitou = False
    try:
        cxd = com_registro(base_reg)
        cxd._lidos[alvo_reg] = cxd._destino[alvo_reg] = base_reg
        cxd._destino[alvo_reg] = editado_reg
        grava(cxd, sigla, lista)
        aceitou = cxd._destino[alvo_reg] != editado_reg
    except FonteMudou:
        aceitou = False
    finally:
        # Sem o envoltório, a classe ficaria com a comparação como método comum (o acesso
        # pela classe devolve a função, não o descritor `staticmethod`).
        Contexto._mesmo_texto = staticmethod(original_confere)
    g.testa("sem a conferência do registro das execuções, a gravação passaria mesmo com o "
            "arquivo editado (o caso da recusa reprova)", aceitou,
            "ainda recusou sem a conferência")

    registro_pelo_contexto(_ctx, g, entrada)


def registro_pelo_contexto(ctx, g, entrada):
    """O dono lê o registro pelo `Contexto`: o `execucoes.toml` posto com `com_fontes` é lido
    sem nenhum arquivo no disco, e sem ele a mesma pasta vazia não tem registro."""
    from ..busca import registro as R                                # noqa: PLC0415
    bases = ctx.protocolo()["bases"]
    sigla = bases[0]["sigla"]
    with tempfile.TemporaryDirectory() as tmp:
        pasta = pathlib.Path(tmp) / "buscas"
        cx = ctx.com_config(Configuracao(
            ctx.config.com("execucao.buscas", str(pasta / "{sigla}")), ctx.config.arquivo))
        texto = R.texto_do_registro([entrada(ident(I_EX, 1), "consulta do contexto")])
        com = cx.com_fontes({sigla: {"arquivos": {"execucoes": texto}, "estranhos": []}})
        sem_arquivo = not any(pasta.rglob("*")) if pasta.exists() else True
        lido, erros = R.arquivos_das_bases(com, bases)
        vazio, _ = R.arquivos_das_bases(cx, bases)
        g.testa("registro posto com `com_fontes` é lido sem nenhum arquivo no disco",
                sem_arquivo and not erros
                and [e["id"] for e in lido[bases[0]["id"]]["execucoes"]] == [ident(I_EX, 1)],
                f"{sem_arquivo} {erros} {lido}")
        g.testa("sem o registro posto, a mesma pasta vazia não tem registro (o caso anterior "
                "distingue a leitura do `Contexto` da do disco)",
                all(v is None for v in vazio.values()), str(vazio))
        registro, erros = R.Registro.le(com, bases)
        g.testa("o registro agregado vem da cópia em memória",
                not erros and [c["execucao_id"] for c in registro.consultas()]
                == [ident(I_EX, 1)], str(erros))
        ruim = cx.com_fontes({sigla: {"arquivos": {"execucoes": "execucoes = ["},
                                      "estranhos": []}})
        _, erros = R.arquivos_das_bases(ruim, bases)
        g.testa("registro ilegível na cópia reprova com o caminho relativo",
                bases[0]["id"] in erros and "execucoes.toml ilegível" in erros[bases[0]["id"]],
                str(erros))


def registro_por_base(ctx, g):
    """Gravação só no `execucoes.toml` da base afetada: a importação numa base deixa o
    arquivo da outra intacto, e a duplicata entre bases fica registrada na execução da base
    movida, sem tocar o arquivo da base que mantém o item. A demonstração troca
    `Registro.salva` por uma que grava todas as bases e prova que a importação tocaria também
    o arquivo da outra (o caso falharia)."""
    from ..busca import registro as R                                # noqa: PLC0415
    b0, sigla1, motivos = _base_que_compoe(ctx)
    if sigla1 is None:
        g.nao_executa("nenhuma base com composição legível — " + "; ".join(motivos),
                      quantos=3)
        return
    sigla2 = _segunda_base_legivel(ctx, b0, sigla1)
    if sigla2 is None:
        g.nao_executa("nenhuma segunda base com composição legível", quantos=3)
        return
    comum = "10.0000/autoteste.entre.bases"
    with tempfile.TemporaryDirectory() as tmp:
        raiz = pathlib.Path(tmp)
        cx, b = _cenario_de_registro_em_memoria(ctx, raiz / "principal")
        bd1, bd2 = b.bd_de[sigla1], b.bd_de[sigla2]
        alvo1 = ("fonte", sigla1, "execucoes")
        alvo2 = ("fonte", sigla2, "execucoes")
        fake = _FakeZotero(cx.config.valor("zotero.search_collection"))
        arquivo1 = raiz / "primeira.ris"
        arquivo1.write_bytes(_ris_dedup([
            ("Estudo comum entre as bases", 2020, comum),
            ("Estudo só da primeira base", 2021, "10.0000/autoteste.so.primeira")]))
        arquivo2 = raiz / "segunda.ris"
        arquivo2.write_bytes(_ris_dedup([
            ("Estudo comum entre as bases", 2020, comum),
            ("Estudo só da segunda base", 2022, "10.0000/autoteste.so.segunda")]))
        quando = "2026-01-01T10:00:00-03:00"
        filtros = {"ano": "2020-2026"}

        def registra(sigla, arquivo):
            return _roda_analise(lambda: E.registrar(
                _zotero_de(b, fake), sigla, b.geral, arquivo, 2,
                data_hora=quando, filtros=filtros))

        cod1, _, erro1 = registra(sigla1, arquivo1)
        antes = b.ctx._destino.get(alvo1)
        cod2, _, erro2 = registra(sigla2, arquivo2)
        g.testa("importação numa base: só o `execucoes.toml` dela é gravado",
                cod1 == Saida.OK and cod2 == Saida.OK
                and b.ctx._destino.get(alvo2) is not None
                and b.ctx._destino.get(alvo1) == antes,
                f"{cod1.name} {erro1[:80]} {cod2.name} {erro2[:80]} "
                f"{b.ctx._destino.get(alvo1) == antes}")

        ex2 = (_execucoes_gravadas(b, bd2) or [{}])[0]
        antes = b.ctx._destino.get(alvo1)
        _re_semeia_o_registro(b)
        cod3, out, erro3 = _roda_analise(
            lambda: D.deduplicar(_zotero_de(b, fake), gravar=True))
        ex2 = next((e for e in _execucoes_gravadas(b, bd2)
                    if e.get("id") == ex2.get("id")), {})
        ex1 = next((e for e in _execucoes_gravadas(b, bd1)
                    if e.get("expressao") == b.geral), {})
        g.testa("duplicata entre bases: fica na execução da base movida, e o arquivo da "
                "outra não muda",
                cod3 == Saida.OK and ex2.get("duplicatas_removidas") == 1
                and len(ex2.get("duplicatas") or []) == 1
                and not ex1.get("duplicatas")
                and b.ctx._destino.get(alvo1) == antes,
                f"{cod3.name} {erro3[:120]} {ex2.get('duplicatas')} "
                f"{b.ctx._destino.get(alvo1) == antes}")

        # Demonstração (por construção): com `salva` gravando todas as bases, a importação
        # tocaria também o arquivo da outra; a troca é desfeita em seguida.
        escritas = []
        original_salva = R.Registro.salva

        def grava_todas(self):
            for bd, base in self.arquivos.items():
                if not isinstance(base, dict):
                    continue
                sigla = self.sigla_de_bd[bd]
                escritas.append(sigla)
                self.ctx.grava(("fonte", sigla, "execucoes"),
                               R.texto_do_registro(base.get("execucoes") or []))

        R.Registro.salva = grava_todas
        try:
            cod4, _, erro4 = registra(sigla1, arquivo1)
        finally:
            R.Registro.salva = original_salva
        g.testa("com a seleção da base desligada, a importação tocaria também o arquivo da "
                "outra (o caso falharia)",
                cod4 == Saida.OK and sigla2 in escritas,
                f"{cod4.name} {erro4[:80]} {escritas}")


def registro_como_modulo(ctx, g):
    """A classe `Registro` sobre `com_fontes` e `com_destino_em_memoria`, sem disco:
    `registra` aloca o próximo `EXn`; `salva` grava só a base alterada; `marca` e
    `acrescenta_duplicata` aparecem na releitura; a segunda `salva` do mesmo alvo, na mesma
    execução, é aceita (a change 12 garante). A demonstração troca `salva` por uma que
    grava todas as bases e prova que o caso "só a base alterada" reprovaria."""
    from ..busca import registro as R                                # noqa: PLC0415
    from .. import arquivos as ARQ                                    # noqa: PLC0415
    bases = ctx.protocolo()["bases"]
    sigla1, sigla2 = bases[0]["sigla"], bases[1]["sigla"]
    alvo1 = ("fonte", sigla1, "execucoes")
    alvo2 = ("fonte", sigla2, "execucoes")

    def campos(identificador, texto="TS=(x)"):
        return {"identificador": identificador, "duplicatas": [],
                "duplicatas_removidas": 0, "expressao": ident(I_EB, 4), "texto": texto,
                "filtros": {"ano": "2017-2026"}, "data_hora": "2026-01-01T10:00",
                "retorno": 1, "registros_lidos": 1, "colecao_zotero": "COL",
                "status": "valida", "justificativa_divergencia": "", "estado": "ativa"}

    def com_registros(por_sigla):
        """Contexto com o `execucoes.toml` de cada sigla do protocolo em memória e o destino
        em memória; a sigla fora de `por_sigla` fica com o arquivo ausente (None), para
        `Registro.le` não tocar no disco. O registro de leituras nasce da própria semente,
        sem herdar o da cópia de fora."""
        fontes = {x["sigla"]: {"arquivos": {"execucoes": por_sigla.get(x["sigla"])},
                               "estranhos": []} for x in bases}
        cx = ctx.com_config(ctx.config).com_fontes(fontes)
        for sigla, texto in por_sigla.items():
            if texto is not None:
                cx._lidos[("fonte", sigla, "execucoes")] = texto
        return cx.com_destino_em_memoria()

    texto1 = R.texto_do_registro([{**campos("idex1"), "id": ident(I_EX, 1)}])
    texto2 = R.texto_do_registro([{**campos("idd1"), "id": ident(I_EX, 1)}])

    cx = com_registros({sigla1: texto1, sigla2: texto2})
    r, erros = R.Registro.le(cx, bases)
    g.testa("Registro.le lê as bases do protocolo sem erro e o registro existe",
            not erros and r.existe and len(r.consultas()) == 2, f"{erros}")
    segunda = r.registra(sigla1, campos("idex2", texto="c"))
    terceira = r.registra(sigla1, campos("idex3", texto="d"))
    g.testa("registra aloca o próximo EXn livre, na ordem do registro",
            segunda["id"] == ident(I_EX, 2) and terceira["id"] == ident(I_EX, 3)
            and r.entrada(sigla1, ident(I_EX, 2)) is segunda, f"{segunda} {terceira}")
    g.testa("por_identificador acha a entrada da base pelo identificador",
            r.por_identificador(sigla1, "idex1") is not None
            and r.por_identificador(sigla2, "idex2") is None, "")

    cx2 = com_registros({sigla1: texto1, sigla2: texto2})
    r2, _ = R.Registro.le(cx2, bases)
    r2.registra(sigla1, campos("idex2", texto="c"))
    antes2 = cx2._destino[alvo2]
    r2.salva()
    g.testa("salva grava só a base alterada (a outra fica byte a byte no destino)",
            cx2._destino[alvo2] == antes2 and cx2._destino[alvo1] != texto1,
            f"{cx2._destino[alvo2] == antes2} {cx2._destino[alvo1] != texto1}")

    # Demonstração (por construção): com `salva` gravando todas as bases, o caso de cima
    # reprovaria; a troca é desfeita em seguida.
    escritas = []
    original_salva = R.Registro.salva

    def grava_todas(self):
        for bd, base in self.arquivos.items():
            if not isinstance(base, dict):
                continue
            sigla = self.sigla_de_bd[bd]
            escritas.append(sigla)
            self.ctx.grava(("fonte", sigla, "execucoes"),
                           R.grava_toml(self.ctx, sigla, base.get("execucoes") or []))

    R.Registro.salva = grava_todas
    try:
        cx3 = com_registros({sigla1: texto1, sigla2: texto2})
        r3, _ = R.Registro.le(cx3, bases)
        r3.registra(sigla1, campos("idex2", texto="c"))
        escritas.clear()
        r3.salva()
        g.testa("se salva gravasse todas as bases, a outra seria gravada também (o caso de "
                "cima falharia)", sigla2 in escritas, f"{escritas}")
    finally:
        R.Registro.salva = original_salva

    cx4 = com_registros({sigla1: texto1, sigla2: texto2})
    r4, _ = R.Registro.le(cx4, bases)
    r4.registra(sigla1, campos("idex2", texto="c"))
    r4.salva()                                  # primeira gravação
    r4.marca(sigla1, ident(I_EX, 2), "vencido")
    r4.acrescenta_duplicata(sigla1, ident(I_EX, 2), "ITEM-MOVIDO", "ITEM-MANTIDO")
    r4.salva()                                  # segunda gravação do mesmo alvo, na mesma
                                                # execução: aceita (a change 12 garante)
    gravado = cx4._destino[alvo1]
    cx5 = com_registros({sigla1: gravado})
    r5, erros5 = R.Registro.le(cx5, bases)
    e5 = r5.entrada(sigla1, ident(I_EX, 2)) or {}
    g.testa("marca e acrescenta_duplicata aparecem na releitura",
            not erros5 and e5.get("estado") == "vencido"
            and e5.get("duplicatas_removidas") == 1
            and e5.get("duplicatas") == [{"item": "ITEM-MOVIDO", "mantido": "ITEM-MANTIDO"}],
            str(e5))
    e5b = next((e for e in ARQ.le_toml(gravado)["execucoes"] if e.get("id") == ident(I_EX, 2)), {})
    g.testa("a segunda salva do mesmo alvo, na mesma execução, é aceita (o texto gravado "
            "traz o estado novo)", e5b.get("estado") == "vencido", str(e5b))

    # O id da próxima execução sai da forma declarada da execução: trocado o prefixo numa
    # cópia da forma, `registra` aloca o id com o prefixo novo, sem outra alteração.
    forma_original = A.I_EX
    copia = copy.copy(forma_original)
    copia.prefixo = "ZX"
    A.I_EX = copia
    try:
        cx6 = com_registros({sigla1: texto1, sigla2: texto2})
        r6, _ = R.Registro.le(cx6, bases)
        nova = r6.registra(sigla1, campos("idex2", texto="c"))
    finally:
        A.I_EX = forma_original
    id_novo = f"{copia.prefixo}1"
    g.testa("forma da execução com o prefixo trocado numa cópia: `registra` aloca o id com "
            "o prefixo novo e o registro o acha", nova["id"] == id_novo
            and r6.entrada(sigla1, id_novo) is nova, f"{nova['id']}")
