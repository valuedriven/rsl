"""Os quatro subcomandos da avaliação: panorama, avaliar, impacto e cascata.

São de leitura: imprimem, não gravam; a única gravação é o retrato datado do dossiê, com
`projeto avaliar --gravar`. Nenhum chama outro subcomando por subprocesso. O dossiê agrega as
verificações pelo registro; o panorama agrega o estado; a cascata percorre o mesmo grafo e o
mesmo registro.
"""

import contextlib
import copy
import datetime
import re
import sys

from ..dominio.controle_terminologico import I_CT
from ..dominio.expressoes import I_STR
from ..erros import Reprovado, Uso
from ..saida import (Saida, detalhe, imprime_json, mais_grave, registra_acao,
                     registra_resumo, reprova)
from . import etapa as E
from . import estado as S
from . import registro as R
from . import rubrica as RUB


def _json(dado):
    imprime_json(dado)


def _pct(valor):
    return "—" if valor is None else f"{valor:.0%}"


def _num(valor):
    if valor is None:
        return "—"
    if isinstance(valor, bool):
        return str(valor)
    if isinstance(valor, (int, float)):
        return f"{valor:.3g}"
    return str(valor)


# ------------------------------------------------------------------------- avaliação
def _estado_da_medida(m):
    """O estado do critério a partir de uma `Medida` já calculada (cache do estado).

    Métrica sem limiar é descritiva: mesmo defasada, é exibida como medida e não entra no
    índice. Defasagem só reprova a métrica que decide por limiar.
    """
    if m.estado == "parcial":
        return RUB.SEM_DADO, f"parcial — {m.detalhe}", m
    if m.estado == "não medido":
        return RUB.SEM_DADO, m.detalhe or "não medido", m
    if m.limiar is None:
        prefixo = "defasado — " if m.estado == "defasado" else ""
        return RUB.MEDIDO, prefixo + (m.detalhe or "medido, sem limiar de aceite"), m
    if m.estado == "defasado":
        return RUB.REPROVADO, f"defasado — {m.detalhe}", m
    if isinstance(m.limiar, (list, tuple)):
        baixo, alto = float(m.limiar[0]), float(m.limiar[-1])
        ok = baixo <= float(m.valor) <= alto
    elif m.direcao == "menor_melhor":
        ok = float(m.valor) <= float(m.limiar)
    else:
        ok = float(m.valor) >= float(m.limiar)
    return (RUB.ATENDIDO if ok else RUB.REPROVADO), (m.detalhe or ""), m


def _cache_de_estado(s):
    """As verificações e métricas já executadas por `estado.coletar`, por id.

    Evita que o dossiê execute duas vezes a mesma conferência: `S.coletar` já roda os
    `CHECKS` e as `MEDIDAS`; `avalia` reusa o resultado e só recorre à execução direta
    quando o id não está no cache.
    """
    checagens = {x["id"]: x for x in s.get("checagens", [])}
    medidas = {}
    for x in s.get("metricas", []):
        ident = x.get("id")
        if ident not in R.MEDIDAS:
            continue
        medidas[ident] = R.Medida(
            valor=x.get("valor"), limiar=x.get("limiar"), origem=x.get("origem") or "",
            data=x.get("data") or "", estado=x.get("estado") or "não medido",
            detalhe=x.get("detalhe") or "", faixa=x.get("faixa"),
            direcao=x.get("direcao") or "maior_melhor",
            defasagens=tuple(tuple(d) for d in (x.get("defasagens") or ())))
    return {"checagens": checagens, "medidas": medidas}


def _avalia_criterio(ctx, rubrica, c, d, etapa_atual, cache=None):
    if c.etapa:
        atual, exigida = E.ordem(etapa_atual), E.ordem(c.etapa)
        if atual is not None and exigida is not None and exigida > atual:
            return RUB.NAO_APLICAVEL, f"etapa {c.etapa} ainda não alcançada", None
    v = R.resolve(c.verificacao)
    if v is None:
        return RUB.REPROVADO, f"verificação {c.verificacao!r} não registrada", None
    if c.tipo == "manual" or v.tipo == "manual":
        return RUB.MANUAL, f"pergunta ao revisor — skill `{v.skill}`", None
    if v.executa is None or v.prova_autoteste:
        return (RUB.SEM_DADO,
                "prova no autoteste, não executada nesta chamada; rode `projeto validar --autoteste`",
                None)
    if v.tipo == "check":
        if cache is not None:
            item = cache["checagens"].get(c.verificacao)
            if item is not None:
                problemas = item.get("problemas") or []
                if item.get("estado") == "ok":
                    return RUB.ATENDIDO, "verificação automática passou", None
                if item.get("estado") == "reprovado":
                    return RUB.REPROVADO, "; ".join(str(x) for x in problemas[:4]), None
                return RUB.SEM_DADO, ("; ".join(str(x) for x in problemas)
                                      or "verificação sem dado"), None
        try:
            problemas = v.executa(ctx)
        except (R.SemDado, Exception) as e:                          # noqa: BLE001
            if isinstance(e, (KeyboardInterrupt, SystemExit)):
                raise
            return RUB.SEM_DADO, str(e), None
        if problemas:
            return RUB.REPROVADO, "; ".join(str(x) for x in problemas[:4]), None
        return RUB.ATENDIDO, "verificação automática passou", None
    # medida
    if cache is not None:
        m = cache["medidas"].get(c.verificacao)
        if m is not None:
            return _estado_da_medida(m)
    try:
        m = v.executa(ctx)
    except R.SemDado as e:
        return RUB.SEM_DADO, str(e), None
    except Exception as e:                                          # noqa: BLE001
        if isinstance(e, (KeyboardInterrupt, SystemExit)):
            raise
        return RUB.SEM_DADO, str(e), None
    return _estado_da_medida(m)


def avalia(ctx, rubrica, d=None, ligada=True):
    d = d if d is not None else ctx.protocolo()
    s = S.coletar(ctx)
    cache = _cache_de_estado(s)
    etapa_atual = s["etapa"]["id"]
    estados, detalhes, medidas = {}, {}, {}
    for secao in rubrica.secoes:
        for c in secao.criterios:
            estado, evid, med = _avalia_criterio(ctx, rubrica, c, d, etapa_atual,
                                                 cache=cache)
            estados[c.id] = estado
            detalhes[c.id] = evid
            if med is not None:
                medidas[c.id] = med.como_dict()
    return s, estados, detalhes, medidas


def _classe(c, rubrica):
    componente = rubrica.componente(c.componente) or {}
    if c.tipo == "medida" or componente.get("estado") in ("execucao", "metricas"):
        return "remedir a execução ou a métrica"
    if componente.get("fonte") == "codigo":
        return "corrigir o código e provar no autoteste"
    if componente.get("fonte") == "artefato":
        return "regenerar o artefato"
    return "revisar a fonte do protocolo e regenerar os dependentes"


def _acao_rubrica(ctx):
    """A ação única da rubrica reprovada, nomeando o arquivo de `[gestao] avaliacao`."""
    return (f"corrigir a rubrica ou o grafo em `{ctx.config.valor('gestao.avaliacao')}` no "
            f"ponto indicado e conferir com `python3 -m rsl projeto validar --dependencias`")


def _acoes_da_verificacao(c, s):
    """As ações corretivas do achado do critério `c`, lidas do estado coletado: as dos
    problemas relatados pela verificação automática ou a ação da métrica pela sua situação."""
    if not s:
        return []
    if c.verificacao in R.MEDIDAS or c.tipo == "medida":
        m = next((x for x in (s.get("metricas") or []) if x.get("id") == c.verificacao), None)
        if m is None:
            return []
        acao = R.acao_da_medida(c.verificacao, m)
        return [acao] if acao else []
    item = next((x for x in (s.get("checagens") or []) if x.get("id") == c.verificacao), None)
    if item is None:
        return []
    acoes = item.get("acoes")
    if not acoes:
        from .. import achados as AC                              # noqa: PLC0415
        acoes = AC.acoes_de(item.get("problemas") or [])
    return list(acoes or [])


