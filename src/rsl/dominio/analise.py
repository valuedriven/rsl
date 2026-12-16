"""Análise dos artefatos: a forma e a leitura do arquivo `[protocolo] analise`."""

from . import comum as C
from . import esquema as DE
from .esquema import DOC, PROSA, CampoFonte, Identificador, TabelaFonte

I_FOR = Identificador("nível de formalização", DOC["analise"], None, "FOR",
                      descricao="item `id` de `[[parametros.niveis_formalizacao]]`; "
                                "fora da forma ou da sequência, reprova")

# ---- [protocolo] analise
T_A_RAIZ = TabelaFonte("analise.raiz", DOC["analise"], "",
                       descricao="campos do nível do arquivo")
F_A_AVALIACAO = CampoFonte(T_A_RAIZ, "avaliacao_validacao", "texto", descricao=PROSA,
                           exibicao="Avaliação e validação")
F_A_LIMITACOES = CampoFonte(T_A_RAIZ, "limitacoes", "texto", descricao=PROSA,
                            exibicao="Limitações e lacunas")
F_A_SINTESE = CampoFonte(T_A_RAIZ, "sintese", "texto", descricao=PROSA,
                         exibicao="Síntese")
F_A_BUSCA_RETROSPECTIVA = CampoFonte(T_A_RAIZ, "busca_retrospectiva", "texto",
                                     descricao=PROSA,
                                     exibicao="Busca retrospectiva")
F_A_RASTREABILIDADE = CampoFonte(T_A_RAIZ, "rastreabilidade", "texto", descricao=PROSA,
                                 exibicao="Rastreabilidade e relato")
T_A_PARAMETROS = TabelaFonte("analise.parametros", DOC["analise"], "parametros",
                             descricao="parâmetros de análise dos artefatos")
F_A_COBERTURA = CampoFonte(T_A_PARAMETROS, "cobertura_conceitual", "texto",
                           descricao=PROSA, exibicao="Cobertura conceitual")
F_A_GRANULARIDADE = CampoFonte(T_A_PARAMETROS, "granularidade", "texto",
                               descricao=PROSA, exibicao="Granularidade")
F_A_FORMALIZACAO = CampoFonte(T_A_PARAMETROS, "formalizacao", "texto",
                              descricao=PROSA, exibicao="Formalização")
T_A_NIVEIS = TabelaFonte("analise.parametros.niveis_formalizacao", DOC["analise"],
                         "parametros.niveis_formalizacao", multipla=True,
                         pai=T_A_PARAMETROS, exibicao="Níveis de formalização",
                         descricao="identificador fora de FORn ou da sequência reprova")
CampoFonte(T_A_NIVEIS, "id", "texto", descricao=I_FOR.forma())
CampoFonte(T_A_NIVEIS, "nome", "texto")
CampoFonte(T_A_NIVEIS, "descricao", "texto", descricao=PROSA)
T_A_AUSENCIAS = TabelaFonte("analise.ausencias", DOC["analise"], "ausencias",
                            multipla=True, exibicao="Distinções de ausência",
                            descricao="as três distinções da seção de limitações e lacunas")
CampoFonte(T_A_AUSENCIAS, "distincao", "texto", descricao=PROSA)
T_A_REGISTROS = TabelaFonte("analise.registros", DOC["analise"], "registros",
                            multipla=True, exibicao="Registro dos procedimentos",
                            descricao="o que se preserva do fluxo da revisão")
CampoFonte(T_A_REGISTROS, "item", "texto", descricao=PROSA)
T_A_VERSAO = TabelaFonte("analise.versoes", DOC["analise"], "versoes",
                         multipla=True, exibicao="Versões e publicações do mesmo artefato",
                         descricao="tratamento de versões e publicações do mesmo artefato")
CampoFonte(T_A_VERSAO, "regra", "texto", descricao=PROSA)


# ------------------------------------------------------------------------ leitura
def analise(dado):
    """O dado de `[protocolo] analise`, com os níveis de formalização em sequência."""
    c = "analise"
    niveis = dado["parametros"]["niveis_formalizacao"]
    for n in niveis:
        if not I_FOR.casa(n["id"]):
            DE._recusa(c, I_FOR, f"{n['id']!r} fora da forma {I_FOR.prefixo}n")
    C.numeracao([n["id"] for n in niveis], I_FOR, "níveis de formalização", DOC[c])
    return dado
