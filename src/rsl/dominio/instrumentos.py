"""Instrumentos e ferramentas: a forma e a leitura do arquivo `[protocolo] instrumentos`."""

from . import comum as C
from . import esquema as DE
from .esquema import DOC, PROSA, CampoFonte, Identificador, TabelaFonte

I_INSTR = Identificador("instrumento", DOC["instrumentos"], None, "I")
I_FERR = Identificador("ferramenta", DOC["instrumentos"], None, "FER")

# ---- [protocolo] instrumentos
T_I_RAIZ = TabelaFonte("instrumentos.raiz", DOC["instrumentos"], "",
                       descricao="campos do nível do arquivo")
CampoFonte(T_I_RAIZ, "extracao", "texto",
           descricao=f"{PROSA}; a orientação de extração dos dados")
T_I_INSTRUMENTOS = TabelaFonte("instrumentos.instrumentos", DOC["instrumentos"], "instrumentos",
                               multipla=True, exibicao="Instrumentos",
                               descricao="identificador fora de In ou da sequência reprova")
CampoFonte(T_I_INSTRUMENTOS, "id", "texto", descricao=I_INSTR.forma())
CampoFonte(T_I_INSTRUMENTOS, "instrumento", "texto")
CampoFonte(T_I_INSTRUMENTOS, "conteudo_minimo", "texto", descricao=PROSA)
T_I_FERRAMENTAS = TabelaFonte("instrumentos.ferramentas", DOC["instrumentos"], "ferramentas",
                              multipla=True, exibicao="Ferramentas",
                              descricao="identificador fora de FERn ou da sequência reprova")
CampoFonte(T_I_FERRAMENTAS, "id", "texto", descricao=I_FERR.forma())
CampoFonte(T_I_FERRAMENTAS, "ferramenta", "texto")
CampoFonte(T_I_FERRAMENTAS, "uso_previsto", "texto", descricao=PROSA)
CampoFonte(T_I_FERRAMENTAS, "controle", "texto", descricao=PROSA)


# ------------------------------------------------------------------------ leitura
def instrumentos_e_ferramentas(dado):
    """Instrumentos (In) e ferramentas (FERn) do arquivo `[protocolo] instrumentos`: formas e
    sequências. Devolve (instrumentos, ferramentas), cada um {id: item}."""
    c = "instrumentos"
    saida = []
    for tabela, ident in ((T_I_INSTRUMENTOS, I_INSTR), (T_I_FERRAMENTAS, I_FERR)):
        itens = dado[tabela.chave]
        ids = [i["id"] for i in itens]
        for i in itens:
            if not ident.casa(i["id"]):
                DE._recusa(c, ident, f"{i['id']!r} fora da forma {ident.prefixo}n")
        C.numeracao(ids, ident, tabela.exibicao.lower(), DOC[c])
        saida.append({i["id"]: i for i in itens})
    return tuple(saida)
