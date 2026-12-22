"""Registro único das verificações e métricas que o dossiê e a cascata referenciam.

Cada id resolve para uma função que reusa o cálculo que o projeto já faz: o registro não
reimplementa conferência. As verificações de construção declaram de quais arestas são prova;
sem essa prova, a rubrica reprova e o grafo não promete garantia inexistente.
"""

import pathlib
import re
from dataclasses import dataclass, field

from ..dominio import comum as C
from ..dominio.controle_terminologico import I_CT
from ..dominio.expressoes import I_EB, I_STR
from ..dominio.questoes import I_FCT
from .. import adaptadores as A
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
    defasagens: object = ()         # [(base, expressão, motivo)]

    def como_dict(self):
        return {"valor": self.valor, "limiar": self.limiar, "origem": self.origem,
                "data": self.data, "estado": self.estado, "detalhe": self.detalhe,
                "faixa": self.faixa, "direcao": self.direcao,
                "defasagens": [list(x) for x in (self.defasagens or ())]}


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
    # Componente do grafo a que a reprovação que nomeia uma base pertence: a fonte da base
    # (ADP) ou, na igualdade com a geração, o procedimento (PROC).
    componente_da_base: str = "ADP"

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
    return _mesma_familia(de, I_FCT.prefixo, para, I_CT.prefixo)


def _impoe_ct_str(de, para, d=None):
    return _mesma_familia(de, I_CT.prefixo, para, I_STR.prefixo)


def _impoe_str_eng(de, para, d=None):
    return (de == I_STR.prefixo or (isinstance(de, str) and de.startswith(I_STR.prefixo)
                                    and de[len(I_STR.prefixo):].isdigit())) and para == "ENG"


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
    if de == I_STR.prefixo and para == I_EB.prefixo:
        return bool(d.get("expressoes"))
    if not _mesma_familia(de, I_STR.prefixo, para, I_EB.prefixo, exigir_mesmo_numero=False):
        return False
    return any(de in grupo for grupo in d.get("expressoes", {}).get(para, []))


# --------------------------------------------------------------------------- checks
def _check_documento(ctx):
    from ..coerencia import conferir                               # noqa: PLC0415
    return list(conferir(ctx))


def _check_dados(ctx):
    from ..dados import conferir_dados                             # noqa: PLC0415
    problemas, _ = conferir_dados(ctx)
    return list(problemas)


def _check_estrutura_str(ctx):
    from ..geracao import problemas_str                            # noqa: PLC0415
    from ..dominio.termos import le_excecoes                       # noqa: PLC0415
    from .. import achados as AC                                   # noqa: PLC0415
    return [AC.Problema(texto, tipo=AC.STR_DIVERGENTE)
            for texto in problemas_str(ctx.protocolo(), le_excecoes(ctx))]


def _check_coerencia_expressoes(ctx):
    from ..coerencia import coerencia_expressoes                   # noqa: PLC0415
    from .. import achados as AC                                   # noqa: PLC0415
    return [AC.Problema(texto, tipo=AC.EXPRESSOES)
            for texto in coerencia_expressoes(ctx.protocolo())]


def _check_procedimento(ctx):
    from ..adaptadores import problemas_igualdade                # noqa: PLC0415
    from .. import achados as AC                                   # noqa: PLC0415
    d = ctx.protocolo()
    return [AC.Problema(f"{sigla}: {texto}", tipo=AC.PROCEDIMENTO_DIFERENTE, sigla=sigla)
            for sigla, texto in problemas_igualdade(ctx, d)]


def _check_catalogo_atual(ctx):
    """A conferência do catálogo sem gravar: o arquivo de `[guia] catalogo` é o gerado do
    guia de procedimentos. A reprovação nomeia `CAT`, o destino da aresta `GUIA → CAT`."""
    from .. import catalogo as CAT                                # noqa: PLC0415
    from .. import achados as AC                                   # noqa: PLC0415
    e = CAT.carrega(ctx.config)
    acao = ("corrigir o guia de procedimentos e executar "
            "`python3 -m rsl projeto gerar --catalogo --gravar`")
    return [AC.Problema(f"CAT: {mensagem}", acao=acao)
            for _regra, mensagem in CAT.confere(e)]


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


def _defasadas(b, consultas):
    """A marca de defasagem do módulo único dos indicadores (a mesma do relatório)."""
    from ..busca.indicadores import defasadas                      # noqa: PLC0415
    return defasadas(b, consultas)


