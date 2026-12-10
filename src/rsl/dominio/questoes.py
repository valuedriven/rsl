"""Questões de revisão, facetas e âncoras: a forma e a leitura do arquivo
`[protocolo] questoes`."""

from . import comum as C
from . import esquema as DE
from .comum import EXPRESSAO_CONTROLE
from .esquema import (DOC, PROSA, CampoFonte, Identificador, Secao, TabelaFonte, _campo)

# ======================================================================== protocolo
P = "protocolo"

S_QUESTAO = Secao("questao", P, "Questão de revisão", 2)
S_QGR = Secao("questao_geral", P, "Questão geral de revisão", 3, pai=S_QUESTAO)
S_QER = Secao("questoes_especificas", P, "Questões específicas de revisão", 3, pai=S_QUESTAO)
I_QER = Identificador("qer", P, S_QER, "QER",
                      descricao="item `- QERn: <questão>`; fora da sequência, reprova")

S_FACETAS = Secao("facetas", P, "Facetas da questão de revisão", 2)
I_FCT = Identificador("fct", P, S_FACETAS, "FCT")
# Valor do documento, sem distinção de caixa → a faceta é âncora obrigatória.

# ---- [protocolo] questoes
T_Q_RAIZ = TabelaFonte("questoes.raiz", DOC["questoes"], "",
                       descricao="campos do nível do arquivo")
CampoFonte(T_Q_RAIZ, "questao_geral", "texto",
           descricao="a questão geral de revisão (QGR); vazia reprova")
CampoFonte(T_Q_RAIZ, "estrutura", "texto",
           descricao=f"{PROSA}; a explicação da estrutura da questão (PCC); vazia reprova")
T_Q_ESPECIFICAS = TabelaFonte("questoes.especificas", DOC["questoes"], "especificas",
                              multipla=True, exibicao="Questões específicas de revisão",
                              descricao="ao menos uma; identificador fora de QERn ou da "
                                        "sequência e texto vazio reprovam")
CampoFonte(T_Q_ESPECIFICAS, "id", "texto", descricao=I_QER.forma())
CampoFonte(T_Q_ESPECIFICAS, "texto", "texto")
T_Q_FACETAS = TabelaFonte("questoes.facetas", DOC["questoes"], "facetas", multipla=True,
                          exibicao="Facetas da questão de revisão",
                          descricao="nome vazio, identificador fora de FCTn ou da sequência e "
                                    "nenhuma faceta âncora reprovam")
CampoFonte(T_Q_FACETAS, "id", "texto", descricao=I_FCT.forma())
CampoFonte(T_Q_FACETAS, "nome", "texto", descricao="o texto inteiro; hífen pertence ao nome")
CampoFonte(T_Q_FACETAS, "ancora", "booleano",
           descricao="true: a faceta é âncora obrigatória; texto ou outro tipo reprova")


# ------------------------------------------------------------------------ leitura
def questoes(dado):
    """A questão geral e as específicas, com a estrutura da questão."""
    c = "questoes"
    geral, estrutura = dado["questao_geral"].strip(), dado["estrutura"].strip()
    if not geral:
        DE._recusa(c, _campo(T_Q_RAIZ, "questao_geral"), "questão geral de revisão vazia")
    if not estrutura:
        DE._recusa(c, _campo(T_Q_RAIZ, "estrutura"), "estrutura da questão não declarada")
    especificas = []
    for item in dado["especificas"]:
        if not I_QER.casa(item["id"]):
            DE._recusa(c, I_QER, f"{item['id']!r} fora da forma {I_QER.prefixo}n")
        if not item["texto"].strip():
            DE._recusa(c, T_Q_ESPECIFICAS, f"questão {item['id']}: texto vazio")
        especificas.append({"id": item["id"], "texto": item["texto"].strip()})
    C.numeracao([e["id"] for e in especificas], I_QER, "questões específicas", DOC[c])
    return {"id": "QGR", "questao_principal": geral, "estrutura": estrutura,
            "questoes_especificas": especificas}


def facetas(dado):
    """Nome e papel de cada faceta. O nome é o texto inteiro, hífen incluído; a âncora é
    booleana; sem nenhuma âncora a expressão de controle não seria identificável."""
    c, T = "questoes", T_Q_FACETAS
    saida = []
    for item in dado["facetas"]:
        ident = item["id"]
        if not I_FCT.casa(ident):
            DE._recusa(c, I_FCT, f"{ident!r} fora da forma {I_FCT.prefixo}n")
        nome = item["nome"].strip()
        if not nome:
            DE._recusa(c, T, f"faceta {ident}: nome vazio")
        saida.append({"id": ident, "nome": nome, "ancora": item["ancora"]})
    C.numeracao([f["id"] for f in saida], I_FCT, "facetas", DOC[c])
    if not any(f["ancora"] for f in saida):
        DE._recusa(c, T, f"nenhuma faceta marcada como âncora: a {EXPRESSAO_CONTROLE} não "
                f"seria identificável")
    return saida


def ancoras(pal, params):
    """Facetas marcadas `Sim`, na ordem da tabela. Estrutural: a leitura já reprovou a
    tabela sem âncora."""
    return C._estrutural(params, "ancoras", [f["id"] for f in pal if f["ancora"]])
