"""Autoteste do protocolo: defeitos injetados, precedência e leitura estrutural que aprova.

Toda cópia defeituosa é gerada do dado lido dos arquivos do protocolo (`dado_protocolo`): "a
última faceta", "a primeira base", "a expressão executada". Nada aqui depende de
identificador, sigla, termo ou valor do protocolo vigente.

O esquema de cada arquivo do protocolo é provado por elemento e por conferência em
`arquivos_protocolo` (tabela e campo exigido retirados, campo fora do esquema, quadro ausente,
repetido ou de faceta inexistente, idioma divergente entre as linhas).
"""

import contextlib
import re

from ..dominio import LOCAL_DOS_TRECHOS, esquema as DE, expressoes as DX
from ..dominio.controle_terminologico import LINHAS_CT, R_LIVRE
from ..dominio.criterios import ACAO_INCLUIR, ACAO_NAO_APLICAVEL, F_RECORTE, I_CE
from ..dominio.expressoes import I_EB, I_STR, PARAMETROS_QUALIDADE, TRECHO_NOTA_EB4
from ..dominio.fontes import I_BD
from ..dominio.questoes import I_FCT
from ..dominio.revocacao import (D_CLASSE_DEGRAU, D_DIMENSAO, I_DEGRAU_P, I_DEGRAU_R,
                                 PARAMETROS_DA_REGRA)
from ..saida import Saida
from ..coerencia import conferir
from . import resultado
from .dado_protocolo import (base, com_dados, conferir_dados, criterio, dados, expressao,
                             faceta, instrumento, le_dados, muta, parametro, quadro, string)

R, P = Saida.REPROVADO, Saida.PROTOCOLO_ILEGIVEL
S_ = I_STR.prefixo
GRUPO_OR = rf"\(({S_}\d+(?:\s+OR\s+{S_}\d+)+)\)"


def _numero(ident, prefixo):
    return int(ident[len(prefixo):])


def validacao_por_componente(ctx, g):
    """`protocolo validar` e `--criterios` acusam o critério sem justificativa; `--sementes`
    não executa a conferência de critérios."""
    import contextlib
    import io
    from types import SimpleNamespace

    from ..coerencia import cmd_validar_protocolo

    D = dados(ctx)
    ultimo = D["criterios"]["criterios"][-1]["id"]

    def sem_justificativa(m):
        criterio(m, ultimo)["justificativa"] = ""

    mutante = muta(D, sem_justificativa)

    def roda(**atributo):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            codigo = cmd_validar_protocolo(com_dados(ctx, mutante), SimpleNamespace(**atributo))
        return codigo, buf.getvalue()

    codigo, texto = roda()
    g.testa("`protocolo validar` reprova o critério sem justificativa",
            codigo == R and "sem justificativa" in texto, f"{codigo.name} {texto[-120:]}")
    codigo, texto = roda(criterios=True)
    g.testa("`protocolo validar --criterios` reprova o critério sem justificativa",
            codigo == R and "sem justificativa" in texto, f"{codigo.name} {texto[-120:]}")
    codigo, texto = roda(sementes_atributo=True)
    g.testa("`protocolo validar --sementes` não acusa o critério",
            codigo != R and "sem justificativa" not in texto, f"{codigo.name} {texto[-120:]}")

    from ..saida import acoes as acoes_do_coletor, bloco_acoes, em_acoes  # noqa: PLC0415
    with em_acoes():
        codigo_c, texto_c = roda()
        acoes_c = acoes_do_coletor()
    bloco_problemas = texto_c.split("PROBLEMAS:", 1)[-1] if "PROBLEMAS:" in texto_c else ""
    bloco_acoes = "\n".join(bloco_acoes(acoes_c))
    g.testa("`protocolo validar` reprovado registra a ação no coletor para o bloco "
            "AÇÕES CORRETIVAS, sem imprimir orientação no bloco PROBLEMAS",
            codigo_c == R and acoes_c and "PROBLEMAS:" in texto_c
            and "→" not in bloco_problemas
            and "AÇÕES CORRETIVAS" in bloco_acoes
            and any("justificativa" in a for a in acoes_c),
            f"{codigo_c} {acoes_c!r} {texto_c[-200:]!r}")

    import json                                                     # noqa: PLC0415
    with em_acoes():
        codigo_j, texto_j = roda(json=True)
        acoes_j = acoes_do_coletor()
    try:
        doc_j = json.loads(texto_j)
    except ValueError:
        doc_j = {}
    g.testa("`protocolo validar --json` reprovado traz `acoes` no documento",
            codigo_j == R and doc_j.get("codigo") == int(R)
            and doc_j.get("acoes") == acoes_j and bool(acoes_j)
            and "AÇÕES CORRETIVAS" not in texto_j,
            f"{codigo_j} {texto_j[:200]!r} {acoes_j!r}")

    _quadro_defasado(ctx, g)


