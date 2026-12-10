"""Reexportação do DOI durante a change `04-dominio-do-protocolo`.

A normalização e o nome de arquivo passaram a `dominio/comum.py`; este módulo existe só
enquanto os consumidores ainda importam `doi`, e sai na tarefa 4.2.
"""

from .dominio.comum import _PREFIXO_DOI as _PREFIXO                # noqa: F401
from .dominio.comum import nome_arquivo, normaliza                  # noqa: F401
