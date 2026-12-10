"""Reexportação da leitura do protocolo em TOML durante a change `04-dominio-do-protocolo`.

Os leitores e a análise passaram aos módulos de entidade de `dominio/`; este módulo existe só
enquanto `protocolo_legivel` e o autoteste ainda importam `protocolo_toml`, e sai na tarefa
4.2. `analisa` é o nome antigo de `dominio.carrega`.
"""

from .dominio import carrega as analisa                             # noqa: F401
from .dominio import le_arquivo, sementes_do_arquivo, trechos_de_prosa  # noqa: F401
from .dominio.controle_terminologico import (                       # noqa: F401
    _celula_do_quadro, instrumentos_do_quadro, quadro)
from .dominio.criterios import criterios                            # noqa: F401
from .dominio.esquema import _campo, _no_arquivo, _recusa, valida_esquema  # noqa: F401
from .dominio.expressoes import expressoes, parametros_de_qualidade, strings  # noqa: F401
from .dominio.fontes import fontes                                  # noqa: F401
from .dominio.instrumentos import instrumentos_e_ferramentas        # noqa: F401
from .dominio.procedimentos import procedimentos                    # noqa: F401
from .dominio.questoes import facetas, questoes                     # noqa: F401
from .dominio.revocacao import escada, orientacao                   # noqa: F401