def _quadro_defasado(ctx, g):
    """Quadro alterado sem regenerar as bases: `protocolo validar` (sem atributo e com
    `--termos`) reprova nomeando as bases e as ações; `--criterios` não acusa; com a
    comparação desligada o caso deixa de reprovar."""
    import io
    from types import SimpleNamespace

    from .. import coerencia as CO
    from ..dominio.termos import le_excecoes
    from .dado_protocolo import edita_celula

    D = dados(ctx)
    d = ctx.protocolo()
    siglas = [b["sigla"] for b in d["bases"]]

    def roda(cx, **atributo):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            codigo = CO.cmd_validar_protocolo(cx, SimpleNamespace(**atributo))
        return codigo, buf.getvalue()

    codigo, texto = roda(ctx, termos_atributo=True)
    g.testa("quadro e procedimentos em dia: `protocolo validar --termos` não acusa o quadro",
            "mudou desde a geração" not in texto, f"{codigo.name} {texto[-120:]}")
    # Base sem procedimento gravado: o quadro intacto e as demais bases em dia, só a ausente
    # é nomeada como defasada (o selo gravado ausente não equivale ao selo atual).
    from .validacao import procedimentos_em_dia
    ausente = siglas[-1]
    sem_proc = procedimentos_em_dia(ctx).com_procedimentos({ausente: None})
    for rotulo, atributo in (("sem atributo", {}), ("`--termos`", {"termos_atributo": True})):
        codigo, texto = roda(sem_proc, **atributo)
        g.testa(f"base sem procedimento gravado: `protocolo validar` {rotulo} reprova nomeando "
                "só essa base como defasada",
                codigo == R and f"mudou desde a geração das bases {ausente};" in texto,
                f"{codigo.name} {texto[-200:]}")
    alvo = next(((f["id"], r.interno, i) for f in d["tabelas"] for i in d["idiomas"]
                 for r in LINHAS_CT if f["linhas"][i][r.interno]), None)
    if alvo is None:
        g.nao_executa("quadro alterado reprova: nenhuma célula com termo", quantos=4)
        return
    sem_termo = com_dados(ctx, edita_celula(D, *alvo, lambda c: c[:-1]))
    for rotulo, atributo in (("sem atributo", {}), ("`--termos`", {"termos_atributo": True})):
        codigo, texto = roda(sem_termo, **atributo)
        g.testa(f"termo retirado do quadro sem regenerar: `protocolo validar` {rotulo} "
                "reprova nomeando as bases e as ações",
                codigo == R and "mudou desde a geração das bases" in texto
                and all(s in texto for s in siglas)
                and texto.index("buscas gerar --gravar") < texto.index("buscas validar"),
                f"{codigo.name} {texto[-200:]}")
    regenerado = procedimentos_em_dia(sem_termo)
    codigo, texto = roda(regenerado, termos_atributo=True)
    g.testa("quadro editado e procedimentos regenerados: `protocolo validar --termos` não "
            "acusa o quadro", "mudou desde a geração" not in texto, f"{codigo.name} {texto[-120:]}")
    codigo_c, texto_c = roda(sem_termo, termos_atributo=True)
    g.testa("controle: sem a regeneração em memória, o mesmo quadro editado é acusado (o caso "
            "das bases regeneradas falharia)", "mudou desde a geração" in texto_c,
            f"{codigo_c.name} {texto_c[-120:]}")
    codigo, texto = roda(sem_termo, criterios=True)
    g.testa("termo retirado do quadro: `protocolo validar --criterios` não acusa o quadro",
            "mudou desde a geração" not in texto, f"{codigo.name} {texto[-120:]}")
    original = CO.problemas_quadro_defasado
    CO.problemas_quadro_defasado = lambda cx, dd, ligada=True: original(cx, dd, False)
    try:
        codigo_d, texto_d = roda(sem_termo, termos_atributo=True)
    finally:
        CO.problemas_quadro_defasado = original
    g.testa("comparação do selo desligada: o quadro sem regenerar deixa de reprovar "
            "(o caso falharia)", "mudou desde a geração" not in texto_d,
            f"{codigo_d.name} {texto_d[-120:]}")
    exc = le_excecoes(ctx)
    palavra = next((k for k, e in exc.items() if e["tipo"] in ("irregular", "vetada")), None)
    if palavra is None:
        g.nao_executa("contagem alterada reprova com `--termos`: nenhuma contagem com formas",
                      quantos=1)
        return
    antes = f'contagem = "{exc[palavra]["tipo"]}"'
    outra = "vetada" if "irregular" in antes else "irregular"
    mudado = ctx.com_termos(ctx.texto_termos.replace(antes, f'contagem = "{outra}"', 1))
    codigo, texto = roda(mudado, termos_atributo=True)
    g.testa("contagem alterada sem regenerar: `protocolo validar --termos` reprova nomeando "
            "as bases", antes in ctx.texto_termos and codigo == R
            and "mudou desde a geração das bases" in texto, f"{codigo.name} {texto[-200:]}")


def _recorte(ctx, D):
    """O critério que declara o recorte temporal (dimensão do recorte, ação Incluir), ou None."""
    dim = ctx.config.valor("conferencia.dimensao_recorte")
    return next((c for c in D["criterios"]["criterios"]
                 if c["dimensao"].strip() == dim and c["acao"] == ACAO_INCLUIR), None)


