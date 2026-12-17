"""Estado do projeto para o panorama: artefatos, execuções, métricas e pendências.

A coleta é somente leitura. Artefato ausente ou ilegível vira `ausente`/`ilegível`, com a
consequência; só a configuração inválida e o protocolo ilegível interrompem. O comando não
chama outro subcomando por subprocesso: importa as mesmas funções.
"""

import itertools
import json
import re

from .. import config as _config
from .. import adaptadores as A
from ..erros import ConfiguracaoInvalida, DadosInvalidos, ProtocoloInvalido
from ..saida import Saida, mais_grave
from . import etapa as E
from . import registro as R
from . import rubrica as RUB

CONSEQUENCIA = {
    "protocolo": "documento do protocolo ausente",
    "guia": "documento do guia de procedimentos ausente",
    "gestao": "documento de gestão ausente",
    "execucao": "artefato da execução ausente",
    "temporarios": "temporário ausente",
    "saidas": "saída regenerável ausente",
}
NAO_MEDE = (
    "não mede validade científica, originalidade nem adequação da questão",
    "não mede seleção nem extração: esses passos não têm artefato neste repositório e vão ao IO 2",
    "não produz nota nem parecer: a consistência pela rubrica é de `projeto avaliar`",
)


def _marcas(d):
    bases = [b["sigla"] for b in d["bases"]] if d else []
    exprs = list(d["expressoes"]) if d else []
    return {"sigla": bases or [""], "base": bases or [""], "expressao": exprs or [""]}


def _expande(nome, marcas, minusculas=False):
    chaves = re.findall(r"\{(\w+)\}", nome)
    if not chaves:
        return [nome]
    listas = [marcas.get(k) or [""] for k in chaves]
    saida = []
    for valores in itertools.product(*listas):
        if minusculas:
            valores = tuple(str(v).lower() for v in valores)
        saida.append(nome.format(**dict(zip(chaves, valores))))
    return saida


def _status(caminho):
    try:
        p = caminho
        if not p.exists():
            return "ausente"
        return "presente"
    except OSError as e:
        return f"ilegível ({e})"


def artefatos(ctx, d=None):
    """A lista derivada das chaves de `[protocolo]`, `[gestao]` (e `[gestao.plano]`),
    `[execucao]`, `[temporarios]` e `[saidas]`.

    Templates (`{sigla}`, `{base}`, `{expressao}`) são expandidos; chave nova aparece sem
    lista fixa no código.
    """
    cfg = ctx.config
    marcas = _marcas(d)
    saida = []
    for secao in ("protocolo", "guia", "gestao", "execucao", "temporarios", "saidas"):
        for completo in _config.folhas(secao):
            chave = completo.split(".", 1)[1]
            valor = cfg.valor(completo)
            if not isinstance(valor, str):
                saida.append({"secao": secao, "chave": completo, "rotulo": chave,
                              "caminho": repr(valor), "estado": "não exibida",
                              "consequencia": "valor não é caminho de arquivo"})
                continue
            minusculas = completo in ("execucao.sensibilidade",) or secao == "saidas"
            nomes = _expande(valor, marcas, minusculas=minusculas)
            if completo == "execucao.buscas" and d is not None:
                # A pasta de cada base: os arquivos de nome fixo, um item cada.
                for nome in nomes:
                    for arq in A.NOMES_DA_PASTA:
                        p = cfg.raiz / nome / arq
                        saida.append({"secao": secao, "chave": completo, "rotulo": arq,
                                      "caminho": cfg.relativo(p), "estado": _status(p),
                                      "consequencia": CONSEQUENCIA[secao]})
                continue
            for nome in nomes:
                if d is None and re.search(r"\{[^}]+\}", nome):
                    saida.append({"secao": secao, "chave": completo, "rotulo": chave,
                                  "caminho": nome, "estado": "não expandida",
                                  "consequencia": "protocolo não lido; template não "
                                                  "expandido"})
                    continue
                if secao == "saidas" and chave != "pasta":
                    nome = f"{cfg.valor('saidas.pasta')}/{nome}"
                p = cfg.raiz / nome
                saida.append({"secao": secao, "chave": completo, "rotulo": chave,
                              "caminho": cfg.relativo(p), "estado": _status(p),
                              "consequencia": CONSEQUENCIA[secao]})
    return saida


