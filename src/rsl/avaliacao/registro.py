"""Registro único das verificações e métricas que o dossiê e a cascata referenciam.

Cada id resolve para uma função que reusa o cálculo que o projeto já faz: o registro não
reimplementa conferência. As verificações de construção declaram de quais arestas são prova;
sem essa prova, a rubrica reprova e o grafo não promete garantia inexistente.
"""

import pathlib
from dataclasses import dataclass, field

from ..config import relativo


class SemDado(Exception):
    """A entrada da verificação não existe: o estado é `sem dado`, nunca aprovado."""


@dataclass
class Medida:
    """O resultado de uma métrica: valor, limiar, origem e data, lidos de onde já estão."""
    valor: object
    limiar: object = None
    origem: str = ""
    data: str = ""
    estado: str = "medido"          # medido | parcial
    detalhe: str = ""
    faixa: object = None
    direcao: str = "maior_melhor"   # maior_melhor | menor_melhor

    def como_dict(self):
        return {"valor": self.valor, "limiar": self.limiar, "origem": self.origem,
                "data": self.data, "estado": self.estado, "detalhe": self.detalhe,
                "faixa": self.faixa, "direcao": self.direcao}


@dataclass(frozen=True)
class Verificacao:
    id: str
    tipo: str                        # check | medida | manual
    descricao: str
    executa: object = None
    # callable(de, para, d=None) -> bool, para arestas de construção. `d` é o protocolo
    # lido, necessário quando a prova depende da composição das expressões.
    prova: object = None
    prova_autoteste: bool = False
    skill: str = ""

    def impoe(self, de, para, d=None):
        return bool(self.prova and self.prova(de, para, d))


# ------------------------------------------------------------------ famílias de ids
def _numero(ident):
    if not isinstance(ident, str) or len(ident) < 3:
        return None
    return ident[-1] if ident[-1].isdigit() else None


def _mesma_familia(a, fa, b, fb, exigir_mesmo_numero=True):
    """`a` é da família `fa` e `b` da família `fb`; com número, os números casam."""
    if not (isinstance(a, str) and isinstance(b, str)
            and a.startswith(fa) and b.startswith(fb)):
        return False
    na, nb = _numero(a) if a != fa else None, _numero(b) if b != fb else None
    if not exigir_mesmo_numero:
        return True
    return na == nb


def _impoe_fct_ct(de, para, d=None):
    return _mesma_familia(de, "FCT", para, "CT")


def _impoe_ct_str(de, para, d=None):
    return _mesma_familia(de, "CT", para, "STR")


def _impoe_str_eng(de, para, d=None):
    return (de in ("STR",) or (isinstance(de, str) and de.startswith("STR")
                               and de[3:].isdigit())) and para == "ENG"


def _impoe_eng_adp(de, para, d=None):
    return de == "ENG" and para == "ADP"


def _impoe_adp_proc(de, para, d=None):
    # A igualdade com a geração prova a aresta do adaptador e a do engine até o
    # procedimento: o procedimento defasado reprova qualquer que seja a camada alterada.
    return de in ("ADP", "ENG") and para == "PROC"


def _impoe_str_eb(de, para, d=None):
    """A STR participa da composição da EB; a conferência da composição a impõe.

    `coerencia_expressoes` valida âncoras e a executada, não a pertinência de uma STR a
    uma EB específica. Sem a composição lida, não há como provar a aresta e ela reprova.
    """
    if d is None:
        return False
    # A aresta genérica STR -> EB é o resumo da composição: qualquer EB é feita de STRs.
    if de == "STR" and para == "EB":
        return bool(d.get("expressoes"))
    if not _mesma_familia(de, "STR", para, "EB", exigir_mesmo_numero=False):
        return False
    return any(de in grupo for grupo in d.get("expressoes", {}).get(para, []))


# --------------------------------------------------------------------------- checks
def _check_documento(ctx):
    from ..coerencia import conferir                               # noqa: PLC0415
    return [str(p) for p in conferir(ctx)]


def _check_dados(ctx):
    from ..dados import conferir_dados                             # noqa: PLC0415
    problemas, _ = conferir_dados(ctx)
    return [str(p) for p in problemas]


def _check_estrutura_str(ctx):
    from ..geracao import problemas_str                            # noqa: PLC0415
    return problemas_str(ctx.protocolo())


def _check_coerencia_expressoes(ctx):
    from ..coerencia import coerencia_expressoes                   # noqa: PLC0415
    return coerencia_expressoes(ctx.protocolo())