def _achados(rubrica, estados, detalhes, s=None):
    saida = []
    n = 0
    for secao in rubrica.secoes:
        for c in secao.criterios:
            if estados.get(c.id) != RUB.REPROVADO:
                continue
            n += 1
            dependentes = RUB.fecho(rubrica, c.componente) or []
            evidencia = detalhes.get(c.id, "")
            classe = _classe(c, rubrica)
            if c.tipo == "medida" and evidencia.startswith("defasado"):
                classe = "reexecutar a busca e remedir"
            acoes = _acoes_da_verificacao(c, s)
            item = {
                "id": f"A{n:02d}", "secao": secao.id, "criterio": c.id,
                "verificacao": c.verificacao, "comando": R.comando(c.verificacao),
                "componente": c.componente, "evidencia": evidencia,
                "classe": classe,
                "dependentes": [x for x, _ in dependentes if x != c.componente],
                "prioridade": "proposta",
                "status": "medido",
            }
            if acoes:
                item["acao"] = "; ".join(acoes)
                item["acoes"] = acoes
            saida.append(item)
    return saida


def _infraestrutura(rubrica, checagens):
    """As conferências do estado que reprovaram e não são critério da rubrica.

    São a infraestrutura do projeto (o catálogo entre elas): relatadas à parte, sem peso,
    sem entrar nas seções pontuadas nem no índice; cada uma com o comando que a regenera e
    a ação corretiva dos problemas que ela relatou.
    """
    from .. import achados as AC                                      # noqa: PLC0415
    de_criterio = {c.verificacao for secao in rubrica.secoes for c in secao.criterios}
    itens = []
    for c in checagens or []:
        if c.get("estado") != "reprovado" or c.get("id") in de_criterio:
            continue
        problemas = c.get("problemas") or [""]
        acoes = list(c.get("acoes") or AC.acoes_de(problemas))
        item = {"id": c["id"],
                "problema": "; ".join(str(p) for p in problemas[:4]),
                "comando": R.comando(c["id"])}
        if acoes:
            item["acao"] = "; ".join(acoes)
            item["acoes"] = acoes
        itens.append(item)
    return itens


def _nao_medidos(rubrica, estados, detalhes):
    sem, nao_apl, manual = [], [], []
    for secao in rubrica.secoes:
        for c in secao.criterios:
            e = estados.get(c.id)
            item = {"secao": secao.id, "criterio": c.id, "nome": c.nome,
                    "componente": c.componente, "evidencia": detalhes.get(c.id, ""),
                    "status": ("sem dado" if e == RUB.SEM_DADO else
                               "não aplicável" if e == RUB.NAO_APLICAVEL else "manual")}
            if e == RUB.SEM_DADO:
                sem.append(item)
            elif e == RUB.NAO_APLICAVEL:
                nao_apl.append(item)
            elif e == RUB.MANUAL:
                manual.append(item)
    return sem, nao_apl, manual


def dossie(ctx, rubrica, ligada=True):
    s, estados, detalhes, medidas = avalia(ctx, rubrica)
    indice, cobertura, avaliadas = RUB.indice_global(rubrica, estados)
    secoes = []
    for secao in rubrica.secoes:
        ind, cob, denom, total = RUB.indice_secao(secao, estados)
        secoes.append({
            "id": secao.id, "nome": secao.nome, "peso": secao.peso,
            "indice": ind, "cobertura": cob, "diagnostico": RUB.diagnostico(rubrica, ind),
            "determinado": denom, "total": total,
            "criterios": [{
                "id": c.id, "nome": c.nome, "componente": c.componente,
                "tipo": c.tipo, "verificacao": c.verificacao, "peso": c.peso,
                "estado": estados.get(c.id), "evidencia": detalhes.get(c.id, ""),
                "metrica": medidas.get(c.id),
                "impacto": [x for x, _ in (RUB.fecho(rubrica, c.componente) or [])
                            if x != c.componente],
            } for c in secao.criterios],
        })
    sem, nao_apl, manual = _nao_medidos(rubrica, estados, detalhes)
    return {
        "rubrica": {"versao": rubrica.versao, "caminho": rubrica.caminho},
        "etapa": s["etapa"],
        "indice_global": indice, "cobertura": cobertura,
        "diagnostico": RUB.diagnostico(rubrica, indice),
        "secoes_avaliadas": [x.id for x in avaliadas],
        "secoes": secoes,
        "metricas": s["metricas"],
        "achados": _achados(rubrica, estados, detalhes, s),
        "infraestrutura": _infraestrutura(rubrica, s.get("checagens")),
        "nao_medido": sem, "nao_aplicavel": nao_apl, "manual": manual,
        "mede": "consistência verificável e estado; não mede qualidade científica",
        "nao_mede": list(S.NAO_MEDE),
        "prioridade": "proposta; o tratamento do achado é decisão do pesquisador",
    }


def _imprime_metricas(d):
    usados = {c["verificacao"] for s in d["secoes"] for c in s["criterios"]
              if c["tipo"] == "medida"}
    if d.get("secao_exibida"):
        metricas = [m for m in d["metricas"] if m["id"] in usados]
    else:
        metricas = d["metricas"]
    linhas = ["", "MÉTRICAS DE QUALIDADE (valor, limiar, origem e data):"]
    if not metricas:
        linhas.append("  —")
    for m in metricas:
        linhas.append(f"  {m['id']:<26} {m['estado']:<12} valor {_num(m.get('valor'))}; "
                      f"limiar {m.get('limiar')}; origem {m.get('origem') or '—'}; "
                      f"data {m.get('data') or '—'}")
        if m.get("detalhe"):
            linhas.append(f"      {m['detalhe']}")
        if m.get("faixa") is not None:
            linhas.append(f"      faixa de decisão: {m['faixa']}")
    detalhe(*linhas)


def _imprime_dossie(d, detalhado=False, secao=None):
    print("DOSSIÊ DE CONSISTÊNCIA DO PROJETO")
    detalhe(f"  rubrica: versão {d['rubrica']['versao']} ({d['rubrica']['caminho']})")
    et = d["etapa"]
    ev = "; ".join(f"{x['artefato']} ({x['caminho']})" for x in et["evidencia"]
                   if x.get("presente"))
    print(f"  etapa inferida: {et['id']} — {et['nome']}"
          f"{' (não representada neste repositório)' if et.get('nao_representada') else ''}")
    print(f"    evidência: {ev or '—'}")
    if et.get("conflito"):
        print("    evidência conflitante: " + "; ".join(
            f"{x['etapa']} {x['artefato']}" for x in et["conflito"]))
    print("  o índice mede consistência verificável e estado; não mede qualidade científica")
    print(f"\nÍNDICE GLOBAL: {_pct(d['indice_global'])} ({d['diagnostico']}) — "
          f"cobertura {_pct(d['cobertura'])}")
    tabela = ["", "Tabela por seção:",
              f"  {'seção':<26} {'peso':>5} {'índice':>8} {'cobertura':>10}  diagnóstico"]
    detalhado_linhas = []
    for s in d["secoes"]:
        if secao and s["id"] != secao:
            continue
        tabela.append(f"  {s['id'][:26]:<26} {s['peso']:>5.0f} {_pct(s['indice']):>8} "
                      f"{_pct(s['cobertura']):>10}  {s['diagnostico']}")
        if detalhado:
            for c in s["criterios"]:
                detalhado_linhas.append(f"    {c['id']:<5} [{c['estado']:<14}] {c['nome']}")
                detalhado_linhas.append(
                    f"          componente {c['componente']}; {c['evidencia']}")
                if c["metrica"]:
                    m = c["metrica"]
                    detalhado_linhas.append(
                        f"          métrica {_num(m.get('valor'))}; limiar "
                        f"{m.get('limiar')}; origem {m.get('origem')}; "
                        f"data {m.get('data')}")
                if c["impacto"]:
                    detalhado_linhas.append(f"          impacto: {', '.join(c['impacto'])}")
    detalhe(*tabela)
    for linha in detalhado_linhas:
        print(linha)
    _imprime_metricas(d)
    print("\nACHADOS PROPOSTOS (a prioridade é sugestão; o tratamento do achado é decisão do "
          "pesquisador):")
    if not d["achados"]:
        print("  nenhum achado reprovado")
    for a in d["achados"]:
        print(f"  {a['id']} [{a['componente']}] {a['evidencia']}")
        print(f"       verificação: {a['verificacao']} (`{a['comando']}`); "
              f"classe: {a['classe']}; ação: {a.get('acao') or '—'}; dependentes: "
              f"{', '.join(a['dependentes']) or '—'}")
    print("\nCONFERÊNCIAS DE INFRAESTRUTURA REPROVADAS (sem peso; não entram no índice nem "
          "na cobertura):")
    for x in d["infraestrutura"]:
        print(f"  {x['id']}: {x['problema']}")
        print(f"       regenera com `{x['comando']}`; ação: {x.get('acao') or '—'}")
    if not d["infraestrutura"]:
        print("  —")
    print("\nNÃO MEDIDO (sem dado; não conta como aprovado):")
    for x in d["nao_medido"]:
        print(f"  - {x['secao']}/{x['criterio']} {x['componente']}: {x['evidencia']}")
    if not d["nao_medido"]:
        print("  —")
    print("\nNÃO APLICÁVEL (etapa ainda não alcançada):")
    for x in d["nao_aplicavel"]:
        print(f"  - {x['secao']}/{x['criterio']}: {x['evidencia']}")
    if not d["nao_aplicavel"]:
        print("  —")
    print("\nACHADOS MANUAIS / PERGUNTAS AO REVISOR (status manual; não entram no índice):")
    for x in d["manual"]:
        print(f"  - {x['secao']}/{x['criterio']} {x['componente']}: {x['evidencia']}")
    if not d["manual"]:
        print("  —")


