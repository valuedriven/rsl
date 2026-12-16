"""Informações gerais: a forma e a leitura do arquivo `[protocolo] geral`."""

from . import esquema as DE
from .esquema import DOC, PROSA, CampoFonte, TabelaFonte

# ---- [protocolo] geral
T_G_RAIZ = TabelaFonte("geral.raiz", DOC["geral"], "",
                       descricao="campos do nível do arquivo")
F_G_TITULO = CampoFonte(T_G_RAIZ, "titulo", "texto", descricao=PROSA,
                        exibicao="Título da revisão")
F_G_VINCULO = CampoFonte(T_G_RAIZ, "vinculo_institucional", "texto", descricao=PROSA,
                         exibicao="Vínculo institucional")
F_G_AGENCIAS = CampoFonte(T_G_RAIZ, "agencias_fomento", "texto", descricao=PROSA,
                          exibicao="Agência(s) de fomento")
F_G_PROJETO = CampoFonte(T_G_RAIZ, "projeto_pesquisa", "texto", descricao=PROSA,
                         exibicao="Projeto de pesquisa")
F_G_CODIGO = CampoFonte(T_G_RAIZ, "codigo_interno", "texto", descricao=PROSA,
                        exibicao="Código interno")
F_G_EQUIPE = CampoFonte(T_G_RAIZ, "equipe_executiva", "texto", descricao=PROSA,
                        exibicao="Equipe executiva")
# Os títulos das etapas são os do RS Banyan, declarados uma vez para o protocolo legível.
TITULO_ETAPA_1 = "Etapa 1 - Identificação de tópicos preliminares"
TITULO_ETAPA_2 = "Etapa 2 - Delimitação do assunto"
# Etapa 2 — Delimitação do assunto (design 31, decisão 2): prosa da temática, da abordagem
# e do objeto de estudo no nível do arquivo, antes das tabelas. Os títulos das seções são os
# do RS Banyan, declarados como `exibicao` sem renomear (as citações `§` da etapa E2 do guia
# resolvem por eles).
F_G_TEMATICA = CampoFonte(T_G_RAIZ, "tematica", "texto", descricao=PROSA,
                          exibicao="Especificação da temática da revisão")
F_G_ABORDAGEM = CampoFonte(T_G_RAIZ, "abordagem", "texto", descricao=PROSA,
                           exibicao="Delimitação da abordagem sobre a temática")
F_G_OBJETO_ESTUDO = CampoFonte(T_G_RAIZ, "objeto_estudo", "texto", descricao=PROSA,
                               exibicao="Objeto de estudo da revisão")
T_G_OBRAS = TabelaFonte("geral.obras_referencia", DOC["geral"], "obras_referencia",
                        multipla=True, exibicao="Obras de referência a consultar",
                        descricao="item por obra, na ordem do documento")
CampoFonte(T_G_OBRAS, "referencia", "texto", descricao=PROSA)
T_G_BIBLIOTECAS = TabelaFonte("geral.bibliotecas", DOC["geral"], "bibliotecas",
                              multipla=True, exibicao="Bibliotecas especializadas",
                              descricao="item por biblioteca, na ordem do documento")
CampoFonte(T_G_BIBLIOTECAS, "descricao", "texto", descricao=PROSA)
T_G_ESTUDOS = TabelaFonte("geral.estudos_iniciais", DOC["geral"], "estudos_iniciais",
                          multipla=True,
                          exibicao="Estudos inicialmente consultados acerca do tema da revisão",
                          descricao="item por estudo, na ordem do documento")
CampoFonte(T_G_ESTUDOS, "referencia", "texto", descricao=PROSA)
T_G_RECORTES = TabelaFonte("geral.recortes", DOC["geral"], "recortes",
                           multipla=True, exibicao="Objeto da revisão",
                           descricao="recorte por `nome` (temporal, espacial ou domínio)")
CampoFonte(T_G_RECORTES, "nome", "texto", dominio=("temporal", "espacial", "domínio"))
CampoFonte(T_G_RECORTES, "descricao", "texto", descricao=PROSA)


# ------------------------------------------------------------------------ leitura
def informacoes_gerais(dado):
    """O dado de `[protocolo] geral`, já conferido pelo esquema na carga; a leitura
    devolve o dado validado e não extrai parâmetro da prosa."""
    return dado