def _check_procedimento(ctx):
    from ..procedimentos import problemas_igualdade                # noqa: PLC0415
    d = ctx.protocolo()
    return [f"{sigla}: {texto}" for sigla, texto in problemas_igualdade(ctx, d)]


# -------------------------------------------------------------------------- métricas
def _data_de_arquivo(caminho):
    try:
        p = pathlib.Path(caminho)
        if not p.exists():
            return ""
        import datetime                                            # noqa: PLC0415
        return datetime.datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds")
    except OSError:
        return ""


def _texto_normalizado(texto):
    return " ".join(str(texto or "").split())


def _defasadas(b, consultas):
    """[(base, expressao, motivo)] das execuções cujo texto não é o vigente da fonte.

    A execução só alimenta métrica quando o texto submetido é o da expressão na fonte da
    base. Execução sem texto também não se confere: a igualdade ao vigente não se demonstra.
    """
    from ..procedimentos import composicao_da_base                  # noqa: PLC0415
    cache, achados, vistos = {}, [], set()
    for c in consultas:
        sigla, expr = c.get("base"), c.get("expressao")
        if not sigla or not expr:
            continue
        if sigla not in cache:
            try:
                cache[sigla] = composicao_da_base(b.ctx, b.d, sigla)[1]
            except Exception:                                       # noqa: BLE001
                cache[sigla] = None
        comp = cache[sigla]
        if comp is None:
            continue
        try:
            vigente = comp.texto_da_expressao(expr)
        except Exception:                                           # noqa: BLE001
            continue
        registrado = _texto_normalizado(c.get("texto"))
        if not registrado:
            motivo = "sem texto registrado"
        elif registrado != _texto_normalizado(vigente):
            motivo = "texto diferente do vigente"
        else:
            continue
        item = (sigla, expr, motivo)
        if item not in vistos:
            vistos.add(item)
            achados.append(item)
    return achados


def _medida_aderencia(ctx):
    from ..busca import Busca                                      # noqa: PLC0415
    from ..busca.aderencia import avalia_aderencia, recupera_sementes
    from ..busca.registro import (carrega_consultas, coleta, exige_registros, identifica,
                                  selecao_do_corpus)
    b = Busca(ctx)
    _, validas = carrega_consultas(b)
    lidas, _ = selecao_do_corpus(b, validas)
    quieto = lambda *_: None                                       # noqa: E731
    regs = [r for r in exige_registros(identifica(coleta(lidas, saida=quieto),
                                                  saida=quieto))
            if not r["duplicata_de"]]
    recuperadas = {e["id"] for e, via, _, _ in recupera_sementes(b.d["sementes"], regs)
                   if via}
    r = avalia_aderencia(b.d["sementes"], recuperadas, b.d["limiar"])
    datas = [c.get("data_hora") for c in lidas if c.get("data_hora")]
    defasadas = _defasadas(b, lidas)
    detalhe = (f"{r['recuperadas']}/{r['total']} sementes recuperadas"
               + (f"; intervalo de Wilson {r['intervalo'][0]:.1%}–"
                  f"{r['intervalo'][1]:.1%}" if r["intervalo"] else ""))
    if defasadas:
        detalhe += ("; execução defasada: "
                    + "; ".join(f"{s} {e} ({m})" for s, e, m in defasadas))
    return Medida(valor=r["proporcao"], limiar=r["limiar"],
                  origem="protocolo (`limiar_aderencia`; padrão do config.toml)",
                  data=max(datas) if datas else "",
                  estado="defasado" if defasadas else "medido", detalhe=detalhe)


def _medida_fidelidade(ctx):
    from ..busca import Busca                                      # noqa: PLC0415
    from ..busca.fidelidade import mede_divergencia
    from ..busca.registro import carrega_consultas
    from ..busca.sensibilidade import registros_da_expressao
    from ..erros import DadosInvalidos
    b = Busca(ctx)
    _, validas = carrega_consultas(b)
    pares = []
    for base in b.d["bases"]:
        for expr in sorted(b.derivaveis):
            if registros_da_expressao(base["sigla"], expr, validas) is None:
                continue
            try:
                pares.append(mede_divergencia(b, base["sigla"], expr,
                                              saida=lambda *_: None))
            except DadosInvalidos:
                continue
    if not pares:
        raise SemDado("nenhuma execução direta de expressão de conferência registrada")
    pior = max(pares, key=lambda m: m["divergencia"])
    relevantes = set(b.derivaveis) | {b.executada}
    defasadas = _defasadas(b, [c for c in validas if c.get("expressao") in relevantes])
    detalhe = "; ".join(f"{m['base']} {m['expressao']}: {m['divergencia']:.1%}"
                        for m in pares)
    if defasadas:
        detalhe += ("; execução defasada: "
                    + "; ".join(f"{s} {e} ({m})" for s, e, m in defasadas))
    return Medida(valor=pior["divergencia"], limiar=b.limite_divergencia,
                  origem="config.toml (`padroes.divergencia_fidelidade`)",
                  data=pior["data"], direcao="menor_melhor",
                  estado="defasado" if defasadas else "medido", detalhe=detalhe)


