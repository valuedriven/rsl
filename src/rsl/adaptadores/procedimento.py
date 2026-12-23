"""Geração do procedimento de busca de cada base, inteiro.

O procedimento (`procedimento.md` da pasta da base, `[execucao] buscas`) é saída:
`buscas gerar` mostra a diferença e, com `--gravar`, substitui o arquivo de forma
atômica; `buscas validar`
reprova o arquivo que difere do que se geraria. O esqueleto e o texto fixo são forma e vêm
da gramática; o que difere de base para base vem da fonte.
"""

import difflib
import itertools
import pathlib
import re
import string

from ..dominio.comum import normaliza
from ..dominio.expressoes import I_STR, PAPEL_GERAL
from ..dominio.revocacao import TITULO_OBJETIVOS
from . import esquema as A
from ..erros import ProtocoloInvalido, Reprovado, Uso
from ..dominio.sementes import autoria_exibida
from ..dominio.termos import FACETA_EXCLUIDOS, selo_do_quadro
from ..saida import Saida, detalhe, mais_grave, registra_resumo, reprova
from ..sincronia import diferenca_das_listas
from .composicao import Composicao, _cor, grupo
from .derivado import base_derivada
from .pasta import le_fonte, ordem_das_sondagens, semente_no_texto

# ------------------------------------------------------------------ texto gerado
def _tabela(colunas, linhas, centro=()):
    cab = "| " + " | ".join(colunas) + " |"
    sep = "| " + " | ".join(":---:" if i in centro else ":---" for i in range(len(colunas))) \
        + " |"
    return [cab, sep] + ["| " + " | ".join(x.replace("|", "\\|") for x in l) + " |"
                         for l in linhas]


def _estudo(s):
    return f"{autoria_exibida(s['autores'])} ({s['ano']})"


def _situacao(item):
    texto = A.SITUACAO_TEXTO[item["situacao"]]
    if item.get("citacao"):
        texto += f" ({item['citacao']})"
    if item.get("nota"):
        texto += f"; {item['nota']}"
    return texto


def _sondagem_celula(item):
    if item.get("sondagem"):
        return item["sondagem"]
    if item.get("sem_sondagem"):
        return f"sem sondagem: {item['sem_sondagem']}"
    return "—"




def _facetas_da_expressao(comp, ident):
    fonte, d = comp.fonte, comp.d
    partes = []
    for g in d["expressoes"][ident]:
        nomes = [f"{comp.faceta_de[x]}{' (' + fonte['composicao'][comp.faceta_de[x]]['cor'] + ')' if fonte['composicao'][comp.faceta_de[x]].get('cor') else ''}"
                 for x in g]
        partes.append(nomes[0] if len(nomes) == 1 else "(" + " OR ".join(nomes) + ")")
    return " AND ".join(partes)


def _prosa(fonte, nome):
    texto = fonte["prosa"].get(nome, "").strip("\n")
    if not texto:
        return []
    return [semente_no_texto(texto, fonte["doi_para_id"]), ""]


def variantes_previstas(d, fonte):
    """A subseção "Variantes previstas": orientação geral, grupos por classe e, em revocação
    e precisão, a ordem da escada do protocolo; dentro do degrau, a da declaração."""
    E, T = A.ESQUELETO, A.TEXTO_FIXO
    variantes = fonte["dado"].get("variantes") or []
    if not variantes:
        return []
    ori = d.get("orientacao")
    escada = {x["degrau"]: (k, x) for k, x in enumerate(d.get("escada") or [])}
    L = [E["s6_variantes"], ""]
    if ori:
        L += [T["s6_orientacao"].format(geral=ori["geral"], subsecao=TITULO_OBJETIVOS), ""]
    for classe in A.CLASSES_VARIANTE:
        da_classe = [v for v in variantes if v["classe"] == classe]
        if not da_classe:
            continue
        if classe in A.CLASSES_COM_DEGRAU:
            da_classe.sort(key=lambda v: escada[v["degrau"]][0])
        L += [E["s6_classe"].format(classe=A.CLASSE_TEXTO[classe]), ""]
        for v in da_classe:
            degrau = escada[v["degrau"]][1] if classe in A.CLASSES_COM_DEGRAU else None
            if degrau:
                L.append(E["s6_variante_degrau"].format(
                    degrau=degrau["degrau"], ajuste=degrau["ajuste"].rstrip("."),
                    titulo=v["titulo"]))
            else:
                L.append(E["s6_variante"].format(titulo=v["titulo"]))
            disparo = A.DISPARO_TEXTO[v["disparo"]]
            if v.get("nota_disparo"):
                disparo += T["s6_nota_disparo"].format(nota=v["nota_disparo"].strip())
            L += ["", T["s6_disparo"].format(texto=disparo),
                  T["s6_regra"].format(texto=A.REGRA_DA_CLASSE[classe])]
            if degrau and classe == "precisao" and A.NEGACAO.search(degrau["ajuste"]):
                L.append(T["s6_negacao"])
            L += ["", v["forma"].strip("\n"), ""]
    return L


