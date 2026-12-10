"""Reexportação da gramática do protocolo durante a mudança `04-dominio-do-protocolo`.

As declarações e os leitores passaram aos módulos de entidade de `dominio/`; este módulo
existe só enquanto os consumidores ainda importam `gramatica`, e sai na tarefa 4.2. Não
declare nada aqui: qualquer cópia duplicaria o grupo em `ELEMENTOS` e mudaria
`gramatica mostrar`.
"""

from .dominio.esquema import *                                     # noqa: F401,F403
from .dominio.questoes import *                                    # noqa: F401,F403
from .dominio.controle_terminologico import *                      # noqa: F401,F403
from .dominio.expressoes import *                                  # noqa: F401,F403
from .dominio.criterios import *                                   # noqa: F401,F403
from .dominio.revocacao import *                                   # noqa: F401,F403
from .dominio.fontes import *                                      # noqa: F401,F403
from .dominio.procedimentos import *                               # noqa: F401,F403
from .dominio.instrumentos import *                                # noqa: F401,F403
from .dominio.sementes import *                                    # noqa: F401,F403
from .dominio import (LOCAL_DOS_TRECHOS, RAIZ_DO_PROTOCOLO,         # noqa: F401
                      SECOES_LEGIVEIS, TRECHOS_POR_LINHA, exigidos,
                      tabelas_do_protocolo, trechos)
