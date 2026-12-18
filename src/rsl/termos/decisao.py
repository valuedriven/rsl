"""Recomendação, aceite do ReT e linha do termo no controle terminológico.

A linha esperada de um termo no QT resulta da tabela desse termo no registro
(`[protocolo] termos`), na faceta e no idioma dele:

- `aceite_ReT = true` e `classificacao_recomendada = descritor` → "Descritores correspondentes";
- `aceite_ReT = true` e `classificacao_recomendada = sinônimo` → "Termos sinônimos ou relacionados";
- qualquer outro caso (`false`, aceite ausente, recomendação vazia, registro ausente) → sem
  linha esperada: a linha fica a decidir pelo ReT. A ausência não é "Termo livre".

`classificacao_recomendada` é a proposta da máquina e sozinha não classifica; o aceite é a decisão do
pesquisador. Os domínios dos dois campos são conferidos na leitura do registro
(`registro.le`).
"""

from ..dominio.controle_terminologico import LINHAS_CT, R_DESCRITORES, R_RELACIONADOS
from ..config import relativo
from ..markdown import normaliza_termo
from . import registro as R

ROTULO = {r.interno: r.texto for r in LINHAS_CT}
_LINHA_DA_RECOMENDACAO = {R.REC_DESCRITOR: R_DESCRITORES.interno,
                          R.REC_SINONIMO: R_RELACIONADOS.interno}


def aceito(tabela):
    """O ReT aceitou a recomendação. Nomeada para que o autoteste a troque e prove que o
    caso falharia com `false` tratado como `true`."""
    return R.aceite(tabela) is True


def so_sugestoes(tabela):
    """O termo foi consultado e só tem sugestões: `termos_localizados` com itens (diferente de
    `["sem sugestões"]`) e sem recomendação. Não há o que aceitar: o aceite é opcional (`true`
    adota a sugestão; `false` ou ausente mantêm o termo), e o termo não é pendência nem é
    relatado pela linha. Nomeada para que o autoteste a desligue e prove que os casos falhariam."""
    return (R.consultado(tabela)
            and bool(tabela.get("termos_localizados"))
            and not R.sem_sugestoes(tabela)
            and tabela.get("classificacao_recomendada") == R.REC_SUGESTAO)


def linha_da_tabela(tabela):
    """Linha interna esperada para a tabela de um termo, ou None."""
    if not aceito(tabela):
        return None
    return _LINHA_DA_RECOMENDACAO.get(tabela.get("classificacao_recomendada"))


def aceitos_sem_recomendacao(tabelas):
    """{(faceta, idioma, termo normalizado)} dos termos sem o que relatar pela linha: com
    `aceite_ReT = true` e sem recomendação de linha (o aceite decide a posição) ou só com
    sugestões, qualquer que seja o aceite."""
    return {R.chave_de(t) for t in tabelas or []
            if (aceito(t) and linha_da_tabela(t) is None) or so_sugestoes(t)}


def registro(ctx):
    """Tabelas do registro do contexto; None se ele não existe. DadosInvalidos se ilegível."""
    texto = ctx.texto_validacao
    if texto is None:
        return None
    return R.le(texto, ctx.caminhos_termos)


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
    aguardando consulta). `aceite_ReT = false` é decisão e não entra; o termo só com
    sugestões (`so_sugestoes`) não é pendência de aceite e não entra; o termo excluído está
    fora da consulta e do aceite."""
    from ..dominio.termos import FACETA_EXCLUIDOS                   # noqa: PLC0415
    return [t for t in R.sincroniza(d, tabelas or [])
            if t["faceta"] != FACETA_EXCLUIDOS
            and not R.decidido(t) and not so_sugestoes(t)]
