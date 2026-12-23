"""Contagens do fluxograma PRISMA: identificação pelo registro das execuções, etapas
posteriores pelo mapeamento das coleções e etiquetas do Zotero.

A identificação e as duplicatas vêm do registro, não do Zotero: depois da deduplicação a
coleção de uma execução tem menos itens que os lidos. Cada etapa é o
conjunto dos itens que chegaram a ela, e cada exclusão é a diferença para o conjunto da
etapa seguinte. O instantâneo das chaves permite repetir as contagens
sem o Zotero. Divergência entre etapas ou entre a triagem e a identificação depurada
reprova, sem corrigir conjunto algum.
"""

import datetime
import json
import sys

from .. import achados
from .. import arquivos as A
from ..busca import Busca
from ..busca.registro import caminho_do_registro, exige_ativa, versao_ativa
from ..erros import DadosInvalidos, Reprovado, Uso
from ..saida import Saida, imprime_json, registra_resumo, reprova
from . import esquema as E

# Passos com nome no fluxograma, na ordem em que os itens os percorrem.
TRIAGEM, TEXTO, INCLUIDOS = E.TRIAGEM, E.TEXTO, E.INCLUIDOS


def _inteiro(valor):
    try:
        return int(valor or 0)
    except (TypeError, ValueError):
        return 0


def _mapeamento(ctx):
    """{etapa: (tipo, valor)} do arquivo de `[execucao] mapeamento_zotero`; vazio se o
    arquivo não existe. Fora da gramática é PROTOCOLO_ILEGIVEL; ilegível, DADOS."""
    caminho = ctx.config.caminho("execucao.mapeamento_zotero")
    dado, erro = E.le_arquivo(caminho, ctx.config.relativo(caminho))
    if erro:
        raise DadosInvalidos(erro)
    return E.le_mapeamento(dado) if dado is not None else {}


def _confere_instantaneo(mapeamento, etapas, onde, cfg=None):
    """O instantâneo tem, para cada etapa mapeada, a mesma origem do mapeamento; sem isso
    reprova nomeando a etapa."""
    problemas = []
    for etapa, origem in mapeamento.items():
        if etapa not in etapas:
            problemas.append(f"{etapa}: mapeada e ausente do instantâneo ({onde})")
        elif etapas[etapa]["origem"] != origem:
            tipo, valor = etapas[etapa]["origem"]
            problemas.append(f"{etapa}: o instantâneo aponta {tipo} {valor!r}, e o "
                             f"mapeamento aponta {origem[0]} {origem[1]!r}")
    if problemas:
        mapeado = (f"`{cfg.valor('execucao.mapeamento_zotero')}`" if cfg is not None
                   else "`[execucao] mapeamento_zotero`")
        raise Reprovado(
            "o instantâneo não corresponde ao mapeamento; regrave com "
            "`corpus contar --gravar`:\n  " + "\n  ".join(problemas),
            acao=(f"corrigir o mapeamento em {mapeado} ou regravar o instantâneo com "
                  f"`{achados.CMD} corpus contar --gravar`"))


def _instantaneo(ctx, mapeamento):
    """{etapa: conjunto de chaves} do instantâneo gravado, conferido contra o mapeamento.

    Sem o arquivo é USO. Etapa mapeada ausente do instantâneo, ou com origem diferente da do
    mapeamento, reprova nomeando a etapa."""
    caminho = ctx.config.caminho("execucao.instantaneo_prisma")
    onde = ctx.config.relativo(caminho)
    dado, erro = E.le_arquivo(caminho, onde)
    if erro:
        raise DadosInvalidos(erro)
    if dado is None:
        raise Uso(f"{onde} ausente: `corpus contar --copia` lê o instantâneo gravado "
                  f"por `corpus contar --gravar`")
    _, etapas = E.le_instantaneo(dado)
    _confere_instantaneo(mapeamento, etapas, onde, cfg=ctx.config)
    return {etapa: set(info["chaves"]) for etapa, info in etapas.items()
            if etapa in mapeamento}


