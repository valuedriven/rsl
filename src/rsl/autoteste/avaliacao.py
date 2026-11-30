"""Autoteste da rubrica, do índice, da cascata e do panorama.

Cada regra é chamada com `ligada=False` para provar que o caso falharia sem ela. As mutações
são no dado TOML em memória, gerado da estrutura corrente — não em literais do projeto.
"""

import tomllib

from .. import gramatica as G
from ..avaliacao import comandos as C
from ..avaliacao import etapa as E
from ..avaliacao import estado as S
from ..avaliacao import registro as R
from ..avaliacao import rubrica as RUB
from ..config import Configuracao
from ..contexto import Contexto
from ..erros import DadosInvalidos, ProtocoloInvalido
from ..fonte import valida_esquema
from ..saida import Saida
from .textos import troca_celula


def _dado(ctx):
    return tomllib.loads(ctx.texto_avaliacao)


def _rubrica(dado):
    return RUB.le_dado(dado)


def _mutado(ctx):
    return _dado(ctx)


def _problema(problemas, *trechos):
    return any(all(t in p for t in trechos) for p in problemas)


def casos(ctx, g):
    """Esquema, validação semântica e prova de que cada regra reprova o defeito."""
    d = ctx.protocolo()
    base = _dado(ctx)

    # Regra de componente: FCT9 não existe no protocolo.
    m = _mutado(ctx)
    m["componentes"][0]["id"] = "FCT9"
    r = _rubrica(m)
    on = RUB.regra_componentes(ctx, d, r, ligada=True)
    off = RUB.regra_componentes(ctx, d, r, ligada=False)
    g.testa("rubrica reprova componente FCT9 e a regra desligada não vê",
            _problema(on, "FCT9", "protocolo") and not off,
            f"on={on[:1]} off={off[:1]}")

    # Regra de verificação do critério: id desconhecido.
    m = _mutado(ctx)
    m["secoes"][0]["criterios"][0]["verificacao"] = "nao_existe"
    r = _rubrica(m)
    on = RUB.regra_criterios(ctx, d, r, ligada=True)
    off = RUB.regra_criterios(ctx, d, r, ligada=False)
    g.testa("rubrica reprova verificação desconhecida no critério",
            _problema(on, "Q01", "nao_existe") and not off,
            f"on={on[:1]} off={off[:1]}")

    # Peso zero de seção.
    m = _mutado(ctx)
    m["secoes"][0]["peso"] = 0
    r = _rubrica(m)
    on = RUB.regra_criterios(ctx, d, r, ligada=True)
    off = RUB.regra_criterios(ctx, d, r, ligada=False)
    g.testa("rubrica reprova seção de peso zero", _problema(on, "questao", "peso") and not off,
            f"on={on[:1]} off={off[:1]}")

    # Faixas fora de ordem.
    m = _mutado(ctx)
    m["faixas"]["bom"], m["faixas"]["parcial"] = m["faixas"]["parcial"], m["faixas"]["bom"]
    r = _rubrica(m)
    on = RUB.regra_faixas(r, ligada=True)
    off = RUB.regra_faixas(r, ligada=False)
    g.testa("rubrica reprova faixas fora de ordem", _problema(on, "fora de ordem") and not off,
            f"on={on[:1]} off={off[:1]}")

    # Ciclo.
    m = _mutado(ctx)
    m["arestas"].append({"de": "PROC", "para": "FCT", "tipo": "manual",
                         "verificacao": "revisao_busca", "acao": "revisar"})
    r = _rubrica(m)
    on = RUB.regra_ciclo(r, ligada=True)
    off = RUB.regra_ciclo(r, ligada=False)
    g.testa("rubrica reprova ciclo e nomeia a cadeia", _problema(on, "ciclo") and not off,
            f"on={on[:1]} off={off[:1]}")

    # Aresta de construção sem verificação que a imponha: ENG -> PROC com uma
    # verificação que não alcança a aresta.
    m = _mutado(ctx)
    alvo = next(a for a in m["arestas"] if a["de"] == "ENG" and a["para"] == "PROC")
    alvo["verificacao"] = "estrutura_str"
    r = _rubrica(m)
    on = RUB.validar(ctx, r, d)
    off = RUB.regra_arestas(ctx, r, ligada=False)
    g.testa("aresta ENG -> PROC sem verificação que a imponha reprova",
            _problema(on, "ENG", "PROC", "não impõe") and not off,
            f"on={on[:1]} off={off[:1]}")

    # Componente de código com módulo ausente.
    m = _mutado(ctx)
    for c in m["componentes"]:
        if c["id"] == "ENG":
            c["modulo"] = "rsl/nao_existe.py"
    r = _rubrica(m)
    on = RUB.regra_componentes(ctx, d, r, ligada=True)
    off = RUB.regra_componentes(ctx, d, r, ligada=False)
    g.testa("componente de código com módulo ausente reprova",
            _problema(on, "ENG", "não existe") and not off, f"on={on[:1]} off={off[:1]}")

    # Tipo inválido: a gramática reprova, não a regra semântica.
    m = _mutado(ctx)
    m["arestas"][0]["tipo"] = "depende"
    try:
        valida_esquema(m, G.AVALIACAO, G.T_RAIZ_AVAL)
        tipo_ok = False
    except ProtocoloInvalido as e:
        tipo_ok = "tipo" in str(e) and "depende" in str(e)
    g.testa("gramática reprova tipo de aresta inválido", tipo_ok)

    # Campo desconhecido e versão ausente: gramática.
    m = _mutado(ctx)
    m["componentes"][0]["foo"] = "x"
    try:
        valida_esquema(m, G.AVALIACAO, G.T_RAIZ_AVAL)
        campo_ok = False
    except ProtocoloInvalido as e:
        campo_ok = "foo" in str(e)
    g.testa("gramática reprova campo desconhecido", campo_ok)

    m = _mutado(ctx)
    del m["versao"]
    try:
        valida_esquema(m, G.AVALIACAO, G.T_RAIZ_AVAL)
        versao_ok = False
    except ProtocoloInvalido as e:
        versao_ok = "versao" in str(e)
    g.testa("gramática reprova versão ausente", versao_ok)

    # Rubrica válida: nenhuma regra reprova.
    r = _rubrica(base)
    g.testa("rubrica corrente é válida", not RUB.validar(ctx, r, d),
            f"{RUB.validar(ctx, r, d)[:1]}")


