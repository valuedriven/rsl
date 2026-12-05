"""Marcador de atualização de uma cópia do Zotero.

Junto de cada cópia (a exportação de uma execução e a cópia da coleção de sementes) fica
`<nome sem a extensão>.versao.json`. Ele guarda a biblioteca, a coleção, a via, a versão
da biblioteca na leitura, a versão de cada item lido (com as chaves da coleção separadas
das chaves que a deduplicação moveu) e a data e hora da leitura. A conferência usa esses
dados para decidir se a cópia pode ser reaproveitada; o marcador é gravado depois da cópia,
para que uma interrupção nunca deixe marcador novo sobre cópia velha.
"""

import json
import os
import pathlib
import tempfile

SUFIXO = ".versao.json"
CAMPOS = ("biblioteca", "colecao", "via", "versao_biblioteca", "lida_em", "itens",
          "colecao_chaves")


def caminho(copia):
    """O marcador que acompanha a cópia: mesma pasta, nome sem a extensão e `SUFIXO`."""
    copia = pathlib.Path(copia)
    raiz = copia.name[:-len(copia.suffix)] if copia.suffix else copia.name
    return copia.with_name(raiz + SUFIXO)


def le(copia):
    """(documento, motivo): `(None, "marcador ausente")` sem arquivo, `(None, motivo)` se
    ilegível ou fora da forma, `(doc, "")` quando utilizável."""
    caminho_marcador = caminho(copia)
    if not caminho_marcador.exists():
        return None, "marcador ausente"
    try:
        doc = json.loads(caminho_marcador.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None, "marcador ilegível"
    if not isinstance(doc, dict):
        return None, "marcador fora da forma"
    faltam = [c for c in CAMPOS if c not in doc]
    if faltam or not isinstance(doc.get("itens"), dict) \
            or not isinstance(doc.get("colecao_chaves"), list):
        return None, "marcador fora da forma"
    return doc, ""


def grava(copia, doc):
    """Grava o marcador de forma atômica, depois da cópia já gravada."""
    destino = caminho(copia)
    destino.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=destino.parent, prefix=f".{destino.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
        os.replace(tmp, destino)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    return destino
