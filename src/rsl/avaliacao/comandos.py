"""Os quatro subcomandos da avaliação: panorama, avaliar, impacto e cascata.

Todos são de leitura: imprimem, não gravam; nenhum chama outro subcomando por subprocesso.
O dossiê agrega as verificações pelo registro; o panorama agrega o estado; a cascata percorre
o mesmo grafo e o mesmo registro.
"""

import json

from ..erros import Reprovado, Uso
from ..saida import Saida, mais_grave
from . import etapa as E
from . import estado as S
from . import registro as R
from . import rubrica as RUB


def _json(dado):
    print(json.dumps(dado, ensure_ascii=False, indent=2, default=str))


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
            direcao=x.get("direcao") or "maior_melhor")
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
                "prova no autoteste, não executada nesta chamada; rode `projeto autoteste`",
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


def _achados(rubrica, estados, detalhes):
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
            saida.append({
                "id": f"A{n:02d}", "secao": secao.id, "criterio": c.id,
                "verificacao": c.verificacao, "comando": R.comando(c.verificacao),
                "componente": c.componente, "evidencia": evidencia,
                "classe": classe,
                "dependentes": [x for x, _ in dependentes if x != c.componente],
                "prioridade": "proposta",
                "status": "medido",
            })
    return saida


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
        "achados": _achados(rubrica, estados, detalhes),
        "nao_medido": sem, "nao_aplicavel": nao_apl, "manual": manual,
        "mede": "consistência verificável e estado; não mede qualidade científica",
        "nao_mede": list(S.NAO_MEDE),
        "prioridade": "proposta; a promoção a PDnn é decisão do pesquisador",
    }


def _imprime_metricas(d):
    usados = {c["verificacao"] for s in d["secoes"] for c in s["criterios"]
              if c["tipo"] == "medida"}
    if d.get("secao_exibida"):
        metricas = [m for m in d["metricas"] if m["id"] in usados]
    else:
        metricas = d["metricas"]
    print("\nMÉTRICAS DE QUALIDADE (valor, limiar, origem e data):")
    if not metricas:
        print("  —")
        return
    for m in metricas:
        print(f"  {m['id']:<26} {m['estado']:<12} valor {_num(m.get('valor'))}; "
              f"limiar {m.get('limiar')}; origem {m.get('origem') or '—'}; "
              f"data {m.get('data') or '—'}")
        if m.get("detalhe"):
            print(f"      {m['detalhe'][:180]}")
        if m.get("faixa") is not None:
            print(f"      faixa de decisão: {m['faixa']}")


def _imprime_dossie(d, detalhado=False, secao=None):
    print("DOSSIÊ DE CONSISTÊNCIA DO PROJETO")
    print(f"  rubrica: versão {d['rubrica']['versao']} ({d['rubrica']['caminho']})")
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
    print("\nTabela por seção:")
    print(f"  {'seção':<26} {'peso':>5} {'índice':>8} {'cobertura':>10}  diagnóstico")
    for s in d["secoes"]:
        if secao and s["id"] != secao:
            continue
        print(f"  {s['id'][:26]:<26} {s['peso']:>5.0f} {_pct(s['indice']):>8} "
              f"{_pct(s['cobertura']):>10}  {s['diagnostico']}")
        if detalhado:
            for c in s["criterios"]:
                print(f"    {c['id']:<5} [{c['estado']:<14}] {c['nome'][:60]}")
                print(f"          componente {c['componente']}; {c['evidencia'][:150]}")
                if c["metrica"]:
                    m = c["metrica"]
                    print(f"          métrica {_num(m.get('valor'))}; limiar "
                          f"{m.get('limiar')}; origem {m.get('origem')}; data {m.get('data')}")
                if c["impacto"]:
                    print(f"          impacto: {', '.join(c['impacto'])}")
    _imprime_metricas(d)
    print("\nACHADOS PROPOSTOS (a prioridade é sugestão; a promoção a PDnn é decisão do "
          "pesquisador):")
    if not d["achados"]:
        print("  nenhum achado reprovado")
    for a in d["achados"]:
        print(f"  {a['id']} [{a['componente']}] {a['evidencia'][:120]}")
        print(f"       verificação: {a['verificacao']} (`{a['comando']}`); "
              f"classe: {a['classe']}; dependentes: "
              f"{', '.join(a['dependentes']) or '—'}")
    print("\nNÃO MEDIDO (sem dado; não conta como aprovado):")
    for x in d["nao_medido"]:
        print(f"  - {x['secao']}/{x['criterio']} {x['componente']}: {x['evidencia'][:120]}")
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


