"""Reexportação dos leitores do protocolo durante a mudança `04-dominio-do-protocolo`.

Os leitores passaram aos módulos de entidade de `dominio/`; este módulo existe só enquanto os
consumidores ainda importam `leitura`, e sai na tarefa 4.2. `LINHAS` é a única declaração que
fica aqui, porque é derivada de `controle_terminologico.LINHAS_CT`.
"""

from .dominio import sementes_do_arquivo                         # noqa: F401
from .dominio.comum import (ORIGEM_PROTOCOLO, _estrutural, _parametro,  # noqa: F401
                            numeracao, origem_padrao, percentual, sem_repeticao)
from .dominio.controle_terminologico import (LINHAS_CT, endereco,  # noqa: F401
                                             instrumentos_do_termo, lingua_nativa)
from .dominio.criterios import recorte                            # noqa: F401
from .dominio.expressoes import (ORIGEM_COMPOSICAO, _NUMERO_NO_TEXTO,  # noqa: F401
                                 _PERCENTUAL_NO_TEXTO, _valor_do_parametro,
                                 aplica_parametros, grupos_de_composicao, papeis,
                                 papeis_das_expressoes)
from .dominio.questoes import ancoras                             # noqa: F401
from .dominio.sementes import (ET_AL_MINIMO, PALAVRAS_REFERENCIA_CURTA,  # noqa: F401
                               abrevia_autoria, autoria_exibida, confere_referencia_curta,
                               distribuicao, junta_zotero, referencia,
                               referencia_curta_sugerida, sementes)

LINHAS = tuple(r.interno for r in LINHAS_CT)