def _md_celula(valor):
    """Texto de uma célula Markdown: tubo escapado e quebra de linha trocada por espaço."""
    texto = str(valor) if valor is not None else "—"
    if texto == "":
        return "—"
    return texto.replace("|", "\\|").replace("\n", " ")


def _tabela_md(cabecalho, linhas):
    """Tabela Markdown com cabeçalho e linhas de células já formatadas."""
    saida = ["| " + " | ".join(cabecalho) + " |",
             "| " + " | ".join("---" for _ in cabecalho) + " |"]
    saida += ["| " + " | ".join(_md_celula(x) for x in linha) + " |" for linha in linhas]
    return saida


def _cita_chaves(ctx, texto):
    """Troca no texto o caminho resolvido de uma chave de `config.toml` pela citação da
    chave (`[relato] avaliacao`): o retrato é versionado, e o caminho se escreve só no
    `config.toml`."""
    from .. import coerencia as CO                                 # noqa: PLC0415
    for padrao, rotulo, _ancora in CO._padroes_configurados(ctx.config, ctx.protocolo()):
        texto = re.sub(padrao, lambda _m, r=rotulo: f"`{r}`", texto)
    return texto


def _retrato(d, ctx, quando=None):
    """O dossiê detalhado em Markdown, com a data e a hora da avaliação."""
    quando = quando or datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    linhas = ["# Dossiê de consistência do projeto", "",
              f"Avaliação em {quando}.", "",
              f"- **rubrica:** versão {d['rubrica']['versao']} ({d['rubrica']['caminho']})"]
    et = d["etapa"]
    ev = "; ".join(f"{x['artefato']} ({x['caminho']})" for x in et["evidencia"]
                   if x.get("presente"))
    linhas.append(f"- **etapa inferida:** {et['id']} — {et['nome']}"
                  f"{' (não representada neste repositório)' if et.get('nao_representada') else ''}")
    linhas.append(f"  - **evidência:** {ev or '—'}")
    if et.get("conflito"):
        linhas.append("  - **evidência conflitante:** " + "; ".join(
            f"{x['etapa']} {x['artefato']}" for x in et["conflito"]))
    linhas.append("- o índice mede consistência verificável e estado; não mede qualidade "
                  "científica")
    linhas += ["", "## Índice global", "",
               f"**Índice global:** {_pct(d['indice_global'])} ({d['diagnostico']}) — "
               f"cobertura {_pct(d['cobertura'])}", "",
               "## Tabela por seção", ""]
    linhas += _tabela_md(
        ("seção", "peso", "índice", "cobertura", "diagnóstico"),
        [(s["id"], f"{s['peso']:.0f}", _pct(s["indice"]), _pct(s["cobertura"]),
          s["diagnostico"]) for s in d["secoes"]])
    linhas += ["", "## Critérios por seção"]
    for s in d["secoes"]:
        linhas += ["", f"### {s['id']} — {s['nome']}", ""]
        linhas += _tabela_md(
            ("critério", "estado", "componente", "evidência", "métrica", "impacto"),
            [(f"{c['id']} {c['nome']}", c["estado"], c["componente"], c["evidencia"],
              (f"valor {_num(c['metrica'].get('valor'))}; limiar {c['metrica'].get('limiar')}; "
               f"origem {c['metrica'].get('origem') or '—'}; "
               f"data {c['metrica'].get('data') or '—'}") if c["metrica"] else "—",
              ", ".join(c["impacto"]) or "—") for c in s["criterios"]])
    usados = {c["verificacao"] for s in d["secoes"] for c in s["criterios"]
              if c["tipo"] == "medida"}
    metricas = ([m for m in d["metricas"] if m["id"] in usados]
                if d.get("secao_exibida") else d["metricas"])
    linhas += ["", "## Métricas de qualidade", ""]
    if metricas:
        linhas += _tabela_md(
            ("id", "estado", "valor", "limiar", "origem", "data", "detalhe",
             "faixa de decisão"),
            [(m["id"], m["estado"], _num(m.get("valor")), m.get("limiar"),
              m.get("origem") or "—", m.get("data") or "—", m.get("detalhe") or "—",
              m.get("faixa") if m.get("faixa") is not None else "—") for m in metricas])
    else:
        linhas.append("—")
    linhas += ["", "## Achados propostos", "",
               "A prioridade é sugestão; o tratamento do achado é decisão do pesquisador.", ""]
    if d["achados"]:
        linhas += _tabela_md(
            ("id", "componente", "evidência", "verificação", "comando", "classe", "ação",
             "dependentes"),
            [(a["id"], a["componente"], a["evidencia"], a["verificacao"], a["comando"],
              a["classe"], a.get("acao") or "—",
              ", ".join(a["dependentes"]) or "—") for a in d["achados"]])
    else:
        linhas.append("nenhum achado reprovado")
    linhas += ["", "## Conferências de infraestrutura reprovadas", "",
               "Sem peso; não entram no índice nem na cobertura.", ""]
    if d["infraestrutura"]:
        linhas += _tabela_md(
            ("id", "problema", "comando que regenera", "ação"),
            [(x["id"], x["problema"], x.get("comando") or "—", x.get("acao") or "—")
             for x in d["infraestrutura"]])
    else:
        linhas.append("—")
    for titulo, chave, campo, com_componente in (
            ("Não medido", "nao_medido", "sem dado; não conta como aprovado", True),
            ("Não aplicável", "nao_aplicavel", "etapa ainda não alcançada", False),
            ("Achados manuais / perguntas ao revisor", "manual",
             "status manual; não entram no índice", True)):
        linhas += ["", f"## {titulo}", "", campo.capitalize() + ":", ""]
        if d[chave]:
            for x in d[chave]:
                prefixo = f"{x['secao']}/{x['criterio']}"
                if com_componente:
                    prefixo += f" {x.get('componente') or ''}".rstrip()
                linhas.append(f"- {prefixo}: {x['evidencia']}")
        else:
            linhas.append("—")
    texto = "\n".join(linhas).rstrip("\n") + "\n"
    return _cita_chaves(ctx, texto)


def _confere_combinacao_de_avaliar(a):
    """`--gravar` é exclusivo com `--json` e com `--secao`, que podem vir juntos entre si."""
    if getattr(a, "gravar", False):
        junto = [x for x in ("json", "secao") if getattr(a, x, None)]
        if junto:
            raise Uso("--gravar é exclusivo com " + " e ".join(f"--{x}" for x in junto))