def _le_json(caminho):
    try:
        if not caminho.exists():
            return None, "ausente"
        return json.loads(caminho.read_text(encoding="utf-8")), None
    except (OSError, ValueError) as e:
        return None, f"ilegível ({e})"


def execucoes(ctx, d=None):
    cfg = ctx.config
    if d is None:
        d = ctx.protocolo()
    from ..busca import Busca                                    # noqa: PLC0415
    from ..busca.registro import caminho_do_cache, versao_ativa  # noqa: PLC0415
    from ..auditoria_corpus.contagem import _identificacao       # noqa: PLC0415
    from ..integracoes.zotero import copia as ZP                 # noqa: PLC0415
    raiz = cfg.raiz_das_buscas()
    pasta = cfg.relativo(cfg.raiz / (raiz or cfg.valor("execucao.pasta")))
    # A leitura de `corpus contar` (sem o Zotero): a mesma Busca dá o registro e a fonte
    # única dos identificados, duplicatas e únicos por base — o panorama não decide a
    # conta por conta própria (spec `panorama-do-projeto`).
    b = Busca(ctx, com_zotero=False)
    registro = b.registro
    if registro.erros:
        return {"estado": f"ilegível ({next(iter(registro.erros.values()))})", "caminho": pasta,
                "itens": [], "por_base": {}}
    if not registro.existe:
        return {"estado": "ausente", "caminho": pasta, "itens": [], "por_base": {}}
    ativas, _, _, _ = versao_ativa(registro.consultas())
    ativas_ids = {(c.get("base"), c.get("execucao_id")) for c in ativas}
    itens = []
    for c in registro.consultas():
        if (c.get("base"), c.get("execucao_id")) not in ativas_ids:
            continue
        ident = c.get("identificador") or ""
        cache = caminho_do_cache(cfg, c.get("base"), ident)
        marca, _ = ZP.le_marcador(cache)
        marca = marca or {}
        item = {"base": c.get("base"), "id": c.get("execucao_id"),
                "expressao": c.get("expressao"),
                "data_hora": c.get("data_hora") or "",
                "retorno": c.get("retorno_declarado"),
                "registros_lidos": c.get("registros_lidos"),
                "duplicatas_removidas": c.get("duplicatas_removidas"),
                "cache": "presente" if cache.exists() else "ausente",
                "cache_caminho": cfg.relativo(cache),
                "nao_verificada": bool(marca.get("nao_verificada")),
                "verificada_em": marca.get("verificada_em") or marca.get("lida_em") or ""}
        itens.append(item)
    ident = _identificacao(b)
    por_base = {}
    for x in ident["por_base"]:
        por_base[x["base"]] = {"execucoes": x["execucoes"],
                               "identificados": x["registros_lidos"],
                               "duplicatas": x["duplicatas_removidas"],
                               "unicos": max(0, x["registros_lidos"]
                                             - x["duplicatas_removidas"])}
    return {"estado": "presente", "caminho": pasta, "itens": itens,
            "por_base": por_base}


def nao_verificadas(ctx, execs=None):
    """As cópias do cache cujo marcador registra a última leitura feita sem resposta do
    Zotero: o instantâneo das sementes e as cópias de execução, com a data da última
    verificação e o comando que as renova. Só lê o marcador; não acessa o Zotero."""
    from .. import cache                                        # noqa: PLC0415
    from ..integracoes.zotero import copia as ZP                 # noqa: PLC0415
    saida = []
    caminho = cache.caminho_das_sementes(ctx.config)
    marca, _ = ZP.le_marcador(caminho)
    if (marca or {}).get("nao_verificada"):
        saida.append({"rotulo": "instantâneo das sementes",
                      "caminho": ctx.config.relativo(caminho),
                      "verificada_em": marca.get("verificada_em")
                      or marca.get("lida_em") or "",
                      "comando": ZP.CMD_COPIAR})
    for x in (execs or {}).get("itens", []):
        if not x.get("nao_verificada"):
            continue
        saida.append({"rotulo": f"execução {x.get('base')}/{x.get('id')}",
                      "caminho": x.get("cache_caminho") or "",
                      "verificada_em": x.get("verificada_em") or "",
                      "comando": "python3 -m rsl buscas obter"
                                 f" --base {x.get('base')}"
                                 f" --expressao {x.get('expressao') or '<expressao>'}"})
    return saida


