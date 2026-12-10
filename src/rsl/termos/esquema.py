"""Forma do arquivo de termos e do registro de consultas terminológicas.

O arquivo de termos guarda a decisão do pesquisador sobre cada termo do quadro; o registro de
consultas guarda o que o script do serviço de terminologia consultou. Os dois têm esquema
fechado, e a ausência do arquivo não reprova.
"""

from ..dominio.esquema import CONSULTAS, TERMOS, CampoFonte, OPCIONAL, TabelaFonte
from ..dominio.termos import (D_CONTAGEM, EXC_IRREGULAR, EXC_NAO_CONTAVEL,  # noqa: F401
                              EXC_VETADA, T_PALAVRAS, T_RAIZ_TERMOS, T_TERMOS)

# ====================================================================== arquivo de termos
# As declarações do arquivo de termos moram em `dominio/termos.py`, dono da entidade; aqui
# ficam reexportadas para o contrato e para os consumidores do registro de consultas.
X = TERMOS


# ============================================================ registro de consultas
C = CONSULTAS
T_RAIZ_CONSULTAS = TabelaFonte("consultas", C, "", exigencia=OPCIONAL,
                               descricao="arquivo ausente: nenhum termo consultado; TOML "
                                         "inválido ou chave fora do esquema reprova")
T_CONSULTAS = TabelaFonte("consultas.termos", C, "termos", multipla=True,
                          exigencia=OPCIONAL, minimo=0,
                          descricao="uma tabela por termo do quadro, só com campos do "
                                    "script; campo de decisão (`aceite_ReT`, `termo_adotado`, "
                                    "`recusa_padronizacao`), campo desconhecido, campo "
                                    "retirado ou chave repetida reprova")
CampoFonte(T_CONSULTAS, "faceta", "texto", descricao="faceta do quadro (FCTn)")
CampoFonte(T_CONSULTAS, "idioma", "texto", descricao="idioma do quadro")
CampoFonte(T_CONSULTAS, "termo_informado", "texto", descricao="o termo, na grafia do quadro")
CampoFonte(T_CONSULTAS, "consultado_em", "texto", OPCIONAL,
           descricao="marcador de congelamento; ausente é termo aguardando consulta")
CampoFonte(T_CONSULTAS, "origem_da_consulta", "texto", OPCIONAL,
           dominio=("automática", "manual"),
           descricao="`manual` só no termo interrompido por fonte externa; exige "
                     "`consultado_em`")
CampoFonte(T_CONSULTAS, "termos_localizados", "lista de textos", OPCIONAL,
           descricao="termos devolvidos, cada um com o instrumento entre parênteses; sem "
                     "nada devolvido, `[\"sem sugestões\"]`")
CampoFonte(T_CONSULTAS, "termo_recomendado", "texto", OPCIONAL,
           descricao="o rótulo recomendado, na forma base e em caixa baixa")
CampoFonte(T_CONSULTAS, "recomendacao", "texto", OPCIONAL, dominio=("descritor", "sinônimo"),
           descricao="descritor ou sinônimo; ausente sem recomendação")
for _c, _m in (("aceite_ReT", "decisão do pesquisador, do arquivo de termos "
                              "(`[protocolo] termos`)"),
               ("termo_adotado", "decisão do pesquisador, do arquivo de termos "
                                 "(`[protocolo] termos`)"),
               ("recusa_padronizacao", "decisão do pesquisador, do arquivo de termos "
                                       "(`[protocolo] termos`)"),
               ("instrumento", "as respostas passaram ao campo `termos_localizados`"),
               ("termo_encontrado", "as respostas passaram ao campo `termos_localizados`"),
               ("encontrados", "as respostas passaram ao campo `termos_localizados`")):
    T_CONSULTAS.retirados[_c] = _m