def _renderiza_avaliacao(ctx, a, dados):
    """Recorte por `--secao` e renderização do dossiê já avaliado (`--json`, texto ou
    retrato gravado)."""
    _confere_combinacao_de_avaliar(a)
    filtro = getattr(a, "secao", None)
    if filtro:
        if not any(s["id"] == filtro for s in dados["secoes"]):
            raise Uso(f"seção {filtro!r} não existe na rubrica. Seções: "
                      f"{', '.join(s['id'] for s in dados['secoes'])}")
        dados["secoes"] = [s for s in dados["secoes"] if s["id"] == filtro]
        for chave in ("achados", "nao_medido", "nao_aplicavel", "manual"):
            dados[chave] = [x for x in dados[chave] if x.get("secao") == filtro]
        usados = {c["verificacao"] for s in dados["secoes"] for c in s["criterios"]
                  if c["tipo"] == "medida"}
        dados["metricas"] = [m for m in dados["metricas"] if m["id"] in usados]
        dados["secao_exibida"] = filtro
    acoes = []
    for x in dados["achados"]:
        acoes += x.get("acoes") or ([x["acao"]] if x.get("acao") else [])
    if not filtro:
        for x in dados["infraestrutura"]:
            acoes += x.get("acoes") or ([x["acao"]] if x.get("acao") else [])
    codigo = reprova(*acoes) if dados["achados"] else Saida.OK
    resumo = (f"avaliado: índice global {_pct(dados['indice_global'])} "
              f"({dados['diagnostico']}); {len(dados['achados'])} achado(s) proposto(s), "
              f"{len(dados['infraestrutura'])} conferência(s) de infraestrutura reprovada(s)")
    if getattr(a, "gravar", False):
        from ..arquivos import grava                                 # noqa: PLC0415
        caminho = ctx.config.caminho("relato.avaliacao")
        caminho.parent.mkdir(parents=True, exist_ok=True)
        grava(caminho, _retrato(dados, ctx))
        registra_resumo(f"{resumo}; gravado em {ctx.config.valor('relato.avaliacao')}")
        print(f"Gravado: {ctx.config.valor('relato.avaliacao')}")
        return codigo
    registra_resumo(f"{resumo}; nada foi gravado")
    if getattr(a, "json", False):
        dados["codigo"] = int(codigo)
        _json(dados)
        return codigo
    _imprime_dossie(dados, detalhado=getattr(a, "detalhado", False),
                    secao=getattr(a, "secao", None))
    return codigo


def cmd_avaliar(ctx, a=None, dados=None):
    # Com o dossiê já avaliado, as variantes de renderização e de `--secao` não repetem a
    # avaliação; a cópia protege o estado do chamador do recorte de `--secao`.
    _confere_combinacao_de_avaliar(a)
    if dados is not None:
        return _renderiza_avaliacao(ctx, a, copy.deepcopy(dados))
    caminho = ctx.config.valor("gestao.avaliacao")
    try:
        rubrica = RUB.carrega(ctx)
    except Exception as e:                                          # noqa: BLE001
        from ..erros import DadosInvalidos, ProtocoloInvalido        # noqa: PLC0415
        if isinstance(e, DadosInvalidos):
            e.relata()
            texto = f"{e} — `[gestao] avaliacao` = {caminho!r}"
            registra_resumo(f"rubrica ausente ou ilegível: {e}; nada foi gravado")
            if getattr(a, "json", False):
                _json({"erro": str(e), "caminho": caminho, "detalhe": texto,
                       "codigo": int(Saida.DADOS)})
            else:
                print(texto)
            return Saida.DADOS
        raise
    d = ctx.protocolo()
    if getattr(a, "json", False):
        # A coleta das métricas relata no stdout o que lê; no modo JSON esse relato vai ao
        # stderr, para que o stdout continue sendo só o documento JSON.
        with contextlib.redirect_stdout(sys.stderr):
            problemas = RUB.validar(ctx, rubrica, d, ligada=getattr(a, "ligada", True))
            dados = (None if problemas
                     else dossie(ctx, rubrica, ligada=getattr(a, "ligada", True)))
    else:
        problemas = RUB.validar(ctx, rubrica, d, ligada=getattr(a, "ligada", True))
        dados = (None if problemas
                 else dossie(ctx, rubrica, ligada=getattr(a, "ligada", True)))
    if problemas:
        codigo = reprova(_acao_rubrica(ctx))
        registra_resumo(f"rubrica reprovada: {len(problemas)} problema(s); nada foi gravado")
        if getattr(a, "json", False):
            _json({"erro": "rubrica reprovada", "problemas": problemas,
                   "codigo": int(codigo)})
        else:
            print("RUBRICA REPROVADA:")
            for p in problemas:
                print("  -", p)
        return codigo
    return _renderiza_avaliacao(ctx, a, dados)


# ---------------------------------------------------------------------------- impacto
def impacto(ctx, rubrica, componente):
    if componente not in rubrica.componentes:
        raise Uso(f"componente {componente!r} não está no grafo. Conhecidos: "
                  f"{', '.join(sorted(rubrica.componentes))}")
    _, arestas = RUB.fecho_arestas(rubrica, componente)
    saida = [{"componente": componente, "de": None, "tipo": None,
              "verificacao": None, "acao": None}]
    for aresta in arestas:
        saida.append({"componente": aresta.para, "de": aresta.de,
                      "tipo": aresta.tipo, "verificacao": aresta.verificacao,
                      "acao": aresta.acao})
    return saida


def cmd_impacto(ctx, a=None):
    try:
        rubrica = RUB.carrega(ctx)
    except Exception as e:                                          # noqa: BLE001
        from ..erros import DadosInvalidos                          # noqa: PLC0415
        if isinstance(e, DadosInvalidos):
            e.relata()
            registra_resumo(f"rubrica ausente ou ilegível: {e}; nada foi gravado")
            if getattr(a, "json", False):
                _json({"erro": str(e), "codigo": int(Saida.DADOS)})
            else:
                print(e)
            return Saida.DADOS
        raise
    problemas = RUB.validar(ctx, rubrica)
    if problemas:
        registra_resumo(f"rubrica reprovada: {len(problemas)} problema(s); nada foi gravado")
        codigo = reprova(_acao_rubrica(ctx))
        if getattr(a, "json", False):
            _json({"erro": "rubrica reprovada", "problemas": problemas,
                   "codigo": int(codigo)})
        else:
            print("RUBRICA REPROVADA:")
            for p in problemas:
                print("  -", p)
        return codigo
    cadeia = impacto(ctx, rubrica, a.componente)
    registra_resumo(f"impacto de {a.componente}: {len(cadeia)} componente(s) no fecho "
                    f"transitivo; nada foi gravado")
    if getattr(a, "json", False):
        _json({"componente": a.componente, "cadeia": cadeia,
               "codigo": int(Saida.OK)})
        return Saida.OK
    print(f"IMPACTO DE {a.componente} — fecho transitivo em ordem topológica")
    for x in cadeia:
        if x["de"] is None:
            print(f"  {x['componente']}")
            continue
        print(f"  {x['de']} → {x['componente']}  ({x['tipo']}; {x['verificacao']}; "
              f"ação: {x['acao']})")
    return Saida.OK


# ---------------------------------------------------------------------------- cascata
def _bases(ctx, d):
    return {b["sigla"]: str(ctx.config.busca(b["sigla"])) for b in d.get("bases", [])}


def _execucao_da_verificacao(ctx, rubrica, v, d, cache):
    """(erro, [(problema, componentes nomeados)]) da verificação de construção `v`, uma vez
    por chamada (`cache`)."""
    if cache is not None and v.id in cache:
        return cache[v.id]
    try:
        problemas = v.executa(ctx)
        bases = _bases(ctx, d)
        r = (None, [(p, R.componentes_nomeados(v, p, rubrica.componentes, bases))
                    for p in problemas])
    except (R.SemDado, Exception) as e:                              # noqa: BLE001
        if isinstance(e, (KeyboardInterrupt, SystemExit)):
            raise
        r = (str(e), [])
    if cache is not None:
        cache[v.id] = r
    return r


def da_aresta(a, comps):
    """A reprovação de componentes `comps` cabe à aresta `a`: nomeia a origem ou o destino."""
    return any(R.casa(c, lado) for c in comps for lado in (a.de, a.para))