def _datas_de(registros):
    datas = [e.get("data_hora") for r in registros for e in r.get("execucoes", [])
             if e.get("data_hora")]
    return max(datas) if datas else ""


def _medida_recuperacao_sementes(ctx):
    from ..busca import Busca                                      # noqa: PLC0415
    from ..busca.indicadores import calcula                        # noqa: PLC0415
    b = Busca(ctx)
    registros = calcula(b, apenas=["recuperacao_sementes"])
    uniao = next((r for r in registros if r["base"] is None), None)
    if uniao is None or uniao["valor"] is None:
        raise SemDado(uniao["motivo"] if uniao else "recuperação das sementes não medida")
    por_base = [r for r in registros if r["base"] is not None
                and r["valor"] is not None]
    detalhe = (f"{uniao['numerador']}/{uniao['denominador']} sementes recuperadas na "
               f"união")
    if por_base:
        detalhe += "; " + "; ".join(
            f"{r['base']}: {r['numerador']}/{r['denominador']} = {r['valor']:.1%}"
            for r in por_base)
    if uniao["detalhe"]:
        detalhe += "; " + uniao["detalhe"]
    return Medida(valor=uniao["valor"], limiar=uniao["limiar"], origem=uniao["origem"],
                  data=_datas_de([uniao]), estado=uniao["estado"], detalhe=detalhe,
                  defasagens=tuple(uniao.get("defasagens") or ()))


def _medida_fidelidade(ctx):
    from ..busca import Busca                                      # noqa: PLC0415
    from ..busca.indicadores import calcula                        # noqa: PLC0415
    b = Busca(ctx)
    registros = calcula(b, apenas=["fidelidade"])
    nao = [r for r in registros if r["valor"] is None]
    sem_exportacao = [r for r in nao if "ausente no cache" in (r["motivo"] or "")]
    if sem_exportacao:
        motivos = []
        for r in sem_exportacao:
            if r["motivo"] not in motivos:
                motivos.append(r["motivo"])
        raise SemDado("; ".join(motivos))
    medidos = [r for r in registros if r["valor"] is not None]
    if not medidos:
        raise SemDado("nenhuma execução direta de expressão de conferência registrada")
    pior = max(medidos, key=lambda r: r["valor"])
    detalhe = "; ".join(f"{r['base']} {r['conjunto']}: {r['valor']:.1%}"
                        for r in medidos)
    if any(r["estado"] == "defasado" for r in medidos):
        detalhe += "; execução defasada: " + "; ".join(
            f"{s} {e} ({m})" for r in medidos if r["estado"] == "defasado"
            for s, e, m in r["defasagens"])
    defasagens = []
    for r in medidos:
        for d in r.get("defasagens") or ():
            if tuple(d) not in defasagens:
                defasagens.append(tuple(d))
    return Medida(valor=pior["valor"], limiar=pior["limiar"], origem=pior["origem"],
                  data=_datas_de(medidos), direcao="menor_melhor",
                  estado=("defasado" if any(r["estado"] == "defasado" for r in medidos)
                          else "medido"), detalhe=detalhe, defasagens=tuple(defasagens))


def _medida_sensibilidade(ctx):
    """A verificação `sensibilidade` do dossiê é a fração elegível da amostra (critério B03);
    a perda bruta da restrição às complementares é o indicador `sensibilidade` do relatório, que não entra na
    rubrica."""
    from ..busca import Busca                                      # noqa: PLC0415
    from ..busca.indicadores import calcula                        # noqa: PLC0415
    b = Busca(ctx)
    registros = [r for r in calcula(b, apenas=["fracao_elegivel"])
                 if r["estado"] != "nao_medido"]
    if not registros:
        raise SemDado("nenhuma amostra de sensibilidade classificada")
    partes = []
    for r in registros:
        valor = "—" if r["valor"] is None else f"{r['valor']:.1%}"
        partes.append(f"{r['base']}: {r['numerador']}/{r['denominador']} = {valor} "
                      f"({r['estado']})")
    detalhe = "; ".join(partes)
    parcial = next((r for r in registros if r.get("amostra_parcial")), None)
    if parcial is not None:
        return Medida(valor=parcial["valor"], limiar=None, origem=parcial["origem"],
                      data=_datas_de(registros), estado="parcial",
                      detalhe=(parcial["detalhe"] + "; " + detalhe).strip("; "),
                      faixa=parcial["faixa"])
    pior = max(registros, key=lambda r: r["valor"] or 0)
    return Medida(valor=pior["valor"], limiar=None, origem=pior["origem"],
                  data=_datas_de(registros), estado="medido", detalhe=detalhe,
                  faixa=pior["faixa"])