def mutacoes(ctx, g):
    D, d = dados(ctx), ctx.protocolo()
    executa = conferir_dados(ctx)
    casos = []

    def caso(nome, mutar, codigo, trecho):
        casos.append((nome, muta(D, mutar) if mutar else None, codigo, trecho))

    facetas = [f["id"] for f in d["facetas"]]
    f1, f2, fn = facetas[0], facetas[min(1, len(facetas) - 1)], facetas[-1]
    idiomas = list(d["idiomas"])
    ancoradas = [f["id"] for f in d["facetas"] if f["ancora"]]
    p = d["papeis"]
    especifica = sorted(p["especificas"])[0] if p["especificas"] else None
    executada, controle = d["executada"], d["controle"]
    criterios = [c["id"] for c in d["criterios"]]
    siglas = [b["sigla"] for b in d["bases"]]
    insts = list(d["instrumentos"])
    nat = idiomas[0]
    livre = R_LIVRE.interno

    # --- controle terminológico: coerência (a forma é o esquema, em `arquivos_protocolo`)
    def termo_duplicado(m):
        cel = quadro(m, f1)[livre][nat]
        cel.insert(0, next(x for x in cel if x.strip()))
    caso("termo duplicado na mesma linha do QT", termo_duplicado, R, "repetido na linha")

    def idiomas_diferentes(m):
        q = quadro(m, fn)
        for r in LINHAS_CT:
            q[r.interno]["xx"] = q[r.interno].pop(idiomas[-1])
    caso("idiomas diferentes entre facetas", idiomas_diferentes if fn != f1 else None, P,
         "diferem dos idiomas")

    # --- facetas
    n2 = _numero(f2, I_FCT.prefixo)

    def faceta_trocada(m):
        faceta(m, f2)["id"] = f"{I_FCT.prefixo}{n2 + 1}"
    caso("faceta com identificador trocado", faceta_trocada, P, f"numeração {I_FCT.prefixo}")

    def ancora_fora(m):
        faceta(m, ancoradas[-1])["ancora"] = "Talvez"
    caso("âncora fora do domínio (não booleana)", ancora_fora, P, ("ancora", "Talvez"))
    if len(ancoradas) > 1:
        # Uma âncora a menos: nenhuma expressão é só a conjunção das âncoras restantes.
        def desmarca(m):
            faceta(m, ancoradas[-1])["ancora"] = False
        caso("âncora desmarcada", desmarca, P, ("candidata", "controle"))

    # --- strings
    def fora_do_or(m):
        s = string(m, f2)
        s["string"] = s["string"].replace(" OR ", ", ", 1)
    caso("string fora do padrão OR", fora_do_or, P, "fora do padrão")
    outra = f1 if f2 != f1 else fn

    def outra_faceta(m):
        string(m, f2)["faceta"] = outra
    caso("string apontando para outra faceta", outra_faceta, P, "não casam")

    def termo_inventado(m):
        s = string(m, f1)
        s["string"] = s["string"].replace('("', '("termo inventado" OR "', 1)
    caso("termo da string fora do quadro", termo_inventado, R, "não consta das linhas")

    # --- critérios
    dim_recorte = ctx.config.valor("conferencia.dimensao_recorte")
    dims = [x for x in d["parametros"]["dimensoes_criterio"]["valor"] if x != dim_recorte]
    if dims:
        def renomeia_dimensao(m):
            for c in m["criterios"]["criterios"]:
                if c["dimensao"].strip() == dims[0]:
                    c["dimensao"] = dims[0] + " (renomeada)"
        caso("dimensão de critério ausente", renomeia_dimensao, R, f"critério de {dims[0]!r}")
    ultimo = criterios[-1]

    def sem_justificativa(valor):
        def mutar(m):
            criterio(m, ultimo)["justificativa"] = valor
        return mutar
    caso("critério sem justificativa", sem_justificativa(""), R, "sem justificativa")
    caso("justificativa reduzida a traço", sem_justificativa("—"), R, "sem justificativa")
    if len(criterios) > 1:
        def id_repetido(m):
            m["criterios"]["criterios"][1]["id"] = criterios[0]
        caso("critério com identificador repetido", id_repetido, P,
             f"numeração {I_CE.prefixo}")
    rec = _recorte(ctx, D)

    def recorte_ilegivel(m):
        c = criterio(m, rec["id"])
        c["criterio"] = F_RECORTE.padrao.sub("após o ano de dois mil", c["criterio"], 1)
    caso("recorte temporal ilegível" if rec else "recorte temporal (não declarado)",
         recorte_ilegivel if rec else None, P, "sem ano legível")

    # --- expressões
    def composicao(ident, funcao):
        def mutar(m):
            x = expressao(m, ident)
            novo = funcao(x["composicao"])
            if novo == x["composicao"]:
                return False
            x["composicao"] = novo
        return mutar

    if especifica is not None:
        anc_ult = p["ancoras"][-1][0] if p["ancoras"] else None
        caso("expressão sem âncora",
             composicao(especifica, lambda c: re.sub(rf"\b{anc_ult}\s+AND\s+", "", c, count=1))
             if anc_ult else None, R, "falta a âncora")
        caso("composição com `+` como conjunção",
             composicao(especifica, lambda c: c.replace(" AND ", " + ")), P,
             "não é conjunção da forma estrita")
        caso("composição com operador em minúscula",
             composicao(especifica, lambda c: c.replace(" AND ", " and ", 1)), P,
             "operador fora da forma estrita")
        # Executada pela composição: uma segunda expressão com grupo OR é ambiguidade.
        grupo_or = re.search(GRUPO_OR, expressao(D, executada)["composicao"]).group(0)
        str_espec = p["especificas"][especifica]
        caso("duas expressões com OR",
             composicao(especifica, lambda c: re.sub(rf"\b{str_espec}\b", grupo_or, c, count=1)),
             P, ("2 candidatas a executada", especifica, executada))
        caso("nenhuma expressão formada só pelas âncoras",
             composicao(controle, lambda c: c.rstrip() + f" AND {str_espec}"), P,
             "nenhuma candidata a expressão de controle")
    # Expressão de controle pela composição: uma segunda expressão só de âncoras é ambiguidade.
    ultima = sorted(d["expressoes"], key=lambda k: _numero(k, I_EB.prefixo))[-1]
    nova = f"{I_EB.prefixo}{_numero(ultima, I_EB.prefixo) + 1}"

    def segunda_controle(m):
        x = dict(expressao(m, controle))
        x["id"] = nova
        m["expressoes"]["expressoes"].append(x)
    caso("duas expressões de controle", segunda_controle, P,
         ("2 candidatas a expressão de controle", controle, nova))
    if len(p["especificas"]) > 1:
        # A executada continua a única com OR, mas deixa de ser a união das específicas.
        e_a, e_b = sorted(p["especificas"])[:2]
        caso("executada que não é a união das específicas",
             composicao(e_b, lambda c: re.sub(rf"\b{p['especificas'][e_b]}\b",
                                              p["especificas"][e_a], c, count=1)),
             R, "não é a união")
    caso("composição com OR fora de parênteses",
         composicao(executada, lambda c: re.sub(GRUPO_OR, r"\1", c, 1)), P,
         "fora da forma estrita")
    caso("composição com parênteses aninhados",
         composicao(executada, lambda c: re.sub(GRUPO_OR, r"((\1))", c, 1)), P, "aninhados")

    # --- parâmetros de qualidade: valor, faixa, chave e os trechos que remetem
    def param(nome, campo, valor):
        def mutar(m):
            x = parametro(m, nome)
            if x is None:
                return False
            x[campo] = valor
        return mutar
    caso("valor de parâmetro ilegível",
         param("limiar_recuperacao_sementes", "valor", "oitenta por cento"), P,
         ("limiar_recuperacao_sementes", "ilegível"))
    caso("faixa de sensibilidade invertida", param("sensibilidade", "valor", "15% a 5%"), P,
         ("sensibilidade", "invertida"))
    caso("parâmetro desconhecido na tabela",
         param("fracao_cega", "parametro", "limiar_precisao"), P, "limiar_precisao")
    caso("capacidade de triagem não inteira", param("capacidade_filtragem", "valor", "15%"), P,
         ("capacidade_filtragem", "inteiro positivo"))
    caso("chave antiga do limiar de recuperação na tabela",
         param("limiar_recuperacao_sementes", "parametro", "limiar_aderencia"), P,
         "limiar_aderencia")

    def acrescenta(item_de, campo, texto):
        def mutar(m):
            item = item_de(m)
            if item is None or not item.get(campo):
                return False
            item[campo] += texto
        return mutar
    caso("percentual repetido na regra de ajuste",
         acrescenta(lambda m: m["fontes"], "conjunto_semente",
                    "\n- Regra de ajuste (80%): revisar."), P,
         ("Regra de ajuste", "percentual", "limiar_recuperacao_sementes"))
    caso("percentual repetido no uso da executada",
         acrescenta(lambda m: expressao(m, executada), "uso_resultados",
                    " Abaixo de 5%, manter."), P,
         ("Uso dos resultados", "percentual", "sensibilidade"))
    caso("percentual repetido no uso da expressão de controle",
         acrescenta(lambda m: expressao(m, controle), "uso_resultados",
                    " Entre 5% e 15%, inconclusivo."), P,
         ("Uso dos resultados", "percentual", "sensibilidade"))
    _, _, ident_nota, _ = LOCAL_DOS_TRECHOS[TRECHO_NOTA_EB4.nome]
    caso("percentual repetido na nota da EB4",
         acrescenta(lambda m: next((n for n in m["expressoes"].get("notas", [])
                                    if n["item"] == ident_nota), None),
                    "regra", " Entre 5% e 15%, inconclusivo."), P,
         ("nota operacional da EB4", "percentual", "sensibilidade"))

    # --- orientação da busca e escada de ajuste
    Rv = D["revocacao"]
    dims_r = [x["id"] for x in Rv["dimensoes"]]
    degs = [x["degrau"] for x in Rv["escada"]]

    def dim(ident, campo, valor):
        def mutar(m):
            next(x for x in m["revocacao"]["dimensoes"] if x["id"] == ident)[campo] = valor
        return mutar

    def deg(ident, campo, valor):
        def mutar(m):
            next(x for x in m["revocacao"]["escada"] if x["degrau"] == ident)[campo] = valor
        return mutar
    caso("dimensão repetida", dim(dims_r[-2], "id", dims_r[-3]), P,
         (D_DIMENSAO.rotulo, f"{dims_r[-3]!r} repetida"))

    def sem_dimensao(m):
        m["revocacao"]["dimensoes"].pop()
    caso("dimensão ausente", sem_dimensao, P, ("falta a dimensão", dims_r[-1]))
    caso("orientação fora do domínio", dim(dims_r[0], "orientacao", "Máxima"), P,
         ("orientacao", "Máxima"))

    def sem_geral(m):
        del m["revocacao"]["orientacao_geral"]
    caso("orientação geral ausente", sem_geral, P, "orientacao_geral")

    def geral_vazia(m):
        m["revocacao"]["orientacao_geral"] = ""
    caso("orientação geral vazia", geral_vazia, P, "orientacao_geral")
    prec = [x for x in degs if x.startswith(I_DEGRAU_P.prefixo)]
    rev = [x for x in degs if x.startswith(I_DEGRAU_R.prefixo)]
    classe_rev = next(k for k, v in D_CLASSE_DEGRAU.valores.items() if v == "revocacao")
    caso("degrau com prefixo trocado",
         deg(prec[1], "classe", classe_rev) if len(prec) > 1 else None, P,
         (prec[1] if len(prec) > 1 else "?", "exige a forma"))
    caso("degrau repetido", deg(rev[1], "degrau", rev[0]), P, (rev[0], "repetido"))
    caso("lacuna na numeração da escada", deg(rev[-1], "degrau", f"R{len(rev) + 1}"), P,
         f"numeração {I_DEGRAU_R.prefixo}")
    caso("categoria de sintaxe fora do domínio", deg(rev[0], "categoria", "tesauro"), P,
         ("categoria", "tesauro"))

    def regra(funcao):
        def mutar(m):
            atual = m["revocacao"].get("escada_regra", "")
            novo = funcao(atual)
            if novo == atual:
                return False
            m["revocacao"]["escada_regra"] = novo
        return mutar
    caso("valor repetido na regra de decisão",
         regra(lambda r: r.replace("`capacidade_filtragem`", "2000 registros", 1)), P,
         ("Regra de decisão da escada", "capacidade_filtragem"))
    caso("percentual repetido na regra de decisão",
         regra(lambda r: r.replace("abaixo de `limiar_recuperacao_sementes`", "abaixo de 80%")),
         P, ("Regra de decisão da escada", "percentual", "limiar_recuperacao_sementes"))
    for nome in PARAMETROS_DA_REGRA:
        caso(f"regra de decisão sem `{nome}` pelo nome",
             regra(lambda r, nome=nome: r.replace(f"`{nome}`", "o parâmetro")), P,
             ("Regra de decisão da escada", nome, "pelo nome"))

    def sem_regra(m):
        del m["revocacao"]["escada_regra"]
    caso("regra de decisão ausente", sem_regra, P, "Regra de decisão da escada")

    # --- bases
    def sem_ultima_base(m):
        m["fontes"]["bases"].pop()
    caso("base removida", sem_ultima_base, P, "ordem de execução")
    if len(siglas) > 1:
        def bd_repetido(m):
            base(m, siglas[1])["id"] = base(m, siglas[0])["id"]
        caso("base com identificador repetido", bd_repetido, P, f"numeração {I_BD.prefixo}")

        def sigla_repetida(m):
            base(m, siglas[-1])["sigla"] = siglas[0]
        caso("sigla de base repetida", sigla_repetida, P, "sigla repetida")
    sigla_ult = siglas[-1]

    # --- instrumentos de controle terminológico
    def inst(sigla, campo, valor):
        def mutar(m):
            instrumento(m, sigla)[campo] = valor
        return mutar
    if len(insts) > 1:
        caso("instrumento com sigla repetida", inst(insts[-1], "sigla", insts[0]), P,
             "sigla repetida")
    caso("instrumento com campo vazio", inst(insts[0], "idiomas", []), P, "campo vazio")
    caso("instrumento com Modo fora do domínio", inst(insts[-1], "modo", "Semiautomático"), P,
         "Semiautomático")
    caso("instrumento com idioma fora do quadro", inst(insts[-1], "idiomas", ["xx"]), P,
         "['xx'] fora")
    fcts0 = d["instrumentos"][insts[0]]["facetas"]
    caso("instrumento com faceta inexistente em FCTs",
         inst(insts[0], "facetas", fcts0[:-1] + [fcts0[-1] + "s"]), P, f"['{fcts0[-1]}s']")
    candidatas = [f for f in facetas
                  if all(len(i["facetas"]) > 1 for i in d["instrumentos"].values()
                         if f in i["facetas"])]
    if candidatas:
        alvo = candidatas[-1]

        def sem_instrumento(m):
            for i in m["controle_terminologico"]["instrumentos"]:
                i["facetas"] = [x for x in i["facetas"] if x != alvo]
        caso("faceta do quadro sem instrumento", sem_instrumento, P, "sem instrumento")
    else:
        caso("faceta do quadro sem instrumento", None, P, "sem instrumento")
    caminho0 = d["instrumentos"][insts[0]]["caminho"]
    caso("instrumento com marcador desconhecido no Caminho",
         inst(insts[0], "caminho", caminho0.rstrip("/") + "/{lingua}/services.php"), P,
         (insts[0], "marcador desconhecido {lingua}"))
    caso("instrumento com Caminho que não é URL",
         inst(insts[-1], "caminho", "endereco sem esquema"), P, "não é URL")

    for nome, mutante, codigo, trecho in casos:
        g.espera(nome, mutante, D, executa, codigo, trecho)

    def sigla_nova(m):
        base(m, sigla_ult)["sigla"] = sigla_ult + "x"
    sem_fonte = muta(D, sigla_nova)
    sementes_x = ctx.texto_sementes.replace(f'"{sigla_ult}"', f'"{sigla_ult}x"')
    g.espera("sigla de base sem pasta da base", sem_fonte, D,
             lambda m: conferir(com_dados(ctx, m).com_sementes(sementes_x)), P,
             (f"'{sigla_ult}x': pasta da base inexistente",))


