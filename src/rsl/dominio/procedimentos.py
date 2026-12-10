"""Procedimentos: a forma e a leitura do arquivo `[protocolo] procedimentos`, com os
instrumentos e as ferramentas que cada procedimento cita."""

from . import comum as C
from . import esquema as DE
from .esquema import DOC, PROSA, CampoFonte, Identificador, TabelaFonte, _campo
from .instrumentos import I_FERR, I_INSTR

I_PROC = Identificador("procedimento", DOC["procedimentos"], None, "P")

# ---- [protocolo] procedimentos
T_P_RAIZ = TabelaFonte("procedimentos.raiz", DOC["procedimentos"], "",
                       descricao="campos do nível do arquivo")
T_P_PROCEDIMENTOS = TabelaFonte("procedimentos.procedimentos", DOC["procedimentos"],
                                "procedimentos", multipla=True, exibicao="Procedimentos",
                                descricao="identificador fora de Pn ou da sequência reprova")
CampoFonte(T_P_PROCEDIMENTOS, "id", "texto", descricao=I_PROC.forma())
CampoFonte(T_P_PROCEDIMENTOS, "etapa", "texto")
CampoFonte(T_P_PROCEDIMENTOS, "acao", "texto", descricao=PROSA)
# A alocação de pessoas não é do protocolo: fica no plano (arquivo de tarefas a criar;
# pendência PD47), por decisão do pesquisador (2026-12-09).
T_P_PROCEDIMENTOS.retirados["responsavel"] = ("a alocação de pessoas fica no plano "
                                              "(`[gestao.plano]`), e não no protocolo")
CampoFonte(T_P_PROCEDIMENTOS, "registro", "lista de textos",
           descricao=f"instrumentos ({I_INSTR.prefixo}n) do registro; id inexistente reprova; "
                     f"`{DE.A_DEFINIR}` é o único elemento da lista que ainda não decidiu")
CampoFonte(T_P_PROCEDIMENTOS, "ferramenta", "lista de textos",
           descricao=f"ferramentas ({I_FERR.prefixo}n); id inexistente reprova; "
                     f"`{DE.A_DEFINIR}` é o único elemento da lista que ainda não decidiu")


# ------------------------------------------------------------------------ leitura
def _lista_de_ids(item, campo, tabela_ids, rotulo, chave):
    """Lista de ids de `registro` ou `ferramenta`: cada um existe; `A definir` vale sozinho."""
    ids = item[campo]
    if ids == [DE.A_DEFINIR]:
        return
    if not ids:
        DE._recusa(chave, _campo(T_P_PROCEDIMENTOS, campo),
                   f"{item['id']}: lista vazia; o que não se decidiu se declara "
                   f"`{DE.A_DEFINIR}`")
    fora = [x for x in ids if x not in tabela_ids]
    if fora:
        DE._recusa(chave, _campo(T_P_PROCEDIMENTOS, campo),
                   f"{item['id']}: {fora} não constam dos {rotulo} de `[protocolo] "
                   f"instrumentos`" + (f" (`{DE.A_DEFINIR}` só vale sozinho)"
                   if DE.A_DEFINIR in ids else ""))


def procedimentos(dado, instrumentos_, ferramentas_):
    """Procedimentos Pn, cada um com os instrumentos e as ferramentas que existem."""
    c, itens = "procedimentos", dado["procedimentos"]
    for i in itens:
        if not I_PROC.casa(i["id"]):
            DE._recusa(c, I_PROC, f"{i['id']!r} fora da forma {I_PROC.prefixo}n")
        _lista_de_ids(i, "registro", instrumentos_, "instrumentos", c)
        _lista_de_ids(i, "ferramenta", ferramentas_, "ferramentas", c)
    C.numeracao([i["id"] for i in itens], I_PROC, "procedimentos", DOC[c])
    return itens
