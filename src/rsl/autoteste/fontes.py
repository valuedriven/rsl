"""Apoio do autoteste: cópias em memória da fonte do procedimento de busca de uma base.

A fonte vem do arquivo corrente (`[documentos] procedimento_fonte`), lida como dado; o
defeito se injeta na cópia e se lê por `Contexto.com_fontes`, sem tocar o arquivo.
"""

import copy
import tomllib

from .. import gramatica as G


def fonte_de(ctx, d, sigla):
    """O dado da fonte corrente de `sigla` (com a prosa em `[prosa]`), como cópia editável."""
    bruta = ctx.fonte_bruta(sigla, ctx.config.fonte(sigla))
    if bruta is None:
        raise LookupError(f"fonte de {sigla!r} inexistente")
    dado = bruta["toml"]
    return copy.deepcopy(dado) if isinstance(dado, dict) else tomllib.loads(dado)


def com_fonte(ctx, sigla, dado, pasta_antiga=None):
    """Contexto com a fonte de `sigla` trocada pela cópia; `pasta_antiga` simula a pasta com
    o nome da sigla deixada ao lado do arquivo."""
    return ctx.com_fontes({sigla: {"toml": dado, "pasta_antiga": pasta_antiga}})


def base_com(ctx, d, condicao):
    """Sigla da primeira base cuja fonte satisfaz `condicao(dado)`; None se nenhuma."""
    for b in d["bases"]:
        try:
            dado = fonte_de(ctx, d, b["sigla"])
        except LookupError:
            continue
        if condicao(dado):
            return b["sigla"]
    return None


def _inconclusiva(dado):
    """A primeira sondagem com elemento, todos ainda dados como não verificados pela fonte: o
    resultado de leitura inconclusiva dela não tem nada a levar à fonte. Sondagem já medida
    não serve: o resultado inconclusivo contradiria a fonte e seria reprovado."""
    situacao = {s["elemento"]: s["situacao"] for s in dado["sintaxe"]}
    situacao.update({r["texto"]: r["situacao"] for r in dado.get("regras_de_montagem", [])})
    return next((s for s in dado.get("sondagens", [])
                 if s["elementos"]
                 and all(situacao.get(e) == G.SITUACAO_NAO_VERIFICADO for e in s["elementos"])),
                None)


def registro_com_sondagem(ctx, d):
    """(sigla, arquivo de sondagens) com um resultado válido da primeira sondagem ainda não
    verificada da primeira base que a tenha: leitura inconclusiva, sem elemento a levar à
    fonte."""
    sigla = base_com(ctx, d, lambda x: _inconclusiva(x) is not None)
    if sigla is None:
        return None, None
    dado = fonte_de(ctx, d, sigla)
    s = _inconclusiva(dado)
    k = next(i for i, x in enumerate(s["leituras"], 1)
             if x["estado"] == G.SITUACAO_NAO_VERIFICADO)
    bd = next(b for b in d["bases"] if b["sigla"] == sigla)
    resultado = {
        "id": f"{s['id'].lower()}-2026-01-01", "sondagem": s["id"],
        "data_hora": "2026-01-01T10:00",
        # `dados conferir` não compara o texto registrado com a fonte: o da consulta por
        # referência (sem `texto`) basta como marcador.
        "consultas": [{"texto": c.get("texto") or c["expressao"], "retorno": 1}
                      for c in s["consultas"]],
        "leitura": k, "observacao": "",
    }
    return sigla, {"bases": {bd["id"]: {"base": bd["nome"],
                                        "sondagens": [resultado]}}}