def _medida_sensibilidade(ctx):
    from ..busca import Busca                                      # noqa: PLC0415
    from ..busca.registro import carrega_consultas, chave_dedup
    from ..busca.sensibilidade import (elegivel_de, le_arquivo_sensibilidade,
                                       registros_da_expressao)
    from ..erros import DadosInvalidos
    b = Busca(ctx)
    _, validas = carrega_consultas(b)
    medidas = []
    for base in b.d["bases"]:
        rel = b.config.analise("sensibilidade", base=base["sigla"])
        if not rel.exists():
            continue
        try:
            dado = le_arquivo_sensibilidade(rel)
        except DadosInvalidos:
            continue
        amostra = dado.get("amostra") or []
        if not amostra:
            continue
        total = len(amostra)
        classificados = sum(1 for x in amostra if (x.get("elegivel") or "").strip())
        det = f"amostra de {total}, {classificados} classificados"
        try:
            executada = registros_da_expressao(base["sigla"], b.executada, validas)
            sonda = registros_da_expressao(base["sigla"], b.sonda, validas)
        except DadosInvalidos:
            executada = sonda = None
        if executada is not None and sonda is not None:
            perdidos = [r for r in sonda if chave_dedup(r) not in
                        {chave_dedup(x) for x in executada}]
            det += f"; perda de {len(perdidos)} em {len({chave_dedup(x) for x in sonda})}"
        if classificados < total:
            medidas.append(Medida(valor=classificados / total, estado="parcial",
                                  origem="arquivo de decisão da sensibilidade "
                                         "(`[analise] sensibilidade`)",
                                  data=_data_de_arquivo(rel), detalhe=det,
                                  faixa=b.limite_sensibilidade))
            continue
        sim = sum(1 for x in amostra if elegivel_de(x))
        medidas.append(Medida(valor=sim / total, limiar=None,
                              origem="arquivo de decisão da sensibilidade "
                                     "(`[analise] sensibilidade`)",
                              data=_data_de_arquivo(rel), detalhe=det,
                              faixa=b.limite_sensibilidade))
    if not medidas:
        raise SemDado("nenhuma amostra de sensibilidade classificada")
    if any(m.estado == "parcial" for m in medidas):
        p = next(m for m in medidas if m.estado == "parcial")
        p.detalhe = "; ".join(m.detalhe for m in medidas)
        return p
    # O valor exibido é a maior fração elegível; a faixa de decisão fica ao lado.
    pior = max(medidas, key=lambda m: m.valor)
    pior.detalhe = "; ".join(m.detalhe for m in medidas)
    return pior


def _medida_cobertura_campo(ctx):
    from ..cobertura import cobertura_por_faceta
    from ..derivado import base_derivada
    from ..flexao import le_excecoes
    d = ctx.protocolo()
    excecoes = le_excecoes(ctx)
    cobertos = esperados = 0
    detalhes = []
    for base in d["bases"]:
        b = base_derivada(ctx, d, base["sigla"])
        c = cobertura_por_faceta(b, d, excecoes)
        for fid, v in c.items():
            cobertos += v["cobertos"]
            esperados += v["esperados"]
            if v["esperados"]:
                detalhes.append(f"{base['sigla']} {fid}: {v['cobertos']}/{v['esperados']}")
    if not esperados:
        raise SemDado("nenhum termo esperado nos blocos das bases")
    return Medida(valor=cobertos / esperados, limiar=None,
                  origem="recálculo da cobertura sobre a fonte de cada base",
                  detalhe="; ".join(detalhes))