def indice(ctx, g):
    """Índice, cobertura, sem dado e não aplicável, com estados sintéticos."""
    r = _rubrica(_dado(ctx))
    secao = r.secoes[0]
    pesos = [c.peso for c in secao.criterios]
    # 3/5 do peso atendido, com todos determinados.
    estados = {c.id: RUB.REPROVADO for c in secao.criterios}
    alvo = secao.criterios[0]
    estados[alvo.id] = RUB.ATENDIDO
    # Ajusta para exatamente 3/5 do peso, pelo peso do primeiro critério.
    total = sum(pesos)
    if alvo.peso:
        estados = {c.id: RUB.REPROVADO for c in secao.criterios}
        estados[alvo.id] = RUB.ATENDIDO
        ind, cob, den, tot = RUB.indice_secao(secao, estados)
        g.testa("índice da seção é peso atendido / peso determinado",
                abs(ind - alvo.peso / total) < 1e-9 and abs(cob - 1.0) < 1e-9,
                f"{ind} {cob}")

    estados = {c.id: RUB.SEM_DADO for c in secao.criterios}
    ind, cob, den, tot = RUB.indice_secao(secao, estados)
    g.testa("seção toda sem dado é não avaliada", ind is None and den == 0 and cob == 0,
            f"{ind} {den} {cob}")

    estados = {c.id: RUB.MANUAL for c in secao.criterios}
    ind, cob, den, tot = RUB.indice_secao(secao, estados)
    g.testa("critério manual não entra no índice", ind is None and den == 0,
            f"{ind} {den}")

    estados = {c.id: RUB.NAO_APLICAVEL for c in secao.criterios}
    ind, _, den, _ = RUB.indice_secao(secao, estados)
    g.testa("critério não aplicável não entra no índice", ind is None and den == 0,
            f"{ind} {den}")

    # Métrica medida sem limiar não determina.
    estados = {c.id: RUB.MEDIDO for c in secao.criterios}
    ind, _, den, _ = RUB.indice_secao(secao, estados)
    g.testa("métrica sem limiar não determina o índice", ind is None and den == 0,
            f"{ind} {den}")

    # Global ponderado.
    todas = [x for s in r.secoes for x in s.criterios]
    estados = {c.id: RUB.ATENDIDO for c in todas}
    ind, cob, aval = RUB.indice_global(r, estados)
    g.testa("índice global com todas as seções atendidas é 1 e cobertura 1",
            abs(ind - 1.0) < 1e-9 and abs(cob - 1.0) < 1e-9, f"{ind} {cob}")

    # Não aplicável por etapa: basta a ordem das etapas.
    g.testa("etapa M4/E2 é posterior a M3/E2",
            (E.ordem("M4/E2") or 0) > (E.ordem("M3/E2") or 0))

    # Achados A01…: o reprovado vira achado com componente, evidência e dependentes.
    criterio = next(c for c in todas if c.componente in ("STR", "PROC", "CT"))
    estados = {c.id: RUB.ATENDIDO for c in todas}
    estados[criterio.id] = RUB.REPROVADO
    achados = C._achados(r, estados, {criterio.id: "evidência injetada"})
    g.testa("critério reprovado vira achado A01 com componente, evidência e dependentes",
            len(achados) == 1 and achados[0]["id"] == "A01"
            and achados[0]["componente"] == criterio.componente
            and achados[0]["evidencia"] == "evidência injetada"
            and achados[0]["prioridade"] == "proposta", f"{achados[:1]}")


