"""Apoio do autoteste: cópias em memória da fonte do procedimento de busca de uma base.

A fonte vem da pasta corrente da base (`[execucao] buscas`), lida dos três arquivos
editáveis e unida num só dado, com os resultados registrados em `resultados`; o defeito se
injeta na cópia, que se divide de volta pelos arquivos que a gramática declara e se lê por
`Contexto.com_fontes`, sem tocar a pasta.
"""

import copy
import tomllib

from .. import adaptadores as A
from ..adaptadores import le_bloco, selo_de
from ..arquivos import documento, le_toml
from ..sondagens import texto_com_bloco


def _lido(papel, conteudo):
    """O dado de um arquivo da pasta: o dict já lido, ou o texto lido (o do `sondagens.toml`
    com os resultados do bloco em `resultados`)."""
    if conteudo is None:
        return {}
    if isinstance(conteudo, dict):
        return copy.deepcopy(conteudo)
    if papel == "sondagens":
        roteiro, resultados = le_bloco(conteudo, papel)
        dado = le_toml(roteiro)
        if resultados:
            dado[A.TABELA_RESULTADOS] = resultados
        return dado
    return le_toml(conteudo)


def fonte_de(ctx, d, sigla):
    """O dado unido da fonte corrente de `sigla` (com a prosa em `[prosa]` e os resultados
    registrados em `resultados`), como cópia editável."""
    bruta = ctx.fonte_bruta(sigla, ctx.config.fonte(sigla))
    if bruta is None:
        raise LookupError(f"fonte de {sigla!r} inexistente")
    dado = {}
    for papel in A.ARQUIVOS_EDITAVEIS:
        for chave, valor in _lido(papel, bruta["arquivos"].get(papel)).items():
            if chave == A.T_PROSA.chave:
                dado.setdefault(chave, {}).update(valor)
            else:
                dado[chave] = valor
    return dado


def contexto_com_exclusao(ctx, termo="child rearing", idioma="en",
                          contagem="irregular", formas=("child rearings",)):
    """(contexto, protocolo) com `termo` em `[excluidos]` e a STRX gerada em memória.

    O termo entra no arquivo de termos e a STRX sai de `expressoes gerar --gravar` com o
    destino em memória; nada é gravado no disco."""
    from .. import geracao as G                                      # noqa: PLC0415
    from . import dado_protocolo as DP                              # noqa: PLC0415
    # Parte do projeto sem exclusão: o termo do caso é o único excluído.
    ctx = DP.sem_exclusao(ctx)
    t = DP.textos(ctx)
    D = {c: tomllib.loads(x) for c, x in t.items()}
    D_ex = DP.muta(D, lambda m: m["controle_terminologico"].__setitem__(
        "excluidos", {idioma: [termo]}))
    t_ex = {**t, "controle_terminologico": documento(D_ex["controle_terminologico"])}
    declarada = (ctx.texto_termos.rstrip("\n") +
                 '\n\n[[termos]]\nfaceta = "excluidos"\n'
                 f'idioma = "{idioma}"\ntermo = "{termo}"\n'
                 f'contagem = "{contagem}"\n'
                 f'formas = [' + ", ".join(f'"{x}"' for x in formas) + ']\n'
                 'origem = "autoteste"\n')
    cx_ex = DP.com_dados(ctx, t_ex).com_termos(declarada)
    mem = cx_ex.com_destino_em_memoria()
    G.gera(mem, gravar=True, saida=lambda *_: None)
    depois = mem._destino[("protocolo", "expressoes")]
    cx = cx_ex.com_arquivo("expressoes", depois)
    return cx, cx.protocolo()


def contexto_com_exclusao_e_negacao(ctx, termo="child rearing", idioma="en",
                                     contagem="irregular", formas=("child rearings",)):
    """(contexto, protocolo) de `contexto_com_exclusao` com a negação declarada em cada base.

    A exclusão exige a capacidade `negacao`: cada fonte recebe o elemento oficial da sintaxe
    e `[composicao] negacao` (operador `AND NOT`, forma `envolve`, no campo da primeira
    faceta que o declara; `TX` onde nenhuma faceta o declara)."""
    cx, d = contexto_com_exclusao(ctx, termo, idioma, contagem, formas)
    fontes = {}
    for x in d["bases"]:
        sigla = x["sigla"]
        try:
            dado = fonte_de(cx, d, sigla)
        except LookupError:
            continue
        comp = dado.setdefault("composicao", {})
        campo = next((f.get("campo") for f in comp.get("facetas") or []
                      if f.get("campo")), None) or "TX"
        dado.setdefault("sintaxe", []).append({
            "elemento": f"Negacao por AND NOT no campo {campo}",
            "categoria": "negacao", "situacao": "oficial",
            "fonte": "https://exemplo/autoteste"})
        comp["negacao"] = {"operador": "AND NOT", "campo": campo, "forma": "envolve"}
        fontes[sigla] = {"arquivos": divide(dado), "estranhos": []}
    return cx.com_fontes(fontes), d


