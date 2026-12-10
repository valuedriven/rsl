"""Funções comuns da leitura do protocolo: numeração, percentual e parâmetros."""

from ..erros import ProtocoloInvalido
from ..markdown import normaliza_termo

ORIGEM_PROTOCOLO = "protocolo"


def origem_padrao(cfg):
    return f"padrão ({cfg.nome})"


# ------------------------------------------------------------------------ parâmetros
def _parametro(ctx, params, nome, valor_protocolo, chave_padrao):
    """O do protocolo, se declarado (não None); senão, o padrão do config.toml.

    `params` acumula valor e origem, que `configuracao mostrar` exibe. Trecho do protocolo
    presente e ilegível não chega aqui: o leitor levanta ProtocoloInvalido antes.
    """
    if valor_protocolo is not None:
        valor, origem = valor_protocolo, ORIGEM_PROTOCOLO
    else:
        valor, origem = ctx.config.valor(chave_padrao), origem_padrao(ctx.config)
    params[nome] = {"valor": valor, "origem": origem}
    return valor


def _estrutural(params, nome, valor):
    """Parâmetro estrutural: só do protocolo. O leitor já reprovou a ausência."""
    params[nome] = {"valor": valor, "origem": ORIGEM_PROTOCOLO}
    return valor


def numeracao(ids, identificador, onde, documento="protocolo"):
    """Identificadores em sequência a partir de 1: `prefixo1`, `prefixo2`, ..."""
    prefixo = identificador.prefixo
    esperado = [f"{prefixo}{k}" for k in range(1, len(ids) + 1)]
    if not ids:
        raise ProtocoloInvalido(identificador, f"{onde}: nenhum {prefixo}n encontrado",
                                documento)
    if ids != esperado:
        k = next(k for k, (x, y) in enumerate(zip(ids, esperado)) if x != y)
        raise ProtocoloInvalido(identificador, f"{onde} fora da numeração {prefixo}1 a "
                                               f"{prefixo}{len(ids)}: {ids} — {ids[k]} "
                                               f"onde se esperava {esperado[k]}", documento)


def percentual(s):
    return float(s.replace(",", ".")) / 100


def sem_repeticao(seq):
    vistos, saida = set(), []
    for x in seq:
        k = normaliza_termo(x)
        if k and k not in vistos:
            vistos.add(k)
            saida.append(x)
    return saida