def estado_aresta(ctx, rubrica, a, d, cache=None):
    if a.tipo == "manual":
        v = R.resolve(a.verificacao, "manual")
        skill = (v.skill if v and v.skill else a.verificacao)
        return "não detectável", f"skill `{skill}`; não se apresenta como verificada"
    if a.tipo == "conferencia":
        v = R.resolve(a.verificacao, "medida")
        if v is None:
            return "reprovado", f"métrica {a.verificacao!r} não registrada"
        try:
            m = v.executa(ctx)
        except R.SemDado as e:
            return "sem dado", str(e)
        except Exception as e:                                      # noqa: BLE001
            if isinstance(e, (KeyboardInterrupt, SystemExit)):
                raise
            return "sem dado", str(e)
        if cache is not None:
            cache[("medida", a.verificacao)] = m
        if m.estado == "defasado":
            return "defasado", f"defasado — {m.detalhe}"
        if m.estado == "parcial":
            return "sem dado", f"parcial — {m.detalhe}"
        if m.limiar is None:
            return "medido sem limiar", m.detalhe
        if isinstance(m.limiar, (list, tuple)):
            baixo, alto = float(m.limiar[0]), float(m.limiar[-1])
            ok = baixo <= float(m.valor) <= alto
        elif m.direcao == "menor_melhor":
            ok = float(m.valor) <= float(m.limiar)
        else:
            ok = float(m.valor) >= float(m.limiar)
        return ("ok" if ok else "reprovado",
                f"{m.detalhe}; valor {m.valor!r}, limiar {m.limiar!r}; origem {m.origem}")
    # construção: a reprovação marca só a aresta cujo componente ela nomeia.
    v = R.resolve(a.verificacao, "check")
    if v is None:
        return "reprovado", f"verificação {a.verificacao!r} não registrada"
    if v.prova_autoteste or v.executa is None:
        return "prova no autoteste, não executada", f"verificação `{a.verificacao}`"
    erro, problemas = _execucao_da_verificacao(ctx, rubrica, v, d, cache)
    if erro is not None:
        return "sem dado", erro
    proprios = [p for p, comps in problemas if da_aresta(a, comps)]
    if proprios:
        return "defasado", "; ".join(proprios[:3])
    if any(not comps for _, comps in problemas):
        return ("indeterminado", f"a verificação `{a.verificacao}` reprova sem nomear "
                                 f"componente do grafo: ver `reprovado, não localizado`; a "
                                 f"aresta não se dá por ok")
    if problemas:
        alheios = sorted({c for _, comps in problemas for c in comps})
        return ("ok na aresta", f"a verificação `{a.verificacao}` reprova só por componente "
                                f"alheio à aresta ({', '.join(alheios)}): ver as "
                                f"reprovações sob {', '.join(alheios)}")
    return "ok", f"verificação `{a.verificacao}` passou"


ESTADOS_REPROVADOS = ("defasado", "reprovado", "indeterminado")


def problemas_da_aresta(a, problemas):
    """Os problemas da verificação que tratam da aresta `a`: os que a nomeiam e os que não
    nomeiam componente algum."""
    return [p for p, comps in problemas if not comps or da_aresta(a, comps)]


def acoes_da_aresta(ctx, rubrica, a, estado, cache=None):
    """As ações corretivas da aresta que leva a REPROVADO: o comando de regeneração
    declarado com `--gravar`; na de conferência, a ação da métrica; na de construção sem
    comando, a dos problemas do check que a defasaram."""
    if estado not in ESTADOS_REPROVADOS:
        return []
    if a.tipo == "conferencia":
        m = cache.get(("medida", a.verificacao)) if cache is not None else None
        if m is None:
            return [_acao_rubrica(ctx)]
        acao = R.acao_da_medida(a.verificacao, m)
        return [acao] if acao else []
    if a.comando:
        return [f"python3 -m rsl {a.comando} --gravar"]
    if a.tipo == "construcao" and cache is not None:
        entrada = cache.get(a.verificacao)
        if entrada is not None:
            from .. import achados as AC                              # noqa: PLC0415
            _, problemas = entrada
            acoes = AC.acoes_de(problemas_da_aresta(a, problemas), ctx.config)
            if acoes:
                return acoes
        if estado == "reprovado":
            return [_acao_rubrica(ctx)]
    return []


def reprovacoes(rubrica, cache):
    """(por componente {comp: [(verificacao, problema)]}, não localizadas [(verificacao,
    problema)]): cada reprovação uma vez, sob o primeiro componente, na ordem topológica, que
    ela nomeia."""
    ordem = {c: i for i, c in enumerate(RUB.ordem_topologica(rubrica))}
    por_componente, nao_localizadas, vistos = {}, [], set()
    for vid, entrada in cache.items():
        if not isinstance(vid, str):
            continue
        _erro, problemas = entrada
        for p, comps in problemas:
            if (vid, p) in vistos:
                continue
            vistos.add((vid, p))
            if not comps:
                nao_localizadas.append((vid, p))
                continue
            primeiro = min(comps, key=lambda c: ordem.get(c, len(ordem)))
            outros = sorted(comps - {primeiro})
            por_componente.setdefault(primeiro, []).append(
                (vid, p + (f" [também: {', '.join(outros)}]" if outros else "")))
    return dict(sorted(por_componente.items(), key=lambda x: ordem.get(x[0], 0))), \
        nao_localizadas


def cascata(ctx, rubrica, d):
    """(itens das arestas, reprovações por componente, não localizadas, código)."""
    cache = {}
    itens = []
    acoes = []
    for a_ in rubrica.arestas:
        estado, evid = estado_aresta(ctx, rubrica, a_, d, cache)
        da_aresta = acoes_da_aresta(ctx, rubrica, a_, estado, cache)
        acoes += da_aresta
        item = {"de": a_.de, "para": a_.para, "tipo": a_.tipo,
                "verificacao": a_.verificacao, "acao": a_.acao,
                "comando": getattr(a_, "comando", None),
                "estado": estado, "evidencia": evid}
        if da_aresta:
            item["acao_corretiva"] = "; ".join(da_aresta)
        itens.append(item)
    por_comp, soltas = reprovacoes(rubrica, cache)
    from .. import achados as AC                                  # noqa: PLC0415
    for vid, entrada in cache.items():
        if not isinstance(vid, str):
            continue
        _erro, problemas = entrada
        acoes += AC.acoes_de([p for p, _ in problemas], ctx.config)
    if any(x["estado"] in ESTADOS_REPROVADOS for x in itens) or por_comp or soltas:
        return itens, por_comp, soltas, reprova(*acoes)
    return itens, por_comp, soltas, Saida.OK


def _rubrica_valida(ctx, a):
    """(rubrica, d) ou o código de saída já relatado."""
    try:
        rubrica = RUB.carrega(ctx)
    except Exception as e:                                          # noqa: BLE001
        from ..erros import DadosInvalidos                          # noqa: PLC0415
        if isinstance(e, DadosInvalidos):
            e.relata()
            registra_resumo(f"rubrica ausente ou ilegível: {e}; nada foi gravado")
            if getattr(a, "json", False):
                _json({"erro": str(e), "codigo": int(Saida.DADOS)})
            else:
                print(e)
            return Saida.DADOS
        raise
    d = ctx.protocolo()
    problemas = RUB.validar(ctx, rubrica, d)
    if problemas:
        registra_resumo(f"rubrica reprovada: {len(problemas)} problema(s); nada foi gravado")
        codigo = reprova(_acao_rubrica(ctx))
        if getattr(a, "json", False):
            _json({"erro": "rubrica reprovada", "problemas": problemas,
                   "codigo": int(codigo)})
        else:
            print("RUBRICA REPROVADA:")
            for p in problemas:
                print("  -", p)
        return codigo
    return rubrica, d