def _resultado(fonte, sd):
    """O resultado vigente da sondagem `sd` no bloco de resultados da base, ou None."""
    return (fonte.get("resultados") or {}).get(sd)


def _situacoes(fonte):
    situacao = {s["elemento"]: s["situacao"] for s in fonte["dado"]["sintaxe"]}
    situacao.update({r["texto"]: r["situacao"]
                     for r in fonte["dado"].get("regras_de_montagem", [])})
    return situacao


def roteiro_da_sondagem(fonte, comp, sd, com_resultado=False):
    """Linhas do roteiro completo de uma sondagem, `#### <id> — <objetivo>`. A dependência
    de sondagem com resultado registrado vem marcada "(registrada)". O texto de cada consulta
    vem da composição: o literal, ou a consulta da expressão referida, com a origem e o
    número de caracteres na linha que precede o bloco. `com_resultado` acrescenta o
    resultado registrado vigente (só no roteiro impresso por `buscas sondar`)."""
    s = fonte["sondagens"][sd]
    situacao = _situacoes(fonte)
    L = [f"#### {sd} — {s['objetivo']}", ""]
    if s["elementos"]:
        L.append("**Elementos verificados:** " + "; ".join(
            f"{e} ({A.SITUACAO_TEXTO[situacao[e]].strip('*')})" for e in s["elementos"]) + ".")
    if s.get("depende_de"):
        L.append("**Depende de:** " + ", ".join(
            f"{x} (registrada)" if _resultado(fonte, x) else x
            for x in s["depende_de"]) + ".")
    L += ["", "**Pré-requisitos.**", ""] + [f"- {x}" for x in s["pre_requisitos"]] + [""]
    for k, (c, r) in enumerate(zip(s["consultas"], comp.sondagens[sd]), 1):
        origem = f" Texto de {r['origem']}." if r["origem"] else ""
        muda = f" Muda em relação ao controle: {c['muda']}." if c.get("muda") else ""
        L += [f"**Consulta {k} — {c['papel']}**, em {c['onde']}.{origem}{muda}", "",
              "```", r["texto"], "```", ""]
    L += ["**Passos.**", ""] + [f"{k}. {x}" for k, x in enumerate(s["passos"], 1)] + [""]
    L += ["**Observar.**", ""] + [f"- {x}" for x in s["observar"]] + [""]
    L += _tabela(("#", "Resultado", "Conclusão", "Estado"),
                 [(str(k), l["resultado"], l["conclusao"],
                   A.SITUACAO_TEXTO[l["estado"]].strip("*"))
                  for k, l in enumerate(s["leituras"], 1)], centro=(0,)) + [""]
    feitos = _resultado(fonte, sd) if com_resultado else None
    if feitos:
        L += ["**Resultados registrados.**", ""] + [
            f"- ({fonte['bd']}/{feitos.get('id')}) {feitos.get('data_hora')}: leitura "
            f"{feitos.get('leitura')}"] + [""]
    return L


def _linha_registrada(fonte, sd, feitos):
    """(sondagem, objetivo, leitura, conclusão, estado, citação) de uma sondagem com
    resultado registrado vigente (admitido na leitura: leitura declarada, selo que confere)."""
    s = fonte["sondagens"][sd]
    k = feitos["leitura"]
    leitura = s["leituras"][k - 1]
    return (sd, s["objetivo"], str(k), leitura["conclusao"],
            A.SITUACAO_TEXTO[leitura["estado"]].strip("*"), f"({fonte['bd']}/{feitos['id']})")


