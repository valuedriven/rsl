"""Funções comuns da leitura do protocolo: numeração, percentual, parâmetros e a
normalização do DOI."""

import re

from ..erros import ProtocoloInvalido
from ..markdown import normaliza_termo

ORIGEM_PROTOCOLO = "protocolo"

# Classe declarada de cada expressão (`classe` em `[protocolo] expressoes`): o domínio, o nome
# por extenso de cada uma, usado na ajuda e nos relatórios, e o nome da perda da restrição.
CLASSE_GERAL = "geral"
CLASSE_COMPLEMENTAR = "complementar"
CLASSES = (CLASSE_GERAL, CLASSE_COMPLEMENTAR)
NOME_DA_CLASSE = {CLASSE_GERAL: "expressão geral", CLASSE_COMPLEMENTAR: "expressão complementar"}
PERDA_DA_RESTRICAO = "perda da restrição"

# ------------------------------------------------------------------------- DOI
# Um só lugar para a normalização: a junção do arquivo de sementes com a cópia da coleção do
# Zotero, a recuperação pelo DOI em `indicadores medir --recuperacao`, a anatomia da perda e o nome das
# respostas brutas da OpenAlex comparam o DOI da mesma forma.
_PREFIXO_DOI = re.compile(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", re.IGNORECASE)


def normaliza(valor):
    """DOI para comparação: caixa baixa, sem o prefixo de URL do DOI nem `doi:`."""
    s = str(valor or "").strip()
    return _PREFIXO_DOI.sub("", s).strip().lower()


def nome_arquivo(valor):
    """Nome de arquivo derivado do DOI normalizado: `/` e outros caracteres fora de
    `[a-z0-9._-]` viram `_`. O nome vem do DOI, não do `id` da semente: renumerar semente
    não exige renomear evidência."""
    return re.sub(r"[^a-z0-9._-]", "_", normaliza(valor)) + ".json"


def origem_padrao(cfg):
    return f"padrão ({cfg.nome})"


# ------------------------------------------------------------------------ parâmetros
def _parametro(ctx, params, nome, valor_protocolo, chave_padrao):
    """O do protocolo, se declarado (não None); senão, o padrão do config.toml.

    `params` acumula valor e origem, que `projeto mostrar --configuracao` exibe. Trecho do protocolo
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

