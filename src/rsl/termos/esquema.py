"""Forma do arquivo de termos.

O arquivo de termos guarda, por termo do quadro, a consulta terminológica (escrita pelo
script) e a decisão do pesquisador. O esquema é fechado, e a ausência do arquivo não reprova.
"""

from ..dominio.esquema import TERMOS
from ..dominio.termos import (CAMPOS_DA_CONSULTA, D_CONTAGEM, D_ORIGEM_DA_CONSULTA,  # noqa: F401
                              D_RECOMENDACAO, EXC_IRREGULAR, EXC_NAO_CONTAVEL, EXC_VETADA,
                              T_PALAVRAS, T_RAIZ_TERMOS, T_TERMOS)

# As declarações do arquivo de termos moram em `dominio/termos.py`, dono da entidade; aqui
# ficam reexportadas para o contrato e para os consumidores do registro dos termos.
X = TERMOS
