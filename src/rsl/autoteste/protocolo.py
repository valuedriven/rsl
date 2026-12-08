"""Autoteste do protocolo: defeitos injetados, precedência e leitura estrutural que aprova.

Toda cópia defeituosa é gerada da estrutura lida (`d["locais"]`): "a última faceta",
"a primeira base", "a linha da expressão executada". Nada aqui depende de identificador,
sigla, termo ou valor do protocolo vigente.
"""

import contextlib
import re

from .. import gramatica as G
from ..markdown import celulas, desescapa, linha_do_cabecalho, lista
from ..saida import Saida
from ..coerencia import conferir
from . import conferir_texto, resultado
from .textos import (cabecalho, celula, coluna, edita_celula, linhas,
                     linhas_de_tabela_do_trecho, linhas_do_trecho, monta_linha,
                     insere_depois, remove_coluna, remove_linhas, remove_tabela, sub_na_linha,
                     junta, troca_celula, troca_colunas, troca_linha)

R, P = Saida.REPROVADO, Saida.PROTOCOLO_ILEGIVEL
S_ = G.I_STR.prefixo
GRUPO_OR = rf"\(({S_}\d+(?:\s+OR\s+{S_}\d+)+)\)"


def _numero(ident, prefixo):
    return int(ident[len(prefixo):])


def _titulo_ct(ct, *facetas):
    return f"{'#' * G.NIVEL_CT} {ct} ({', '.join(facetas)})"


def casos_forma_ct(t, d):
    """[(nome, mutante, trecho)] dos defeitos de forma do controle terminológico, todos com
    PROTOCOLO_ILEGIVEL: título fora da forma, número divergente, duas facetas, faceta
    inexistente, QT repetido, tabela sem título, forma antiga, primeira célula do cabeçalho
    fora da forma, rótulo desconhecido, linha
    repetida e linha ausente. Gerados da estrutura lida: a primeira, a segunda e a última
    faceta."""
    L = d["locais"]
    tabs = d["tabelas"]
    p_ct, p_fct = G.I_CT.prefixo, G.I_FCT.prefixo
    a, b, z = tabs[0], tabs[min(1, len(tabs) - 1)], tabs[-1]
    qa, qb = L["quadro"][a["id"]], L["quadro"][b["id"]]
    forma = G.F_TITULO_CT.texto
    saida = []

    def caso(nome, mutante, trecho):
        saida.append((nome, mutante, trecho))

    caso("título do QT fora da forma",
         troca_linha(t, qa["titulo"], f"{'#' * G.NIVEL_CT} Quadro de {a['id']}"),
         (G.F_TITULO_CT.rotulo, "fora da forma"))
    outra = z if z is not b else a
    caso("QT com o número de outra faceta",
         troca_linha(t, qb["titulo"], _titulo_ct(b["ct"], outra["id"]))
         if outra is not b else None, (G.I_CT.rotulo, b["ct"], outra["id"]))
    caso("QT com duas facetas",
         troca_linha(t, qb["titulo"], _titulo_ct(b["ct"], b["id"], outra["id"]))
         if outra is not b else None, (G.F_TITULO_CT.rotulo, "única faceta"))
    n = len(tabs) + 90
    caso("QT de faceta inexistente",
         troca_linha(t, qa["titulo"], _titulo_ct(f"{p_ct}{n}", f"{p_fct}{n}")),
         (G.F_TITULO_CT.rotulo, f"{p_fct}{n}", "sem linha"))
    caso("QT repetido",
         troca_linha(t, qb["titulo"], _titulo_ct(a["ct"], a["id"])) if b is not a else None,
         (G.I_CT.rotulo, f"{a['ct']} repetido"))
    caso("tabela do QT sem título", remove_linhas(t, [qb["titulo"]]),
         (G.F_TITULO_CT.rotulo, "sem título", forma))
    caso("forma antiga: tabela sem título, faceta na primeira célula do cabeçalho",
         remove_linhas(troca_celula(t, qb["cabecalho"], 0, b["id"]), [qb["titulo"]]),
         (G.F_TITULO_CT.rotulo, forma, "forma antiga"))
    caso("cabeçalho antigo sob o título QT", troca_celula(t, qa["cabecalho"], 0, a["id"]),
         (G.T_QUADRO.rotulo, "forma antiga"))
    caso(f"primeira célula do cabeçalho diferente de `{G.CAB_QUADRO}`",
         troca_celula(t, qa["cabecalho"], 0, "Linha"),
         (G.T_QUADRO.rotulo, "primeira célula do cabeçalho", repr("Linha")))
    caso("rótulo de linha desconhecido (o antigo `Termos centrais (núcleo)`)",
         insere_depois(t, qa[G.R_RELACIONADOS.interno],
                       monta_linha(["*Termos centrais (núcleo)*"] +
                                   [""] * len(d["idiomas"]))),
         (G.T_QUADRO.rotulo, "desconhecido", "Termos centrais (núcleo)"))
    # Casamento pelo início aceitaria o rótulo com sufixo: a comparação é do rótulo inteiro.
    caso("rótulo de linha com sufixo (`Termo livre e variantes`)",
         troca_celula(t, qa[G.R_LIVRE.interno], 0, f"*{G.R_LIVRE.texto} e variantes*"),
         (G.R_LIVRE.rotulo, "falta a linha"))
    caso("linha do QT repetida",
         insere_depois(t, qa[G.R_DESCRITORES.interno], linhas(t)[qa[G.R_DESCRITORES.interno]]),
         (G.R_DESCRITORES.rotulo, "repetida"))
    caso("linha do QT ausente", remove_linhas(t, [qb[G.R_RELACIONADOS.interno]]),
         (G.R_RELACIONADOS.rotulo, b["ct"], "falta a linha"))
    return saida