def sem_negacao(dado):
    """O dado unido de `fonte_de` sem a capacidade `negacao`: sem a declaração no
    `[adaptador]`, sem os elementos da sintaxe da categoria (e sem eles nas sondagens que os
    medem) e sem `[composicao] negacao`. É a base dos casos que provam a base sem negação, ou
    que declaram a sua própria: a negação que o pesquisador apura na base não altera o que
    eles provam. Altera e devolve `dado`."""
    (dado.get("adaptador") or {}).pop("negacao", None)
    elementos = {x["elemento"] for x in dado.get("sintaxe") or []
                 if x.get("categoria") == "negacao"}
    dado["sintaxe"] = [x for x in dado.get("sintaxe") or [] if x["elemento"] not in elementos]
    for s in dado.get("sondagens") or []:
        s["elementos"] = [e for e in s.get("elementos") or [] if e not in elementos]
    (dado.get("composicao") or {}).pop("negacao", None)
    return dado


def divide(dado):
    """{papel: dado} do dado unido, pelos arquivos que a gramática declara; a chave que
    nenhum arquivo declara vai à estratégia (o esquema fechado a reprova lá). Os termos da
    forma radical e dos subconjuntos e a redução vêm do arquivo de termos (a leitura da fonte
    os monta em `dado`), e nenhum arquivo da pasta os lista: não voltam."""
    saida = {p: {} for p in A.ARQUIVOS_EDITAVEIS}
    for chave, valor in dado.items():
        if chave == "reducao":
            continue
        if chave in ("radical", "subconjuntos") and isinstance(valor, list):
            valor = [{k: v for k, v in x.items() if k != "termos"} for x in valor]
        if chave == A.T_PROSA.chave and isinstance(valor, dict):
            for campo, texto in valor.items():
                papel = A.PROSA_DO_ARQUIVO.get(campo, "estrategia")
                saida[papel].setdefault(chave, {})[campo] = texto
            continue
        saida[A.ARQUIVO_DA_TABELA.get(chave, "estrategia")][chave] = valor
    return saida


def textos_de(dado):
    """{papel: texto} dos arquivos editáveis do dado unido de `fonte_de`, a volta de
    `divide` por `toml_texto`: a fonte em memória vira os textos que `grava` lê. O papel das
    sondagens, quando o dado traz `resultados`, sai com o bloco por `texto_com_bloco` (a
    tabela `[resultados]` solta no roteiro reprovaria como fora do bloco)."""
    saida = {}
    for papel, parte in divide(dado).items():
        if papel == "sondagens":
            resultados = parte.get(A.TABELA_RESULTADOS) or []
            resto = {k: v for k, v in parte.items() if k != A.TABELA_RESULTADOS}
            # Sem resultado, o arquivo fica sem bloco: a tabela vazia solta no roteiro
            # reprovaria como fora do bloco.
            saida[papel] = texto_com_bloco(documento(resto), resultados, papel) \
                if resultados else documento(resto)
        else:
            saida[papel] = documento(parte)
    return saida


def com_fonte(ctx, sigla, dado, estranhos=()):
    """Contexto com a pasta de `sigla` trocada pela cópia do dado unido; `estranhos` simula
    arquivo ou subpasta fora dos quatro de nome fixo."""
    return ctx.com_fontes({sigla: {"arquivos": divide(copy.deepcopy(dado)),
                                   "estranhos": list(estranhos)}})