def cmd_cascata(ctx, a=None):
    r = _rubrica_valida(ctx, a)
    if isinstance(r, Saida):
        return r
    rubrica, d = r
    itens, por_comp, soltas, codigo = cascata(ctx, rubrica, d)
    reprovadas = [x for x in itens if x["estado"] in ESTADOS_REPROVADOS + ("sem dado",)]
    registra_resumo(
        f"conferido: {len(itens)} aresta(s) da rubrica, {len(reprovadas)} com problema, "
        f"{len(por_comp) + len(soltas)} reprovação(ões) por componente; nada foi gravado")
    if getattr(a, "json", False):
        _json({"versao": rubrica.versao, "arestas": itens,
               "reprovacoes": [{"componente": c, "verificacao": v, "problema": p}
                               for c, xs in por_comp.items() for v, p in xs],
               "nao_localizadas": [{"verificacao": v, "problema": p} for v, p in soltas],
               "codigo": int(codigo)})
        return codigo
    print(f"CASCATA DAS ARESTAS — rubrica versão {rubrica.versao}")
    for x in itens:
        linhas = [f"  {x['de']} → {x['para']} [{x['tipo']}; {x['verificacao']}; "
                  f"ação {x['acao']}]",
                  f"      {x['estado']}: {x['evidencia']}"]
        if x.get("acao_corretiva"):
            linhas.append(f"      ação corretiva: {x['acao_corretiva']}")
        if x in reprovadas:
            for linha in linhas:
                print(linha)
        else:
            detalhe(*linhas)
    if por_comp:
        print("\nREPROVAÇÕES POR COMPONENTE (cada uma uma vez):")
        for c, xs in por_comp.items():
            for v, p in xs:
                print(f"  {c} [{v}]: {p}")
    if soltas:
        print("\nREPROVADO, NÃO LOCALIZADO (a reprovação não nomeia componente do grafo):")
        from .. import achados as AC                                  # noqa: PLC0415
        for v, p in soltas:
            print(f"  [{v}]: {p}")
            for acao in AC.acoes_de([p], ctx.config):
                print(f"      ação corretiva: {acao}")
    detalhe("\nCOMPONENTES DE CÓDIGO:")
    for ident, c in rubrica.componentes.items():
        if c.get("fonte") == "codigo":
            detalhe(f"  {ident}: prova no autoteste, não executada nesta chamada")
    return codigo


# -------------------------------------------------------------------------- atualizar
def _ordem_das_arestas(rubrica):
    pos = {c: i for i, c in enumerate(RUB.ordem_topologica(rubrica))}
    return sorted(rubrica.arestas, key=lambda a: (pos[a.de], pos[a.para]))


def _regeneraveis_defasadas(ctx, rubrica, d):
    """As arestas `construcao` com ação `regenerar` que a cascata relata defasadas, em ordem
    topológica."""
    cache = {}
    return [a for a in _ordem_das_arestas(rubrica)
            if a.tipo == "construcao" and a.acao == "regenerar"
            and estado_aresta(ctx, rubrica, a, d, cache)[0] == "defasado"]


def _pendentes_alem(rubrica, arestas):
    """As arestas dependentes, com ação `remedir` ou `revisar`, do destino de `arestas`, em
    ordem topológica, sem repetição."""
    vistas, saida = set(), []
    for a in arestas:
        _, dependentes = RUB.fecho_arestas(rubrica, a.para)
        for x in dependentes:
            if x.acao in ("remedir", "revisar") and (x.de, x.para) not in vistas:
                vistas.add((x.de, x.para))
                saida.append(x)
    return saida


def executa_comando(comando, ctx):
    """Executa `python3 -m rsl <comando> --gravar` no mesmo processo, sobre `ctx`; o código
    de saída do comando."""
    from .. import tabela_de_comandos as T                          # noqa: PLC0415
    from ..erros import ErroRSL                                     # noqa: PLC0415
    from ..saida import em_resumo                                   # noqa: PLC0415
    ap, _ = T.parser()
    a = ap.parse_args(comando.split() + ["--gravar"])
    with em_resumo():
        try:
            return Saida(a.executa(ctx, a))
        except ErroRSL as e:
            print(e)
            return Saida(e.codigo)


def atualiza(ctx, gravar=False, executor=executa_comando, recarrega=None, saida=print,
             validada=None):
    """`projeto atualizar`: sem `gravar`, lista as arestas regeneráveis defasadas, em ordem
    topológica, com o comando de cada uma; com `gravar`, executa o comando de cada uma, na
    ordem, e confere a aresta depois dele, parando na primeira falha. Não executa ação
    `remedir` nem `revisar`: lista as dependentes com essas ações como pendentes.
    `validada`: (rubrica, d) já carregados e validados por quem chama, para não validar duas
    vezes."""
    from ..contexto import Contexto                                 # noqa: PLC0415
    recarrega = recarrega or (lambda: Contexto.carrega(
        ctx.config.arquivo, copia=ctx.copia, saida=ctx._saida))
    if validada is not None:
        rubrica, d = validada
    else:
        rubrica = RUB.carrega(ctx)
        d = ctx.protocolo()
        problemas = RUB.validar(ctx, rubrica, d)
        if problemas:
            registra_resumo(f"rubrica reprovada: {len(problemas)} problema(s); nada foi "
                            f"gravado")
            saida("RUBRICA REPROVADA:")
            for p in problemas:
                saida(f"  - {p}")
            return reprova(_acao_rubrica(ctx))
    defasadas = _regeneraveis_defasadas(ctx, rubrica, d)
    if not defasadas:
        registra_resumo("conferido: nenhuma aresta de construção regenerável defasada; "
                        "nada foi gravado")
        saida("Nenhuma aresta de construção regenerável defasada; nada a atualizar.")
        return Saida.OK
    rotulo = lambda a: f"{a.de} → {a.para} [{a.verificacao}]"      # noqa: E731
    saida("ARESTAS REGENERÁVEIS DEFASADAS, em ordem topológica:")
    for a in defasadas:
        saida(f"  {rotulo(a)}: " + (f"`python3 -m rsl {a.comando} --gravar`" if a.comando
                                     else "regenerar à mão"))
    pendentes = _pendentes_alem(rubrica, defasadas)
    if not gravar:
        _relata_pendentes(pendentes, saida)
        registra_resumo(f"conferido: {len(defasadas)} aresta(s) regenerável(is) defasada(s), "
                        f"{len(pendentes)} pendente(s) de remediação ou revisão; ensaio, "
                        f"nada foi gravado")
        saida("Ensaio: nada foi gravado. Com --gravar, os comandos são executados na ordem.")
        return Saida.OK
    feitas = []
    executados = []
    for a in _ordem_das_arestas(rubrica):
        if (a.de, a.para) not in {(x.de, x.para) for x in defasadas}:
            continue
        # A regeneração de uma aresta anterior pode ter resolvido esta: confere de novo.
        atual = recarrega()
        estado, evid = estado_aresta(atual, rubrica, a, atual.protocolo())
        if estado != "defasado":
            detalhe(f"  {rotulo(a)}: {estado} depois das regenerações anteriores.",
                    emite=saida)
            continue
        if not a.comando:
            registra_resumo(f"interrompido em {rotulo(a)}: sem `comando` declarado de "
                            f"regeneração; nada foi gravado")
            saida(f"PARADA em {rotulo(a)}: sem `comando` declarado — regenerar à mão; as "
                  f"arestas seguintes não foram executadas.")
            _relata_pendentes(_pendentes_alem(rubrica, feitas), saida)
            return reprova(
                f"a aresta {rotulo(a)} não declara comando de regeneração: regenerar o "
                f"artefato à mão e conferir com `python3 -m rsl projeto validar "
                f"--dependencias`")
        saida(f"Executando `python3 -m rsl {a.comando} --gravar` para {rotulo(a)}:")
        codigo = executor(a.comando, atual)
        executados.append(a.comando)
        if codigo != Saida.OK:
            saida(f"PARADA em {rotulo(a)}: `{a.comando} --gravar` terminou com "
                  f"{Saida(codigo).name}; as arestas seguintes não foram executadas.")
            # O comando pode ter gravado parte (uma base sim, outra não): a aresta se confere
            # de novo para dizer se o código vem dela ou de parte alheia a ela.
            depois = recarrega()
            estado, evid = estado_aresta(depois, rubrica, a, depois.protocolo())
            if estado == "defasado":
                saida(f"  {rotulo(a)} continua defasada: {evid}")
            else:
                saida(f"  {rotulo(a)} ficou {estado} depois do comando: o código vem de "
                      f"parte do comando alheia a esta aresta (ver a saída acima); {evid}")
            _relata_pendentes(_pendentes_alem(rubrica, feitas), saida)
            registra_resumo(f"interrompido em {rotulo(a)}: `{a.comando} --gravar` terminou "
                            f"com {Saida(codigo).name}; {len(feitas)} aresta(s) regenerada(s)")
            acao = (f"corrigir a falha de `python3 -m rsl {a.comando} --gravar` em "
                    f"{rotulo(a)} apontada na saída e repetir "
                    f"`python3 -m rsl projeto atualizar --gravar`")
            registra_acao(acao)
            return Saida(codigo)
        depois = recarrega()
        estado, evid = estado_aresta(depois, rubrica, a, depois.protocolo())
        if estado == "defasado":
            saida(f"PARADA em {rotulo(a)}: continua defasada depois de `{a.comando} "
                  f"--gravar` — o defeito está na fonte: {evid}; as arestas seguintes "
                  f"não foram executadas.")
            _relata_pendentes(_pendentes_alem(rubrica, feitas), saida)
            registra_resumo(f"interrompido em {rotulo(a)}: continua defasada depois de "
                            f"`{a.comando} --gravar`; {len(feitas)} aresta(s) regenerada(s)")
            return reprova(
                f"corrigir a fonte da aresta {rotulo(a)}, que continua defasada depois de "
                f"`python3 -m rsl {a.comando} --gravar`, e repetir "
                f"`python3 -m rsl projeto atualizar --gravar`")
        detalhe(f"  {rotulo(a)}: {estado} depois da regeneração.", emite=saida)
        feitas.append(a)
    pendentes_fim = _pendentes_alem(rubrica, feitas or defasadas)
    _relata_pendentes(pendentes_fim, saida)
    registra_resumo(f"gravado: {len(feitas)} aresta(s) regenerada(s); "
                    f"{len(pendentes_fim)} pendente(s) de remediação ou revisão")
    return Saida.OK