def mutacoes(ctx, g):
    t, d = ctx.texto, ctx.protocolo()
    L = d["locais"]
    executa = conferir_texto(ctx)
    casos = []

    def caso(nome, mutante, codigo, trecho):
        casos.append((nome, mutante, codigo, trecho))

    facetas = [f["id"] for f in d["facetas"]]
    f1, f2, fn = facetas[0], facetas[min(1, len(facetas) - 1)], facetas[-1]
    f3 = facetas[min(2, len(facetas) - 1)]
    idiomas = list(d["idiomas"])
    ancoradas = [f["id"] for f in d["facetas"] if f["ancora"]]
    livres = [f["id"] for f in d["facetas"] if not f["ancora"]]
    p = d["papeis"]
    especifica = sorted(p["especificas"])[0] if p["especificas"] else None
    idx_exec, idx_controle = L["expressao"][d["executada"]], L["expressao"][d["controle"]]
    idx_espec = L["expressao"].get(especifica)
    c_e_comp = G.T_EXPRESSOES.colunas[1]
    c_e_finalidade = G.T_EXPRESSOES.colunas[2]
    k_comp = G.T_EXPRESSOES.colunas.index(c_e_comp)
    k_finalidade = G.T_EXPRESSOES.colunas.index(c_e_finalidade)
    criterios = list(L["criterio"])
    bases = list(L["base"])
    c_bd_id, c_sigla, c_nome = G.T_BASES.colunas
    c_i_sigla, _, c_modo, c_caminho, c_idiomas, c_fcts = G.T_INSTRUMENTOS.colunas
    cab_b, cab_i = L["cabecalho_bases"], L["cabecalho_instrumentos"]
    insts = list(L["instrumento"])

    def cel_inst(sigla, nome_col, valor):
        return troca_celula(t, L["instrumento"][sigla], coluna(t, cab_i, nome_col), valor)

    # --- controle terminológico: forma (título QT, cabeçalho, rótulos) e coerência
    q1 = L["quadro"][f1]
    k_id0 = coluna(t, q1["cabecalho"], idiomas[0])
    livre = q1[G.R_LIVRE.interno]
    primeiro = re.split(G.SEPARADOR_TERMOS, celula(t, livre, k_id0))
    primeiro = next((x.strip() for x in primeiro if x.strip()), "")
    caso("termo duplicado na mesma linha do QT",
         edita_celula(t, livre, k_id0, lambda c: f"{primeiro}, {c}"), R,
         "repetido na linha")
    caso("quadro com o separador antigo `\\- `",
         edita_celula(t, livre, k_id0,
                      lambda c: " ".join(f"\\- {x.strip()}"
                                         for x in re.split(G.SEPARADOR_TERMOS, c))), P,
         ("separados por", "a vírgula"))
    for nome, mutante, trecho in casos_forma_ct(t, d):
        caso(nome, mutante, P, trecho)

    # --- questões
    caso("questão geral removida",
         remove_linhas(t, [linha_do_cabecalho(t, G.S_QGR)]), P, G.S_QGR.titulo)
    caso("questão específica fora de numeração",
         remove_linhas(t, [next(iter(L["qer"].values()))]), P, f"numeração {G.I_QER.prefixo}")
    caso("questão geral sem QGR", sub_na_linha(t, L["qgr"], r"^-\s*QGR:", ""), P, "QGR")

    # --- facetas
    n2 = _numero(f2, G.I_FCT.prefixo)
    cab_f = L["cabecalho_facetas"]
    c_f_id, c_f_nome, c_f_ancora = G.T_FACETAS.colunas
    k_f_id, k_f_nome, k_f_ancora = (coluna(t, cab_f, c) for c in G.T_FACETAS.colunas)
    caso("faceta com identificador trocado",
         troca_celula(t, L["faceta"][f2], k_f_id, f"{G.I_FCT.prefixo}{n2 + 1}"),
         P, f"numeração {G.I_FCT.prefixo}")
    caso("faceta com nome vazio", troca_celula(t, L["faceta"][f2], k_f_nome, ""), P,
         f"{c_f_nome} vazia")
    caso("âncora fora do domínio",
         troca_celula(t, L["faceta"][ancoradas[-1]], k_f_ancora, "Talvez"), P,
         ("'Talvez' fora dos admitidos", ancoradas[-1]))
    mut = t
    for fid in ancoradas:
        mut = troca_celula(mut, L["faceta"][fid], k_f_ancora,
                           next(k for k, v in G.D_ANCORA.valores.items() if not v))
    caso("tabela de facetas sem nenhuma âncora", mut, P, ("nenhuma faceta marcada",
                                                          G.T_FACETAS.rotulo))
    caso("cabeçalho da tabela de facetas fora da forma",
         troca_celula(t, cab_f, k_f_ancora, "Âncora"), P, "difere do esperado")
    if len(ancoradas) > 1:
        # Uma âncora a menos: nenhuma expressão é só a conjunção das âncoras restantes.
        caso("âncora desmarcada",
             troca_celula(t, L["faceta"][ancoradas[-1]], k_f_ancora,
                          next(k for k, v in G.D_ANCORA.valores.items() if not v)),
             P, ("candidata", "controle"))

    # --- strings
    caso("string fora do padrão OR", sub_na_linha(t, L["string"][f2], r" OR ", ", "), P,
         "fora do padrão")
    outra = f1 if f2 != f1 else fn
    caso("string apontando para outra faceta",
         troca_celula(t, L["string"][f2], 1, outra), P, "não casam")
    caso("termo da string fora do quadro",
         sub_na_linha(t, L["string"][f1], r'\("', '("termo inventado" OR "'), R,
         "não consta das linhas")

    # --- critérios
    dim_recorte = ctx.config.valor("conferencia.dimensao_recorte")
    dims = [x for x in d["parametros"]["dimensoes_criterio"]["valor"] if x != dim_recorte]
    if dims:
        mut = t
        for idx in L["criterio"].values():
            bruto = desescapa(celula(t, idx, G.COL_CRIT_DIMENSAO).strip("* ")).strip()
            if bruto == dims[0]:
                mut = troca_celula(mut, idx, G.COL_CRIT_DIMENSAO, dims[0] + " (renomeada)")
        caso("dimensão de critério ausente", mut, R, f"critério de {dims[0]!r}")
    ultimo_ce = L["criterio"][criterios[-1]]
    caso("critério sem justificativa", troca_celula(t, ultimo_ce, G.COL_CRIT_JUST, ""), R,
         "sem justificativa")
    caso("justificativa reduzida a traço",
         troca_celula(t, ultimo_ce, G.COL_CRIT_JUST, "—"), R, "sem justificativa")
    if len(criterios) > 1:
        caso("critério com identificador repetido",
             troca_celula(t, L["criterio"][criterios[1]], G.COL_CRIT_ID, criterios[0]), P,
             f"numeração {G.I_CE.prefixo}")
    caso("recorte temporal ilegível" if "recorte" in L else "recorte temporal (não declarado)",
         sub_na_linha(t, L["recorte"], G.F_RECORTE.padrao.pattern, "após o ano de dois mil")
         if "recorte" in L else None, P, "sem ano legível")

    # --- expressões
    if idx_espec is not None:
        anc_ult = p["ancoras"][-1][0] if p["ancoras"] else None
        caso("expressão sem âncora",
             edita_celula(t, idx_espec, k_comp,
                          lambda c: re.sub(rf"\b{anc_ult}\s+AND\s+", "", c, count=1))
             if anc_ult else None, R, "falta a âncora")
        caso("composição com `+` como conjunção",
             edita_celula(t, idx_espec, k_comp, lambda c: c.replace(" AND ", " + ")), P,
             "não é conjunção da forma estrita")
        caso("composição com operador em minúscula",
             edita_celula(t, idx_espec, k_comp, lambda c: c.replace(" AND ", " and ", 1)), P,
             "operador fora da forma estrita")
        # Executada pela composição: uma segunda expressão com grupo OR é ambiguidade.
        grupo_or = re.search(GRUPO_OR, celula(t, idx_exec, k_comp)).group(0)
        str_espec = p["especificas"][especifica]
        caso("duas expressões com OR",
             edita_celula(t, idx_espec, k_comp,
                          lambda c: re.sub(rf"\b{str_espec}\b", grupo_or, c, count=1)), P,
             ("2 candidatas a executada", especifica, d["executada"]))
        caso("nenhuma expressão formada só pelas âncoras",
             edita_celula(t, idx_controle, k_comp,
                          lambda c: c.rstrip("\\").rstrip() + f" AND {str_espec}" +
                          ("\\" if c.endswith("\\") else "")), P,
             "nenhuma candidata a expressão de controle")
    # Expressão de controle pela composição: uma segunda expressão só de âncoras é ambiguidade.
    ultima = sorted(L["expressao"], key=lambda k: _numero(k, G.I_EB.prefixo))[-1]
    nova = f"{G.I_EB.prefixo}{_numero(ultima, G.I_EB.prefixo) + 1}"
    linha_controle = celulas(linhas(t)[idx_controle])
    linha_controle[0] = nova
    caso("duas expressões de controle",
         insere_depois(t, L["expressao"][ultima], monta_linha(linha_controle)), P,
         ("2 candidatas a expressão de controle", d["controle"], nova))
    if len(p["especificas"]) > 1:
        # A executada continua a única com OR, mas deixa de ser a união das específicas.
        e_a, e_b = sorted(p["especificas"])[:2]
        caso("executada que não é a união das específicas",
             edita_celula(t, L["expressao"][e_b], k_comp,
                          lambda c: re.sub(rf"\b{p['especificas'][e_b]}\b",
                                           p["especificas"][e_a], c, count=1)),
             R, "não é a união")
    caso("composição com OR fora de parênteses",
         edita_celula(t, idx_exec, k_comp, lambda c: re.sub(GRUPO_OR, r"\1", c, 1)), P,
         "fora da forma estrita")
    caso("composição com parênteses aninhados",
         edita_celula(t, idx_exec, k_comp, lambda c: re.sub(GRUPO_OR, r"((\1))", c, 1)), P,
         "aninhados")
    cab_e = L["cabecalho_expressoes"]
    caso("cabeçalho da tabela de expressões renomeado",
         edita_celula(t, cab_e, k_comp, lambda c: c + " (renomeada)"), P, "difere do esperado")
    cels = celulas(linhas(t)[cab_e])
    cels[k_finalidade], cels[k_comp] = cels[k_comp], cels[k_finalidade]
    mut = troca_linha(t, cab_e, monta_linha(cels))
    caso("cabeçalho da tabela de expressões com colunas trocadas", mut, P,
         "difere do esperado")
    caso("cabeçalho anterior de três colunas da tabela de expressões",
         troca_linha(t, cab_e, monta_linha(["ID", "Expressão de busca",
                                            "Função protocolar"])), P,
         ("difere do esperado", str(list(G.T_EXPRESSOES.colunas))))
    caso("cabeçalho antigo da tabela de expressões (com Natureza e Detalhamento)",
         troca_linha(t, cab_e, monta_linha(["ID expressão", "Natureza", c_e_comp,
                                            "Detalhamento"])), P,
         ("difere do esperado", str(list(G.T_EXPRESSOES.colunas))))
    caso("composição ausente (seção de expressões removida)",
         remove_linhas(t, [linha_do_cabecalho(t, G.S_EXPRESSOES)]), P,
         G.S_EXPRESSOES.titulo)
    # --- tabela de parâmetros de qualidade: valor, faixa, chave e os trechos que remetem
    if "parametro_qualidade" in L:
        cab_p = L["cabecalho_parametros"]
        k_valor = coluna(t, cab_p, "Valor")
        k_param = coluna(t, cab_p, "Parâmetro")
        caso("valor de parâmetro ilegível",
             troca_celula(t, L["parametro_qualidade"]["limiar_recuperacao_sementes"],
                          k_valor, "oitenta por cento"), P,
             ("limiar_recuperacao_sementes", "ilegível"))
        caso("faixa de sensibilidade invertida",
             troca_celula(t, L["parametro_qualidade"]["sensibilidade"], k_valor,
                          "15% a 5%"), P, ("sensibilidade", "invertida"))
        caso("parâmetro desconhecido na tabela",
             troca_celula(t, L["parametro_qualidade"]["fracao_cega"], k_param,
                          "limiar_precisao"), P,
             ("limiar_precisao", "desconhecido", "fracao_cega"))
        caso("capacidade de triagem não inteira",
             troca_celula(t, L["parametro_qualidade"]["capacidade_filtragem"], k_valor, "15%"),
             P, ("capacidade_filtragem", "inteiro positivo"))
        caso("chave antiga do limiar de recuperação na tabela",
             troca_celula(
                 t, L["parametro_qualidade"]["limiar_recuperacao_sementes"], k_param,
                 "limiar_aderencia"), P,
             ("limiar_aderencia", "desconhecido", "limiar_recuperacao_sementes"))
        regra = next((i for i, l in linhas_do_trecho(t, G.S_SEMENTES)
                      if G.TRECHO_REGRA.padrao.search(l)), None)
        caso("percentual repetido na regra de ajuste",
             sub_na_linha(t, regra, r"Regra de ajuste", "Regra de ajuste (80%)")
             if regra is not None else None, P,
             ("Regra de ajuste", "percentual", "limiar_recuperacao_sementes"))
        idx_uso_exec = L["expressao"].get(d["executada"])
        caso("percentual repetido no uso da executada",
             edita_celula(t, idx_uso_exec, G.COLUNA_USO,
                          lambda c: c + " Abaixo de 5%, manter.")
             if idx_uso_exec is not None else None, P,
             ("Uso dos resultados", "percentual", "sensibilidade"))
        idx_uso_controle = L["expressao"].get(d["controle"])
        caso("percentual repetido no uso da expressão de controle",
             edita_celula(t, idx_uso_controle, G.COLUNA_USO,
                          lambda c: c + " Entre 5% e 15%, inconclusivo.")
             if idx_uso_controle is not None else None, P,
             ("Uso dos resultados", "percentual", "sensibilidade"))
    else:
        g.falha("mutação não aplicada: tabela de parâmetros de qualidade ausente")
    if re.search(rf"^#{{{G.S_NOTAS.nivel}}}\s+{re.escape(G.S_NOTAS.titulo)}\s*$", t, re.M):
        nota = next((i for i, l in linhas_de_tabela_do_trecho(t, G.S_NOTAS)
                     if G.TRECHO_NOTA_EB4.padrao.search(l)), None)
        caso("percentual repetido na nota da EB4",
             edita_celula(t, nota, 1, lambda c: c + " Entre 5% e 15%, inconclusivo.")
             if nota is not None else None, P,
             ("nota operacional da EB4", "percentual", "sensibilidade"))
    else:
        g.falha("mutação não aplicada: notas operacionais ausentes")

    # --- orientação da busca e escada de ajuste
    if d["orientacao"]:
        cab_d, cab_e = L["cabecalho_dimensoes"], L["cabecalho_escada"]
        k_dim, k_ori = coluna(t, cab_d, "Dimensão"), coluna(t, cab_d, "Orientação")
        k_deg, k_cla = coluna(t, cab_e, "Degrau"), coluna(t, cab_e, "Classe")
        k_cat = coluna(t, cab_e, "Categoria de sintaxe")
        dims, degs = L["dimensao"], L["degrau"]
        caso("dimensão repetida", troca_celula(t, dims["D"], k_dim, "C"), P,
             ("Objetivos da pesquisa", f"linha {dims['D'] + 1}", "'C' repetida"))
        caso("dimensão ausente", remove_linhas(t, [dims["E"]]), P, ("falta a dimensão", "E"))
        caso("orientação fora do domínio", troca_celula(t, dims["A"], k_ori, "Máxima"), P,
             ("orientação", "Máxima"))
        geral = next((i for i, l in linhas_do_trecho(t, G.S_OBJETIVOS)
                      if G.F_ORIENTACAO.padrao.fullmatch(l)), None)
        caso("orientação geral ausente",
             remove_linhas(t, [geral]) if geral is not None else None, P,
             "Orientação geral")
        caso("orientação geral vazia",
             sub_na_linha(t, geral, r":.*$", ":") if geral is not None else None, P,
             ("Orientação geral", "vazia"))
        prec = [x for x in degs if x.startswith(G.I_DEGRAU_P.prefixo)]
        rev = [x for x in degs if x.startswith(G.I_DEGRAU_R.prefixo)]
        caso("degrau com prefixo trocado",
             troca_celula(t, degs[prec[1]], k_cla, "revocação") if len(prec) > 1 else None,
             P, (prec[1] if len(prec) > 1 else "?", "revocação"))
        caso("degrau repetido", troca_celula(t, degs[rev[1]], k_deg, rev[0]), P,
             (rev[0], "repetido"))
        caso("lacuna na numeração da escada",
             troca_celula(t, degs[rev[-1]], k_deg, f"R{len(rev) + 1}"), P,
             f"numeração {G.I_DEGRAU_R.prefixo}")
        caso("categoria de sintaxe fora do domínio",
             troca_celula(t, degs[rev[0]], k_cat, "`tesauro`"), P, ("categoria", "tesauro"))
        regra = next((i for i, l in linhas_do_trecho(t, G.S_ESCADA)
                      if G.TRECHO_ESCADA.padrao.search(l)), None)
        caso("valor repetido na regra de decisão",
             sub_na_linha(t, regra, r"volume acima de `capacidade_filtragem`",
                          "volume acima de 2000 registros") if regra is not None else None,
             P, ("Regra de decisão da escada", "capacidade_filtragem"))
        caso("percentual repetido na regra de decisão",
             sub_na_linha(t, regra, r"abaixo de `limiar_recuperacao_sementes`",
                          "abaixo de 80%") if regra is not None else None,
             P, ("Regra de decisão da escada", "percentual", "limiar_recuperacao_sementes"))
        for nome in G.PARAMETROS_DA_REGRA:
            caso(f"regra de decisão sem `{nome}` pelo nome",
                 troca_linha(t, regra, linhas(t)[regra].replace(f"`{nome}`", "o parâmetro"))
                 if regra is not None else None, P,
                 ("Regra de decisão da escada", nome, "pelo nome"))
        caso("regra de decisão ausente",
             remove_linhas(t, [regra]) if regra is not None else None, P,
             "Regra de decisão da escada")
        cab_o = linha_do_cabecalho(t, G.S_OBJETIVOS)
        caso("subseção da orientação em nível 3",
             sub_na_linha(t, cab_o, r"^####", "###"), P,
             ("Objetivos da pesquisa", "nível 3"))
        ls_ = linhas(t)
        cab_bd = linha_do_cabecalho(t, G.S_BASES)
        fim_bd = next(i for i in range(cab_bd + 1, len(ls_)) if ls_[i].startswith("#"))
        movida = (ls_[:cab_o] + ls_[cab_bd:fim_bd] + ls_[cab_o:cab_bd] + ls_[fim_bd:])
        caso("subseção da orientação depois de 'Bases de dados'", junta(movida), P,
             ("Objetivos da pesquisa", "antes de 'Bases de dados'"))
    else:
        g.falha("mutação não aplicada: subseção da orientação ausente")

    # --- bases
    caso("base removida", remove_linhas(t, [L["base"][bases[-1]]]), P, "ordem de execução")
    if len(bases) > 1:
        caso("base com identificador repetido",
             troca_celula(t, L["base"][bases[1]], coluna(t, cab_b, c_bd_id), bases[0]), P,
             f"numeração {G.I_BD.prefixo}")
        caso("sigla de base repetida",
             troca_celula(t, L["base"][bases[-1]], coluna(t, cab_b, c_sigla),
                          d["bases"][0]["sigla"]), P, "sigla repetida")
    sigla_ult = d["bases"][-1]["sigla"]
    # Sigla trocada no protocolo e no arquivo de sementes: falta a fonte da sigla nova.
    sem_fonte = troca_celula(t, L["base"][bases[-1]], coluna(t, cab_b, c_sigla),
                             sigla_ult + "x")
    caso(f"coluna {c_sigla} retirada da tabela de bases",
         remove_coluna(t, cab_b, coluna(t, cab_b, c_sigla)), P, f"falta a coluna ['{c_sigla}']")
    caso("tabela de bases ausente", remove_tabela(t, cab_b), P, "tabela ausente")

    # --- instrumentos
    caso("coluna repetida na tabela de instrumentos",
         troca_celula(t, cab_i, coluna(t, cab_i, c_caminho), c_modo), P,
         f"coluna repetida ['{c_modo}']")
    if len(insts) > 1:
        caso("instrumento com sigla repetida", cel_inst(insts[-1], c_i_sigla, insts[0]), P,
             "sigla repetida")
    caso("instrumento com campo vazio", cel_inst(insts[0], c_idiomas, ""), P, "campo vazio")
    caso("instrumento com Modo fora do domínio", cel_inst(insts[-1], c_modo, "Semiautomático"),
         P, "fora dos admitidos")
    caso("instrumento com idioma fora do quadro", cel_inst(insts[-1], c_idiomas, "xx"), P,
         "['xx'] fora")
    fcts0 = d["instrumentos"][insts[0]]["facetas"]
    caso("instrumento com faceta inexistente em FCTs",
         cel_inst(insts[0], c_fcts, ", ".join(fcts0[:-1] + [fcts0[-1] + "s"])), P,
         f"['{fcts0[-1]}s']")
    candidatas = [f for f in facetas
                  if all(len(i["facetas"]) > 1 for i in d["instrumentos"].values()
                         if f in i["facetas"])]
    mut = None
    if candidatas:
        alvo = candidatas[-1]
        mut = t
        for s, i in d["instrumentos"].items():
            if alvo in i["facetas"]:
                mut = troca_celula(mut, L["instrumento"][s], coluna(t, cab_i, c_fcts),
                                   ", ".join(x for x in i["facetas"] if x != alvo))
    caso("faceta do quadro sem instrumento", mut, P, "sem instrumento")
    caminho0 = d["instrumentos"][insts[0]]["caminho"]
    caso("instrumento com marcador desconhecido no Caminho",
         cel_inst(insts[0], c_caminho, caminho0.rstrip("/") + "/{lingua}/services.php"), P,
         (f"linha {insts[0]}:", "marcador desconhecido {lingua}"))
    caso("instrumento com Caminho que não é URL",
         cel_inst(insts[-1], c_caminho, "endereco sem esquema"), P, "não é URL")

    # --- quadro: idiomas pelo cabeçalho
    cab_q2 = L["quadro"][f2]["cabecalho"]
    caso("idioma repetido no cabeçalho do quadro",
         troca_celula(t, cab_q2, len(cabecalho(t, cab_q2)) - 1, idiomas[0])
         if len(idiomas) > 1 else None, P, "coluna repetida")
    cab_q3 = L["quadro"][f3]["cabecalho"]
    caso("coluna de idioma sem nome no quadro",
         troca_celula(t, cab_q3, min(2, len(cabecalho(t, cab_q3)) - 1), ""), P, "sem nome")
    cab_qn = L["quadro"][fn]["cabecalho"]
    caso("idiomas diferentes entre facetas",
         troca_celula(t, cab_qn, len(cabecalho(t, cab_qn)) - 1, "xx")
         if fn != f1 else None, P, "diferem dos idiomas")

    for nome, mutante, codigo, trecho in casos:
        g.espera(nome, mutante, t, executa, codigo, trecho)
    sementes_x = ctx.texto_sementes.replace(f'"{sigla_ult}"', f'"{sigla_ult}x"')
    g.espera("sigla de base sem pasta da base", sem_fonte, t,
             lambda m: conferir(ctx.com_texto(m).com_sementes(sementes_x)), P,
             (f"'{sigla_ult}x': pasta da base inexistente",))