def com_registro(ctx, registro):
    """Contexto com o `execucoes.toml` de cada base em memória, a partir do registro agregado
    de ensaio `{"bases": {BDn: {"base": sigla, "execucoes": [...]}}}`: a base sem execução fica
    sem arquivo. O resto da pasta (gramática, procedimento) é o que o `ctx` já tem. Aplicar
    depois de `com_fonte`/`com_config`, que substituem a pasta da base."""
    fontes = {}
    for x in ctx.protocolo()["bases"]:
        bruta = ctx.fonte_bruta(x["sigla"], ctx.config.fonte(x["sigla"]))
        if bruta is None:
            continue
        execucoes = ((registro.get("bases") or {}).get(x["id"]) or {}).get("execucoes") or []
        lido = {"execucoes": copy.deepcopy(execucoes)} if execucoes else None
        fontes[x["sigla"]] = {**bruta, "arquivos": {**bruta["arquivos"], "execucoes": lido}}
    return ctx.com_fontes(fontes)


def execucoes_gravadas(bx, sigla):
    """As execuções que o `execucoes.toml` da base `sigla` tem no disco (a configuração de
    `bx`), pela leitura do dono do registro; [] quando o arquivo não existe. Para os casos que
    provam a gravação."""
    from ..busca.registro import arquivos_das_bases              # noqa: PLC0415
    from ..contexto import Contexto                                # noqa: PLC0415
    bases = [x for x in bx.d["bases"] if x["sigla"] == sigla]
    lidos, _ = arquivos_das_bases(Contexto(bx.config), bases)
    lido = lidos.get(bases[0]["id"]) or {}
    return lido.get("execucoes") or []


def com_arquivos(ctx, sigla, arquivos, estranhos=()):
    """Contexto com a pasta de `sigla` dada arquivo a arquivo ({papel: texto ou dict; None é
    arquivo ausente})."""
    return ctx.com_fontes({sigla: {"arquivos": dict(arquivos), "estranhos": list(estranhos)}})


def selado(resultado):
    """O resultado com o selo recalculado (o que `sondagem executar` gravaria)."""
    r = {k: v for k, v in resultado.items() if k != "selo"}
    r["selo"] = selo_de(r)
    return r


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


def _registradas(dado):
    return {r.get("sondagem") for r in dado.get(A.TABELA_RESULTADOS, [])}


def _sem_resultado(dado):
    """A primeira sondagem com elemento e sem resultado registrado."""
    feitas = _registradas(dado)
    return next((s for s in dado.get("sondagens", [])
                 if s["elementos"] and s["id"] not in feitas), None)


def resultado_sintetico(s, k, quando="2026-01-01T10:00"):
    """Um resultado válido, selado, da sondagem `s` com a leitura `k`."""
    return selado({
        "id": f"{s['id'].lower()}-{quando[:10]}", "sondagem": s["id"], "data_hora": quando,
        # `dados validar` não compara o texto registrado com a fonte: o da consulta por
        # referência (sem `texto`) basta como marcador.
        "consultas": [{"texto": c.get("texto") or c["expressao"], "retorno": 1}
                      for c in s["consultas"]],
        "leitura": k, "observacao": ""})


def _tem_inconclusiva(s):
    return any(x["estado"] == A.SITUACAO_NAO_VERIFICADO for x in s["leituras"])


def registro_com_sondagem(ctx, d):
    """(sigla, dado unido) da primeira base com sondagem de elemento ainda sem resultado,
    com um resultado sintético válido dela, de leitura inconclusiva, acrescentado ao bloco.
    Sem sondagem pendente com elemento, retira da cópia o resultado de uma já registrada que
    tenha leitura inconclusiva, para que a pendência que o caso exercita exista."""
    sigla = base_com(ctx, d, lambda x: _sem_resultado(x) is not None)
    if sigla is None:
        sigla = base_com(ctx, d, lambda x: any(
            s["elementos"] and s["id"] in _registradas(x) and _tem_inconclusiva(s)
            for s in x.get("sondagens", [])))
        if sigla is None:
            return None, None
        dado = fonte_de(ctx, d, sigla)
        s = next(s for s in dado["sondagens"]
                 if s["elementos"] and s["id"] in _registradas(dado)
                 and _tem_inconclusiva(s))
        dado[A.TABELA_RESULTADOS] = [r for r in dado.get(A.TABELA_RESULTADOS, [])
                                     if r.get("sondagem") != s["id"]]
    else:
        dado = fonte_de(ctx, d, sigla)
        s = _sem_resultado(dado)
    k = next(i for i, x in enumerate(s["leituras"], 1)
             if x["estado"] == A.SITUACAO_NAO_VERIFICADO)
    dado.setdefault(A.TABELA_RESULTADOS, []).append(resultado_sintetico(s, k))
    return sigla, dado