def _confere_colecoes(cliente, biblioteca, mapeamento, cfg=None):
    """Cada coleção mapeada existe na biblioteca; a ausente reprova nomeando a etapa e a
    chave, antes de qualquer contagem (spec, "Coleção do mapeamento conferida")."""
    from ..integracoes.zotero import biblioteca as ZB                       # noqa: PLC0415
    mapeado = (f"`{cfg.valor('execucao.mapeamento_zotero')}`" if cfg is not None
               else "`[execucao] mapeamento_zotero`")
    for etapa, (tipo, valor) in mapeamento.items():
        if tipo != "colecao":
            continue
        try:
            ZB.confere_colecao(cliente, biblioteca, valor)
        except DadosInvalidos as e:
            raise Reprovado(
                f"{etapa}: {e}",
                acao=(f"conferir no Zotero a coleção {valor!r} mapeada na etapa {etapa} (a "
                      f"consulta e a correção no Zotero são execução do pesquisador) ou "
                      f"corrigir o mapeamento em {mapeado}, e repetir `{achados.CMD} corpus "
                      f"contar`")) from None


def _le_conjuntos(cliente, biblioteca, mapeamento):
    """{etapa: {chaves}} lido do Zotero, pela via e com as regras de acesso do cliente."""
    from ..integracoes.zotero import biblioteca as ZB                       # noqa: PLC0415
    conjuntos = {}
    for etapa, (tipo, valor) in mapeamento.items():
        if tipo == "colecao":
            itens = ZB.le_colecao(cliente, biblioteca, valor)["itens"]
            conjuntos[etapa] = {ZB.chave_e_versao(i)[0] for i in itens}
        else:
            conjuntos[etapa] = set(ZB.chaves_por_etiqueta(cliente, biblioteca, valor))
    return conjuntos


def _contagens(conjuntos):
    """{nome: (valor de `ETAPAS` mapeada ou None, o que a origem diz)} das contagens.

    Etapa não mapeada é None (não mapeada), nunca zero; a contagem que depende de uma etapa
    não mapeada também é None."""
    def tamanho(etapa):
        return len(conjuntos[etapa]) if etapa in conjuntos else None

    triados = tamanho(TRIAGEM)
    avaliados = tamanho(TEXTO)
    incluidos = tamanho(INCLUIDOS)
    excluidos_triagem = (triados - avaliados
                         if triados is not None and avaliados is not None else None)
    excluidos_texto = (avaliados - incluidos
                       if avaliados is not None and incluidos is not None else None)
    return {
        "triados": triados,
        "excluidos_triagem": excluidos_triagem,
        "avaliados_texto_completo": avaliados,
        "excluidos_texto_completo": excluidos_texto,
        "incluidos": incluidos,
    }


def _confere_inclusao(conjuntos):
    """Cada etapa mapeada está contida na anterior mapeada; os itens fora dela são listados
    com as contagens das duas etapas."""
    divergencias = []
    anterior = None
    for etapa in E.ETAPAS:
        if etapa not in conjuntos:
            continue
        if anterior is not None:
            fora = sorted(conjuntos[etapa] - conjuntos[anterior])
            if fora:
                divergencias.append(
                    f"{etapa}: {len(conjuntos[etapa])} item(ns) e {anterior} tem "
                    f"{len(conjuntos[anterior])}; fora de {anterior}: {', '.join(fora)}")
        anterior = etapa
    return divergencias


def _confere_triagem(conjuntos, identificados, duplicatas):
    """Os triados são a identificação depurada (lidos menos duplicatas removidas)."""
    if TRIAGEM not in conjuntos:
        return []
    depurada = identificados - duplicatas
    triados = len(conjuntos[TRIAGEM])
    if triados == depurada:
        return []
    return [f"{TRIAGEM}: {triados} item(ns) e a identificação depurada tem {depurada} "
            f"({identificados} registro(s) lido(s) - {duplicatas} duplicata(s) "
            f"removida(s))"]


def _divergencias(conjuntos, identificados, duplicatas):
    """As divergências do fluxograma, sem corrigir nenhum conjunto."""
    return _confere_triagem(conjuntos, identificados, duplicatas) \
        + _confere_inclusao(conjuntos)


def _origem_da_contagem(nome, mapeamento):
    """Texto da origem de cada contagem, para a saída humana e o JSON."""
    def etapa(qual):
        if qual not in mapeamento:
            return "não mapeada"
        tipo, valor = mapeamento[qual]
        return f"{qual} ({tipo} {valor!r})"
    if nome == "triados":
        return etapa(TRIAGEM)
    if nome == "excluidos_triagem":
        return f"{TRIAGEM} menos {TEXTO}" if TRIAGEM in mapeamento and TEXTO in mapeamento \
            else "não mapeada (depende de uma etapa não mapeada)"
    if nome == "avaliados_texto_completo":
        return etapa(TEXTO)
    if nome == "excluidos_texto_completo":
        return f"{TEXTO} menos {INCLUIDOS}" if TEXTO in mapeamento and INCLUIDOS in mapeamento \
            else "não mapeada (depende de uma etapa não mapeada)"
    return etapa(INCLUIDOS)