def precedencia(ctx, g):
    """Parâmetro ausente do protocolo vale pelo padrão, com a origem registrada."""
    t, d = ctx.texto, ctx.protocolo()
    L = d["locais"]
    origem = f"padrão ({ctx.config.nome})"

    def sem_tabela(texto):
        """Remove a subseção inteira da tabela de parâmetros."""
        if not re.search(rf"^#{{{G.S_PARAMETROS.nivel}}}\s+"
                         rf"{re.escape(G.S_PARAMETROS.titulo)}\s*$", texto, re.M):
            return None
        inicio = linha_do_cabecalho(texto, G.S_PARAMETROS)
        ls = linhas(texto)
        fim = next((i for i in range(inicio + 1, len(ls))
                    if re.match(rf"^#{{1,{G.S_PARAMETROS.nivel}}}\s+\S", ls[i])), len(ls))
        return remove_linhas(texto, range(inicio, fim))

    casos = [
        ("limiar sem linha na tabela vale pelo padrão", "limiar_recuperacao_sementes",
         remove_linhas(t, [L["parametro_qualidade"]["limiar_recuperacao_sementes"]])
         if "parametro_qualidade" in L else None),
        ("capacidade de triagem sem linha na tabela vale pelo padrão", "capacidade_filtragem",
         remove_linhas(t, [L["parametro_qualidade"]["capacidade_filtragem"]])
         if "capacidade_filtragem" in L.get("parametro_qualidade", {}) else None),
        ("tabela ausente: todos os parâmetros valem pelo padrão", None, sem_tabela(t)),
    ]
    for nome, param, mutante in casos:
        if mutante is None or mutante == t:
            g.falha(f"mutação não aplicada: {nome}")
            continue
        cod, msgs = resultado(lambda: ctx.com_texto(mutante).protocolo())
        if cod != Saida.OK:
            g.falha(f"{nome}: leitura reprovou ({msgs[:1]})")
            continue
        parametros = ctx.com_texto(mutante).protocolo()["parametros"]
        alvos = [param] if param else list(G.PARAMETROS_QUALIDADE)
        erros = [(x, parametros[x]) for x in alvos
                 if parametros[x]["origem"] != origem
                 or parametros[x]["valor"] != ctx.config.valor(f"padroes.{x}")]
        g.testa(nome, not erros, repr(erros))


