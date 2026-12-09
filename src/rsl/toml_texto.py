"""Escrita de TOML em texto, na forma que o pesquisador edita à mão.

Escreve o dado lido (`tomllib`) de volta, sem biblioteca externa: o conjunto de valores é o
dos arquivos do projeto (texto, número, booleano, lista, tabela e lista de tabelas). O texto
com quebra de linha vai em string literal multilinha (`'''`), que guarda a aspa e a barra
invertida sem escape; o texto sem quebra vai entre aspas, com o escape mínimo. O que a
escrita não sabe guardar sem perda reprova na hora, em vez de gravar texto que o leitor leria
diferente.
"""

import json
import re

# Caractere de controle (menos a quebra de linha e a tabulação): não cabe em literal.
_CONTROLE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


class Literal(str):
    """Texto que se grava em string literal, sem escape, ainda sem quebra de linha (a consulta
    registrada: a aspa e a barra invertida aparecem como foram submetidas)."""


def literal(v):
    """`v` em string literal multilinha, se ela o guarda; senão, a forma de `texto`. Até duas
    aspas simples antes do fecho são conteúdo (TOML 1.0), e por isso o texto que termina em
    aspa simples também cabe."""
    if "'''" not in v and not _CONTROLE.search(v) and "\r" not in v:
        return "'''\n" + v + "'''"
    return texto(v)


def texto(v):
    """Uma string TOML: literal multilinha se há quebra de linha e ela cabe; senão, entre aspas."""
    if "\n" in v and "'''" not in v and not _CONTROLE.search(v) and not v.endswith("'") \
            and "\r" not in v:
        return "'''\n" + v + "'''"
    return json.dumps(v, ensure_ascii=False)


def valor(v):
    """Um valor em linha: texto, número, booleano, lista ou tabela embutida."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, Literal):
        return literal(v)
    if isinstance(v, str):
        return texto(v)
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, list):
        return "[" + ", ".join(valor(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{_chave(k)} = {valor(x)}" for k, x in v.items()) + " }" \
            if v else "{}"
    raise TypeError(f"valor TOML não suportado: {type(v).__name__}")


def _chave(k):
    return k if re.fullmatch(r"[A-Za-z0-9_-]+", k) else json.dumps(k, ensure_ascii=False)


def _lista_de_tabelas(v):
    return isinstance(v, list) and bool(v) and all(isinstance(x, dict) for x in v)


def _corpo(dado, nome):
    """(campos, subtabelas) de uma tabela: as linhas dos campos e os blocos das subtabelas,
    cada um com o cabeçalho completo."""
    linhas, filhas = [], []
    for k, v in dado.items():
        if isinstance(v, dict) or _lista_de_tabelas(v):
            filhas.append((k, v))
        else:
            linhas.append(f"{_chave(k)} = {valor(v)}")
    blocos = []
    for k, v in filhas:
        caminho = f"{nome}.{_chave(k)}" if nome else _chave(k)
        if isinstance(v, dict):
            blocos.append(tabela(caminho, v))
        else:
            blocos += [tabela(caminho, x, multipla=True) for x in v]
    return linhas, blocos


def tabela(nome, dado, multipla=False):
    """`[nome]` ou `[[nome]]`, os campos de `dado` e depois as subtabelas; termina em quebra
    de linha."""
    linhas, blocos = _corpo(dado, nome)
    cab = f"[[{nome}]]" if multipla else f"[{nome}]"
    return "\n".join([cab] + linhas) + "\n" + "".join("\n" + b for b in blocos)


def documento(dado):
    """O texto de um arquivo TOML inteiro: campos da raiz, depois cada tabela na ordem do
    dado, separados por uma linha em branco."""
    linhas, blocos = _corpo(dado, "")
    partes = (["\n".join(linhas) + "\n"] if linhas else []) + blocos
    return "\n".join(partes)