def sondagens_que_bloqueiam(fonte, comp):
    """Sondagens sem resultado que sustentam capacidade usada pela estratégia, na ordem do
    id, com as capacidades: {id da sondagem: [capacidade]}."""
    saida = {}
    for cap in comp.usadas:
        calc = (fonte.get("capacidades") or {}).get(cap) or {}
        sd = calc.get("sondagem")
        if sd and calc.get("estado") not in A.ESTADOS_APLICAVEIS and not _resultado(fonte, sd):
            saida.setdefault(sd, []).append(cap)
    return dict(sorted(saida.items(), key=lambda x: int(x[0][len(A.I_SD.prefixo):])))


def roteiro(fonte, comp):
    """Linhas da §7: o roteiro completo só das sondagens sem resultado registrado vigente
    que não bloqueiam a base, na ordem de `depende_de` e do id; e a tabela das registradas,
    uma linha por sondagem. A que sustenta capacidade usada sem lastro não entra: a base
    reprova na geração, e o roteiro dela sai por `buscas sondar` ou pela folha de sessão."""
    sondagens = fonte["sondagens"]
    if not sondagens:
        return [A.TEXTO_FIXO["s7_nenhuma"].format(sondagens=fonte["arquivos"]["sondagens"]),
                ""]
    bloqueiam = sondagens_que_bloqueiam(fonte, comp)
    ordem = ordem_das_sondagens(sondagens)
    feitas = {sd: _resultado(fonte, sd) for sd in ordem}
    a_executar = [sd for sd in ordem if not feitas[sd] and sd not in bloqueiam]
    registradas = [sd for sd in ordem if feitas[sd]]
    L = []
    if a_executar:
        L += [A.ESQUELETO["s7_sondagens"], "",
              A.TEXTO_FIXO["s7_seguranca"].format(sigla=fonte["sigla"]), ""]
        for sd in a_executar:
            L += roteiro_da_sondagem(fonte, comp, sd)
    if registradas:
        L += [A.ESQUELETO["s7_registradas"], "",
              A.TEXTO_FIXO["s7_registradas"].format(sigla=fonte["sigla"],
                                                    sondagens=fonte["arquivos"]["sondagens"]),
              ""]
        L += _tabela(A.ESQUELETO["s7_registradas_colunas"],
                     [_linha_registrada(fonte, sd, feitas[sd]) for sd in registradas]) + [""]
    return L


def _capacidades(fonte):
    """Linhas da tabela de capacidades da §1: o estado calculado e o elemento que o sustenta,
    com a sondagem dele."""
    return [(cap, c["estado"], c["elemento"], c.get("sondagem") or "—")
            for cap, c in (fonte.get("capacidades") or {}).items()]


