"""Autoteste da rubrica, do índice, da cascata e do panorama.

Cada regra é chamada com `ligada=False` para provar que o caso falharia sem ela. As mutações
são no dado TOML em memória, gerado da estrutura corrente — não em literais do projeto.
"""

import tomllib

from ..dominio.esquema import AVALIACAO, valida_esquema
from .. import adaptadores as A
from ..avaliacao import esquema as AE
from ..avaliacao import comandos as C
from ..avaliacao import etapa as E
from ..avaliacao import estado as S
from ..avaliacao import registro as R
from ..busca.registro import texto_do_registro
from ..avaliacao import rubrica as RUB
from ..config import Configuracao
from ..contexto import Contexto
from ..erros import DadosInvalidos, ProtocoloInvalido
from ..saida import ACAO_NAO_DECLARADA, Saida, bloco_acoes, em_acoes
from ..dominio.controle_terminologico import I_CT
from ..dominio.expressoes import I_EB, I_STR
from ..dominio.questoes import I_FCT
from . import ident
from . import dado_protocolo as DP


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

    # Regra de componente: faceta que não existe no protocolo.
    m = _mutado(ctx)
    m["componentes"][0]["id"] = ident(I_FCT, 9)
    r = _rubrica(m)
    on = RUB.regra_componentes(ctx, d, r, ligada=True)
    off = RUB.regra_componentes(ctx, d, r, ligada=False)
    g.testa(f"rubrica reprova componente {ident(I_FCT, 9)} e a regra desligada não vê",
            _problema(on, ident(I_FCT, 9), "protocolo") and not off,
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

    # Aresta de composição falsa: a string não participa da expressão de composição 1 AND 2
    # AND 3, então `coerencia_expressoes` não a impõe, ainda que a família STR -> EB seja a mesma.
    m = _mutado(ctx)
    m["arestas"].append({"de": ident(I_STR, 4), "para": ident(I_EB, 2), "tipo": "construcao",
                         "verificacao": "coerencia_expressoes", "acao": "regenerar"})
    r = _rubrica(m)
    on = RUB.regra_arestas(ctx, r, d, ligada=True)
    off = RUB.regra_arestas(ctx, r, d, ligada=False)
    g.testa(f"aresta {ident(I_STR, 4)} -> {ident(I_EB, 2)} fora da composição reprova",
            _problema(on, ident(I_STR, 4), ident(I_EB, 2), "não impõe") and not off,
            f"on={on[:1]} off={off[:1]}")

    # A mesma família, mas uma STR que participa da expressão de composição 1 AND 2 AND 4, continua válida.
    m = _mutado(ctx)
    alvo = next(a for a in m["arestas"] if a["de"] == ident(I_STR, 4)
                and a["para"] == ident(I_EB, 3))
    alvo["verificacao"] = "coerencia_expressoes"
    r = _rubrica(m)
    on = RUB.regra_arestas(ctx, r, d, ligada=True)
    g.testa(f"aresta {ident(I_STR, 4)} -> {ident(I_EB, 3)} dentro da composição não reprova", not on,
            f"on={on[:1]}")

    # Aresta manual com verificação automática: não é skill nem verificação manual.
    m = _mutado(ctx)
    alvo = next(a for a in m["arestas"] if a["tipo"] == "manual")
    alvo["verificacao"] = "dados_coerentes"
    r = _rubrica(m)
    on = RUB.regra_arestas(ctx, r, ligada=True)
    off = RUB.regra_arestas(ctx, r, ligada=False)
    g.testa("aresta manual com verificação automática reprova",
            _problema(on, "manual", "dados_coerentes") and not off,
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

    # Componente repetido: a lista bruta tem de reprovar, mesmo com o dicionário deduplicado.
    m = _mutado(ctx)
    m["componentes"].append(dict(m["componentes"][0]))
    r = _rubrica(m)
    on = RUB.regra_componentes(ctx, d, r, ligada=True)
    off = RUB.regra_componentes(ctx, d, r, ligada=False)
    g.testa("rubrica reprova componente repetido",
            _problema(on, m["componentes"][0]["id"], "repetido") and not off,
            f"on={on[:1]} off={off[:1]}")

    # Componente de artefato: a `chave` é de caminho do config.toml e o arquivo existe.
    def componente_proc(**campos):
        m = _mutado(ctx)
        for c in m["componentes"]:
            if c["id"] == "PROC":
                c.pop("chave", None)
                c.update(campos)
        r = _rubrica(m)
        return (RUB.regra_componentes(ctx, d, r, ligada=True),
                RUB.regra_componentes(ctx, d, r, ligada=False))
    on, off = componente_proc(chave="gestao.plano.escopo_inexistente")
    g.testa("componente de artefato com `chave` que não é de caminho do config.toml reprova",
            _problema(on, "PROC", "não é chave de caminho") and not off,
            f"on={on[:1]} off={off[:1]}")
    on, off = componente_proc()
    g.testa("componente de artefato sem `chave` reprova",
            _problema(on, "PROC", "sem `chave`") and not off, f"on={on[:1]} off={off[:1]}")
    # Campo fora do esquema no componente: reprova pela regra geral de campo desconhecido.
    m = _mutado(ctx)
    for c in m["componentes"]:
        if c["id"] == "PROC":
            c["campo_alheio"] = "x"
    try:
        valida_esquema(m, AVALIACAO, AE.T_RAIZ_AVAL)
        recusa = ""
    except ProtocoloInvalido as e:
        recusa = str(e)
    g.testa("componente com campo fora do esquema reprova como campo desconhecido, nomeando "
            "o campo", "campo desconhecido" in recusa and "campo_alheio" in recusa, recusa[:160])
    cfg0 = ctx.config
    dado_a = cfg0.com("protocolo.termos", "execucao/nao_existe_autoteste.toml")
    ctx_a = ctx.com_config(Configuracao(dado_a, cfg0.arquivo))
    m = _mutado(ctx)
    for c in m["componentes"]:
        if c["id"] == "PROC":
            c["chave"] = "protocolo.termos"
    r = _rubrica(m)
    on = RUB.regra_componentes(ctx_a, d, r, ligada=True)
    off = RUB.regra_componentes(ctx_a, d, r, ligada=False)
    g.testa("componente de artefato com o arquivo da chave inexistente reprova",
            _problema(on, "PROC", "não existe") and not off, f"on={on[:1]} off={off[:1]}")

    # Aresta manual com skill inexistente: nem verificação registrada, nem diretório de skill.
    m = _mutado(ctx)
    alvo = next(a for a in m["arestas"] if a["tipo"] == "manual")
    alvo["verificacao"] = "skill_inexistente"
    r = _rubrica(m)
    on = RUB.regra_arestas(ctx, r, ligada=True)
    off = RUB.regra_arestas(ctx, r, ligada=False)
    g.testa("aresta manual com skill inexistente reprova",
            _problema(on, "skill_inexistente", "não existe") and not off,
            f"on={on[:1]} off={off[:1]}")

    # Tipo inválido: a gramática reprova, não a regra semântica.
    m = _mutado(ctx)
    m["arestas"][0]["tipo"] = "depende"
    try:
        valida_esquema(m, AVALIACAO, AE.T_RAIZ_AVAL)
        tipo_ok = False
    except ProtocoloInvalido as e:
        tipo_ok = "tipo" in str(e) and "depende" in str(e)
    g.testa("gramática reprova tipo de aresta inválido", tipo_ok)

    # Campo desconhecido e versão ausente: gramática.
    m = _mutado(ctx)
    m["componentes"][0]["foo"] = "x"
    try:
        valida_esquema(m, AVALIACAO, AE.T_RAIZ_AVAL)
        campo_ok = False
    except ProtocoloInvalido as e:
        campo_ok = "foo" in str(e)
    g.testa("gramática reprova campo desconhecido", campo_ok)

    m = _mutado(ctx)
    del m["versao"]
    try:
        valida_esquema(m, AVALIACAO, AE.T_RAIZ_AVAL)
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

    # Cobertura parcial: metade do peso determinada, índice calculado só sobre ela.
    secao_meia = next(s for s in r.secoes if s.id == "controle-terminologico")
    primeiro = secao_meia.criterios[0]
    estados = {c.id: RUB.SEM_DADO for c in secao_meia.criterios}
    estados[primeiro.id] = RUB.ATENDIDO
    ind, cob, den, tot = RUB.indice_secao(secao_meia, estados)
    g.testa("cobertura parcial acompanha o índice",
            abs(ind - 1.0) < 1e-9 and abs(cob - primeiro.peso / tot) < 1e-9,
            f"{ind} {cob} {den} {tot}")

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

    # Nenhuma seção avaliada: índice global não existe e nenhuma seção entra.
    estados = {c.id: RUB.SEM_DADO for c in todas}
    ind, cob, aval = RUB.indice_global(r, estados)
    g.testa("sem seção avaliada, o índice global é nulo",
            ind is None and cob == 0 and aval == [], f"{ind} {cob} {aval}")

    # Sensibilidade parcial não é medida: o critério sai sem dado, não aprovado.
    estado, evid, _ = C._estado_da_medida(
        R.Medida(0, None, estado="parcial", detalhe="amostra parcial"))
    g.testa("sensibilidade parcial sai sem dado",
            estado == RUB.SEM_DADO and "parcial" in evid, f"{estado} {evid}")

    # Não aplicável por etapa: basta a ordem das etapas.
    g.testa("etapa M4/E2 é posterior a M3/E2",
            (E.ordem("M4/E2") or 0) > (E.ordem("M3/E2") or 0))

    # Achados A01…: o reprovado vira achado com componente, evidência e dependentes.
    criterio = next(c for c in todas if c.componente in ("STR", "PROC", "QT"))
    estados = {c.id: RUB.ATENDIDO for c in todas}
    estados[criterio.id] = RUB.REPROVADO
    achados = C._achados(r, estados, {criterio.id: "evidência injetada"})
    g.testa("critério reprovado vira achado A01 com componente, evidência e dependentes",
            len(achados) == 1 and achados[0]["id"] == "A01"
            and achados[0]["componente"] == criterio.componente
            and achados[0]["evidencia"] == "evidência injetada"
            and achados[0]["verificacao"] == criterio.verificacao
            and achados[0]["comando"]
            and achados[0]["prioridade"] == "proposta", f"{achados[:1]}")

    # Status epistêmico: achado automático é medido; pergunta manual é manual.
    manual = next(c for c in todas if c.tipo == "manual")
    estados = {c.id: RUB.ATENDIDO for c in todas}
    estados[manual.id] = RUB.MANUAL
    sem, nao_apl, manuais = C._nao_medidos(r, estados, {})
    g.testa("pergunta manual marcada como manual",
            bool(manuais) and manuais[0]["status"] == "manual", f"{manuais[:1]}")
    automatico = next(c for c in todas if c.tipo != "manual")
    estados = {c.id: RUB.ATENDIDO for c in todas}
    estados[automatico.id] = RUB.REPROVADO
    achados = C._achados(r, estados, {automatico.id: "evidência"})
    g.testa("achado automático marcado como medido",
            bool(achados) and achados[0]["status"] == "medido", f"{achados[:1]}")

    # M3/E2 com recuperação das sementes medida e pendência aberta não manda seguir direto.
    p = S.proximo_passo("M3/E2", [], None, {"itens": ["pendência de artefato (autoteste)"]},
                        [{"id": "recuperacao_sementes", "estado": "medido", "valor": 1.0,
                          "limiar": 0.8}])
    g.testa("M3/E2 com pendência aberta propõe revisar as pendências",
            p["sugestao"] == "revisar as pendências dos artefatos" and "(1)" in p["texto"],
            f"{p}")


def cascata(ctx, g):
    """Ordem topológica, fecho, prova da aresta e defasagem injetada."""
    r = _rubrica(_dado(ctx))
    ordem = RUB.ordem_topologica(r)
    g.testa("ordem topológica cobre todos os componentes e põe a fonte antes do dependente",
            len(ordem) == len(r.componentes)
            and ordem.index(ident(I_FCT, 3)) < ordem.index(ident(I_CT, 3))
            < ordem.index(ident(I_STR, 3))
            < ordem.index("ENG") < ordem.index("ADP") < ordem.index("PROC"),
            f"{ordem}")

    fecho = RUB.fecho(r, ident(I_CT, 3)) or []
    nomes = [x for x, _ in fecho]
    g.testa(f"fecho de {ident(I_CT, 3)} inclui {ident(I_STR, 3)}, ENG, ADP e PROC",
            all(x in nomes for x in (ident(I_CT, 3), ident(I_STR, 3), "ENG", "ADP", "PROC")),
            f"{nomes}")
    g.testa("componente desconhecido não tem fecho", RUB.fecho(r, ident(I_FCT, 9)) is None)

    manual = next(a for a in r.arestas if a.tipo == "manual")
    estado, evid = C.estado_aresta(ctx, r, manual, ctx.protocolo())
    g.testa("aresta manual é declarada não detectável", estado == "não detectável", evid)
    g.testa("aresta manual nomeia a skill que a revisa",
            "avaliar-busca" in evid, evid)

    codigo = next(a for a in r.arestas if a.verificacao == "engine_autoteste")
    estado, evid = C.estado_aresta(ctx, r, codigo, ctx.protocolo())
    g.testa("aresta de código é prova no autoteste, não executada",
            estado == "prova no autoteste, não executada", evid)

    # Aresta de conferência sem medição: `sem dado`, nunca `ok`.
    conferencia = next(a for a in r.arestas if a.tipo == "conferencia")
    antes = R.resolve

    def sem_execucao(_ctx):
        raise R.SemDado("sem execução")

    sem_medida = R.Verificacao("recuperacao_sementes", "medida", "teste",
                               executa=sem_execucao)
    R.resolve = lambda ident, tipo=None: (sem_medida if ident == "recuperacao_sementes"
                                          else antes(ident, tipo))
    try:
        estado, evid = C.estado_aresta(ctx, r, conferencia, ctx.protocolo())
    finally:
        R.resolve = antes
    g.testa("aresta de conferência sem medição sai sem dado",
            estado == "sem dado" and "sem execução" in evid, f"{estado} {evid}")

    pares = {(x["de"], x["componente"]) for x in C.impacto(ctx, r, "ENG")}
    g.testa("impacto lista todas as arestas do fecho, inclusive ADP -> PROC",
            {("ENG", "ADP"), ("ENG", "PROC"), ("ADP", "PROC"),
             ("PROC", "EXEC"), ("EXEC", "MET")} <= pares, f"{pares}")

    # A string defasada: `documentos validar` reprova a aresta de construção.
    from ..coerencia import conferir                                # noqa: PLC0415
    d = ctx.protocolo()
    mutante = DP.troca_string(DP.textos(ctx), ident(I_FCT, 3),
                              lambda _: '("termo inventado sem origem")')
    problemas = R.CHECKS["estrutura_str"].executa(DP.com_dados(ctx, mutante))
    conferido = conferir(DP.com_dados(ctx, mutante))
    g.testa(f"{ident(I_STR, 3)} defasada reprova a aresta de construção em documentos validar",
            bool(problemas) and bool(conferido),
            f"{problemas[:1]} / {[str(x) for x in conferido[:1]]}")

    # Sem defasagem injetada, todas as arestas de construção passam e a cascata termina OK.
    import contextlib
    import io
    import json
    from types import SimpleNamespace
    antes_defasadas = R._defasadas
    antes_recuperacao = R.MEDIDAS["recuperacao_sementes"]
    R._defasadas = lambda *_: []
    R.MEDIDAS["recuperacao_sementes"] = R.Verificacao(
        "recuperacao_sementes", "medida", "teste",
        executa=lambda _ctx: R.Medida(1.0, 0.8, origem="teste", data=""))
    try:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            codigo_cascata = C.cmd_cascata(ctx, SimpleNamespace(json=True))
    finally:
        R._defasadas = antes_defasadas
        R.MEDIDAS["recuperacao_sementes"] = antes_recuperacao
    saida = json.loads(buf.getvalue())
    g.testa("cascata sem defasagem termina com OK",
            codigo_cascata == Saida.OK and saida["codigo"] == int(Saida.OK)
            and not any(a["estado"] == "defasado" for a in saida["arestas"]),
            f"codigo={codigo_cascata} estados={[a['estado'] for a in saida['arestas']]}")


def acoes_corretivas(ctx, g):
    """Ações corretivas nos achados, nas métricas, no dossiê em texto/JSON/retrato, no
    recorte por seção, na cascata e na rubrica reprovada."""
    import contextlib
    import copy
    import io
    import json
    from types import SimpleNamespace

    from .. import achados as AC
    from ..arquivos import documento

    r = _rubrica(_dado(ctx))

    # Métrica defasada: ação nomeia as execuções, importa e remede, e declara a parte do
    # pesquisador. Métrica vigente fora do limiar: diagnostica, sem reexecutar a busca.
    m_def = R.Medida(0.5, 0.8, estado="defasado",
                     defasagens=(("wos", ident(I_EB, 4), "texto antigo"),
                                 ("scopus", ident(I_EB, 4), "texto antigo")))
    acao_def = R.acao_da_medida("recuperacao_sementes", m_def)
    g.testa("ação da recuperação defasada nomeia as execuções, manda importar e remedir, e "
            "diz que a execução nas bases é do pesquisador",
            all(t in acao_def for t in (
                f"wos {ident(I_EB, 4)}", f"scopus {ident(I_EB, 4)}", "buscas importar",
                "indicadores medir --recuperacao",
                "a execução nas bases é do pesquisador")),
            acao_def)
    crit_rec = next(c for s in r.secoes for c in s.criterios
                    if c.verificacao == "recuperacao_sementes")
    s_def = {"metricas": [{"id": "recuperacao_sementes", **m_def.como_dict()}]}
    ach_def = C._achados(r, {crit_rec.id: RUB.REPROVADO},
                         {crit_rec.id: "defasado — texto antigo"}, s_def)
    g.testa("achado da recuperação defasada traz a ação da métrica, sem corte",
            len(ach_def) == 1 and ach_def[0].get("acoes") == [acao_def]
            and ach_def[0].get("acao") == acao_def,
            f"{ach_def[:1]}")

    m_lim = R.Medida(0.5, 0.8, estado="medido")
    acao_lim = R.acao_da_medida("recuperacao_sementes", m_lim)
    g.testa("ação da recuperação vigente abaixo do limiar manda diagnosticar, não reexecutar",
            "indicadores diagnosticar --recuperacao" in acao_lim
            and "avaliar-busca" in acao_lim
            and "buscas importar" not in acao_lim
            and "não reexecutar a busca antes do diagnóstico" in acao_lim,
            acao_lim)
    g.testa("métrica vigente acima do limiar não pede ação",
            R.acao_da_medida("recuperacao_sementes", R.Medida(0.9, 0.8)) == "")

    acao_fid_def = R.acao_da_medida("fidelidade", R.Medida(
        0.1, 0.2, estado="defasado", direcao="menor_melhor",
        defasagens=(("wos", ident(I_EB, 4), "texto antigo"),)))
    g.testa("ação da fidelidade defasada nomeia a execução e manda importar e remedir",
            f"wos {ident(I_EB, 4)}" in acao_fid_def
            and "indicadores medir --fidelidade" in acao_fid_def
            and "a execução nas bases é do pesquisador" in acao_fid_def,
            acao_fid_def)
    acao_fid_lim = R.acao_da_medida("fidelidade", R.Medida(
        0.4, 0.2, direcao="menor_melhor"))
    g.testa("ação da fidelidade acima do limiar diz que a emenda é decisão do pesquisador",
            "execuções separadas" in acao_fid_lim
            and "decidir a emenda" in acao_fid_lim
            and "decisão do pesquisador" in acao_fid_lim
            and "avaliar-busca" in acao_fid_lim,
            acao_fid_lim)
    acao_cont = R.acao_da_medida("contagens_busca",
                                 R.Medida({}, None, estado="defasado"))
    g.testa("ação das contagens defasadas manda reexecutar, importar e remedir",
            "buscas importar" in acao_cont and "indicadores medir" in acao_cont,
            acao_cont)

    try:
        R.confere_acoes_da_medida("metrica_sem_tabela", 0.8, tabela={})
        erro_tabela = ""
    except ValueError as exc:
        erro_tabela = str(exc)
    g.testa("métrica com limiar sem entrada na tabela de ações reprova, nomeando-a",
            "metrica_sem_tabela" in erro_tabela and "ACOES_MEDIDA" in erro_tabela,
            erro_tabela)
    g.testa("métrica sem limiar não exige entrada na tabela",
            R.confere_acoes_da_medida("metrica_sem_limiar", None, tabela={}) == {})
    g.testa("métricas medidas com limiar têm ação declarada para a situação limiar",
            all("limiar" in (R.ACOES_MEDIDA.get(i) or {})
                for i in ("recuperacao_sementes", "fidelidade")),
            f"{sorted(R.ACOES_MEDIDA)}")

    # A ação do achado sai inteira em texto, JSON e retrato; o recorte por seção leva ao
    # bloco AÇÕES CORRETIVAS só as ações dos achados daquela seção.
    dossie = C.dossie(ctx, r)
    base = copy.deepcopy(dossie)
    acao_longa = ("corrigir a chave indicada no protocolo e rodar "
                  "`python3 -m rsl protocolo validar --json`; ") * 3
    acao_longa = acao_longa.strip()
    base["achados"] = [a for a in base["achados"] if a.get("secao") != "busca"]
    base["achados"] += [
        {"id": "A91", "secao": "busca", "criterio": crit_rec.id,
         "verificacao": crit_rec.verificacao, "comando": "indicadores medir",
         "componente": "MET", "evidencia": "defasado — texto antigo",
         "classe": "reexecutar a busca e remedir", "dependentes": [],
         "prioridade": "proposta", "status": "medido", "acao": acao_longa,
         "acoes": [acao_longa]},
        {"id": "A92", "secao": "estrutura", "criterio": "E01",
         "verificacao": "estrutura_str", "comando": "protocolo validar",
         "componente": "STR", "evidencia": "evidência injetada",
         "classe": "regenerar o artefato", "dependentes": [],
         "prioridade": "proposta", "status": "medido",
         "acao": "ação da estrutura", "acoes": ["ação da estrutura"]},
    ]

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        C._imprime_dossie(base)
    texto_dossie = buf.getvalue()
    texto_retrato = C._retrato(base, ctx, quando="2026-01-01T00:00:00+00:00")
    g.testa("ação do achado sai inteira no texto do dossiê e no retrato",
            acao_longa in texto_dossie and acao_longa in texto_retrato,
            f"texto={acao_longa in texto_dossie} retrato={acao_longa in texto_retrato}")

    with em_acoes() as coletor_json:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cod_json = C._renderiza_avaliacao(ctx, SimpleNamespace(json=True),
                                              copy.deepcopy(base))
        doc_dossie = json.loads(buf.getvalue())
    item_json = next((x for x in doc_dossie["achados"] if x["id"] == "A91"), {})
    g.testa("ação do achado sai inteira no JSON e o bloco a reúne",
            cod_json == Saida.REPROVADO
            and item_json.get("acao") == acao_longa
            and item_json.get("acoes") == [acao_longa]
            and acao_longa in coletor_json,
            f"cod={cod_json} item={item_json.get('acao', '')[:80]!r}")

    with em_acoes() as coletor_secao:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cod_secao = C._renderiza_avaliacao(
                ctx, SimpleNamespace(secao="busca"), copy.deepcopy(base))
        texto_secao = buf.getvalue()
    g.testa("`projeto avaliar --secao busca` traz só as ações dos achados dessa seção",
            cod_secao == Saida.REPROVADO
            and coletor_secao == [acao_longa]
            and acao_longa in texto_secao
            and "ação da estrutura" not in texto_secao,
            f"coletor={coletor_secao}")

    # Aresta ADP → PROC defasada: o bloco traz o comando de regeneração com --gravar.
    original_resolve = R.resolve

    def resolve_procedimento(ident, tipo=None):
        if ident == "procedimento_igual_geracao" and tipo == "check":
            return R.Verificacao(
                ident, "check", "teste",
                executa=lambda _ctx: [AC.Problema(
                    "ADP: procedimento defasado", acao="conferir o procedimento")])
        return original_resolve(ident, tipo)

    R.resolve = resolve_procedimento
    try:
        with em_acoes() as coletor_cascata:
            itens_c, _por_c, _soltas_c, cod_c = C.cascata(ctx, r, ctx.protocolo())
    finally:
        R.resolve = original_resolve
    alvo_c = next(x for x in itens_c if x["de"] == "ADP" and x["para"] == "PROC")
    g.testa("aresta ADP → PROC defasada traz no bloco `python3 -m rsl buscas gerar "
            "--gravar`",
            cod_c == Saida.REPROVADO and alvo_c["estado"] == "defasado"
            and alvo_c.get("acao_corretiva") == "python3 -m rsl buscas gerar --gravar"
            and "python3 -m rsl buscas gerar --gravar" in coletor_cascata
            and any("python3 -m rsl buscas gerar --gravar" in linha
                    for linha in bloco_acoes(coletor_cascata)),
            f"{alvo_c} {coletor_cascata}")

    # Rubrica reprovada: ação única nomeia o arquivo da avaliação.
    m = _dado(ctx)
    m["secoes"][0]["criterios"][0]["verificacao"] = "nao_existe"
    cx_bad = ctx.com_avaliacao(documento(m))
    with em_acoes() as coletor_bad:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cod_bad = C.cmd_avaliar(cx_bad, SimpleNamespace(json=False, ligada=True))
    acao_rubrica = C._acao_rubrica(cx_bad)
    g.testa("rubrica reprovada traz ação que nomeia o arquivo da avaliação",
            cod_bad == Saida.REPROVADO and "RUBRICA REPROVADA" in buf.getvalue()
            and coletor_bad == [acao_rubrica]
            and cx_bad.config.valor("gestao.avaliacao") in acao_rubrica
            and "projeto validar --dependencias" in acao_rubrica,
            f"{coletor_bad} {acao_rubrica}")


def defasagem(ctx, g):
    """Métrica de execução defasada: o texto registrado não é o vigente da fonte."""
    from ..busca import Busca                                      # noqa: PLC0415
    from ..adaptadores import da_base                            # noqa: PLC0415
    b = Busca(ctx)
    base = b.d["bases"][0]
    comp = da_base(ctx, b.d, base["sigla"]).composicao
    vigente = comp.texto_da_expressao(b.geral)
    atual = [{"base": base["sigla"], "expressao": b.geral, "texto": vigente}]
    antiga = [{"base": base["sigla"], "expressao": b.geral,
               "texto": "texto que não é o vigente"}]
    sem_texto = [{"base": base["sigla"], "expressao": b.geral, "texto": ""}]
    g.testa("execução com o texto vigente não é defasada", not R._defasadas(b, atual))
    g.testa("execução com texto diferente do vigente é defasada", bool(R._defasadas(b, antiga)),
            f"{R._defasadas(b, antiga)}")
    g.testa("execução sem texto registrado é defasada", bool(R._defasadas(b, sem_texto)),
            f"{R._defasadas(b, sem_texto)}")

    p = S.proximo_passo("M3/E2", [], None, {"itens": []},
                        [{"id": "recuperacao_sementes", "estado": "defasado"}])
    g.testa("recuperação das sementes defasada propõe reexecutar a busca, não remedir",
            p["sugestao"] == "reexecutar a busca", f"{p}")

    from types import SimpleNamespace                             # noqa: PLC0415
    v = R.Verificacao("recuperacao_sementes", "medida", "teste",
                      executa=lambda _ctx: R.Medida(0, 0.8, estado="defasado",
                                                    detalhe="execução antiga"))
    antes = R.resolve
    R.resolve = lambda ident, tipo=None: v if ident == "recuperacao_sementes" else antes(ident, tipo)
    try:
        c = SimpleNamespace(etapa=None, verificacao="recuperacao_sementes", tipo="medida")
        estado, evid, med = C._avalia_criterio(ctx, _rubrica(_dado(ctx)), c,
                                               ctx.protocolo(), "M3/E2")
    finally:
        R.resolve = antes
    g.testa("métrica defasada reprova o critério e leva a evidência",
            estado == RUB.REPROVADO and "defasado" in evid
            and med is not None and med.estado == "defasado", f"{estado} {evid}")

    r = _rubrica(_dado(ctx))
    crit = next(c for s in r.secoes for c in s.criterios if c.tipo == "medida")
    ach = C._achados(r, {crit.id: RUB.REPROVADO},
                     {crit.id: "defasado — execução antiga"})
    g.testa("achado de métrica defasada manda reexecutar a busca",
            ach and "reexecutar" in ach[0]["classe"], f"{ach[:1]}")

    # As contagens leem a mesma execução e sofrem a mesma defasagem.
    import pathlib
    import tempfile
    from .busca import _cenario_sintetico                         # noqa: PLC0415
    antes_defasadas = R._defasadas
    R._defasadas = lambda _b, _c: [("wos", ident(I_EB, 4), "teste")]
    with tempfile.TemporaryDirectory() as tmp:
        cx, _ = _cenario_sintetico(ctx, pathlib.Path(tmp))
        try:
            m = R._medida_contagens(cx)
        finally:
            R._defasadas = antes_defasadas
        g.testa("contagens de execução defasada saem como defasado",
                m.estado == "defasado" and "defasada" in m.detalhe, f"{m.estado} {m.detalhe}")

        R._defasadas = lambda _b, _c: []
        try:
            m = R._medida_contagens(cx)
        finally:
            R._defasadas = antes_defasadas
        g.testa("contagens sem execução defasada saem medidas",
                m.estado == "medido", f"{m.estado}")

    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        C._imprime_fluxo({"execucoes": {"por_base": {
            "wos": {"execucoes": 1, "identificados": 10, "duplicatas": 0, "unicos": 10}}},
            "metricas": [{"id": "contagens_busca", "estado": "defasado"}]})
    g.testa("fluxo avisa a execução defasada", "defasad" in buf.getvalue(),
            f"{buf.getvalue()!r}")


def cli_json(ctx, g):
    """O contrato de `--json`: stdout só com o objeto; a linha do código vai ao stderr."""
    import builtins
    import contextlib
    import copy
    import io
    import json
    from types import SimpleNamespace

    from ..__main__ import _fecha, main

    for como_json, esperado_saida, esperado_erro in ((True, "", "Código de saída"),
                                                     (False, "Código de saída", "")):
        saida, erro = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
            _fecha(Saida.REPROVADO, como_json=como_json)
        g.testa(f"linha do código vai para {'stderr' if como_json else 'stdout'}",
                esperado_saida in saida.getvalue() and esperado_erro in erro.getvalue(),
                f"out={saida.getvalue()!r} err={erro.getvalue()!r}")

    # O dossiê inteiro é montado sobre o contexto hermético do grupo, como o comando faz na
    # leitura `--copia`: `main()` leria o projeto do diretório corrente, e o caso depende do
    # contexto do autoteste, não do dado real.
    saida, erro = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
        codigo = C.cmd_avaliar(ctx, SimpleNamespace(json=True))
    try:
        base = json.loads(saida.getvalue())
        puro = True
    except json.JSONDecodeError:
        base = None
        puro = False
    g.testa("avaliar --json mantém stdout em JSON puro",
            puro and codigo in (int(Saida.OK), int(Saida.REPROVADO)),
            f"codigo={codigo} out={saida.getvalue()[:80]!r} err={erro.getvalue()!r}")

    # Todo `mostrar` e `validar`: o stdout inteiro é um documento JSON, e o código de saída é
    # o mesmo da forma textual.
    comandos = (
        ("projeto", "mostrar"),
        ("projeto", "mostrar", "--configuracao"),
        ("projeto", "mostrar", "--gramatica"),
        ("projeto", "mostrar", "--pendencias"),
        ("projeto", "validar", "--configuracao"),
        ("projeto", "validar", "--dependencias"),
        ("projeto", "validar", "--autoteste", "--grupo", "nomes-antigos"),
        ("protocolo", "validar"),
        ("termos", "validar"),
        ("buscas", "validar"),
        ("corpus", "validar"),
    )

    def roda(argv):
        saida, erro = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
            cod = main(list(argv))
        return cod, saida.getvalue(), erro.getvalue()

    for argv in comandos:
        cod_texto, _, _ = roda(argv)
        cod_json, out, err = roda(list(argv) + ["--json"])
        try:
            json.loads(out)
            puro = True
        except json.JSONDecodeError:
            puro = False
        g.testa(f"`{' '.join(argv)} --json` mantém stdout em JSON puro, com o mesmo código",
                puro and cod_json == cod_texto, f"{cod_json} != {cod_texto} {out[:80]!r} {err[:80]!r}")

    saida, erro = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
        try:
            cod = main(["projeto", "mostrar", "--configuracao", "--pendencias"])
        except SystemExit as x:
            cod = x.code
    g.testa("`projeto mostrar --configuracao --pendencias`: USO pelo atributo em conflito",
            cod == int(Saida.USO), f"código {cod}")

    r = _rubrica(_dado(ctx))
    secao = next(s for s in r.secoes if any(c.tipo == "medida" for c in s.criterios))
    usados = {c.verificacao for c in secao.criterios if c.tipo == "medida"}
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        C.cmd_avaliar(ctx, SimpleNamespace(secao=secao.id, json=True), dados=base)
    d = json.loads(saida.getvalue())
    g.testa("--secao restringe também as métricas no JSON",
            d["secoes"] and all(m["id"] in usados for m in d["metricas"]),
            f"{[m['id'] for m in d['metricas']]}")

    secao_sem_medida = next(s for s in r.secoes
                            if not any(c.tipo == "medida" for c in s.criterios))
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        C.cmd_avaliar(ctx, SimpleNamespace(secao=secao_sem_medida.id, json=True),
                      dados=base)
    d = json.loads(saida.getvalue())
    g.testa("--secao sem critério de medida não exibe métricas",
            d["secoes"] and d["metricas"] == [],
            f"{[m['id'] for m in d['metricas']]}")

    from ..saida import em_verboso                                     # noqa: PLC0415
    saida = io.StringIO()
    with em_verboso(True), contextlib.redirect_stdout(saida):
        C.cmd_avaliar(ctx, SimpleNamespace(secao=secao_sem_medida.id, json=False),
                      dados=base)
    g.testa("--secao sem critério de medida não imprime métricas",
            "MÉTRICAS DE QUALIDADE" in saida.getvalue()
            and "recuperacao_sementes" not in saida.getvalue(),
            f"{saida.getvalue()[-160:]!r}")

    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        codigo = C.cmd_avaliar(ctx, SimpleNamespace(json=False, detalhado=True),
                               dados=base)
    g.testa("avaliar --detalhado mostra critério e componente",
            "Q01" in saida.getvalue() and "componente" in saida.getvalue(), f"codigo={codigo}")

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        codigo_sem_rubrica = C.cmd_avaliar(
            ctx.com_avaliacao(""), SimpleNamespace(json=False, ligada=True))
    g.testa("avaliar sem rubrica termina com DADOS",
            codigo_sem_rubrica == Saida.DADOS and "ausente" in buf.getvalue(),
            f"codigo={codigo_sem_rubrica} out={buf.getvalue()[:80]!r}")

    import os
    escritas = []
    abrir = io.open
    antes_os = {nome: getattr(os, nome)
                for nome in ("mkdir", "makedirs", "remove", "rename", "replace")}

    def guarda(arquivo, modo="r", *args, **kw):
        if any(c in modo for c in "wax+"):
            escritas.append(str(arquivo))
            raise AssertionError("o avaliar tentou escrever")
        return abrir(arquivo, modo, *args, **kw)

    def guarda_os(*args, **kw):
        escritas.append(repr(args[:1]))
        raise AssertionError("o avaliar tentou escrever")

    io.open = guarda
    builtins.open = guarda
    for nome in antes_os:
        setattr(os, nome, guarda_os)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            C.cmd_avaliar(ctx, SimpleNamespace(json=False, ligada=True), dados=base)
    finally:
        io.open = abrir
        builtins.open = abrir
        for nome, funcao in antes_os.items():
            setattr(os, nome, funcao)
    g.testa("avaliar não grava arquivo", not escritas, f"{escritas[:3]}")

    import os
    import pathlib
    import tempfile

    from ..arquivos import documento                              # noqa: PLC0415

    # `main` lê o projeto do diretório corrente: a configuração do caso vai por `RSL_CONFIG`,
    # com os temporários do contexto hermético (instantâneo sintético incluído), para o
    # comando chegar à validação do componente sem depender de dado real.
    with tempfile.TemporaryDirectory() as pasta_cfg:
        arquivo_cfg = pathlib.Path(pasta_cfg) / "config.toml"
        dado_cfg = copy.deepcopy(ctx.config.dado)
        # O caso chega à validação do componente antes da leitura das sementes: o modo cache
        # não entra, e o instantâneo do contexto hermético é lido com `--copia`.
        dado_cfg["temporarios"]["usar_cache"] = False
        arquivo_cfg.write_text(documento(dado_cfg), encoding="utf-8")
        antes = os.environ.get("RSL_CONFIG")
        os.environ["RSL_CONFIG"] = str(arquivo_cfg)
        try:
            saida = io.StringIO()
            with contextlib.redirect_stdout(saida):
                codigo = main(["projeto", "mostrar", "--dependencias", "--componente",
                               ident(I_FCT, 9), "--copia"])
        finally:
            if antes is None:
                del os.environ["RSL_CONFIG"]
            else:
                os.environ["RSL_CONFIG"] = antes
    g.testa("componente desconhecido termina com USO",
            codigo == 2 and "USO" in saida.getvalue(), f"codigo={codigo}")

    with tempfile.TemporaryDirectory() as pasta:
        arquivo = pathlib.Path(pasta) / "config.toml"
        arquivo.write_text("[documentos]\nfoo = 1\n", encoding="utf-8")
        antes = os.environ.get("RSL_CONFIG")
        os.environ["RSL_CONFIG"] = str(arquivo)
        try:
            saida = io.StringIO()
            with contextlib.redirect_stdout(saida):
                codigo = main(["projeto", "mostrar"])
        finally:
            if antes is None:
                del os.environ["RSL_CONFIG"]
            else:
                os.environ["RSL_CONFIG"] = antes
    g.testa("configuração inválida termina com CONFIGURACAO e sem o painel",
            codigo == 3 and "Configuração inválida" in saida.getvalue()
            and "PANORAMA" not in saida.getvalue(), f"codigo={codigo}")


def retrato(ctx, g):
    """Retrato datado do dossiê: gravação em pasta temporária, recusa de combinação,
    rubrica reprovada, concordância com o terminal e independência do estado.

    Toda gravação roda numa pasta de relato temporária; o projeto real nunca é tocado."""
    import contextlib
    import copy
    import datetime
    import io
    import json
    import os
    import pathlib
    import re
    import tempfile
    from types import SimpleNamespace

    from .. import coerencia as CO
    from ..__main__ import main
    from ..arquivos import documento
    from ..config import Configuracao
    from . import entidade_em, sinteticos
    from .busca import _cenario_de_registro

    def com_relato(base, pasta_relato):
        dado = copy.deepcopy(base.config.dado)
        entidade_em(dado, "relato", pathlib.Path(pasta_relato))
        return base.com_config(Configuracao(dado, base.config.arquivo))

    def roda(cx, **opcoes):
        from ..saida import em_verboso                                # noqa: PLC0415
        opts = dict(json=False, secao=None, detalhado=False, gravar=False, verbose=False)
        opts.update(opcoes)
        saida, erro = io.StringIO(), io.StringIO()
        modo = opts.pop("verbose") or opts.get("detalhado")
        with em_verboso(modo), contextlib.redirect_stdout(saida), \
                contextlib.redirect_stderr(erro):
            codigo = C.cmd_avaliar(cx, SimpleNamespace(**opts))
        return codigo, saida.getvalue(), erro.getvalue()

    def linhas_tabela(bloco):
        for linha in bloco.splitlines():
            s = linha.strip()
            if not (s.startswith("|") and s.endswith("|")):
                continue
            celulas = [x.strip() for x in re.split(r"(?<!\\)\|", s[1:-1])]
            if not celulas or celulas[0] in ("seção", "critério", "id") \
                    or (celulas and set(celulas[0]) <= {"-", ":", " "}):
                continue
            yield celulas

    def bloco_retrato(texto, titulo):
        return texto.split(f"\n## {titulo}\n", 1)[1].split("\n## ", 1)[0]

    def partes_terminal(texto):
        indice = re.search(r"^ÍNDICE GLOBAL: (.+?) — cobertura (.+)$", texto, re.M)
        tabela = texto.split("Tabela por seção:\n", 1)[1].split(
            "\nMÉTRICAS DE QUALIDADE", 1)[0]
        secoes = {}
        for linha in tabela.splitlines():
            m = re.match(r"^  (\S+)\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S.*)$", linha)
            if m:
                secoes[m.group(1)] = tuple(m.groups()[1:])
        estados = {}
        for m in re.finditer(r"^    (\w+)\s+\[([^\]]+?)\s*\]", tabela, re.M):
            estados[m.group(1)] = m.group(2).strip()
        bloco = texto.split("ACHADOS PROPOSTOS", 1)[1].split(
            "CONFERÊNCIAS DE INFRAESTRUTURA", 1)[0]
        achados = {}
        for m in re.finditer(r"^  (A\d+)\s+\[([^\]]+)\]", bloco, re.M):
            achados[m.group(1)] = m.group(2)
        return (indice.groups() if indice else None), secoes, estados, achados

    def partes_retrato(texto):
        indice = re.search(r"^\*\*Índice global:\*\* (.+?) — cobertura (.+)$", texto, re.M)
        secoes = {}
        for c in linhas_tabela(bloco_retrato(texto, "Tabela por seção")):
            secoes[c[0]] = tuple(c[1:5])
        estados = {}
        for c in linhas_tabela(bloco_retrato(texto, "Critérios por seção")):
            if len(c) >= 2 and c[0]:
                estados[c[0].split()[0]] = c[1]
        achados = {}
        for c in linhas_tabela(bloco_retrato(texto, "Achados propostos")):
            if len(c) >= 2 and re.fullmatch(r"A\d+", c[0]):
                achados[c[0]] = c[1]
        return (indice.groups() if indice else None), secoes, estados, achados

    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp)
        cx = com_relato(ctx, p / "relato")
        alvo = cx.config.caminho("relato.avaliacao")
        r = _rubrica(_dado(ctx))

        cod_simples, out_simples, _ = roda(cx)
        cod_simples_v, out_simples_v, _ = roda(cx, verbose=True)
        g.testa("Saída simples: sem gravar, enxuta traz índice, achados e não medido, sem a "
                "tabela de conferência; com --verbose, a tabela",
                not alvo.exists()
                and all(t in out_simples for t in (
                    "ÍNDICE GLOBAL:", "ACHADOS PROPOSTOS", "NÃO MEDIDO"))
                and "Tabela por seção:" not in out_simples
                and all(t in out_simples_v for t in (
                    "ÍNDICE GLOBAL:", "Tabela por seção:", "ACHADOS PROPOSTOS",
                    "NÃO MEDIDO")),
                f"existe={alvo.exists()} out={out_simples[:120]!r} "
                f"verboso={out_simples_v[:120]!r}")

        cod_det, out_det, _ = roda(cx, detalhado=True)
        g.testa("Saída detalhada: não grava arquivo",
                not alvo.exists(), f"existe={alvo.exists()}")

        cod_grav, out_grav, _ = roda(cx, gravar=True)
        texto = alvo.read_text(encoding="utf-8") if alvo.is_file() else ""
        m_quando = re.search(r"^Avaliação em (\S+)\.$", texto, re.M)
        try:
            quando = (datetime.datetime.fromisoformat(m_quando.group(1))
                      if m_quando else None)
        except ValueError:
            quando = None
        g.testa("Gravação do retrato: arquivo em [relato] avaliacao, com data e hora e código "
                "do dossiê",
                alvo.is_file() and cod_grav == cod_det
                and quando is not None and quando.tzinfo is not None
                and "Gravado:" in out_grav
                and all(t in texto for t in (
                    "## Índice global", "## Tabela por seção", "## Critérios por seção",
                    "## Métricas de qualidade", "## Achados propostos",
                    "## Conferências de infraestrutura reprovadas", "## Não medido")),
                f"cod={cod_grav}/{cod_det} quando={m_quando.group(1) if m_quando else None} "
                f"out={out_grav[-80:]!r}")

        term = partes_terminal(out_det)
        retr = partes_retrato(texto)
        g.testa("Retrato e terminal concordam no índice global e na tabela por seção",
                term[0] is not None and term[0] == retr[0]
                and term[1] == retr[1] and len(term[1]) == len(r.secoes),
                f"terminal={term[:2]!r} retrato={retr[:2]!r}")
        g.testa("Retrato e terminal concordam nos estados dos critérios",
                term[2] == retr[2]
                and len(term[2]) == sum(len(s.criterios) for s in r.secoes),
                f"terminal={term[2]!r} retrato={retr[2]!r}")
        g.testa("Retrato e terminal concordam nos achados propostos",
                term[3] == retr[3],
                f"terminal={term[3]!r} retrato={retr[3]!r}")

        # Caminho resolvido de chave do config não pode sobrar no retrato versionado.
        probs_lit = [str(x) for x in CO.problemas_caminho_literal(
            cx.config, cx.protocolo(), arquivos=[str(alvo)])]
        g.testa("Retrato não traz caminho literal configurado que a coerência reprove",
                not probs_lit, f"{probs_lit[:2]}")

    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp)
        cx = com_relato(ctx, p / "relato")
        m = _dado(ctx)
        m["secoes"][0]["criterios"][0]["verificacao"] = "nao_existe"
        cx_bad = cx.com_avaliacao(documento(m))
        alvo = cx_bad.config.caminho("relato.avaliacao")
        cod, out, _ = roda(cx_bad, gravar=True)
        g.testa("Rubrica reprovada: --gravar sai com REPROVADO, relata os problemas e nada "
                "é gravado",
                cod == Saida.REPROVADO and "RUBRICA REPROVADA" in out
                and "nao_existe" in out and not alvo.exists(),
                f"cod={cod} out={out[:120]!r} existe={alvo.exists()}")

    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp)
        cx = com_relato(ctx, p / "relato")
        dado_cfg = copy.deepcopy(cx.config.dado)
        dado_cfg["temporarios"]["usar_cache"] = False
        arquivo_cfg = p / "config.toml"
        arquivo_cfg.write_text(documento(dado_cfg), encoding="utf-8")
        alvo = cx.config.caminho("relato.avaliacao")
        antes = os.environ.get("RSL_CONFIG")
        os.environ["RSL_CONFIG"] = str(arquivo_cfg)
        resultados = []
        try:
            for argv in (["projeto", "avaliar", "--gravar", "--json", "--copia"],
                         ["projeto", "avaliar", "--gravar", "--secao", "questao", "--copia"]):
                saida, erro = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
                    try:
                        codigo = main(argv)
                    except SystemExit as x:
                        codigo = x.code
                resultados.append((codigo, saida.getvalue() + erro.getvalue()))
            saida, erro = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
                try:
                    codigo_json_secao = main(["projeto", "avaliar", "--json", "--secao",
                                              "questao", "--copia"])
                except SystemExit as x:
                    codigo_json_secao = x.code
        finally:
            if antes is None:
                os.environ.pop("RSL_CONFIG", None)
            else:
                os.environ["RSL_CONFIG"] = antes
        try:
            documento_json = json.loads(saida.getvalue())
        except ValueError:
            documento_json = None
        g.testa("Combinação recusada: --gravar com --json ou --secao sai com USO e nada é "
                "gravado; --json com --secao continua aceito",
                all(cod == int(Saida.USO) and "USO" in txt for cod, txt in resultados)
                and not alvo.exists()
                and codigo_json_secao in (int(Saida.OK), int(Saida.REPROVADO))
                and isinstance(documento_json, dict)
                and documento_json.get("secao_exibida") == "questao",
                f"{[(c, t[:80]) for c, t in resultados]} existe={alvo.exists()} "
                f"json_secao={codigo_json_secao}/{str(documento_json)[:80]}")

    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp)
        cx_rel = com_relato(ctx, p / "base" / "relato")
        cx, _ = _cenario_de_registro(cx_rel, p / "estado")
        alvo = cx.config.caminho("relato.avaliacao")
        rode, _, _ = roda(cx, gravar=True)
        antigo = alvo.read_text(encoding="utf-8") if alvo.is_file() else ""
        # Importação de execuções depois do retrato: o estado muda na cópia temporária.
        sinteticos.grava(cx, cx.config)
        cx2 = cx.com_config(Configuracao(copy.deepcopy(cx.config.dado),
                                         cx.config.arquivo))
        cod_atual, out_atual, _ = roda(cx2, detalhado=True)
        m_antigo = re.search(r"^\*\*Índice global:\*\* (.+)$", antigo, re.M)
        m_atual = re.search(r"^ÍNDICE GLOBAL: (.+)$", out_atual, re.M)
        g.testa("Estado mudou depois do retrato: o dossiê atual difere do retrato antigo",
                rode in (int(Saida.OK), int(Saida.REPROVADO))
                and cod_atual in (int(Saida.OK), int(Saida.REPROVADO))
                and m_antigo is not None and m_atual is not None
                and m_antigo.group(1) != m_atual.group(1)
                and alvo.read_text(encoding="utf-8") == antigo,
                f"{m_antigo.group(1) if m_antigo else None!r} x "
                f"{m_atual.group(1) if m_atual else None!r} "
                f"preservado={alvo.read_text(encoding='utf-8') == antigo}")

        probs_lit = [str(x) for x in CO.problemas_caminho_literal(
            cx2.config, cx2.protocolo(), arquivos=[str(alvo)])]
        checagens1 = S._checagens(cx2)
        problemas_checks = [str(p) for c in checagens1
                            for p in (c.get("problemas") or [])]
        tokens = (str(alvo), "[relato] avaliacao", "relato.avaliacao")
        g.testa("Estado mudou depois do retrato: nenhuma conferência reprova por causa de "
                "[relato] avaliacao",
                not probs_lit
                and not any(tok in p for p in problemas_checks for tok in tokens),
                f"literal={probs_lit[:1]} "
                f"checks={[p for p in problemas_checks if any(t in p for t in tokens)][:2]}")

        def recorte(texto):
            i = texto.find("DOSSIÊ DE CONSISTÊNCIA")
            return texto[i:] if i >= 0 else texto

        alvo.write_text("RETRATO ARBITRÁRIO — o estado atual não importa.\n", encoding="utf-8")
        checagens2 = S._checagens(cx2)
        _, out_tamper, _ = roda(cx2, detalhado=True)
        g.testa("Nenhuma conferência ou comando lê o valor de [relato] avaliacao",
                checagens1 == checagens2
                and recorte(out_tamper) == recorte(out_atual),
                f"checks_iguais={checagens1 == checagens2} "
                f"out_igual={recorte(out_tamper) == recorte(out_atual)}")