def estrutural(ctx, g):
    """Leituras que têm de APROVAR: o leitor não pode reprovar o que é válido, e lê o valor
    pela coluna e pelo rótulo, não pela posição."""
    t, d = ctx.texto, ctx.protocolo()
    L = d["locais"]
    ls = linhas(t)
    origem = f"padrão ({ctx.config.nome})"

    # Nome da faceta: a célula inteira, hífen incluído; âncora lida da coluna.
    cab_f = L["cabecalho_facetas"]
    k_nome, k_ancora = (coluna(t, cab_f, c) for c in G.T_FACETAS.colunas[1:])
    errados = []
    for f in d["facetas"]:
        bruto = desescapa(celula(t, L["faceta"][f["id"]], k_nome)).strip()
        if f["nome"] != bruto:
            errados.append((f["id"], f["nome"], bruto))
    g.testa("nome de cada faceta lido inteiro, com hífen", not errados, repr(errados))
    g.testa("âncoras lidas da coluna, na ordem da tabela, com origem no protocolo",
            d["ancoras"] == [f["id"] for f in d["facetas"] if f["ancora"]]
            and bool(d["ancoras"])
            and d["parametros"]["ancoras"]["origem"] == "protocolo", repr(d["ancoras"]))

    def mesmo_com(mutante, chave):
        cod, msgs = resultado(lambda: ctx.com_texto(mutante).protocolo())
        if cod != Saida.OK:
            return False, msgs[:1]
        return ctx.com_texto(mutante).protocolo()[chave] == d[chave], ""

    mut = t
    for f in d["facetas"]:
        mut = edita_celula(mut, L["faceta"][f["id"]], k_ancora, lambda c: c.strip().upper())
    igual, msg = mesmo_com(mut, "ancoras")
    g.testa("âncora lida sem distinção de caixa (SIM/NÃO)", mut != t and igual, f"{msg}")

    # Parâmetros de qualidade: a tabela do protocolo prevalece; o valor e o uso são lidos
    # dela, e não do padrão do config.toml.
    for chave in G.PARAMETROS_QUALIDADE:
        p_ = d["parametros"][chave]
        g.testa(f"parâmetro `{chave}` lido da tabela, com o uso declarado e origem no "
                f"protocolo", p_["origem"] == "protocolo" and bool(p_["uso"]), repr(p_))
    if "parametro_qualidade" in L:
        mut = troca_celula(t, L["parametro_qualidade"]["sensibilidade"],
                           coluna(t, L["cabecalho_parametros"], "Valor"), "7% a 19%")
        cod, msgs = resultado(lambda: ctx.com_texto(mut).protocolo())
        p_mut = (ctx.com_texto(mut).protocolo()["parametros"]["sensibilidade"]
                 if cod == Saida.OK else {})
        g.testa("faixa declarada na tabela prevalece sobre o padrão",
                mut != t and cod == Saida.OK and p_mut.get("valor") == [0.07, 0.19]
                and p_mut.get("origem") == "protocolo", f"{cod.name} {msgs[:1]} {p_mut!r}")
    else:
        g.falha("mutação não aplicada: tabela de parâmetros ausente")

    # A subseção da orientação é opcional: removê-la aprova, e a escada fica sem valor.
    if d["orientacao"]:
        ls_ = linhas(t)
        cab_o = linha_do_cabecalho(t, G.S_OBJETIVOS)
        cab_bd = linha_do_cabecalho(t, G.S_BASES)
        mut = remove_linhas(t, range(cab_o, cab_bd))
        cod, msgs = resultado(lambda: ctx.com_texto(mut).protocolo())
        sem = ctx.com_texto(mut).protocolo() if cod == Saida.OK else {}
        g.testa("protocolo sem a subseção da orientação aprova, sem escada",
                cod == Saida.OK and sem.get("escada") is None and sem.get("orientacao") is None,
                f"{cod.name} {msgs[:1]}")
        g.testa("escada lida na ordem do protocolo, com classe e categoria",
                [x["degrau"] for x in d["escada"]] == list(L["degrau"])
                and all(x["classe"] in ("revocacao", "precisao") and x["categoria"]
                        for x in d["escada"]), repr(d["escada"][:2]))
    else:
        g.falha("mutação não aplicada: subseção da orientação ausente")

    # A subseção "Notas operacionais" é opcional e não lida: removê-la aprova.
    if re.search(rf"^#{{{G.S_NOTAS.nivel}}}\s+{re.escape(G.S_NOTAS.titulo)}\s*$", t, re.M):
        cab_notas = linha_do_cabecalho(t, G.S_NOTAS)
        ls = linhas(t)
        fim = next((i for i in range(cab_notas + 1, len(ls))
                    if re.match(rf"^#{{1,{G.S_NOTAS.nivel}}}\s+\S", ls[i])), len(ls))
        mut = remove_linhas(t, range(cab_notas, fim))
        cod, msgs = resultado(lambda: ctx.com_texto(mut).protocolo())
        g.testa("subseção 'Notas operacionais' ausente aprova",
                mut != t and cod == Saida.OK, f"{cod.name} {msgs[:1]}")

    cab_b = L["cabecalho_bases"]
    _, c_sigla, c_nome = G.T_BASES.colunas
    mut = troca_colunas(t, cab_b, coluna(t, cab_b, c_sigla), coluna(t, cab_b, c_nome))
    igual, msg = mesmo_com(mut, "bases")
    g.testa("bases lidas pelo nome da coluna, com as colunas em outra ordem",
            mut != t and igual, f"{msg}")
    dist = d["distribuicao"]
    g.testa("distribuição por base soma as incidências das sementes, sem papel",
            sum(dist["por_base"].values()) == dist["incidencias"]
            == sum(len(e["bases"]) for e in d["sementes"])
            and not any(k.startswith(("por_papel", "por_base_papel", "validacao_vazia"))
                        for k in dist), repr(dist))

    # Colunas do quadro em outra ordem: cada idioma continua lido pelo nome.
    fid = d["facetas"][min(1, len(d["facetas"]) - 1)]["id"]
    cab = L["quadro"][fid]["cabecalho"]
    idiomas = list(d["idiomas"])
    if len(idiomas) > 1:
        mut = troca_colunas(t, cab, coluna(t, cab, idiomas[0]), coluna(t, cab, idiomas[1]))
        cod, msgs = resultado(lambda: conferir_texto(ctx)(mut))
        mesmos = False
        if cod == Saida.OK:
            fm = next(f for f in ctx.com_texto(mut).protocolo()["tabelas"] if f["id"] == fid)
            fo = next(f for f in d["tabelas"] if f["id"] == fid)
            mesmos = all(fm["termos"][x] == fo["termos"][x] for x in idiomas)
        g.testa(f"quadro de {fid} com as colunas `{idiomas[1]} | {idiomas[0]}` aprova e lê "
                f"cada idioma pelo nome", mut != t and cod == Saida.OK and mesmos, f"{msgs[:1]}")
    else:
        g.falha("quadro com colunas de idioma em outra ordem: o protocolo tem um só idioma")

    # Rótulos do QT sem a ênfase e com espaços nas pontas: lidos como as mesmas linhas.
    mut = t
    for q in L["quadro"].values():
        for r in G.LINHAS_CT:
            mut = troca_celula(mut, q[r.interno], 0, f"  {r.texto}  ")
    cod, msgs = resultado(lambda: ctx.com_texto(mut).protocolo())
    iguais = cod == Saida.OK and [f["linhas"] for f in ctx.com_texto(mut).protocolo()[
        "tabelas"]] == [f["linhas"] for f in d["tabelas"]]
    g.testa("rótulos do QT sem ênfase são lidos como as mesmas linhas", mut != t and iguais,
            f"{cod.name} {msgs[:1]}")

    # Critério "Não aplicável": é lido e fica fora da seleção. O critério que declara o
    # recorte, com a ação trocada, deixa de declará-lo, e o recorte cai no padrão.
    if "recorte" in L:
        idx = L["recorte"]
        ident = next(c["id"] for c in d["criterios"] if L["criterio"][c["id"]] == idx)
        mut = troca_celula(t, idx, G.COL_CRIT_ACAO, G.ACAO_NAO_APLICAVEL)
        cod, msgs = resultado(lambda: ctx.com_texto(mut).protocolo())
        if cod != Saida.OK:
            g.falha(f"critério com ação {G.ACAO_NAO_APLICAVEL!r}: leitura reprovou "
                    f"({msgs[:1]})")
        else:
            dm = ctx.com_texto(mut).protocolo()
            acao = next(c["acao"] for c in dm["criterios"] if c["id"] == ident)
            rec = dm["parametros"]["recorte_ano_min"]
            g.testa(f"critério com ação {G.ACAO_NAO_APLICAVEL!r} é lido e não declara o "
                    f"recorte (vale o padrão)",
                    mut != t and acao == G.ACAO_NAO_APLICAVEL
                    and rec["origem"] == f"padrão ({ctx.config.nome})"
                    and rec["valor"] == ctx.config.valor("padroes.recorte_ano_min"),
                    f"ação {acao!r}, recorte {rec!r}")
    else:
        g.falha("mutação não aplicada: critério com ação "
                f"{G.ACAO_NAO_APLICAVEL!r} (o protocolo não declara o recorte)")


