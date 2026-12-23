"""Autoteste da atribuição da reprovação na cascata, do `comando` das arestas e de
`dependencias atualizar`.

A cascata roda sobre o contexto do autoteste (documento corrente coerente), com o defeito
injetado em memória: a pasta de uma base ilegível, uma reprovação que não nomeia componente,
uma que nomeia QT de uma faceta. `dependencias atualizar` roda com executor e recarga simulados:
nenhum comando grava em disco.
"""

import contextlib
import dataclasses
import io
import tomllib

from ..avaliacao import esquema as AE
from ..avaliacao import comandos as C
from ..avaliacao import registro as R
from ..avaliacao import rubrica as RUB
from ..erros import ErroRSL
from ..saida import Saida, em_verboso
from .fontes import com_arquivos
from . import dado_protocolo as DP

P = Saida.PROTOCOLO_ILEGIVEL


def _quieto(funcao):
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            r = funcao()
    except ErroRSL as e:
        return Saida(e.codigo), out.getvalue() + str(e)
    return r, out.getvalue()


@contextlib.contextmanager
def _trocada(modulo, nome, valor):
    original = getattr(modulo, nome)
    setattr(modulo, nome, valor)
    try:
        yield
    finally:
        setattr(modulo, nome, original)


@contextlib.contextmanager
def _check(ident, problemas):
    """A verificação de construção `ident` devolvendo `problemas`."""
    v = R.CHECKS[ident]
    with _trocada(R, "CHECKS", {**R.CHECKS, ident: dataclasses.replace(
            v, executa=lambda _ctx: list(problemas))}):
        yield


def _arestas(itens, verificacao):
    return {(x["de"], x["para"]): x["estado"] for x in itens
            if x["verificacao"] == verificacao}


def atribuicao(ctx, g):
    r = RUB.carrega(ctx)
    d = ctx.protocolo()
    itens, por_comp, soltas, cod = C.cascata(ctx, r, d)
    g.testa("contexto do autoteste: nenhuma reprovação de construção de partida",
            not por_comp and not soltas, f"{list(por_comp)} {soltas[:1]}")

    # Pasta ilegível de uma base: a reprovação de `documento_coerente` nomeia a base, cabe
    # ao ADP e não a FCT → QT nem a FCTn → QTn.
    sigla = d["bases"][-1]["sigla"]
    bruta = ctx.fonte_bruta(sigla, ctx.config.fonte(sigla))
    arquivos = dict(bruta["arquivos"])
    arquivos["adaptador"] = "isto não é TOML ["
    cx = com_arquivos(ctx, sigla, arquivos)

    def roda(cx_=cx):
        return C.cascata(cx_, r, cx_.protocolo())
    itens, por_comp, soltas, cod = roda()
    doc = _arestas(itens, "documento_coerente")
    da_base = [p for v, p in por_comp.get("ADP", []) if v == "documento_coerente"]
    g.testa(f"pasta ilegível da base {sigla}: as arestas de `documento_coerente` saem "
            f"`ok na aresta`", doc and set(doc.values()) == {"ok na aresta"}, f"{doc}")
    todas = [(c, v, p) for c, xs in por_comp.items() for v, p in xs]
    g.testa(f"pasta ilegível da base {sigla}: a reprovação aparece uma vez, sob ADP",
            da_base and all(sigla in p for p in da_base)
            and len(todas) == len(set(todas))
            and not any(sigla in p for c, v, p in todas
                        if v == "documento_coerente" and c != "ADP"),
            f"{list(por_comp)} {da_base[:1]}")
    g.testa("a cascata com reprovação localizada termina com REPROVADO",
            cod == Saida.REPROVADO, cod.name)
    evid = next(x["evidencia"] for x in itens if x["verificacao"] == "documento_coerente")
    g.testa("a aresta `ok na aresta` remete à reprovação sob o componente", "ADP" in evid,
            evid)
    with _trocada(R, "componentes_nomeados", lambda *a: set()):
        itens2, *_ = roda()
    g.testa("com a localização desligada, o caso falharia (as arestas não saem `ok na "
            "aresta`)", set(_arestas(itens2, "documento_coerente").values())
            != {"ok na aresta"})
    with _trocada(C, "da_aresta", lambda a, comps: True):
        itens3, *_ = roda()
    g.testa("com a atribuição a toda aresta (a regra antiga), o caso falharia",
            "defasado" in _arestas(itens3, "documento_coerente").values())

    # Reprovação que não nomeia componente: uma vez, e nenhuma aresta sai `ok` por ela.
    with _check("documento_coerente", ["reprovação sintética sem nome do grafo"]):
        itens, por_comp, soltas, cod = C.cascata(ctx, r, d)
    estados = set(_arestas(itens, "documento_coerente").values())
    g.testa("reprovação não localizada: listada uma vez, sem componente",
            len(soltas) == 1 and not por_comp, f"{soltas} {list(por_comp)}")
    g.testa("reprovação não localizada: nenhuma aresta da verificação sai `ok` nem "
            "`defasado`", estados and not estados & {"ok", "ok na aresta", "defasado"},
            f"{estados}")
    g.testa("reprovação não localizada: REPROVADO", cod == Saida.REPROVADO, cod.name)

    # Reprovação que nomeia a faceta: cabe à aresta dela e à genérica, não às outras.
    fct = d["facetas"][0]["id"]
    n = fct[len("FCT"):]
    with _check("documento_coerente", [f"faceta {fct}: termo sintético fora do QT{n}"]):
        itens, por_comp, soltas, cod = C.cascata(ctx, r, d)
    doc = _arestas(itens, "documento_coerente")
    outras = {k: v for k, v in doc.items() if k not in ((fct, f"QT{n}"), ("FCT", "QT"))}
    g.testa(f"reprovação de {fct}: defasa {fct} → QT{n} e FCT → QT, e as demais saem "
            f"`ok na aresta`",
            doc.get((fct, f"QT{n}")) == "defasado" and doc.get(("FCT", "QT")) == "defasado"
            and outras and set(outras.values()) == {"ok na aresta"}, f"{doc}")