def cmd_avaliar(ctx, a=None):
    caminho = ctx.config.valor("documentos.avaliacao")
    try:
        rubrica = RUB.carrega(ctx)
    except Exception as e:                                          # noqa: BLE001
        from ..erros import DadosInvalidos, ProtocoloInvalido        # noqa: PLC0415
        if isinstance(e, DadosInvalidos):
            texto = f"{e} — `[documentos] avaliacao` = {caminho!r}"
            if getattr(a, "json", False):
                _json({"erro": str(e), "caminho": caminho, "detalhe": texto,
                       "codigo": int(Saida.DADOS)})
            else:
                print(texto)
            return Saida.DADOS
        raise
    d = ctx.protocolo()
    problemas = RUB.validar(ctx, rubrica, d, ligada=getattr(a, "ligada", True))
    if problemas:
        if getattr(a, "json", False):
            _json({"erro": "rubrica reprovada", "problemas": problemas,
                   "codigo": int(Saida.REPROVADO)})
        else:
            print("RUBRICA REPROVADA:")
            for p in problemas:
                print("  -", p)
        return Saida.REPROVADO
    dados = dossie(ctx, rubrica, ligada=getattr(a, "ligada", True))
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
    codigo = Saida.REPROVADO if dados["achados"] else Saida.OK
    if getattr(a, "json", False):
        dados["codigo"] = int(codigo)
        _json(dados)
        return codigo
    _imprime_dossie(dados, detalhado=getattr(a, "detalhado", False),
                    secao=getattr(a, "secao", None))
    return codigo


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
            if getattr(a, "json", False):
                _json({"erro": str(e), "codigo": int(Saida.DADOS)})
            else:
                print(e)
            return Saida.DADOS
        raise
    problemas = RUB.validar(ctx, rubrica)
    if problemas:
        if getattr(a, "json", False):
            _json({"erro": "rubrica reprovada", "problemas": problemas,
                   "codigo": int(Saida.REPROVADO)})
        else:
            print("RUBRICA REPROVADA:")
            for p in problemas:
                print("  -", p)
        return Saida.REPROVADO
    cadeia = impacto(ctx, rubrica, a.componente)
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
def estado_aresta(ctx, rubrica, a, d):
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
    # construção
    v = R.resolve(a.verificacao, "check")
    if v is None:
        return "reprovado", f"verificação {a.verificacao!r} não registrada"
    if v.prova_autoteste or v.executa is None:
        return "prova no autoteste, não executada", f"verificação `{a.verificacao}`"
    try:
        problemas = v.executa(ctx)
    except (R.SemDado, Exception) as e:                              # noqa: BLE001
        if isinstance(e, (KeyboardInterrupt, SystemExit)):
            raise
        return "sem dado", str(e)
    if problemas:
        return "defasado", "; ".join(str(x) for x in problemas[:3])
    return "ok", f"verificação `{a.verificacao}` passou"