def panorama(ctx, g):
    """Panorama: estado mínimo, sem escrita, sem rede, sem subprocesso e JSON."""
    import builtins
    import contextlib
    import copy
    import io
    import json
    import os
    import pathlib
    import subprocess
    import tempfile

    from .busca import _SemResposta                    # noqa: PLC0415
    from . import temporarios_em
    from .atualizacao import _trocada

    # Snapshot de todos os arquivos das pastas das entidades antes da coleta.
    pastas = [pathlib.Path(ctx.config.caminho(f"{e}.pasta"))
              for e in ("protocolo", "gestao", "execucao")]
    dados = pastas[-1]
    antes = {p: p.read_bytes() for pa in pastas for p in pa.rglob("*") if p.is_file()}

    chamadas = {"rede": 0, "subprocesso": 0}
    escritas = []
    antes_run = subprocess.run
    antes_popen = subprocess.Popen
    abrir = io.open
    antes_os = {nome: getattr(os, nome)
                for nome in ("mkdir", "makedirs", "remove", "rename", "replace")}

    def conta_rede(descricao):
        chamadas["rede"] += 1

    def bloqueia_sub(*a, **k):
        chamadas["subprocesso"] += 1
        raise AssertionError("o panorama chamou subprocesso")

    def guarda_abertura(arquivo, modo="r", *a, **k):
        if any(c in modo for c in "wax+"):
            escritas.append(str(arquivo))
            raise AssertionError("o panorama tentou escrever")
        return abrir(arquivo, modo, *a, **k)

    def guarda_os(*a, **k):
        escritas.append(repr(a[:1]))
        raise AssertionError("o panorama tentou escrever")

    subprocess.run = bloqueia_sub
    subprocess.Popen = bloqueia_sub
    io.open = guarda_abertura
    builtins.open = guarda_abertura
    for nome in antes_os:
        setattr(os, nome, guarda_os)
    try:
        s = S.coletar(ctx.com_integracoes(zotero=_SemResposta(conta_rede)))
    finally:
        subprocess.run = antes_run
        subprocess.Popen = antes_popen
        io.open = abrir
        builtins.open = abrir
        for nome, funcao in antes_os.items():
            setattr(os, nome, funcao)

    depois = {p: p.read_bytes() for pa in pastas for p in pa.rglob("*") if p.is_file()}
    g.testa("panorama não grava nas pastas das entidades", antes == depois,
            f"{sorted(set(depois) - set(antes))}")
    g.testa("panorama não grava arquivo", not escritas, f"{escritas[:3]}")
    g.testa("panorama consulta o Zotero uma única vez — a falta é guardada e nenhum pedido "
            "segue por outra cópia — e não chama subprocesso",
            chamadas["rede"] <= 1 and not chamadas["subprocesso"], f"{chamadas}")
    g.testa("panorama tem etapa, artefatos, execuções, métricas e pendências",
            all(k in s for k in ("etapa", "artefatos", "execucoes", "metricas",
                                 "pendencias_artefatos",
                                 "proximo_passo")), f"{sorted(s)}")
    g.testa("panorama emite JSON legível",
            isinstance(json.dumps(s, ensure_ascii=False, default=str), str))

    # 4.2: não verificada no panorama. O marcador do instantâneo e o de uma cópia de execução
    # registram a última leitura sem resposta do Zotero; o panorama lista os dois, com a data
    # da última verificação e o comando que os renova. A conferência pergunta ao Zotero uma
    # única vez; a falta guardada impede novo pedido.
    from ..integracoes.zotero import copia as ZP                 # noqa: PLC0415
    from .sinteticos import grava_instantaneo                    # noqa: PLC0415
    data_nv = "2026-01-02T03:04:05-03:00"
    with tempfile.TemporaryDirectory() as tmp_nv:
        dado_nv = copy.deepcopy(ctx.config.dado)
        temporarios_em(dado_nv, pathlib.Path(tmp_nv) / "tmp")
        cfg_nv = Configuracao(dado_nv, ctx.config.arquivo)
        doc_nv = grava_instantaneo(ctx, cfg_nv.caminho("temporarios.zotero"))
        marca_semente = ZP.marcador_de_doc(doc_nv)
        marca_semente.update({"verificada_em": data_nv, "nao_verificada": True})
        ZP.grava_marcador(cfg_nv.caminho("temporarios.zotero"), marca_semente)
        cx_nv = ctx.com_config(cfg_nv).com_zotero(doc_nv)
        execs_nv = S.execucoes(cx_nv, cx_nv.protocolo()).get("itens") or []
        if execs_nv:
            copia_nv = cfg_nv.raiz / execs_nv[0]["cache_caminho"]
            copia_nv.parent.mkdir(parents=True, exist_ok=True)
            ZP.grava_marcador(copia_nv, {
                "biblioteca": "groups/1", "colecao": "AAAA1111", "via": "web",
                "versao_biblioteca": 1, "lida_em": data_nv, "itens": {},
                "colecao_chaves": [], "verificada_em": data_nv, "nao_verificada": True})
        chamadas_nv = []
        s_nv = S.coletar(cx_nv.com_integracoes(zotero=_SemResposta(chamadas_nv.append)))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            C._imprime_falhas(s_nv)
        falhas_nv = buf.getvalue()
        rotulos = {x["rotulo"]: x for x in s_nv.get("nao_verificadas", [])}
        instant = rotulos.get("instantâneo das sementes") or {}
        g.testa("Não verificada no panorama: `--falhas` lista o instantâneo não verificado, "
                "com a data da última verificação e o comando que renova",
                instant.get("verificada_em") == data_nv
                and instant.get("comando") == ZP.CMD_COPIAR
                and "instantâneo das sementes" in falhas_nv
                and data_nv in falhas_nv and ZP.CMD_COPIAR in falhas_nv,
                f"{instant} {falhas_nv[-200:]!r}")
        if execs_nv:
            chave_exec = f"execução {execs_nv[0]['base']}/{execs_nv[0]['id']}"
            exec_item = rotulos.get(chave_exec) or {}
            g.testa("Não verificada no panorama: a cópia de execução não verificada também "
                    "se lista, com `buscas obter`",
                    exec_item.get("verificada_em") == data_nv
                    and "buscas obter" in (exec_item.get("comando") or "")
                    and chave_exec in falhas_nv,
                    f"{exec_item} {falhas_nv[-200:]!r}")
        else:
            g.nao_executa("sem execução ativa: a cópia de execução não verificada não se "
                          "lista")
        g.testa("Não verificada no panorama: a listagem não repete o pedido do Zotero",
                len(chamadas_nv) <= 1, f"{chamadas_nv[:3]}")

    # Sem `--copia`, o panorama lê a coleção viva. O cliente simulado substitui a rede; a
    # origem é relatada e o instantâneo não é criado.
    from ..integracoes.zotero import cliente as ZC  # noqa: PLC0415
    from ..integracoes.memoria import CHAVE_SINTETICA, Servidor, item_sintetico  # noqa: PLC0415
    sementes = [e for e in ctx.protocolo()["sementes"] if e.get("doi")]
    if len(sementes) < 2:
        g.nao_executa("menos de duas sementes com DOI: sem leitura viva simulada")
    else:
        biblioteca = ctx.config.valor("zotero.seeds_library")
        colecao = ctx.config.valor("zotero.seeds_collection")
        itens = [item_sintetico(k, e["doi"], e["titulo"], colecao)
                 for k, e in enumerate(sementes)]
        with tempfile.TemporaryDirectory() as tmp:
            dado = copy.deepcopy(ctx.config.dado)
            temporarios_em(dado, pathlib.Path(tmp) / "tmp")
            # O caso prova a leitura viva, não o modo cache.
            dado["temporarios"]["usar_cache"] = False
            dado["zotero"]["acesso"] = "web"
            cfg = Configuracao(dado, ctx.config.arquivo)
            caminho = cfg.caminho("temporarios.zotero")
            srv = Servidor(biblioteca, colecao, itens)
            cli = ZC.Cliente("web", CHAVE_SINTETICA, srv)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                s_vivo = S.coletar(Contexto(cfg, copia=False).com_integracoes(zotero=cli))
            g.testa("panorama sem --copia lê a coleção viva, relata a origem e não cria o "
                    "instantâneo",
                    "Sementes: coleção" in buf.getvalue() and not caminho.exists()
                    and bool(s_vivo.get("etapa")), buf.getvalue()[-160:])

    # W2: o mapa marca defasado o componente cuja aresta de construção reprovou.
    mapa = S.mapa(ctx, ctx.protocolo(), art=s["artefatos"], execs=s["execucoes"],
                  mets=s["metricas"],
                  checagens=[{"id": "estrutura_str", "estado": "reprovado",
                              "problemas": [f"{ident(I_STR, 1)}: exemplo"]}])
    estados = {x["id"]: x["estado"] for x in mapa["componentes"]}
    g.testa(f"mapa marca {ident(I_STR, 1)} e {ident(I_CT, 1)} como defasados",
            estados.get(ident(I_STR, 1)) == "defasado"
            and estados.get(ident(I_CT, 1)) == "defasado",
            f"{estados}")

    # O mapa atribui como a cascata: a reprovação de uma base (ADP) não marca QT nem STR;
    # a que não nomeia componente deixa as arestas da verificação sem dado, nunca ok.
    sigla = (ctx.protocolo().get("bases") or [{}])[0].get("sigla", "")
    chk_base = [{"id": "documento_coerente", "estado": "reprovado",
                 "problemas": [f"{sigla}: exemplo de reprovação da base"]}]

    def estados_do_mapa(chk):
        m = S.mapa(ctx, ctx.protocolo(), art=s["artefatos"], execs=s["execucoes"],
                   mets=s["metricas"], checagens=chk)
        return {x["id"]: x["estado"] for x in m["componentes"]}
    e_base = estados_do_mapa(chk_base)
    g.testa("mapa: reprovação da base marca ADP e não QT nem STR",
            bool(sigla) and e_base.get("ADP") == "defasado"
            and e_base.get("QT") != "defasado" and e_base.get("STR") != "defasado",
            f"{sigla} {e_base}")
    original_nomeados = R.componentes_nomeados
    R.componentes_nomeados = lambda v, p, comps, bases: set(comps)
    try:
        e_desligada = estados_do_mapa(chk_base)
    finally:
        R.componentes_nomeados = original_nomeados
    g.testa("mapa: sem a atribuição, a mesma reprovação marcaria QT (prova da regra)",
            e_desligada.get("QT") == "defasado", f"{e_desligada}")
    e_solta = estados_do_mapa([{"id": "documento_coerente", "estado": "reprovado",
                                "problemas": ["reprovação sem componente nomeado"]}])
    g.testa("mapa: reprovação não localizada não deixa QT ok",
            e_solta.get("QT") == "não medido", f"{e_solta}")

    # W4: o painel mostra as conferências, o autoteste não executado e a causa do código.
    s_rep = dict(s)
    s_rep["checagens"] = [{"id": "documento_coerente", "estado": "reprovado",
                           "problemas": [f"{ident(I_STR, 1)}: exemplo"]}]
    s_rep["proximo_passo"] = dict(s["proximo_passo"],
                                  conferencias_reprovadas=["documento_coerente"])
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        C._imprime_panorama(s_rep)
    texto = buf.getvalue()
    g.testa("painel mostra conferências, autoteste e origem das pendências",
            "CONFERÊNCIAS TRANSVERSAIS" in texto and "documento_coerente" in texto
            and "autoteste" in texto and "conferências reprovadas" in texto
            and "origem:" in texto, f"{texto[-300:]!r}")

    # A lista de pendências declara a origem; não há pendências registradas.
    g.testa("pendências dos artefatos têm origem",
            bool(s["pendencias_artefatos"].get("origem")),
            f"{s['pendencias_artefatos'].get('origem')}")
    import json  # noqa: PLC0415
    g.testa("o panorama não traz pendências registradas, no estado nem no JSON",
            "pendencias_registradas" not in s
            and "pendencias_registradas" not in json.dumps(s, default=str)
            and not hasattr(S, "pendencias_registradas"),
            f"{sorted(k for k in s if 'registr' in k)}")

    # `acoes` fica no estado para a forma textual e não sai no documento JSON da vista.
    from types import SimpleNamespace                              # noqa: PLC0415
    s_acoes = copy.deepcopy(s)
    s_acoes["codigo"] = int(Saida.REPROVADO)
    s_acoes["acoes"] = ["corrigir a pendência do exemplo", "repetir `python3 -m rsl projeto mostrar`"]
    visao = SimpleNamespace(json=True, mapa=False, etapas=False, fluxo=False, falhas=False,
                            resumo=False)
    with em_acoes() as coletor_json, contextlib.redirect_stdout(io.StringIO()):
        C.cmd_panorama(ctx, visao, estado=s_acoes)
    buf_json = io.StringIO()
    with contextlib.redirect_stdout(buf_json):
        C.cmd_panorama(ctx, visao, estado=s_acoes)
    doc_mostrar = json.loads(buf_json.getvalue())
    g.testa("projeto mostrar --json não exporta `acoes` no topo; o estado mantém para a forma "
            "textual",
            "acoes" not in doc_mostrar and s_acoes["acoes"]
            and coletor_json == s_acoes["acoes"],
            f"doc={sorted(doc_mostrar)} coletor={coletor_json!r}")

    # Pendências dos artefatos vazias: a seção diz que não há pendência, com a origem, e
    # nunca o estado do artefato no lugar da lista (a versão antiga imprimia "presente").
    sem_pendencias = dict(s, pendencias_artefatos=dict(
        s["pendencias_artefatos"], itens=[]))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        C._imprime_pendencias_e_passo(sem_pendencias)
    secao = buf.getvalue().partition("PRÓXIMO PASSO")[0]
    g.testa("pendências vazias dizem que não há pendência, com a origem",
            "Nenhuma pendência encontrada" in secao
            and "origem: projeto mostrar --pendencias" in secao,
            f"{secao!r}")
    g.testa("a palavra `presente` não aparece na seção de pendências",
            "presente" not in secao, f"{secao!r}")

    def pendencias_antiga(s_):
        print(f"\nPENDÊNCIAS DOS ARTEFATOS (origem: "
              f"{s_['pendencias_artefatos'].get('origem')}):")
        for x in s_["pendencias_artefatos"].get("itens", []):
            print(f"  - {x}")
        if not s_["pendencias_artefatos"].get("itens"):
            print(f"  {s_['pendencias_artefatos'].get('estado')}")
        print("\nPRÓXIMO PASSO (proposta, não decisão):")

    with _trocada(C, "_imprime_pendencias_e_passo", pendencias_antiga):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            C._imprime_pendencias_e_passo(sem_pendencias)
    g.testa("a versão antiga imprimiria `presente` no lugar da lista (prova da regra)",
            "presente" in buf.getvalue(), f"{buf.getvalue()!r}")

    # A apuração do estado é declarada no componente, não pelo id.
    c = {"id": "QUALQUER", "nome": "x", "fonte": "artefato",
         "chave": "gestao.avaliacao", "estado": "metricas"}
    g.testa("estado do componente é declarado, não hardcoded",
            S._estado_componente(c, s["artefatos"], {"itens": []},
                                 [{"estado": "medido"}]) == "ok", f"{c}")
    g.testa("componente de métricas com defasagem aparece defasado",
            S._estado_componente(c, s["artefatos"], {"itens": []},
                                 [{"estado": "defasado"}]) == "defasado", f"{c}")

    # W5: protocolo ilegível sobe como DadosInvalidos, sem traceback.
    original_read = pathlib.Path.read_text
    alvo = ctx.config.arquivos_do_protocolo()["criterios"]

    def falha(self, *a, **k):
        if self == alvo:
            raise PermissionError(13, "negado", str(self))
        return original_read(self, *a, **k)

    pathlib.Path.read_text = falha
    try:
        try:
            S.coletar(Contexto(ctx.config))
            erro = None
        except Exception as e:                                      # noqa: BLE001
            erro = e
    finally:
        pathlib.Path.read_text = original_read
    g.testa("protocolo ilegível sobe como DadosInvalidos",
            isinstance(erro, DadosInvalidos),
            f"{type(erro).__name__ if erro else None}")

    # Catálogo defasado no panorama: a conferência `catalogo_atual` reprova e `--falhas` a
    # lista, com o comando que regenera o arquivo. O catálogo é injetado em memória; nenhum
    # arquivo do projeto é tocado. Desligada a conferência, o relato some.
    import dataclasses                                             # noqa: PLC0415
    from .. import catalogo as CAT                                 # noqa: PLC0415
    entradas = CAT.carrega(ctx.config)

    def carrega_defasado(_cfg=None, _raiz=None):
        return dataclasses.replace(entradas,
                                   catalogo=(entradas.catalogo or "") + "\nDEFASADO\n")
    with _trocada(CAT, "carrega", carrega_defasado):
        s_cat = S.coletar(ctx)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        C._imprime_falhas(s_cat)
    falhas_cat = buf.getvalue()
    g.testa("catálogo defasado: `--falhas` lista `catalogo_atual` entre as conferências "
            "reprovadas, com o comando que o regenera",
            any(c["id"] == "catalogo_atual" and c["estado"] == "reprovado"
                for c in s_cat["checagens"])
            and "catalogo_atual" in falhas_cat
            and "projeto gerar --catalogo" in falhas_cat, falhas_cat[-300:])
    desligada = {**R.CHECKS, "catalogo_atual": dataclasses.replace(
        R.CHECKS["catalogo_atual"], executa=lambda _ctx: [])}
    with _trocada(CAT, "carrega", carrega_defasado), _trocada(R, "CHECKS", desligada):
        s_cat_off = S.coletar(ctx)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        C._imprime_falhas(s_cat_off)
    g.testa("catálogo defasado: com a conferência desligada, o caso falharia (`--falhas` "
            "não lista)", "catalogo_atual" not in buf.getvalue(), buf.getvalue()[-200:])

    # Catálogo defasado no dossiê: `projeto avaliar` o relata na lista de infraestrutura
    # (sem peso; fora das seções pontuadas) e o índice e a cobertura não mudam. A conferência
    # desligada faz o caso falhar.
    r_cat = _rubrica(_dado(ctx))
    d0 = C.dossie(ctx, r_cat)
    with _trocada(CAT, "carrega", carrega_defasado):
        d1 = C.dossie(ctx, r_cat)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        C._imprime_dossie(d1)
    texto_dossie = buf.getvalue()
    g.testa("catálogo defasado: `projeto avaliar` o relata na lista de infraestrutura, com o "
            "comando que o regenera",
            any(x["id"] == "catalogo_atual"
                and x["comando"] == "projeto gerar --catalogo"
                for x in d1["infraestrutura"])
            and "CONFERÊNCIAS DE INFRAESTRUTURA" in texto_dossie
            and "projeto gerar --catalogo" in texto_dossie,
            f"{d1['infraestrutura']} {texto_dossie[-300:]}")
    g.testa("catálogo defasado: o índice e a cobertura do dossiê não mudam por causa da "
            "conferência de infraestrutura",
            d1["indice_global"] == d0["indice_global"]
            and d1["cobertura"] == d0["cobertura"]
            and not any(c["verificacao"] == "catalogo_atual"
                        for s in d1["secoes"] for c in s["criterios"]),
            f"{d0['indice_global']}×{d1['indice_global']} "
            f"{d0['cobertura']}×{d1['cobertura']}")
    with _trocada(CAT, "carrega", carrega_defasado), _trocada(R, "CHECKS", desligada):
        d2 = C.dossie(ctx, r_cat)
    g.testa("catálogo defasado: com a conferência desligada, o caso do dossiê falharia (não "
            "lista por infraestrutura)",
            not any(x["id"] == "catalogo_atual" for x in d2["infraestrutura"]),
            f"{d2['infraestrutura']}")

    # As degradações partem do estado já coletado e recalculam só a parte afetada; a
    # coleta completa não se repete. A contagem prova o reúso.
    coletas_degradacao = []
    original_coletar = S.coletar

    def conta_degradacao(*a, **k):
        coletas_degradacao.append(1)
        return original_coletar(*a, **k)

    # Rubrica ausente: só o mapa depende da rubrica; o resto do estado é o já coletado.
    with _trocada(S, "coletar", conta_degradacao):
        ctx2 = ctx.com_avaliacao("")
        mapa2 = S.mapa(ctx2, ctx2.protocolo(), art=s["artefatos"], execs=s["execucoes"],
                       mets=s["metricas"], checagens=s["checagens"])
        s2 = dict(s, mapa=mapa2)
        g.testa("sem rubrica, o panorama continua e o mapa mínimo não inventa arestas",
                s2["mapa"].get("configurado") is False
                and not s2["mapa"].get("arestas")
                and s2["mapa"].get("artefatos"), f"{s2['mapa'].get('motivo')}")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            C._imprime_panorama(s2)
        g.testa("rubrica ausente sai como não configurada no painel",
                "não configurada" in buf.getvalue(), f"{buf.getvalue()[-160:]!r}")

    # Com a degradação desligada, a ausência interrompe: o caso falha sem a regra.
    try:
        S.coletar(ctx2, ligada=False)
        interrompeu = False
    except DadosInvalidos:
        interrompeu = True
    g.testa("com a degradação desligada, a ausência interrompe a visão", interrompeu)

    # Exportação/registro ausente: recalculam-se as execuções e as métricas afetadas.
    cfg = ctx.config
    dado = cfg.com("execucao.buscas", str(dados / "nao_existe" / "{sigla}"))
    cfg2 = Configuracao(dado, cfg.arquivo)
    with _trocada(S, "coletar", conta_degradacao):
        ctx3 = ctx.com_config(cfg2)
        s3 = dict(s, execucoes=S.execucoes(ctx3, ctx3.protocolo()),
                  metricas=S.metricas(ctx3))
        g.testa("registro ausente degrada a visão, sem interromper",
                s3["execucoes"]["estado"] == "ausente"
                and any(m["estado"] == "não medido" for m in s3["metricas"]),
                f"{s3['execucoes']['estado']}")

    # Exportação ausente: a execução continua listada, com o cache marcado. As pastas das
    # bases vêm do cenário sintético, com o registro das execuções e sem o cache.
    from .busca import _cenario_sintetico                         # noqa: PLC0415
    with tempfile.TemporaryDirectory() as pasta:
        cx, _ = _cenario_sintetico(ctx, pathlib.Path(pasta) / "bases", com_cache=False)
        cfg_cache = Configuracao(
            cx.config.com("temporarios.execucoes",
                          str(cx.config.caminho("temporarios.pasta") / "cache")),
            cx.config.arquivo)
        with _trocada(S, "coletar", conta_degradacao):
            ctx4 = cx.com_config(cfg_cache)
            s4 = dict(s, execucoes=S.execucoes(ctx4, ctx4.protocolo()),
                      metricas=S.metricas(ctx4))
    itens_cache = s4["execucoes"]["itens"]
    g.testa("exportação ausente sai como cache ausente",
            bool(itens_cache) and all(x["cache"] == "ausente" for x in itens_cache),
            f"{[(x['id'], x['cache']) for x in itens_cache[:3]]}")

    # 4.1: as views contam e listam só a versão ativa de cada par.
    from ..busca import registro as RG                               # noqa: PLC0415
    with tempfile.TemporaryDirectory() as pasta:
        base = ctx.protocolo()["bases"][0]
        bd, sigla = base["id"], base["sigla"]
        expr = ctx.protocolo()["expressao_geral"]
        reg = pathlib.Path(pasta) / sigla / "execucoes.toml"

        def entrada(ident, quando, estado):
            return {"id": ident, "identificador": f"id{ident}", "expressao": expr,
                    "texto": "T", "filtros": {}, "data_hora": quando, "retorno": 1,
                    "registros_lidos": 1, "colecao_zotero": "COL",
                    "duplicatas_removidas": 0, "duplicatas": [], "status": "valida",
                    "estado": estado}
        reg.parent.mkdir(parents=True, exist_ok=True)
        reg.write_text(texto_do_registro([
            entrada("EXVELHA", "2026-01-01T10:00", "vencido"),
            entrada("EXNOVA", "2026-01-04T10:00", "ativa")]), encoding="utf-8")
        ctx5 = ctx.com_config(Configuracao(
            ctx.config.com("execucao.buscas", str(pathlib.Path(pasta) / "{sigla}")),
            ctx.config.arquivo))
        vistas = S.execucoes(ctx5, ctx5.protocolo())
        g.testa("panorama conta e lista só a versão ativa do par",
                [x["id"] for x in vistas["itens"]] == ["EXNOVA"]
                and vistas["por_base"][sigla]["execucoes"] == 1,
                f"{[x['id'] for x in vistas['itens']]} {vistas['por_base']}")
        antes_va = RG.versao_ativa
        RG.versao_ativa = lambda cs: (list(cs), [], [], {})
        try:
            todas = S.execucoes(ctx5, ctx5.protocolo())
        finally:
            RG.versao_ativa = antes_va
        g.testa("sem a seleção da versão ativa, o panorama listaria as duas (o caso "
                "falharia)", [x["id"] for x in todas["itens"]] == ["EXVELHA", "EXNOVA"],
                f"{[x['id'] for x in todas['itens']]}")

    # Identificados do panorama iguais aos de `corpus contar` (spec `panorama-do-projeto`,
    # "Autoteste da contagem"): lotes da executada com retorno repetido; a conta é a soma dos
    # `registros_lidos`, não a do retorno declarado de cada lote.
    from ..auditoria_corpus import contagem as CT                    # noqa: PLC0415
    from ..busca import Busca                                         # noqa: PLC0415
    with tempfile.TemporaryDirectory() as pasta:
        base = ctx.protocolo()["bases"][0]
        sigla = base["sigla"]
        expr = ctx.protocolo()["expressao_geral"]
        retorno, lidos = 4798, [600, 700, 800, 900, 1798]
        reg = pathlib.Path(pasta) / sigla / "execucoes.toml"
        reg.parent.mkdir(parents=True, exist_ok=True)
        reg.write_text(texto_do_registro([
            {"id": f"LOTE{i}", "identificador": f"identL{i}", "expressao": expr,
             "texto": "T", "filtros": {}, "data_hora": "2026-01-01T10:00",
             "retorno": retorno, "registros_lidos": n, "colecao_zotero": "COL",
             "duplicatas_removidas": 0, "duplicatas": [], "status": "valida",
             "estado": "ativa"}
            for i, n in enumerate(lidos)]), encoding="utf-8")
        ctx6 = ctx.com_config(Configuracao(
            ctx.config.com("execucao.buscas", str(pathlib.Path(pasta) / "{sigla}")),
            ctx.config.arquivo))
        b6 = Busca(ctx6, com_zotero=False)
        identificacao = CT._identificacao(b6)
        por_base = S.execucoes(ctx6, ctx6.protocolo())["por_base"]
        lote = next(x for x in identificacao["por_base"] if x["base"] == sigla)
        g.testa("identificados do panorama iguais aos de `corpus contar`: soma dos "
                "registros_lidos dos lotes ativos da executada",
                por_base[sigla]["identificados"] == identificacao["total_registros_lidos"] == 4798
                and lote["execucoes"] == len(lidos) == 5,
                f"{por_base} {identificacao}")

        m_cont = R._medida_contagens(ctx6)
        g.testa("métrica contagens_busca: identificados iguais aos do panorama e de "
                "`corpus contar` (lote a lote, soma dos registros_lidos)",
                m_cont.valor[sigla]["identificados"] == 4798
                and m_cont.valor[sigla]["identificados"] == por_base[sigla]["identificados"]
                and m_cont.valor[sigla]["unicos"] == 4798,
                f"{m_cont.valor} {m_cont.detalhe}")

        def ident_pelo_retorno(b):
            """A conta antiga: o retorno declarado de cada lote, em vez dos lidos."""
            from ..busca.registro import versao_ativa                # noqa: PLC0415
            ativas, _, _, _ = versao_ativa(b.registro.consultas())
            por_base = {}
            for c in ativas:
                if c.get("expressao") != b.geral:
                    continue
                k = por_base.setdefault(c["base"], {"base": c["base"], "execucoes": 0,
                                                    "registros_lidos": 0,
                                                    "duplicatas_removidas": 0})
                k["execucoes"] += 1
                k["registros_lidos"] += int(c.get("retorno_declarado") or 0)
                k["duplicatas_removidas"] += int(c.get("duplicatas_removidas") or 0)
            total = sum(x["registros_lidos"] for x in por_base.values())
            return {"por_base": list(por_base.values()),
                    "total_registros_lidos": total,
                    "duplicatas_removidas": 0,
                    "identificacao_depurada": total}
        antes_ident = CT._identificacao
        try:
            CT._identificacao = ident_pelo_retorno
            com_retorno = S.execucoes(ctx6, ctx6.protocolo())["por_base"]
            m_com_retorno = R._medida_contagens(ctx6)
        finally:
            CT._identificacao = antes_ident
        g.testa("com a soma do retorno de cada lote (5×4798), o panorama e a métrica "
                "divergiriam e o caso falharia",
                com_retorno[sigla]["identificados"] == 5 * retorno
                and com_retorno[sigla]["identificados"] != 4798
                and m_com_retorno.valor[sigla]["identificados"] == 5 * retorno
                and m_com_retorno.valor[sigla]["identificados"] != 4798,
                f"{com_retorno} {m_com_retorno.valor}")

    g.testa("as degradações recalculam só a parte afetada, sem nova coleta completa",
            not coletas_degradacao, f"{len(coletas_degradacao)} coletas completas")

    # Fidelidade sem execução direta: o critério sai `sem dado`, e o motivo declara a causa
    # (a spec exige o motivo do indicador, não um "sem dado" mudo).
    from .busca import _cenario_sintetico, _texto_vigente, entrada_do_registro  # noqa: PLC0415
    from ..busca import Busca, indicadores as INDC                       # noqa: PLC0415
    from ..busca.indicadores import _expr_calibracao, calcula            # noqa: PLC0415
    from . import sinteticos                                             # noqa: PLC0415
    from .fontes import com_registro                                     # noqa: PLC0415
    with tempfile.TemporaryDirectory() as pasta_fid:
        fid_cx, fid_bx = _cenario_sintetico(ctx, pathlib.Path(pasta_fid) / "bases",
                                            com_cache=True)
        try:
            R._medida_fidelidade(fid_cx)
            motivo_sem_direta = "medido"
        except R.SemDado as e:
            motivo_sem_direta = str(e)
        g.testa("fidelidade sem execução direta sai sem dado, com o motivo declarado",
                motivo_sem_direta
                == "nenhuma execução direta de expressão de conferência registrada",
                repr(motivo_sem_direta))

        # Diretas da WoS com a exportação fora do cache: o critério nomeia as exportações
        # ausentes — nunca "nenhuma execução direta registrada", que é a outra causa.
        fid_calibracao = _expr_calibracao(fid_bx)
        fid_exprs = sorted(fid_bx.derivaveis
                           - ({fid_calibracao} if fid_calibracao else set()))
        fid_prim = fid_cx.protocolo()["bases"][0]
        fid_bd, fid_sigla = fid_prim["id"], fid_prim["sigla"]
        fid_bases, _ = sinteticos.registro(fid_cx)
        fid_colecao = fid_cx.config.valor("zotero.search_collection")
        fid_registro = {"bases": copy.deepcopy(fid_bases)}
        for expr in fid_exprs:
            fid_registro["bases"][fid_bd]["execucoes"].append(entrada_do_registro(
                f"DIR-{expr}", sinteticos.QUANDO_ATIVA, estado="ativa", lidos=1,
                expressao=expr, colecao=fid_colecao,
                texto=_texto_vigente(fid_cx, fid_sigla, expr),
                identificador=f"dir-{fid_sigla}-{expr}"))
        fid_mod = com_registro(fid_cx, fid_registro)
        # O Zotero não responde (FonteExterna simulada no download da coleção): a baixa das
        # diretas sem cópia falha no ponto único, a falta fica guardada no contexto e a
        # ausente fica indisponível — a defasagem "ausente no cache" nasce e o indicador sai
        # sem valor, nomeando as execuções diretas e o comando que reobtém a exportação.
        cliente_fid = fid_mod.integracoes.zotero()
        risco_anterior = cliente_fid.falhar_ris
        cliente_fid.falhar_ris = True
        try:
            fid_regs = calcula(Busca(fid_mod), apenas=["fidelidade"])
            fid_diretas = [r for r in fid_regs
                           if r["indicador"] == "fidelidade" and r["base"] == fid_sigla]
            fid_motivos = "; ".join(r["motivo"] for r in fid_diretas)
            g.testa("exportação fora do cache: fidelidade sai não medido nomeando as exportações",
                    len(fid_diretas) == len(fid_exprs)
                    and all(r["estado"] == "nao_medido" and r["valor"] is None
                            for r in fid_diretas)
                    and "ausente no cache" in fid_motivos
                    and all(f"DIR-{e}" in fid_motivos for e in fid_exprs),
                    fid_motivos[-200:])
            try:
                R._medida_fidelidade(fid_mod)
                motivo_criterio = "medido"
            except R.SemDado as e:
                motivo_criterio = str(e)
            g.testa("o critério de fidelidade sai sem dado nomeando as exportações ausentes",
                    "ausente no cache" in motivo_criterio
                    and all(f"DIR-{e}" in motivo_criterio for e in fid_exprs)
                    and "buscas obter" in motivo_criterio
                    and "nenhuma execução direta" not in motivo_criterio,
                    repr(motivo_criterio))
        finally:
            cliente_fid.falhar_ris = risco_anterior

        # Prova da regra: com a guarda do cache desligada, o motivo volta ao defeito antigo
        # ("Nenhum registro lido da execução direta."), sem nomear as exportações. Sem a guarda
        # a leitura segue pelo ponto único: a consulta sem cópia pede a exportação ao Zotero, e
        # a falha de download simulada (FonteExterna) deixa a cópia indisponível.
        fid_guarda = INDC._sem_exportacao
        INDC._sem_exportacao = lambda *a, **k: None
        cliente_fid.falhar_ris = True
        try:
            fid_sem_guarda = calcula(Busca(fid_mod), apenas=["fidelidade"])
        finally:
            INDC._sem_exportacao = fid_guarda
            cliente_fid.falhar_ris = risco_anterior
        fid_motivo_sem_guarda = "; ".join(
            r["motivo"] for r in fid_sem_guarda
            if r["indicador"] == "fidelidade" and r["base"] == fid_sigla)
        g.testa("sem a guarda do cache, o motivo não nomeia as exportações (prova da regra)",
                "ausente no cache" not in fid_motivo_sem_guarda
                and "Nenhum registro lido" in fid_motivo_sem_guarda,
                fid_motivo_sem_guarda[-160:])

    # Etapa não representada por artefato: remete ao IO 2, sem inventar contagem.
    pp = S.proximo_passo("M3/E3", [], None, {"itens": []}, [])
    g.testa("etapa não representada remete ao IO 2",
            pp["sugestao"] == "registrar no IO 2" and "IO 2" in pp["texto"], f"{pp}")

    # Etapa indeterminada: o próximo passo lista alternativas e não escolhe.
    pp = S.proximo_passo(
        "indeterminada",
        [{"etapa": "M3/E3", "presente": True}, {"etapa": "M3/E4", "presente": True}],
        True, {"itens": []}, [])
    g.testa("etapa indeterminada não escolhe próximo passo",
            pp["sugestao"] is None and pp["alternativas"] == ["M3/E3", "M3/E4"],
            f"{pp}")

    # Etapa com evidência salta o prerrequisito: indeterminada.
    itens = [{"etapa": "M3/E1", "artefato": "protocolo", "presente": True},
             {"etapa": "M3/E4", "artefato": "extracao", "presente": True}]
    et, evid, conflito = E.infere(itens)
    g.testa("evidência de extração sem seleção sai indeterminada",
            et == "indeterminada" and conflito, f"{et} {conflito}")

    # Cobertura estrutural: toda chave das quatro seções de caminho aparece, e o template
    # de {sigla} é expandido por base.
    from .. import config as _config                               # noqa: PLC0415
    chaves = {c for secao in ("protocolo", "gestao", "execucao", "temporarios", "saidas")
              for c in _config.folhas(secao)}
    vistas = {x["chave"] for x in s["artefatos"]}
    g.testa("toda chave de caminho aparece no panorama", chaves <= vistas,
            f"faltam {sorted(chaves - vistas)}")
    bases = [b["sigla"] for b in ctx.protocolo()["bases"]]
    pastas = [x for x in s["artefatos"] if x["chave"] == "execucao.buscas"]
    esperados = {f"{ctx.config.busca(b)}/{n}" for b in bases for n in A.NOMES_DA_PASTA}
    g.testa("template {sigla} expandido: os arquivos da pasta de cada base",
            {x["caminho"] for x in pastas} == esperados,
            f"{len(pastas)} itens para {len(bases)} bases; "
            f"faltam {sorted(esperados - {x['caminho'] for x in pastas})[:2]}")

    # As views são recortes do mesmo estado, e cada uma traz o seu conteúdo declarado.
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        C._imprime_mapa(s["mapa"])
    texto = buf.getvalue()
    g.testa("view --mapa mostra a cadeia e o estado dos componentes",
            "FCT" in texto and "→" in texto and "ok" in texto, f"{texto[:200]!r}")

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        C._imprime_etapas(s)
    texto = buf.getvalue()
    g.testa("view --etapas mostra a evidência de M1 e M3/E1",
            "M1" in texto and ctx.config.valor("gestao.plano.escopo") in texto
            and "M3/E1" in texto,
            f"{texto[:300]!r}")

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        C._imprime_fluxo(s)
    texto = buf.getvalue()
    g.testa("view --fluxo marca a triagem não registrada",
            "triagem" in texto and "não registrada" in texto, f"{texto[:200]!r}")

    # W3: chave nova entra no esquema em memória e tem de aparecer no panorama.
    import copy
    original_esquema = _config.ESQUEMA
    _config.ESQUEMA = {**original_esquema,
                       "protocolo": (*original_esquema["protocolo"], "nova_chave")}
    try:
        dado_novo = copy.deepcopy(ctx.config.dado)
        dado_novo["protocolo"]["nova_chave"] = (
            f"{ctx.config.valor('protocolo.pasta')}/nao_existe_nova_chave.md")
        cfg_novo = Configuracao(dado_novo, ctx.config.arquivo)
        s_novo = S.coletar(ctx.com_config(cfg_novo))
        g.testa("chave nova aparece no panorama",
                any(x["chave"] == "protocolo.nova_chave"
                    for x in s_novo["artefatos"]),
                f"{[x['chave'] for x in s_novo['artefatos'] if 'nova' in x['chave']]}")
    finally:
        _config.ESQUEMA = original_esquema

    # W3: estado mínimo (config.toml e protocolo), sem os demais artefatos.
    from . import temporarios_em                                  # noqa: PLC0415
    base = pathlib.Path(tempfile.mkdtemp())
    dado_min = copy.deepcopy(ctx.config.dado)
    temporarios_em(dado_min, base / "tmp")
    # Fora do repositório: a configuração só aceita pasta de temporários dentro dele se o
    # `.gitignore` a lista como linha própria.
    marcas = ("{sigla}", "{base}", "{expressao}")
    # Toda folha de caminho das três entidades, inclusive as do plano, fica ausente, menos os
    # arquivos do protocolo de busca e a avaliação, que o estado mínimo mantém.
    # As pastas das entidades ficam as do projeto (são fechadas); a chave aponta para um nome
    # que não existe dentro dela.
    for entidade in _config.ENTIDADES:
        for completa in _config.folhas(entidade):
            if completa in {f"protocolo.{c}" for c in _config.CHAVES_DO_PROTOCOLO} \
                    or completa == "gestao.avaliacao" \
                    or completa.endswith(".pasta"):
                continue
            *pai, chave = completa.split(".")
            alvo = dado_min
            for p in pai:
                alvo = alvo[p]
            if isinstance(alvo[chave], str):
                sufixo = "".join(m for m in marcas if m in alvo[chave])
                nome = completa.replace(".", "_")
                alvo[chave] = f"{dado_min[entidade]['pasta']}/ausente_{nome}" + sufixo
    cfg_min = Configuracao(dado_min, ctx.config.arquivo)
    s_min = S.coletar(ctx.com_config(cfg_min))
    g.testa("estado mínimo continua e lista o que falta",
            bool(s_min["etapa"]["id"])
            and any(a["estado"] != "presente" for a in s_min["artefatos"])
            and any(m["estado"] == "não medido" for m in s_min["metricas"]),
            f"etapa={s_min['etapa']['id']} "
            f"ausentes={sum(1 for a in s_min['artefatos'] if a['estado'] != 'presente')}")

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