def _medida_controle_terminologico(ctx):
    from ..termos import registro as R                              # noqa: PLC0415
    d = ctx.protocolo()
    decisoes = R.le_decisoes(ctx.texto_decisoes,
                             relativo(ctx.config.caminho("dados.validacao")))
    decididas = {R.chave(r["faceta"], r["idioma"], r["termo"], r["instrumento"])
                 for r in decisoes if (r.get("decisao_ReT") or "").strip()}
    chaves = [R.chave(fid, idioma, termo, i["sigla"])
              for fid, idioma, termo, i in R.chaves_do_protocolo(d)]
    if not chaves:
        raise SemDado("o protocolo não tem termo a validar")
    feitas = sum(1 for k in chaves if k in decididas)
    return Medida(valor=feitas / len(chaves), limiar=None,
                  origem="arquivo de decisões do ReT (`[dados] validacao`)",
                  data=_data_de_arquivo(ctx.config.caminho("dados.validacao")),
                  detalhe=f"{feitas}/{len(chaves)} chaves com decisão registrada")


def _medida_sintaxe(ctx):
    from ..fonte import le_fonte
    d = ctx.protocolo()
    total = feitos = 0
    detalhes = []
    for base in d["bases"]:
        try:
            fonte = le_fonte(ctx, d, base["sigla"])
        except Exception:                                           # noqa: BLE001
            continue
        itens = [s for s in fonte["dado"].get("sintaxe", [])]
        if not itens:
            continue
        total += len(itens)
        bons = sum(1 for s in itens if s.get("situacao") in
                   ("medicao", "oficial", "secundaria"))
        feitos += bons
        detalhes.append(f"{base['sigla']}: {bons}/{len(itens)}")
    if not total:
        raise SemDado("nenhuma fonte declara elemento de sintaxe")
    return Medida(valor=feitos / total, limiar=None,
                  origem="fonte do procedimento de busca (`[[sintaxe]]`)",
                  detalhe="; ".join(detalhes))


def _medida_coerencia_expressoes(ctx):
    problemas = _check_coerencia_expressoes(ctx)
    return Medida(valor=0 if problemas else 1, limiar=None,
                  origem="protocolo (composição das expressões)",
                  detalhe=("coerente" if not problemas
                           else "; ".join(problemas[:4])))


def _medida_contagens(ctx):
    from ..busca import Busca
    from ..busca.registro import carrega_consultas
    b = Busca(ctx)
    _, validas = carrega_consultas(b, exigir=False)
    por_base = {}
    for base in b.d["bases"]:
        por_base[base["sigla"]] = {"execucoes": 0, "identificados": 0,
                                   "duplicatas": 0, "unicos": 0}
    for c in validas:
        k = por_base.setdefault(c["base"], {"execucoes": 0, "identificados": 0,
                                            "duplicatas": 0, "unicos": 0})
        k["execucoes"] += 1
        k["identificados"] += int(c.get("retorno_declarado") or 0)
        k["duplicatas"] += int(c.get("duplicatas_removidas") or 0)
        k["unicos"] = max(0, k["identificados"] - k["duplicatas"])
    if not any(v["execucoes"] for v in por_base.values()):
        raise SemDado("nenhuma execução registrada")
    defasadas = _defasadas(b, validas)
    detalhe = "; ".join(f"{k}: {v['identificados']} identificados, "
                        f"{v['unicos']} únicos" for k, v in por_base.items())
    if defasadas:
        detalhe += ("; execução defasada: "
                    + "; ".join(f"{s} {e} ({m})" for s, e, m in defasadas))
    return Medida(valor=por_base, limiar=None,
                  origem="registro das execuções (`[dados] registro`)",
                  data=_data_de_arquivo(ctx.config.caminho("dados.registro")),
                  estado="defasado" if defasadas else "medido", detalhe=detalhe)


# ---------------------------------------------------------------------------- manual
MANUAIS = {
    "revisao_questao": Verificacao("revisao_questao", "manual",
                                   "A questão e os objetivos são adequados ao objeto",
                                   skill="revisar-projeto"),
    "revisao_protocolo": Verificacao("revisao_protocolo", "manual",
                                     "O protocolo foi validado com pesquisador expert",
                                     skill="validar-protocolo"),
    "revisao_terminologica": Verificacao("revisao_terminologica", "manual",
                                         "As decisões terminológicas foram revistas",
                                         skill="estabelecer-controle-terminologico"),
    "revisao_busca": Verificacao("revisao_busca", "manual",
                                 "A pertinência e a relevância dos resultados foram avaliadas",
                                 skill="avaliar-resultados-da-busca"),
    "revisao_relatorio": Verificacao("revisao_relatorio", "manual",
                                     "O relatório responde ao PRISMA e declara adaptações",
                                     skill="redigir-relatorio"),
    "decisao_emenda": Verificacao("decisao_emenda", "manual",
                                  "As decisões e emendas foram registradas com o impacto",
                                  skill="registrar-decisao"),
}

