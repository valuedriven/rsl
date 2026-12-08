"""Recomendação, aceite do ReT e linha do termo no controle terminológico.

A linha esperada de um termo no CT resulta da tabela desse termo no registro
(`[dados] validacao`), na faceta e no idioma dele:

- `aceite_ReT = true` e `recomendacao = descritor` → "Descritores correspondentes";
- `aceite_ReT = true` e `recomendacao = sinônimo` → "Termos sinônimos ou relacionados";
- qualquer outro caso (`false`, aceite ausente, recomendação vazia, registro ausente) → sem
  linha esperada: a linha fica a decidir pelo ReT. A ausência não é "Termo livre".

`recomendacao` é a proposta da máquina e sozinha não classifica; o aceite é a decisão do
pesquisador. Os domínios dos dois campos são conferidos na leitura do registro
(`registro.le`).
"""

from .. import gramatica as G
from ..config import relativo
from ..markdown import normaliza_termo
from . import registro as R

ROTULO = {r.interno: r.texto for r in G.LINHAS_CT}
_LINHA_DA_RECOMENDACAO = {R.REC_DESCRITOR: G.R_DESCRITORES.interno,
                          R.REC_SINONIMO: G.R_RELACIONADOS.interno}


def aceito(tabela):
    """O ReT aceitou a recomendação. Nomeada para que o autoteste a troque e prove que o
    caso falharia com `false` tratado como `true`."""
    return R.aceite(tabela) is True


def linha_da_tabela(tabela):
    """Linha interna esperada para a tabela de um termo, ou None."""
    if not aceito(tabela):
        return None
    return _LINHA_DA_RECOMENDACAO.get((tabela.get("recomendacao") or "").strip())


def aceitos_sem_recomendacao(tabelas):
    """{(faceta, idioma, termo normalizado)} dos termos com `aceite_ReT = true` e sem
    recomendação de linha: o aceite do ReT decide a posição, e não há o que relatar."""
    return {R.chave_de(t) for t in tabelas or []
            if aceito(t) and linha_da_tabela(t) is None}


def registro(ctx):
    """Tabelas do registro do contexto; None se ele não existe. DadosInvalidos se ilegível."""
    texto = ctx.texto_validacao
    if texto is None:
        return None
    return R.le(texto, relativo(ctx.config.caminho("dados.validacao")))


def linhas_esperadas(d, tabelas):
    """{(faceta, idioma, termo normalizado): linha interna} dos termos com linha esperada.
    Tabela sem termo no quadro não classifica termo algum."""
    quadro = {R.chave(*x) for x in R.termos_do_quadro(d)}
    saida = {}
    for t in tabelas or []:
        k = R.chave_de(t)
        linha = linha_da_tabela(t)
        if k in quadro and linha is not None:
            saida[k] = linha
    return saida


def esperada(mapa, fid, idioma, termo):
    """Linha esperada internamente, ou None quando não há. A ausência não significa "Termo
    livre": significa que a linha fica a decidir pelo ReT."""
    return mapa.get((fid, idioma, normaliza_termo(termo)))


def sem_aceite(d, tabelas):
    """Tabelas, sincronizadas com o quadro, de termo ainda sem decisão do ReT (inclusive o
    aguardando consulta). `aceite_ReT = false` é decisão e não entra."""
    return [t for t in R.sincroniza(d, tabelas or []) if not R.decidido(t)]