def metricas(ctx):
    saida = []
    for ident, v in R.MEDIDAS.items():
        item = {"id": ident, "descricao": v.descricao}
        try:
            m = v.executa(ctx)
            item.update(m.como_dict())
        except R.SemDado as e:
            item.update({"estado": "não medido", "detalhe": str(e), "valor": None,
                         "limiar": None, "origem": "", "data": "", "faixa": None,
                         "defasagens": []})
        except (DadosInvalidos, ConfiguracaoInvalida, ProtocoloInvalido, OSError,
                ValueError, KeyError) as e:
            item.update({"estado": "não medido", "detalhe": str(e), "valor": None,
                         "limiar": None, "origem": "", "data": "", "faixa": None,
                         "defasagens": []})
        saida.append(item)
    return saida


def pendencias_artefatos(ctx):
    from ..dados import pendencias_artefatos as _p                    # noqa: PLC0415
    try:
        linhas, _ = _p(ctx)
        return {"estado": "presente", "itens": linhas,
                "origem": "projeto mostrar --pendencias", "arquivo": ""}
    except (DadosInvalidos, ConfiguracaoInvalida, ProtocoloInvalido, OSError) as e:
        return {"estado": "ilegível", "itens": [], "detalhe": str(e),
                "origem": "projeto mostrar --pendencias", "arquivo": ""}


def _estado_componente(c, art, execs, mets, defasados=(), sem_dado=()):
    ident = c["id"]
    if ident in defasados:          # reprovação localizada prevalece, também em código
        return "defasado"
    if c.get("fonte") == "codigo":
        return "prova no autoteste, não executada"
    if ident in sem_dado:
        return "não medido"
    apuracao = c.get("estado") or ("presenca" if c.get("fonte") == "artefato" else "protocolo")
    if apuracao == "metricas":
        if any(m.get("estado") == "defasado" for m in mets):
            return "defasado"
        return "ok" if any(m.get("estado") in ("medido", "parcial") for m in mets) \
            else "não medido"
    if apuracao == "execucao":
        return "ok" if execs.get("itens") else "ausente"
    if apuracao == "procedimento":
        procs = [a for a in art if a["chave"] == "execucao.buscas"
                 and a.get("rotulo") == A.arquivo("procedimento")]
        return "ok" if procs and all(a["estado"] == "presente" for a in procs) else "ausente"
    if c.get("fonte") == "artefato":
        achados = [a for a in art if a["chave"] == c.get("chave")]
        return "ok" if achados and all(a["estado"] == "presente" for a in achados) \
            else "ausente"
    return "ok"


def _estados_das_arestas(rubrica, checagens, bases=None):
    """(defasados, sem dado) a partir do estado das verificações de construção, pela mesma
    atribuição da cascata: a reprovação marca o componente que ela nomeia
    (`registro.componentes_nomeados`) e os dois lados só da aresta que ele toca; a que não
    nomeia componente deixa as arestas da verificação sem dado, nunca ok. `bases` é
    {sigla: pasta}."""
    por_id = {c["id"]: c for c in (checagens or [])}
    defasados, sem_dado = set(), set()
    nomeados = {}
    for a in rubrica.arestas:
        if a.tipo != "construcao":
            continue
        item = por_id.get(a.verificacao)
        if item is None:
            continue
        if item.get("estado") == "sem dado":
            sem_dado.update((a.de, a.para))
            continue
        if item.get("estado") != "reprovado":
            continue
        if a.verificacao not in nomeados:
            v = R.resolve(a.verificacao, "check")
            nomeados[a.verificacao] = [
                R.componentes_nomeados(v, p, rubrica.componentes, bases or {})
                if v is not None else set() for p in (item.get("problemas") or [""])]
        comps = nomeados[a.verificacao]
        if any(R.casa(c, lado) for cs in comps for c in cs for lado in (a.de, a.para)):
            defasados.update((a.de, a.para))
        elif any(not cs for cs in comps):
            sem_dado.update((a.de, a.para))
    # o componente nomeado fica defasado mesmo sem aresta da verificação que o toque, como
    # a cascata o lista em `reprovações por componente`.
    for cs in nomeados.values():
        for c in cs:
            defasados.update(c & set(rubrica.componentes))
    return defasados, sem_dado