def cmd_cascata(ctx, a=None):
    try:
        rubrica = RUB.carrega(ctx)
    except Exception as e:                                          # noqa: BLE001
        from ..erros import DadosInvalidos                          # noqa: PLC0415
        if isinstance(e, DadosInvalidos):
            if getattr(a, "json", False):
                _json({"erro": str(e), "codigo": int(Saida.DADOS)})
            else:
                print(e)
            return Saida.DADOS
        raise
    d = ctx.protocolo()
    problemas = RUB.validar(ctx, rubrica, d)
    if problemas:
        if getattr(a, "json", False):
            _json({"erro": "rubrica reprovada", "problemas": problemas,
                   "codigo": int(Saida.REPROVADO)})
        else:
            print("RUBRICA REPROVADA:")
            for p in problemas:
                print("  -", p)
        return Saida.REPROVADO
    itens = []
    for a_ in rubrica.arestas:
        estado, evid = estado_aresta(ctx, rubrica, a_, d)
        itens.append({"de": a_.de, "para": a_.para, "tipo": a_.tipo,
                      "verificacao": a_.verificacao, "acao": a_.acao,
                      "estado": estado, "evidencia": evid})
    codigo = Saida.OK
    if any(x["estado"] in ("defasado", "reprovado") for x in itens):
        codigo = Saida.REPROVADO
    if getattr(a, "json", False):
        _json({"versao": rubrica.versao, "arestas": itens, "codigo": int(codigo)})
        return codigo
    print(f"CASCATA DAS ARESTAS — rubrica versão {rubrica.versao}")
    for x in itens:
        print(f"  {x['de']} → {x['para']} [{x['tipo']}; {x['verificacao']}; "
              f"ação {x['acao']}]")
        print(f"      {x['estado']}: {x['evidencia'][:160]}")
    print("\nCOMPONENTES DE CÓDIGO:")
    for ident, c in rubrica.componentes.items():
        if c.get("fonte") == "codigo":
            print(f"  {ident}: prova no autoteste, não executada nesta chamada")
    return codigo


# --------------------------------------------------------------------------- panorama
def _imprime_panorama(s):
    print("PANORAMA DO PROJETO")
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
          "`python3 -m rsl projeto autoteste` prova o engine e o adaptador.")
    origem_art = (s["pendencias_artefatos"].get("origem")
                  or "projeto pendencias")
    print(f"\nPENDÊNCIAS DOS ARTEFATOS (origem: {origem_art}):")
    for x in s["pendencias_artefatos"].get("itens", []):
        print(f"  - {x}")
    if not s["pendencias_artefatos"].get("itens"):
        print(f"  {s['pendencias_artefatos'].get('estado')}")
    origem_reg = (s["pendencias_registradas"].get("origem")
                  or s["pendencias_registradas"].get("arquivo")
                  or "data/pendencias.json")
    print(f"\nPENDÊNCIAS REGISTRADAS (origem: {origem_reg}):")
    for x in s["pendencias_registradas"].get("itens", []):
        print(f"  - {x['id']} [{x['categoria']}] {str(x['descricao'])[:130]}")
    if not s["pendencias_registradas"].get("itens"):
        print(f"  {s['pendencias_registradas'].get('estado')}")
    pp = s["proximo_passo"]
    print("\nPRÓXIMO PASSO (proposta, não decisão):")
    if pp.get("sugestao"):
        print(f"  {pp['sugestao']} — {pp['texto']}")
    else:
        print(f"  {pp['texto']}")
        print(f"  alternativas: {', '.join(pp.get('alternativas', [])) or '—'}")
    if pp.get("conferencias_reprovadas"):
        print(f"  conferências reprovadas: {', '.join(pp['conferencias_reprovadas'])}")
    print("\nO QUE NÃO MEDE:")
    for x in s["nao_mede"]:
        print(f"  - {x}")
    if s["mapa"].get("configurado"):
        print("\nConsistência pela rubrica: `python3 -m rsl projeto avaliar`.")
    else:
        motivo = s["mapa"].get("motivo") or "rubrica ausente"
        print(f"\nConsistência pela rubrica: {motivo}.")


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


def cmd_panorama(ctx, a=None):
    s = S.coletar(ctx)
    if getattr(a, "json", False):
        _json(s)
        return Saida(s["codigo"])
    if getattr(a, "mapa", False):
        _imprime_mapa(s["mapa"])
        return Saida(s["codigo"])
    if getattr(a, "etapas", False):
        _imprime_etapas(s)
        return Saida(s["codigo"])
    if getattr(a, "fluxo", False):
        _imprime_fluxo(s)
        return Saida(s["codigo"])
    _imprime_panorama(s)
    return Saida(s["codigo"])
