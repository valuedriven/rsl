#!/usr/bin/env python3
"""Converte o registro das execuções de JSON para TOML.

Uso: python3 migra_registro.py <registro.json> <registro_coleta.toml>

Relê o TOML escrito e só grava se a estrutura lida dele for igual à lida do JSON; sem
igualdade, não grava e sai com código 1. Não apaga o JSON. Roda a partir da raiz do projeto
(importa o escritor do próprio projeto).
"""

import json
import pathlib
import sys
import tomllib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / "src"))
from rsl.busca.registro_toml import texto_do_registro                # noqa: E402


def main(origem, destino):
    origem, destino = pathlib.Path(origem), pathlib.Path(destino)
    lido = json.loads(origem.read_text(encoding="utf-8"))
    texto = texto_do_registro(lido)
    if tomllib.loads(texto) != lido:
        print("As estruturas lidas do JSON e do TOML diferem: nada foi gravado.",
              file=sys.stderr)
        return 1
    destino.write_text(texto, encoding="utf-8")
    n = sum(len(b.get("execucoes") or []) for b in lido.get("bases", {}).values())
    print(f"{destino}: {n} execuções, estruturas lidas iguais.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    sys.exit(main(*sys.argv[1:]))