def _medida_calibracao(ctx):
    from ..busca import Busca                                      # noqa: PLC0415
    from ..busca.indicadores import calcula                        # noqa: PLC0415
    b = Busca(ctx)
    registros = [r for r in calcula(b, apenas=["calibracao"])
                 if r["valor"] is not None]
    if not registros:
        raise SemDado("nenhuma calibração medida")
    pior = min(registros, key=lambda r: r["valor"])
    detalhe = "; ".join(f"{r['base']}: {r['numerador']}/{r['denominador']} = "
                        f"{r['valor']:.1%}" for r in registros)
    return Medida(valor=pior["valor"], limiar=None,
                  origem="casamento local sobre a exportação da geral; descritiva, "
                         "sem limiar",
                  data=_datas_de(registros), estado=pior["estado"], detalhe=detalhe)


def _medida_cobertura_campo(ctx):
    from ..cobertura import cobertura_por_faceta
    from ..adaptadores import da_base
    from ..dominio.termos import le_excecoes
    d = ctx.protocolo()
    excecoes = le_excecoes(ctx)
    cobertos = esperados = 0
    detalhes = []
    for base in d["bases"]:
        b = da_base(ctx, d, base["sigla"]).derivado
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
    from ..dominio.termos import FACETA_EXCLUIDOS                   # noqa: PLC0415
    tabelas = [t for t in R.sincroniza(d, R.le(ctx.texto_validacao, ctx.caminhos_termos))
               if t["faceta"] != FACETA_EXCLUIDOS]
    if not tabelas:
        raise SemDado("o protocolo não tem termo a validar")
    from ..termos import decisao as D                               # noqa: PLC0415
    # O termo só com sugestões não é pendência de aceite (`decisao.so_sugestoes`): conta como
    # feito, com a mesma regra da validação completa.
    feitas = sum(1 for t in tabelas if R.decidido(t) or D.so_sugestoes(t))
    return Medida(valor=feitas / len(tabelas), limiar=None,
                  origem="arquivo de termos (`[protocolo] termos`)",
                  data=_data_de_arquivo(ctx.config.caminho("protocolo.termos")),
                  detalhe=f"{feitas}/{len(tabelas)} termos com aceite do ReT ou só com "
                         f"sugestões")


def _medida_sintaxe(ctx):
    from ..adaptadores import da_base
    d = ctx.protocolo()
    total = feitos = 0
    detalhes = []
    for base in d["bases"]:
        try:
            fonte = da_base(ctx, d, base["sigla"]).fonte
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
    from ..auditoria_corpus.contagem import _identificacao        # noqa: PLC0415
    from ..busca import Busca                                      # noqa: PLC0415
    from ..busca.registro import (caminho_do_registro,             # noqa: PLC0415
                                  versao_ativa)
    # Fonte única, a mesma de `corpus contar` e do panorama: só as execuções ativas da
    # executada, pela soma de `registros_lidos` (spec `panorama-do-projeto`,
    # "Identificados iguais aos de corpus contar").
    b = Busca(ctx, com_zotero=False)
    ident = _identificacao(b)
    por_base = {}
    for x in ident["por_base"]:
        por_base[x["base"]] = {"execucoes": x["execucoes"],
                               "identificados": x["registros_lidos"],
                               "duplicatas": x["duplicatas_removidas"],
                               "unicos": max(0, x["registros_lidos"]
                                             - x["duplicatas_removidas"])}
    if not any(v["execucoes"] for v in por_base.values()):
        raise SemDado("nenhuma execução registrada")
    ativas, _, _, _ = versao_ativa(b.registro.consultas())
    defasadas = _defasadas(b, [c for c in ativas
                               if c.get("expressao") == b.geral])
    detalhe = "; ".join(f"{k}: {v['identificados']} identificados, "
                        f"{v['unicos']} únicos" for k, v in por_base.items())
    if defasadas:
        detalhe += ("; execução defasada: "
                    + "; ".join(f"{s} {e} ({m})" for s, e, m in defasadas))
    return Medida(valor=por_base, limiar=None,
                  origem="registro das execuções (o `execucoes.toml` de cada pasta de base)",
                  data=max((_data_de_arquivo(caminho_do_registro(ctx.config, x["sigla"]))
                            for x in b.d["bases"]), default=""),
                  estado="defasado" if defasadas else "medido", detalhe=detalhe)


