"""Forma do mapeamento das etapas e do instantâneo das chaves.

O mapeamento é editado pelo pesquisador; o instantâneo é escrito só por `corpus contar
--gravar`. Cada etapa posterior à identificação (`triagem_titulo_resumo`, `texto_completo`,
`incluidos`) é uma tabela opcional, com exatamente um de `colecao` ou `etiqueta`. O
instantâneo acrescenta `chaves` (as chaves lidas) e a data e hora da gravação, e não guarda
contagem.
"""

import pathlib

from .. import arquivos as A
from ..dominio.esquema import (INSTANTANEO, MAPEAMENTO, OPCIONAL, CampoFonte, TabelaFonte,
                               valida_esquema)
from ..erros import ProtocoloInvalido

ETAPAS = ("triagem_titulo_resumo", "texto_completo", "incluidos")
TRIAGEM, TEXTO, INCLUIDOS = ETAPAS

# ================================================================ mapeamento das etapas
T_RAIZ_MAP = TabelaFonte(
    "mapeamento", MAPEAMENTO, "", exigencia=OPCIONAL,
    descricao="o arquivo pode faltar; com ele, uma tabela por etapa mapeada, entre "
              f"{', '.join(ETAPAS)}; chave fora delas reprova")
T_MAP = {}
for _etapa in ETAPAS:
    T_MAP[_etapa] = TabelaFonte(
        f"mapeamento.{_etapa}", MAPEAMENTO, _etapa, exigencia=OPCIONAL,
        descricao="exatamente um de `colecao` (chave de coleção do Zotero) ou `etiqueta` "
                  "(nome de etiqueta); os dois juntos, ou nenhum, reprovam")
    CampoFonte(T_MAP[_etapa], "colecao", "texto", OPCIONAL)
    CampoFonte(T_MAP[_etapa], "etiqueta", "texto", OPCIONAL)

# ============================================================ instantâneo das chaves
T_RAIZ_INST = TabelaFonte(
    "instantaneo", INSTANTANEO, "", exigencia=OPCIONAL,
    descricao="escrito só por `corpus contar --gravar`; o arquivo pode faltar. Traz as "
              "etapas mapeadas na gravação, com a origem e as chaves ordenadas; não guarda "
              "contagem")
CampoFonte(T_RAIZ_INST, "data_hora", "texto",
           descricao="data e hora da gravação, ISO 8601")
T_INST = {}
for _etapa in ETAPAS:
    T_INST[_etapa] = TabelaFonte(
        f"instantaneo.{_etapa}", INSTANTANEO, _etapa, exigencia=OPCIONAL,
        descricao="exatamente um de `colecao` ou `etiqueta`, como no mapeamento, e as "
                  "`chaves` dos itens que a etapa continha")
    CampoFonte(T_INST[_etapa], "colecao", "texto", OPCIONAL)
    CampoFonte(T_INST[_etapa], "etiqueta", "texto", OPCIONAL)
    CampoFonte(T_INST[_etapa], "chaves", "lista de textos")


def _origem(tabela, fonte, etapa):
    """(tipo, valor) da origem da etapa: exatamente um de `colecao` ou `etiqueta`."""
    tem_colecao, tem_etiqueta = "colecao" in tabela, "etiqueta" in tabela
    if tem_colecao == tem_etiqueta:
        campos = "`colecao` e `etiqueta`" if tem_colecao else "nem `colecao` nem `etiqueta`"
        raise ProtocoloInvalido(
            fonte, f"etapa {etapa!r} com {campos}: exatamente um dos dois identifica a "
                   f"origem")
    return ("colecao", tabela["colecao"]) if tem_colecao else ("etiqueta", tabela["etiqueta"])


def le_mapeamento(dado):
    """{etapa: (tipo, valor)} das etapas mapeadas; o arquivo vazio é nenhuma etapa."""
    valida_esquema(dado, MAPEAMENTO, T_RAIZ_MAP)
    etapas = {}
    for etapa in ETAPAS:
        if etapa in dado:
            etapas[etapa] = _origem(dado[etapa], T_MAP[etapa], etapa)
    return etapas


def le_instantaneo(dado):
    """(data_hora, {etapa: {"origem": (tipo, valor), "chaves": [...]}})."""
    valida_esquema(dado, INSTANTANEO, T_RAIZ_INST)
    etapas = {}
    for etapa in ETAPAS:
        if etapa not in dado:
            continue
        etapas[etapa] = {"origem": _origem(dado[etapa], T_INST[etapa], etapa),
                         "chaves": list(dado[etapa]["chaves"])}
    return dado["data_hora"], etapas


def le_arquivo(caminho, rotulo=None):
    """(dado, erro) do TOML no caminho; (None, None) quando o arquivo não existe.

    O erro é a mensagem de leitura, com o rótulo dado (o caminho relativo à raiz); quem lê
    decide o código."""
    caminho = pathlib.Path(caminho)
    nome = rotulo or str(caminho)
    if not caminho.exists():
        return None, None
    try:
        texto = caminho.read_text(encoding="utf-8")
    except OSError as e:
        return None, f"{nome}: ilegível ({e})"
    try:
        return A.le_toml(texto), None
    except A.TOMLDecodeError as e:
        return None, f"{nome}: ilegível: {e}"


def texto_do_instantaneo(data_hora, mapeamento, conjuntos):
    """O TOML do instantâneo: a data e hora e, por etapa mapeada, a origem e as chaves
    ordenadas. Não guarda contagem (design, decisão 6)."""
    dado = {"data_hora": data_hora}
    for etapa in ETAPAS:
        if etapa not in mapeamento:
            continue
        tipo, valor = mapeamento[etapa]
        dado[etapa] = {tipo: valor, "chaves": sorted(conjuntos[etapa])}
    return A.documento(dado)