def cascata(ctx, g):
    """Ordem topológica, fecho, prova da aresta e defasagem injetada."""
    r = _rubrica(_dado(ctx))
    ordem = RUB.ordem_topologica(r)
    g.testa("ordem topológica cobre todos os componentes e põe a fonte antes do dependente",
            len(ordem) == len(r.componentes)
            and ordem.index("FCT3") < ordem.index("CT3") < ordem.index("STR3")
            < ordem.index("ENG") < ordem.index("ADP") < ordem.index("PROC"),
            f"{ordem}")

    fecho = RUB.fecho(r, "CT3") or []
    nomes = [x for x, _ in fecho]
    g.testa("fecho de CT3 inclui STR3, ENG, ADP e PROC",
            all(x in nomes for x in ("CT3", "STR3", "ENG", "ADP", "PROC")), f"{nomes}")
    g.testa("componente desconhecido não tem fecho", RUB.fecho(r, "FCT9") is None)

    manual = next(a for a in r.arestas if a.tipo == "manual")
    estado, evid = C.estado_aresta(ctx, r, manual, ctx.protocolo())
    g.testa("aresta manual é declarada não detectável", estado == "não detectável", evid)

    codigo = next(a for a in r.arestas if a.verificacao == "engine_autoteste")
    estado, evid = C.estado_aresta(ctx, r, codigo, ctx.protocolo())
    g.testa("aresta de código é prova no autoteste, não executada",
            estado == "prova no autoteste, não executada", evid)

    # STR3 defasada: `documentos conferir` reprova a aresta de construção.
    from ..coerencia import conferir                                # noqa: PLC0415
    d = ctx.protocolo()
    idx = d["locais"]["string"]["FCT3"]
    mutante = troca_celula(ctx.texto, idx, 2, '("termo inventado sem origem")')
    problemas = R.CHECKS["estrutura_str"].executa(ctx.com_texto(mutante))
    conferido = conferir(ctx.com_texto(mutante))
    g.testa("STR3 defasada reprova a aresta de construção em documentos conferir",
            bool(problemas) and bool(conferido),
            f"{problemas[:1]} / {[str(x) for x in conferido[:1]]}")


