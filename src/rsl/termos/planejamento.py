"""Planejamento da validação terminológica: que termo se valida em que instrumento.

Um termo do quadro de uma faceta é planejado para cada instrumento cuja coluna FCTs traz a
faceta e cuja coluna Idiomas traz o idioma do termo, no endereço resolvido do seu `Caminho`
(`leitura.instrumentos_do_termo`), na ordem da tabela de instrumentos. Instrumento `Manual`
não é consultado: dele resulta a pendência de validação manual, mostrada na listagem e
derivada do protocolo — nunca termo não encontrado.
"""

import re

from .. import gramatica as G
from ..leitura import instrumentos_do_termo

STATUS_MANUAL = "pendente de validação manual"


def norm(s):
    return re.sub(r"\s+", " ", s or "").strip().lower()


def automaticos(d, fid, idioma):
    """Instrumentos `Automático` planejados para a faceta e o idioma, na ordem da tabela."""
    return [i for i in instrumentos_do_termo(d, fid, idioma)
            if i["modo"] == G.MODO_AUTOMATICO]


def manuais(d, fid, idioma):
    """Instrumentos `Manual` planejados para a faceta e o idioma."""
    return [i for i in instrumentos_do_termo(d, fid, idioma) if i["modo"] == G.MODO_MANUAL]
