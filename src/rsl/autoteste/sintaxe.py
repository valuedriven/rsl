"""Análise sintática dos módulos do pacote, compartilhada pelas conferências estruturais.

As conferências de `arquivos`, `rede`, `adaptadores` e `dominio_do_protocolo` percorrem a
árvore inteira do pacote a cada módulo sintético injetado. A árvore sintática depende só do
texto: a chave do cache é o próprio texto, e um módulo alterado ou sintético é analisado de
novo. Os nós são só lidos, nunca alterados.
"""

import ast
import functools


@functools.lru_cache(maxsize=None)
def nos(fonte):
    """Os nós da árvore sintática de `fonte`, na ordem de `ast.walk`, analisados uma vez por
    texto."""
    return tuple(ast.walk(ast.parse(fonte)))