def panorama(ctx, g):
    """Panorama: estado mínimo, sem escrita, sem rede, sem subprocesso e JSON."""
    import builtins
    import json
    import pathlib
    import subprocess
    import urllib.request

    # Snapshot do backlog e de todos os arquivos de data/ antes da coleta.
    dados = pathlib.Path(ctx.config.caminho("dados.pasta"))
    antes = {p: p.read_bytes() for p in dados.rglob("*") if p.is_file()}

    chamadas = {"rede": 0, "subprocesso": 0}
    antes_url = urllib.request.urlopen
    antes_run = subprocess.run
    antes_popen = subprocess.Popen

    def bloqueia(*a, **k):
        chamadas["rede"] += 1
        raise AssertionError("o panorama chamou rede")

    def bloqueia_sub(*a, **k):
        chamadas["subprocesso"] += 1
        raise AssertionError("o panorama chamou subprocesso")

    urllib.request.urlopen = bloqueia
    subprocess.run = bloqueia_sub
    subprocess.Popen = bloqueia_sub
    try:
        s = S.coletar(ctx)
    finally:
        urllib.request.urlopen = antes_url
        subprocess.run = antes_run
        subprocess.Popen = antes_popen

    depois = {p: p.read_bytes() for p in dados.rglob("*") if p.is_file()}
    g.testa("panorama não grava em data/", antes == depois,
            f"{sorted(set(depois) - set(antes))}")
    g.testa("panorama não chama rede nem subprocesso",
            not chamadas["rede"] and not chamadas["subprocesso"], f"{chamadas}")
    g.testa("panorama tem etapa, artefatos, execuções, métricas e pendências",
            all(k in s for k in ("etapa", "artefatos", "execucoes", "metricas",
                                 "pendencias_artefatos", "pendencias_registradas",
                                 "proximo_passo")), f"{sorted(s)}")
    g.testa("panorama emite JSON legível",
            isinstance(json.dumps(s, ensure_ascii=False, default=str), str))

    # Rubrica ausente: a visão continua e o mapa não inventa arestas.
    s2 = S.coletar(ctx.com_avaliacao(""))
    g.testa("sem rubrica, o panorama continua e o mapa mínimo não inventa arestas",
            s2["mapa"].get("configurado") is False
            and not s2["mapa"].get("arestas")
            and s2["mapa"].get("artefatos"), f"{s2['mapa'].get('motivo')}")

    # Exportação/registro ausente: a visão degrada, sem falhar.
    cfg = ctx.config
    dado = cfg.com("dados.registro", str(dados / "nao_existe.json"))
    cfg2 = Configuracao(dado, cfg.arquivo)
    s3 = S.coletar(ctx.com_config(cfg2))
    g.testa("registro ausente degrada a visão, sem interromper",
            s3["execucoes"]["estado"] == "ausente"
            and any(m["estado"] == "não medido" for m in s3["metricas"]),
            f"{s3['execucoes']['estado']}")

    # Etapa com evidência salta o prerrequisito: indeterminada.
    itens = [{"etapa": "M3/E1", "artefato": "protocolo", "presente": True},
             {"etapa": "M3/E4", "artefato": "extracao", "presente": True}]
    et, evid, conflito = E.infere(itens)
    g.testa("evidência de extração sem seleção sai indeterminada",
            et == "indeterminada" and conflito, f"{et} {conflito}")

    # Cobertura estrutural: toda chave das quatro seções de caminho aparece, e o template
    # de {sigla} é expandido por base.
    from .. import config as _config                               # noqa: PLC0415
    chaves = {f"{secao}.{chave}" for secao in ("documentos", "dados", "analise", "saidas")
              for chave in _config.ESQUEMA[secao]}
    vistas = {x["chave"] for x in s["artefatos"]}
    g.testa("toda chave de caminho aparece no panorama", chaves <= vistas,
            f"faltam {sorted(chaves - vistas)}")
    bases = [b["sigla"] for b in ctx.protocolo()["bases"]]
    procs = [x for x in s["artefatos"] if x["chave"] == "documentos.procedimento"]
    g.testa("template {sigla} expandido por base", len(procs) >= len(bases),
            f"{len(procs)} para {len(bases)} bases")

    # As views são recortes do mesmo estado.
    import contextlib                                              # noqa: PLC0415
    import io                                                      # noqa: PLC0415
    for nome, funcao, arg in (("mapa", C._imprime_mapa, s["mapa"]),
                              ("etapas", C._imprime_etapas, s),
                              ("fluxo", C._imprime_fluxo, s)):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            funcao(arg)
        g.testa(f"view --{nome} imprime o seu recorte", bool(buf.getvalue().strip()))

    # Panorama e avaliar usam a mesma etapa; panorama e cascata, o mesmo grafo e registro.
    dossie = C.dossie(ctx, _rubrica(_dado(ctx)))
    g.testa("panorama e avaliar usam a mesma etapa",
            dossie["etapa"]["id"] == s["etapa"]["id"], f"{dossie['etapa']['id']}")
    pares = {(a["de"], a["para"]) for a in s["mapa"].get("arestas", [])}
    pares_r = {(a.de, a.para) for a in _rubrica(_dado(ctx)).arestas}
    g.testa("panorama e cascata usam o mesmo grafo", pares == pares_r,
            f"{len(pares)} × {len(pares_r)}")
    g.testa("panorama e cascata usam o mesmo registro de verificações",
            all(R.resolve(a.verificacao) is not None
                for a in _rubrica(_dado(ctx)).arestas if a.tipo != "manual"))