def precedencia(ctx, g):
    """Parâmetro ausente do protocolo vale pelo padrão, com a origem registrada."""
    D = dados(ctx)
    origem = f"padrão ({ctx.config.nome})"

    def sem_parametro(nome):
        def mutar(m):
            antes = len(m["expressoes"].get("parametros", []))
            m["expressoes"]["parametros"] = [x for x in m["expressoes"].get("parametros", [])
                                             if x["parametro"] != nome]
            if len(m["expressoes"]["parametros"]) == antes:
                return False
        return mutar

    def sem_tabela(m):
        if "parametros" not in m["expressoes"]:
            return False
        del m["expressoes"]["parametros"]

    casos = [
        ("limiar sem linha na tabela vale pelo padrão", "limiar_recuperacao_sementes",
         muta(D, sem_parametro("limiar_recuperacao_sementes"))),
        ("capacidade de triagem sem linha na tabela vale pelo padrão", "capacidade_filtragem",
         muta(D, sem_parametro("capacidade_filtragem"))),
        ("tabela ausente: todos os parâmetros valem pelo padrão", None, muta(D, sem_tabela)),
    ]
    for nome, param, mutante in casos:
        if mutante is None or mutante == D:
            g.falha(f"mutação não aplicada: {nome}")
            continue
        cod, msgs = resultado(lambda: le_dados(ctx)(mutante))
        if cod != Saida.OK:
            g.falha(f"{nome}: leitura reprovou ({msgs[:1]})")
            continue
        parametros = le_dados(ctx)(mutante)["parametros"]
        alvos = [param] if param else list(PARAMETROS_QUALIDADE)
        erros = [(x, parametros[x]) for x in alvos
                 if parametros[x]["origem"] != origem
                 or parametros[x]["valor"] != ctx.config.valor(f"padroes.{x}")]
        g.testa(nome, not erros, repr(erros))