def validacao_agregada(ctx, g):
    """Validação agregada e relato orientado ao conserto, sobre guia em memória e com
    executores de código fixo — sem subprocesso, sem rede e sem gravar arquivo."""
    import contextlib
    import io
    import json
    import types

    from .. import catalogo as CAT
    from .. import tabela_de_comandos as T
    from ..avaliacao import agregada as AG
    from ..saida import em_resumo, em_verboso

    texto = """## Conferências transversais

| Comando | Quando executar | O que relata | Na validação agregada |
| --- | --- | --- | --- |
| `protocolo validar` | após alterar o protocolo | problemas de coerência | conferência |
| `termos validar --sem-consulta` | ao revisar o controle terminológico, antes de corrigir o que aponta | consistência do quadro | conferência |
| `termos padronizar` | quando `termos validar` aponta, no Bloco 1, repetição a corrigir | trocas que aplicaria | não — conserto apontado por `termos validar` |
| `termos validar --versao` | quando `termos validar --versao` aponta parecer a dar sobre candidato | instrumento e termo encontrado | não — conserto apontado por `termos validar --versao` |
| `termos buscar` | quando `termos validar` aponta termo aguardando consulta | busca nos instrumentos | não — consulta fonte externa |
| `projeto validar --autoteste` | após alterar o código, a configuração ou a gramática | se cada conferência reprova os defeitos | conferência |
| `projeto mostrar --falhas` | ao retomar a revisão, para ver só o que exige ação | o que exige ação | leitura |
| `sementes sincronizar` | ao sincronizar as sementes com o Zotero | plano por semente e por item | leitura |
| `projeto validar --tudo` | ao revisar o projeto inteiro | validação agregada | não — é a própria validação agregada |
"""
    ap, _ = T.parser()
    grupos, comandos = CAT.arvore(ap)
    entradas = CAT.Entradas(textos={}, skills={}, grupos=grupos, comandos=comandos)
    guia = CAT.le_guia(texto, grupos, comandos, "[guia] conferencias")
    linhas = guia.linhas

    def opcoes(**kw):
        base = dict(tudo=True, copia=False, json=False, sem_autoteste=False)
        base.update(kw)
        return types.SimpleNamespace(**base)

    def executor(retornos, chamadas):
        def roda(argv):
            chamadas.append(tuple(argv))
            chave = tuple(x for x in argv if x not in ("--copia", "--json"))
            valor = retornos.get(chave, (Saida.OK, f"saída de {' '.join(chave)}", "", 0.5))
            if len(valor) == 3:
                codigo, saida, segundos = valor
                erro = ""
            else:
                codigo, saida, erro, segundos = valor
            return codigo, saida, erro, segundos
        return roda

    # Ordem de execução, recusa das linhas `não`, e repasse de --copia/--json pelo parser.
    chamadas = []
    r = AG.executa(linhas, opcoes(copia=True, json=True), entradas,
                   executor=executor({}, chamadas))
    ordem = [e.citacao for e in r.executadas]
    g.testa("validação agregada executa na ordem da tabela só as linhas executáveis",
            ordem == ["protocolo validar", "termos validar --sem-consulta",
                      "projeto validar --autoteste", "projeto mostrar --falhas",
                      "sementes sincronizar"],
            f"{ordem}")
    recusadas = {x.citacao: x.razao for x in r.recusadas}
    g.testa("linha `não` não roda e é listada com a razão",
            not any(cit.startswith(("termos padronizar", "termos buscar",
                                    "termos validar --versao", "projeto validar --tudo"))
                    for cit in ordem)
            and recusadas.get("termos buscar") == "consulta fonte externa"
            and recusadas.get("termos padronizar") == "conserto apontado por `termos validar`"
            and recusadas.get("projeto validar --tudo") == "é a própria validação agregada",
            f"{recusadas}")
    por_argv = {e.citacao: e.argv for e in r.executadas}
    g.testa("--copia e --json seguem só para a citação que os aceita",
            "--copia" in por_argv["protocolo validar"]
            and "--json" in por_argv["protocolo validar"]
            and "--copia" in por_argv["termos validar --sem-consulta"]
            and "--json" in por_argv["projeto mostrar --falhas"]
            and "--copia" not in por_argv["sementes sincronizar"]
            and "--json" not in por_argv["sementes sincronizar"], f"{por_argv}")
    op_json = opcoes(json=True)
    plano = AG._argv(CAT.citacao("projeto gerar --plano", grupos, comandos), op_json, comandos)
    catalogo = AG._argv(CAT.citacao("projeto gerar --catalogo", grupos, comandos), op_json,
                        comandos)
    g.testa("--json só é acrescentado quando aceito com o atributo já presente na citação",
            "--json" not in plano and "--json" in catalogo, f"{plano} / {catalogo}")
    chamadas = []
    r_verboso = AG.executa(linhas, opcoes(verbose=True), entradas,
                           executor=executor({}, chamadas))
    g.testa("com `--verbose`, as citações herdam o modo do comando; sem ele, não",
            r_verboso.executadas
            and all("--verbose" in e.argv for e in r_verboso.executadas)
            and not any("--verbose" in argv for argv in por_argv.values()),
            f"{[e.argv for e in r_verboso.executadas]} / {por_argv}")
    g.testa("sem pulo, todas as executadas aprovadas terminam OK",
            r.codigo == Saida.OK and len(r.aprovadas) == 5 and not r.puladas,
            r.codigo.name)

    # Reprovação e fonte externa: nada interrompe as demais; vale o código mais grave.
    chamadas = []
    retornos = {
        ("protocolo", "validar"): (Saida.FONTE_EXTERNA, "Zotero fechado", 1.0),
        ("termos", "validar", "--sem-consulta"): (Saida.REPROVADO, "linha 1", 2.0),
    }
    r2 = AG.executa(linhas, opcoes(copia=True), entradas,
                    executor=executor(retornos, chamadas))
    g.testa("reprovação não interrompe as demais citações e o código é o mais grave",
            [e.citacao for e in r2.executadas] == ordem
            and r2.executadas[-1].citacao == "sementes sincronizar"
            and r2.codigo == Saida.FONTE_EXTERNA, f"{r2.codigo.name}")

    # Pulo do autoteste: PARCIAL se nada reprova.
    chamadas = []
    r3 = AG.executa(linhas, opcoes(sem_autoteste=True), entradas,
                    executor=executor({}, chamadas))
    g.testa("--sem-autoteste pula a linha do autoteste e termina PARCIAL",
            [e.citacao for e in r3.executadas] == [
                "protocolo validar", "termos validar --sem-consulta",
                "projeto mostrar --falhas", "sementes sincronizar"]
            and [p.citacao for p in r3.puladas] == ["projeto validar --autoteste"]
            and "--sem-autoteste" in r3.puladas[0].razao
            and r3.codigo == Saida.PARCIAL,
            f"{[e.citacao for e in r3.executadas]} {r3.codigo.name}")
    original = AG._codigo_agregado
    AG._codigo_agregado = lambda ex, pu: Saida.OK if all(
        e.codigo == Saida.OK for e in ex) else AG.mais_grave(*(e.codigo for e in ex))
    try:
        quebrado = AG.executa(linhas, opcoes(sem_autoteste=True), entradas,
                              executor=executor({}, []))
    finally:
        AG._codigo_agregado = original
    g.testa("se `--sem-autoteste` terminasse OK, o caso falharia",
            quebrado.codigo == Saida.OK and quebrado.codigo != Saida.PARCIAL,
            quebrado.codigo.name)

    # Relato orientado ao conserto, nas cinco partes e com o conserto casado por caminho e
    # atributo.
    saida_reprov = ("primeira linha da reprovação\n"
                    + "\n".join(bloco_acoes(["corrigir o termo indicado"]))
                    + "\núltima linha")
    retornos = {
        ("protocolo", "validar"): (Saida.OK, "saida de protocolo aprovada", 0.5),
        ("termos", "validar", "--sem-consulta"): (Saida.REPROVADO, saida_reprov, 1.5),
        ("projeto", "mostrar", "--falhas"): (Saida.OK, "saida da leitura falhas", 0.2),
        ("sementes", "sincronizar"): (Saida.OK, "saida da leitura sincronizar", 0.3),
    }
    r4 = AG.executa(linhas, opcoes(sem_autoteste=True), entradas,
                    executor=executor(retornos, []))
    with em_verboso(True):
        txt = AG.relato(r4)
    with em_verboso(False):
        txt_enxuto = AG.relato(r4)
    partes = ("CITAÇÕES", "REPROVAÇÕES", "SAÍDAS DE LEITURA", "NÃO EXECUTADAS")
    g.testa("relato traz as seções na ordem no modo verboso",
            all(p in txt for p in partes)
            and [txt.index(p) for p in partes] == sorted(txt.index(p) for p in partes),
            f"{[p for p in partes if p not in txt]}")
    g.testa("tabela das citações só sai com --verbose; enxuto mantém as seções de saída",
            "CITAÇÕES" in txt and "| Citação |" in txt
            and "CITAÇÕES" not in txt_enxuto and "| Citação |" not in txt_enxuto
            and "REPROVAÇÕES" in txt_enxuto and "NÃO EXECUTADAS" in txt_enxuto,
            f"enxuto={txt_enxuto[:300]!r}")
    g.testa("tabela traz código e tempo das executadas e a linha pulada",
            "| `termos validar --sem-consulta` | conferência | 1 REPROVADO | 1.50 s |" in txt
            and "| `projeto validar --autoteste` | conferência | pulada | — |" in txt,
            txt[:400])
    g.testa("ações corretivas ficam entre o título do código e a saída integral",
            "### 1 REPROVADO — `termos validar --sem-consulta`" in txt
            and txt.index("### 1 REPROVADO") < txt.index("Ações corretivas:")
            < txt.index("  - corrigir o termo indicado") < txt.index("Saída:")
            < txt.index("    primeira linha da reprovação")
            and "Orientação: seguir a orientação da própria saída" not in txt,
            txt[txt.find("### 1 REPROVADO"):][:500])
    g.testa("saída da reprovação sai integral e com recuo",
            "    primeira linha da reprovação" in txt
            and "      - corrigir o termo indicado" in txt
            and "    última linha" in txt,
            txt[:900])
    g.testa("reprovação traz as ações corretivas e o comando para repetir",
            "corrigir o termo indicado" in txt
            and "Repetir: `python3 -m rsl termos validar --sem-consulta`" in txt, "")
    g.testa("conserto vem da coluna 'Quando executar', casando por caminho e atributo",
            "`termos padronizar` — quando `termos validar` aponta, no Bloco 1" in txt
            and "quando `termos validar --versao` aponta parecer a dar" not in txt,
            txt[-800:])
    g.testa("saída de linha `leitura` aparece; saída de conferência aprovada não",
            "saida da leitura falhas" in txt
            and "saida da leitura sincronizar" in txt
            and "saida de protocolo aprovada" not in txt, "")
    g.testa("linhas `não` e puladas aparecem com a razão",
            "`termos buscar` — não — consulta fonte externa" in txt
            and "`projeto validar --autoteste` — pulada por `--sem-autoteste`" in txt, "")

    # Reprovações ordenadas da mais grave para a menos grave, com orientação de FONTE_EXTERNA.
    retornos = {
        ("protocolo", "validar"): (Saida.FONTE_EXTERNA, "Zotero fechado", 1.0),
        ("termos", "validar", "--sem-consulta"): (Saida.REPROVADO, "problema de termo", 2.0),
    }
    r5 = AG.executa(linhas, opcoes(sem_autoteste=True), entradas,
                    executor=executor(retornos, []))
    t5 = AG.relato(r5)
    g.testa("reprovações saem da mais grave para a menos grave",
            "### 7 FONTE_EXTERNA — `protocolo validar`" in t5
            and "### 1 REPROVADO — `termos validar --sem-consulta`" in t5
            and t5.index("### 7 FONTE_EXTERNA") < t5.index("### 1 REPROVADO"), "")
    g.testa("orientação de FONTE_EXTERNA manda abrir o Zotero ou repetir com --copia",
            "abrir o Zotero" in t5 and "com `--copia`" in t5
            and "nunca repetir automaticamente" in t5, "")
    sec_protocolo, sec_termos = t5.split(
        "### 1 REPROVADO — `termos validar --sem-consulta`", 1)
    g.testa("`Conserto pelo guia` só aparece quando há linha do guia que cita a citação",
            "Conserto pelo guia:" in txt
            and "Conserto pelo guia:" not in sec_protocolo,
            sec_protocolo[-300:])
    g.testa("citação REPROVADO sem bloco de ações recebe o aviso de ação não declarada",
            f"Ações corretivas:\n  - {ACAO_NAO_DECLARADA}" in sec_termos
            and AG.acoes_reunidas(r5) == [
                (AG.orientacao(Saida.FONTE_EXTERNA), ["protocolo validar"]),
                (ACAO_NAO_DECLARADA, ["termos validar --sem-consulta"])],
            f"{sec_termos[:400]!r} {AG.acoes_reunidas(r5)}")
    ret_dados = {("protocolo", "validar"): (Saida.DADOS, "arquivo ausente", 0.3)}
    r_dados = AG.executa(linhas, opcoes(sem_autoteste=True), entradas,
                         executor=executor(ret_dados, []))
    g.testa("citação DADOS entra no bloco final de ações, com a sua citação",
            AG.acoes_reunidas(r_dados) == [
                (AG.orientacao(Saida.DADOS), ["protocolo validar"])],
            f"{AG.acoes_reunidas(r_dados)}")

    # Documento JSON: saída como documento quando a citação aceita --json; senão texto.
    acao_do_json = "ação do stderr do JSON"
    ret_json = {
        ("protocolo", "validar"): (Saida.REPROVADO,
                                   '{"problemas": ["x"], "codigo": 1}', "", 1.2),
        ("termos", "validar", "--sem-consulta"): (
            Saida.REPROVADO,
            '{"saida": ["x"], "codigo": 1}',
            "\n".join(bloco_acoes([acao_do_json])), 1.2),
        ("projeto", "mostrar", "--falhas"): (Saida.OK, '{"falhas": []}', "", 0.1),
        ("sementes", "sincronizar"): (
            Saida.REPROVADO,
            "texto puro das sementes\n" + "\n".join(
                bloco_acoes(["ação textual das sementes"])), "", 0.2),
    }
    rj = AG.executa(linhas, opcoes(copia=True, json=True, sem_autoteste=True),
                    entradas, executor=executor(ret_json, []))
    doc = AG.documento(rj)
    por_cit = {x["citacao"]: x for x in doc["executadas"]}
    try:
        ida_e_volta = json.loads(json.dumps(doc)) == doc
    except (TypeError, ValueError):
        ida_e_volta = False
    g.testa("documento JSON traz citação, código, tempo, ações e saída (documento quando há "
            "--json)",
            set(doc) >= {"executadas", "puladas", "recusadas", "codigo"}
            and doc["codigo"] == int(rj.codigo) == int(Saida.REPROVADO)
            and all({"citacao", "codigo", "segundos", "saida", "acoes"} <= set(x)
                    for x in doc["executadas"])
            and por_cit["protocolo validar"]["saida"] == {"problemas": ["x"], "codigo": 1}
            and por_cit["protocolo validar"]["acoes"] == [ACAO_NAO_DECLARADA]
            and por_cit["termos validar --sem-consulta"]["saida"] == {
                "saida": ["x"], "codigo": 1}
            and por_cit["termos validar --sem-consulta"]["acoes"] == [acao_do_json]
            and por_cit["sementes sincronizar"]["saida"].startswith(
                "texto puro das sementes")
            and por_cit["sementes sincronizar"]["acoes"] == ["ação textual das sementes"]
            and [p["citacao"] for p in doc["puladas"]] == ["projeto validar --autoteste"]
            and "termos buscar" in {x["citacao"] for x in doc["recusadas"]}
            and ida_e_volta, f"{doc}")

    # Ações corretivas no bloco do próprio `validar --tudo`, inclusive a comum a duas
    # citações, e nos itens do JSON.
    comum = "executar `python3 -m rsl projeto validar --dependencias`"
    acao_prot = "corrigir o protocolo e repetir `python3 -m rsl protocolo validar`"
    acao_term = "corrigir o termo e repetir `python3 -m rsl termos validar --sem-consulta`"
    ret_acoes = {
        ("protocolo", "validar"): (
            Saida.REPROVADO,
            "protocolo:\n" + "\n".join(bloco_acoes([comum, acao_prot])), 0.5),
        ("termos", "validar", "--sem-consulta"): (
            Saida.REPROVADO,
            "termos:\n" + "\n".join(bloco_acoes([comum, acao_term])), 1.5),
    }
    ret_acoes_json = {
        ("protocolo", "validar"): (
            Saida.REPROVADO, '{"problemas": []}',
            "\n".join(bloco_acoes([comum, acao_prot])), 0.5),
        ("termos", "validar", "--sem-consulta"): (
            Saida.REPROVADO, '{"saida": []}',
            "\n".join(bloco_acoes([comum, acao_term])), 1.5),
    }
    orig_carrega, orig_le, orig_executa = CAT.carrega, CAT.le_autorais, AG.executa
    CAT.carrega = lambda _cfg: entradas
    CAT.le_autorais = lambda _e: guia
    AG.executa = lambda ls, op, ent, **kw: orig_executa(
        ls, op, ent, executor=executor(ret_acoes, []), **kw)
    try:
        with em_acoes() as coletor, em_resumo() as resumo_txt, em_verboso(False):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                cod_txt = AG.cmd_validar(ctx, opcoes(sem_autoteste=True))
        t_acoes = buf.getvalue()
        AG.executa = lambda ls, op, ent, **kw: orig_executa(
            ls, op, ent, executor=executor(ret_acoes_json, []), **kw)
        with em_acoes() as coletor_json, em_resumo() as resumo_json:
            buf_json = io.StringIO()
            with contextlib.redirect_stdout(buf_json):
                cod_json = AG.cmd_validar(ctx, opcoes(sem_autoteste=True, json=True))
        doc_acoes = json.loads(buf_json.getvalue())
    finally:
        CAT.carrega, CAT.le_autorais, AG.executa = orig_carrega, orig_le, orig_executa
    g.testa("bloco AÇÕES CORRETIVAS do validar --tudo reúne as ações das citações com código "
            "diferente de OK, sem repetição, cada uma com as citações que a pedem",
            cod_txt == Saida.REPROVADO and coletor == [
                f"{comum} (citações: `protocolo validar`, "
                f"`termos validar --sem-consulta`)",
                f"{acao_prot} (citações: `protocolo validar`)",
                f"{acao_term} (citações: `termos validar --sem-consulta`)",
            ],
            f"{coletor}")
    g.testa("resultado da validação agregada vai para o RESUMO",
            resumo_txt == [
                "validação agregada: 4 rodada(s), 2 aprovada(s), 2 reprovada(s), "
                "1 pulada(s)"]
            and doc_acoes.get("resumo") == resumo_json == resumo_txt,
            f"{resumo_txt} / {doc_acoes.get('resumo')!r}")

    ret_dados = {("protocolo", "validar"): (Saida.DADOS, "arquivo ausente", 0.3)}
    CAT.carrega = lambda _cfg: entradas
    CAT.le_autorais = lambda _e: guia
    AG.executa = lambda ls, op, ent, **kw: orig_executa(
        ls, op, ent, executor=executor(ret_dados, []), **kw)
    try:
        with em_acoes() as coletor_dados, em_resumo(), em_verboso(False):
            buf_dados = io.StringIO()
            with contextlib.redirect_stdout(buf_dados):
                cod_dados = AG.cmd_validar(ctx, opcoes(sem_autoteste=True))
        t_dados = buf_dados.getvalue()
    finally:
        CAT.carrega, CAT.le_autorais, AG.executa = orig_carrega, orig_le, orig_executa
    g.testa("citação DADOS aparece no bloco final de ações do validar --tudo, com a sua "
            "citação",
            cod_dados == Saida.DADOS and coletor_dados == [
                f"{AG.orientacao(Saida.DADOS)} (citações: `protocolo validar`)"],
            f"{coletor_dados}")
    g.testa("tabela das citações não sai na saída enxuta do validar --tudo",
            "CITAÇÕES" not in t_acoes and "| Citação |" not in t_acoes
            and "CITAÇÕES" not in t_dados and "REPROVAÇÕES" in t_acoes,
            f"{t_acoes[:300]!r}")
    secao_prot, secao_term = t_acoes.split(
        "### 1 REPROVADO — `termos validar --sem-consulta`", 1)
    g.testa("cada reprovação mostra as suas ações junto do código, inclusive a comum",
            comum in secao_prot and acao_prot in secao_prot
            and acao_term not in secao_prot
            and comum in secao_term and acao_term in secao_term
            and acao_prot not in secao_term,
            f"protocolo={secao_prot[:400]!r} termos={secao_term[:400]!r}")
    itens_json = {x["citacao"]: x for x in doc_acoes["executadas"]}
    g.testa("JSON do validar --tudo traz as ações da citação, o `resumo` e o código igual ao "
            "textual, sem `acoes` no topo",
            cod_json == cod_txt == Saida.REPROVADO
            and doc_acoes["codigo"] == int(Saida.REPROVADO)
            and itens_json["protocolo validar"]["acoes"] == [comum, acao_prot]
            and itens_json["termos validar --sem-consulta"]["acoes"] == [comum, acao_term]
            and itens_json["termos validar --sem-consulta"]["saida"] == {"saida": []}
            and "acoes" not in doc_acoes and isinstance(doc_acoes.get("resumo"), list)
            and bool(doc_acoes.get("resumo")),
            f"{doc_acoes}")
    g.testa("em --json, as ações anotadas com as citações também vão para o coletor",
            coletor_json == coletor, f"{coletor_json}")

    # Tabela fechada Saida -> orientação: todo código diferente de OK e de REPROVADO tem
    # entrada, e a falta de entrada reprova na montagem, nomeando o código.
    g.testa("todo código diferente de OK e de REPROVADO tem orientação; OK não tem",
            all(AG.orientacao(c) for c in Saida
                if c not in (Saida.OK, Saida.REPROVADO))
            and AG.orientacao(Saida.OK) == "")
    try:
        AG.orientacao(Saida.REPROVADO)
        erro_rep = ""
    except ValueError as exc:
        erro_rep = str(exc)
    g.testa("REPROVADO não tem orientação de código; as ações vêm da própria saída",
            "REPROVADO" in erro_rep and "sem orientação" in erro_rep, erro_rep)
    incompleta = {k: v for k, v in AG.ORIENTACAO.items() if k != Saida.DADOS}
    try:
        AG.confere_orientacao(incompleta)
        erro = ""
    except ValueError as exc:
        erro = str(exc)
    g.testa("tabela de orientação sem entrada para um código reprova na montagem",
            "5 DADOS" in erro, erro)
    try:
        AG.orientacao(Saida.DADOS, incompleta)
        erro2 = ""
    except ValueError as exc:
        erro2 = str(exc)
    g.testa("orientação de código sem entrada na tabela entregue reprova, nomeando-o",
            "5 DADOS" in erro2, erro2)

    # Erro de leitura do guia: termina com o código da leitura, sem executar citação.
    executou = []
    original_carrega = CAT.carrega
    original_executa = AG.executa

    nome_guia = ctx.config.valor("guia.conferencias")

    def falha_carrega(cfg):
        raise DadosInvalidos(f"{nome_guia}: ilegível")

    CAT.carrega = falha_carrega
    AG.executa = lambda *args, **kw: executou.append(True)
    try:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cod_erro = AG.cmd_validar(types.SimpleNamespace(config=ctx.config), opcoes())
        saida_erro = buf.getvalue()
    finally:
        CAT.carrega = original_carrega
        AG.executa = original_executa
    g.testa("erro de leitura do guia termina com o código da leitura, sem executar citação",
            cod_erro == Saida.DADOS and not executou
            and f"{nome_guia}: ilegível" in saida_erro,
            f"{cod_erro.name} {saida_erro!r}")