def _registro_ausente(b):
    """DADOS: nenhuma base do protocolo tem `execucoes.toml` nas pastas."""
    from ..adaptadores import arquivo as nome_do_arquivo                # noqa: PLC0415
    from ..dados import CMD_IMPORTAR                                   # noqa: PLC0415
    pastas = ", ".join(b.config.relativo(b.config.raiz / b.config.busca(x["sigla"]))
                       for x in b.d["bases"])
    return DadosInvalidos(
        f"nenhum {nome_do_arquivo('execucoes')} nas pastas das bases ({pastas}): registre "
        f"cada execução com  {CMD_IMPORTAR}  antes de derivar")


def _identificacao(b):
    """A identificação e as duplicatas da executada, por base e no total.

    O registro é a fonte: `registros_lidos` e `duplicatas_removidas` das execuções ativas da
    geral — o mesmo corpus de `_selecao_do_corpus`, sem as execuções diretas das
    complementares. Base sem execução ativa não entra; sem nenhum arquivo de registro é DADOS."""
    registro = b.registro
    if registro.erros:
        raise DadosInvalidos(next(iter(registro.erros.values())))
    if not registro.existe:
        raise _registro_ausente(b)
    # A forma dos arquivos lidos: o leitor legado reprovava um TOML válido fora da forma,
    # em vez de ler zero. As duas mensagens são as do leitor do registro, na mesma ordem.
    for x in b.d["bases"]:
        lido = registro.arquivos.get(x["id"])
        if lido is None:
            continue
        onde = b.config.relativo(caminho_do_registro(b.config,
                                                     registro.sigla_de_bd[x["id"]]))
        if not isinstance(lido, dict):
            raise DadosInvalidos(f"{onde}: o registro não é um objeto TOML")
        if not isinstance(lido.get("execucoes"), list):
            raise DadosInvalidos(f"{onde}: sem a lista `execucoes`")
    ativas, _, _, sem_ativa = versao_ativa(registro.consultas())
    exige_ativa(sem_ativa)
    # O corpus é só a executada (spec `fluxograma-prisma`): as ativas das expressões de
    # controle e de conferência saem da identificação, como em `_selecao_do_corpus`.
    ativas = [c for c in ativas if c.get("expressao") == b.geral]
    por_base = {}
    for c in ativas:
        k = por_base.setdefault(c["base"], {"base": c["base"], "execucoes": 0,
                                            "registros_lidos": 0,
                                            "duplicatas_removidas": 0})
        k["execucoes"] += 1
        k["registros_lidos"] += _inteiro(c.get("registros_lidos"))
        k["duplicatas_removidas"] += _inteiro(c.get("duplicatas_removidas"))
    ordem = [x["sigla"] for x in b.d["bases"]]
    itens = [por_base[x] for x in ordem if x in por_base]
    itens += [v for x, v in por_base.items() if x not in ordem]
    total = sum(x["registros_lidos"] for x in itens)
    duplicatas = sum(x["duplicatas_removidas"] for x in itens)
    return {"por_base": itens, "total_registros_lidos": total,
            "duplicatas_removidas": duplicatas,
            "identificacao_depurada": total - duplicatas}


def _contagens_em_lista(contagens, mapeamento):
    """As cinco contagens com o nome, o valor e a origem, na ordem do fluxograma."""
    return [{"nome": nome, "valor": contagens[nome],
             "origem": _origem_da_contagem(nome, mapeamento)}
            for nome in ("triados", "excluidos_triagem", "avaliados_texto_completo",
                         "excluidos_texto_completo", "incluidos")]


def _json(dado):
    imprime_json(dado)


def _imprime_identificacao(ident):
    print("IDENTIFICAÇÃO — execuções ativas da executada")
    for x in ident["por_base"]:
        print(f"  {x['base']}: {x['execucoes']} execução(ões) ativa(s), "
              f"{x['registros_lidos']} registro(s) lido(s), "
              f"{x['duplicatas_removidas']} duplicata(s) removida(s)")
    print(f"  total identificado: {ident['total_registros_lidos']}")
    print(f"  duplicatas removidas: {ident['duplicatas_removidas']}")
    print(f"  identificação depurada: {ident['identificacao_depurada']}")
    print("CONTAGENS DO FLUXOGRAMA")
    for c in _contagens_em_lista(ident["contagens"], ident["mapeamento"]):
        valor = "não mapeada" if c["valor"] is None else c["valor"]
        print(f"  {c['nome']}: {valor} — {c['origem']}")