def estrutural(ctx, g):
    """Leituras que têm de APROVAR: o leitor não pode reprovar o que é válido, e lê o valor
    pelo campo, não pela posição."""
    D, d = dados(ctx), ctx.protocolo()
    le = le_dados(ctx)

    # Nome da faceta: o campo inteiro, hífen incluído; âncora lida do campo.
    errados = [(f["id"], f["nome"], faceta(D, f["id"])["nome"].strip())
               for f in d["facetas"] if f["nome"] != faceta(D, f["id"])["nome"].strip()]
    g.testa("nome de cada faceta lido inteiro, com hífen", not errados, repr(errados))
    g.testa("âncoras lidas do campo, na ordem do arquivo, com origem no protocolo",
            d["ancoras"] == [f["id"] for f in d["facetas"] if f["ancora"]]
            and bool(d["ancoras"])
            and d["parametros"]["ancoras"]["origem"] == "protocolo", repr(d["ancoras"]))

    # Parâmetros de qualidade: a tabela do protocolo prevalece; o valor e o uso são lidos
    # dela, e não do padrão do config.toml.
    for chave in PARAMETROS_QUALIDADE:
        p_ = d["parametros"][chave]
        g.testa(f"parâmetro `{chave}` lido da tabela, com o uso declarado e origem no "
                f"protocolo", p_["origem"] == "protocolo" and bool(p_["uso"]), repr(p_))

    def faixa(m):
        x = parametro(m, "sensibilidade")
        if x is None:
            return False
        x["valor"] = "7% a 19%"
    mut = muta(D, faixa)
    if mut is None:
        g.falha("mutação não aplicada: parâmetro `sensibilidade` ausente da tabela")
    else:
        cod, msgs = resultado(lambda: le(mut))
        p_mut = le(mut)["parametros"]["sensibilidade"] if cod == Saida.OK else {}
        g.testa("faixa declarada na tabela prevalece sobre o padrão",
                cod == Saida.OK and p_mut.get("valor") == [0.07, 0.19]
                and p_mut.get("origem") == "protocolo", f"{cod.name} {msgs[:1]} {p_mut!r}")

    g.testa("escada lida na ordem do arquivo, com classe e categoria",
            [x["degrau"] for x in d["escada"]] == [x["degrau"] for x in D["revocacao"]["escada"]]
            and all(x["classe"] in ("revocacao", "precisao") and x["categoria"]
                    for x in d["escada"]), repr(d["escada"][:2]))

    # As notas operacionais são prosa opcional e não lida: retirá-las aprova.
    def sem_notas(m):
        if "notas" not in m["expressoes"]:
            return False
        del m["expressoes"]["notas"]
    mut = muta(D, sem_notas)
    cod, msgs = resultado(lambda: le(mut)) if mut is not None else (None, ["sem notas"])
    g.testa("notas operacionais ausentes aprovam", cod == Saida.OK, f"{cod} {msgs[:1]}")

    dist = d["distribuicao"]
    g.testa("distribuição por base soma as incidências das sementes, sem papel",
            sum(dist["por_base"].values()) == dist["incidencias"]
            == sum(len(e["bases"]) for e in d["sementes"])
            and not any(k.startswith(("por_papel", "por_base_papel", "validacao_vazia"))
                        for k in dist), repr(dist))

    # Idiomas de um quadro em outra ordem: cada idioma continua lido pela chave.
    fid = d["facetas"][min(1, len(d["facetas"]) - 1)]["id"]
    idiomas = list(d["idiomas"])
    if len(idiomas) > 1:
        def inverte(m):
            q = quadro(m, fid)
            for r in LINHAS_CT:
                q[r.interno] = dict(reversed(list(q[r.interno].items())))
        mut = muta(D, inverte)
        cod, msgs = resultado(lambda: conferir_dados(ctx)(mut))
        mesmos = False
        if cod == Saida.OK:
            fm = next(f for f in le(mut)["tabelas"] if f["id"] == fid)
            fo = next(f for f in d["tabelas"] if f["id"] == fid)
            mesmos = all(fm["termos"][x] == fo["termos"][x] for x in idiomas)
        g.testa(f"quadro de {fid} com os idiomas em ordem inversa aprova e lê cada idioma "
                f"pela chave", cod == Saida.OK and mesmos, f"{msgs[:1]}")
    else:
        g.falha("quadro com idiomas em outra ordem: o protocolo tem um só idioma")

    # Critério "Não aplicável": é lido e fica fora da seleção. O critério que declara o
    # recorte, com a ação trocada, deixa de declará-lo, e o recorte cai no padrão.
    rec = _recorte(ctx, D)
    if rec:
        def nao_aplicavel(m):
            criterio(m, rec["id"])["acao"] = ACAO_NAO_APLICAVEL
        mut = muta(D, nao_aplicavel)
        cod, msgs = resultado(lambda: le(mut))
        if cod != Saida.OK:
            g.falha(f"critério com ação {ACAO_NAO_APLICAVEL!r}: leitura reprovou "
                    f"({msgs[:1]})")
        else:
            dm = le(mut)
            acao = next(c["acao"] for c in dm["criterios"] if c["id"] == rec["id"])
            r = dm["parametros"]["recorte_ano_min"]
            g.testa(f"critério com ação {ACAO_NAO_APLICAVEL!r} é lido e não declara o "
                    f"recorte (vale o padrão)",
                    acao == ACAO_NAO_APLICAVEL
                    and r["origem"] == f"padrão ({ctx.config.nome})"
                    and r["valor"] == ctx.config.valor("padroes.recorte_ano_min"),
                    f"ação {acao!r}, recorte {r!r}")
    else:
        g.falha("mutação não aplicada: critério com ação "
                f"{ACAO_NAO_APLICAVEL!r} (o protocolo não declara o recorte)")


