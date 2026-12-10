"""Critérios de elegibilidade: a forma e a leitura do arquivo `[protocolo] criterios`, e o
recorte temporal que o critério de inclusão declara."""

from ..erros import ProtocoloInvalido
from . import comum as C
from . import esquema as DE
from .esquema import (DOC, OPCIONAL, CampoFonte, Dominio, FrasePadrao, Identificador,
                      Secao, TabelaFonte)

P = "protocolo"

S_CRITERIOS = Secao("criterios", P, "Critérios de elegibilidade", 3)
# Nome da coluna de justificativa do critério, citado na reprovação da conferência.
COLUNA_JUSTIFICATIVA = "Justificativa"
I_CE = Identificador("ce", P, S_CRITERIOS, "CE")
# "Não aplicável": critério do modelo registrado só para documentação; não entra na seleção.
D_ACAO = Dominio("acao", P, S_CRITERIOS, "Ação",
                 {"Incluir": "Incluir", "Excluir": "Excluir", "Não aplicável": "Não aplicável"})
ACAO_INCLUIR, ACAO_EXCLUIR, ACAO_NAO_APLICAVEL = D_ACAO.valores
F_RECORTE = FrasePadrao(
    "recorte", P, S_CRITERIOS, "após o ano AAAA  (critério Incluir da dimensão do recorte)",
    r"após o ano\s+(\d{4})", exigencia=OPCIONAL,
    descricao="dimensão em `conferencia.dimensao_recorte`; sem o critério, vale "
              "`padroes.recorte_ano_min`; critério sem ano legível reprova")

# ---- [protocolo] criterios
T_C_RAIZ = TabelaFonte("criterios.raiz", DOC["criterios"], "",
                       descricao="campos do nível do arquivo")
T_C_CRITERIOS = TabelaFonte("criterios.criterios", DOC["criterios"], "criterios",
                            multipla=True, exibicao="Critérios de elegibilidade",
                            descricao="identificador fora de CEn ou da sequência e ação fora "
                                      "do domínio reprovam")
CampoFonte(T_C_CRITERIOS, "id", "texto", descricao=I_CE.forma())
CampoFonte(T_C_CRITERIOS, "dimensao", "texto",
           descricao="declarada em cada critério; valores admitidos em "
                     "`conferencia.dimensoes_criterio`")
CampoFonte(T_C_CRITERIOS, "acao", "texto", dominio=D_ACAO.valores)
CampoFonte(T_C_CRITERIOS, "criterio", "texto",
           descricao=f"o critério; o de recorte traz `{F_RECORTE.texto}`")
CampoFonte(T_C_CRITERIOS, "justificativa", "texto", descricao=DE.PROSA)


# ------------------------------------------------------------------------ leitura
def criterios(dado):
    c, saida = "criterios", []
    for item in dado["criterios"]:
        m = I_CE.casa(item["id"])
        if not m:
            DE._recusa(c, I_CE, f"{item['id']!r} fora da forma {I_CE.prefixo}n")
        if not item["dimensao"].strip():
            DE._recusa(c, T_C_CRITERIOS, f"{item['id']}: dimensão vazia")
        saida.append({"id": item["id"], "dimensao": item["dimensao"].strip(),
                      "acao": item["acao"], "criterio": item["criterio"].strip(),
                      "justificativa": item["justificativa"].strip()})
    C.numeracao([x["id"] for x in saida], I_CE, "critérios", DOC[c])
    return saida


def recorte(ctx, crit, params, locais):
    """Recorte temporal: ano inicial e teto, com o texto que o declara."""
    dimensao = ctx.config.valor("conferencia.dimensao_recorte")
    declarado = next((c for c in crit
                      if c["dimensao"] == dimensao and c["acao"] == ACAO_INCLUIR), None)
    ano = None
    if declarado:
        m = F_RECORTE.padrao.search(declarado["criterio"])
        if not m:
            raise ProtocoloInvalido(F_RECORTE, f"recorte temporal declarado sem ano "
                                               f"legível ('{F_RECORTE.texto}')")
        # "após o ano AAAA" inclui a partir de AAAA + 1. O teto é a data de execução.
        ano = int(m.group(1)) + 1
        locais["recorte"] = locais.get("criterio", {}).get(declarado["id"])
    ano = C._parametro(ctx, params, "recorte_ano_min", ano, "padroes.recorte_ano_min")
    return {"ano_min": ano, "ano_max": None,
            "texto": declarado["criterio"] if declarado else ""}
