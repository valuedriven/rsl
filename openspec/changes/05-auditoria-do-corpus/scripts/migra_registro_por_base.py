#!/usr/bin/env python3
"""Migra o registro central das execuções para um `execucoes.toml` por base.

Uso: python3 migra_registro_por_base.py <registro_central.toml> <pasta_das_buscas>
      [--apagar-central]

Lê o registro central (`[[bases.BDn]]` com `base` e `execucoes`), grava o `execucoes.toml`
de cada base com execução em `<pasta_das_buscas>/<sigla>/` e relê os arquivos novos,
conferindo campo a campo que as execuções são as mesmas do central. Sem igualdade, não apaga
o central e sai com código 1. Com `--apagar-central`, apaga o central só depois da
conferência. Roda a partir da raiz do projeto: importa o escritor do próprio projeto.
"""

import pathlib
import sys
import tomllib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / "src"))
from rsl.busca.registro_toml import escreve                     # noqa: E402


def _diferenca(esperado, lido, onde):
    """A primeira diferença entre o central e o arquivo, nomeando o caminho; None se iguais."""
    if isinstance(esperado, dict) and isinstance(lido, dict):
        for chave in sorted(set(esperado) | set(lido)):
            if chave not in esperado:
                return f"{onde}.{chave}: só no arquivo"
            if chave not in lido:
                return f"{onde}.{chave}: só no central"
            d = _diferenca(esperado[chave], lido[chave], f"{onde}.{chave}")
            if d:
                return d
        return None
    if isinstance(esperado, list) and isinstance(lido, list):
        if len(esperado) != len(lido):
            return f"{onde}: {len(esperado)} no central, {len(lido)} no arquivo"
        for n, (a, b) in enumerate(zip(esperado, lido)):
            d = _diferenca(a, b, f"{onde}[{n}]")
            if d:
                return d
        return None
    if esperado != lido:
        return f"{onde}: central {esperado!r} × arquivo {lido!r}"
    return None


def main(origem, pasta, apagar=False):
    origem, pasta = pathlib.Path(origem), pathlib.Path(pasta)
    central = tomllib.loads(origem.read_text(encoding="utf-8"))
    bases = central.get("bases")
    if not isinstance(bases, dict):
        print(f"{origem}: sem a raiz `bases` — não é o registro central.",
              file=sys.stderr)
        return 1
    escritos = []
    for bd, base in bases.items():
        if not isinstance(base, dict):
            print(f"{origem}: {bd} não é uma tabela.", file=sys.stderr)
            return 1
        sigla = base.get("base")
        if not sigla:
            print(f"{origem}: {bd} sem o campo `base`.", file=sys.stderr)
            return 1
        execucoes = base.get("execucoes") or []
        if not execucoes:
            continue
        destino = pasta / sigla / "execucoes.toml"
        if destino.exists():
            lido = tomllib.loads(destino.read_text(encoding="utf-8"))
            if set(lido) != {"execucoes"}:
                print(f"{destino}: traz chave além de `execucoes`; nada foi gravado.",
                      file=sys.stderr)
                return 1
            d = _diferenca(execucoes, lido.get("execucoes"), f"{bd}/{sigla}")
            if d:
                print(f"{destino}: difere do central em {d}; nada foi gravado.",
                      file=sys.stderr)
                return 1
        else:
            escreve(destino, execucoes)
        escritos.append((bd, sigla, destino, execucoes))

    total = 0
    for bd, sigla, destino, esperado in escritos:
        lido = tomllib.loads(destino.read_text(encoding="utf-8"))
        if set(lido) != {"execucoes"}:
            print(f"{destino}: traz chave além de `execucoes`; nada foi apagado.",
                  file=sys.stderr)
            return 1
        d = _diferenca(esperado, lido.get("execucoes"), f"{bd}/{sigla}")
        if d:
            print(f"{destino}: difere do central em {d}; nada foi apagado.",
                  file=sys.stderr)
            return 1
        total += len(esperado)

    if apagar:
        origem.unlink()
    print(f"{len(escritos)} arquivo(s), {total} execuções, campos iguais ao central"
          + (f"; {origem} apagado." if apagar else f"; {origem} preservado."))
    return 0


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--apagar-central"]
    if len(args) != 2:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    sys.exit(main(*args, apagar="--apagar-central" in sys.argv[1:]))