def texto_procedimento(ctx, d, fonte, comp):
    """O procedimento inteiro, como texto, nas sete seções da gramática."""
    E, T, dado = A.ESQUELETO, A.TEXTO_FIXO, fonte["dado"]
    sigla, executada = fonte["sigla"], d[PAPEL_GERAL]
    L = [E["titulo"].format(nome=fonte["nome"]), "",
         T["aviso"].format(sigla=sigla, fonte=f"{fonte['pasta']}/",
                           selo=selo_do_quadro(ctx, d)), ""]

    # §1 — estado de verificação da sintaxe e capacidades
    L += [E["s1"], ""]
    L += _tabela(E["s1_colunas"], [(s["elemento"], s["categoria"], _situacao(s),
                                    s.get("fonte") or "—", _sondagem_celula(s))
                                   for s in dado["sintaxe"]]) + [""]
    L += _prosa(fonte, "notas_sintaxe")
    L += [E["s1_capacidades"], ""]
    capacidades = _capacidades(fonte)
    L += (_tabela(E["s1_capacidades_colunas"], capacidades) if capacidades
          else ["Nenhuma capacidade declarada."]) + [""]
    L += [E["separador"], ""]

    # §2 — critérios de elegibilidade e sua implementação
    L += [E["s2"], ""]
    L += _tabela(E["s2_colunas"], [(c["rotulo"], " / ".join(c["ids"]),
                                    A.DESTINO_TEXTO[c["destino"]], c["como"])
                                   for c in dado["criterios"]], centro=(1,)) + [""]
    L += [E["separador"], ""]

    # §3 — strings por faceta e declaração de cobertura
    mapa = " · ".join(f"**{f['id']}**{_cor(fonte, f['id'])}" for f in d["facetas"])
    L += [E["s3"], "", T["s3_intro"].format(mapa=mapa), "", E["s3_declaracao"], "",
          T["s3_declaracao"].format(estrategia=fonte["arquivos"]["estrategia"]), ""]
    cob = dado["cobertura"]
    plural = cob["plural"] if isinstance(cob["plural"], str) else \
        "; ".join(f"{i}: {v}" for i, v in cob["plural"].items())
    derivacoes = cob.get("derivacoes") or []
    L += _tabela(("Parâmetro", "Valor"), [
        ("idiomas", "; ".join(f"{fid}: {', '.join(v)}" for fid, v in cob["idiomas"].items())),
        ("plural", plural),
        ("teto de caracteres", str(cob["teto"])),
        ("derivações", " e ".join(derivacoes) if derivacoes else "nenhuma")]) + [""]
    if dado.get("reducao"):
        L += [T["s3_reducao"], ""]
        L += _tabela(("Faceta", "Termo fora da string", "Motivo"),
                     [(r["faceta"], r["termo"], r["motivo"]) for r in dado["reducao"]]) + [""]
    ancoras = set(d["ancoras"])
    for f in d["facetas"]:
        fid = f["id"]
        s = comp.strings[fid]
        n = s["id"][len(I_STR.prefixo):]
        extra = " — **âncora obrigatória**" if fid in ancoras else ""
        radical = f" — forma radical: {s['rotulo']}" if s.get("radical") else ""
        L += [f"### `{s['id']}` — string `#{n}` —{_cor(fonte, fid)} {fid} — {f['nome']}"
              f"{radical}{extra}", "", "```",
              grupo(s["termos"], s["campo"], s["forma"], comp.aspas), "```", ""]
        for sub in (x for x in comp.subconjuntos.values() if x["faceta"] == fid):
            m = sub["id"][len(I_STR.prefixo):]
            L += [f"### `{sub['id']}` — string `#{m}` —{_cor(fonte, fid)} {fid} — "
                  f"{sub['rotulo']}", "", "```",
                  grupo(sub["termos"], sub["campo"], sub["forma"], comp.aspas), "```", ""]
    if comp.exclusao:
        neg = comp.negacao or {}
        campo = neg.get("campo", "")
        forma = neg.get("forma", A.FORMA_ENVOLVE)
        s_ex = d["strings"][FACETA_EXCLUIDOS]
        n_ex = s_ex["id"][len(I_STR.prefixo):]
        L += [f"### `{s_ex['id']}` — string `#{n_ex}` — {FACETA_EXCLUIDOS}", "", "```",
              grupo(comp.exclusao_termos, campo, forma, comp.aspas), "```", ""]
    L += [E["separador"], ""]

    # §4 — expressões e consultas operacionais
    L += [E["s4"], "", "```"]
    linhas = []
    for ident, grupos in sorted(d["expressoes"].items(), key=lambda x: int(x[0][2:])):
        partes = [f"#{g[0][3:]}" if len(g) == 1 else
                  "(" + " OR ".join(f"#{x[3:]}" for x in g) + ")" for g in grupos]
        linhas.append((f"{ident} = {' AND '.join(partes)}",
                       A.ESTATUTO_PAPEL.get(PAPEL_GERAL if ident == executada else "", "")))
    largura = max(len(a) for a, _ in linhas) + 5
    L += [(a.ljust(largura) + b).rstrip() for a, b in linhas] + ["```", ""]
    por_estatuto = {}
    for e in comp.expressoes.values():
        por_estatuto.setdefault(e["estatuto"], []).append(e["id"])
    L += _tabela(("Expressão", "Execução"),
                 [(", ".join(f"**{x}**" for x in sorted(por_estatuto[k],
                                                        key=lambda y: int(y[2:]))),
                   A.EXECUCAO_TEXTO[k]) for k in A.ESTATUTOS if k in por_estatuto]) + [""]
    if dado.get("regras_de_montagem"):
        L += [E["s4_montagem"], ""]
        L += _tabela(("Regra", "Situação", "Sondagem"),
                     [(r["texto"], _situacao(r), _sondagem_celula(r))
                      for r in dado["regras_de_montagem"]]) + [""]
    if fonte["prosa"].get("estrategia_de_proximidade"):
        L += [E["s4_proximidade"], ""] + _prosa(fonte, "estrategia_de_proximidade")
    titulos = {e["id"]: e["titulo"] for e in dado["execucao"]["expressoes"]}
    for ident in sorted(comp.expressoes, key=lambda x: int(x[2:])):
        e = comp.expressoes[ident]
        L += [f"### {ident} ({titulos[ident]})", "",
              f"*{A.ESTATUTO_FRASE[e['estatuto']]}* **Facetas:** "
              f"{_facetas_da_expressao(comp, ident)}", ""]
        unica = len(e["consultas"]) == 1 and e["consultas"][0]["id"].isdigit()
        for c in e["consultas"]:
            if not unica:
                L += [f"**Consulta {c['id']} — {c['rotulo']}**", ""]
            L += ["```", c["texto"], "```", ""]
    L += [E["separador"], ""]

    # §5 — conjunto-semente e procedimento de recuperação das sementes
    obs = {normaliza(s["doi"]): s["observacao"] for s in dado.get("sementes", [])
           if s.get("doi")}
    L += [E["s5"], "", T["s5_intro"], ""]
    L += _tabela(("#", "Estudo", "DOI ou identificador", "Observação"),
                 [(s["id"], _estudo(s), f"`{s['doi']}`" if s.get("doi") else "—",
                   obs.get(normaliza(s.get("doi")), "—"))
                  for s in d["sementes"] if sigla in s["bases"]],
                 centro=(0,)) + [""]
    L += [T["s5_procedimento"].format(executada=executada), "", T["s5_limiar"], ""]
    L += _prosa(fonte, "notas_sementes")
    L += [E["separador"], ""]

    # §6 — instruções de execução, exportação, registro, variantes e ressalvas
    L += [E["s6"], ""]
    L.append(f"{A.LINHA_EXECUCAO} {A.FORMA_EXECUCAO_TEXTO[dado['execucao']['forma']]}")
    if "fidelidade" in por_estatuto:
        L.append(T["fidelidade"].format(expressoes="/".join(por_estatuto["fidelidade"])))
    L.append(T["retorno_zero"].format(executada=executada))
    L.append("")
    L += _prosa(fonte, "notas_execucao")
    L += [E["s6_como"], ""] + _prosa(fonte, "como_executar")
    L += variantes_previstas(d, fonte)
    if dado.get("ressalvas"):
        L += [E["s6_ressalvas"], ""]
        L += [f"{k}. {r}" for k, r in enumerate(dado["ressalvas"], 1)] + [""]
    L += [E["separador"], ""]

    # §7 — sondagens pendentes e registradas
    L += [E["s7"], ""]
    L += roteiro(fonte, comp)
    return "\n".join(L).rstrip("\n") + "\n"


