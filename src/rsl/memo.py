"""Memo explícito das primitivas puras de uma execução.

A chave de cada entrada é derivada do conteúdo das entradas da primitiva — nunca de um
contador mantido à mão —, e a vida é a do contexto que o criou: o comando o descarta ao
terminar. Primitiva que lê arquivo, configuração, fonte ou contexto não ganha cache de
módulo: o autoteste troca esses insumos e precisa ver a troca.

Exceção: função folha pura, cujo resultado depende só dos argumentos imutáveis e que não
chama outro nome de módulo que o autoteste troque (`markdown.normaliza_termo`,
`coerencia.grafia_entre_idiomas`, `le_toml`, `geracao.subsumidos`,
`cobertura._conteudo` e `_candidatos`, `markdown.normaliza`,
`markdown._cabecalhos_do_texto`), pode usar
`functools.lru_cache` limitado; resultado mutável sai como cópia nova a cada chamada. A
troca feita pelo autoteste religa o nome no módulo e contorna o cache, de modo que o caso
continua a falhar com a regra trocada.
"""

import functools
import hashlib
import json
import pickle
import tomllib


def _canonico(valor):
    """Forma JSON-estável de `valor`: dicionários viram pares ordenados pelo `repr` da chave,
    e o que não é JSON vira o seu `repr`. Assim chave de tupla (`excecoes` de flexão) não
    derruba o digest, e dois conteúdos iguais produzem o mesmo texto."""
    if isinstance(valor, dict):
        return [[repr(k), _canonico(v)] for k, v in sorted(valor.items(), key=lambda i: repr(i[0]))]
    if isinstance(valor, (list, tuple)):
        return [_canonico(x) for x in valor]
    if isinstance(valor, (str, int, float, bool)) or valor is None:
        return valor
    return repr(valor)


def digest(valor):
    """SHA-256 do conteúdo de `valor`, para chave de memo dentro do processo.

    Um termo alterado produz outro digest: a serialização por `pickle` é fiel (desfazê-la
    devolve um valor igual), de modo que bytes iguais implicam conteúdo igual. O contrário
    vale para o mesmo valor e para cópia feita dele (`deepcopy`, nova leitura do mesmo
    texto), mas não para todo par de conteúdos iguais: a ordem de inserção de um dict ou a
    partilha de um subobjeto mudam os bytes. Isso custa só uma falta de cache, nunca um
    resultado trocado. O digest não sai do processo. Valor que o `pickle` não serializa
    (função local, objeto sem redução) cai na forma canônica, mais lenta.
    """
    try:
        dado = pickle.dumps(valor, protocol=pickle.HIGHEST_PROTOCOL)
    except (pickle.PicklingError, TypeError, AttributeError):
        dado = json.dumps(_canonico(valor), ensure_ascii=False,
                          separators=(",", ":")).encode("utf-8")
        dado = b"J" + dado
    return hashlib.sha256(dado).hexdigest()


class Memo:
    """Dicionário de resultados por espaço de nome e chave de conteúdo.

    A chave deve conter todo insumo da primitiva: um cache com chave incompleta devolveria
    resultado velho quando o teste troca o insumo. `pega` não guarda nada quando `calcula`
    levanta: a falha se repete na próxima chamada, em vez de virar resultado.
    """

    def __init__(self):
        self._dados = {}

    def pega(self, espaco, chave, calcula):
        k = (espaco, chave)
        if k not in self._dados:
            self._dados[k] = calcula()
        return self._dados[k]

    def limpa(self):
        self._dados.clear()

    def __len__(self):
        return len(self._dados)


@functools.lru_cache(maxsize=256)
def _toml_serializado(texto):
    return pickle.dumps(tomllib.loads(texto), protocol=pickle.HIGHEST_PROTOCOL)


def le_toml(texto):
    """`tomllib.loads(texto)`, com a leitura de cada texto feita uma vez por processo. O
    dado guardado é o serializado, e cada chamada recebe uma cópia nova: quem altera o dict
    devolvido não altera o que a próxima chamada lê. Texto ilegível levanta
    `tomllib.TOMLDecodeError`, como `tomllib.loads`, e nada fica guardado."""
    return pickle.loads(_toml_serializado(str(texto)))