def _relata_pendentes(pendentes, saida):
    if not pendentes:
        return
    saida("PENDENTES DE QUEM AS EXECUTA (o comando não executa `remedir` nem `revisar`):")
    for x in pendentes:
        saida(f"  {x.de} → {x.para}: {x.acao} ({x.verificacao})")


def cmd_atualizar(ctx, a=None):
    r = _rubrica_valida(ctx, a)
    if isinstance(r, Saida):
        return r
    return atualiza(ctx, gravar=bool(getattr(a, "gravar", False)), validada=r)


# --------------------------------------------------------------------------- panorama
def _imprime_panorama(s, resumo=False):
    print("PANORAMA DO PROJETO" + (" — resumo" if resumo else ""))
    et = s["etapa"]
    print(f"  etapa inferida: {et['id']} — {et['nome']}"
          f"{' (não representada neste repositório)' if et.get('nao_representada') else ''}")
    ev = "; ".join(f"{x['artefato']} ({x['caminho']})" for x in et["evidencia"]
                   if x.get("presente"))
    print(f"    evidência: {ev or '—'}")
    if et.get("conflito"):
        print("    evidência conflitante: " + "; ".join(
            f"{x['etapa']} {x['artefato']}" for x in et["conflito"]))
    if s.get("erro_protocolo"):
        print(f"  protocolo não lido: {s['erro_protocolo']}")
    print("\nARTEFATOS:")
    if resumo:
        _imprime_artefatos_resumidos(s["artefatos"])
    else:
        for x in s["artefatos"]:
            print(f"  [{x['estado']:<10}] {x['chave']:<32} {x['caminho']}")
            if x["estado"] != "presente":
                print(f"      {x['consequencia']}")
    print("\nEXECUÇÕES:")
    if not s["execucoes"].get("itens"):
        print(f"  {s['execucoes'].get('estado')}: {s['execucoes'].get('caminho', '—')}")
    for x in s["execucoes"].get("itens", []):
        print(f"  {x['base']}/{x['id']} {x['expressao']} {x['data_hora']}: "
              f"retorno {x['retorno']}, cache {x['cache']}")
    _imprime_nao_verificadas(s)
    print("\nMÉTRICAS:")
    for m in s["metricas"]:
        print(f"  {m['id']:<24} {m['estado']:<10} valor {_num(m.get('valor'))}"
              f" limiar {m.get('limiar')}  {m.get('detalhe', '')[:90]}")
    print("\nCONFERÊNCIAS TRANSVERSAIS:")
    for c in s.get("checagens", []):
        print(f"  {c['id']:<32} {c['estado']}")
        for p in (c.get("problemas") or [])[:3]:
            print(f"      {str(p)[:150]}")
    if not s.get("checagens"):
        print("  —")
    print("  autoteste: não executado nesta chamada; "
          "`python3 -m rsl projeto validar --autoteste` prova o engine e o adaptador.")
    _imprime_pendencias_e_passo(s)
    print("\nO QUE NÃO MEDE:")
    for x in s["nao_mede"]:
        print(f"  - {x}")
    if s["mapa"].get("configurado"):
        print("\nConsistência pela rubrica: `python3 -m rsl projeto avaliar`.")
    else:
        motivo = s["mapa"].get("motivo") or "rubrica ausente"
        print(f"\nConsistência pela rubrica: {motivo}.")


def _imprime_pendencias_e_passo(s):
    origem_art = (s["pendencias_artefatos"].get("origem")
                  or "projeto mostrar --pendencias")
    print(f"\nPENDÊNCIAS DOS ARTEFATOS (origem: {origem_art}):")
    for x in s["pendencias_artefatos"].get("itens", []):
        print(f"  - {x}")
    if not s["pendencias_artefatos"].get("itens"):
        detalhe = s["pendencias_artefatos"].get("detalhe")
        print(f"  {detalhe}" if detalhe else "  Nenhuma pendência encontrada")
    pp = s["proximo_passo"]
    print("\nPRÓXIMO PASSO (proposta, não decisão):")
    if pp.get("sugestao"):
        print(f"  {pp['sugestao']} — {pp['texto']}")
    else:
        print(f"  {pp['texto']}")
        print(f"  alternativas: {', '.join(pp.get('alternativas', [])) or '—'}")
    if pp.get("conferencias_reprovadas"):
        print(f"  conferências reprovadas: {', '.join(pp['conferencias_reprovadas'])}")


def regeneravel(artefato):
    """O artefato é saída regenerável (`[saidas]`): ausente, refaz-se pelo comando."""
    return artefato.get("secao") == "saidas"


def _exige_acao(artefato):
    """Artefato ausente ou ilegível que não é saída regenerável."""
    return artefato["estado"] != "presente" and not regeneravel(artefato)


def _imprime_artefatos_resumidos(artefatos):
    """Uma linha por chave, com a contagem por estado; o ausente que não é saída regenerável
    sai um por um, com a consequência."""
    grupos = {}
    for x in artefatos:
        grupos.setdefault(x["chave"], {}).setdefault(x["estado"], 0)
        grupos[x["chave"]][x["estado"]] += 1
    for chave, estados in grupos.items():
        print(f"  {chave:<32} " + ", ".join(f"{n} {e}" for e, n in estados.items()))
        for x in artefatos:
            if x["chave"] == chave and _exige_acao(x):
                print(f"      [{x['estado']}] {x['caminho']} — {x['consequencia']}")


def _imprime_nao_verificadas(s):
    """As cópias usadas sem conferência no modo cache, com a data da última verificação e o
    comando que as renova; só o marcador é lido, sem acessar o Zotero."""
    itens = s.get("nao_verificadas") or []
    print("\nCÓPIAS NÃO VERIFICADAS (última leitura sem resposta do Zotero):")
    for x in itens:
        print(f"  {x['rotulo']}: {x['caminho']}; última verificação em "
              f"{x['verificada_em'] or 'desconhecida'}; renova com {x['comando']}")
    if not itens:
        print("  —")


def _imprime_falhas(s):
    """Só o que exige ação. Nomeada para que o autoteste a confira contra a visão geral."""
    print("PANORAMA DO PROJETO — o que exige ação")
    print(f"  etapa inferida: {s['etapa']['id']} — {s['etapa']['nome']}")
    if s.get("erro_protocolo"):
        print(f"  protocolo não lido: {s['erro_protocolo']}")
    _imprime_nao_verificadas(s)
    ausentes = [x for x in s["artefatos"] if _exige_acao(x)]
    print("\nARTEFATOS AUSENTES QUE NÃO SÃO SAÍDA REGENERÁVEL:")
    for x in ausentes:
        print(f"  [{x['estado']}] {x['chave']:<32} {x['caminho']} — {x['consequencia']}")
    if not ausentes:
        print("  —")
    defasadas = [m for m in s["metricas"] if m.get("estado") == "defasado"]
    print("\nMÉTRICAS DEFASADAS:")
    for m in defasadas:
        print(f"  {m['id']:<24} valor {_num(m.get('valor'))} limiar {m.get('limiar')}  "
              f"{m.get('detalhe', '')}")
        acao = R.acao_da_medida(m["id"], m)
        if acao:
            print(f"      ação: {acao}")
    if not defasadas:
        print("  —")
    reprovadas = [c for c in s.get("checagens", []) if c["estado"] == "reprovado"]
    print("\nCONFERÊNCIAS REPROVADAS:")
    for c in reprovadas:
        print(f"  {c['id']}")
        problemas = c.get("problemas") or []
        for p in problemas:
            print(f"      {str(p)}")
        from .. import achados as AC                              # noqa: PLC0415
        for acao in (c.get("acoes") or AC.acoes_de(problemas)):
            print(f"      ação: {acao}")
    if not reprovadas:
        print("  —")
    _imprime_pendencias_e_passo(s)