@contextlib.contextmanager
def _gramatica_antiga(trocas):
    """A gramática com a troca aplicada: `{(objeto, atributo): valor}`. É a conferência
    desligada, que prova que o caso reprova pela regra e não por outra causa."""
    guardados = {(o, a): getattr(o, a) for (o, a) in trocas}
    for (o, a), v in trocas.items():
        setattr(o, a, v)
    try:
        yield
    finally:
        for (o, a), v in guardados.items():
            setattr(o, a, v)


def parametro_fora_do_dominio(ctx, g):
    """Parâmetro de qualidade com nome fora do domínio reprova com PROTOCOLO_ILEGIVEL,
    nomeando o nome e os admitidos. Com a conferência do esquema desligada, o caso deixa de
    reprovar."""
    D = dados(ctx)
    le = le_dados(ctx)
    alheio = "parametro_alheio"

    def renomeia(m):
        x = parametro(m, "capacidade_filtragem")
        if x is None:
            return False
        x["parametro"] = alheio
    mutante = muta(D, renomeia)
    nome = "parâmetro de nome alheio na tabela de parâmetros"
    trechos = (alheio, "fora do domínio")
    g.espera(nome, mutante, D, le, P, trechos)
    if mutante is not None:
        with _gramatica_antiga({(DE, "valida_esquema"): lambda *a, **k: None}):
            cod, msgs = resultado(lambda: le(mutante))
        g.testa(f"com o esquema desligado, o caso falha: {nome}",
                cod == Saida.OK or not all(x in " ".join(msgs) for x in trechos),
                f"{cod.name} {msgs[:1]}")