def comando_da_aresta(ctx, g):
    dado = tomllib.loads(ctx.texto_avaliacao)
    alvo = next(a for a in dado["arestas"] if a["de"] == "ADP" and a["para"] == "PROC")
    alvo["comando"] = "buscas importar"
    cod, texto = _quieto(lambda: RUB.le_dado(dado))
    g.testa("comando fora do conjunto reprova o grafo com PROTOCOLO_ILEGIVEL, nomeando a "
            "aresta e o comando",
            cod == P and "ADP → PROC" in texto and "buscas importar" in texto,
            f"{cod} {texto[-160:]}")
    with _trocada(RUB, "comando_fora", lambda a: None):
        cod2, _ = _quieto(lambda: RUB.le_dado(dado))
    g.testa("com a recusa do comando desligada, o caso falharia", cod2 != P, f"{cod2}")
    alvo.pop("comando")
    manual = next(a for a in dado["arestas"] if a["tipo"] == "manual")
    manual["comando"] = "expressoes gerar"
    cod, texto = _quieto(lambda: RUB.le_dado(dado))
    g.testa("comando em aresta manual reprova com PROTOCOLO_ILEGIVEL",
            cod == P and f"{manual['de']} → {manual['para']}" in texto, f"{cod} {texto[-120:]}")
    manual.pop("comando")
    remedir = next(a for a in dado["arestas"] if a["de"] == "EXEC" and a["para"] == "MET")
    remedir["comando"] = "buscas gerar"
    cod, texto = _quieto(lambda: RUB.le_dado(dado))
    g.testa("comando em aresta `remedir` (EXEC → MET) reprova com PROTOCOLO_ILEGIVEL, "
            "nomeando a aresta e o comando",
            cod == P and "EXEC → MET" in texto and "buscas gerar" in texto,
            f"{cod} {texto[-160:]}")
    remedir.pop("comando")
    cod, texto = _quieto(lambda: RUB.le_dado(dado))
    g.testa("o grafo corrente, com os comandos declarados, é lido",
            not isinstance(cod, Saida) or cod != P, texto[-120:])
    g.testa("a gramática declara o conjunto fechado dos comandos",
            set(AE.COMANDOS_DE_REGENERACAO) == {"expressoes gerar", "buscas gerar",
                                                "projeto gerar"})

    # Caminho da tabela seguido das opções declaradas: aceito; opção não declarada reprova.
    guia = next(a for a in dado["arestas"] if a["de"] == "GUIA" and a["para"] == "CAT")
    original = guia["comando"]
    cod, texto = _quieto(lambda: RUB.le_dado(dado))
    g.testa("o comando `projeto gerar --catalogo` (caminho da tabela + opção declarada) é "
            "aceito", not isinstance(cod, Saida) or cod != P, texto[-120:])
    guia["comando"] = "projeto gerar --nao-declarada"
    cod, texto = _quieto(lambda: RUB.le_dado(dado))
    g.testa("opção não declarada no comando reprova com PROTOCOLO_ILEGIVEL, nomeando a "
            "aresta e o comando",
            cod == P and "GUIA → CAT" in texto and "--nao-declarada" in texto,
            f"{cod} {texto[-160:]}")
    with _trocada(RUB, "comando_fora", lambda a: None):
        cod2, _ = _quieto(lambda: RUB.le_dado(dado))
    g.testa("com a recusa do comando desligada, o caso da opção não declarada falharia",
            cod2 != P, f"{cod2}")
    guia["comando"] = original