@contextlib.contextmanager
def _gramatica_antiga(trocas):
    """A gramática com o nome antigo de volta: `{(objeto, atributo): valor}`. É a recusa
    desligada, que prova que o caso reprova pelo nome e não por outra causa."""
    guardados = {(o, a): getattr(o, a) for (o, a) in trocas}
    for (o, a), v in trocas.items():
        setattr(o, a, v)
    try:
        yield
    finally:
        for (o, a), v in guardados.items():
            setattr(o, a, v)


def formas_antigas(ctx, g):
    """Formas do protocolo renomeadas pela change `refatoracao-terminologica`: `### CTn`, a
    coluna "Execução" e o parâmetro `capacidade_triagem` reprovam com PROTOCOLO_ILEGIVEL,
    nomeando a forma nova. Com a recusa desligada (a gramática antiga de volta, ou o
    nome antigo fora da tabela de renomeados), o caso deixa de reprovar pelo nome novo: não
    reprova por outra causa."""
    t, d = ctx.texto, ctx.protocolo()
    L = d["locais"]
    le = lambda m: ctx.com_texto(m).protocolo()                      # noqa: E731

    def com_desligada(nome, mutante, trechos, trocas):
        g.espera(nome, mutante, t, le, P, trechos)
        if mutante is not None:
            with _gramatica_antiga(trocas):
                cod, msgs = resultado(lambda: le(mutante))
            tr = (trechos,) if isinstance(trechos, str) else trechos
            g.testa(f"com a recusa desligada, o caso falha: {nome}",
                    cod == Saida.OK or not all(x in " ".join(msgs) for x in tr),
                    f"{cod.name} {msgs[:1]}")

    antigo = t
    for f in d["tabelas"]:
        antigo = troca_linha(antigo, L["quadro"][f["id"]]["titulo"],
                             _titulo_ct("CT" + f["id"][len(G.I_FCT.prefixo):], f["id"]))
    com_desligada("título `### CTn (FCTn)` do quadro terminológico", antigo,
                  (G.F_TITULO_CT.rotulo, G.F_TITULO_CT.texto),
                  {(G.I_CT, "prefixo"): "CT", (G.I_CT, "padrao"): re.compile(r"CT(\d+)")})

    cab_e = L["cabecalho_expressoes"]
    k_modo = G.T_EXPRESSOES.colunas.index("Modo de execução")
    antiga = tuple("Execução" if c == "Modo de execução" else c for c in G.T_EXPRESSOES.colunas)
    com_desligada("coluna `Execução` da tabela de expressões",
                  troca_celula(t, cab_e, k_modo, "Execução"), "Modo de execução",
                  {(G.T_EXPRESSOES, "colunas"): antiga})

    if "parametro_qualidade" in L:
        k_param = coluna(t, L["cabecalho_parametros"], "Parâmetro")
        nova, velha = "capacidade_filtragem", "capacidade_triagem"
        com_desligada("parâmetro `capacidade_triagem` na tabela de parâmetros",
                      troca_celula(t, L["parametro_qualidade"][nova], k_param, velha),
                      (velha, f"renomeado para `{nova}`"),
                      {(G, "PARAMETRO_RENOMEADO"): {}})