# --------------------------------------------------------------------- geração
def composicao_da_base(ctx, d, sigla, flexao=True, lastro=True):
    """(fonte, composição) da base; a flexão indecidível reprova nomeando a base, e, com
    `lastro`, a capacidade usada sem lastro. ProtocoloInvalido ou Reprovado sobem.

    A leitura é a de `da_base`: com `lastro`, a composição vem do derivado memoizado, pela
    mesma chave de conteúdo; sem ele, a composição é a corrente, que acumula as faltas."""
    from . import da_base                                               # noqa: PLC0415
    base = da_base(ctx, d, sigla, flexao=flexao, lastro=lastro)
    return base.fonte, base.composicao


def gera_base(ctx, d, sigla, flexao=True):
    """(fonte, composição, texto) da base; ProtocoloInvalido ou Reprovado sobem. Os
    resultados das sondagens vêm do bloco de resultados da própria base."""
    fonte, comp = composicao_da_base(ctx, d, sigla, flexao=flexao)
    return fonte, comp, texto_procedimento(ctx, d, fonte, comp)


def secao_de(linhas, idx):
    """O título de seção (`## …`) que contém a linha `idx`."""
    for i in range(idx, -1, -1):
        if i < len(linhas) and linhas[i].startswith("## "):
            return linhas[i][3:]
    return "início"


