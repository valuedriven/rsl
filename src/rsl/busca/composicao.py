"""Reexportação da álgebra da composição durante a change `04-dominio-do-protocolo`.

As funções passaram a `dominio/expressoes.py`; este módulo existe só enquanto os
consumidores de `busca` ainda importam `composicao`, e sai na tarefa 4.2.
"""

from ..dominio.expressoes import (combinacoes, derivaveis,        # noqa: F401
                                  grupos_em_facetas, prova_da_composicao, satisfaz_em)