# ---------------------------------------------------------------------------- manual
MANUAIS = {
    "revisao_questao": Verificacao("revisao_questao", "manual",
                                   "A questão e os objetivos são adequados ao objeto",
                                   skill="revisar-projeto"),
    "revisao_protocolo": Verificacao("revisao_protocolo", "manual",
                                     "O protocolo foi validado com pesquisador expert",
                                     skill="revisar-projeto"),
    "revisao_terminologica": Verificacao("revisao_terminologica", "manual",
                                         "As decisões terminológicas foram revistas",
                                         skill="estabelecer-controle-terminologico"),
    "revisao_busca": Verificacao("revisao_busca", "manual",
                                 "A pertinência e a relevância dos resultados foram avaliadas",
                                 skill="avaliar-busca"),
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
        prova=_impoe_adp_proc, componente_da_base="PROC"),
    "engine_autoteste": Verificacao(
        "engine_autoteste", "check",
        "O engine é provado pelo autoteste do engine/adaptador",
        executa=None, prova=_impoe_eng_adp, prova_autoteste=True),
    "catalogo_atual": Verificacao(
        "catalogo_atual", "check",
        "O arquivo do catálogo é o gerado do guia de procedimentos",
        executa=_check_catalogo_atual,
        prova=lambda de, para, d=None: de == "GUIA" and para == "CAT"),
}

MEDIDAS = {
    "recuperacao_sementes": Verificacao(
        "recuperacao_sementes", "medida",
        "Recuperação das sementes contra o limiar",
        executa=_medida_recuperacao_sementes),
    "fidelidade": Verificacao("fidelidade", "medida",
                              "Divergência simétrica do teste de fidelidade",
                              executa=_medida_fidelidade),
    "sensibilidade": Verificacao("sensibilidade", "medida",
                                 f"Amostra da {C.PERDA_DA_RESTRICAO} classificada e fração elegível",
                                 executa=_medida_sensibilidade),
    "calibracao": Verificacao("calibracao", "medida",
                              "Registros da geral reconhecidos na expressão de calibração (descritiva)",
                              executa=_medida_calibracao),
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
    "documento_coerente": "protocolo validar",
    "dados_coerentes": "corpus validar",
    "estrutura_str": "protocolo validar",
    "coerencia_expressoes": "protocolo validar",
    "procedimento_igual_geracao": "buscas validar",
    "engine_autoteste": "projeto validar",
    "catalogo_atual": "projeto gerar --catalogo",
    "recuperacao_sementes": "indicadores medir",
    "fidelidade": "indicadores medir",
    "sensibilidade": "indicadores medir",
    "calibracao": "indicadores gerar",
    "cobertura_campo": "buscas validar",
    "controle_terminologico": "termos validar",
    "sintaxe_medida": "buscas sondar",
    "coerencia_expressoes_estado": "protocolo validar",
    "contagens_busca": "expressoes contar",
}


# Ação corretiva por verificação e situação (`defasado` ou fora do limiar), design decisão
# 6. A ação é lida daqui pelo dossiê, pela cascata e pelo panorama.
def _execucoes_defasadas(defasagens):
    return sorted({f"{s} {e}" for s, e, _motivo in (defasagens or ())})


def _acao_recuperacao_defasada(m):
    nomes = " e ".join(_execucoes_defasadas(m.defasagens)) or "as execuções registradas"
    return (f"execuções defasadas ({nomes}): reexecutar a busca nas bases — a execução nas "
            f"bases é do pesquisador —, importar com `python3 -m rsl buscas importar` e "
            f"remedir com `python3 -m rsl indicadores medir --recuperacao`")


def _acao_recuperacao_limiar(m):
    return ("recuperação das sementes abaixo do limiar: diagnosticar a perda com "
            "`python3 -m rsl indicadores diagnosticar --recuperacao` e revisar com a skill "
            "`avaliar-busca`; não reexecutar a busca antes do diagnóstico")


def _acao_fidelidade_defasada(m):
    nomes = " e ".join(_execucoes_defasadas(m.defasagens)) or "as execuções registradas"
    return (f"execuções defasadas ({nomes}): reexecutar a busca nas bases — a execução nas "
            f"bases é do pesquisador —, importar com `python3 -m rsl buscas importar` e "
            f"remedir com `python3 -m rsl indicadores medir --fidelidade`")


def _acao_fidelidade_limiar(m):
    return ("fidelidade acima do limiar (divergência simétrica): executar a busca em execuções "
            "separadas por expressão, importar com `python3 -m rsl buscas importar`, remedir "
            "com `python3 -m rsl indicadores medir --fidelidade` e decidir a emenda do "
            "protocolo — decisão do pesquisador, com a skill `avaliar-busca`")


