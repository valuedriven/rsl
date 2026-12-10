"""Forma do arquivo de termos e do registro de consultas terminológicas.

O arquivo de termos guarda a decisão do pesquisador sobre cada termo do quadro; o registro de
consultas guarda o que o script do serviço de terminologia consultou. Os dois têm esquema
fechado, e a ausência do arquivo não reprova.
"""

from ..dominio.esquema import CampoFonte, OPCIONAL, TabelaFonte
from ..gramatica import CONSULTAS, TERMOS

# ====================================================================== arquivo de termos
X = TERMOS
T_RAIZ_TERMOS = TabelaFonte("termos", X, "", exigencia=OPCIONAL,
                            descricao="arquivo ausente: nenhuma decisão nem contagem; TOML "
                                      "inválido ou chave fora do esquema reprova")
T_TERMOS = TabelaFonte("termos.termos", X, "termos", multipla=True, exigencia=OPCIONAL,
                       minimo=0,
                       descricao="uma tabela por termo do quadro, identificada por faceta, "
                                 "idioma e termo; chave repetida reprova; a tabela sem termo "
                                 "no quadro, ou o termo sem tabela, é dessincronia")
CampoFonte(T_TERMOS, "faceta", "texto", descricao="faceta do quadro (FCTn)")
CampoFonte(T_TERMOS, "idioma", "texto", descricao="idioma do quadro")
CampoFonte(T_TERMOS, "termo", "texto", descricao="o termo, na grafia do quadro")
CampoFonte(T_TERMOS, "recusa_padronizacao", "texto", OPCIONAL,
           descricao="o motivo da recusa da padronização pelo ReT")
CampoFonte(T_TERMOS, "termo_adotado", "texto", OPCIONAL,
           descricao="a forma aceita, quando diferente do termo do quadro")
CampoFonte(T_TERMOS, "aceite_ReT", "booleano", OPCIONAL,
           descricao="aceite do ReT; ausente é sem decisão")
D_CONTAGEM = CampoFonte(T_TERMOS, "contagem", "texto", OPCIONAL,
                        dominio=("irregular", "nao_contavel", "vetada"),
                        descricao="`irregular` e `vetada` exigem `formas`; `nao_contavel` não "
                                  "as admite; toda contagem exige `origem`")
EXC_IRREGULAR, EXC_NAO_CONTAVEL, EXC_VETADA = D_CONTAGEM.dominio
CampoFonte(T_TERMOS, "formas", "lista de textos", OPCIONAL,
           descricao="irregular: as formas de plural; vetada: a forma que não se usa")
CampoFonte(T_TERMOS, "origem", "texto", OPCIONAL,
           descricao="fonte ou decisão que sustenta a contagem; exigida com `contagem`")
CampoFonte(T_TERMOS, "equivale", "lista de textos", OPCIONAL,
           descricao="termos do quadro, da mesma faceta e de outro idioma, na forma "
                     "\"<termo> (<idioma>)\"; termo ausente do quadro reprova; a "
                     "equivalência não precisa ser recíproca")
CampoFonte(T_TERMOS, "nota_escopo", "texto", OPCIONAL,
           descricao="nota de escopo do termo")
_MOTIVO_DO_SCRIPT = ("campo do script, do registro de consultas (`[execucao] consultas`)")
for _c in ("consultado_em", "origem_da_consulta", "termos_localizados", "termo_recomendado",
           "recomendacao"):
    T_TERMOS.retirados[_c] = _MOTIVO_DO_SCRIPT
T_PALAVRAS = TabelaFonte("termos.palavras", X, "palavras", multipla=True, exigencia=OPCIONAL,
                         minimo=0,
                         descricao="contagem da palavra principal de uma locução (a última em "
                                   "`en`; a primeira em `pt` e `es`), nas mesmas regras de "
                                   "`[[termos]]`; palavra repetida no idioma reprova; não é "
                                   "sincronizada com o quadro")
CampoFonte(T_PALAVRAS, "forma", "texto", descricao="a palavra, na grafia do quadro")
CampoFonte(T_PALAVRAS, "idioma", "texto", descricao="idioma do quadro")
CampoFonte(T_PALAVRAS, "contagem", "texto", dominio=("irregular", "nao_contavel", "vetada"),
           descricao="`irregular` e `vetada` exigem `formas`; `nao_contavel` não as admite")
CampoFonte(T_PALAVRAS, "formas", "lista de textos", OPCIONAL,
           descricao="irregular: as formas de plural da palavra; vetada: a forma que não se "
                     "usa")
CampoFonte(T_PALAVRAS, "origem", "texto",
           descricao="fonte ou decisão que sustenta a contagem")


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