def excluidos(ctx, g):
    """Seção `[excluidos]`: ausente aprova e lê listas vazias; idioma fora do quadro, termo
    repetido, termo em caixa alta e termo que também consta de faceta no mesmo idioma
    reprovam com PROTOCOLO_ILEGIVEL nomeando `[excluidos]`, o idioma, o termo e, no conflito,
    a faceta. A leitura aceita devolve os excluídos fora de `d["tabelas"]`. Com a conferência
    desligada, o conflito deixa de reprovar (o caso falharia)."""
    from ..dominio import controle_terminologico as CT                # noqa: PLC0415
    from ..markdown import normaliza_termo                            # noqa: PLC0415
    from .dado_protocolo import sem_exclusao                          # noqa: PLC0415
    ctx = sem_exclusao(ctx)
    D, d = dados(ctx), ctx.protocolo()
    le = le_dados(ctx)
    idiomas = list(d["idiomas"])
    g.testa("`[excluidos]` ausente: a leitura aceita e não há termo excluído",
            d["excluidos"] == {i: [] for i in idiomas}, repr(d.get("excluidos")))

    usado = {normaliza_termo(t) for f in d["tabelas"] for i in idiomas
             for t in f["termos"][i]}
    livre = "termo excluido de ensaio"
    n = 1
    while normaliza_termo(livre) in usado:
        n += 1
        livre = f"termo excluido de ensaio {n}"

    def com(m):
        m["controle_terminologico"]["excluidos"] = {idiomas[0]: [livre]}

    aceito = muta(D, com)
    d2 = le(aceito)
    g.testa("`[excluidos]` aceito: o termo é lido por idioma e fica fora de `d[\"tabelas\"]`",
            d2["excluidos"][idiomas[0]] == [livre]
            and all(livre not in f["termos"][idiomas[0]] for f in d2["tabelas"]),
            repr(d2.get("excluidos")))

    fid, idioma, termo = next((f["id"], i, t) for i in idiomas for f in d["tabelas"]
                              for t in f["termos"][i] if t == t.lower())

    def conflito(m):
        m["controle_terminologico"]["excluidos"] = {idioma: [termo]}

    mut_conflito = muta(D, conflito)
    g.espera("termo em `[excluidos]` e em linha de faceta no mesmo idioma", mut_conflito, D,
             le, P, ("[excluidos]", idioma, termo, fid))

    def repetido(m):
        m["controle_terminologico"]["excluidos"] = {idiomas[0]: [livre, livre]}

    g.espera("termo repetido na mesma lista de `[excluidos]`", muta(D, repetido), D, le, P,
             ("[excluidos]", idiomas[0], livre, "repetido"))

    def caixa_alta(m):
        m["controle_terminologico"]["excluidos"] = {idiomas[0]: [livre[:1].upper() + livre[1:]]}

    g.espera("termo em caixa alta em `[excluidos]`", muta(D, caixa_alta), D, le, P,
             ("[excluidos]", idiomas[0], livre[:1].upper() + livre[1:], "caixa alta"))

    fora = "fr" if "fr" not in idiomas else "xx"
    for nome, valor in (("idioma fora do quadro em `[excluidos]`", {fora: [livre]}),
                        ("chave desconhecida em `[excluidos]`", {fora: [livre]})):
        def muta_fora(m, valor=valor):
            m["controle_terminologico"]["excluidos"] = valor
        g.espera(nome, muta(D, muta_fora), D, le, P, ("[excluidos]", fora))

    original = CT._excluidos_do_quadro
    CT._excluidos_do_quadro = lambda dado, quadros, langs: {i: [] for i in langs}
    try:
        cod, msgs = resultado(lambda: le(mut_conflito))
    finally:
        CT._excluidos_do_quadro = original
    g.testa("com a conferência de `[excluidos]` desligada, o conflito com a faceta deixa de "
            "reprovar (o caso falharia)", cod == Saida.OK, f"{cod.name} {msgs[:1]}")