def mapa(ctx, d=None, art=None, execs=None, mets=None, checagens=None):
    """O grafo do projeto, ou o mapa mínimo quando a rubrica não está configurada."""
    art = art if art is not None else artefatos(ctx, d)
    execs = execs if execs is not None else execucoes(ctx, d)
    mets = mets if mets is not None else metricas(ctx)
    try:
        rubrica = RUB.carrega(ctx)
        problemas = RUB.validar(ctx, rubrica, d)
    except DadosInvalidos:
        return {"configurado": False, "motivo": "rubrica não configurada",
                "componentes": [], "arestas": [], "artefatos": art}
    except ProtocoloInvalido as e:
        return {"configurado": False, "motivo": f"rubrica ilegível: {e}",
                "componentes": [], "arestas": [], "artefatos": art}
    if problemas:
        return {"configurado": False, "motivo": "rubrica reprovada: " + "; ".join(problemas),
                "componentes": [], "arestas": [], "artefatos": art}
    bases = {b["sigla"]: str(ctx.config.busca(b["sigla"]))
             for b in ((d or {}).get("bases") or [])}
    defasados, sem_dado = _estados_das_arestas(rubrica, checagens, bases)
    componentes = []
    for ident, c in rubrica.componentes.items():
        componentes.append({"id": ident, "nome": c["nome"], "fonte": c["fonte"],
                            "estado": _estado_componente(c, art, execs, mets,
                                                         defasados, sem_dado)})
    arestas = [{"de": a.de, "para": a.para, "tipo": a.tipo, "verificacao": a.verificacao,
                "acao": a.acao} for a in rubrica.arestas]
    return {"configurado": True, "motivo": "", "componentes": componentes,
            "arestas": arestas, "artefatos": art}


def _checagens(ctx):
    """As conferências transversais que o panorama executa, com o estado resumido, os
    problemas como objetos (com as suas ações) e as ações que eles pedem."""
    from .. import achados as AC                                  # noqa: PLC0415
    saida = []
    for ident, v in R.CHECKS.items():
        if v.executa is None:
            saida.append({"id": ident, "estado": "prova no autoteste, não executada",
                          "problemas": [], "acoes": []})
            continue
        try:
            problemas = v.executa(ctx)
            lista = list(problemas)
            saida.append({"id": ident, "estado": "ok" if not lista else "reprovado",
                          "problemas": lista,
                          "acoes": AC.acoes_de(lista, ctx.config)})
        except (DadosInvalidos, ConfiguracaoInvalida, ProtocoloInvalido, OSError) as e:
            saida.append({"id": ident, "estado": "sem dado", "problemas": [str(e)],
                          "acoes": []})
    return saida


def proximo_passo(et, evid, conflito, pendencias, mets):
    if et == "indeterminada":
        alternativas = sorted({x["etapa"] for x in evid if x.get("presente")},
                              key=lambda x: E.ordem(x) or 0)
        return {"sugestao": None, "alternativas": alternativas,
                "texto": "Etapa indeterminada: o comando lista as alternativas e não escolhe."}
    abertas = pendencias.get("itens") or []
    if E.nao_representada(et):
        return {"sugestao": "registrar no IO 2",
                "texto": f"A etapa {et} ({E.nome(et)}) não é representada neste repositório; "
                         f"registrar no IO 2 e remeter ao guia."}
    por_id = {m["id"]: m for m in mets}
    if et == "M3/E2":
        rec = por_id.get("recuperacao_sementes", {})
        if rec.get("estado") == "defasado":
            return {"sugestao": "reexecutar a busca",
                    "texto": "A recuperação das sementes está defasada: a execução "
                             "registrada não traz o texto vigente da expressão. Reexecute a "
                             "busca antes de medir."}
        if rec.get("estado") not in ("medido",):
            return {"sugestao": "indicadores medir --recuperacao",
                    "texto": "Refazer a recuperação das sementes: a métrica não está "
                             "medida."}
        if rec.get("limiar") is not None and rec.get("valor") is not None \
                and rec["valor"] < rec["limiar"]:
            return {"sugestao": "indicadores medir --recuperacao",
                    "texto": "Recuperação das sementes abaixo do limiar: revisar a "
                             "expressão e remedir."}
        if abertas:
            return {"sugestao": "revisar as pendências dos artefatos",
                    "texto": "A recuperação das sementes está medida, mas há pendências "
                             f"dos artefatos ({len(abertas)}). Revise antes de seguir "
                             "para M3/E3."}
        return {"sugestao": "seguir para M3/E3",
                "texto": "A busca está medida; a seleção (M3/E3) não é representada neste "
                         "repositório: registrar no IO 2."}
    if abertas:
        return {"sugestao": "revisar as pendências dos artefatos",
                "texto": "Há pendências dos artefatos; a promoção e a decisão são do "
                         "pesquisador."}
    return {"sugestao": "consultar o guia",
            "texto": f"Etapa {et} ({E.nome(et)}): consultar o passo correspondente do guia."}