def _imprime_mapa(m):
    print("MAPA DO PROJETO")
    if not m.get("configurado"):
        print(f"  grafo não configurado: {m.get('motivo')}")
        print("  mapa mínimo (artefatos conhecidos, sem arestas inventadas):")
        for x in m.get("artefatos", []):
            print(f"  [{x['estado']:<10}] {x['chave']}: {x['caminho']}")
        return
    for x in m["componentes"]:
        print(f"  {x['id']:<6} {x['estado']:<28} {x['nome']}")
    for a in m["arestas"]:
        print(f"  {a['de']} → {a['para']} [{a['tipo']}; {a['acao']}]")


def _imprime_etapas(s):
    print("ETAPAS E EVIDÊNCIA")
    atual = s["etapa"]["id"]
    evidencias = s.get("evidencias_etapas") or s["etapa"]["evidencia"]
    for e in E.ETAPAS:
        marca = "→" if e["id"] == atual else " "
        print(f" {marca} {e['id']:<6} {e['nome']}")
        for x in evidencias:
            if x["etapa"] == e["id"] and x.get("presente"):
                print(f"      evidência: {x['artefato']} ({x['caminho']})")
    if s["etapa"].get("nao_representada"):
        print("  A etapa inferida não é representada por artefato neste repositório; "
              "registrar no IO 2.")


def _imprime_fluxo(s):
    print("FLUXO DA BUSCA E DA TRIAGEM")
    for base, c in (s["execucoes"].get("por_base") or {}).items():
        print(f"  {base}: {c['execucoes']} execução(ões), {c['identificados']} identificados, "
              f"{c['duplicatas']} duplicatas, {c['unicos']} únicos")
    if not s["execucoes"].get("por_base"):
        print("  nenhuma execução registrada")
    contagens = next((m for m in s.get("metricas", [])
                      if m.get("id") == "contagens_busca"), None)
    if contagens and contagens.get("estado") == "defasado":
        print("  atenção: há execução defasada — as contagens são da execução antiga; "
              "reexecutar a busca antes de as ler")
    print("  triagem (seleção): não registrada neste repositório — sem incluídos inventados")
    print("  extração: não registrada neste repositório")


def _resumo_panorama(s, vista="panorama"):
    et = s["etapa"]
    base = f"etapa inferida {et['id']} — {et['nome']}"
    if vista == "mapa":
        m = s["mapa"]
        if m.get("configurado"):
            return f"mapa do projeto: {len(m['componentes'])} componente(s), " \
                   f"{len(m['arestas'])} aresta(s); nada foi gravado"
        return f"mapa do projeto: grafo não configurado ({m.get('motivo')}); nada foi gravado"
    if vista == "etapas":
        return f"etapas e evidência: {base}; nada foi gravado"
    if vista == "fluxo":
        por_base = s["execucoes"].get("por_base") or {}
        return (f"fluxo da busca e da triagem: {len(por_base)} base(s) com execução; "
                f"nada foi gravado")
    pend = s.get("pendencias_artefatos", {}).get("itens") or []
    if vista == "falhas":
        ausentes = sum(1 for x in s["artefatos"] if _exige_acao(x))
        defasadas = sum(1 for m in s["metricas"] if m.get("estado") == "defasado")
        reprovadas = sum(1 for c in s.get("checagens", []) if c["estado"] == "reprovado")
        return (f"o que exige ação em {base}: {ausentes} artefato(s) ausente(s) que não é "
                f"saída regenerável, {defasadas} métrica(s) defasada(s), {reprovadas} "
                f"conferência(s) reprovada(s), {len(pend)} pendência(s); nada foi gravado")
    return (f"panorama do projeto: {base}; {len(s['artefatos'])} artefato(s), "
            f"{len(pend)} pendência(s); nada foi gravado")


def cmd_panorama(ctx, a=None, estado=None):
    s = S.coletar(ctx) if estado is None else estado
    if s.get("codigo") == Saida.REPROVADO:
        registra_acao(*(s.get("acoes") or ()))
    if getattr(a, "json", False):
        registra_resumo(_resumo_panorama(s))
        _json({k: v for k, v in s.items() if k != "acoes"})
        return Saida(s["codigo"])
    if getattr(a, "mapa", False):
        registra_resumo(_resumo_panorama(s, "mapa"))
        _imprime_mapa(s["mapa"])
        return Saida(s["codigo"])
    if getattr(a, "etapas", False):
        registra_resumo(_resumo_panorama(s, "etapas"))
        _imprime_etapas(s)
        return Saida(s["codigo"])
    if getattr(a, "fluxo", False):
        registra_resumo(_resumo_panorama(s, "fluxo"))
        _imprime_fluxo(s)
        return Saida(s["codigo"])
    if getattr(a, "falhas", False):
        registra_resumo(_resumo_panorama(s, "falhas"))
        _imprime_falhas(s)
        return Saida(s["codigo"])
    registra_resumo(_resumo_panorama(s))
    _imprime_panorama(s, resumo=getattr(a, "resumo", False))
    return Saida(s["codigo"])


def cmd_mostrar(ctx, a=None):
    """`projeto mostrar`: sem atributo, o panorama do projeto; com o atributo, a configuração,
    a gramática, as pendências ou o impacto de um componente no grafo."""
    if getattr(a, "configuracao", False):
        from ..relatorio import cmd_mostrar as mostra_configuracao      # noqa: PLC0415
        return mostra_configuracao(ctx, a)
    if getattr(a, "gramatica", False):
        from ..relatorio import cmd_gramatica                          # noqa: PLC0415
        return cmd_gramatica(ctx, a)
    if getattr(a, "pendencias", False):
        from ..dados import cmd_pendencias                             # noqa: PLC0415
        return cmd_pendencias(ctx, a)
    if getattr(a, "dependencias", False):
        if not getattr(a, "componente", None):
            raise Uso("`projeto mostrar --dependencias` exige --componente (id do componente "
                      f"no grafo, ex.: {I_CT.prefixo}n, {I_STR.prefixo}n, ENG)")
        return cmd_impacto(ctx, a)
    return cmd_panorama(ctx, a)


def cmd_validar(ctx, a=None):
    """`projeto validar`: com --configuracao, a correspondência entre o `config.toml` e os
    arquivos; com --dependencias, a semântica da rubrica e o estado das arestas; com
    --autoteste, a prova por defeito injetado; com --tudo, a validação agregada."""
    if getattr(a, "tudo", False):
        from . import agregada                                            # noqa: PLC0415
        return agregada.cmd_validar(ctx, a)
    if getattr(a, "autoteste", False):
        from ..autoteste import cmd_autoteste                          # noqa: PLC0415
        return cmd_autoteste(ctx, a)
    if getattr(a, "dependencias", False):
        return cmd_cascata(ctx, a)
    from .. import achados as AC                                  # noqa: PLC0415
    from ..coerencia import imprime_problemas, problemas_de_configuracao  # noqa: PLC0415
    problemas = problemas_de_configuracao(ctx)
    registra_resumo(
        f"conferido: configuração e arquivos do projeto; {len(problemas)} problema(s); "
        f"nada foi gravado")
    if getattr(a, "json", False):
        AC.registra_acoes(problemas, ctx.config)
        _json({"problemas": [str(p) for p in problemas],
               "codigo": int(problemas.codigo)})
        return problemas.codigo
    if problemas:
        imprime_problemas(problemas, ctx.config)
        return problemas.codigo
    detalhe("Configuração e arquivos na forma esperada.")
    return Saida.OK