def strx_e_exclusao(ctx, g):
    """STRX e exclusão nas expressões: STRX sobrando com `[excluidos]` vazia reprova no
    `protocolo validar --expressoes` nomeando a STRX a retirar, com a ação de regravar as
    strings; termo em `[excluidos]` sem STRX também reprova; a composição que cita STRX
    reprova PROTOCOLO_ILEGIVEL nomeando a expressão; `satisfaz_em` nega a pertinência com a
    faceta de exclusão atingida; a leitura legível e o relato mostram `AND NOT (STRX)` junto
    de cada expressão quando há exclusão."""
    from types import SimpleNamespace                             # noqa: PLC0415
    from ..coerencia import cmd_validar_protocolo                 # noqa: PLC0415
    from ..dominio.expressoes import FACETA_EXCLUIDOS, ID_STR_EXCLUIDOS  # noqa: PLC0415
    from ..dominio.termos import le_excecoes                      # noqa: PLC0415
    from ..geracao import esperada_str, texto_str                 # noqa: PLC0415
    from ..markdown import normaliza_termo                        # noqa: PLC0415
    from ..relatorio import composicao_legivel, relatorio          # noqa: PLC0415
    from . import acoes_de                                        # noqa: PLC0415
    from .dado_protocolo import sem_exclusao                      # noqa: PLC0415

    ctx = sem_exclusao(ctx)
    D, d = dados(ctx), ctx.protocolo()
    idiomas = list(d["idiomas"])
    idioma = "en" if "en" in idiomas else idiomas[0]
    usado = {normaliza_termo(t) for f in d["tabelas"] for i in idiomas
             for t in f["termos"][i]}
    livre = "benchmark"
    n = 1
    while normaliza_termo(livre) in usado:
        n += 1
        livre = f"benchmark {n}"
    declarada = (ctx.texto_termos.rstrip("\n") +
                 '\n\n[[termos]]\nfaceta = "excluidos"\n'
                 f'idioma = "{idioma}"\ntermo = "{livre}"\n'
                 'contagem = "nao_contavel"\norigem = "autoteste"\n')
    cx_t = ctx.com_termos(declarada)
    d_base = cx_t.protocolo()
    d_proj = {**d_base, "excluidos": {i: ([] if i != idioma else [livre])
                                      for i in idiomas}}
    termos_x, ind = esperada_str(d_proj, FACETA_EXCLUIDOS, le_excecoes(cx_t))
    str_x = texto_str(termos_x)
    g.testa("STRX esperada da seção [excluidos] sai sem indecidível para o termo do ensaio",
            not ind and termos_x == [livre], f"{termos_x} {ind}")

    def validar_expressoes(cx):
        return acoes_de(lambda: cmd_validar_protocolo(
            cx, SimpleNamespace(expressoes_atributo=True)))

    def so_strx(m):
        m["expressoes"]["strings"].append({"id": ID_STR_EXCLUIDOS,
                                           "faceta": FACETA_EXCLUIDOS, "string": str_x})
    cx_sobra = com_dados(cx_t, muta(D, so_strx))
    cod, texto, acoes = validar_expressoes(cx_sobra)
    g.testa("`[excluidos]` vazia com STRX gravada: `protocolo validar --expressoes` reprova "
            "nomeando a STRX a retirar",
            cod == R and "STRX" in texto and "a retirar" in texto,
            f"{cod.name} {texto[-220:]!r}")
    g.testa("STRX a retirar traz a ação de regravar as strings",
            any("termos validar --gravar" in a for a in acoes), f"{acoes!r}")

    def so_excluido(m):
        m["controle_terminologico"]["excluidos"] = {idioma: [livre]}
    cx_falta = com_dados(cx_t, muta(D, so_excluido))
    cod, texto, _ = validar_expressoes(cx_falta)
    g.testa("termo em `[excluidos]` sem STRX: `protocolo validar --expressoes` reprova "
            "nomeando a STRX ausente",
            cod == R and "STRX" in texto and "ausente" in texto,
            f"{cod.name} {texto[-220:]!r}")

    ident = d["executada"]
    def cita_strx(m):
        x = expressao(m, ident)
        x["composicao"] = x["composicao"] + f" AND NOT {ID_STR_EXCLUIDOS}"
    g.espera("composição que cita STRX",
             muta(D, cita_strx), D, le_dados(ctx), P,
             (ident, ID_STR_EXCLUIDOS, "exclusão é aplicada pela geração"))

    faceta_0 = d["facetas"][0]["id"]
    grupos = {ident: [[faceta_0]]}
    g.testa("`satisfaz_em` nega a pertinência quando a faceta de exclusão é atingida",
            DX.satisfaz_em(grupos, ident, {faceta_0})
            and not DX.satisfaz_em(grupos, ident, {faceta_0, FACETA_EXCLUIDOS}),
            f"{ident} {faceta_0}")

    def com_exclusao(m):
        m["controle_terminologico"]["excluidos"] = {idioma: [livre]}
        so_strx(m)
    D_ex = muta(D, com_exclusao)
    cx_ex = com_dados(cx_t, D_ex)
    d_ex = cx_ex.protocolo()
    relato_legivel = cx_ex.texto_relato or ""
    sufixo = f" AND NOT ({ID_STR_EXCLUIDOS})"
    composicoes = [x["composicao"] for x in D_ex["expressoes"]["expressoes"]]
    g.testa("a leitura legível mostra `AND NOT (STRX)` junto de cada expressão quando há "
            "exclusão",
            bool(composicoes)
            and all(c + sufixo in relato_legivel for c in composicoes),
            f"{[c for c in composicoes if c + sufixo not in relato_legivel][:1]}")
    linha_rel = next((x for x in relatorio(cx_ex, d_ex).splitlines()
                      if "expressões:" in x), "")
    legiveis = {ident_: composicao_legivel(g_) + sufixo
                for ident_, g_ in d_ex["expressoes"].items()}
    g.testa("o relato mostra `AND NOT (STRX)` junto de cada expressão quando há exclusão",
            bool(linha_rel)
            and all(f"{ident_}={c}" in linha_rel for ident_, c in legiveis.items()),
            linha_rel[-260:])