def atualizar(ctx, g):
    d = ctx.protocolo()
    fct = d["facetas"][-1]["id"]
    # STR que só difere da gerada: sem o primeiro termo, todos os demais do próprio QT (o
    # termo inventado reprovaria também a pertença ao QT, que é de outra aresta).
    termos = d["strings"][fct]["termos"][1:]
    defasado = DP.com_dados(ctx, DP.troca_string(DP.textos(ctx), fct, lambda _: "(" + " OR ".join(
        f'"{x}"' for x in termos) + ")"))
    n = fct[len("FCT"):]
    estado = {"ctx": defasado}
    executados = []

    def executor(resultado=Saida.OK, regenera=True):
        def ex(comando, _ctx):
            executados.append(comando)
            if regenera:
                estado["ctx"] = ctx
            return resultado
        return ex

    def roda(gravar, ex=None, verbose=False):
        executados.clear()
        estado["ctx"] = defasado

        def com_modo():
            with em_verboso(verbose):
                return C.atualiza(defasado, gravar=gravar, executor=ex or executor(),
                                  recarrega=lambda: estado["ctx"])

        return _quieto(com_modo)

    cod, out = roda(False)
    g.testa(f"ensaio: lista QT{n} → STR{n} com `expressoes gerar`, e nenhum comando é "
            f"executado", cod == Saida.OK and f"QT{n} → STR{n}" in out
            and "expressoes gerar" in out and not executados and "nada foi gravado" in out,
            f"{cod} {executados} {out[-200:]}")
    cod, out = roda(True)
    g.testa("regeneração em cadeia: executa `expressoes gerar` uma vez, confere a aresta e "
            "termina com OK", cod == Saida.OK and executados == ["expressoes gerar"]
            and f"QT{n} → STR{n}" in out and "PARADA" not in out,
            f"{cod} {executados} {out[-300:]}")
    g.testa("regeneração em cadeia: lista `EXEC → MET` como `remedir`, pendente, e não o "
            "executa", "EXEC → MET: remedir" in out
            and set(executados) <= set(AE.COMANDOS_DE_REGENERACAO), out[-300:])
    cod, out = roda(True, executor(Saida.DADOS, regenera=False))
    g.testa("parada no primeiro comando que falha: o código do comando, sem executar as "
            "seguintes", cod == Saida.DADOS and len(executados) == 1 and "PARADA" in out,
            f"{cod} {executados} {out[-200:]}")
    g.testa("comando que falha sem regenerar: a aresta reconferida sai `continua defasada`",
            "continua defasada" in out and "alheia a esta aresta" not in out, out[-300:])
    cod, out = roda(True, executor(Saida.PROTOCOLO_ILEGIVEL, regenera=True))
    g.testa("comando que falha depois de regenerar a aresta: o código é o do comando, e a "
            "saída diz que ele vem de parte alheia à aresta",
            cod == Saida.PROTOCOLO_ILEGIVEL and len(executados) == 1
            and "alheia a esta aresta" in out, f"{cod} {executados} {out[-300:]}")
    cod, out = roda(True, executor(Saida.OK, regenera=False))
    g.testa("parada na aresta que continua defasada depois do comando: REPROVADO",
            cod == Saida.REPROVADO and len(executados) == 1 and "continua defasada" in out,
            f"{cod} {executados} {out[-200:]}")
    r = RUB.carrega(ctx)
    sem_comando = dataclasses.replace(r, arestas=[dataclasses.replace(a, comando=None)
                                                  for a in r.arestas])
    with _trocada(RUB, "carrega", lambda _ctx: sem_comando):
        cod, out = roda(True)
    g.testa("parada na primeira aresta sem `comando`: REPROVADO, nomeando-a, sem executar "
            "nada", cod == Saida.REPROVADO and not executados and "sem `comando`" in out,
            f"{cod} {executados} {out[-200:]}")
    cod, out = _quieto(lambda: C.atualiza(ctx, gravar=True, executor=executor(),
                                          recarrega=lambda: ctx))
    g.testa("sem aresta defasada: nada a atualizar, OK", cod == Saida.OK
            and not executados[1:] and "nada a atualizar" in out, f"{cod} {out[-160:]}")

    # Catálogo defasado: a aresta GUIA → CAT entra no relato e na regeneração, com o
    # catálogo injetado em memória; nenhum arquivo do projeto é tocado.
    from .. import catalogo as CAT                                 # noqa: PLC0415
    entradas = CAT.carrega(ctx.config)
    fase = {"defasado": True}

    def carrega_defasado(_cfg=None, _raiz=None):
        return dataclasses.replace(
            entradas, catalogo=((entradas.catalogo or "") + "\nDEFASADO\n")
            if fase["defasado"] else entradas.catalogo)

    def executa_catalogo(comando, _ctx):
        executados.append(comando)
        if comando == "projeto gerar --catalogo":
            fase["defasado"] = False
        else:
            estado["ctx"] = ctx
        return Saida.OK

    desligada = {**R.CHECKS, "catalogo_atual": dataclasses.replace(
        R.CHECKS["catalogo_atual"], executa=lambda _ctx: [])}

    fase["defasado"] = True
    with _trocada(CAT, "carrega", carrega_defasado):
        cod, out = roda(False)
    g.testa("catálogo defasado: `projeto atualizar` lista GUIA → CAT como aresta defasada, "
            "com o comando que o regenera",
            cod == Saida.OK and "GUIA → CAT" in out
            and "`python3 -m rsl projeto gerar --catalogo --gravar`" in out
            and not executados, f"{cod} {executados} {out[-240:]}")
    fase["defasado"] = True
    with _trocada(CAT, "carrega", carrega_defasado), _trocada(R, "CHECKS", desligada):
        cod2, out2 = roda(False)
    g.testa("catálogo defasado: com a conferência desligada, o caso falharia (não lista "
            "GUIA → CAT)", "GUIA → CAT" not in out2, f"{cod2} {out2[-200:]}")

    fase["defasado"] = True
    with _trocada(CAT, "carrega", carrega_defasado):
        cod, out = roda(True, executa_catalogo, verbose=True)
    g.testa("catálogo defasado: `projeto atualizar --gravar` o regrava, confere de novo e "
            "termina OK",
            cod == Saida.OK and "projeto gerar --catalogo" in executados
            and any("GUIA → CAT" in linha and "ok depois da regeneração" in linha
                    for linha in out.splitlines())
            and not fase["defasado"], f"{cod} {executados} {out[-300:]}")
    fase["defasado"] = True
    with _trocada(CAT, "carrega", carrega_defasado), _trocada(R, "CHECKS", desligada):
        cod2, out2 = roda(True, executa_catalogo)
    g.testa("catálogo defasado: com a conferência desligada, o caso da regeneração falharia "
            "(o comando não é executado nem a aresta conferida)",
            "projeto gerar --catalogo" not in executados and "GUIA → CAT" not in out2,
            f"{cod2} {executados} {out2[-200:]}")