def coletar(ctx, ligada=True):
    """O estado inteiro, numa leitura; nenhuma escrita. As sementes seguem a regra de
    `[zotero]` — coleção viva por padrão, instantâneo com `copia` —; na listagem, as cópias
    de execução não são conferidas nem baixadas: a marca de não verificada vem do marcador
    já gravado na exportação, sem pedido ao Zotero (`com_zotero=False`, `ZP.le_marcador`).
    As métricas do mesmo comando leem as cópias pelo ponto único: o primeiro passo pergunta
    ao Zotero e, sem resposta, a presente é lida não verificada e a ausente fica
    indisponível, sem novo pedido — o autoteste `panorama` prova o comportamento.

    `ligada=False` desliga a degradação graciosa e interrompe na primeira ausência: é o que
    o autoteste usa para provar que o caso falha sem a regra.
    """
    d = ctx.protocolo()
    itens_etapa = E.evidencia(ctx, d)
    et, evid, conflito = E.infere(itens_etapa)
    art = artefatos(ctx, d)
    execs = execucoes(ctx, d)
    nao_verific = nao_verificadas(ctx, execs)
    if not ligada:
        faltando = [a["caminho"] for a in art if a["estado"] != "presente"]
        faltando += [f"{e['base']}/{e['id']} (cache)"
                     for e in execs.get("itens", []) if e.get("cache") != "presente"]
        if faltando:
            raise DadosInvalidos("degradação desligada; ausente: "
                                 + ", ".join(faltando[:5]))
    mets = metricas(ctx)
    pend_art = pendencias_artefatos(ctx)
    checagens = _checagens(ctx)
    codigo = Saida.OK
    for c in checagens:
        if c["estado"] == "reprovado":
            codigo = mais_grave(codigo, Saida.REPROVADO)
    passo = proximo_passo(et, evid, conflito, pend_art, mets)
    passo["conferencias_reprovadas"] = [c["id"] for c in checagens
                                        if c["estado"] == "reprovado"]
    acoes_estado = []
    for c in checagens:
        if c["estado"] == "reprovado":
            acoes_estado += c.get("acoes") or []
    for m in mets:
        if m.get("estado") == "defasado" or R.metrica_fora_do_limiar(m):
            texto = R.acao_da_medida(m["id"], m)
            if texto:
                acoes_estado.append(texto)
    return {
        "etapa": {"id": et, "nome": E.nome(et), "nao_representada": E.nao_representada(et),
                  "evidencia": evid, "conflito": conflito},
        "evidencias_etapas": itens_etapa,
        "erro_protocolo": "",
        "artefatos": art,
        "execucoes": execs,
        "nao_verificadas": nao_verific,
        "metricas": mets,
        "pendencias_artefatos": pend_art,
        "proximo_passo": passo,
        "mapa": mapa(ctx, d, art=art, execs=execs, mets=mets, checagens=checagens),
        "checagens": checagens,
        "acoes": list(dict.fromkeys(acoes_estado)),
        "nao_mede": list(NAO_MEDE),
        "codigo": int(codigo),
    }
