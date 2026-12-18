"""Revocação e escada de ajuste: a forma e a leitura do arquivo `[protocolo] revocacao`,
com os objetivos da pesquisa por dimensão e a regra de decisão que remete aos parâmetros."""

from . import comum as C
from . import esquema as DE
from .esquema import (DOC, PROSA, CampoFonte, Dominio, Identificador, Secao, TabelaFonte,
                      TrechoRegra)
from .expressoes import T_E_PARAMETROS
from .fontes import S_FONTES

P = "protocolo"

# Categorias de `[[sintaxe]]` do adaptador: domínio também da escada de ajuste do protocolo.
CATEGORIAS_MINIMAS = ("campos", "operadores", "frase", "truncamento", "lematizacao",
                      "proximidade", "agrupamento", "limite_consulta", "limite_retorno",
                      "limite_exportacao", "filtros", "vocabulario_controlado",
                      "idioma_indexacao", "exportacao")
CATEGORIAS = CATEGORIAS_MINIMAS + ("negacao",)

# Orientação da busca: dimensões, orientação geral, escada de ajuste e regra de decisão.
# Opcional; quando existe, vem antes de "Bases de dados". A escada é a única fonte dos
# degraus que as variantes das bases citam.
# Título que o procedimento gerado cita como texto, e não como forma.
TITULO_OBJETIVOS = "Objetivos da pesquisa e nível de revocação"
S_OBJETIVOS = Secao(
    "objetivos_revocacao", P, TITULO_OBJETIVOS, 4,
    exigencia=DE.OPCIONAL, pai=S_FONTES,
    descricao="opcional; anterior a 'Bases de dados'; depois dela ou em outro nível reprova; "
              "sem ela, toda variante de revocação ou de precisão reprova por degrau sem escada")
D_DIMENSAO = Dominio("dimensao", P, S_OBJETIVOS, "Dimensão", {x: x for x in "ABCDE"},
                     exigencia=DE.OPCIONAL)
D_ORIENTACAO = Dominio("orientacao", P, S_OBJETIVOS, "Orientação",
                       {"Revocação": "revocacao", "Precisão": "precisao",
                        "Equilíbrio": "equilibrio"}, exigencia=DE.OPCIONAL)
S_ESCADA = Secao("escada", P, "Escada de ajuste", 5, exigencia=DE.OPCIONAL, pai=S_OBJETIVOS,
                 descricao="opcional; filha da subseção da orientação")
I_DEGRAU_R = Identificador("degrau_revocacao", P, S_ESCADA, "R", exigencia=DE.OPCIONAL,
                           descricao="degrau da classe `revocação`")
I_DEGRAU_P = Identificador("degrau_precisao", P, S_ESCADA, "P", exigencia=DE.OPCIONAL,
                           descricao="degrau da classe `precisão`")
D_CLASSE_DEGRAU = Dominio("classe_degrau", P, S_ESCADA, "Classe",
                          {"revocação": "revocacao", "precisão": "precisao"},
                          exigencia=DE.OPCIONAL)
D_CATEGORIA_DEGRAU = Dominio("categoria_degrau", P, S_ESCADA, "Categoria de sintaxe",
                             {c: c for c in CATEGORIAS}, exigencia=DE.OPCIONAL,
                             descricao="categoria de `[[sintaxe]]` do adaptador, com ou sem "
                                       "crase; fora do domínio reprova")
PREFIXO_DA_CLASSE = {"revocacao": I_DEGRAU_R, "precisao": I_DEGRAU_P}
# Parâmetros que a regra de decisão cita pelo nome: sem o nome, a regra não remete à tabela.
PARAMETROS_DA_REGRA = ("limiar_recuperacao_sementes", "capacidade_filtragem")
TRECHO_ESCADA = TrechoRegra(
    "regra_escada", P, S_ESCADA, "Regra de decisão da escada", r"^Regra de decisão:",
    parametro="limiar_recuperacao_sementes", parametro_numero="capacidade_filtragem",
    descricao="exigida quando a escada existe; sem `limiar_recuperacao_sementes` ou "
              "`capacidade_filtragem` pelo nome, ou com percentual ou número de registros, "
              "reprova")

# ---- [protocolo] revocacao
T_R_RAIZ = TabelaFonte("revocacao.raiz", DOC["revocacao"], "",
                       descricao="campos do nível do arquivo")
CampoFonte(T_R_RAIZ, "orientacao_geral", "texto", dominio=D_ORIENTACAO.valores,
           descricao="fora do domínio ou vazia reprova")
CampoFonte(T_R_RAIZ, "escada_ordem", "texto", DE.OPCIONAL,
           descricao=f"{PROSA}; a ordem dos degraus")
