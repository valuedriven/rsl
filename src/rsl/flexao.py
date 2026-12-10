"""Reexportação da flexão de número durante a change `04-dominio-do-protocolo`.

A regra, as exceções declaradas e a leitura do arquivo de termos passaram a
`dominio/termos.py`; este módulo existe só enquanto os consumidores ainda importam `flexao`,
e sai na tarefa 4.2.
"""

from .dominio.termos import *                                      # noqa: F401,F403