def panorama_resumo_falhas(ctx, g):
    """`--resumo` e `--falhas` sobre o estado coletado, com os casos injetados: um juízo
    ausente, saídas regeneráveis ausentes, uma presente, métrica defasada, duas conferências
    reprovadas e pendências. Nenhuma das duas omite pendência, conferência reprovada nem
    métrica defasada da visão geral."""
    import copy                                                      # noqa: PLC0415
    from types import SimpleNamespace                                # noqa: PLC0415
    from ..avaliacao import estado as S                              # noqa: PLC0415
    coletas = []
    original_coletar = S.coletar

    def conta_coleta(*a, **k):
        coletas.append(1)
        return original_coletar(*a, **k)
    with _trocada(S, "coletar", conta_coleta):
        estado = S.coletar(ctx)
    s = copy.deepcopy(estado)
    juizo = {"secao": "analise", "chave": "execucao.sensibilidade", "rotulo": "sensibilidade",
             "caminho": "analise/sensibilidade_autoteste.toml", "estado": "ausente",
             "consequencia": "juízo do pesquisador ausente"}
    saidas = [{"secao": "saidas", "chave": "saidas.fidelidade", "rotulo": "fidelidade",
               "caminho": f"tmp/fidelidade_autoteste_eb{k}.csv", "estado": "ausente",
               "consequencia": "saída regenerável ausente"} for k in range(20)]
    presente = {"secao": "documentos", "chave": "documentos.autoteste", "rotulo": "x",
                "caminho": "docs/presente_autoteste.md", "estado": "presente",
                "consequencia": "documento ausente"}
    s["artefatos"] = [presente, juizo] + saidas
    s["metricas"] = [{"id": "recuperacao_sementes", "estado": "defasado", "valor": 0.1,
                      "limiar": 0.8,
                      "detalhe": "defasada (autoteste)"},
                     {"id": "calibracao", "estado": "medido", "valor": 0.5, "limiar": None,
                      "detalhe": "medida (autoteste)"}]
    s["checagens"] = [{"id": "conferencia_a_autoteste", "estado": "reprovado",
                       "problemas": ["problema A"]},
                      {"id": "conferencia_b_autoteste", "estado": "reprovado",
                       "problemas": ["problema B"]},
                      {"id": "conferencia_ok_autoteste", "estado": "ok", "problemas": []}]
    s["pendencias_artefatos"] = {"itens": ["pendência de artefato (autoteste)"],
                                 "origem": "pendencias mostrar"}
    s["proximo_passo"] = {"sugestao": "passo sintético", "texto": "do autoteste"}

    def texto(funcao):
        return _quieto(funcao)[1]
    obrigatorios = ("recuperacao_sementes", "conferencia_a_autoteste",
                    "conferencia_b_autoteste",
                    "pendência de artefato (autoteste)", "passo sintético")
    falhas = texto(lambda: C._imprime_falhas(s))
    faltam = [x for x in obrigatorios if x not in falhas]
    g.testa("--falhas mostra a métrica defasada, as duas conferências reprovadas, as "
            "pendências e o próximo passo", not faltam, f"faltam {faltam}")
    g.testa("--falhas mostra o juízo ausente e não lista artefato presente, saída "
            "regenerável ausente, métrica medida nem conferência ok",
            juizo["caminho"] in falhas and presente["caminho"] not in falhas
            and "fidelidade_autoteste" not in falhas and "calibracao" not in falhas
            and "conferencia_ok_autoteste" not in falhas, falhas[:300])
    with _trocada(C, "_exige_acao", lambda x: False):
        sem = texto(lambda: C._imprime_falhas(s))
    g.testa("com a seleção do que exige ação desligada, o caso do juízo ausente falharia",
            juizo["caminho"] not in sem)
    with _trocada(C, "regeneravel", lambda x: False):
        sem = texto(lambda: C._imprime_falhas(s))
    g.testa("sem distinguir a saída regenerável, o caso falharia (ela seria listada)",
            "fidelidade_autoteste" in sem)

    g.testa("o painel não tem seção de pendências registradas",
            "REGISTRADAS" not in texto(lambda: C._imprime_falhas(s))
            and "REGISTRADAS" not in texto(lambda: C._imprime_panorama(s)),
            "seção de registradas voltou")

    resumo = texto(lambda: C._imprime_panorama(s, resumo=True))
    linha = next((x for x in resumo.splitlines() if "saidas.fidelidade" in x), "")
    faltam = [x for x in obrigatorios if x not in resumo]
    g.testa("--resumo: a chave `saidas.fidelidade` numa linha, com a contagem por estado, e "
            "nenhuma saída listada uma a uma",
            "20 ausente" in linha and "fidelidade_autoteste" not in resumo, linha)
    g.testa("--resumo: o juízo ausente sai um por um", juizo["caminho"] in resumo)
    g.testa("--resumo não omite pendência, conferência reprovada nem métrica defasada",
            not faltam, f"faltam {faltam}")
    with _trocada(S, "coletar", conta_coleta):
        for opcao in ("resumo", "falhas"):
            a = SimpleNamespace(json=False, mapa=False, etapas=False, fluxo=False,
                                resumo=opcao == "resumo", falhas=opcao == "falhas")
            cod, out = _quieto(lambda: C.cmd_panorama(ctx, a, estado=s))
            g.testa(f"`projeto mostrar --{opcao}` roda sobre o estado da visão geral, com "
                    f"o código dele", cod == Saida(s["codigo"]) and out.strip(),
                    f"{cod} {out[-120:]}")
    g.testa("as duas opções renderizam o mesmo estado: uma coleta no grupo",
            len(coletas) == 1, f"{len(coletas)} coletas")