def diferenca(atual, novo):
    """Linhas legíveis da diferença, agrupadas por seção, com os termos a acrescentar e a
    retirar em cada bloco."""
    a, b = (atual or "").splitlines(), novo.splitlines()
    saida, ultima = [], None
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        sec = secao_de(b, j1) if j1 < len(b) else secao_de(a, i1)
        if sec != ultima:
            saida.append(f"  [§ {sec}]")
            ultima = sec
        velhas, novas = a[i1:i2], b[j1:j2]
        if len(velhas) == len(novas) == 1 and " OR " in velhas[0] + novas[0]:
            # O termo de campo (`campo:"locução"`) é uma unidade: partido nas aspas, um
            # pedaço já presente noutro termo esconderia o acréscimo ou a retirada.
            termo = r'[^\s()"]*"[^"]*"|[^\s()"]+'
            ta = set(re.findall(termo, velhas[0]))
            tb = set(re.findall(termo, novas[0]))
            mais, menos = sorted(tb - ta), sorted(ta - tb)
            saida.append(f"    bloco na linha {j1 + 1}: +{len(mais)} −{len(menos)} "
                         f"{('acrescenta ' + ', '.join(mais[:12])) if mais else ''}"
                         f"{' ; retira ' + ', '.join(menos[:12]) if menos else ''}")
            continue
        for x in velhas:
            saida.append(f"    - {x[:150]}")
        for x in novas:
            saida.append(f"    + {x[:150]}")
    return saida


def primeira_divergente(atual, novo):
    a, b = (atual or "").splitlines(), novo.splitlines()
    for k, (x, y) in enumerate(itertools.zip_longest(a, b), 1):
        if x != y:
            return k, x, y
    return None


def selo_gravado(texto):
    """O selo do quadro registrado no aviso do procedimento; None sem ele. É a única leitura
    do selo gravado: `buscas validar` e `protocolo validar` a usam."""
    m = re.search(A.SELO_DO_AVISO, texto or "")
    return m.group(1) if m else None


def problemas_igualdade(ctx, d):
    """[(sigla, texto)] do procedimento gravado que difere da geração ou não existe. A base
    cuja fonte não se lê não entra aqui: já reprova pela leitura."""
    saida = []
    for b in d["bases"]:
        sigla = b["sigla"]
        try:
            _, _, novo = gera_base(ctx, d, sigla)
        except (ProtocoloInvalido, Reprovado):
            continue
        atual = ctx.procedimento(sigla, b["procedimento"])
        correcao = f"`python3 -m rsl buscas gerar --base {sigla} --gravar`"
        if atual is None:
            saida.append((sigla, f"procedimento de busca {b['procedimento']} não existe; gerar com "
                                 f"{correcao}"))
            continue
        selo, gravado = selo_do_quadro(ctx, d), selo_gravado(atual)
        if gravado != selo:
            saida.append((sigla, f"procedimento de busca {b['procedimento']} "
                                 + ("sem o selo do quadro" if gravado is None else
                                    f"com o selo {gravado} do quadro anterior (atual {selo})")
                                 + f"; gerar com {correcao}"))
            continue
        div = primeira_divergente(atual, novo)
        if div:
            k, x, _ = div
            saida.append((sigla, f"procedimento de busca {b['procedimento']} difere da geração a "
                                 f"partir da linha {k} ({(x or '')[:70]!r}); o procedimento "
                                 f"é saída — corrigir na fonte e gerar com {correcao}"))
    return saida


def _ensaio_flexoes(comp):
    linhas = []
    por = {}
    for fid, termo, forma, origem, idioma in comp.flexoes:
        por.setdefault((fid, idioma), []).append(f"{forma} ({origem})")
    for (fid, idioma), fs in sorted(por.items()):
        linhas.append(f"  formas de número em {fid}, {idioma}: {', '.join(fs)}")
    return linhas


def _ensaio_derivacoes(comp):
    """Variantes do engine que entraram na string da base, com a classe e a origem."""
    linhas = []
    por = {}
    for fid, termo, classe, origem, estado in comp.derivacoes:
        por.setdefault(fid, []).append(f"{termo} ({classe}: {origem}; {estado})")
    for fid, vs in sorted(por.items()):
        linhas.append(f"  variantes do engine em {fid}: {', '.join(vs)}")
    return linhas


def releitura(ctx):
    """Contexto que relê do disco o que não é cópia em memória (o autoteste injeta a
    mudança da fonte entre a leitura e a gravação por aqui)."""
    return ctx.com_procedimentos({})