ACOES_MEDIDA = {
    "recuperacao_sementes": {
        "defasado": _acao_recuperacao_defasada,
        "limiar": _acao_recuperacao_limiar,
    },
    "fidelidade": {
        "defasado": _acao_fidelidade_defasada,
        "limiar": _acao_fidelidade_limiar,
    },
    "contagens_busca": {
        "defasado": lambda m: (
            "contagens da execução defasada: reexecutar a busca nas bases — a execução nas "
            "bases é do pesquisador —, importar com `python3 -m rsl buscas importar` e "
            "remedir com `python3 -m rsl indicadores medir`"),
    },
}


def confere_acoes_da_medida(ident, limiar, tabela=None):
    """Recusa, nomeando-a, a métrica com limiar sem entrada de ação na situação `limiar`."""
    tabela = ACOES_MEDIDA if tabela is None else tabela
    if limiar is not None and "limiar" not in (tabela.get(ident) or {}):
        raise ValueError(f"métrica {ident!r} com limiar sem ação corretiva em ACOES_MEDIDA")
    return tabela


def metrica_fora_do_limiar(m):
    """A medida está fora do limiar que decide a passagem."""
    dados = m if isinstance(m, dict) else m.como_dict()
    limiar, valor = dados.get("limiar"), dados.get("valor")
    if limiar is None or valor is None:
        return False
    if isinstance(limiar, (list, tuple)):
        return not (float(limiar[0]) <= float(valor) <= float(limiar[-1]))
    if dados.get("direcao") == "menor_melhor":
        return float(valor) > float(limiar)
    return float(valor) < float(limiar)


def acao_da_medida(ident, m):
    """A ação corretiva de uma `Medida` (ou o seu `como_dict`) pelo estado e limiar."""
    dados = m if isinstance(m, dict) else m.como_dict()
    dados = {"defasagens": (), "direcao": "maior_melhor", **dados}
    limiar = dados.get("limiar")
    confere_acoes_da_medida(ident, limiar)
    if dados.get("estado") == "defasado":
        situacao = "defasado"
    elif limiar is not None and metrica_fora_do_limiar(dados):
        situacao = "limiar"
    else:
        return ""
    funcao = (ACOES_MEDIDA.get(ident) or {}).get(situacao)
    if funcao is None:
        if situacao == "limiar":
            raise ValueError(f"métrica {ident!r} sem ação para a situação 'limiar'")
        return ""
    from types import SimpleNamespace                             # noqa: PLC0415
    return funcao(SimpleNamespace(**dados))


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


# ------------------------------------------------------------ localização da reprovação
_ID_NO_TEXTO = re.compile(r"\b[A-Z]{2,5}\d*\b")


def componentes_nomeados(v, problema, componentes, bases):
    """O componente do grafo de que a reprovação `problema` da verificação `v` trata: o
    primeiro que ela nomeia, o sujeito da mensagem (no exemplo `<id>: difere da gerada do
    quadro de <id da faceta>`, o primeiro id é o sujeito e a faceta é só a origem citada).
    Conta como nomeado o id do grafo citado no texto (FCTn, QTn, STRn, EBn…) e a base
    (`<sigla>:` no início ou a pasta da base), que vale o componente da base da verificação (`v.componente_da_base`, ou PROC
    quando cita o procedimento). `bases` é {sigla: pasta}. Vazio: não localizada. Nomeada
    para que o autoteste a desligue e prove que o caso falharia."""
    texto = str(problema)
    achados = [(m.start(), m.group(0)) for m in _ID_NO_TEXTO.finditer(texto)
               if m.group(0) in componentes]
    for s, pasta in bases.items():
        if texto.startswith(f"{s}:") or texto.startswith(f"{s} "):
            pos = 0
        elif pasta in texto:
            pos = texto.index(pasta)
        else:
            continue
        alvo = "PROC" if A.arquivo("procedimento") in texto else v.componente_da_base
        if alvo in componentes:
            achados.append((pos, alvo))
    return {min(achados)[1]} if achados else set()


def casa(componente, lado):
    """O componente nomeado pela reprovação é o lado da aresta ou membro numerado da família
    genérica que o lado nomeia (o membro numerado casa com a família; a família não casa
    com o membro numerado)."""
    return componente == lado or (lado.isalpha() and componente.startswith(lado)
                                  and componente[len(lado):].isdigit())