CHECKS = {
    "documento_coerente": Verificacao(
        "documento_coerente", "check",
        "Protocolo, fontes dos procedimentos e procedimentos gravados coerentes",
        executa=_check_documento,
        prova=lambda de, para, d=None: (_impoe_fct_ct(de, para, d)
                                        or _impoe_ct_str(de, para, d)
                                        or _impoe_str_eng(de, para, d))),
    "dados_coerentes": Verificacao(
        "dados_coerentes", "check", "Arquivos alimentados coerentes com o protocolo",
        executa=_check_dados),
    "estrutura_str": Verificacao(
        "estrutura_str", "check",
        "Cada STR é a gerada do quadro terminológico da sua faceta",
        executa=_check_estrutura_str,
        prova=lambda de, para, d=None: (_impoe_ct_str(de, para, d)
                                        or _impoe_str_eng(de, para, d))),
    "coerencia_expressoes": Verificacao(
        "coerencia_expressoes", "check",
        "A composição das expressões é coerente com as strings e as âncoras",
        executa=_check_coerencia_expressoes,
        prova=_impoe_str_eb),
    "procedimento_igual_geracao": Verificacao(
        "procedimento_igual_geracao", "check",
        "O procedimento gravado de cada base é o gerado da fonte",
        executa=_check_procedimento,
        prova=_impoe_adp_proc),
    "engine_autoteste": Verificacao(
        "engine_autoteste", "check",
        "O engine é provado pelo autoteste do engine/adaptador",
        executa=None, prova=_impoe_eng_adp, prova_autoteste=True),
}

MEDIDAS = {
    "aderencia": Verificacao("aderencia", "medida",
                             "Aderência ao conjunto-semente contra o limiar",
                             executa=_medida_aderencia),
    "fidelidade": Verificacao("fidelidade", "medida",
                              "Divergência simétrica do teste de fidelidade",
                              executa=_medida_fidelidade),
    "sensibilidade": Verificacao("sensibilidade", "medida",
                                 "Amostra da sonda classificada e fração elegível",
                                 executa=_medida_sensibilidade),
    "cobertura_campo": Verificacao("cobertura_campo", "medida",
                                   "Cobertura dos termos do protocolo nos blocos da base",
                                   executa=_medida_cobertura_campo),
    "controle_terminologico": Verificacao("controle_terminologico", "medida",
                                          "Cobertura das decisões do ReT",
                                          executa=_medida_controle_terminologico),
    "sintaxe_medida": Verificacao("sintaxe_medida", "medida",
                                  "Elementos de sintaxe verificados por fonte ou medição",
                                  executa=_medida_sintaxe),
    "coerencia_expressoes_estado": Verificacao(
        "coerencia_expressoes_estado", "medida",
        "Estado da coerência entre as expressões e as strings",
        executa=_medida_coerencia_expressoes),
    "contagens_busca": Verificacao("contagens_busca", "medida",
                                   "Contagens de identificados, duplicatas e únicos por base",
                                   executa=_medida_contagens),
}


# Comando que executa cada verificação, para o achado nomear a evidência que o sustenta.
COMANDOS = {
    "documento_coerente": "documentos conferir",
    "dados_coerentes": "dados conferir",
    "estrutura_str": "documentos conferir",
    "coerencia_expressoes": "documentos conferir",
    "procedimento_igual_geracao": "documentos conferir",
    "engine_autoteste": "projeto autoteste",
    "aderencia": "aderencia medir",
    "fidelidade": "conferencia fidelidade",
    "sensibilidade": "conferencia sensibilidade",
    "cobertura_campo": "busca derivar",
    "controle_terminologico": "termos validar",
    "sintaxe_medida": "sondagens registrar",
    "coerencia_expressoes_estado": "documentos conferir",
    "contagens_busca": "busca derivar",
}


def comando(ident):
    """O subcomando que produz a evidência da verificação `ident`."""
    return COMANDOS.get(ident, ident)


def todos():
    return {**CHECKS, **MEDIDAS, **MANUAIS}


def resolve(ident, tipo=None):
    """A verificação do id; None se não existe. Com `tipo`, exige o tipo."""
    v = todos().get(ident)
    if v is None or (tipo and v.tipo != tipo):
        return None
    return v