def gera(ctx, siglas=None, gravar=False, saida=print):
    """Ensaio (diferença) ou gravação dos procedimentos. Devolve o código de saída."""
    d = ctx.protocolo()
    todas = [b["sigla"] for b in d["bases"]]
    siglas = siglas or todas
    codigo = Saida.OK
    sem_diferenca = com_diferenca = gravadas = recusadas = 0
    for sigla in siglas:
        b = next(x for x in d["bases"] if x["sigla"] == sigla)
        try:
            fonte, comp, novo = gera_base(ctx, d, sigla)
        except (ProtocoloInvalido, Reprovado) as e:
            saida(f"== {sigla} ({b['procedimento']})")
            if isinstance(e, Reprovado):
                e.relata()
            saida(f"  {e}")
            saida("  Nada foi gravado para esta base.")
            codigo = mais_grave(codigo, e.codigo)
            recusadas += 1
            continue
        atual = ctx.procedimento(sigla, b["procedimento"])
        conferencia = list(_ensaio_derivacoes(comp)) + list(_ensaio_flexoes(comp))
        if atual == novo:
            sem_diferenca += 1
            detalhe(f"== {sigla} ({b['procedimento']})", *conferencia,
                    "  Sem diferença: o procedimento gravado é o gerado.", emite=saida)
            continue
        com_diferenca += 1
        saida(f"== {sigla} ({b['procedimento']})")
        detalhe(*conferencia, emite=saida)
        for linha in diferenca_das_listas(sigla, comp, atual, novo):
            saida(linha)
        for linha in diferenca(atual, novo):
            saida(linha)
        if not gravar:
            saida("  Ensaio: nada foi gravado.")
            codigo = mais_grave(codigo, reprova(
                f"executar `python3 -m rsl buscas gerar --base {sigla} --gravar`"))
            continue
        # Relê as fontes imediatamente antes de gravar: fonte que mudou recusa a gravação.
        _, _, de_novo = gera_base(releitura(ctx), d, sigla)
        if de_novo != novo:
            saida("  Gravação recusada: a fonte mudou durante a execução. Nada foi gravado.")
            codigo = mais_grave(codigo, reprova(
                f"corrigir a causa da mudança na fonte da base {sigla} "
                f"(`{ctx.config.fonte(sigla)}/`) e repetir `python3 -m rsl buscas gerar "
                f"--base {sigla} --gravar`"))
            recusadas += 1
            continue
        relido = ctx.grava_procedimento(sigla, b["procedimento"], novo)
        if relido != novo:
            raise Reprovado(
                f"{sigla}: o arquivo relido difere do gerado",
                acao=f"conferir `{b['procedimento']}` e repetir `python3 -m rsl buscas gerar "
                     f"--base {sigla} --gravar`")
        saida(f"  Gravado: {b['procedimento']}.")
        gravadas += 1
    resumo = (f"{len(siglas)} base(s): {sem_diferenca} sem diferença, {com_diferenca} "
              f"com diferença, {gravadas} gravada(s), {recusadas} recusada(s)")
    if gravadas:
        registra_resumo(f"gerado e gravado: {resumo}; os demais procedimentos sem "
                        f"diferença permanecem como estavam")
    else:
        registra_resumo(f"conferido: {resumo}; nada foi gravado")
    return codigo


def imprime_sondagem(ctx, sigla, sd, saida=print):
    """O roteiro completo da sondagem `sd` da base, com o resultado vigente; nada se grava.
    Sondagem inexistente no roteiro da base sai com USO. A base bloqueada por capacidade sem
    lastro também imprime: é o roteiro que a desbloqueia."""
    d = ctx.protocolo()
    b = next(x for x in d["bases"] if x["sigla"] == sigla)
    fonte, comp = composicao_da_base(ctx, d, sigla, lastro=False)
    if sd not in fonte["sondagens"]:
        raise Uso(f"sondagem {sd!r} não existe no roteiro de {b['id']} {sigla!r} "
                  f"({sorted(fonte['sondagens'], key=lambda x: int(x[len(A.I_SD.prefixo):]))})")
    for linha in roteiro_da_sondagem(fonte, comp, sd, com_resultado=True):
        saida(linha)
    registra_resumo(f"conferido: roteiro da sondagem {sd} de {sigla} ({b['id']}), com o "
                    f"resultado vigente; nada foi gravado")
    return Saida.OK


def cmd_gerar(ctx, a):
    d = ctx.protocolo()
    todas = [b["sigla"] for b in d["bases"]]
    if a.base and a.base not in todas:
        raise Uso(f"base {a.base!r} não consta da tabela de bases do protocolo ({todas})")
    return gera(ctx, [a.base] if a.base else None, gravar=a.gravar)