def cmd_contar(ctx, a=None):
    """`corpus contar`: identificação pelo registro e etapas pelo Zotero (ou pelo
    instantâneo, com `--copia`). Divergência sai REPROVADO, sem gravar."""
    como_json = bool(getattr(a, "json", False))
    gravar = bool(getattr(a, "gravar", False))
    do_instantaneo = bool(getattr(a, "copia", False))
    if gravar and do_instantaneo:
        raise Uso("`--gravar` lê o Zotero e grava o instantâneo; `--copia` lê o "
                  "instantâneo e não acessa o Zotero — as duas opções se excluem")
    b = Busca(ctx, com_zotero=False)
    # A Leitura do corpus é construída antes de ler o Zotero e antes de gravar (D5); a
    # defasagem é registrada e o comando prossegue. Com `--json`, o relato vai ao stderr.
    leitura = b.registro.corpus()
    if como_json:
        leitura.relata(saida=lambda linha: print(linha, file=sys.stderr))
    else:
        leitura.relata()
    ident = _identificacao(b)
    mapeamento = _mapeamento(ctx)
    if do_instantaneo:
        conjuntos = _instantaneo(ctx, mapeamento)
    elif mapeamento:
        cliente = ctx.integracoes.zotero()
        biblioteca, _ = ctx.config.buscas()
        _confere_colecoes(cliente, biblioteca, mapeamento, cfg=ctx.config)
        conjuntos = _le_conjuntos(cliente, biblioteca, mapeamento)
    else:
        conjuntos = {}
    contagens = _contagens(conjuntos)
    divergencias = _divergencias(conjuntos, ident["total_registros_lidos"],
                                 ident["duplicatas_removidas"])
    gravado = None
    if gravar and not divergencias:
        data_hora = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        caminho = ctx.config.caminho("execucao.instantaneo_prisma")
        A.grava(caminho, E.texto_do_instantaneo(data_hora, mapeamento, conjuntos))
        gravado = {"caminho": ctx.config.relativo(caminho), "data_hora": data_hora}
    if divergencias:
        mapeado = f"`{ctx.config.valor('execucao.mapeamento_zotero')}`"
        codigo = reprova(
            f"conferir no Zotero as coleções e etiquetas mapeadas em {mapeado} e a inclusão "
            f"de cada etapa na anterior (a conferência no Zotero e a correção das coleções "
            f"são execução do pesquisador), ou corrigir o mapeamento, e repetir "
            f"`{achados.CMD} corpus contar`")
    else:
        codigo = Saida.OK
    contagens_resumo = (f"{ident['total_registros_lidos']} registro(s) identificado(s), "
                        f"{ident['duplicatas_removidas']} duplicata(s) removida(s), "
                        f"{ident['identificacao_depurada']} identificado(s) depurado(s)")
    if divergencias:
        resumo = (f"reprovado: contagem do corpus com {len(divergencias)} divergência(s); "
                  f"{contagens_resumo}; nada foi gravado"
                  + (" e o instantâneo não foi gravado" if gravar else ""))
    elif gravado:
        resumo = (f"contado: corpus; {contagens_resumo}; instantâneo gravado em "
                  f"{gravado['caminho']}")
    else:
        resumo = f"contado: corpus; {contagens_resumo}; nada foi gravado"
    registra_resumo(resumo)
    if como_json:
        _json({"identificacao": ident,
               "mapeamento": {etapa: {"tipo": tipo, "valor": valor}
                              for etapa, (tipo, valor) in mapeamento.items()},
               "contagens": _contagens_em_lista(contagens, mapeamento),
               "divergencias": divergencias, "instantaneo": gravado,
               "codigo": int(codigo)})
        return codigo
    _imprime_identificacao({**ident, "contagens": contagens,
                            "mapeamento": mapeamento})
    if divergencias:
        print("DIVERGÊNCIAS:")
        for d in divergencias:
            print("  -", d)
        print("Nenhum conjunto foi corrigido"
              + ("; o instantâneo não foi gravado." if gravar else "."))
    if gravado:
        print(f"Instantâneo gravado em {gravado['caminho']} "
              f"({gravado['data_hora']}).")
    return codigo