CampoFonte(T_R_RAIZ, "escada_regra", "texto", DE.OPCIONAL,
           descricao=f"{PROSA}; a regra de decisão cita {', '.join(PARAMETROS_DA_REGRA)} "
                     f"pelo nome, sem repetir o valor")
T_R_DIMENSOES = TabelaFonte("revocacao.dimensoes", DOC["revocacao"], "dimensoes", multipla=True,
                            exibicao="Objetivos da pesquisa e nível de revocação",
                            descricao="dimensão ausente ou repetida (de A a E) e orientação "
                                      "fora do domínio reprovam")
CampoFonte(T_R_DIMENSOES, "id", "texto", dominio=D_DIMENSAO.valores)
CampoFonte(T_R_DIMENSOES, "situacao", "texto", descricao=PROSA)
CampoFonte(T_R_DIMENSOES, "orientacao", "texto", dominio=D_ORIENTACAO.valores)
CampoFonte(T_R_DIMENSOES, "onde", "texto", descricao=PROSA)
T_R_ESCADA = TabelaFonte("revocacao.escada", DOC["revocacao"], "escada", multipla=True,
                         exigencia=DE.OPCIONAL, minimo=0, exibicao="Escada de ajuste",
                         descricao="opcional; degrau repetido, prefixo incoerente com a classe, "
                                   "lacuna na numeração e categoria fora do domínio reprovam")
CampoFonte(T_R_ESCADA, "degrau", "texto",
           descricao=f"{I_DEGRAU_R.forma()} (revocação) ou {I_DEGRAU_P.forma()} (precisão)")
CampoFonte(T_R_ESCADA, "classe", "texto", dominio=D_CLASSE_DEGRAU.valores)
CampoFonte(T_R_ESCADA, "ajuste", "texto", descricao=PROSA)
CampoFonte(T_R_ESCADA, "categoria", "texto", dominio=D_CATEGORIA_DEGRAU.valores)
CampoFonte(T_R_ESCADA, "efeito", "texto", descricao=PROSA)


# ------------------------------------------------------------------------ leitura
def orientacao(dado):
    """Dimensões, orientação geral e escada de ajuste: {"dimensoes", "geral", "escada"}."""
    c, T = "revocacao", T_R_DIMENSOES
    dimensoes = {}
    for item in dado["dimensoes"]:
        dim = item["id"]
        if dim in dimensoes:
            DE._recusa(c, D_DIMENSAO, f"dimensão {dim!r} repetida")
        dimensoes[dim] = {"situacao": item["situacao"].strip(),
                          "orientacao": D_ORIENTACAO.valores[item["orientacao"]],
                          "onde": item["onde"].strip()}
    faltam = [d for d in D_DIMENSAO.valores if d not in dimensoes]
    if faltam:
        DE._recusa(c, T, f"falta a dimensão {faltam}")
    return {"dimensoes": dimensoes, "geral": dado["orientacao_geral"],
            "escada": escada(dado)}


def escada(dado):
    c, T = "revocacao", T_R_ESCADA
    degraus, por_classe = [], {"revocacao": [], "precisao": []}
    for item in dado.get("escada", []):
        deg, cla = item["degrau"], item["classe"]
        classe = D_CLASSE_DEGRAU.valores[cla]
        ident = PREFIXO_DA_CLASSE[classe]
        if not ident.casa(deg):
            DE._recusa(c, ident, f"degrau {deg!r} com a classe {cla!r} exige a forma "
                                 f"{ident.prefixo}n")
        if any(d["degrau"] == deg for d in degraus):
            DE._recusa(c, T, f"degrau {deg!r} repetido")
        degraus.append({"degrau": deg, "classe": classe, "ajuste": item["ajuste"].strip(),
                        "categoria": item["categoria"], "efeito": item["efeito"].strip()})
        por_classe[classe].append(deg)
    for classe, ids in por_classe.items():
        if ids:
            C.numeracao(ids, PREFIXO_DA_CLASSE[classe], f"degraus da classe {classe}",
                        DOC[c])
    if degraus:
        regra = dado.get("escada_regra", "")
        if not regra.strip():
            DE._recusa(c, TRECHO_ESCADA, f"'{TRECHO_ESCADA.texto}' ausente: a escada "
                                         f"existe e a regra de decisão não")
        faltam = [p for p in PARAMETROS_DA_REGRA if p not in regra]
        if faltam:
            DE._recusa(c, TRECHO_ESCADA, f"'{TRECHO_ESCADA.texto}': não remete a {faltam} "
                                         f"pelo nome; o valor está na tabela "
                                         f"'{T_E_PARAMETROS.exibicao}'")
    return degraus
